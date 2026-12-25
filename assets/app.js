/* 요즘룩 — 브라우저 로컬 추천 엔진 & UI
 * - 서버 전송 0%: 모든 계산·저장(localStorage 선택)은 브라우저 안에서만.
 * - 외부 스크립트·분석·광고 0건.
 * - 제휴(어필리에이트) 전환 슬롯: AFFILIATE_CONFIG / AFFILIATE_MAP
 */
(function () {
  'use strict';

  const D = window.YOZM_DATA;
  const ART = window.YOZM_ART;

  /* AI 에디토리얼 룩북 — 매핑은 assets/config.js 의 LOOKBOOK_IMAGES 하나만 바꾸면 반영됩니다. */
  const CFG = window.YOZM_CONFIG || {};
  const LOOKBOOK = Array.isArray(CFG.LOOKBOOK_IMAGES) ? CFG.LOOKBOOK_IMAGES.filter(function (e) { return e && e.file; }) : [];
  const LOOKBOOK_NOTICE = CFG.LOOKBOOK_NOTICE || '스타일 참고용 AI 생성 이미지 · 실제 판매 상품과 다를 수 있음';

  /* ─────────────────────────────────────────────
   * 제휴(어필리에이트) 전환 슬롯
   *  - 지금은 모든 버튼이 "일반 검색 링크"입니다. (가짜 제휴 코드·태그 0건)
   *  - 승인 후: AFFILIATE_MAP[platform][검색어] = '발급받은 제휴 링크' 를 넣고
   *    AFFILIATE_CONFIG.platforms[platform].on = true 로 바꾸면 해당 버튼만 자동 교체됩니다.
   *  - 전체 스위치 AFFILIATE_CONFIG.enabled = true 도 함께 켜야 합니다.
   * ───────────────────────────────────────────── */
  const AFFILIATE_CONFIG = {
    enabled: false,
    platforms: {
      coupang: { label: '쿠팡', on: false },
      musinsa: { label: '무신사', on: false },
      '29cm': { label: '29CM', on: false },
      oliveyoung: { label: '올리브영', on: false },
      mytheresa: { label: 'Mytheresa', on: false },
      yoox: { label: 'YOOX', on: false }
    }
  };

  const AFFILIATE_MAP = {
    coupang: {
      /* 예) '무신사 스탠다드 숏패딩': '<쿠팡 파트너스 승인 후 발급받은 제휴 링크>' */
    },
    musinsa: {
      /* 무신사 큐레이터 승인 후 발급 링크 */
    },
    '29cm': {
      /* 29CM 큐레이터 승인 후 발급 링크 */
    },
    oliveyoung: {
      /* 올리브영 제휴(제휴 마케팅) 승인 후 발급 링크 */
    },
    mytheresa: {
      /* Mytheresa 어필리에이트 승인 후 발급 링크 */
    },
    yoox: {
      /* YOOX 어필리에이트 승인 후 발급 링크 */
    }
  };

  const PLATFORM_LABELS = {
    coupang: '쿠팡', musinsa: '무신사', '29cm': '29CM',
    oliveyoung: '올리브영', mytheresa: 'Mytheresa', yoox: 'YOOX'
  };

  /* 확인된 일반 검색 URL (제휴 코드·태그 없음) */
  const SEARCH_URL = {
    coupang: function (q) { return 'https://www.coupang.com/np/search?q=' + encodeURIComponent(q); },
    musinsa: function (q) { return 'https://www.musinsa.com/search/goods?keyword=' + encodeURIComponent(q); },
    '29cm': function (q) { return 'https://www.29cm.co.kr/store/search?keyword=' + encodeURIComponent(q); },
    oliveyoung: function (q) { return 'https://www.oliveyoung.co.kr/store/search/getSearchMain.do?query=' + encodeURIComponent(q); },
    mytheresa: function (q) { return 'https://www.mytheresa.com/kr/ko/search?q=' + encodeURIComponent(q); },
    yoox: function (q, state) {
      const dept = state && state.g === 'm' ? '%EB%82%A8%EC%84%B1' : '%EC%97%AC%EC%84%B1';
      return 'https://www.yoox.com/kr/' + dept + '/shoponline?text=' + encodeURIComponent(q);
    }
  };

  function marketplaceUrl(platform, query, state) {
    const cfg = AFFILIATE_CONFIG.platforms[platform];
    if (AFFILIATE_CONFIG.enabled && cfg && cfg.on) {
      const map = AFFILIATE_MAP[platform] || {};
      if (map[query]) return map[query];
    }
    return SEARCH_URL[platform](query, state);
  }

  function affiliateNoticeText() {
    const on = Object.keys(AFFILIATE_CONFIG.platforms).filter(function (k) {
      return AFFILIATE_CONFIG.enabled && AFFILIATE_CONFIG.platforms[k].on;
    });
    if (!on.length) {
      return '현재 모든 구매 링크는 제휴 수수료가 없는 일반 검색 링크입니다. (쿠팡 · 무신사 · 29CM · 올리브영 · Mytheresa · YOOX)';
    }
    const names = on.map(function (k) { return AFFILIATE_CONFIG.platforms[k].label; }).join(' · ');
    return '일부 구매 링크(' + names + ')는 제휴 프로그램 활동의 일환으로 일정액의 수수료를 제공받을 수 있습니다.';
  }

  /* ─────────────────────────────────────────────
   * 공통 상태·유틸
   * ───────────────────────────────────────────── */
  const STORE_KEY = 'yozm.inputs.v2';
  const THEME_KEY = 'yozm.theme.v1';
  const DEFAULT_STATE = { g: 'm', a: 30, h: 172, w: 65, f: 'regular', st: 'daily', s: 'winter', b: 'basic' };
  const QUERY_KEYS = ['g', 'a', 'h', 'w', 'f', 'st', 's', 'b'];
  const VALID = {
    g: ['m', 'f', 'u'], a: [10, 20, 30, 40, 50],
    f: ['fitted', 'regular', 'relaxed', 'over'],
    st: ['daily', 'minimal', 'street', 'business', 'outdoor'],
    s: ['winter', 'fw', 'summer'], b: ['value', 'basic', 'upgrade']
  };

  let TRENDS = D ? D.TRENDS_FALLBACK : null;
  let currentState = null;

  function clamp(v, lo, hi) { return Math.min(hi, Math.max(lo, v)); }
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  }
  function hashStr(s) {
    let h = 0;
    for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) | 0;
    return Math.abs(h);
  }

  /* ─────────────────────────────────────────────
   * 트렌드 데이터 (data/trends.json)
   * ───────────────────────────────────────────── */
  function loadTrends() {
    if (typeof fetch !== 'function') return Promise.resolve();
    return fetch('/data/trends.json', { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('trends ' + r.status); return r.json(); })
      .then(function (j) {
        const base = D.TRENDS_FALLBACK || {};
        TRENDS = Object.assign({}, base, j);
        TRENDS.meta = Object.assign({}, base.meta || {}, j.meta || {});
      })
      .catch(function () { TRENDS = D.TRENDS_FALLBACK; });
  }

  function detectSeason() {
    const m = new Date().getMonth() + 1;
    const map = (TRENDS && TRENDS.seasonMonths) || { winter: [12, 1, 2], fw: [3, 4, 5, 9, 10, 11], summer: [6, 7, 8] };
    const keys = Object.keys(map);
    for (let i = 0; i < keys.length; i++) {
      if (map[keys[i]].indexOf(m) !== -1) return keys[i];
    }
    return 'winter';
  }

  /* ─────────────────────────────────────────────
   * 상태 · URL · 저장
   * ───────────────────────────────────────────── */
  function sanitizeState(raw) {
    const s = Object.assign({}, DEFAULT_STATE, { s: detectSeason() });
    if (!raw) return s;
    if (VALID.g.indexOf(raw.g) !== -1) s.g = raw.g;
    if (VALID.a.indexOf(parseInt(raw.a, 10)) !== -1) s.a = parseInt(raw.a, 10);
    if (raw.h != null && !isNaN(parseInt(raw.h, 10))) s.h = clamp(parseInt(raw.h, 10), 140, 200);
    if (raw.w != null && !isNaN(parseInt(raw.w, 10))) s.w = clamp(parseInt(raw.w, 10), 35, 130);
    if (VALID.f.indexOf(raw.f) !== -1) s.f = raw.f;
    if (VALID.st.indexOf(raw.st) !== -1) s.st = raw.st;
    if (VALID.s.indexOf(raw.s) !== -1) s.s = raw.s;
    if (VALID.b.indexOf(raw.b) !== -1) s.b = raw.b;
    return s;
  }

  function parseQuery() {
    const q = new URLSearchParams(location.search);
    let any = false;
    for (let i = 0; i < QUERY_KEYS.length; i++) if (q.has(QUERY_KEYS[i])) any = true;
    if (!any) return null;
    const raw = {};
    QUERY_KEYS.forEach(function (k) { if (q.has(k)) raw[k] = q.get(k); });
    return sanitizeState(raw);
  }

  function buildQuery(state) {
    return '?g=' + state.g + '&a=' + state.a + '&h=' + state.h + '&w=' + state.w +
      '&f=' + state.f + '&st=' + state.st + '&s=' + state.s + '&b=' + state.b;
  }

  function saveState(state) {
    try { localStorage.setItem(STORE_KEY, JSON.stringify(state)); } catch (e) { /* ignore */ }
  }
  function readSaved() {
    try {
      const raw = localStorage.getItem(STORE_KEY);
      if (!raw) return null;
      return sanitizeState(JSON.parse(raw));
    } catch (e) { return null; }
  }

  /* ─────────────────────────────────────────────
   * 사이즈 추정 (일반 체형 기준 · 참고용)
   * ※ BMI·비만 판정 등 의학적 표현은 사용하지 않습니다.
   * ───────────────────────────────────────────── */
  const MEN_STEPS = [85, 90, 95, 100, 105, 110, 115];
  const WOMEN_STEPS = [80, 85, 90, 95, 100];

  function menBase(h) {
    if (h >= 190) return 115;
    if (h >= 185) return 110;
    if (h >= 180) return 105;
    if (h >= 170) return 100;
    if (h >= 165) return 95;
    if (h >= 155) return 90;
    return 85;
  }
  function womenBase(h) {
    if (h >= 173) return 100;
    if (h >= 168) return 95;
    if (h >= 159) return 90;
    if (h >= 154) return 85;
    return 80;
  }
  function stepCode(steps, base, delta) {
    const i = steps.indexOf(base);
    return steps[clamp(i + delta, 0, steps.length - 1)];
  }
  /* 중립 밸런스 밴드: 슬림 / 스탠다드 / 여유 (표시용 의학 용어 없음) */
  function buildInfo(g, h, w) {
    const ref = g === 'f' ? (h - 105) * 0.9 : g === 'u' ? (h - 102.5) * 0.9 : (h - 100) * 0.9;
    const diff = w - ref;
    if (diff <= -7) return { band: 'slim', step: -1 };
    if (diff >= 22) return { band: 'volume', step: 2 };
    if (diff >= 9) return { band: 'volume', step: 1 };
    return { band: 'standard', step: 0 };
  }

  function shoeSize(g, h) {
    let mm;
    if (g === 'f') mm = 235 + Math.round((h - 160) / 5) * 5;
    else if (g === 'u') mm = 260 + Math.round((h - 170) / 5) * 5;
    else mm = 265 + Math.round((h - 170) / 5) * 5;
    return clamp(mm, g === 'f' ? 220 : 240, g === 'f' ? 260 : 310);
  }

  function computeSizes(state) {
    const g = state.g, h = state.h, w = state.w, f = state.f;
    const female = g === 'f';
    const steps = female ? WOMEN_STEPS : MEN_STEPS;
    const table = female ? D.WOMEN_TOPS : D.MEN_TOPS;
    const base = female ? womenBase(h) : menBase(h);
    const build = buildInfo(g, h, w);
    const fit = D.FITS[f];
    const topCode = stepCode(steps, base, build.step + fit.top);
    const outerCode = stepCode(steps, base, build.step + fit.outer);
    const T = table[topCode], O = table[outerCode];

    let inch;
    if (g === 'f') inch = clamp(Math.round(25 + (w - 48) * 0.3 + (h - 162) * 0.04), 24, 36);
    else if (g === 'u') inch = clamp(Math.round(26.5 + (w - 55) * 0.28 + (h - 167) * 0.035), 26, 40);
    else inch = clamp(Math.round(29 + (w - 62) * 0.27 + (h - 172) * 0.03), 28, 42);
    const waistCm = Math.round(inch * 2.54);
    const pantsLen = Math.round(h * (female ? 0.6 : 0.59));
    const mm = shoeSize(g, h);

    return {
      band: build.band,
      badge: fit.badge,
      g: g, h: h, w: w, age: state.a, f: f,
      outer: { code: outerCode, label: O.label + ' (' + outerCode + ')', chest: O.chest, shoulder: O.shoulder, length: O.length, sleeve: O.sleeve },
      top: { code: topCode, label: T.label + ' (' + topCode + ')', chest: T.chest, shoulder: T.shoulder, length: T.length, sleeve: T.sleeve },
      bottom: {
        inch: inch, waistCm: waistCm, pantsLen: pantsLen, label: inch + '인치',
        hint: (f === 'relaxed' || f === 'over') ? '한 치수 크게 또는 밴딩 추천' : '정사이즈 추천'
      },
      shoe: {
        mm: mm, label: mm + 'mm',
        hint: mm >= 300 || mm <= 225 ? '정사이즈 기준 · 여유 있게 신으려면 반 사이즈 업' : '정사이즈 기준 · 발볼이 넓으면 반 사이즈 업'
      }
    };
  }

  function buildTips(state, sz) {
    const g = state.g, h = state.h, f = state.f;
    const tips = [];
    const isFemale = g === 'f';

    /* 1) 어깨 */
    if (sz.band === 'slim') {
      tips.push({ k: '어깨', t: '어깨선이 슬림한 편이면 드롭숄더 오버핏은 어깨 봉제선이 팔뚝 쪽으로 내려가 오히려 커 보일 수 있어요. 정사이즈 레귤러 핏과 어깨선이 딱 맞는 재킷이 깔끔합니다.' });
    } else if (sz.band === 'volume') {
      tips.push({ k: '어깨', t: '어깨·가슴 라인에 여유가 있는 편이면 봉제선이 자연스럽게 떨어지는 레귤러~세미오버 실루엣이 편안해요. 지퍼·버튼 여밈은 정사이즈가 무난합니다.' });
    } else {
      tips.push({ k: '어깨', t: '어깨는 일반 체형 기준 정사이즈가 무난해요. 셔츠·재킷은 어깨 봉제선이 딱 맞는 제품, 니트·후드는 한 사이즈 업도 자연스럽습니다.' });
    }

    /* 2) 총장 */
    const tall = isFemale ? h >= 168 : h >= 180;
    const short = isFemale ? h <= 158 : h <= 168;
    if (tall) {
      tips.push({ k: '총장', t: '키가 큰 편이라 상의 총장 ' + sz.top.length + '~' + (sz.top.length + 3) + 'cm, 아우터 ' + (sz.outer.length + 1) + 'cm 이상 제품이 비율이 안정적이에요. 소매가 짧게 나오는 제품은 상세 실측을 꼭 확인하세요.' });
    } else if (short) {
      tips.push({ k: '총장', t: '키가 작은 편이면 상의 총장 ' + Math.max(54, sz.top.length - 3) + '~' + (sz.top.length + 1) + 'cm, 아우터는 무릎 위 숏 기장(' + Math.max(60, sz.outer.length - 5) + '~' + sz.outer.length + 'cm)이 좋아요. 롱 코트는 종아리 중간 기장이 균형적입니다.' });
    } else {
      tips.push({ k: '총장', t: '키 ' + h + 'cm 기준 상의 총장 ' + (sz.top.length - 2) + '~' + (sz.top.length + 2) + 'cm, 아우터 ' + (sz.outer.length - 1) + '~' + (sz.outer.length + 3) + 'cm면 골반을 살짝 덮어 비율이 안정적이에요.' });
    }

    /* 3) 하의 */
    if (sz.band === 'volume') {
      tips.push({ k: '하의', t: '허리 ' + sz.bottom.inch + '인치 기준, 밑위가 긴 와이드 핏이나 허리 밴딩 제품이 편해요. 상의를 넣지 않아도 비율이 안정적인 와이드 실루엣을 추천합니다.' });
    } else if (sz.band === 'slim') {
      tips.push({ k: '하의', t: '허리 ' + sz.bottom.inch + '인치 기준, 스트레이트·테이퍼드 모두 잘 맞아요. 오버핏 상의와는 밑위가 너무 낮지 않은 와이드 팬츠가 균형을 잡아 줍니다. 권장 총장은 ' + sz.bottom.pantsLen + 'cm 안팎이에요.' });
    } else {
      tips.push({ k: '하의', t: '허리 ' + sz.bottom.inch + '인치 기준, 스트레이트·와이드 모두 무난해요. 와이드 팬츠는 권장 총장 ' + sz.bottom.pantsLen + 'cm에서 ±2cm 안쪽 실측을 확인하세요.' });
    }

    /* 4) 선호 핏 */
    const fitLines = {
      fitted: '‘딱 맞게’ 기준으로 상의는 한 사이즈 다운까지 고려했고, 아우터는 얇은 이너를 입는 기준입니다. 신축성 없는 셔츠·재킷은 가슴 단면 실측을 꼭 확인하세요.',
      regular: '‘기본’ 핏은 표기 사이즈 그대로가 기준입니다. 브랜드별 실측 차가 있으니 가슴 단면 ±2cm를 확인해 보세요.',
      relaxed: '‘살짝 넉넉’은 기본 사이즈에서 한 사이즈 업이 기준이고, 아우터는 레이어를 입을 여유를 포함했습니다.',
      over: '‘오버핏’은 상의 두 사이즈 업, 아우터 한 사이즈 업이 기준선입니다. 어깨가 지나치게 넓은 제품보다 셋업·니트가 자연스럽게 떨어집니다.'
    };
    tips.push({ k: '보정', t: fitLines[f] });
    return tips;
  }

  /* ─────────────────────────────────────────────
   * 브랜드·가격 매칭
   * ───────────────────────────────────────────── */
  function scoreCandidate(b, state) {
    const adj = D.STYLE_ADJ[state.st] || [];
    const exact = b.styles.indexOf(state.st) !== -1;
    const adjacent = !exact && b.styles.some(function (s) { return adj.indexOf(s) !== -1; });
    if (!exact && !adjacent) return -1;
    const tier = D.BUDGETS[state.b].tier;
    const tierAdj = D.TIER_ADJ[tier] || [];
    let sc = exact ? 500 : 200;
    if (b.tiers.indexOf(tier) !== -1) sc += 300;
    else if (b.tiers.some(function (t) { return tierAdj.indexOf(t) !== -1; })) sc += 100;
    if (b.ages.indexOf(state.a) !== -1) sc += 150;
    return sc;
  }

  function chooseTop(cands, seed, lookIdx, used) {
    const max = Math.max.apply(null, cands.map(function (c) { return c.sc; }));
    const pool = cands.filter(function (c) { return c.sc === max; });
    pool.sort(function (x, y) { return x.b.id < y.b.id ? -1 : x.b.id > y.b.id ? 1 : 0; });
    const fresh = pool.filter(function (c) { return !used.has(c.b.id); });
    const list = fresh.length ? fresh : pool;
    const pick = list[(seed + lookIdx * 5) % list.length].b;
    used.add(pick.id);
    return pick;
  }

  function pickClothingBrand(slot, state, lookIdx, used) {
    let cands = [];
    D.BRANDS.forEach(function (b) {
      if (b.slots.indexOf(slot) === -1 || b.gender.indexOf(state.g) === -1) return;
      const sc = scoreCandidate(b, state);
      if (sc >= 0) cands.push({ b: b, sc: sc });
    });
    if (!cands.length) {
      const tier = D.BUDGETS[state.b].tier;
      D.BRANDS.forEach(function (b) {
        if (b.slots.indexOf(slot) === -1 || b.gender.indexOf(state.g) === -1) return;
        let sc = 0;
        if (b.tiers.indexOf(tier) !== -1) sc += 300;
        if (b.ages.indexOf(state.a) !== -1) sc += 150;
        cands.push({ b: b, sc: sc });
      });
    }
    const seed = hashStr(state.g + state.a + state.st + state.s + state.b + slot);
    return chooseTop(cands, seed, lookIdx, used);
  }

  function pickAccessoryBrand(type, state, seedIdx, used) {
    let cands = [];
    D.ACCESSORY_BRANDS.forEach(function (b) {
      if (b.types.indexOf(type) === -1 || b.gender.indexOf(state.g) === -1) return;
      const sc = scoreCandidate(b, state);
      if (sc >= 0) cands.push({ b: b, sc: sc });
    });
    if (!cands.length) {
      const tier = D.BUDGETS[state.b].tier;
      D.ACCESSORY_BRANDS.forEach(function (b) {
        if (b.types.indexOf(type) === -1 || b.gender.indexOf(state.g) === -1) return;
        let sc = 0;
        if (b.tiers.indexOf(tier) !== -1) sc += 300;
        if (b.ages.indexOf(state.a) !== -1) sc += 150;
        cands.push({ b: b, sc: sc });
      });
    }
    if (!cands.length) {
      D.ACCESSORY_BRANDS.forEach(function (b) {
        if (b.types.indexOf(type) === -1) return;
        cands.push({ b: b, sc: b.gender.indexOf(state.g) !== -1 ? 10 : 0 });
      });
    }
    const seed = hashStr(state.g + state.a + state.st + state.s + state.b + type + seedIdx);
    return chooseTop(cands, seed, seedIdx, used);
  }

  function calcPrice(range, f) {
    const k = f || 1;
    return [Math.round(range[0] * k / 1000) * 1000, Math.round(range[1] * k / 1000) * 1000];
  }
  function fmtMan(v) {
    const man = v / 10000;
    const s = Math.abs(man - Math.round(man)) < 0.05 ? String(Math.round(man)) : man.toFixed(1);
    return s + '만원';
  }
  function fmtRange(r) { return r[0] === r[1] ? fmtMan(r[0]) : fmtMan(r[0]) + '~' + fmtMan(r[1]); }

  const ACC_SWATCHES = {
    watch: [{ hex: '#3b332b', name: '다크 브라운' }, { hex: '#b8bcc0', name: '실버' }, { hex: '#2a2824', name: '블랙' }],
    bag: [{ hex: '#2a2824', name: '차콜' }, { hex: '#6b4a34', name: '브라운' }, { hex: '#263247', name: '네이비' }],
    hat: [{ hex: '#2a2824', name: '차콜' }, { hex: '#263247', name: '네이비' }, { hex: '#5b6046', name: '올리브' }],
    belt: [{ hex: '#4a3524', name: '브라운' }, { hex: '#171614', name: '블랙' }],
    necklace: [{ hex: '#b8bcc0', name: '실버' }, { hex: '#c9a24a', name: '골드' }],
    scarf: [{ hex: '#b5895a', name: '카멜' }, { hex: '#cdbfa6', name: '오트밀' }, { hex: '#76777a', name: '그레이' }]
  };
  const ACC_NAMES = { watch: '시계', bag: '가방', hat: '모자', belt: '벨트', necklace: '주얼리', scarf: '머플러' };

  /* 라벨 키워드(메탈·가죽 등)에 맞는 스와치를 우선 선택 */
  function pickAccSwatch(type, label, seed) {
    const arr = ACC_SWATCHES[type] || [{ hex: '#2a2824', name: '차콜' }];
    if (/메탈|실버/.test(label)) {
      const hit = arr.filter(function (x) { return x.name.indexOf('실버') !== -1; })[0];
      if (hit) return hit;
    }
    if (/골드/.test(label)) {
      const hit = arr.filter(function (x) { return x.name.indexOf('골드') !== -1; })[0];
      if (hit) return hit;
    }
    if (/가죽/.test(label)) {
      if (type === 'watch') return { hex: '#3b332b', name: '다크 브라운' };
      if (type === 'belt') return arr[0];
    }
    return arr[seed % arr.length];
  }

  /* ─────────────────────────────────────────────
   * 코디 3세트 · 추천템 · 하이엔드 픽 계산
   * ───────────────────────────────────────────── */
  function computeLook(state, sizes, lookIdx, used) {
    const templates = D.LOOKS[state.st][state.s];
    const tpl = templates[lookIdx % templates.length];
    const seedBase = hashStr(state.g + state.a + state.st + state.s + state.b);

    const pieces = D.SLOTS.map(function (slot) {
      const p = tpl.pieces[slot];
      const brand = pickClothingBrand(slot, state, lookIdx, used);
      const color = D.COLORS[p.color];
      let sizeLabel = '';
      if (slot === 'outer') sizeLabel = sizes.outer.label;
      else if (slot === 'top') sizeLabel = sizes.top.label;
      else if (slot === 'bottom') sizeLabel = sizes.bottom.label;
      else if (slot === 'shoes') sizeLabel = sizes.shoe.label;
      return {
        slot: slot, slotName: D.SLOT_NAMES[slot], brand: brand.name, item: p.label,
        query: brand.name + ' ' + p.query, shape: p.shape,
        colorKey: p.color, colorName: color.name, colorHex: color.hex,
        size: sizeLabel, price: calcPrice(brand.price[slot], p.f),
        image_url: p.image_url || null
      };
    });

    const accs = tpl.acc.map(function (a, ai) {
      const brand = pickAccessoryBrand(a.type, state, lookIdx * 2 + ai, used);
      const swatch = pickAccSwatch(a.type, a.label, seedBase + lookIdx * 3 + ai);
      return {
        slot: 'acc', type: a.type, slotName: ACC_NAMES[a.type] || '액세서리',
        brand: brand.name, item: a.label,
        query: brand.name + ' ' + a.query, shape: a.shape,
        colorName: swatch.name, colorHex: swatch.hex,
        size: '', price: calcPrice(brand.price[a.type], a.f),
        image_url: a.image_url || null
      };
    });

    /* 코디 합계 = 아우터·상의·하의·신발 4피스 기준 (포인트 액세서리는 별도 합계) */
    const lo = pieces.reduce(function (t, x) { return t + x.price[0]; }, 0);
    const hi = pieces.reduce(function (t, x) { return t + x.price[1]; }, 0);
    const accLo = accs.reduce(function (t, x) { return t + x.price[0]; }, 0);
    const accHi = accs.reduce(function (t, x) { return t + x.price[1]; }, 0);
    return { index: lookIdx, title: tpl.title, mood: tpl.mood, pieces: pieces, accs: accs, total: [lo, hi], accTotal: [accLo, accHi] };
  }

  function pickPerfumes(state, count) {
    const list = (TRENDS.perfumes || []).filter(function (pf) { return pf.genders.indexOf(state.g) !== -1; });
    const tier = D.BUDGETS[state.b].tier;
    const tierAdj = D.TIER_ADJ[tier] || [];
    const adj = D.STYLE_ADJ[state.st] || [];
    const scored = list.map(function (pf) {
      let sc = 0;
      if (pf.seasons.indexOf(state.s) !== -1) sc += 400;
      if (pf.tiers.indexOf(tier) !== -1) sc += 300;
      else if (pf.tiers.some(function (t) { return tierAdj.indexOf(t) !== -1; })) sc += 100;
      if (pf.styles.indexOf(state.st) !== -1) sc += 250;
      else if (pf.styles.some(function (s) { return adj.indexOf(s) !== -1; })) sc += 80;
      if (pf.ages.indexOf(state.a) !== -1) sc += 150;
      return { pf: pf, sc: sc };
    });
    scored.sort(function (a, b) { return b.sc - a.sc || (a.pf.id < b.pf.id ? -1 : 1); });
    const out = [];
    scored.forEach(function (x) {
      if (out.length < count && !out.some(function (o) { return o.family === x.pf.family; })) out.push(x.pf);
    });
    scored.forEach(function (x) {
      if (out.length < count && out.indexOf(x.pf) === -1) out.push(x.pf);
    });
    return out;
  }

  function computePicks(state, sizes, used) {
    const out = [];

    /* 신발 */
    const sh = (TRENDS.seasonShoes && TRENDS.seasonShoes[state.s]) || { label: '레더 스니커즈', shape: 'sneaker', color: 'white', f: 1, query: '레더 스니커즈' };
    const shoeBrand = pickClothingBrand('shoes', state, 5, used);
    const shColor = D.COLORS[sh.color] || D.COLORS.black;
    out.push({
      kind: 'item', slot: 'shoes', category: '신발', catEn: 'SHOES', brand: shoeBrand.name, item: sh.label,
      query: shoeBrand.name + ' ' + sh.query, shape: sh.shape, colorName: shColor.name, colorHex: shColor.hex,
      size: sizes.shoe.label, price: calcPrice(shoeBrand.price.shoes, sh.f),
      meta: shColor.name + ' · ' + sizes.shoe.label, note: sizes.shoe.hint,
      platforms: ['coupang', 'musinsa', '29cm'], image_url: sh.image_url || null
    });

    /* 시계 */
    const isSummer = state.s === 'summer';
    const watchLabel = isSummer ? '메탈 손목시계' : '가죽 손목시계';
    const wBrand = pickAccessoryBrand('watch', state, 11, used);
    const wSw = ACC_SWATCHES.watch[isSummer ? 1 : 0];
    out.push({
      kind: 'item', slot: 'acc', category: '시계', catEn: 'WATCH', brand: wBrand.name, item: watchLabel,
      query: wBrand.name + ' ' + watchLabel, shape: 'watch', colorName: wSw.name, colorHex: wSw.hex,
      size: '', price: calcPrice(wBrand.price.watch, isSummer ? 1.1 : 1),
      meta: wSw.name + ' · ' + (isSummer ? '메탈 케이스' : '가죽 스트랩'),
      note: state.st === 'business' ? '출근 룩의 완성은 손목 한 끗' : '어떤 룩에도 자연스럽게 얹히는 데일리 워치',
      platforms: ['coupang', 'musinsa', '29cm']
    });

    /* 가방 */
    let bagLabel = '크로스백', bagShape = 'bag-cross';
    if (state.st === 'business') { bagLabel = '토트백'; bagShape = 'bag-tote'; }
    else if (state.st === 'outdoor') { bagLabel = '백팩'; bagShape = 'bag-backpack'; }
    else if (state.st === 'minimal') { bagLabel = '숄더백'; bagShape = 'bag-shoulder'; }
    const bBrand = pickAccessoryBrand('bag', state, 12, used);
    const bSw = ACC_SWATCHES.bag[(hashStr(state.g + state.st + state.s) + 1) % ACC_SWATCHES.bag.length];
    out.push({
      kind: 'item', slot: 'acc', category: '가방', catEn: 'BAG', brand: bBrand.name, item: bagLabel,
      query: bBrand.name + ' ' + bagLabel, shape: bagShape, colorName: bSw.name, colorHex: bSw.hex,
      size: '', price: calcPrice(bBrand.price.bag, 1),
      meta: bSw.name + ' · ' + ({ business: 'A4 노트북 수납', outdoor: '경량 데일리 백팩' }[state.st] || '데일리 사이즈'),
      note: '휴대폰·지갑·보조배터리까지 들어가는 실용 사이즈',
      platforms: ['coupang', 'musinsa', '29cm']
    });

    /* 액세서리 (머플러 / 벨트 / 모자) */
    let accType, accLabel, accShape;
    if (state.s === 'winter') { accType = 'scarf'; accLabel = '캐시미어 머플러'; accShape = 'scarf'; }
    else if (state.s === 'summer') {
      if (state.st === 'minimal' || state.st === 'business') { accType = 'belt'; accLabel = '가죽 벨트'; accShape = 'belt'; }
      else { accType = 'hat'; accLabel = '볼캡'; accShape = 'cap'; }
    } else {
      if (state.st === 'minimal' || state.st === 'business') { accType = 'belt'; accLabel = '가죽 벨트'; accShape = 'belt'; }
      else { accType = 'hat'; accLabel = '볼캡'; accShape = 'cap'; }
    }
    const aBrand = pickAccessoryBrand(accType, state, 13, used);
    const aSw = pickAccSwatch(accType, accLabel, hashStr(state.a + state.s + accType));
    out.push({
      kind: 'item', slot: 'acc', category: ACC_NAMES[accType], catEn: accType.toUpperCase(), brand: aBrand.name, item: accLabel,
      query: aBrand.name + ' ' + accLabel, shape: accShape, colorName: aSw.name, colorHex: aSw.hex,
      size: '', price: calcPrice(aBrand.price[accType], 1),
      meta: aSw.name + ' · ' + (accType === 'scarf' ? '보온 + 포인트' : accType === 'belt' ? '허리선 정리' : '모자로 완성하는 실루엣'),
      note: state.s === 'winter' ? '겨울 아우터의 칼라를 살려 주는 머플러' : '작은 포인트로 룩의 완성도를 올려 주는 아이템',
      platforms: ['coupang', 'musinsa', '29cm']
    });

    /* 향수 2종 */
    pickPerfumes(state, 2).forEach(function (pf) {
      out.push({
        kind: 'perfume', slot: 'perfume', category: '향수', catEn: 'PERFUME', brand: pf.brand, item: pf.name,
        query: pf.query, shape: pf.family, colorName: pf.family, colorHex: '#b9772f',
        size: '', price: pf.price,
        meta: pf.family + ' · ' + pf.notes, note: pf.note,
        platforms: ['oliveyoung', 'coupang']
      });
    });

    return out;
  }

  function computeHighEnd(state) {
    const list = TRENDS.highend || [];
    const adj = D.STYLE_ADJ[state.st] || [];
    const scored = list.filter(function (h) { return h.genders.indexOf(state.g) !== -1; }).map(function (h) {
      let sc = 0;
      if (h.seasons.indexOf(state.s) !== -1) sc += 300;
      if (h.styles.indexOf(state.st) !== -1) sc += 250;
      else if (h.styles.some(function (s) { return adj.indexOf(s) !== -1; })) sc += 80;
      if (h.ages.indexOf(state.a) !== -1) sc += 150;
      return { h: h, sc: sc };
    });
    scored.sort(function (a, b) { return b.sc - a.sc || (a.h.id < b.h.id ? -1 : 1); });
    return scored.slice(0, state.b === 'upgrade' ? 3 : 2).map(function (x) { return x.h; });
  }

  function computeResult(state) {
    const sizes = computeSizes(state);
    const tips = buildTips(state, sizes);
    const used = new Set();
    const looks = [0, 1, 2].map(function (i) { return computeLook(state, sizes, i, used); });
    const picks = computePicks(state, sizes, used);
    const highend = computeHighEnd(state);
    return { state: state, sizes: sizes, tips: tips, looks: looks, picks: picks, highend: highend };
  }

  /* ─────────────────────────────────────────────
   * 렌더링
   * ───────────────────────────────────────────── */
  function artBlock(imageUrl, slot, shape, hex, alt) {
    const ph = imageUrl ? ' has-photo' : '';
    const img = imageUrl
      ? '<img class="art-img" src="' + esc(imageUrl) + '" alt="' + esc(alt) + '" loading="lazy" decoding="async">'
      : '';
    return '<div class="item-art' + ph + '">' + img + ART.artSVG(slot, shape, hex) + '</div>';
  }

  function marketLinks(platforms, query, state, name, compact) {
    return '<div class="buy-row">' + platforms.map(function (pf, i) {
      const url = marketplaceUrl(pf, query, state);
      const lbl = PLATFORM_LABELS[pf];
      let text;
      if (compact) text = lbl;
      else text = i === 0 ? lbl + '에서 찾기' : lbl;
      const cls = i === 0 ? 'buy buy-main' : 'buy';
      return '<a class="' + cls + '" href="' + esc(url) + '" target="_blank" rel="noopener noreferrer" aria-label="' +
        esc(name + ' ' + lbl + '에서 찾기') + '">' + esc(text) + ' <span aria-hidden="true">↗</span></a>';
    }).join('') + '</div>';
  }

  function swatchHTML(hex) {
    return '<svg class="swatch" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><circle cx="8" cy="8" r="6.5" fill="' +
      esc(hex) + '" stroke="rgba(0,0,0,.2)" stroke-width="1"/></svg>';
  }

  function itemCardHTML(p, state, small) {
    const alt = p.brand + ' ' + p.item;
    const metaBits = [];
    metaBits.push(swatchHTML(p.colorHex) + '<span>' + esc(p.colorName) + '</span>');
    if (p.size) metaBits.push('<span class="dot-sep" aria-hidden="true">·</span><span>' + esc(p.size) + '</span>');
    return '<article class="item-card' + (small ? ' is-acc' : '') + '">' +
      '<div class="item-frame">' + artBlock(p.image_url, p.slot, p.shape, p.colorHex, alt) +
      '<span class="item-slot">' + esc(p.slotName) + '</span></div>' +
      '<div class="item-body">' +
      '<p class="item-brand">' + esc(p.brand) + '</p>' +
      '<h4 class="item-name">' + esc(p.item) + '</h4>' +
      '<p class="item-meta">' + metaBits.join('') + '</p>' +
      '<p class="item-price">' + esc(fmtRange(p.price)) + '</p>' +
      marketLinks(['coupang', 'musinsa', '29cm'], p.query, state, alt, false) +
      '</div></article>';
  }

  function lookHTML(look, state) {
    const pal = [];
    look.pieces.concat(look.accs).forEach(function (p) { if (pal.indexOf(p.colorHex) === -1) pal.push(p.colorHex); });
    const dots = pal.slice(0, 6).map(function (hx) {
      return '<svg class="palette-dot" viewBox="0 0 12 12" aria-hidden="true" focusable="false"><circle cx="6" cy="6" r="5" fill="' + esc(hx) + '" stroke="rgba(0,0,0,.18)" stroke-width="1"/></svg>';
    }).join('');
    return '<article class="look-card">' +
      '<header class="look-head">' +
      '<div class="look-title"><span class="look-no">' + ('0' + (look.index + 1)) + '</span>' +
      '<div><h4 class="look-name">' + esc(look.title) + '</h4><p class="look-mood">' + esc(look.mood) + '</p></div></div>' +
      '<div class="look-meta"><span class="look-total">4피스 총 예상 <strong>' + esc(fmtRange(look.total)) + '</strong></span>' +
      '<span class="look-palette" aria-hidden="true">' + dots + '</span></div>' +
      '</header>' +
      '<div class="pieces">' + look.pieces.map(function (p) { return itemCardHTML(p, state, false); }).join('') + '</div>' +
      '<div class="acc-block"><div class="acc-title"><p><span class="acc-en">POINT ITEMS</span>포인트 액세서리</p>' +
      '<span class="acc-note">2개 · 별도 합계 ' + esc(fmtRange(look.accTotal)) + '</span></div>' +
      '<div class="acc-grid">' + look.accs.map(function (p) { return itemCardHTML(p, state, true); }).join('') + '</div></div>' +
      '</article>';
  }

  function pickCardHTML(p, state) {
    const alt = p.brand + ' ' + p.item;
    let art;
    if (p.kind === 'perfume') art = ART.perfumeArt(p.shape);
    else art = ART.artSVG(p.slot, p.shape, p.colorHex);
    return '<article class="pick-card">' +
      '<div class="item-frame pick-frame"><div class="item-art' + (p.image_url ? ' has-photo' : '') + '">' +
      (p.image_url ? '<img class="art-img" src="' + esc(p.image_url) + '" alt="' + esc(alt) + '" loading="lazy" decoding="async">' : '') +
      art + '</div><span class="item-slot">' + esc(p.catEn) + '</span></div>' +
      '<div class="pick-body">' +
      '<p class="pick-cat">' + esc(p.category) + ' · ' + esc(p.brand) + '</p>' +
      '<h4 class="pick-name">' + esc(p.item) + '</h4>' +
      '<p class="pick-meta">' + esc(p.meta) + '</p>' +
      '<p class="pick-note">' + esc(p.note) + '</p>' +
      '<p class="item-price">' + esc(fmtRange(p.price)) + '</p>' +
      marketLinks(p.platforms, p.query, state, alt, false) +
      '</div></article>';
  }

  function highEndHTML(list, state) {
    if (!list || !list.length) return '';
    const items = list.map(function (h, i) {
      return '<li class="highend-item">' +
        '<span class="highend-no">' + ('0' + (i + 1)) + '</span>' +
        '<div class="highend-info">' +
        '<p class="highend-brand">' + esc(h.brand) + ' <span>· ' + esc(h.category) + '</span></p>' +
        '<h4 class="highend-name">' + esc(h.item) + '</h4>' +
        '<p class="highend-note">' + esc(h.note) + ' <span class="highend-price">' + esc(h.price) + '</span></p>' +
        '</div>' +
        '<div class="highend-links">' + marketLinks(h.platforms, h.query, state, h.brand + ' ' + h.item, true) + '</div>' +
        '</li>';
    }).join('');
    return '<aside class="highend-card" aria-label="명품 하이엔드 한 끗 픽">' +
      '<div class="highend-head">' +
      '<p class="overline overline-light">HIGH-END EDIT</p>' +
      '<h3>명품·하이엔드 한 끗 픽</h3>' +
      '<p>' + (state.b === 'upgrade'
        ? '업그레이드 예산에 맞춰 한 벌에 한두 개만 더해도 룩의 격이 달라지는 아이템을 골랐어요.'
        : '업그레이드 예산(30만원+)을 고른 날엔 이런 한 끗도 어울려요. 지금은 가볍게 미리 보기.') +
      '</p></div>' +
      '<ul class="highend-list">' + items + '</ul>' +
      '<p class="highend-foot">명품 셀렉트숍의 일반 검색 링크입니다. 현재는 제휴 수수료가 없으며, 제휴 승인 시 발급 링크로 교체됩니다.</p>' +
      '</aside>';
  }

  function sizeCardHTML(res) {
    const sz = res.sizes;
    return '<div class="size-card">' +
      '<div class="size-head">' +
      '<p class="overline">SIZE FIT — 참고용 추정치</p>' +
      '<h3>추천 사이즈 <span class="fit-badge">' + esc(sz.badge) + '</span></h3>' +
      '<p class="size-summary">' + esc(D.GENDERS[sz.g].name) + ' · ' + esc(D.AGES[sz.age].name) + ' · ' + sz.h + 'cm / ' + sz.w + 'kg · 일반 체형 기준</p>' +
      '</div>' +
      '<div class="size-grid">' +
      '<div class="size-cell"><span class="size-no">01</span><span class="slot-tag">아우터</span>' +
      '<strong class="size-big">' + esc(sz.outer.label) + '</strong>' +
      '<p class="size-spec">가슴둘레 ' + sz.outer.chest + 'cm · 어깨 ' + sz.outer.shoulder + 'cm · 총장 ' + sz.outer.length + 'cm</p>' +
      '<p class="size-hint">이너 레이어 여유 포함 · 소매 ' + sz.outer.sleeve + 'cm</p></div>' +
      '<div class="size-cell"><span class="size-no">02</span><span class="slot-tag">상의</span>' +
      '<strong class="size-big">' + esc(sz.top.label) + '</strong>' +
      '<p class="size-spec">가슴둘레 ' + sz.top.chest + 'cm · 어깨 ' + sz.top.shoulder + 'cm · 총장 ' + sz.top.length + 'cm</p>' +
      '<p class="size-hint">소매 ' + sz.top.sleeve + 'cm 기준</p></div>' +
      '<div class="size-cell"><span class="size-no">03</span><span class="slot-tag">하의</span>' +
      '<strong class="size-big">' + esc(sz.bottom.label) + '</strong>' +
      '<p class="size-spec">허리 ' + sz.bottom.waistCm + 'cm · 권장 총장 ' + sz.bottom.pantsLen + 'cm</p>' +
      '<p class="size-hint">' + esc(sz.bottom.hint) + '</p></div>' +
      '<div class="size-cell"><span class="size-no">04</span><span class="slot-tag">신발</span>' +
      '<strong class="size-big">' + esc(sz.shoe.label) + '</strong>' +
      '<p class="size-spec">' + sz.h + 'cm 기준 일반 신발 사이즈</p>' +
      '<p class="size-hint">' + esc(sz.shoe.hint) + '</p></div>' +
      '</div>' +
      '<ol class="tips-list">' + res.tips.map(function (t) {
        return '<li class="tip"><span class="tip-k">' + esc(t.k) + '</span><p>' + esc(t.t) + '</p></li>';
      }).join('') + '</ol>' +
      '<p class="disclaimer">일반 체형 기준 참고용 추정치이며 브랜드별 실측 차가 있습니다. 정확한 사이즈는 브랜드 상세페이지의 실측표를 확인하세요.</p>' +
      '</div>';
  }

  /* 선택한 성별·스타일·계절에 가장 맞는 룩북 1컷 선택 */
  function pickLookbook(state) {
    if (!LOOKBOOK.length || !state) return null;
    const bySeason = LOOKBOOK.filter(function (e) { return (e.seasons || []).indexOf(state.s) !== -1; });
    let pool = bySeason.filter(function (e) { return (e.gender || []).indexOf(state.g) !== -1; });
    if (!pool.length) pool = bySeason.filter(function (e) { return (e.gender || []).indexOf('u') !== -1; });
    if (!pool.length) pool = bySeason.slice();
    if (!pool.length) pool = LOOKBOOK.slice();
    function covers(e) { return (e.styles || []).concat(e.near || []).indexOf(state.st) !== -1; }
    const hit = pool.filter(covers)[0] || pool[0];
    const exact = (hit.gender || []).indexOf(state.g) !== -1 &&
      (hit.styles || []).indexOf(state.st) !== -1 &&
      (hit.seasons || []).indexOf(state.s) !== -1;
    return { item: hit, exact: exact, index: LOOKBOOK.indexOf(hit) + 1, total: LOOKBOOK.length };
  }

  function lookbookHTML(state, seasonName) {
    const lb = pickLookbook(state);
    if (!lb) return '';
    const e = lb.item;
    const num = (lb.index < 10 ? '0' : '') + lb.index;
    const dots = (e.palette || []).map(function (p) {
      return '<svg class="lb-dot" viewBox="0 0 14 14" aria-hidden="true" focusable="false"><circle cx="7" cy="7" r="6" fill="' + esc(p[0]) +
        '" stroke="rgba(0,0,0,.18)" stroke-width="1"><title>' + esc(p[1] || '') + '</title></circle></svg>';
    }).join('');
    const pieces = (e.items || []).map(function (it, i) {
      return '<li><span class="lb-no">' + ('0' + (i + 1)) + '</span><span>' + esc(it) + '</span></li>';
    }).join('');
    const sel = [D.GENDERS[state.g].name, D.STYLES[state.st].name, seasonName].join(' · ');
    const fitNote = lb.exact
      ? ''
      : '<p class="lookbook-fitnote">지금 선택(' + esc(sel) + ')과 정확히 같은 룩북 컷이 아직 없어, 가장 가까운 대표 컷을 보여 드려요. 시즌·스타일별 룩북은 계속 추가됩니다.</p>';
    return '<figure class="lookbook-block" data-lookbook="' + esc(e.id) + '">' +
      '<div class="lookbook-media">' +
      '<div class="lookbook-frame">' +
      '<img class="lookbook-img" src="' + esc(e.file) + '" width="800" height="1000" alt="' + esc(e.alt || e.title) + '" decoding="async">' +
      '<span class="lookbook-badge">AI 생성 이미지 · ' + num + ' / ' + ('0' + lb.total).slice(-2) + '</span>' +
      '</div>' +
      '<figcaption class="lookbook-notice">' + esc(LOOKBOOK_NOTICE) + '</figcaption>' +
      '</div>' +
      '<div class="lookbook-body">' +
      '<p class="overline">LOOKBOOK — AI EDITORIAL</p>' +
      '<h3 class="lookbook-title">' + esc(e.title) + '</h3>' +
      '<p class="lookbook-cap">' + esc(e.caption) + '</p>' +
      '<ul class="lookbook-pieces" aria-label="대표 룩 구성">' + pieces + '</ul>' +
      (dots ? '<p class="lookbook-palette"><span class="overline">PALETTE</span>' + dots + '</p>' : '') +
      fitNote +
      '</div>' +
      '</figure>';
  }

  function renderResult(res) {
    const el = document.getElementById('result');
    if (!el) return;
    const st = res.state;
    const seasonName = (TRENDS.seasonLabels && TRENDS.seasonLabels[st.s]) || D.SEASONS[st.s].name;
    const seasonNote = (TRENDS.seasonNotes && TRENDS.seasonNotes[st.s]) || '';
    const edition = (TRENDS.meta && TRENDS.meta.editionBySeason && TRENDS.meta.editionBySeason[st.s]) || '';

    el.innerHTML =
      '<div class="result-mast">' +
      '<div class="result-mast-copy">' +
      '<p class="overline">THE EDIT — ' + esc(edition) + '</p>' +
      '<h2>' + esc(D.GENDERS[st.g].name + ' ' + D.AGES[st.a].name + ' · ' + D.STYLES[st.st].name + ' · ' + seasonName) + '</h2>' +
      '<p class="result-summary">' + st.h + 'cm · ' + st.w + 'kg · ' + esc(D.FITS[st.f].name) + ' 선호 · ' + esc(D.BUDGETS[st.b].name) + ' 예산(' + esc(D.BUDGETS[st.b].range) + ')</p>' +
      '</div>' +
      '<div class="result-actions">' +
      '<button type="button" class="btn-ghost" id="copy-link">내 코디 결과 링크 복사</button>' +
      '<a class="btn-ghost" href="#form">입력 다시 하기</a>' +
      '</div>' +
      '</div>' +
      lookbookHTML(st, seasonName) +
      sizeCardHTML(res) +
      '<section class="looks-block" aria-labelledby="looks-title">' +
      '<header class="block-head"><span class="mast-no">02</span><div>' +
      '<p class="overline">STYLE RECIPE</p><h3 id="looks-title">요즘 유행 브랜드 코디 3세트</h3>' +
      '<p class="block-desc">아우터·상의·하의·신발 4피스에 포인트 액세서리 2개까지. 예상 가격은 일반 판매가 기준 추정치입니다.</p>' +
      '</div></header>' +
      '<div class="looks stagger">' + res.looks.map(function (l) { return lookHTML(l, st); }).join('') + '</div>' +
      '</section>' +
      '<section class="picks-block" aria-labelledby="picks-title">' +
      '<header class="block-head"><span class="mast-no">03</span><div>' +
      '<p class="overline">THE FINISHING TOUCH</p><h3 id="picks-title">이 착장을 완성하는 추천템</h3>' +
      '<p class="block-desc">' + esc(seasonNote) + ' 신발 · 시계 · 가방 · 액세서리 · 향수까지 계절·성별·연령·스타일에 맞춰 골랐습니다.</p>' +
      '</div></header>' +
      '<div class="picks-grid stagger">' + res.picks.map(function (p) { return pickCardHTML(p, st); }).join('') + '</div>' +
      highEndHTML(res.highend, st) +
      '</section>' +
      '<div class="result-foot">' +
      '<p class="notice-inline" id="affiliate-notice">' + esc(affiliateNoticeText()) + '</p>' +
      '<button type="button" class="btn-ghost" id="copy-link-bottom">내 코디 결과 링크 복사</button>' +
      '</div>';

    el.hidden = false;

    /* 사진 로드 실패 시 자체 SVG 일러스트로 폴백 */
    el.querySelectorAll('img.art-img').forEach(function (img) {
      img.addEventListener('error', function () {
        const holder = img.parentElement;
        if (holder) holder.classList.remove('has-photo');
        img.remove();
      });
    });

    /* 룩북 이미지 로드 실패 시 블록째 숨김 (깨진 이미지 노출 방지) */
    const lbImg = el.querySelector('img.lookbook-img');
    if (lbImg) {
      lbImg.addEventListener('error', function () {
        const block = el.querySelector('.lookbook-block');
        if (block) block.remove();
      });
    }

    /* 링크 복사 */
    ['copy-link', 'copy-link-bottom'].forEach(function (id) {
      const b = document.getElementById(id);
      if (b) b.addEventListener('click', copyShareLink);
    });
  }

  function copyShareLink() {
    if (!currentState) return;
    const url = location.origin + location.pathname + buildQuery(currentState) + '#result';
    function done(ok) {
      showToast(ok ? '코디 결과 링크를 복사했어요. 카톡·인스타·스레드에 붙여 넣어 공유하세요.' : '주소창의 링크를 복사해 주세요.');
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(url).then(function () { done(true); }, function () { legacyCopy(url, done); });
    } else {
      legacyCopy(url, done);
    }
  }
  function legacyCopy(text, done) {
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.className = 'visually-hidden';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      document.body.removeChild(ta);
      done(!!ok);
    } catch (e) { done(false); }
  }
  let toastTimer = null;
  function showToast(msg) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.textContent = msg;
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { el.classList.remove('show'); }, 3200);
  }

  /* ─────────────────────────────────────────────
   * 폼·탭·테마 바인딩
   * ───────────────────────────────────────────── */
  function applyState(state) {
    currentState = state;
    ['g', 'a', 'f', 'st', 's', 'b'].forEach(function (name) {
      const el = document.querySelector('input[name="' + name + '"][value="' + state[name] + '"]');
      if (el) el.checked = true;
    });
    const hNum = document.getElementById('h-num'), hRange = document.getElementById('h-range');
    const wNum = document.getElementById('w-num'), wRange = document.getElementById('w-range');
    if (hNum) hNum.value = state.h;
    if (hRange) hRange.value = state.h;
    if (wNum) wNum.value = state.w;
    if (wRange) wRange.value = state.w;
  }

  function readStateFromInputs() {
    function radioVal(name, fallback) {
      const el = document.querySelector('input[name="' + name + '"]:checked');
      return el ? el.value : fallback;
    }
    const hRaw = parseInt((document.getElementById('h-num') || {}).value, 10);
    const wRaw = parseInt((document.getElementById('w-num') || {}).value, 10);
    return sanitizeState({
      g: radioVal('g', 'm'),
      a: radioVal('a', '30'),
      h: isNaN(hRaw) ? 172 : hRaw,
      w: isNaN(wRaw) ? 65 : wRaw,
      f: radioVal('f', 'regular'),
      st: radioVal('st', 'daily'),
      s: radioVal('s', detectSeason()),
      b: radioVal('b', 'basic')
    });
  }

  function syncSeasonUI() {
    const s = currentState ? currentState.s : detectSeason();
    const ed = (TRENDS.meta && TRENDS.meta.editionBySeason && TRENDS.meta.editionBySeason[s]) || '';
    const edText = document.getElementById('edition-text');
    const strip = document.getElementById('edition-strip-text');
    if (edText) edText.textContent = ed;
    if (strip) strip.textContent = ed;
    const hint = document.getElementById('season-hint');
    if (hint) {
      const auto = detectSeason();
      const month = new Date().getMonth() + 1;
      hint.textContent = s === auto
        ? '현재 계절(' + month + '월) 자동 선택됨'
        : ((TRENDS.seasonLabels && TRENDS.seasonLabels[s]) || '') + ' 시즌 미리보기';
    }
    const kw = document.getElementById('keyword-row');
    if (kw) {
      const list = (TRENDS.seasonKeywords && TRENDS.seasonKeywords[s]) || [];
      kw.innerHTML = list.map(function (k) { return '<li>#' + esc(k) + '</li>'; }).join('');
    }
  }

  let liveTimer = null;
  function liveUpdate() {
    const resultEl = document.getElementById('result');
    if (!resultEl || resultEl.hidden) return;
    clearTimeout(liveTimer);
    liveTimer = setTimeout(function () {
      currentState = readStateFromInputs();
      resultEl.setAttribute('data-live', '1');
      renderResult(computeResult(currentState));
      saveState(currentState);
      history.replaceState(null, '', buildQuery(currentState));
      syncSeasonUI();
    }, 70);
  }

  /* 단일 SITE_URL 설정으로 canonical·og:url 동기화 (도메인 연결 시 config.js만 교체) */
  function syncSiteUrl() {
    const cfg = window.YOZM_CONFIG;
    if (!cfg || !cfg.SITE_URL) return;
    const base = String(cfg.SITE_URL).replace(/\/$/, '');
    const path = location.pathname === '/' ? '/' : location.pathname;
    const canonical = document.querySelector('link[rel="canonical"]');
    if (canonical) canonical.setAttribute('href', base + path);
    const og = document.querySelector('meta[property="og:url"]');
    if (og) og.setAttribute('content', base + path);
    document.querySelectorAll('meta[name="twitter:url"]').forEach(function (m) { m.setAttribute('content', base + path); });
  }

  function initTheme() {
    const btn = document.getElementById('theme-toggle');
    function apply(t) {
      document.documentElement.setAttribute('data-theme', t);
      if (btn) {
        btn.setAttribute('aria-label', t === 'dark' ? '라이트 모드로 전환' : '다크 모드로 전환');
        btn.setAttribute('aria-pressed', t === 'dark' ? 'true' : 'false');
      }
    }
    let saved = null;
    try { saved = localStorage.getItem(THEME_KEY); } catch (e) { /* ignore */ }
    const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    apply(saved === 'dark' || saved === 'light' ? saved : (prefersDark ? 'dark' : 'light'));
    if (btn) {
      btn.addEventListener('click', function () {
        const now = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
        apply(now);
        try { localStorage.setItem(THEME_KEY, now); } catch (e) { /* ignore */ }
      });
    }
  }

  function bindEvents() {
    const form = document.getElementById('pref-form');
    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      currentState = readStateFromInputs();
      const el0 = document.getElementById('result');
      if (el0) el0.removeAttribute('data-live');
      renderResult(computeResult(currentState));
      saveState(currentState);
      history.replaceState(null, '', buildQuery(currentState));
      syncSeasonUI();
      const el = document.getElementById('result');
      const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      el.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth', block: 'start' });
    });

    /* 라디오 변경 → 시즌 UI 동기화 + 결과가 열려 있으면 즉시 재계산 */
    document.querySelectorAll('input[type="radio"][name="g"], input[type="radio"][name="a"], input[type="radio"][name="f"], input[type="radio"][name="st"], input[type="radio"][name="s"], input[type="radio"][name="b"]').forEach(function (r) {
      r.addEventListener('change', function () {
        currentState = readStateFromInputs();
        syncSeasonUI();
        liveUpdate();
      });
    });

    /* 키·몸무게: 슬라이더 ↔ 숫자 입력 동기화 */
    function bindMeasure(key) {
      const num = document.getElementById(key + '-num');
      const range = document.getElementById(key + '-range');
      const min = parseInt(range.min, 10), max = parseInt(range.max, 10);
      if (!num || !range) return;
      range.addEventListener('input', function () {
        num.value = range.value;
        liveUpdate();
      });
      num.addEventListener('input', function () {
        const v = parseInt(num.value, 10);
        if (!isNaN(v) && v >= min && v <= max) range.value = v;
        liveUpdate();
      });
      num.addEventListener('change', function () {
        let v = parseInt(num.value, 10);
        if (isNaN(v)) v = key === 'h' ? 172 : 65;
        v = clamp(v, min, max);
        num.value = v;
        range.value = v;
        liveUpdate();
      });
    }
    bindMeasure('h');
    bindMeasure('w');
  }

  /* ─────────────────────────────────────────────
   * 시작
   * ───────────────────────────────────────────── */
  function initApp() {
    const saved = readSaved();
    const fromQuery = parseQuery();
    const initial = fromQuery || saved || Object.assign({}, DEFAULT_STATE, { s: detectSeason() });
    applyState(initial);
    bindEvents();
    syncSeasonUI();
    const notice = document.getElementById('affiliate-notice-foot');
    if (notice) notice.textContent = affiliateNoticeText();
    if (fromQuery) {
      currentState = fromQuery;
      renderResult(computeResult(fromQuery));
      if (location.hash === '#result') {
        const el = document.getElementById('result');
        setTimeout(function () { el.scrollIntoView({ block: 'start' }); }, 60);
      }
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    initTheme();
    syncSiteUrl();
    if (!D || !ART) return; // 부가 페이지: 테마 토글만 동작
    if (!document.getElementById('pref-form')) return;
    loadTrends().then(initApp);
  });

  /* 검증·확장용 공개 핸들 (테스트 스크립트에서 전체 조합 점검) */
  window.YOZM_APP = {
    computeResult: computeResult,
    renderResult: renderResult,
    pickLookbook: pickLookbook,
    computeSizes: computeSizes,
    sanitizeState: sanitizeState,
    buildQuery: buildQuery,
    detectSeason: detectSeason,
    setTrendsForTest: function (t) { TRENDS = t; },
    getTrends: function () { return TRENDS; },
    AFFILIATE_CONFIG: AFFILIATE_CONFIG,
    AFFILIATE_MAP: AFFILIATE_MAP,
    marketplaceUrl: marketplaceUrl,
    supportCount: { gender: 3, age: 5, style: 5, season: 3, budget: 3, fit: 4 }
  };
})();
