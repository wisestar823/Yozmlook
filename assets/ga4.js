/* 요즘룩 (YOZM LOOK) — Google Analytics 4 (yozmlook.com 전용 속성 572181477 · G-YH11GGJFCE)
   Self-hosted loader: _headers CSP 는 script-src 'self' + https://www.googletagmanager.com 만 허용 (인라인 <script> 0).
   - 내부 QA/테스트 제외: localhost · 127.0.0.1 · file:// · ?qa=1 에서는 gtag.js 요청·이벤트·쿠키를 만들지 않음.
   - Google Consent Mode v2 기본값 (NumMeter 와 동일 패턴):
     EEA 30개국 + 영국 + 스위스: 모든 저장 denied (쿠키 없는 익명 핑만 전송)
     그 외 전 세계: analytics_storage granted, 광고 신호(ad_storage·ad_user_data·ad_personalization)는 전 지역 denied (이 사이트는 광고 픽셀 없음)
   - 위임 클릭 이벤트 수집 (capture 단계 · app.js 무수정 · 나중에 인기 룩/선물 상단 재배치용):
       look_click   — 룩 카드 클릭 / 룩 상세 드로어 열기 (look_id, category, look_age, look_gender, page_path)
       gift_click   — /gift/ 선물 카드 · 선물 추천 바로가기 클릭 (gift_id, gift_title, page_path)
       shop_click   — 외부 쿠팡 검색 / '쿠팡 비슷한 옷 찾기' 링크 클릭 (label, url_host, look_id, slot, gift_id, page_path)
       filter_click — 컨셉 · 선물 필터 · 성별 · 연령 · 핏 · 날씨 · 찜 · 검색어 필터 (filter_type, filter_value, page_path)
   - 파라미터에는 룩북 입력값(키·몸무게)이나 문의 내용 등 개인정보를 담지 않음. */
(function () {
  'use strict';

  var MEASUREMENT_ID = 'G-YH11GGJFCE';

  var host = '';
  var search = '';
  var isFile = false;
  try { host = String(location.hostname || ''); } catch (e) { host = ''; }
  try { search = String(location.search || ''); } catch (e) { search = ''; }
  try { isFile = location.protocol === 'file:'; } catch (e) { isFile = false; }

  var isQa = isFile || host === 'localhost' || host === '127.0.0.1' || host === '::1' || host === '0.0.0.0' ||
    /(?:^|[?&])qa=1(?:&|$)/.test(search);
  if (isQa) return; /* internal QA: no gtag.js, no events, no cookies */

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;

  window.gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    analytics_storage: 'denied',
    region: ['AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR', 'HU', 'IS', 'IE', 'IT', 'LV', 'LI', 'LT', 'LU', 'MT', 'NL', 'NO', 'PL', 'PT', 'RO', 'SK', 'SI', 'ES', 'SE', 'GB', 'CH']
  });
  window.gtag('consent', 'default', {
    ad_storage: 'denied',
    ad_user_data: 'denied',
    ad_personalization: 'denied',
    analytics_storage: 'granted'
  });
  window.gtag('js', new Date());
  window.gtag('config', MEASUREMENT_ID, { transport_type: 'beacon', send_page_view: true });

  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + MEASUREMENT_ID;
  document.head.appendChild(s);

  /* ── 위임 클릭 이벤트 ───────────────────────────── */
  function pagePath() {
    try { return String(location.pathname || '/'); } catch (e) { return '/'; }
  }
  function clip(v, n) {
    return String(v == null ? '' : v).replace(/[\s\u00a0]+/g, ' ').trim().slice(0, n || 100);
  }
  function track(name, params) {
    if (typeof window.gtag !== 'function') return;
    var p = params || {};
    if (!p.page_path) p.page_path = pagePath();
    try { window.gtag('event', name, p); } catch (e) { /* tracking must never break the page */ }
  }
  function activeConcept() {
    var p = document.querySelector('.pill[data-fk="concept"].is-active');
    return p ? String(p.getAttribute('data-fv') || '') : '';
  }
  function lookIdFromHref(href) {
    var s = String(href || '');
    var m = /[?&]look=([^&#]+)/.exec(s);
    if (!m) m = /\/look\/([^\/?#]+)\/?(?:[?#]|$)/.exec(s); /* v31: 정적 룩 페이지 /look/<id>/ */
    if (!m) return '';
    try { return decodeURIComponent(m[1]); } catch (e) { return m[1]; }
  }
  function pathLookId() {
    var m = /^\/look\/([^\/]+)\/?$/.exec(String(location.pathname || ''));
    if (!m) return '';
    try { return decodeURIComponent(m[1]); } catch (e) { return m[1]; }
  }
  function openDrawerLookId() {
    var d = document.getElementById('drawer');
    if (!d || d.hidden) return '';
    var h = d.querySelector('[data-share], [data-fav-toggle]');
    if (!h) return '';
    return String(h.getAttribute('data-share') || h.getAttribute('data-fav-toggle') || '');
  }
  function anchorLabel(a) {
    var t = clip((a.textContent || '').replace(/[\u2197\u2192]/g, ' '), 80);
    return t || clip(a.getAttribute('aria-label') || a.getAttribute('title') || '', 100);
  }

  document.addEventListener('click', function (ev) {
    var t = ev.target;
    if (t && !t.closest && t.parentElement) t = t.parentElement;
    if (!t || !t.closest) return;
    var path = pagePath();

    /* 1) filter_click — 컨셉 pill(홈) · 대상/예산/상황 pill(선물) · 찜 · 날씨(시즌) */
    var pill = t.closest('.pill[data-fk], .pill[data-gk]');
    if (pill) {
      var fk = pill.getAttribute('data-fk');
      if (fk) track('filter_click', { filter_type: clip(fk, 30), filter_value: clip(pill.getAttribute('data-fv'), 60), page_path: path });
      else track('filter_click', { filter_type: clip(pill.getAttribute('data-gk'), 30), filter_value: clip(pill.getAttribute('data-gv'), 60), page_path: path });
    }
    var favBtn = t.closest('#fav-filter-btn');
    if (favBtn) {
      track('filter_click', { filter_type: 'fav', filter_value: favBtn.getAttribute('aria-pressed') === 'true' ? 'off' : 'on', page_path: path });
    }
    var weatherBtn = t.closest('#weather-btn');
    if (weatherBtn) {
      track('filter_click', { filter_type: 'weather', filter_value: 'season', page_path: path });
    }

    /* 2) look_click — 홈 룩 카드([data-open] · href=/look/<id>/) · 컬렉션 룩 링크(a.look-btn → /look/<id>/) */
    var openEl = t.closest('[data-open]');
    var lookLink = t.closest('a.look-btn[href], a[href*="?look="], a[href^="/look/"]');
    if (openEl || lookLink) {
      var src = openEl || lookLink;
      var lid = openEl ? String(openEl.getAttribute('data-open') || '') : lookIdFromHref(lookLink.getAttribute('href'));
      if (lid) {
        var card = src.closest('.look-card');
        var concept = activeConcept();
        var category = concept || (path.indexOf('/collections/') === 0 ? 'collection' : 'all');
        track('look_click', {
          look_id: clip(lid, 60),
          category: clip(category, 40),
          look_age: card ? clip(card.getAttribute('data-age'), 20) : '',
          look_gender: card ? clip(card.getAttribute('data-gender'), 20) : '',
          page_path: path
        });
      }
    }

    /* 3) gift_click — /gift/ 선물 카드 · 선물 추천 바로가기 링크 */
    var gcard = t.closest('.gift-card[data-id]');
    if (gcard) {
      var gname = gcard.querySelector('.gift-name');
      track('gift_click', {
        gift_id: clip(gcard.getAttribute('data-id'), 60),
        gift_title: clip(gname ? gname.textContent : '', 100),
        page_path: path
      });
    } else {
      var gshort = t.closest('#gift-shortcuts a[href^="/gift/"]');
      if (gshort) {
        var gh = String(gshort.getAttribute('href') || '');
        track('gift_click', {
          gift_id: clip(gh.replace(/^\/gift\//, '').replace(/\/+$/, ''), 60),
          gift_title: clip(gshort.textContent || '', 100),
          page_path: path
        });
      }
    }

    /* 4) shop_click — 외부 쿠팡 검색 / '쿠팡 비슷한 옷 찾기' / 상단 쿠팡 간편링크 */
    var a = t.closest('a[href]');
    if (a) {
      var href = String(a.getAttribute('href') || '');
      if (/^https?:\/\//i.test(href)) {
        var u = null;
        try { u = new URL(href, location.href); } catch (e) { u = null; }
        if (u && u.host !== location.host && /(^|\.)coupang\.com$/i.test(u.hostname)) {
          var ctxCard = t.closest('.look-card[data-id]');
          var row = t.closest('.spec-row, .ld-item');
          var giftCtx = t.closest('.gift-card[data-id]');
          track('shop_click', {
            label: anchorLabel(a),
            url_host: clip(u.hostname, 60),
            look_id: clip(ctxCard ? ctxCard.getAttribute('data-id') : (openDrawerLookId() || pathLookId()), 60),
            slot: row ? clip(row.getAttribute('data-slot'), 20) : '',
            gift_id: giftCtx ? clip(giftCtx.getAttribute('data-id'), 60) : '',
            page_path: path
          });
        }
      }
    }
  }, true);

  /* 5) filter_click — 성별 · 연령 · 핏 선택과 검색어 확정 (change 이벤트) */
  document.addEventListener('change', function (ev) {
    var t = ev.target;
    if (!t || !t.matches) return;
    var path = pagePath();
    if (t.matches('input[name="ig"], input[name="dg"]')) {
      track('filter_click', { filter_type: 'gender', filter_value: clip(t.value, 20), page_path: path });
    } else if (t.matches('select[data-pf="a"]')) {
      track('filter_click', { filter_type: 'age', filter_value: clip(t.value, 20), page_path: path });
    } else if (t.matches('select[data-pf="f"]')) {
      track('filter_click', { filter_type: 'fit', filter_value: clip(t.value, 20), page_path: path });
    } else if (t.id === 'look-search') {
      track('filter_click', { filter_type: 'keyword', filter_value: clip(t.value, 60), page_path: path });
    }
  }, true);
})();
