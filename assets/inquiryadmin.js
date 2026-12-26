/* YOZM LOOK (요즘룩) — 문의게시판 관리자 (/inquiry/admin/, noindex)
   관리자 키(x-admin-key)는 이 탭의 sessionStorage에만 임시 보관하며, 서버·저장소·HTML에는 넣지 않습니다.
   API: https://yozmlook-inquiry.wisestar823.workers.dev/admin/inquiries · /admin/reply · /admin/delete */
(function () {
  var API = 'https://yozmlook-inquiry.wisestar823.workers.dev';
  var KEY_STORE = 'yozm.inquiry.adminKey';

  function $(id) { return document.getElementById(id); }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function setMsg(node, msg, isError) {
    if (!node) return;
    node.textContent = msg || '';
    node.hidden = !msg;
    if (isError) node.classList.add('inq-error'); else node.classList.remove('inq-error');
  }
  function getKey() { try { return sessionStorage.getItem(KEY_STORE) || ''; } catch (e) { return ''; } }
  function setKey(k) { try { if (k) sessionStorage.setItem(KEY_STORE, k); else sessionStorage.removeItem(KEY_STORE); } catch (e) { /* ignore */ } }
  function statusLabel(s) { return s === 'answered' ? '답변 완료' : '답변 대기'; }
  function statusClass(s) { return s === 'answered' ? 'is-answered' : 'is-waiting'; }

  function api(path, options) {
    options = options || {};
    options.mode = 'cors';
    options.credentials = 'omit';
    options.cache = 'no-store';
    options.headers = options.headers || {};
    options.headers['x-admin-key'] = getKey();
    return fetch(API + path, options).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (data) {
        if (!r.ok || !data || !data.ok) {
          var err = new Error((data && data.message) || '요청을 처리하지 못했습니다.');
          err.status = r.status;
          err.code = data && data.error;
          throw err;
        }
        return data;
      });
    });
  }

  var state = { items: [] };

  function renderOne(item) {
    var card = el('article', 'inq-admin-item');
    card.setAttribute('data-no', String(item.no));

    var head = el('div', 'inq-admin-head');
    head.appendChild(el('span', 'inq-admin-no', '#' + item.no));
    head.appendChild(el('span', 'inq-status ' + statusClass(item.status), statusLabel(item.status)));
    head.appendChild(el('span', 'inq-meta', (item.typeLabel || '') + ' · ' + (item.date || '') + ' · ' + (item.nickname || '익명')));
    card.appendChild(head);

    card.appendChild(el('h3', 'inq-admin-title', item.title));
    card.appendChild(el('div', 'inq-admin-body', item.body));

    var replyBox = el('div', 'inq-admin-reply');
    var ta = el('textarea');
    ta.setAttribute('aria-label', '답변 내용 (글번호 ' + item.no + ')');
    ta.setAttribute('maxlength', '2000');
    ta.placeholder = '답변을 입력해 주세요. (비공개 문의에 표시됩니다)';
    ta.value = item.reply || '';
    replyBox.appendChild(ta);

    var actions = el('div', 'inq-admin-actions');
    var save = el('button', 'inq-admin-save', item.status === 'answered' ? '답변 수정' : '답변 등록');
    save.type = 'button';
    var msg = el('span', 'inq-admin-msg');
    msg.setAttribute('role', 'status');
    var del = el('button', 'inq-admin-del', '삭제');
    del.type = 'button';

    save.addEventListener('click', function () {
      var text = (ta.value || '').trim();
      if (!text) { setMsg(msg, '답변 내용을 입력해 주세요.', true); return; }
      save.disabled = true;
      setMsg(msg, '저장 중…', false);
      api('/admin/reply', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ no: item.no, reply: text })
      }).then(function (d) {
        var updated = d.item;
        var idx = state.items.findIndex(function (x) { return x.no === item.no; });
        if (idx !== -1 && updated) state.items[idx] = updated;
        replaceCard(card, state.items[idx] || item);
      }).catch(function (err) {
        save.disabled = false;
        setMsg(msg, err.message || '저장하지 못했습니다.', true);
      });
    });

    del.addEventListener('click', function () {
      if (!window.confirm('글번호 ' + item.no + ' 문의를 삭제할까요? 삭제하면 되돌릴 수 없습니다.')) return;
      del.disabled = true;
      api('/admin/delete', {
        method: 'POST',
        headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ no: item.no })
      }).then(function () {
        state.items = state.items.filter(function (x) { return x.no !== item.no; });
        card.remove();
        updateCount();
      }).catch(function (err) {
        del.disabled = false;
        setMsg(msg, err.message || '삭제하지 못했습니다.', true);
      });
    });

    actions.appendChild(save);
    actions.appendChild(msg);
    actions.appendChild(del);
    replyBox.appendChild(actions);
    card.appendChild(replyBox);
    return card;
  }

  function replaceCard(oldCard, item) {
    var fresh = renderOne(item);
    oldCard.parentNode.replaceChild(fresh, oldCard);
  }

  function updateCount() {
    var c = $('inq-admin-count');
    if (c) c.textContent = '총 ' + state.items.length + '건';
  }

  function renderList() {
    var box = $('inq-admin-list');
    if (!box) return;
    box.textContent = '';
    if (!state.items.length) {
      box.appendChild(el('p', 'inq-empty', '접수된 문의가 없습니다.'));
      updateCount();
      return;
    }
    state.items.forEach(function (item) { box.appendChild(renderOne(item)); });
    updateCount();
  }

  function load() {
    var msg = $('inq-admin-msg');
    var form = $('inq-key-form');
    var key = getKey();
    if (!key) {
      if (form) form.hidden = false;
      return;
    }
    if (form) form.hidden = true;
    setMsg(msg, '불러오는 중…', false);
    api('/admin/inquiries?limit=200').then(function (d) {
      state.items = Array.isArray(d.items) ? d.items : [];
      setMsg(msg, '', false);
      renderList();
    }).catch(function (err) {
      if (err.status === 401) {
        setKey('');
        if (form) form.hidden = false;
        setMsg(msg, '관리자 키가 올바르지 않습니다. 다시 입력해 주세요.', true);
      } else {
        setMsg(msg, err.message || '목록을 불러오지 못했습니다.', true);
      }
    });
  }

  function init() {
    var form = $('inq-key-form');
    if (!form) return;

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      var input = $('inq-key');
      var val = (input && input.value || '').trim();
      if (!val) { setMsg($('inq-admin-msg'), '관리자 키를 입력해 주세요.', true); return; }
      setKey(val);
      if (input) input.value = '';
      load();
    });

    var logout = $('inq-admin-logout');
    if (logout) logout.addEventListener('click', function () {
      setKey('');
      state.items = [];
      renderList();
      var formEl = $('inq-key-form');
      if (formEl) formEl.hidden = false;
      setMsg($('inq-admin-msg'), '', false);
    });

    var refresh = $('inq-admin-refresh');
    if (refresh) refresh.addEventListener('click', load);

    load();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
