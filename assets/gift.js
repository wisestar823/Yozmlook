/* 요즘룩 (YOZM LOOK) — 선물 추천 (/gift/) 필터·공유 (v1)
 * - 서버 전송 없음: 대상(to)·예산(budget)·상황(occ) 필터는 브라우저 안에서만 동작.
 * - URL 파라미터(?to=&budget=&occ=&g=)로 필터·카드 상태를 공유할 수 있음.
 * - 쿠팡 링크는 HTML에 정적으로 들어 있음(lptag=AF8094267 검색 링크) — JS로 만들지 않음.
 */
(function () {
  'use strict';

  var grid = document.getElementById('gift-grid');
  if (!grid) return;

  var cards = Array.prototype.slice.call(grid.querySelectorAll('.gift-card'));
  var countEl = document.getElementById('gift-count');
  var emptyEl = document.getElementById('gift-empty');
  var toastEl = document.getElementById('toast');
  var toastTimer = null;

  var VALID = {
    to: ['all', 'gf', 'bf', 'parents', 'friend', 'coworker'],
    budget: ['all', 'b1', 'b2', 'b3', 'b4'],
    occ: ['all', 'birthday', 'anniv', 'seollal', 'grad']
  };
  var DATA_KEY = { to: 'to', budget: 'budget', occ: 'occasion' };

  var state = { to: 'all', budget: 'all', occ: 'all' };

  function pills(k) {
    return Array.prototype.slice.call(document.querySelectorAll('.pill[data-gk="' + k + '"]'));
  }

  function norm(k, v) {
    return VALID[k].indexOf(v) !== -1 ? v : 'all';
  }

  function hasToken(card, attr, val) {
    if (val === 'all') return true;
    var tokens = (card.getAttribute(attr) || '').split(/\s+/);
    return tokens.indexOf(val) !== -1;
  }

  function matches(card) {
    return hasToken(card, 'data-to', state.to) &&
      hasToken(card, 'data-budget', state.budget) &&
      hasToken(card, 'data-occasion', state.occ);
  }

  function syncPills() {
    Object.keys(VALID).forEach(function (k) {
      pills(k).forEach(function (b) {
        var on = b.getAttribute('data-gv') === state[k];
        b.classList.toggle('is-active', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
    });
  }

  function queryString(includeG) {
    var parts = [];
    if (state.to !== 'all') parts.push('to=' + encodeURIComponent(state.to));
    if (state.budget !== 'all') parts.push('budget=' + encodeURIComponent(state.budget));
    if (state.occ !== 'all') parts.push('occ=' + encodeURIComponent(state.occ));
    if (includeG) parts.push('g=' + encodeURIComponent(includeG));
    return parts.length ? '?' + parts.join('&') : '';
  }

  function syncUrl() {
    try {
      var next = location.pathname + queryString('') + location.hash;
      history.replaceState(null, '', next);
    } catch (e) { /* file:// 등에서는 주소만 못 바꿈 */ }
  }

  function apply(skipUrl) {
    var visible = 0;
    cards.forEach(function (c) {
      var ok = matches(c);
      c.hidden = !ok;
      if (ok) visible += 1;
    });
    if (countEl) countEl.textContent = cards.length + '개 중 ' + visible + '개';
    if (emptyEl) emptyEl.hidden = visible !== 0;
    if (!skipUrl) syncUrl();
  }

  function setFilter(k, v) {
    state[k] = norm(k, v);
    syncPills();
    apply(false);
  }

  function showToast(text) {
    if (!toastEl) return;
    toastEl.textContent = '';
    var span = document.createElement('span');
    span.className = 'toast-msg';
    span.textContent = text;
    toastEl.appendChild(span);
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 3000);
  }

  function legacyCopy(text) {
    var ta = document.createElement('textarea');
    ta.className = 'clip-helper';
    ta.value = text;
    ta.setAttribute('readonly', '');
    document.body.appendChild(ta);
    ta.select();
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    return ok;
  }

  function shareUrlFor(card) {
    var base = location.origin + location.pathname;
    if (location.protocol === 'file:') base = location.href.split('?')[0].split('#')[0];
    return base + queryString(card.getAttribute('data-id'));
  }

  function copyShare(btn, card) {
    var url = shareUrlFor(card);
    var done = function (ok) {
      if (ok) {
        showToast('공유 링크를 복사했어요 · ' + url);
        btn.classList.add('is-copied');
        btn.textContent = '복사됨';
        setTimeout(function () { btn.classList.remove('is-copied'); btn.textContent = '공유 링크'; }, 1600);
      } else {
        showToast('공유 링크: ' + url);
      }
    };
    if (navigator.clipboard && navigator.clipboard.writeText && location.protocol !== 'file:') {
      navigator.clipboard.writeText(url).then(function () { done(true); }, function () { done(legacyCopy(url)); });
    } else {
      done(legacyCopy(url));
    }
  }

  /* 필터 클릭 */
  Object.keys(VALID).forEach(function (k) {
    pills(k).forEach(function (b) {
      b.addEventListener('click', function () {
        setFilter(k, b.getAttribute('data-gv'));
      });
    });
  });

  /* 공유 링크 복사 */
  grid.addEventListener('click', function (ev) {
    var btn = ev.target && ev.target.closest ? ev.target.closest('[data-gift-share]') : null;
    if (!btn) return;
    var id = btn.getAttribute('data-gift-share');
    var card = grid.querySelector('.gift-card[data-id="' + id + '"]');
    if (!card) return;
    copyShare(btn, card);
  });

  /* 첫 진입: URL 파라미터 복원 (?to=gf&budget=b2&occ=birthday&g=id) */
  (function boot() {
    var sp = new URLSearchParams(location.search);
    state.to = norm('to', sp.get('to') || 'all');
    state.budget = norm('budget', sp.get('budget') || 'all');
    state.occ = norm('occ', sp.get('occ') || 'all');
    syncPills();
    apply(true);

    var gid = sp.get('g');
    if (gid) {
      var target = null;
      cards.forEach(function (c) { if (c.getAttribute('data-id') === gid) target = c; });
      if (target) {
        if (target.hidden) { state.to = state.budget = state.occ = 'all'; syncPills(); apply(true); }
        target.classList.add('is-target');
        setTimeout(function () {
          try { target.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (e) { target.scrollIntoView(); }
        }, 80);
      }
    }
  })();
})();
