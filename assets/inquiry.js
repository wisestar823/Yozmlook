/* YOZM LOOK (요즘룩) — 비공개 문의게시판 (/inquiry/)
   - 문의 작성: POST https://yozmlook-inquiry.wisestar823.workers.dev/inquiries
   - 내 문의 확인: POST /inquiries/view {no, password} — 본인만 원문·답변 열람
   - 최근 문의: GET /inquiries — 유형·날짜·답변 상태만 (원문 비공개)
   이메일 주소는 수집하지 않습니다. */
(function () {
  var API = 'https://yozmlook-inquiry.wisestar823.workers.dev';
  var TYPE_LABELS = { partnership: '제휴·협업', size: '사이즈·코디 문의', bug: '오류 제보', etc: '기타' };
  var MAX_ROWS = 20;

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function setError(node, msg) {
    if (!node) return;
    if (msg) { node.textContent = msg; node.hidden = false; }
    else { node.textContent = ''; node.hidden = true; }
  }
  function statusLabel(s) { return s === 'answered' ? '답변 완료' : '답변 대기'; }
  function statusClass(s) { return s === 'answered' ? 'is-answered' : 'is-waiting'; }
  function charLen(s) { return Array.from(String(s || '')).length; }

  function api(path, options) {
    return fetch(API + path, options).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (data) {
        if (!r.ok || !data || !data.ok) {
          var err = new Error((data && data.message) || '요청을 처리하지 못했습니다. 잠시 뒤 다시 시도해 주세요.');
          err.status = r.status;
          err.code = data && data.error;
          throw err;
        }
        return data;
      });
    });
  }

  /* ── 최근 문의 목록 (비공개) ─────────────────────────────── */
  var listState = []; // 공개 메타만 저장

  function renderList(items) {
    var ul = $('inq-list');
    if (!ul) return;
    ul.textContent = '';
    if (!items || !items.length) {
      ul.appendChild(el('li', 'inq-empty', '아직 접수된 문의가 없습니다. 첫 문의를 남겨 보세요.'));
      return;
    }
    items.forEach(function (it) {
      var li = el('li');
      var btn = el('button', 'inq-item-btn');
      btn.type = 'button';
      btn.setAttribute('data-no', String(it.no));
      btn.setAttribute('aria-label', '글번호 ' + it.no + ' 비공개 문의 확인');
      btn.appendChild(el('span', 'inq-lock', '비공개 문의입니다'));
      btn.appendChild(el('span', 'inq-status ' + statusClass(it.status), statusLabel(it.status)));
      btn.appendChild(el('span', 'inq-meta', (it.typeLabel || TYPE_LABELS[it.type] || '기타') + ' · ' + (it.date || '') + ' · 글번호 ' + it.no));
      btn.addEventListener('click', function () {
        var noEl = $('inq-check-no');
        var pwEl = $('inq-check-pw');
        if (noEl) noEl.value = String(it.no);
        if (pwEl) { pwEl.value = ''; pwEl.focus(); }
        setError($('inq-check-error'), '');
        var card = $('inq-check-title');
        if (card && card.scrollIntoView) card.scrollIntoView({ block: 'center', behavior: 'smooth' });
      });
      li.appendChild(btn);
      ul.appendChild(li);
    });
  }

  function loadList() {
    var ul = $('inq-list');
    if (!ul) return;
    api('/inquiries?limit=' + MAX_ROWS, { method: 'GET', mode: 'cors', credentials: 'omit', cache: 'no-store' })
      .then(function (d) {
        listState = Array.isArray(d.items) ? d.items : [];
        renderList(listState);
      })
      .catch(function () {
        ul.textContent = '';
        ul.appendChild(el('li', 'inq-empty', '문의 목록을 불러오지 못했습니다. 잠시 뒤 새로고침해 주세요.'));
      });
  }

  /* ── 문의 작성 ──────────────────────────────────────────── */
  function bindCreate() {
    var form = $('inq-form');
    if (!form) return;
    var errEl = $('inq-form-error');
    var btn = $('inq-submit');
    var result = $('inq-created');
    var bodyCount = $('inq-body-count');
    var bodyEl = $('inq-body');

    if (bodyEl && bodyCount) {
      bodyEl.addEventListener('input', function () { bodyCount.textContent = String(charLen(bodyEl.value)); });
    }

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      setError(errEl, '');

      var type = ($('inq-type') || {}).value || 'etc';
      var nickname = (($('inq-nickname') || {}).value || '').trim();
      var title = (($('inq-title') || {}).value || '').trim();
      var text = (($('inq-body') || {}).value || '').trim();
      var password = ($('inq-password') || {}).value || '';
      var agree = !!($('inq-agree') || {}).checked;
      var website = ($('inq-website') || {}).value || '';

      if (charLen(title) < 2) return setError(errEl, '제목을 2자 이상 적어 주세요.');
      if (charLen(title) > 80) return setError(errEl, '제목은 80자 이하로 적어 주세요.');
      if (charLen(text) < 5) return setError(errEl, '내용을 5자 이상 적어 주세요.');
      if (charLen(text) > 2000) return setError(errEl, '내용은 2000자 이하로 적어 주세요.');
      if (/\s/.test(password) || charLen(password) < 4 || charLen(password) > 16) return setError(errEl, '비밀번호는 공백 없이 4~16자로 정해 주세요.');
      if (!agree) return setError(errEl, '개인정보 처리 동의에 체크해 주세요.');

      btn.disabled = true;
      var oldLabel = btn.textContent;
      btn.textContent = '접수 중…';

      api('/inquiries', {
        method: 'POST', mode: 'cors', credentials: 'omit', cache: 'no-store',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ type: type, nickname: nickname, title: title, body: text, password: password, agree: true, website: website })
      }).then(function (d) {
        if (typeof d.no === 'number') {
          // 목록에 바로 반영 (KV 목록 전파 지연 보정)
          listState.unshift({ no: d.no, type: type, typeLabel: TYPE_LABELS[type] || '기타', date: kstToday(), status: 'waiting' });
          renderList(listState.slice(0, MAX_ROWS));
          if (result) {
            result.textContent = '';
            result.appendChild(document.createTextNode('문의가 비공개로 접수되었습니다. 글번호 '));
            result.appendChild(el('span', 'inq-no', String(d.no)));
            result.appendChild(document.createTextNode(' · 아래 ‘내 문의 확인’에서 글번호와 비밀번호로 원문과 답변을 볼 수 있습니다.'));
            result.hidden = false;
          }
          var noEl = $('inq-check-no');
          if (noEl) noEl.value = String(d.no);
          var pwEl = $('inq-check-pw');
          if (pwEl) { pwEl.value = ''; pwEl.focus(); }
          form.reset();
          if (bodyCount) bodyCount.textContent = '0';
        } else {
          // 허니팟에 걸린 봇에게도 같은 성공 응답 (조용히 폐기)
          if (result) { result.textContent = '문의가 접수되었습니다.'; result.hidden = false; }
          form.reset();
        }
      }).catch(function (err) {
        setError(errEl, err.message || '접수하지 못했습니다. 잠시 뒤 다시 시도해 주세요.');
      }).then(function () {
        btn.disabled = false;
        btn.textContent = oldLabel;
      });
    });
  }

  function kstToday() {
    try {
      return new Intl.DateTimeFormat('en-CA', { timeZone: 'Asia/Seoul', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());
    } catch (e) { return ''; }
  }

  /* ── 내 문의 확인 ────────────────────────────────────────── */
  function renderView(item) {
    var box = $('inq-view');
    if (!box) return;
    box.textContent = '';

    var head = el('div', 'inq-view-head');
    head.appendChild(el('span', 'inq-status ' + statusClass(item.status), statusLabel(item.status)));
    head.appendChild(el('span', 'inq-view-meta', '글번호 ' + item.no + ' · ' + (item.typeLabel || '') + ' · ' + (item.date || '')));
    box.appendChild(head);

    box.appendChild(el('h3', 'inq-view-title', item.title));
    box.appendChild(el('p', 'inq-view-meta', '작성자 ' + (item.nickname || '익명')));
    box.appendChild(el('div', 'inq-view-body', item.body));

    if (item.reply) {
      var rp = el('div', 'inq-reply');
      rp.appendChild(el('div', 'inq-reply-k', '운영자 답변' + (item.repliedDate ? ' · ' + item.repliedDate : '')));
      rp.appendChild(el('div', 'inq-reply-body', item.reply));
      box.appendChild(rp);
    } else {
      box.appendChild(el('p', 'inq-view-wait', '아직 답변이 등록되지 않았습니다. 답변이 등록되면 같은 글번호와 비밀번호로 이 화면에서 확인할 수 있습니다.'));
    }

    var close = el('button', 'inq-view-close', '닫기');
    close.type = 'button';
    close.addEventListener('click', function () { box.hidden = true; box.textContent = ''; });
    box.appendChild(close);

    box.hidden = false;
    if (box.scrollIntoView) box.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }

  function bindCheck() {
    var form = $('inq-check-form');
    if (!form) return;
    var errEl = $('inq-check-error');
    var btn = $('inq-check-submit');
    var box = $('inq-view');

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      setError(errEl, '');
      if (box) { box.hidden = true; box.textContent = ''; }

      var no = (($('inq-check-no') || {}).value || '').replace(/[^0-9]/g, '');
      var password = ($('inq-check-pw') || {}).value || '';
      if (!no) return setError(errEl, '글번호를 입력해 주세요.');
      if (!password) return setError(errEl, '비밀번호를 입력해 주세요.');

      btn.disabled = true;
      var oldLabel = btn.textContent;
      btn.textContent = '확인 중…';

      api('/inquiries/view', {
        method: 'POST', mode: 'cors', credentials: 'omit', cache: 'no-store',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ no: no, password: password })
      }).then(function (d) {
        if (d.item) renderView(d.item);
      }).catch(function (err) {
        if (err.code === 'wrong_password') setError(errEl, '비밀번호가 맞지 않습니다. 다시 확인해 주세요.');
        else if (err.code === 'not_found') setError(errEl, '해당 글번호의 문의를 찾을 수 없습니다.');
        else setError(errEl, err.message || '문의를 열람하지 못했습니다.');
      }).then(function () {
        btn.disabled = false;
        btn.textContent = oldLabel;
      });
    });
  }

  function init() {
    if (!$('inq-form')) return;
    bindCreate();
    bindCheck();
    var refresh = $('inq-refresh');
    if (refresh) refresh.addEventListener('click', loadList);
    loadList();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
