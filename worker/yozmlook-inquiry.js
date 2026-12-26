// yozmlook-inquiry — private inquiry board API for 요즘룩 (https://yozmlook.com)
// Cloudflare Worker + KV.
//   KV binding : INQUIRY_KV   (namespace yozmlook-inquiry-kv)
//   Env var    : ADMIN_KEY_SHA256 (hex SHA-256 of the admin key)  — or Secret ADMIN_KEY (plain value)
//
// Endpoints (JSON):
//   GET  /                     service info
//   GET  /inquiries            public list — masked metadata only (no title / body / nickname)
//   POST /inquiries            create { type, nickname?, title, body, password, agree, website(honeypot) }
//   POST /inquiries/view       { no, password } → own inquiry + admin reply (403 on wrong password)
//   GET  /admin/inquiries      (x-admin-key) full list
//   POST /admin/reply          (x-admin-key) { no, reply }
//   POST /admin/delete         (x-admin-key) { no }
//
// Privacy: passwords are stored only as PBKDF2-SHA256 hashes (per-item random salt). No e-mail addresses
// are collected. The only network identifier used is the client IP, kept for at most 10 minutes in KV
// solely for spam rate limiting.

const ALLOWED_ORIGINS = new Set(['https://yozmlook.com', 'https://www.yozmlook.com']);
const TYPES = { partnership: '제휴·협업', size: '사이즈·코디 문의', bug: '오류 제보', etc: '기타' };
const LIMITS = { nickname: 20, title: 80, body: 2000, reply: 2000, pwMin: 4, pwMax: 16, list: 20, adminList: 200 };
const PBKDF2_ITERATIONS = 100000;
const CREATE_WINDOW_MS = 10 * 60 * 1000;
const CREATE_MAX = 5;
const CREATE_MIN_GAP_MS = 15000;
const VIEW_WINDOW_MS = 60 * 1000;
const VIEW_MAX = 20;
const MAX_REQUEST_BYTES = 16 * 1024;
const TZ = 'Asia/Seoul';

const encoder = new TextEncoder();

function corsHeaders(origin) {
  return {
    'access-control-allow-origin': origin,
    'access-control-allow-methods': 'GET, POST, OPTIONS',
    'access-control-allow-headers': 'content-type, x-admin-key',
    'access-control-max-age': '86400',
    'vary': 'Origin'
  };
}

function json(data, status, cors) {
  const headers = {
    'content-type': 'application/json; charset=utf-8',
    'cache-control': 'no-store',
    'x-content-type-options': 'nosniff'
  };
  if (cors) Object.assign(headers, cors);
  return new Response(JSON.stringify(data), { status: status, headers: headers });
}

function fail(code, message, status, cors, extra) {
  const body = { ok: false, error: code, message: message };
  if (extra) Object.assign(body, extra);
  return json(body, status, cors);
}

/* ── bytes / hashing ─────────────────────────────────────────── */

function toB64(bytes) {
  let s = '';
  for (let i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
  return btoa(s);
}
function fromB64(s) {
  const bin = atob(s);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}
function constantTimeEqualBytes(a, b) {
  if (a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a[i] ^ b[i];
  return d === 0;
}
function constantTimeEqualHex(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let d = 0;
  for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return d === 0;
}

async function derive(password, salt, iterations) {
  const key = await crypto.subtle.importKey('raw', encoder.encode(password), 'PBKDF2', false, ['deriveBits']);
  const bits = await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: salt, iterations: iterations }, key, 256);
  return new Uint8Array(bits);
}
async function hashPassword(password) {
  const salt = crypto.getRandomValues(new Uint8Array(16));
  const hash = await derive(password, salt, PBKDF2_ITERATIONS);
  return { alg: 'pbkdf2-sha256', iter: PBKDF2_ITERATIONS, salt: toB64(salt), hash: toB64(hash) };
}
async function verifyPassword(password, stored) {
  if (!stored || stored.alg !== 'pbkdf2-sha256' || !stored.salt || !stored.hash) return false;
  const got = await derive(password, fromB64(stored.salt), stored.iter || PBKDF2_ITERATIONS);
  return constantTimeEqualBytes(got, fromB64(stored.hash));
}
async function sha256Hex(text) {
  const digest = await crypto.subtle.digest('SHA-256', encoder.encode(text));
  const bytes = new Uint8Array(digest);
  let out = '';
  for (let i = 0; i < bytes.length; i++) out += bytes[i].toString(16).padStart(2, '0');
  return out;
}

async function isAdmin(request, env) {
  const provided = request.headers.get('x-admin-key') || '';
  if (provided.length < 8 || provided.length > 256) return false;
  if (env.ADMIN_KEY) {
    return constantTimeEqualHex(await sha256Hex(provided), await sha256Hex(env.ADMIN_KEY));
  }
  if (env.ADMIN_KEY_SHA256) {
    return constantTimeEqualHex((await sha256Hex(provided)).toLowerCase(), String(env.ADMIN_KEY_SHA256).trim().toLowerCase());
  }
  return false;
}
function adminConfigured(env) {
  return Boolean(env.ADMIN_KEY || env.ADMIN_KEY_SHA256);
}

/* ── text helpers ────────────────────────────────────────────── */

function charLen(s) { return Array.from(s).length; }

function cleanText(value, max, multiline) {
  if (typeof value !== 'string') return '';
  let s = value.replace(/\r\n?/g, '\n');
  s = s.replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F]/g, '');
  if (multiline) {
    s = s.replace(/[ \t]+\n/g, '\n').replace(/\n{4,}/g, '\n\n\n').trim();
  } else {
    s = s.replace(/[\n\t]+/g, ' ').replace(/ {2,}/g, ' ').trim();
  }
  if (charLen(s) > max) return null;
  return s;
}

function kstDate(iso) {
  try {
    return new Intl.DateTimeFormat('en-CA', { timeZone: TZ, year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date(iso));
  } catch (e) {
    return '';
  }
}

/* ── storage helpers ─────────────────────────────────────────── */

async function readRecord(kv, key) {
  const raw = await kv.get(key);
  if (!raw) return null;
  try { return JSON.parse(raw); } catch (e) { return null; }
}

function normalizeId(input) {
  const digits = String(input == null ? '' : input).replace(/[^0-9]/g, '');
  if (!digits || digits.length > 9) return null;
  return digits.padStart(6, '0');
}

async function nextSequence(kv) {
  for (let attempt = 0; attempt < 5; attempt++) {
    const cur = parseInt((await kv.get('meta:seq')) || '0', 10) || 0;
    const next = cur + 1;
    const taken = await kv.get('inq:' + String(next).padStart(6, '0'));
    await kv.put('meta:seq', String(next));
    if (!taken) return next;
  }
  const fallback = Math.floor(Date.now() / 1000) % 1000000;
  await kv.put('meta:seq', String(fallback));
  return fallback;
}

async function listAllKeys(kv) {
  const keys = [];
  let cursor = undefined;
  for (let page = 0; page < 20; page++) {
    const opts = { prefix: 'inq:', limit: 1000 };
    if (cursor) opts.cursor = cursor;
    const res = await kv.list(opts);
    for (const k of res.keys) keys.push(k.name);
    if (res.list_complete || !res.cursor) break;
    cursor = res.cursor;
  }
  keys.sort();
  return keys;
}

// Rate limit stored as a list of epoch-ms timestamps in KV with a short TTL.
// Returns { ok: true, key, stamps } and records the hit when allowed.
async function reserveRate(kv, key, windowMs, max, minGapMs) {
  const now = Date.now();
  let stamps = [];
  const raw = await kv.get(key);
  if (raw) {
    try {
      const parsed = JSON.parse(raw);
      if (Array.isArray(parsed)) stamps = parsed.filter(function (n) { return typeof n === 'number' && now - n >= 0 && now - n < windowMs; });
    } catch (e) { stamps = []; }
  }
  if (stamps.length >= max) {
    return { ok: false, retryAfter: Math.max(1, Math.ceil((windowMs - (now - stamps[0])) / 1000)) };
  }
  if (minGapMs && stamps.length && now - stamps[stamps.length - 1] < minGapMs) {
    return { ok: false, retryAfter: Math.max(1, Math.ceil((minGapMs - (now - stamps[stamps.length - 1])) / 1000)) };
  }
  const next = stamps.concat([now]).slice(-max);
  await kv.put(key, JSON.stringify(next), { expirationTtl: Math.ceil(windowMs / 1000) + 60 });
  return { ok: true, key: key, stamps: next, now: now };
}
async function releaseRate(kv, reserved) {
  if (!reserved || !reserved.ok) return;
  const rest = (reserved.stamps || []).filter(function (n) { return n !== reserved.now; });
  try {
    if (rest.length) await kv.put(reserved.key, JSON.stringify(rest), { expirationTtl: 660 });
    else await kv.delete(reserved.key);
  } catch (e) { /* best effort */ }
}

/* ── projections (never expose password fields) ──────────────── */

function toPublic(rec) {
  return {
    no: rec.no,
    type: rec.type,
    typeLabel: TYPES[rec.type] || TYPES.etc,
    date: kstDate(rec.createdAt),
    status: rec.status === 'answered' ? 'answered' : 'waiting'
  };
}
function toOwner(rec) {
  return {
    no: rec.no,
    type: rec.type,
    typeLabel: TYPES[rec.type] || TYPES.etc,
    nickname: rec.nickname || '익명',
    title: rec.title,
    body: rec.body,
    createdAt: rec.createdAt,
    date: kstDate(rec.createdAt),
    status: rec.status === 'answered' ? 'answered' : 'waiting',
    reply: rec.reply || '',
    repliedAt: rec.repliedAt || '',
    repliedDate: rec.repliedAt ? kstDate(rec.repliedAt) : ''
  };
}

/* ── handlers ────────────────────────────────────────────────── */

async function handleCreate(request, env, cors) {
  const kv = env.INQUIRY_KV;
  if (!kv) return fail('server_not_configured', '문의 게시판이 아직 준비되지 않았습니다.', 503, cors);

  const lenHeader = request.headers.get('content-length');
  if (lenHeader && parseInt(lenHeader, 10) > MAX_REQUEST_BYTES) {
    return fail('payload_too_large', '요청이 너무 큽니다.', 413, cors);
  }
  const ctype = request.headers.get('content-type') || '';
  if (ctype.indexOf('application/json') !== 0) return fail('json_required', 'JSON 형식의 요청만 받습니다.', 415, cors);

  let body;
  try { body = await request.json(); } catch (e) { return fail('invalid_json', '요청을 읽을 수 없습니다.', 400, cors); }
  if (!body || typeof body !== 'object' || Array.isArray(body)) return fail('invalid_request', '요청 형식이 올바르지 않습니다.', 400, cors);

  // Honeypot: bots that fill the hidden "website" field get a harmless OK and nothing is stored.
  if (typeof body.website === 'string' && body.website.trim() !== '') {
    return json({ ok: true, no: null, message: '문의가 접수되었습니다.' }, 200, cors);
  }

  if (body.agree !== true) return fail('agree_required', '개인정보 처리 동의가 필요합니다.', 400, cors);
  const type = typeof body.type === 'string' ? body.type : '';
  if (!Object.prototype.hasOwnProperty.call(TYPES, type)) return fail('invalid_type', '문의 유형을 선택해 주세요.', 400, cors);

  const nickname = cleanText(body.nickname == null ? '' : body.nickname, LIMITS.nickname, false);
  if (nickname === null) return fail('invalid_nickname', '닉네임은 20자 이하로 적어 주세요.', 400, cors);

  const title = cleanText(body.title, LIMITS.title, false);
  if (title === null) return fail('invalid_title', '제목은 80자 이하로 적어 주세요.', 400, cors);
  if (charLen(title) < 2) return fail('invalid_title', '제목을 2자 이상 적어 주세요.', 400, cors);

  const text = cleanText(body.body, LIMITS.body, true);
  if (text === null) return fail('invalid_body', '내용은 2000자 이하로 적어 주세요.', 400, cors);
  if (charLen(text) < 5) return fail('invalid_body', '내용을 5자 이상 적어 주세요.', 400, cors);

  const password = typeof body.password === 'string' ? body.password : '';
  if (/\s/.test(password) || charLen(password) < LIMITS.pwMin || charLen(password) > LIMITS.pwMax) {
    return fail('invalid_password', '비밀번호는 공백 없이 4~16자로 정해 주세요.', 400, cors);
  }

  const ip = request.headers.get('cf-connecting-ip') || 'unknown';
  const reserved = await reserveRate(kv, 'rl:create:' + ip, CREATE_WINDOW_MS, CREATE_MAX, CREATE_MIN_GAP_MS);
  if (!reserved.ok) {
    return fail('rate_limited', '짧은 시간에 문의가 너무 많이 접수되었습니다. ' + reserved.retryAfter + '초 뒤에 다시 시도해 주세요.', 429, cors, { retryAfter: reserved.retryAfter });
  }

  try {
    const no = await nextSequence(kv);
    const id = String(no).padStart(6, '0');
    const record = {
      no: no,
      type: type,
      nickname: nickname || '익명',
      title: title,
      body: text,
      pw: await hashPassword(password),
      createdAt: new Date().toISOString(),
      status: 'waiting',
      reply: '',
      repliedAt: ''
    };
    await kv.put('inq:' + id, JSON.stringify(record));
    return json({ ok: true, no: no, message: '문의가 비공개로 접수되었습니다. 글번호와 비밀번호로 원문과 답변을 확인할 수 있습니다.' }, 201, cors);
  } catch (e) {
    await releaseRate(kv, reserved);
    return fail('server_error', '접수 중 문제가 생겼습니다. 잠시 뒤 다시 시도해 주세요.', 500, cors);
  }
}

async function handleList(request, env, cors) {
  const kv = env.INQUIRY_KV;
  if (!kv) return fail('server_not_configured', '문의 게시판이 아직 준비되지 않았습니다.', 503, cors);
  const url = new URL(request.url);
  let limit = parseInt(url.searchParams.get('limit') || String(LIMITS.list), 10);
  if (!Number.isFinite(limit) || limit < 1) limit = LIMITS.list;
  limit = Math.min(limit, 50);
  try {
    const keys = await listAllKeys(kv);
    const picked = keys.slice(-limit).reverse();
    const records = await Promise.all(picked.map(function (k) { return readRecord(kv, k); }));
    const items = records.filter(Boolean).map(toPublic);
    return json({ ok: true, total: keys.length, items: items }, 200, cors);
  } catch (e) {
    return fail('server_error', '목록을 불러오지 못했습니다.', 500, cors);
  }
}

async function handleView(request, env, cors) {
  const kv = env.INQUIRY_KV;
  if (!kv) return fail('server_not_configured', '문의 게시판이 아직 준비되지 않았습니다.', 503, cors);
  const ctype = request.headers.get('content-type') || '';
  if (ctype.indexOf('application/json') !== 0) return fail('json_required', 'JSON 형식의 요청만 받습니다.', 415, cors);
  let body;
  try { body = await request.json(); } catch (e) { return fail('invalid_json', '요청을 읽을 수 없습니다.', 400, cors); }
  if (!body || typeof body !== 'object') return fail('invalid_request', '요청 형식이 올바르지 않습니다.', 400, cors);

  const ip = request.headers.get('cf-connecting-ip') || 'unknown';
  const reserved = await reserveRate(kv, 'rl:view:' + ip, VIEW_WINDOW_MS, VIEW_MAX, 0);
  if (!reserved.ok) return fail('rate_limited', '시도가 너무 많습니다. 잠시 뒤 다시 시도해 주세요.', 429, cors, { retryAfter: reserved.retryAfter });

  const id = normalizeId(body.no);
  const password = typeof body.password === 'string' ? body.password : '';
  if (!id || !password) return fail('invalid_request', '글번호와 비밀번호를 입력해 주세요.', 400, cors);

  const rec = await readRecord(kv, 'inq:' + id);
  if (!rec) return fail('not_found', '해당 글번호의 문의를 찾을 수 없습니다.', 404, cors);
  const ok = await verifyPassword(password, rec.pw);
  if (!ok) return fail('wrong_password', '비밀번호가 맞지 않습니다.', 403, cors);
  return json({ ok: true, item: toOwner(rec) }, 200, cors);
}

async function handleAdmin(request, env, cors, action) {
  if (!adminConfigured(env)) return fail('admin_disabled', '관리자 키가 설정되지 않았습니다.', 503, cors);
  if (!(await isAdmin(request, env))) return fail('unauthorized', '관리자 키가 올바르지 않습니다.', 401, cors);
  const kv = env.INQUIRY_KV;
  if (!kv) return fail('server_not_configured', '문의 게시판이 아직 준비되지 않았습니다.', 503, cors);

  if (action === 'list') {
    const url = new URL(request.url);
    let limit = parseInt(url.searchParams.get('limit') || '100', 10);
    if (!Number.isFinite(limit) || limit < 1) limit = 100;
    limit = Math.min(limit, LIMITS.adminList);
    try {
      const keys = await listAllKeys(kv);
      const picked = keys.slice(-limit).reverse();
      const records = await Promise.all(picked.map(function (k) { return readRecord(kv, k); }));
      const items = records.filter(Boolean).map(toOwner);
      return json({ ok: true, total: keys.length, items: items }, 200, cors);
    } catch (e) {
      return fail('server_error', '목록을 불러오지 못했습니다.', 500, cors);
    }
  }

  const ctype = request.headers.get('content-type') || '';
  if (ctype.indexOf('application/json') !== 0) return fail('json_required', 'JSON 형식의 요청만 받습니다.', 415, cors);
  let body;
  try { body = await request.json(); } catch (e) { return fail('invalid_json', '요청을 읽을 수 없습니다.', 400, cors); }
  if (!body || typeof body !== 'object') return fail('invalid_request', '요청 형식이 올바르지 않습니다.', 400, cors);
  const id = normalizeId(body.no);
  if (!id) return fail('invalid_request', '글번호를 입력해 주세요.', 400, cors);

  if (action === 'reply') {
    const reply = cleanText(body.reply, LIMITS.reply, true);
    if (reply === null) return fail('invalid_reply', '답변은 2000자 이하로 적어 주세요.', 400, cors);
    if (charLen(reply) < 1) return fail('invalid_reply', '답변 내용을 입력해 주세요.', 400, cors);
    const rec = await readRecord(kv, 'inq:' + id);
    if (!rec) return fail('not_found', '해당 글번호의 문의를 찾을 수 없습니다.', 404, cors);
    rec.reply = reply;
    rec.status = 'answered';
    rec.repliedAt = new Date().toISOString();
    await kv.put('inq:' + id, JSON.stringify(rec));
    return json({ ok: true, item: toOwner(rec) }, 200, cors);
  }
  if (action === 'delete') {
    const rec = await readRecord(kv, 'inq:' + id);
    if (!rec) return fail('not_found', '해당 글번호의 문의를 찾을 수 없습니다.', 404, cors);
    await kv.delete('inq:' + id);
    return json({ ok: true, deleted: rec.no }, 200, cors);
  }
  return fail('not_found', '없는 관리자 기능입니다.', 404, cors);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get('origin') || '';
    if (origin && !ALLOWED_ORIGINS.has(origin)) {
      return json({ ok: false, error: 'forbidden_origin', message: '허용되지 않은 출처입니다.' }, 403, null);
    }
    const cors = origin ? corsHeaders(origin) : null;

    if (request.method === 'OPTIONS') {
      return new Response(null, { status: 204, headers: cors || {} });
    }

    const path = url.pathname.replace(/\/+$/, '') || '/';

    try {
      if (path === '/') {
        if (request.method !== 'GET') return fail('method_not_allowed', '허용되지 않은 메서드입니다.', 405, cors);
        return json({ ok: true, service: 'yozmlook-inquiry', usage: 'GET /inquiries · POST /inquiries · POST /inquiries/view' }, 200, cors);
      }
      if (path === '/inquiries') {
        if (request.method === 'GET') return await handleList(request, env, cors);
        if (request.method === 'POST') return await handleCreate(request, env, cors);
        return fail('method_not_allowed', '허용되지 않은 메서드입니다.', 405, cors);
      }
      if (path === '/inquiries/view') {
        if (request.method !== 'POST') return fail('method_not_allowed', '허용되지 않은 메서드입니다.', 405, cors);
        return await handleView(request, env, cors);
      }
      if (path === '/admin/inquiries') {
        if (request.method !== 'GET') return fail('method_not_allowed', '허용되지 않은 메서드입니다.', 405, cors);
        return await handleAdmin(request, env, cors, 'list');
      }
      if (path === '/admin/reply') {
        if (request.method !== 'POST') return fail('method_not_allowed', '허용되지 않은 메서드입니다.', 405, cors);
        return await handleAdmin(request, env, cors, 'reply');
      }
      if (path === '/admin/delete') {
        if (request.method !== 'POST') return fail('method_not_allowed', '허용되지 않은 메서드입니다.', 405, cors);
        return await handleAdmin(request, env, cors, 'delete');
      }
      return fail('not_found', '없는 주소입니다.', 404, cors);
    } catch (e) {
      return fail('server_error', '서버에서 문제가 생겼습니다. 잠시 뒤 다시 시도해 주세요.', 500, cors);
    }
  }
};
