/* 요즘룩 — 브라우저 로컬 추천 엔진 & UI
 * - 서버 전송 0%: 모든 계산·저장(localStorage 선택)은 브라우저 안에서만.
 * - 외부 스크립트·분석·광고 0건.
 * - 제휴(어필리에이트) 전환 슬롯: AFFILIATE_CONFIG / AFFILIATE_MAP
 */
(function () {
  'use strict';

  const D = window.YOZM_DATA;
  const ART = window.YOZM_ART || null;

  /* v3 룩북 카탈로그 — /assets/catalog_v3.json (경로·공지 설정은 assets/config.js) */
  const CFG = window.YOZM_CONFIG || {};
  const LOOKBOOK_NOTICE = CFG.LOOKBOOK_NOTICE || 'AI 스타일 참고 이미지 · 실제 판매 상품과 색상·디테일이 다를 수 있음';

  /* ─────────────────────────────────────────────
   * 제휴(어필리에이트) 전환 슬롯
   *  - Phase 13(v20 · 2026-12-28): 쿠팡 파트너스(AF8094267) 연동.
   *  - v21(2026-12-28): 단품 오매칭 직접 링크를 없애고, AI 코디 이미지 기준 검색어(item.search_query)로 검색 버튼을 통일.
   *  - v26(2026-12-29): 판매처를 쿠팡 파트너스 단독으로 마무리 — 상품 행·바구니 버튼은
   *    '쿠팡 비슷한 옷 찾기'(쿠팡 파트너스 추적 링크 · sponsored) 1종만 남깁니다.
   *  - 2024년 12월 개정 공정위 추천·보증심사 지침에 따라 상단 안내 바·룩 드로어·바구니 드로어의 상품 목록 바로 위에
   *    쿠팡 파트너스 단독 대가성 문구를 표시합니다.
   *  - 그 외 제휴: AFFILIATE_MAP[platform][검색어] = '발급받은 제휴 링크' 를 넣고 platforms[platform].on = true 로 교체.
   * ───────────────────────────────────────────── */
  const COUPANG_PARTNER_TAG = 'AF8094267';
  const COUPANG_DISCLOSURE = '이 사이트는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.';
  const SEARCH_NOTICE = 'AI 코디 이미지 기준 비슷한 스타일 검색 결과로 연결됩니다.';
  /* v26: 상품 행 구매 버튼 1종 — 쿠팡 비슷한 옷 찾기(기본·검정 강조 · 쿠팡 파트너스 추적 링크) */
  const BUY_STORES = [
    { key: 'coupang', label: '쿠팡 비슷한 옷 찾기', rel: 'noopener noreferrer sponsored' }
  ];
  const AFFILIATE_CONFIG = {
    enabled: true,
    /* 정확 상품 딥링크(product_url) 제휴 래핑 스위치 — 승인 후 deepLink:true + AFFILIATE_MAP.deeplink[원본 URL] = '제휴 링크' */
    deepLink: false,
    platforms: {
      coupang: { label: '쿠팡', on: true },
      oliveyoung: { label: '올리브영', on: false },
      mytheresa: { label: 'Mytheresa', on: false },
      yoox: { label: 'YOOX', on: false }
    }
  };

  const AFFILIATE_MAP = {
    coupang: {
      /* 예) '겨울 숏패딩': '<쿠팡 파트너스 승인 후 발급받은 제휴 링크>' */
    },
    oliveyoung: {
      /* 올리브영 제휴(제휴 마케팅) 승인 후 발급 링크 */
    },
    mytheresa: {
      /* Mytheresa 어필리에이트 승인 후 발급 링크 */
    },
    yoox: {
      /* YOOX 어필리에이트 승인 후 발급 링크 */
    },
    /* v3 정확 상품 딥링크용: AFFILIATE_MAP.deeplink['https://example.com/products/123'] = '발급받은 제휴 링크' */
    deeplink: {}
  };

  const PLATFORM_LABELS = {
    coupang: '쿠팡',
    oliveyoung: '올리브영', mytheresa: 'Mytheresa', yoox: 'YOOX'
  };

  /* 확인된 검색 URL — 쿠팡은 쿠팡 파트너스(AF8094267) 추적 링크 (src·spec·addtag·ctag·lptag·pageType·pageValue·redirect) */
  const SEARCH_URL = {
    coupang: function (q) {
      const e = encodeURIComponent(q);
      return 'https://www.coupang.com/np/search?q=' + e + '&src=1139000&spec=10799999&addtag=200&ctag=' + e +
        '&lptag=' + COUPANG_PARTNER_TAG + '&pageType=SEARCH&pageValue=' + e + '&redirect=landing';
    },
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

  /* 정확 상품 딥링크 — 제휴 승인 전에는 catalog 의 product_url 그대로, 승인 후에는 deeplink 매핑으로 교체 */
  function productUrlFor(item) {
    const url = item && item.product_url;
    if (!url) return null;
    if (AFFILIATE_CONFIG.enabled && AFFILIATE_CONFIG.deepLink) {
      const map = AFFILIATE_MAP.deeplink || {};
      if (map[url]) return map[url];
    }
    return url;
  }

  function affiliateNoticeText() {
    const on = Object.keys(AFFILIATE_CONFIG.platforms).filter(function (k) {
      return AFFILIATE_CONFIG.enabled && AFFILIATE_CONFIG.platforms[k].on;
    });
    if (!on.length) {
      return '현재 모든 구매 링크는 제휴 수수료가 없는 일반 상품 링크·검색 링크입니다.';
    }
    if (on.indexOf('coupang') !== -1) {
      return COUPANG_DISCLOSURE;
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
      platforms: ['coupang'], image_url: sh.image_url || null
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
      platforms: ['coupang']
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
      platforms: ['coupang']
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
      platforms: ['coupang']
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
   * v3 UI — 16컷 럭셔리 에디토리얼 룩북 · 성별/연령/컨셉 필터
   *   · 룩북 사진: /assets/lookbook/ (AI 스타일 참고 이미지 16컷 · 4:5)
   *   · 상품 데이터: /assets/catalog_v3.json (16룩 × 실제 상품 142개)
   *   · 필터: 성별(전체·남성·여성) · 연령(전체·키즈·10대·20대·30대·40대+) · 컨셉(전체·데일리·미니멀·비즈니스·클래식)
   *     - 상단 인라인 바의 성별·연령과 필터가 하나의 상태로 묶여 있어 항상 엄격하게 같은 결과를 보여 줍니다.
   *   · 상세 드로어: 기본 4종(아우터·상의·하의·신발) 아이템 구성 + 왼쪽 컬럼 룩 이미지 3컷(전신 · 상의 디테일 · 하의·슈즈 클로즈업)
   *     - v28: 선택 아이템 체크박스 섹션 제거 — 보유 이미지가 룩당 1장(800×1000)이므로 같은 원본을 CSS 크롭(object-position/transform)으로 3컷 구성, 클릭 시 라이트박스로 크게 보기.
   *     - v22: 구 참고 상품 브랜드·모델명·예상가는 표시하지 않고 AI 이미지 기준 아이템명(search_desc)만 보여 줍니다.
   *     - 각 아이템은 catalog 의 product_url 로 정확히 연결(새 탭), 없으면 exact_search_query 로 정확 검색.
   *   · 개인 정보(성별·연령·키·몸무게·핏)는 브라우저에만 저장됩니다.
   * ───────────────────────────────────────────── */
  const PROFILE_KEY = 'yozm.profile.v3';
  const CATALOG_URL = CFG.CATALOG_URL || '/assets/catalog_v3.json';

  const GENDER_LABEL = { m: '남성', f: '여성', u: '전체' };
  const GENDER_FULL = { m: '남성', f: '여성', u: '전체' };
  const AGE_LABEL = { all: '전체', kids: '키즈', '10': '10대 (14세~)', '20': '20대', '30': '30대', '40': '40대+' };
  const AGE_KEYS = ['all', 'kids', '10', '20', '30', '40'];
  const AGE_FROM_GROUP = { '키즈': 'kids', '키즈(10대 이하)': 'kids', '10대': '10', '20대': '20', '30대': '30', '40대': '40', '40대+': '40' }; /* Phase 11: 40대 신규 그룹 → 40대+ 필터 키 40 */
  const AGE_NUM = { all: 30, kids: 8, '10': 15, '20': 20, '30': 30, '40': 40 };
  /* v24: 검색창에 '20대 180'·'20대 180cm'·'키 180'처럼 연령·키를 공백으로 쳐도 해석 (문자열 검색으로 키즈가 섞이지 않게) */
  const SEARCH_AGE_TOKEN = { '키즈': 'kids', '아동': 'kids', '아이': 'kids', '10대': '10', '20대': '20', '30대': '30', '40대': '40', '40대+': '40' };
  const FIT_LABEL = { fitted: '슬림 핏', regular: '스탠다드 핏', relaxed: '여유 핏', over: '오버핏', wide: '와이드 핏', slim: '슬림 핏' };
  const CONCEPT_LABEL = { daily: '데일리', minimal: '미니멀', business: '비즈니스', classic: '클래식', gf: '여친룩', bf: '남친룩' };
  const CONCEPT_KEYS = ['all', 'daily', 'minimal', 'business', 'classic', 'gf', 'bf'];

  const CORE_KEYS = ['outer', 'top', 'bottom', 'shoes'];
  const CORE_LABELS = { outer: '아우터', top: '상의', bottom: '하의', shoes: '신발' };
  /* v28: 선택 아이템 체크박스 섹션 제거 — 바구니 라벨용 슬롯 이름만 유지(구 바구니 저장값 호환) */
  const SLOT_LABELS = { outer: '아우터', top: '상의', bottom: '하의', shoes: '신발', accessory: '악세서리', sunglasses: '선글라스', bag: '가방', perfume: '향수', belt: '벨트' };

  /* URL 호스트 → 판매처 이름 (정확 상품 링크 라벨) */
  const STORE_BY_HOST = [
    ['wconcept.co.kr', 'W컨셉'],
    ['kream.co.kr', 'KREAM'],
    ['oliveyoung.co.kr', '올리브영'],
    ['ohou.se', '오늘의집'],
    ['coupang.com', '쿠팡']
  ];

  let LOOKS = [];
  let CATALOG_META = null;
  let profile = defaultProfile();
  let conceptFilter = 'all';
  let keywordFilter = '';
  let adultApplied = false; /* v24: 키>=150cm 성인 프로필을 적용(추천 보기·키 입력)한 뒤에는 명시적 '키즈' 선택 전까지 키즈 룩 금지 */
  let drawerId = null;
  let lightboxOpen = false;
  let lightboxReturnFocus = null;

  /* ─────────────────────────────────────────────
   * v23: 찜(하트) · 공유 딥링크 · 오늘 기온 코디 배너 · 경량 클릭 통계
   *  - 찜: localStorage yozm.favs.v1 (룩 id 배열) — 서버 전송 없음
   *  - 공유: 모바일 navigator.share → PC ?look=<id> 링크 복사(클립보드/execCommand fallback)
   *  - 날씨: Open-Meteo 무료 API (서울 37.57, 126.98 · 현재 기온만) → 실패 시 기본 겨울 안내
   *  - 통계: localStorage yozm_click_stats (쿠팡·공유·찜) → window.__yozmStats() 로 확인
   *          v26: 예전 저장소에 남은 다른 판매처 키는 읽지 않고(coupang·share·fav·total 만 사용) 다음 저장 때 정리됨
   *          기존 counter.js Worker(방문 집계 전용)는 건드리지 않고, CFG.STATS_BEACON_URL 이 있을 때만 sendBeacon 시도
   * ───────────────────────────────────────────── */
  const FAV_KEY = 'yozm.favs.v1';
  const STATS_KEY = 'yozm_click_stats';
  const WEATHER_URL = 'https://api.open-meteo.com/v1/forecast?latitude=37.57&longitude=126.98&current=temperature_2m';
  /* v24(2026-12-29): 뒤로가기 히스토리(pushState/popstate) · 외부 링크 복귀 스냅샷
   *  - 룩/바구니 드로어를 열 때마다 history.pushState 로 상태를 쌓아, 뒤로가기 = 드로어 닫기(이전 화면·메인 복귀).
   *  - ?look=<id> 딥링크 직접 진입 시 메인 상태를 아래에 깔고 룩을 푸시 → 뒤로가기 = 요즘룩 메인.
   *  - 외부 구매 링크(쿠팡) 클릭 직전 sessionStorage 에 복귀 스냅샷 저장 → 인앱 브라우저 왕복 후 복구. */
  const RETURN_KEY = 'yozm.return.v1';
  const RETURN_TTL = 30 * 60 * 1000;
  let appInited = false;
  let histBackPending = false;
  let histBackTimer = null;
  let favIds = [];
  let favOnly = false;
  let weatherTemp = null;
  let weatherAppliedKw = null;
  let clickStats = { coupang: 0, share: 0, fav: 0, total: 0 };

  function defaultProfile() { return { g: 'u', age: 'all', h: 172, w: 65, f: 'regular' }; }
  function sanitizeProfile(raw) {
    const p = defaultProfile();
    if (!raw) return p;
    if (VALID.g.indexOf(raw.g) !== -1) p.g = raw.g;
    if (AGE_KEYS.indexOf(String(raw.age)) !== -1) p.age = String(raw.age);
    if (raw.h != null && !isNaN(parseInt(raw.h, 10))) p.h = clamp(parseInt(raw.h, 10), 140, 200);
    if (raw.w != null && !isNaN(parseInt(raw.w, 10))) p.w = clamp(parseInt(raw.w, 10), 35, 130);
    if (VALID.f.indexOf(raw.f) !== -1) p.f = raw.f;
    return p;
  }
  function readProfile() {
    try {
      const raw = localStorage.getItem(PROFILE_KEY);
      if (!raw) return null;
      return sanitizeProfile(JSON.parse(raw));
    } catch (e) { return null; }
  }
  function saveProfile() {
    try { localStorage.setItem(PROFILE_KEY, JSON.stringify(profile)); } catch (e) { /* ignore */ }
  }

  /* ── v23 찜(하트) ───────────────────────────── */
  function favLoad() {
    try {
      const raw = localStorage.getItem(FAV_KEY);
      const arr = raw ? JSON.parse(raw) : [];
      favIds = Array.isArray(arr) ? arr.filter(function (x) { return typeof x === 'string'; }) : [];
    } catch (e) { favIds = []; }
  }
  function favSave() { try { localStorage.setItem(FAV_KEY, JSON.stringify(favIds)); } catch (e) { /* ignore */ } }
  function isFav(id) { return favIds.indexOf(id) !== -1; }
  function syncFavUI() {
    const cnt = document.getElementById('fav-count');
    if (cnt) cnt.textContent = String(favIds.length);
    const fb = document.getElementById('fav-filter-btn');
    if (fb) {
      fb.classList.toggle('is-active', favOnly);
      fb.setAttribute('aria-pressed', favOnly ? 'true' : 'false');
    }
    document.querySelectorAll('#look-grid [data-fav]').forEach(function (b) {
      const on = isFav(b.getAttribute('data-fav'));
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.textContent = on ? '♥' : '♡';
    });
    const df = document.querySelector('#drawer [data-fav-toggle]');
    if (df) {
      const on = isFav(df.getAttribute('data-fav-toggle'));
      df.classList.toggle('is-active', on);
      df.setAttribute('aria-pressed', on ? 'true' : 'false');
      df.textContent = on ? '♥ 찜함' : '♡ 찜하기';
    }
  }
  function toggleFav(id) {
    if (!findLook(id)) return false;
    const i = favIds.indexOf(id);
    if (i === -1) { favIds.push(id); recordClick('fav'); }
    else favIds.splice(i, 1);
    favSave();
    if (favOnly && i !== -1) renderGallery(); else syncFavUI();
    return i === -1;
  }

  /* ── v23 경량 클릭 통계 (로컬 카운터) ───────────────────────────── */
  function statsLoad() {
    try {
      const raw = localStorage.getItem(STATS_KEY);
      const j = raw ? JSON.parse(raw) : null;
      if (j && typeof j === 'object') {
        ['coupang', 'share', 'fav'].forEach(function (k) { clickStats[k] = Math.max(0, Number(j[k]) || 0); });
        clickStats.total = Math.max(0, Number(j.total) || 0);
      }
    } catch (e) { /* ignore */ }
  }
  function recordClick(kind) {
    if (!Object.prototype.hasOwnProperty.call(clickStats, kind) || kind === 'total') return;
    try {
      clickStats[kind] += 1;
      clickStats.total += 1;
      clickStats.updated_at = new Date().toISOString();
      localStorage.setItem(STATS_KEY, JSON.stringify(clickStats));
    } catch (e) { /* ignore */ }
    /* 기존 counter.js Worker 는 방문 집계만 지원 — 클릭 엔드포인트(CFG.STATS_BEACON_URL)가 설정된 경우에만 안전하게 전송 */
    try {
      if (CFG.STATS_BEACON_URL && typeof navigator.sendBeacon === 'function') {
        navigator.sendBeacon(String(CFG.STATS_BEACON_URL) + '?site=yozmlook&ev=' + encodeURIComponent(kind));
      }
    } catch (e) { /* ignore */ }
  }
  function statsSnapshot() {
    return {
      coupang: clickStats.coupang,
      share: clickStats.share, fav: clickStats.fav, total: clickStats.total,
      favorites: favIds.length, fav_only: favOnly, weather_temp: weatherTemp, storage_key: STATS_KEY
    };
  }

  /* ── v23 공유 링크 · v31: 크롤 가능한 정적 룩 페이지(/look/<id>/) ───── */
  function lookPageUrl(id) {
    const base = String((CFG && CFG.SITE_URL) || location.origin).replace(/\/$/, '');
    return base + '/look/' + encodeURIComponent(id) + '/';
  }
  function shareUrl(id) {
    return lookPageUrl(id);
  }
  /* v31: 홈에서 ?look=<id> 드로어가 열려 있으면 canonical·og:url 을 정적 룩 페이지로 맞춘다 */
  function syncLookCanonical() {
    if (location.pathname !== '/') return;
    const base = String((CFG && CFG.SITE_URL) || location.origin).replace(/\/$/, '');
    let href = base + '/';
    const m = /[?&]look=([^&#]+)/.exec(location.search.slice(1) ? location.search : '');
    if (m) {
      try { const id = decodeURIComponent(m[1]); if (findLook(id)) href = lookPageUrl(id); } catch (e) { /* ignore */ }
    }
    const canonical = document.querySelector('link[rel="canonical"]');
    if (canonical) canonical.setAttribute('href', href);
    const og = document.querySelector('meta[property="og:url"]');
    if (og) og.setAttribute('content', href);
  }
  function legacyCopy(text) {
    try {
      const ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.className = 'clip-helper';
      document.body.appendChild(ta);
      ta.select();
      ta.setSelectionRange(0, ta.value.length);
      const ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }
  function showToastMsg(html, ms) {
    const t = document.getElementById('toast');
    if (!t) return;
    t.innerHTML = html;
    t.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(hideToast, ms || 2400);
  }
  function shareLook(id) {
    const l = findLook(id);
    if (!l) return false;
    recordClick('share');
    const url = shareUrl(id);
    const mobile = /Mobi|Android|iPhone|iPad|iPod/i.test(navigator.userAgent || '');
    if (mobile && typeof navigator.share === 'function') {
      try {
        navigator.share({ title: '요즘룩 — ' + l.title, text: l.title + ' · 요즘룩 룩북', url: url }).catch(function () { /* cancelled */ });
        return true;
      } catch (e) { /* fall through to copy */ }
    }
    const done = function () { showToastMsg('<span class="toast-msg">공유 링크를 복사했어요 · ' + esc(url) + '</span>', 3600); };
    if (legacyCopy(url)) { done(); return true; }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(done, function () { showToastMsg('<span class="toast-msg">공유 링크: ' + esc(url) + '</span>', 4200); });
    } else {
      showToastMsg('<span class="toast-msg">공유 링크: ' + esc(url) + '</span>', 4200);
    }
    return true;
  }

  /* ── v23 오늘 기온 맞춤 코디 배너 (Open-Meteo · 서울) ───────────────────────────── */
  function weatherTier(t) {
    if (t == null || !isFinite(t)) return { kw: '패딩', label: '겨울 아우터' };
    if (t <= 4) return { kw: '패딩', label: '한파 아우터' };
    if (t <= 10) return { kw: '코트', label: '울 코트' };
    if (t <= 15) return { kw: '니트', label: '니트 레이어드' };
    return { kw: '데일리', label: '데일리' };
  }
  function renderWeather() {
    const bar = document.getElementById('weather-bar');
    const btn = document.getElementById('weather-btn');
    if (!bar || !btn) return;
    const has = weatherTemp != null && isFinite(weatherTemp);
    const t = has ? Math.round(weatherTemp) : null;
    const word = (t != null && t > 15) ? '지금' : '겨울';
    const txt = has ? ('오늘 서울 ' + t + '°C · 딱 맞는 ' + word + ' 코디 보기') : '오늘 서울 · 딱 맞는 겨울 코디 보기';
    btn.textContent = txt;
    bar.hidden = false;
    bar.setAttribute('data-temp', has ? String(t) : '');
    const on = !!weatherAppliedKw && keywordFilter === weatherAppliedKw;
    btn.classList.toggle('is-active', on);
    btn.setAttribute('aria-pressed', on ? 'true' : 'false');
    btn.setAttribute('aria-label', txt + ' — 누르면 기온에 맞는 룩만 걸러 보여 줍니다');
  }
  function applyWeatherFilter() {
    const tier = weatherTier(weatherTemp);
    if (weatherAppliedKw && keywordFilter === weatherAppliedKw) {
      weatherAppliedKw = null;
      setKeyword('');
      renderWeather();
      return;
    }
    weatherAppliedKw = tier.kw;
    setKeyword(tier.kw);
    renderWeather();
  }
  function loadWeather() {
    renderWeather();
    if (typeof fetch !== 'function') return;
    fetch(WEATHER_URL, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('weather ' + r.status); return r.json(); })
      .then(function (j) {
        const v = j && j.current && Number(j.current.temperature_2m);
        if (isFinite(v)) { weatherTemp = v; renderWeather(); }
      })
      .catch(function () { /* 실패 시 기본 겨울 안내 유지 */ });
  }

  /* ── 카탈로그 파생 값 ───────────────────────────── */
  /* 컨셉은 룩 제목·id 에서 파생: 데일리 / 미니멀 / 비즈니스 / 클래식 / 여친룩 / 남친룩 (한 룩이 두 컨셉에 속할 수 있음) */
  function deriveConcepts(raw) {
    const hay = String(raw.id || '') + ' ' + String(raw.title || '');
    const cs = [];
    if (/daily|데일리|casual/i.test(hay)) cs.push('daily');
    if (/minimal|미니멀/i.test(hay)) cs.push('minimal');
    if (/business|비즈니스/i.test(hay)) cs.push('business');
    if (/classic|클래식/i.test(hay)) cs.push('classic');
    if (/gf[_\-]|여친룩/i.test(hay)) cs.push('gf');
    if (/bf[_\-]|남친룩/i.test(hay)) cs.push('bf');
    return cs;
  }
  function deriveLook(raw) {
    const l = Object.assign({}, raw);
    l.ageKey = AGE_FROM_GROUP[l.age_group] || 'all';
    l.concepts = deriveConcepts(raw);
    const img = String(l.image || '');
    l.image = img.indexOf('/assets/lookbook/') === 0 ? img : '/assets/lookbook/' + (l.id || '') + '.jpg';
    if (l.image.indexOf('?') === -1) l.image += '?v=32'; /* v32(v16 20·30대 남녀 우유빛 하이키 신규 40룩 추가 · 이미지 캐시 갱신) */
    if (!l.items || typeof l.items !== 'object') l.items = {};
    l._hay = buildLookHaystack(l);
    return l;
  }

  /* ── 키워드 검색 (브랜드명 · 아이템명 · 룩 제목 · 컬러 · 태그) ── */
  function normSearch(s) {
    return String(s == null ? '' : s).toLowerCase().replace(/[\s\u00b7\u2022,\/]+/g, '');
  }
  function buildLookHaystack(l) {
    const parts = [l.title, l.subtitle, l.id, GENDER_FULL[l.gender] || '', AGE_LABEL[l.ageKey] || ''];
    (l.concepts || []).forEach(function (c) { if (CONCEPT_LABEL[c]) parts.push(CONCEPT_LABEL[c]); });
    if (Array.isArray(l.tags)) l.tags.forEach(function (t) { parts.push(t); });
    if (Array.isArray(l.palette)) l.palette.forEach(function (p) { if (p && p[1]) parts.push(p[1]); });
    const items = l.items || {};
    Object.keys(items).forEach(function (k) {
      const it = items[k];
      if (!it) return;
      parts.push(it.brand || '', it.model_name || '', it.color || '');
    });
    return normSearch(parts.join(' '));
  }
  function parseKeywordQuery() {
    const parts = String(keywordFilter || '').toLowerCase().trim().split(/\s+/).filter(Boolean);
    const out = { tokens: [], age: null, height: null };
    for (let i = 0; i < parts.length; i++) {
      const t = parts[i].replace(/[\u00b7\u2022,\/]+/g, '');
      if (!t) continue;
      const tk = t.replace(/\(.*?\)/g, ''); /* '10대(14세~)' → '10대' */
      if (SEARCH_AGE_TOKEN[tk]) { out.age = SEARCH_AGE_TOKEN[tk]; continue; }
      /* '20대180' 처럼 붙여 쓴 경우 */
      const glued = /^(10|20|30|40)대(\+)?(\d{3})(?:cm|센티|센치)?$/.exec(tk);
      if (glued && +glued[3] >= 140 && +glued[3] <= 200) { out.age = glued[1]; out.height = +glued[3]; continue; }
      /* '키 180' 처럼 띄어 쓴 경우 */
      if ((tk === '키' || tk === '신장') && i + 1 < parts.length) {
        const nxt = parts[i + 1].replace(/[\u00b7\u2022,\/]+/g, '');
        const mn = /^(\d{3})(?:cm|센티|센치)?$/.exec(nxt);
        if (mn && +mn[1] >= 140 && +mn[1] <= 200) { out.height = +mn[1]; i++; continue; }
      }
      /* 키 토큰: '180' · '180cm' · '키180' (140~200cm) — 룩 데이터 문자열로는 찾지 않는다 */
      const mh = /^(?:키|신장)?(\d{3})(?:cm|센티|센치)?$/.exec(tk);
      if (mh && +mh[1] >= 140 && +mh[1] <= 200) { out.height = +mh[1]; continue; }
      out.tokens.push(t);
    }
    return out;
  }
  function keywordTokens() {
    return parseKeywordQuery().tokens;
  }
  function syncSearchUI() {
    const input = document.getElementById('look-search');
    const clear = document.getElementById('look-search-clear');
    if (input && input.value !== keywordFilter) input.value = keywordFilter;
    if (clear) clear.hidden = !keywordFilter;
    const box = input && input.closest ? input.closest('.search-box') : null;
    if (box) box.classList.toggle('has-value', !!keywordFilter);
  }
  function setKeyword(v) {
    keywordFilter = String(v == null ? '' : v).slice(0, 40);
    syncSearchUI();
    renderGallery();
  }
  function findLook(id) {
    for (let i = 0; i < LOOKS.length; i++) if (LOOKS[i].id === id) return LOOKS[i];
    return null;
  }

  /* ── 표시 유틸 ───────────────────────────── */
  function fmtKRW(n) {
    const v = Math.max(0, Math.round(Number(n) || 0));
    return String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '원';
  }
  function storeLabel(url) {
    try {
      const h = new URL(url).hostname.toLowerCase();
      for (let i = 0; i < STORE_BY_HOST.length; i++) {
        const dom = STORE_BY_HOST[i][0];
        if (h === dom || h.slice(-(dom.length + 1)) === '.' + dom) return STORE_BY_HOST[i][1];
      }
      return '공식몰 보기';
    } catch (e) { return '상품 보기'; }
  }
  function itemMeta(item) {
    const parts = [];
    if (item.color && item.color !== '—') parts.push(item.color);
    const fit = FIT_LABEL[item.fit] || '';
    if (fit) parts.push(fit);
    return parts.join(' · ');
  }
  function sizeLetter(label) { return String(label || '').split(' ')[0]; }
  function sizeCode(label) { const m = String(label || '').match(/\((\d+)\)/); return m ? m[1] : ''; }
  function sizeBadgeText(sz) {
    return '상의 ' + sizeLetter(sz.top.label) + ' · 하의 ' + sz.bottom.inch + ' · 신발 ' + sz.shoe.mm;
  }

  /* ── 사이즈 기준 상태 ───────────────────────────── */
  function seasonNow() { return detectSeason(); }
  function profileState() {
    return sanitizeState({ g: profile.g, a: AGE_NUM[profile.age] || 30, h: profile.h, w: profile.w, f: profile.f, st: 'daily', s: seasonNow(), b: 'basic' });
  }
  /* 내 추천 사이즈는 내 성별·키·몸무게·핏 기준 (전체 선택 시 유니섹스 기준) */
  function sizesForLook(l) {
    return computeSizes(sanitizeState({
      g: profile.g, a: AGE_NUM[profile.age] || 30, h: profile.h, w: profile.w, f: profile.f, st: 'daily', s: (l && l.season) || seasonNow(), b: 'basic'
    }));
  }

  /* ── 필터 ───────────────────────────── */
  function filterState() {
    return { gender: profile.g === 'u' ? 'all' : profile.g, age: profile.age, concept: conceptFilter };
  }
  function filteredLooks() {
    const q = parseKeywordQuery();
    const toks = q.tokens;
    /* v24: 검색어에 연령 토큰('20대')이 있으면 그 연령으로 필터 (연령 필터와 다르면 결과 없음) */
    let effAge = profile.age;
    if (q.age) effAge = (profile.age === 'all' || profile.age === q.age) ? q.age : 'none';
    /* v24 키즈 가드: 연령 필터(키즈 제외) 또는 성인 키(>=150cm) 프로필·나이/키 검색어가 있는 동안
       키즈 룩은 절대 섞지 않는다 — '연령: 키즈'를 명시적으로 고른 경우에만 키즈 룩을 보여 준다 */
    const searchAdult = (q.age && q.age !== 'kids') || (q.height != null && q.height >= 150);
    const adultGuard = effAge !== 'kids' && (effAge !== 'all' || searchAdult || (adultApplied && Number(profile.h) >= 150));
    return LOOKS.filter(function (l) {
      if (favOnly && !isFav(l.id)) return false;
      if (profile.g !== 'u' && l.gender !== profile.g) return false;
      if (l.ageKey === 'kids' && adultGuard) return false;
      if (effAge !== 'all' && l.ageKey !== effAge) return false;
      if (conceptFilter !== 'all' && l.concepts.indexOf(conceptFilter) === -1) return false;
      if (toks.length) {
        const hay = l._hay || '';
        for (let i = 0; i < toks.length; i++) if (hay.indexOf(toks[i]) === -1) return false;
      }
      return true;
    });
  }
  function syncFilterPills() {
    const fs = filterState();
    document.querySelectorAll('.pill[data-fk]').forEach(function (b) {
      const k = b.getAttribute('data-fk');
      const on = String(b.getAttribute('data-fv')) === String(fs[k]);
      b.classList.toggle('is-active', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
  }

  /* ── 상단 인라인 내 정보 바 ───────────────────────────── */
  function syncInfoBar() {
    const root = document.getElementById('info-form');
    if (!root) return;
    root.querySelectorAll('input[type="radio"]').forEach(function (r) { r.checked = (r.value === profile.g); });
    const age = root.querySelector('[data-pf="a"]'); if (age) age.value = String(profile.age);
    const h = root.querySelector('[data-pf="h"]'); if (h) h.value = profile.h;
    const w = root.querySelector('[data-pf="w"]'); if (w) w.value = profile.w;
    const f = root.querySelector('[data-pf="f"]'); if (f) f.value = profile.f;
    updateMySizeLine();
    syncInfoSummary();
  }
  /* v27: 모바일 기본 접힘 내 정보 바 — 토글 바에 현재 조건을 1줄로 요약 */
  function infoSummaryText() {
    const parts = [];
    const gLabel = GENDER_LABEL[profile.g] || '전체';
    const aLabel = AGE_LABEL[profile.age] || '전체';
    if (profile.g === 'u' && profile.age === 'all') parts.push('전체');
    else if (profile.g === 'u') parts.push('연령 ' + aLabel);
    else if (profile.age === 'all') parts.push(gLabel);
    else parts.push(gLabel + ' · ' + aLabel);
    parts.push(profile.h + 'cm');
    parts.push(profile.w + 'kg');
    parts.push(FIT_LABEL[profile.f] || '스탠다드 핏');
    return parts.join(' · ');
  }
  function syncInfoSummary() {
    const el = document.getElementById('info-summary');
    if (el) el.textContent = infoSummaryText();
  }
  function setInfoOpen(open) {
    const bar = document.getElementById('info');
    const tg = document.getElementById('info-toggle');
    if (!bar) return;
    bar.classList.toggle('is-open', !!open);
    if (tg) tg.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  function isMobileLayout() {
    try { return !!(window.matchMedia && window.matchMedia('(max-width: 760px)').matches); } catch (e) { return false; }
  }
  function updateMySizeLine() {
    const el = document.getElementById('my-size-line');
    if (!el) return;
    const sz = computeSizes(profileState());
    el.textContent = profile.h + 'cm · ' + profile.w + 'kg · 상의 ' +
      sizeLetter(sz.top.label) + ' · 하의 ' + sz.bottom.inch + '인치 · 신발 ' + sz.shoe.mm + 'mm';
  }
  function readProfileFrom(root) {
    if (!root) return profile;
    const gEl = root.querySelector('input[type="radio"]:checked');
    const ageEl = root.querySelector('[data-pf="a"]');
    const hEl = root.querySelector('[data-pf="h"]');
    const wEl = root.querySelector('[data-pf="w"]');
    const fEl = root.querySelector('[data-pf="f"]');
    const h = hEl ? parseInt(hEl.value, 10) : profile.h;
    const w = wEl ? parseInt(wEl.value, 10) : profile.w;
    return sanitizeProfile({
      g: gEl ? gEl.value : profile.g,
      age: ageEl ? ageEl.value : profile.age,
      h: isNaN(h) ? profile.h : h,
      w: isNaN(w) ? profile.w : w,
      f: fEl ? fEl.value : profile.f
    });
  }

  function commitProfile(next, opts) {
    const prevH = profile.h;
    profile = sanitizeProfile(next);
    /* v24 키즈 가드: '키즈'를 명시적으로 고르면 해제, 키가 바뀌어 150cm 이상 성인 프로필이 되거나
       '추천 보기'로 성인 키 프로필을 적용하면 키즈 룩을 막는다 */
    if (profile.age === 'kids') adultApplied = false;
    else if (profile.h !== prevH || (opts && opts.apply)) adultApplied = Number(profile.h) >= 150;
    saveProfile();
    const root = document.getElementById('info-form');
    if (root) {
      const active = document.activeElement;
      root.querySelectorAll('input[type="radio"]').forEach(function (r) { r.checked = (r.value === profile.g); });
      const age = root.querySelector('[data-pf="a"]'); if (age && active !== age) age.value = String(profile.age);
      const f = root.querySelector('[data-pf="f"]'); if (f && active !== f) f.value = profile.f;
      const hField = root.querySelector('[data-pf="h"]');
      const wField = root.querySelector('[data-pf="w"]');
      /* 숫자를 입력 중인 필드는 건드리지 않고 나머지만 동기화 */
      if (hField && active !== hField) hField.value = profile.h;
      if (wField && active !== wField) wField.value = profile.w;
    }
    updateMySizeLine();
    syncInfoSummary();
    syncDrawerProfile();
    syncFilterPills();
    renderGallery();
    refreshDrawerDynamic();
  }

  /* 필터 pill 클릭 — 성별·연령은 인라인 바와 같은 상태(profile)를 공유 */
  function setFilter(kind, value) {
    if (kind === 'gender') {
      const v = String(value);
      if (['all', 'm', 'f'].indexOf(v) === -1) return;
      commitProfile(Object.assign({}, profile, { g: v === 'all' ? 'u' : v }));
    } else if (kind === 'age') {
      const v = String(value);
      if (AGE_KEYS.indexOf(v) === -1) return;
      commitProfile(Object.assign({}, profile, { age: v }));
    } else if (kind === 'concept') {
      const v = String(value);
      if (CONCEPT_KEYS.indexOf(v) === -1) return;
      conceptFilter = v;
      syncFilterPills();
      renderGallery();
    }
  }

  /* ── 모델 기준 사이즈 표기 ───────────────────────────── */
  /* model_spec: '모델 기준 168cm · 50kg · 상의 S / 하의 26' → 카드용 '모델 168cm · 50kg · S' */
  function modelSpecShort(spec) {
    const s = String(spec || '');
    return s.replace(/^모델 기준\s*/, '모델 ').replace(/\s*·\s*상의\s*([A-Za-z0-9]+)\s*\/\s*하의\s*[0-9]+\s*$/, ' · $1').trim();
  }
  function modelSpecBody(spec) {
    return String(spec || '').replace(/^모델 기준\s*/, '');
  }

  /* ── 룩북 갤러리 ───────────────────────────── */
  function renderGallery() {
    const grid = document.getElementById('look-grid');
    if (!grid) return;
    const list = filteredLooks();
    if (!list.length) {
      /* Phase 12(v19): 10대 50컷 추가 — 모든 연령대가 실제 룩을 가지므로 공통 빈 상태 안내만 사용 */
      const kwNow = String(keywordFilter || '').trim();
      const qNow = parseKeywordQuery();
      const emptyMsg = favOnly && !favIds.length
        ? '아직 찜한 룩이 없어요.<br>카드 왼쪽 위 <strong>♡</strong> 를 누르면 여기에 모여요.'
        : (favOnly ? '찜한 룩 중 조건에 맞는 룩이 없어요.<br>찜 필터를 끄거나 검색어·필터를 바꿔 보세요.'
          : (qNow.age && profile.age !== 'all' && profile.age !== qNow.age
            ? '검색어의 연령(' + esc(AGE_LABEL[qNow.age]) + ')과 지금 연령 필터(' + esc(AGE_LABEL[profile.age]) + ')가 서로 달라요.<br>연령 필터를 ‘전체’로 바꾸거나 검색어를 지워 보세요.'
            : (kwNow ? '‘' + esc(kwNow) + '’에 맞는 룩이 없어요.<br>검색어를 바꾸거나 성별 · 연령 · 컨셉 필터를 조정해 보세요.'
              : '조건에 맞는 룩이 없어요.<br>검색어나 성별 · 연령 · 컨셉 필터를 바꿔 보세요.')));
      grid.innerHTML = '<p class="look-empty" role="status">' + emptyMsg + '</p>';
    } else {
      grid.innerHTML = list.map(function (l) {
        const alt = l.title + ' — ' + (l.subtitle || '') + ' (AI 스타일 참고 이미지)';
        /* 카드에는 태그 최대 3개 + 나머지 개수(+N)만 — 검색(#look-search)은 l.tags 전체 그대로 사용
           v27: 모바일은 2개 + (+N) 1줄(.ltm-mob), 데스크톱은 3개 + (+N)(.ltm-desk) — CSS 미디어 쿼리로 표시를 나눔 */
        const fullTags = Array.isArray(l.tags) ? l.tags : [];
        const shownTags = fullTags.slice(0, 3).map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('');
        let moreTags = '';
        if (fullTags.length > 3) moreTags += '<li class="look-tags-more ltm-desk">+' + (fullTags.length - 3) + '</li>';
        if (fullTags.length > 2) moreTags += '<li class="look-tags-more ltm-mob">+' + (fullTags.length - 2) + '</li>';
        const tags = fullTags.length ? '<ul class="look-tags" aria-label="하의·스타일 태그">' + shownTags + moreTags + '</ul>' : '';
        const modelLine = l.model_spec ? '<p class="look-size look-model">' + esc(modelSpecShort(l.model_spec)) + '</p>' : '';
        const onFav = isFav(l.id);
        return '<article class="look-card" data-id="' + esc(l.id) + '" data-gender="' + esc(l.gender) + '" data-age="' + esc(l.ageKey) + '" data-concepts="' + esc(l.concepts.join(' ')) + '">' +
          '<button class="fav-btn' + (onFav ? ' is-active' : '') + '" type="button" data-fav="' + esc(l.id) + '" aria-pressed="' + (onFav ? 'true' : 'false') + '" aria-label="' + esc((onFav ? '찜 해제 — ' : '찜하기 — ') + l.title) + '">' + (onFav ? '♥' : '♡') + '</button>' +
          '<a class="look-btn" href="/look/' + esc(l.id) + '/" data-open="' + esc(l.id) + '" aria-label="' + esc(l.title + ' 상세 스펙 보기') + '">' +
          '<div class="look-media">' +
          '<img class="look-img" src="' + esc(l.image) + '" width="800" height="1000" alt="' + esc(alt) + '" loading="lazy" decoding="async">' +
          '<span class="look-tag">AI 참고 이미지</span>' +
          '</div>' +
          '<div class="look-cap">' +
          '<h3 class="look-title">' + esc(l.title) + '</h3>' +
          '<p class="look-sub">' + esc(l.subtitle || '') + '</p>' +
          (tags ? '<div class="look-tagline">' + tags + '</div>' : '') +
          modelLine +
          '</div>' +
          '</a></article>';
      }).join('');
    }
    const cnt = document.getElementById('look-count');
    if (cnt) cnt.textContent = list.length + ' LOOKS';
    syncFavUI();
  }

  /* ── 상세 스펙 드로어 ───────────────────────────── */
  function inlineProfileHTML(prefix) {
    function seg() {
      return ['m', 'f', 'u'].map(function (v) {
        return '<label class="seg-opt"><input type="radio" name="' + prefix + 'g" value="' + v + '"' +
          (profile.g === v ? ' checked' : '') + '><span>' + GENDER_LABEL[v] + '</span></label>';
      }).join('');
    }
    const ages = AGE_KEYS.map(function (a) {
      return '<option value="' + a + '"' + (profile.age === a ? ' selected' : '') + '>' + AGE_LABEL[a] + '</option>';
    }).join('');
    const fits = [['fitted', '슬림'], ['regular', '스탠다드'], ['relaxed', '여유'], ['over', '오버핏']].map(function (x) {
      return '<option value="' + x[0] + '"' + (profile.f === x[0] ? ' selected' : '') + '>' + x[1] + '</option>';
    }).join('');
    return '<div class="seg seg-compact" role="radiogroup" aria-label="성별">' + seg() + '</div>' +
      '<label class="inline-field"><span>연령</span><select data-pf="a" aria-label="연령대">' + ages + '</select></label>' +
      '<label class="inline-field"><span>키</span><span class="num-wrap"><input data-pf="h" type="number" inputmode="numeric" min="140" max="200" step="1" value="' + profile.h + '" aria-label="키(센티미터)"><i>cm</i></span></label>' +
      '<label class="inline-field"><span>몸무게</span><span class="num-wrap"><input data-pf="w" type="number" inputmode="numeric" min="35" max="130" step="1" value="' + profile.w + '" aria-label="몸무게(킬로그램)"><i>kg</i></span></label>' +
      '<label class="inline-field"><span>핏</span><select data-pf="f" aria-label="선호 핏">' + fits + '</select></label>';
  }

  function paletteHTML(l) {
    if (!Array.isArray(l.palette) || !l.palette.length) return '';
    return '<ul class="palette" aria-label="컬러 팔레트">' + l.palette.map(function (p) {
      const hex = /^#[0-9a-fA-F]{3,8}$/.test(String(p[0])) ? String(p[0]) : '#cccccc';
      return '<li class="palette-item">' +
        '<svg class="swatch-dot" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true" focusable="false">' +
        '<circle cx="10" cy="10" r="8.5" fill="' + hex + '" stroke="#000000" stroke-opacity="0.14" stroke-width="1"/></svg>' +
        '<span class="palette-name">' + esc(p[1]) + '</span><span class="palette-hex">' + esc(hex) + '</span></li>';
    }).join('') + '</ul>';
  }

  function tagsHTML(l) {
    if (!Array.isArray(l.tags) || !l.tags.length) return '';
    return '<ul class="drawer-tags" aria-label="하의·스타일 태그">' + l.tags.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>';
  }

  function fitNotesHTML(l) {
    const f = l.fit_notes || {};
    if (!f.pros && !f.cons) return '';
    return '<section class="dsec fit-notes" aria-label="에디터 핏·체형 노트">' +
      '<div class="dsec-head"><h3>에디터 핏·체형 노트</h3><span class="dsec-meta">가짜 후기 없음 · 편집부 스타일링 조언</span></div>' +
      '<ul class="fit-note-list">' +
      (f.pros ? '<li class="fit-pro"><span class="fit-k">장점</span><p>' + esc(f.pros) + '</p></li>' : '') +
      (f.cons ? '<li class="fit-con"><span class="fit-k">주의점</span><p>' + esc(f.cons) + '</p></li>' : '') +
      '</ul></section>';
  }

  /* v28: 왼쪽 컬럼 사진 3장 세로 배치 — 보유 이미지는 룩당 1장(800×1000)이라
     CSS 크롭으로 ① 전신 ② 상의·디테일 ③ 하의·슈즈 클로즈업 3컷을 만든다. 클릭 → 라이트박스. */
  const DRAWER_CUTS = [
    { kind: 'full', tag: '전신', desc: '전신' },
    { kind: 'top', tag: '상의 디테일', desc: '상의·디테일 클로즈업' },
    { kind: 'low', tag: '하의·슈즈', desc: '하의·슈즈 클로즈업' }
  ];
  function drawerCutsHTML(l) {
    const t = esc(l.title);
    const cuts = DRAWER_CUTS.map(function (c) {
      return '<button class="dm-cut dm-cut-' + c.kind + '" type="button" data-zoom="' + c.kind + '" aria-label="' + esc(l.title + ' ' + c.desc + ' 크게 보기') + '">' +
        '<img class="dm-img" src="' + esc(l.image) + '" width="800" height="1000" alt="' + esc(l.title + ' (' + c.desc + ' · AI 스타일 참고 이미지)') + '" decoding="async">' +
        '<span class="dm-cut-tag">' + esc(c.tag) + '</span>' +
        '</button>';
    }).join('');
    return '<div class="drawer-stack" role="group" aria-label="룩 이미지 3컷 — 전신 · 상의 디테일 · 하의·슈즈">' + cuts + '</div>';
  }

  function drawerShell(l) {
    const kicker = [GENDER_FULL[l.gender] || '', AGE_LABEL[l.ageKey] || '', (l.concepts || []).map(function (c) { return CONCEPT_LABEL[c]; }).join(' · ')].filter(Boolean).join(' · ');
    const notice = (CATALOG_META && CATALOG_META.notice) || '모든 사진은 AI 스타일 참고 이미지이며 실제 판매 상품과 색상·디테일이 다를 수 있습니다.';
    const modelRow = l.model_spec ?
      '<div class="model-spec-row" id="model-spec-row" aria-label="모델 기준 사이즈">' +
      '<span class="ms-badge">모델 기준</span> ' +
      '<strong class="ms-val">' + esc(modelSpecBody(l.model_spec)) + '</strong>' +
      '<em class="ms-note">AI 룩북 피규어 참고 비율</em>' +
      '</div>' : '';
    return '<div class="drawer-panel" role="document">' +
      /* v27: 모바일 sticky 상단 바(제목 없음 · 닫기 × 전용) — 스크롤 내용 위에 겹치지 않게 헤더와 분리 */
      '<div class="drawer-topbar">' +
      '<span class="drawer-topbar-label">룩 상세</span>' +
      '<button class="drawer-close" type="button" aria-label="상세 닫기">' +
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' +
      '</div>' +
      '<div class="drawer-grid">' +
      '<div class="drawer-media">' +
      drawerCutsHTML(l) +
      '<p class="drawer-note">' + esc(LOOKBOOK_NOTICE) + '</p>' +
      '</div>' +
      '<div class="drawer-main">' +
      '<header class="drawer-head">' +
      '<p class="drawer-kicker">LOOK · ' + esc(kicker) + '</p>' +
      '<h2 class="drawer-title" id="drawer-title">' + esc(l.title) + '</h2>' +
      '<p class="drawer-sub">' + esc(l.subtitle || '') + '</p>' +
      '<div class="drawer-actions">' +
      '<button class="drawer-fav' + (isFav(l.id) ? ' is-active' : '') + '" type="button" data-fav-toggle="' + esc(l.id) + '" aria-pressed="' + (isFav(l.id) ? 'true' : 'false') + '" aria-label="' + esc(l.title + ' 찜하기') + '">' + (isFav(l.id) ? '♥ 찜함' : '♡ 찜하기') + '</button>' +
      '<button class="drawer-share" type="button" data-share="' + esc(l.id) + '" aria-label="' + esc(l.title + ' 링크 공유하기') + '">공유 <span aria-hidden="true">↗</span></button>' +
      '<a class="drawer-share drawer-detail" href="/look/' + esc(l.id) + '/" aria-label="' + esc(l.title + ' 룩 상세 페이지 보기') + '">상세 페이지 보기 <span aria-hidden="true">↗</span></a>' +
      '</div>' +
      tagsHTML(l) +
      paletteHTML(l) +
      (l.style_note ? '<p class="style-note">' + esc(l.style_note) + '</p>' : '') +
      '<p class="drawer-note dm-note">' + esc(LOOKBOOK_NOTICE) + '</p>' +
      '</header>' +
      '<div class="drawer-body" id="drawer-body">' +
      '<section class="dsec" aria-label="추천 사이즈">' +
      '<div class="dsec-head"><h3>모델 기준 vs 내 추천 사이즈</h3><span class="dsec-meta" id="dyn-size-meta"></span></div>' +
      modelRow +
      '<div class="size-row" id="dyn-size-row"></div>' +
      '</section>' +
      '<section class="dsec dsec-inline" aria-label="내 정보 입력">' +
      '<div class="inline-form" id="drawer-profile">' + inlineProfileHTML('d') + '</div>' +
      '</section>' +
      fitNotesHTML(l) +
      '<section class="dsec" aria-label="추천 아이템 구성">' +
      '<div class="dsec-head"><h3>추천 아이템 구성</h3><span class="dsec-meta" id="spec-count-meta">' + esc(specCountText(l)) + '</span></div>' +
      '<p class="affiliate-inline" id="drawer-affiliate-notice" role="note">' + esc(COUPANG_DISCLOSURE) + '</p>' +
      '<p class="search-notice" id="drawer-search-notice" role="note">' + esc(SEARCH_NOTICE) + '</p>' +
      '<div id="dyn-spec"></div>' +
      '</section>' +
      '<div class="total-bar" id="dyn-total" aria-live="polite">' +
      '<div class="total-info">' +
      /* v28: 선택 UI 없음 → '추천 구성' + 기본 아이템 개수만 (바구니와 분리) */
      '<div class="total-label"><span>추천 구성</span></div>' +
      '<strong class="total-count" id="total-count">' + esc(coreCount(l) + '종') + '</strong>' +
      '</div>' +
      '<button type="button" class="total-bag" id="drawer-bag-btn" data-open-bag aria-label="바구니 보기">바구니 (0)</button>' +
      '</div>' +
      '<p class="drawer-share-foot"><button class="drawer-share drawer-share-ghost" type="button" data-share="' + esc(l.id) + '" aria-label="이 룩 링크 공유하기">이 룩 링크 공유하기 <span aria-hidden="true">↗</span></button></p>' +
      '<p class="drawer-disclaimer">' + esc(notice) + ' 실제 판매가·재고는 판매처 기준입니다. ' + esc(affiliateNoticeText()) + '</p>' +
      '</div></div></div></div>';
  }

  /* v22: 구 참고 상품 브랜드·모델명·예상가·컬러/핏 제거 — AI 이미지 기준 아이템명(search_desc)만 굵게 표시.
     이미지에 없는 추가 옵션(search_type=addon)만 '추천 코디 추가 아이템' 1줄로 작게 구분. */
  function specRowHTML(slot, slotLabel, item, sizeChip, lookId) {
    const title = item.search_desc || item.exact_search_query || '';
    const addon = item.search_type === 'addon' ? '<p class="spec-addon">추천 코디 추가 아이템</p>' : '';
    return '<li class="spec-row" data-slot="' + esc(slot) + '">' +
      '<span class="spec-slot">' + esc(slotLabel) + '</span>' +
      '<div class="spec-main">' +
      '<p class="spec-name">' + esc(title) + '</p>' + addon +
      '</div>' +
      '<div class="spec-side">' +
      (sizeChip ? '<span class="size-chip">' + esc(sizeChip) + '</span>' : '') +
      '</div>' +
      buyRowHTML(item, lookId, slot) +
      '</li>';
  }

  /* v25: 구매 버튼 2종 — AI 코디 이미지 기준 검색어(item.search_query)로 연결
     버튼: ① 쿠팡 비슷한 옷 찾기(기본·검정 강조 · 쿠팡 파트너스 AF8094267 · sponsored) → '+ 담기'
     단품 product_url 직접 링크·실제 후기 링크는 단품 오매칭 때문에 제거. */
  function buyRowHTML(item, lookId, slot) {
    const name = item.search_desc || item.search_query || '';
    const q = item.search_query || item.exact_search_query || '';
    const bagOn = !!(lookId && slot && bagHas(lookId, slot));
    const bagBtn = (lookId && slot) ?
      '<button class="bag-add' + (bagOn ? ' is-added' : '') + '" type="button" data-bag-add="' + esc(slot) + '" aria-pressed="' + (bagOn ? 'true' : 'false') + '" aria-label="' + esc((bagOn ? '바구니에서 빼기 — ' : '바구니에 담기 — ') + name) + '">' + (bagOn ? '담김 ✓' : '+ 담기') + '</button>' : '';
    let html = '<div class="buy-row">';
    if (q) {
      BUY_STORES.forEach(function (s, i) {
        const cls = i === 0 ? 'buy buy-primary buy-coupang' : 'buy buy-search';
        html += '<a class="' + cls + '" href="' + esc(marketplaceUrl(s.key, q, null)) + '" target="_blank" rel="' + s.rel + '" aria-label="' + esc(name + ' — ' + s.label) + '">' + esc(s.label) + '<span class="buy-arrow" aria-hidden="true">↗</span></a>';
      });
    }
    html += bagBtn;
    html += '</div>';
    return html;
  }

  function sizeStatHTML(sz) {
    const cells = [
      ['아우터', sizeLetter(sz.outer.label), sizeCode(sz.outer.label)],
      ['상의', sizeLetter(sz.top.label), sizeCode(sz.top.label)],
      ['하의', String(sz.bottom.inch), '인치'],
      ['신발', String(sz.shoe.mm), 'mm']
    ];
    return cells.map(function (c) {
      return '<div class="size-stat"><span class="ss-k">' + esc(c[0]) + '</span><strong class="ss-v">' + esc(c[1]) +
        '</strong><span class="ss-s">' + esc(c[2]) + '</span></div>';
    }).join('');
  }

  function coreSpecHTML(l, sz) {
    const chip = { outer: sizeLetter(sz.outer.label), top: sizeLetter(sz.top.label), bottom: sz.bottom.inch + '인치', shoes: sz.shoe.label };
    let html = '<ul class="spec-list spec-core-list">';
    CORE_KEYS.forEach(function (k) {
      const it = l.items ? l.items[k] : null;
      if (!it) return;
      html += specRowHTML(k, CORE_LABELS[k], it, chip[k], l.id);
    });
    html += '</ul>';
    return html;
  }
  function coreCount(l) {
    let base = 0;
    CORE_KEYS.forEach(function (k) { if (l.items && l.items[k]) base++; });
    return base;
  }
  function specCountText(l) {
    return '기본 ' + coreCount(l) + '종 · AI 이미지 기준 아이템명';
  }
  /* v28: 선택 아이템 제거 — 금액·선택 표시 없이 기본 아이템 개수만 표시 */
  function updateItemCount(l) {
    const base = coreCount(l);
    const el = document.getElementById('total-count');
    if (el) el.textContent = base + '종';
    const meta = document.getElementById('spec-count-meta');
    if (meta) meta.textContent = specCountText(l);
  }

  function refreshDrawerDynamic() {
    if (!drawerId) return;
    const l = findLook(drawerId);
    if (!l) return;
    const sz = sizesForLook(l);
    const row = document.getElementById('dyn-size-row');
    if (row) row.innerHTML = sizeStatHTML(sz);
    const meta = document.getElementById('dyn-size-meta');
    if (meta) meta.textContent = '내 추천 · ' + GENDER_FULL[profile.g] + ' · ' + profile.h + 'cm · ' + profile.w + 'kg · ' + FIT_LABEL[profile.f];
    const spec = document.getElementById('dyn-spec');
    if (spec) spec.innerHTML = coreSpecHTML(l, sz);
    updateItemCount(l);
    syncBagButtons();
    syncDrawerBagBtn();
  }

  function syncDrawerBagBtn() {
    const btn = document.getElementById('drawer-bag-btn');
    if (!btn) return;
    const n = bagCount();
    btn.textContent = n > 0 ? '바구니 (' + n + ') →' : '바구니 (0)';
    btn.classList.toggle('has-items', n > 0);
    btn.setAttribute('aria-label', '바구니 보기 — ' + n + '개 담김');
  }

  function syncDrawerProfile() {
    const root = document.getElementById('drawer-profile');
    if (!root) return;
    root.querySelectorAll('input[type="radio"]').forEach(function (r) { r.checked = (r.value === profile.g); });
    const age = root.querySelector('[data-pf="a"]'); if (age && document.activeElement !== age) age.value = String(profile.age);
    const h = root.querySelector('[data-pf="h"]'); if (h && document.activeElement !== h) h.value = profile.h;
    const w = root.querySelector('[data-pf="w"]'); if (w && document.activeElement !== w) w.value = profile.w;
    const f = root.querySelector('[data-pf="f"]'); if (f && document.activeElement !== f) f.value = profile.f;
  }

  /* v28: 선택 아이템 체크박스 섹션 제거 → 체크박스 상태 동기화 함수 삭제 */

  /* ─────────────────────────────────────────────
   * v28: 룩 이미지 라이트박스 — 3컷(전신·상의·하의) 클릭 시 크게 보기
   * ───────────────────────────────────────────── */
  function lightboxStageKind() {
    const stage = document.getElementById('lightbox-stage');
    if (!stage) return 'full';
    if (stage.classList.contains('lb-top')) return 'top';
    if (stage.classList.contains('lb-low')) return 'low';
    return 'full';
  }
  function isLightboxOpen() { return !!lightboxOpen; }
  function openLightbox(lookId, kind, trigger) {
    const l = lookId ? findLook(lookId) : null;
    const lb = document.getElementById('lightbox');
    if (!l || !lb) return;
    const cut = DRAWER_CUTS.filter(function (c) { return c.kind === kind; })[0] || DRAWER_CUTS[0];
    const stage = document.getElementById('lightbox-stage');
    const cap = document.getElementById('lightbox-cap');
    if (stage) {
      stage.classList.remove('lb-full', 'lb-top', 'lb-low');
      stage.classList.add('lb-' + cut.kind);
      /* v28: 빈 src 이미지를 초기 HTML에 두면 '깨진 이미지'로 잡히므로 열 때마다 img 를 만든다 */
      let img = document.getElementById('lightbox-img');
      if (!img) {
        img = document.createElement('img');
        img.className = 'lightbox-img';
        img.id = 'lightbox-img';
        img.decoding = 'async';
        img.alt = '';
        stage.appendChild(img);
      }
      img.src = l.image;
      img.alt = l.title + ' (' + cut.desc + ' · AI 스타일 참고 이미지)';
    }
    if (cap) cap.textContent = cut.desc + ' · ' + l.title;
    lightboxReturnFocus = trigger || null;
    lb.hidden = false;
    lightboxOpen = true;
    document.body.classList.add('lightbox-open');
    const closeBtn = document.getElementById('lightbox-close');
    if (closeBtn) closeBtn.focus();
  }
  function closeLightbox() {
    const lb = document.getElementById('lightbox');
    if (!lb || !lightboxOpen) return;
    lb.hidden = true;
    lightboxOpen = false;
    document.body.classList.remove('lightbox-open');
    const ret = lightboxReturnFocus;
    lightboxReturnFocus = null;
    if (ret && typeof ret.focus === 'function' && document.body.contains(ret)) {
      try { ret.focus(); } catch (e) { /* ignore */ }
    }
  }

  /* ─────────────────────────────────────────────
   * Phase 2: 내 코디 바구니 (localStorage yozm.bag.v1 · 서버 0 · 로그인 0)
   *  - 상품 행의 '+ 담기' / '담김 ✓' 토글로 담기
   *  - 헤더의 '바구니 (N)' 버튼으로 열기 · 열 상점은 쿠팡 단독(단일 표시) · 쿠팡 기준으로 그룹
   *  - v26: 바구니 상품도 '쿠팡 비슷한 옷 찾기' 1종으로 연결
   *  - '다음 상품 열기': 아직 안 연 상품 하나를 선택한 상점 검색으로 새 탭에 열고 ✓ 표시 (팝업 차단 회피)
   * ───────────────────────────────────────────── */
  const BAG_KEY = 'yozm.bag.v1';
  const BAG_STORES = {
    coupang: { label: '쿠팡', linkLabel: '쿠팡 비슷한 옷 찾기', rel: 'noopener noreferrer sponsored' }
  };
  const BAG_STORE_ORDER = ['coupang'];
  const BAG_NOTE = '각 상품은 AI 코디 이미지 기준 비슷한 스타일 검색 결과로 연결됩니다. 검색 결과에서 원하는 상품을 골라 판매처 장바구니·결제를 진행하세요.';
  let bagItems = [];
  let bagPref = 'coupang';
  let bagOpen = false;
  let bagBackLookId = null;
  let toastTimer = null;

  /* + 담기 직후 토스트 — '바구니에 담겼어요 (N)' + '열기 →' 바로가기 (3.8초 유지) */
  function showBagToast(n) {
    const t = document.getElementById('toast');
    if (!t) return;
    t.innerHTML = '<span class="toast-msg">바구니에 담겼어요 (' + n + ')</span>' +
      '<button type="button" class="toast-go" data-toast-open-bag>열기 →</button>';
    t.classList.add('show', 'toast-bag');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(hideToast, 3800);
  }
  function hideToast() {
    const t = document.getElementById('toast');
    if (!t) return;
    clearTimeout(toastTimer);
    t.classList.remove('show');
    toastTimer = setTimeout(function () {
      if (t.classList.contains('show')) return;
      t.innerHTML = '';
    }, 260);
  }

  function bagKey(lookId, slot) { return String(lookId) + ':' + String(slot); }
  function bagLoad() {
    try {
      const raw = localStorage.getItem(BAG_KEY);
      if (!raw) { bagItems = []; bagPref = 'coupang'; return; }
      const j = JSON.parse(raw);
      bagPref = j && BAG_STORES[j.pref] ? j.pref : 'coupang';
      const arr = j && Array.isArray(j.items) ? j.items : [];
      bagItems = arr.filter(function (x) { return x && typeof x.lookId === 'string' && typeof x.slot === 'string'; })
        .map(function (x) { return { lookId: x.lookId, slot: x.slot, opened: !!x.opened }; });
    } catch (e) { bagItems = []; bagPref = 'coupang'; }
  }
  function bagSave() {
    try { localStorage.setItem(BAG_KEY, JSON.stringify({ pref: bagPref, items: bagItems })); } catch (e) { /* ignore */ }
  }
  function bagHas(lookId, slot) {
    const k = bagKey(lookId, slot);
    return bagItems.some(function (x) { return bagKey(x.lookId, x.slot) === k; });
  }
  /* v22: 바구니에도 AI 이미지 기준 아이템명 + 추천 사이즈(기본 4종 슬롯)만 표시 */
  function bagSizeChip(look, slot) {
    const sz = sizesForLook(look);
    if (slot === 'outer') return sizeLetter(sz.outer.label);
    if (slot === 'top') return sizeLetter(sz.top.label);
    if (slot === 'bottom') return sz.bottom.inch + '인치';
    if (slot === 'shoes') return sz.shoe.label;
    return '';
  }
  function bagEntryInfo(entry) {
    const l = findLook(entry.lookId);
    const it = l && l.items ? l.items[entry.slot] : null;
    if (!l || !it) return null;
    const q = it.search_query || it.exact_search_query || '';
    const urls = {};
    BAG_STORE_ORDER.forEach(function (k) { urls[k] = marketplaceUrl(k, q, null); });
    const pref = BAG_STORES[bagPref] ? bagPref : 'coupang';
    return {
      key: bagKey(entry.lookId, entry.slot), entry: entry, look: l, slot: entry.slot,
      slotLabel: SLOT_LABELS[entry.slot] || entry.slot,
      item: it, query: q, urls: urls, prefKey: pref,
      prefUrl: urls[pref], prefStore: BAG_STORES[pref].label,
      title: it.search_desc || it.search_query || '',
      sizeChip: bagSizeChip(l, entry.slot)
    };
  }
  function bagResolved() { return bagItems.map(bagEntryInfo).filter(Boolean); }
  function bagCount() { return bagResolved().length; }
  function updateBagBadge() {
    const n = bagCount();
    const el = document.getElementById('bag-count');
    if (el) el.textContent = String(n);
    const btn = document.getElementById('bag-open-btn');
    if (btn) { btn.classList.toggle('has-items', n > 0); btn.setAttribute('aria-label', '내 코디 바구니 열기 — ' + n + '개 담김'); }
  }
  function syncBagButtons() {
    const drawer = document.getElementById('drawer');
    if (!drawer) return;
    const lid = drawerId;
    drawer.querySelectorAll('[data-bag-add]').forEach(function (b) {
      const slot = b.getAttribute('data-bag-add');
      const on = !!(lid && bagHas(lid, slot));
      b.classList.toggle('is-added', on);
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
      b.textContent = on ? '담김 ✓' : '+ 담기';
    });
    syncDrawerBagBtn();
  }
  function bagHTML() {
    const list = bagResolved();
    const unopened = list.filter(function (x) { return !x.entry.opened; }).length;
    const groups = [];
    list.forEach(function (x) {
      let g = groups.filter(function (gr) { return gr.name === x.prefStore; })[0];
      if (!g) { g = { name: x.prefStore, items: [] }; groups.push(g); }
      g.items.push(x);
    });
    const body = !list.length ?
      '<p class="bag-empty" role="status">아직 담긴 상품이 없어요.<br>룩 상세 화면에서 상품 행의 <strong>+ 담기</strong>를 누르면 여기에 모여요.</p>' :
      groups.map(function (g) {
        return '<section class="bag-group" data-store="' + esc(g.name) + '">' +
          '<div class="bag-group-head"><h3>' + esc(g.name) + ' <em>(' + g.items.length + ')</em></h3><span>' + g.items.length + '개</span></div>' +
          '<ul class="bag-list">' + g.items.map(function (x) {
            const links = BAG_STORE_ORDER.map(function (k) {
              const s = BAG_STORES[k];
              const cls = 'buy ' + (k === x.prefKey ? 'buy-primary' : 'buy-search');
              return '<a class="' + cls + '" href="' + esc(x.urls[k]) + '" target="_blank" rel="' + s.rel + '" data-bag-open-key="' + esc(x.key) + '" aria-label="' + esc(x.title + ' — ' + s.linkLabel) + '">' + esc(s.linkLabel) + '<span class="buy-arrow" aria-hidden="true">↗</span></a>';
            }).join('');
            return '<li class="bag-item' + (x.entry.opened ? ' is-opened' : '') + '" data-bag-key="' + esc(x.key) + '" data-store="' + esc(x.prefStore) + '">' +
              '<div class="bag-item-main">' +
              '<p class="bag-item-brand">' + esc(x.look.title) + ' · ' + esc(x.slotLabel) + '</p>' +
              '<p class="bag-item-name">' + esc(x.title) + '</p>' +
              '<p class="bag-item-meta">' + (x.entry.opened ? '✓ 열었음' : '아직 안 열음') + '</p>' +
              '</div>' +
              '<div class="bag-item-side">' +
              (x.sizeChip ? '<span class="size-chip">' + esc(x.sizeChip) + '</span>' : '') +
              '<div class="buy-row">' + links + '</div>' +
              '<button class="bag-remove" type="button" data-bag-remove="' + esc(x.key) + '" aria-label="바구니에서 빼기 — ' + esc(x.title) + '">×</button>' +
              '</div></li>';
          }).join('') + '</ul></section>';
      }).join('');
    const nextLabel = !list.length ? '다음 상품 이동' : (unopened ? '다음 상품 이동 (남은 ' + unopened + '개) →' : '모두 열었어요');
    const backBtn = bagBackLookId ? '<button class="bag-back-look" type="button" data-bag-back-look>← 룩으로</button>' : '';
    return '<div class="drawer-panel bag-panel" role="document">' +
      '<div class="drawer-topbar bag-topbar">' +
      '<span class="drawer-topbar-label">바구니</span>' +
      '<button class="drawer-close bag-close" type="button" aria-label="바구니 닫기">' +
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M6 6l12 12M18 6L6 18"/></svg></button>' +
      '</div>' +
      '<div class="bag-head">' +
      backBtn +
      '<p class="drawer-kicker">MY LOOK BAG · 내 코디 바구니</p>' +
      '<h2 class="drawer-title" id="bag-title">내 코디 바구니 <span class="bag-head-count">' + list.length + '개</span></h2>' +
      '<p class="bag-note">' + esc(BAG_NOTE) + '</p>' +
      '<div class="bag-pref-row" role="group" aria-label="열 상점">' +
      '<span class="bag-pref-label">열 상점</span>' +
      '<span class="bag-pref-single">' + esc(BAG_STORES[BAG_STORE_ORDER[0]].label) + '</span>' +
      '<span class="bag-pref-hint">모든 상품이 쿠팡 비슷한 옷 찾기 검색으로 연결돼요</span>' +
      '</div></div>' +
      '<p class="affiliate-inline bag-affiliate" id="bag-affiliate-notice" role="note">' + esc(COUPANG_DISCLOSURE) + '</p>' +
      '<div class="bag-body" id="bag-body">' + body + '</div>' +
      '<div class="bag-foot">' +
      '<div class="bag-total"><span>담은 아이템 <strong id="bag-total-count">' + list.length + '개</strong></span></div>' +
      '<div class="bag-actions">' +
      '<button type="button" class="bag-next" id="bag-next"' + (unopened ? '' : ' disabled') + '>' + esc(nextLabel) + '</button>' +
      '<button type="button" class="bag-clear" id="bag-clear"' + (list.length ? '' : ' disabled') + '>전체 비우기</button>' +
      '</div></div></div>';
  }
  function renderBag() {
    if (!bagOpen) return;
    const d = document.getElementById('bag-drawer');
    if (!d || d.hidden) return;
    d.innerHTML = bagHTML();
    bindBag(d);
  }
  function bindBag(d) {
    d.onclick = function (ev) {
      const t = ev.target;
      if (t.closest('.bag-close')) { closeBag(); return; }
      if (t.closest('[data-bag-back-look]')) {
        const backId = bagBackLookId;
        const histSt = histGet();
        if (histSt && histSt.yozm === 'bag' && histSt.fromLook && findLook(histSt.fromLook)) { histBackToPrev(); return; }
        bagBackLookId = null;
        closeBag();
        if (backId) setTimeout(function () { openDrawer(backId); }, 240);
        return;
      }
      const rm = t.closest('[data-bag-remove]');
      if (rm) {
        const k = rm.getAttribute('data-bag-remove');
        bagItems = bagItems.filter(function (x) { return bagKey(x.lookId, x.slot) !== k; });
        bagSave(); updateBagBadge(); syncBagButtons(); renderBag(); return;
      }
      if (t.closest('#bag-next')) { openNextBagItem(); return; }
      if (t.closest('#bag-clear')) { bagItems = []; bagSave(); updateBagBadge(); syncBagButtons(); renderBag(); return; }
      const lnk = t.closest ? t.closest('a[data-bag-open-key]') : null;
      if (lnk) { const k = lnk.getAttribute('data-bag-open-key'); setTimeout(function () { markBagOpened(k); }, 40); }
    };
  }
  function markBagOpened(k) {
    const it = bagItems.filter(function (x) { return bagKey(x.lookId, x.slot) === k; })[0];
    if (!it || it.opened) return;
    it.opened = true; bagSave(); renderBag();
  }
  function openNextBagItem() {
    const next = bagResolved().filter(function (x) { return !x.entry.opened; })[0];
    if (!next) return;
    saveReturnState(); /* v24: 외부 상점으로 떠나기 직전 복귀 스냅샷 */
    try { window.open(next.prefUrl, '_blank', 'noopener,noreferrer'); } catch (e) { /* ignore */ }
    next.entry.opened = true;
    bagSave();
    renderBag();
  }
  function toggleBagItem(lookId, slot) {
    const k = bagKey(lookId, slot);
    const i = bagItems.findIndex(function (x) { return bagKey(x.lookId, x.slot) === k; });
    if (i === -1) {
      bagItems.push({ lookId: lookId, slot: slot, opened: false });
      bagSave(); updateBagBadge(); syncBagButtons(); renderBag();
      showBagToast(bagCount());
    } else {
      bagItems.splice(i, 1);
      bagSave(); updateBagBadge(); syncBagButtons(); renderBag();
      hideToast();
    }
  }
  /* ── v24: UI 열기/닫기 (히스토리 무변경) ─────────────────────────── */
  function uiOpenBag(fromLookId) {
    const d = document.getElementById('bag-drawer');
    const bd = document.getElementById('bag-backdrop');
    if (!d || !bd) return;
    const currentLook = (typeof fromLookId === 'string' && findLook(fromLookId)) ? fromLookId : drawerId;
    if (drawerId) uiCloseDrawer();
    bagBackLookId = currentLook || null;
    hideToast();
    bagOpen = true;
    d.innerHTML = bagHTML();
    d.hidden = false; bd.hidden = false;
    document.body.classList.add('drawer-open');
    void d.offsetWidth;
    d.classList.add('is-open'); bd.classList.add('is-open');
    bindBag(d);
    const cb = d.querySelector('.bag-close');
    if (cb) cb.focus();
  }
  function uiCloseBag() {
    const d = document.getElementById('bag-drawer');
    const bd = document.getElementById('bag-backdrop');
    if (!d || d.hidden) { bagOpen = false; bagBackLookId = null; return; }
    bagOpen = false;
    bagBackLookId = null;
    d.classList.remove('is-open');
    if (bd) bd.classList.remove('is-open');
    if (!drawerId) document.body.classList.remove('drawer-open');
    setTimeout(function () {
      if (bagOpen) return; /* 그 사이 다시 열렸으면 유지 */
      d.hidden = true; d.innerHTML = '';
      if (bd) bd.hidden = true;
    }, 220);
  }
  function uiOpenDrawer(id) {
    const l = findLook(id);
    if (!l) return;
    const drawer = document.getElementById('drawer');
    const bd = document.getElementById('drawer-backdrop');
    if (!drawer || !bd) return;
    if (bagOpen) uiCloseBag();
    drawerId = id;
    drawer.innerHTML = drawerShell(l);
    drawer.hidden = false;
    bd.hidden = false;
    document.body.classList.add('drawer-open');
    /* 강제 리플로우 후 슬라이드 인 */
    void drawer.offsetWidth;
    drawer.classList.add('is-open');
    bd.classList.add('is-open');
    refreshDrawerDynamic();
    bindDrawer(drawer);
    const closeBtn = drawer.querySelector('.drawer-close');
    if (closeBtn) closeBtn.focus();
  }
  function uiCloseDrawer() {
    closeLightbox();
    const drawer = document.getElementById('drawer');
    const bd = document.getElementById('drawer-backdrop');
    if (!drawer || drawer.hidden) { drawerId = null; return; }
    drawer.classList.remove('is-open');
    if (bd) bd.classList.remove('is-open');
    if (!bagOpen) document.body.classList.remove('drawer-open');
    drawerId = null;
    setTimeout(function () {
      if (drawerId) return; /* 그 사이 다시 열렸으면 유지 */
      drawer.hidden = true;
      drawer.innerHTML = '';
      if (bd) bd.hidden = true;
    }, 220);
  }

  /* ── v24: 브라우저 히스토리 상태 (home · look · bag) ─────────────── */
  function histGet() {
    try { return history.state; } catch (e) { return null; }
  }
  function histUrlWithoutLook() {
    try {
      const u = new URL(location.href);
      u.searchParams.delete('look');
      return u.pathname + u.search;
    } catch (e) { return location.pathname + location.search; }
  }
  function histUrlForLook(id) {
    try {
      const u = new URL(location.href);
      if (id) u.searchParams.set('look', id); else u.searchParams.delete('look');
      return u.pathname + u.search;
    } catch (e) { return location.pathname + location.search; }
  }
  function histReplace(state, url) {
    try {
      history.replaceState(state, '', url == null ? (location.pathname + location.search) : url);
    } catch (e) { /* ignore */ }
    syncLookCanonical();
  }
  function histPush(state, url) {
    try {
      history.pushState(state, '', url == null ? (location.pathname + location.search) : url);
    } catch (e) { /* ignore */ }
    syncLookCanonical();
  }
  function histBackToPrev() {
    if (histBackPending) return;
    histBackPending = true;
    try { history.back(); } catch (e) { histBackPending = false; return; }
    clearTimeout(histBackTimer);
    histBackTimer = setTimeout(function () {
      if (!histBackPending) return;
      histBackPending = false;
      applyHistoryState(histGet()); /* history.back() 이 popstate 를 일으키지 않은 경우 안전 복구 */
    }, 600);
  }
  function applyHistoryState(st) {
    syncLookCanonical();
    const hasLook = !!(st && st.yozm === 'look' && findLook(st.id));
    if (hasLook) {
      if (bagOpen) uiCloseBag();
      const dr = document.getElementById('drawer');
      if (drawerId !== st.id || !dr || dr.hidden) uiOpenDrawer(st.id);
      return;
    }
    if (st && st.yozm === 'bag' && (!st.fromLook || findLook(st.fromLook))) {
      if (drawerId) uiCloseDrawer();
      if (!bagOpen) uiOpenBag(st.fromLook || undefined);
      return;
    }
    /* 메인(home) 또는 알 수 없는 상태 → 모든 오버레이를 닫고 메인으로 */
    if (drawerId) uiCloseDrawer();
    if (bagOpen) uiCloseBag();
    if (!st || st.yozm !== 'home') histReplace({ yozm: 'home' }, histUrlWithoutLook());
  }

  /* ── v24: 외부 링크 복귀 스냅샷 (sessionStorage) ─────────────────── */
  function saveReturnState() {
    try {
      sessionStorage.setItem(RETURN_KEY, JSON.stringify({
        lookId: drawerId || bagBackLookId || null,
        bagOpen: !!bagOpen,
        scrollY: Math.round(window.scrollY || window.pageYOffset || 0),
        t: Date.now()
      }));
    } catch (e) { /* ignore */ }
  }
  function readReturnState() {
    try {
      const raw = sessionStorage.getItem(RETURN_KEY);
      if (!raw) return null;
      const st = JSON.parse(raw);
      if (!st || typeof st !== 'object') return null;
      if (st.t && (Date.now() - st.t) > RETURN_TTL) return null;
      return {
        lookId: (typeof st.lookId === 'string' && findLook(st.lookId)) ? st.lookId : null,
        bagOpen: !!st.bagOpen,
        scrollY: Math.max(0, Number(st.scrollY) || 0)
      };
    } catch (e) { return null; }
  }
  function clearReturnState() {
    try { sessionStorage.removeItem(RETURN_KEY); } catch (e) { /* ignore */ }
  }

  /* ── v24: 공개 동작 — 열 때 pushState, 닫기(×·배경·ESC)는 history.back() ── */
  function openBag(fromLookId) {
    const d = document.getElementById('bag-drawer');
    const bd = document.getElementById('bag-backdrop');
    if (!d || !bd || bagOpen) return;
    const valid = (typeof fromLookId === 'string' && findLook(fromLookId)) ? fromLookId : null;
    const fromLook = valid || (drawerId && findLook(drawerId) ? drawerId : null);
    const st = histGet();
    if (!(st && st.yozm === 'bag')) {
      histPush({ yozm: 'bag', fromLook: fromLook || null },
        fromLook ? histUrlForLook(fromLook) : histUrlWithoutLook());
    }
    uiOpenBag(fromLook || undefined);
  }
  function closeBag() {
    if (!bagOpen) return;
    clearReturnState();
    const st = histGet();
    if (st && st.yozm === 'bag') { histBackToPrev(); return; }
    uiCloseBag();
    histReplace({ yozm: 'home' }, histUrlWithoutLook());
  }
  function openDrawer(id) {
    if (!findLook(id)) return;
    const drawerEl = document.getElementById('drawer');
    const bdEl = document.getElementById('drawer-backdrop');
    if (!drawerEl || !bdEl) return;
    const st = histGet();
    if (st && st.yozm === 'look') {
      if (st.id === id && drawerId === id && !bagOpen) return; /* 같은 룩 재호출 */
      /* 이미 룩 히스토리 위에서 다른 룩으로 전환(예: 연속 openDetail) → 항목 교체 */
      histReplace({ yozm: 'look', id: id }, histUrlForLook(id));
    } else if (st && st.yozm === 'bag') {
      histReplace({ yozm: 'look', id: id }, histUrlForLook(id));
    } else {
      histPush({ yozm: 'look', id: id }, histUrlForLook(id));
    }
    uiOpenDrawer(id);
  }
  function closeDrawer() {
    if (!drawerId) return;
    clearReturnState();
    const st = histGet();
    if (st && st.yozm === 'look') { histBackToPrev(); return; }
    uiCloseDrawer();
    histReplace({ yozm: 'home' }, histUrlWithoutLook());
  }

  /* ── v24: 첫 진입 상태 정리 (딥링크 보호 · 복귀 스냅샷 복구) ──────── */
  function initHistoryState(params) {
    const lookParam = params.get('look');
    const lookValid = (lookParam && findLook(lookParam)) ? lookParam : null;
    const cur = histGet();
    const curYozm = cur && typeof cur === 'object' ? cur.yozm : null;

    if (lookValid) {
      if (curYozm === 'look' && cur.id === lookValid) {
        /* 같은 룩 항목 새로고침 — 아래에 이미 메인 항목이 있으므로 그대로 복원 */
        uiOpenDrawer(lookValid);
      } else if (curYozm === 'bag' && cur.fromLook === lookValid) {
        /* 룩 위에 바구니가 떠 있던 상태로 새로고침 — 스택(아래 룩 · 위 바구니) 유지 */
        uiOpenDrawer(lookValid);
        uiOpenBag(lookValid);
      } else if (curYozm === 'bag') {
        histReplace({ yozm: 'look', id: lookValid }, histUrlForLook(lookValid));
        uiOpenDrawer(lookValid);
      } else {
        /* 딥링크 직접 진입 — 메인 상태를 아래에 깔고 룩 상태를 푸시 → 뒤로가기 = 요즘룩 메인 */
        histReplace({ yozm: 'home' }, histUrlWithoutLook());
        histPush({ yozm: 'look', id: lookValid }, histUrlForLook(lookValid));
        uiOpenDrawer(lookValid);
      }
    } else if (curYozm === 'bag' && (!cur.fromLook || findLook(cur.fromLook))) {
      /* 바구니 상태 새로고침 */
      uiOpenBag(cur.fromLook || undefined);
    } else if (curYozm === 'look' && findLook(cur.id)) {
      /* URL 에 look 이 없는데 상태가 룩인 경우 복원 */
      histReplace({ yozm: 'look', id: cur.id }, histUrlForLook(cur.id));
      uiOpenDrawer(cur.id);
    } else {
      /* 메인 상태 보장 (잘못된 ?look= 값은 주소에서 제거) */
      histReplace({ yozm: 'home' }, lookParam ? histUrlWithoutLook() : null);
    }

    /* 외부 링크(쿠팡) 왕복 후 돌아온 경우: sessionStorage 스냅샷 복구 */
    const saved = readReturnState();
    if (saved) {
      clearReturnState();
      const stNow = histGet() || {};
      const bagShown = stNow.yozm === 'bag';
      let openLookId = stNow.yozm === 'look' ? stNow.id : (bagShown ? (stNow.fromLook || null) : null);
      if (!openLookId && saved.lookId && findLook(saved.lookId)) {
        histPush({ yozm: 'look', id: saved.lookId }, histUrlForLook(saved.lookId));
        uiOpenDrawer(saved.lookId);
        openLookId = saved.lookId;
      }
      const stAfterLook = histGet() || {};
      if (saved.bagOpen && stAfterLook.yozm !== 'bag') {
        if (openLookId) {
          histPush({ yozm: 'bag', fromLook: openLookId }, histUrlForLook(openLookId));
          uiOpenBag(openLookId);
        } else {
          histPush({ yozm: 'bag', fromLook: null }, histUrlWithoutLook());
          uiOpenBag();
        }
      }
      if (saved.scrollY) {
        const sy = saved.scrollY;
        setTimeout(function () { try { window.scrollTo(0, sy); } catch (e) { /* ignore */ } }, 0);
      }
    }
    syncLookCanonical();
    appInited = true;
  }

  function bindDrawer(drawer) {
    const closeBtn = drawer.querySelector('.drawer-close');
    if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
    const prof = drawer.querySelector('#drawer-profile');
    if (prof) {
      prof.addEventListener('change', function () { commitProfile(readProfileFrom(prof)); });
    }
    drawer.onchange = function () { /* v28: 선택 아이템 체크박스 섹션 제거 — 드로어 내 체크박스 없음 */ };
    drawer.onclick = function (ev) {
      const cut = ev.target.closest ? ev.target.closest('[data-zoom]') : null;
      if (cut && drawerId) { openLightbox(drawerId, cut.getAttribute('data-zoom'), cut); return; }
      const favBtn = ev.target.closest ? ev.target.closest('[data-fav-toggle]') : null;
      if (favBtn) { toggleFav(favBtn.getAttribute('data-fav-toggle')); return; }
      const shBtn = ev.target.closest ? ev.target.closest('[data-share]') : null;
      if (shBtn) { shareLook(shBtn.getAttribute('data-share')); return; }
      const add = ev.target.closest ? ev.target.closest('[data-bag-add]') : null;
      if (add && drawerId) { toggleBagItem(drawerId, add.getAttribute('data-bag-add')); return; }
      const openBagBtn = ev.target.closest ? ev.target.closest('[data-open-bag]') : null;
      if (openBagBtn) { const ret = drawerId; openBag(ret || undefined); return; }
      if (ev.target === drawer) closeDrawer();
    };
  }

  function bindV3Events() {
    /* 성별 · 연령 · 컨셉 필터 pills */
    document.querySelectorAll('.pill[data-fk]').forEach(function (b) {
      b.addEventListener('click', function () { setFilter(b.getAttribute('data-fk'), b.getAttribute('data-fv')); });
    });

    /* 키워드 검색창 — 입력 즉시 실시간 필터 · × 지우기 · ESC 초기화 */
    const search = document.getElementById('look-search');
    const searchClear = document.getElementById('look-search-clear');
    if (search) {
      search.addEventListener('input', function () {
        keywordFilter = search.value.slice(0, 40);
        syncSearchUI();
        renderGallery();
      });
      search.addEventListener('keydown', function (ev) {
        if (ev.key === 'Escape' && search.value) { ev.preventDefault(); ev.stopPropagation(); setKeyword(''); }
        else if (ev.key === 'Enter') { ev.preventDefault(); }
      });
    }
    if (searchClear) {
      searchClear.addEventListener('click', function () {
        setKeyword('');
        if (search) search.focus();
      });
    }
    syncSearchUI();

    /* 인라인 내 정보 바 — 성별·연령 변경은 갤러리 필터와 즉시 동기화 */
    const info = document.getElementById('info-form');
    if (info) {
      info.addEventListener('change', function () { commitProfile(readProfileFrom(info)); });
      let t = null;
      info.addEventListener('input', function (ev) {
        const el = ev.target;
        if (!el || el.tagName !== 'INPUT' || el.type === 'radio') return;
        const v = parseInt(el.value, 10);
        const min = parseInt(el.min, 10), max = parseInt(el.max, 10);
        if (isNaN(v) || v < min || v > max) return; /* 입력 중 범위 밖 값은 change에서 보정 */
        clearTimeout(t);
        t = setTimeout(function () { commitProfile(readProfileFrom(info)); }, 180);
      });
      info.addEventListener('keydown', function (ev) {
        if (ev.key === 'Enter') { ev.preventDefault(); commitProfile(readProfileFrom(info), { apply: true }); }
      });
      info.addEventListener('submit', function (ev) {
        ev.preventDefault();
        commitProfile(readProfileFrom(info), { apply: true });
        /* v27: 모바일은 추천 보기 후 내 정보 바를 다시 접어 사진을 보여 줌 */
        if (isMobileLayout()) setInfoOpen(false);
        const lb = document.getElementById('lookbook');
        if (lb) lb.scrollIntoView({ behavior: 'smooth', block: 'start' });
      });
    }

    /* v27: 모바일 내 정보 바 접기/펼치기 토글 */
    const infoToggle = document.getElementById('info-toggle');
    if (infoToggle) {
      infoToggle.addEventListener('click', function () {
        const bar = document.getElementById('info');
        setInfoOpen(!(bar && bar.classList.contains('is-open')));
      });
    }

    const apply = document.getElementById('info-apply');
    if (apply) {
      apply.addEventListener('click', function () {
        const root = document.getElementById('info-form');
        if (root) commitProfile(readProfileFrom(root), { apply: true });
      });
    }

    /* 헤더 내 사이즈 → 인라인 바 포커스 */
    const focusBtn = document.getElementById('size-focus-btn');
    if (focusBtn) {
      focusBtn.addEventListener('click', function () {
        const bar = document.getElementById('info');
        const hInput = document.querySelector('#info-form [data-pf="h"]');
        /* v27: 모바일에서 내 정보 바가 접혀 있으면 펼친 뒤 키 입력으로 포커스 */
        if (bar && !bar.classList.contains('is-open')) setInfoOpen(true);
        if (bar) bar.scrollIntoView({ behavior: 'smooth', block: 'center' });
        if (hInput) setTimeout(function () { hInput.focus(); hInput.select && hInput.select(); }, 260);
      });
    }

    /* v23: ♥ 찜 모아보기 필터 · 날씨 배너 원클릭 필터 */
    const favFilterBtn = document.getElementById('fav-filter-btn');
    if (favFilterBtn) favFilterBtn.addEventListener('click', function () { favOnly = !favOnly; renderGallery(); });
    const weatherBtn = document.getElementById('weather-btn');
    if (weatherBtn) weatherBtn.addEventListener('click', applyWeatherFilter);

    /* v26: 경량 클릭 통계 — 구매 검색 버튼(쿠팡) 클릭을 로컬 카운터에 누적 */
    document.addEventListener('click', function (ev) {
      const a = ev.target && ev.target.closest ? ev.target.closest('a.buy') : null;
      if (!a) return;
      const href = String(a.getAttribute('href') || '');
      if (href.indexOf('coupang.com') !== -1) recordClick('coupang');
    }, true);

    /* v24: 뒤로가기(popstate) — 바구니 → 룩 → 메인 순서로 복귀 */
    window.addEventListener('popstate', function () {
      histBackPending = false;
      clearTimeout(histBackTimer);
      const st = histGet();
      applyHistoryState(st);
      if (!st || !st.yozm || st.yozm === 'home') clearReturnState();
    });
    /* v24: 외부 구매 링크(쿠팡) 클릭 직전 복귀 스냅샷 저장 (인앱 브라우저 왕복 대비) */
    document.addEventListener('click', function (ev) {
      const a = ev.target && ev.target.closest ? ev.target.closest('a[href]') : null;
      if (!a) return;
      const href = String(a.getAttribute('href') || '');
      if (!/^https?:\/\//i.test(href)) return;
      if (href.indexOf(location.origin + '/') === 0) return;
      saveReturnState();
    }, true);
    /* v24: bfcache 복원처럼 페이지가 살아 돌아온 경우에는 UI 가 그대로이므로 스냅샷 정리 */
    window.addEventListener('pageshow', function (ev) {
      if (ev.persisted && appInited) clearReturnState();
    });

    /* 갤러리 카드 클릭 → 상세 드로어 (찜 버튼은 드로어를 열지 않음) */
    const grid = document.getElementById('look-grid');
    if (grid) {
      grid.addEventListener('click', function (ev) {
        const fav = ev.target.closest ? ev.target.closest('[data-fav]') : null;
        if (fav) { ev.preventDefault(); toggleFav(fav.getAttribute('data-fav')); return; }
        const btn = ev.target.closest ? ev.target.closest('[data-open]') : null;
        if (!btn) return;
        /* v31: 카드가 <a href="/look/<id>/"> — 일반 클릭은 드로어 UX 유지, 새 탭/수정키 클릭은 정적 페이지로 */
        if (btn.tagName === 'A' && ev.button === 0 && !ev.metaKey && !ev.ctrlKey && !ev.shiftKey && !ev.altKey) ev.preventDefault();
        openDrawer(btn.getAttribute('data-open'));
      });
    }

    /* 드로어 닫기: 배경 클릭 · ESC */
    const bd = document.getElementById('drawer-backdrop');
    if (bd) bd.addEventListener('click', closeDrawer);
    const bagBtn = document.getElementById('bag-open-btn');
    if (bagBtn) bagBtn.addEventListener('click', function () { openBag(); });
    const bagBd = document.getElementById('bag-backdrop');
    if (bagBd) bagBd.addEventListener('click', closeBag);
    const toastEl = document.getElementById('toast');
    if (toastEl) toastEl.addEventListener('click', function (ev) {
      if (ev.target.closest && ev.target.closest('[data-toast-open-bag]')) { hideToast(); openBag(); }
    });
    document.addEventListener('keydown', function (ev) {
      if (ev.key === 'Escape' && lightboxOpen) { ev.preventDefault(); closeLightbox(); }
      else if (ev.key === 'Escape' && drawerId) { ev.preventDefault(); closeDrawer(); }
      else if (ev.key === 'Escape' && bagOpen) { ev.preventDefault(); closeBag(); }
    });
    /* v28: 라이트박스 닫기 — 배경 클릭 · 닫기 버튼 */
    const lb = document.getElementById('lightbox');
    if (lb) {
      lb.addEventListener('click', function (ev) {
        if (ev.target === lb) { closeLightbox(); return; }
        if (ev.target.closest && ev.target.closest('#lightbox-close')) closeLightbox();
      });
    }
  }

  /* 단일 SITE_URL 설정으로 canonical·og:url 동기화 */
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

  function loadCatalog() {
    if (typeof fetch !== 'function') return Promise.reject(new Error('no fetch'));
    return fetch(CATALOG_URL, { cache: 'no-store' })
      .then(function (r) { if (!r.ok) throw new Error('catalog ' + r.status); return r.json(); })
      .then(function (j) {
        CATALOG_META = j.meta || null;
        LOOKS = (Array.isArray(j.looks) ? j.looks : []).map(deriveLook);
      });
  }

  function initV3() {
    const params = new URLSearchParams(location.search);
    const initial = readProfile() || defaultProfile();
    const next = Object.assign({}, initial);
    const qg = params.get('g'), qage = params.get('age'), qh = params.get('h'), qw = params.get('w'), qf = params.get('f');
    if (qg) next.g = qg;
    if (qage) next.age = qage;
    if (qh) next.h = qh;
    if (qw) next.w = qw;
    if (qf) next.f = qf;
    profile = sanitizeProfile(next);
    bagLoad();
    favLoad();
    statsLoad();
    updateBagBadge();
    const qc = params.get('c');
    conceptFilter = CONCEPT_KEYS.indexOf(qc) !== -1 ? qc : 'all';
    saveProfile();
    syncInfoBar();
    syncFilterPills();
    bindV3Events();
    renderGallery();
    loadWeather();
    const notice = document.getElementById('affiliate-notice-foot');
    if (notice) notice.textContent = affiliateNoticeText();
    initHistoryState(params);
    if (location.hash === '#info' || location.hash === '#size') {
      const bar = document.getElementById('info');
      const hInput = document.querySelector('#info-form [data-pf="h"]');
      setInfoOpen(true);
      if (bar) bar.scrollIntoView({ block: 'center' });
      if (hInput) hInput.focus();
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    syncSiteUrl();
    if (!D) return; /* 부가 페이지 */
    if (!document.getElementById('look-grid')) return;
    loadTrends().then(loadCatalog).then(initV3).catch(function (err) {
      if (window.console && console.error) console.error('yozm init failed:', err);
      const grid = document.getElementById('look-grid');
      if (grid) grid.innerHTML = '<p class="look-empty" role="status">룩북을 불러오지 못했어요. 잠시 후 새로고침해 주세요.</p>';
      const cnt = document.getElementById('look-count');
      if (cnt) cnt.textContent = '0 LOOKS';
    });
  });

  /* 검증·확장용 공개 핸들 */
  window.YOZM_APP = {
    computeResult: computeResult,
    computeSizes: computeSizes,
    sanitizeState: sanitizeState,
    sanitizeProfile: sanitizeProfile,
    buildQuery: buildQuery,
    detectSeason: detectSeason,
    setTrendsForTest: function (t) { TRENDS = t; },
    getTrends: function () { return TRENDS; },
    AFFILIATE_CONFIG: AFFILIATE_CONFIG,
    AFFILIATE_MAP: AFFILIATE_MAP,
    COUPANG_PARTNER_TAG: COUPANG_PARTNER_TAG,
    COUPANG_DISCLOSURE: COUPANG_DISCLOSURE,
    marketplaceUrl: marketplaceUrl,
    productUrlFor: productUrlFor,
    affiliateNoticeText: affiliateNoticeText,
    supportCount: { gender: 3, age: 4, style: 5, season: 3, budget: 3, fit: 4 },
    /* v3 */
    getLooks: function () { return LOOKS; },
    getCatalogMeta: function () { return CATALOG_META; },
    getProfile: function () { return Object.assign({}, profile); },
    setProfile: function (p) { commitProfile(Object.assign({}, profile, p)); },
    getFilters: filterState,
    setFilter: setFilter,
    getKeyword: function () { return keywordFilter; },
    setKeyword: setKeyword,
    parseKeywordQuery: parseKeywordQuery,
    isAdultGuard: function () { return !!adultApplied; },
    /* v28: 룩 이미지 3컷 · 라이트박스 */
    isLightboxOpen: isLightboxOpen,
    openLightbox: function (lookId, kind) { openLightbox(lookId, kind, null); },
    closeLightbox: closeLightbox,
    sizesForLook: sizesForLook,
    sizeBadgeText: sizeBadgeText,
    storeLabel: storeLabel,
    fmtKRW: fmtKRW,
    renderGallery: renderGallery,
    openDetail: openDrawer,
    closeDetail: closeDrawer,
    getOpenDetail: function () { return drawerId; },
    modelSpecShort: modelSpecShort,
    /* Phase 2: 내 코디 바구니 */
    getBag: function () { return { pref: bagPref, items: bagItems.map(function (x) { return Object.assign({}, x); }) }; },
    getBagResolved: function () { return bagResolved().map(function (x) { return { key: x.key, store: x.prefStore, url: x.prefUrl, opened: !!x.entry.opened }; }); },
    addToBag: function (lookId, slot) { if (!bagHas(lookId, slot)) toggleBagItem(lookId, slot); },
    removeFromBag: function (lookId, slot) { if (bagHas(lookId, slot)) toggleBagItem(lookId, slot); },
    clearBag: function () { bagItems = []; bagSave(); updateBagBadge(); syncBagButtons(); renderBag(); },
    setBagPref: function (p) { bagPref = BAG_STORES[p] ? p : 'coupang'; bagSave(); renderBag(); },
    openBag: function () { openBag(); },
    closeBag: closeBag,
    isBagOpen: function () { return bagOpen; },
    updateBagBadge: updateBagBadge,
    /* v23: 찜·공유·날씨·클릭통계 */
    getFavs: function () { return favIds.slice(); },
    isFav: isFav,
    toggleFav: function (id) { return toggleFav(id); },
    setFav: function (id, on) { if (!!on !== isFav(id)) toggleFav(id); },
    setFavOnly: function (on) { favOnly = !!on; renderGallery(); },
    isFavOnly: function () { return favOnly; },
    shareLook: shareLook,
    shareUrl: shareUrl,
    getWeather: function () { return { temp: weatherTemp, appliedKeyword: weatherAppliedKw }; },
    getClickStats: statsSnapshot
  };
  window.__yozmStats = statsSnapshot;
})();
