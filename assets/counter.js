/* YOZM LOOK — footer visit counter (aggregate counts only, no cookies, no personal data).
   Reads counts from the Cloudflare Worker `visit-counter`; counts once per browser session.
   Automated/QA visits do NOT increment: webdriver (Playwright/Puppeteer), `?qa=1`, or localStorage `yozm.ignore_count=1`
   fall back to read-only (mode=view) so the visit count is never inflated by tests. */
(function () {
  var el = document.getElementById('site-counter');
  if (!el) return;
  var site = el.getAttribute('data-site') || 'yozmlook';
  var base = 'https://visit-counter.wisestar823.workers.dev/hit?site=' + encodeURIComponent(site);
  var KEY = 'vc:' + site;

  var testVisit = false;
  try {
    if (navigator.webdriver === true) testVisit = true;
    if (String(location.search || '').indexOf('qa=1') !== -1) testVisit = true;
    if (localStorage.getItem('yozm.ignore_count') === '1') testVisit = true;
  } catch (e) { /* ignore */ }

  var mode = 'view';
  if (!testVisit) {
    try {
      if (!sessionStorage.getItem(KEY)) mode = 'hit';
    } catch (e) { mode = 'view'; }
  }

  fetch(base + '&mode=' + mode, { method: 'GET', mode: 'cors', credentials: 'omit', cache: 'no-store' })
    .then(function (r) {
      if (!r.ok) throw new Error('counter ' + r.status);
      return r.json();
    })
    .then(function (d) {
      var today = Number(d && d.today);
      var total = Number(d && d.total);
      if (!isFinite(today) || !isFinite(total) || today < 0 || total < 0) return;
      el.textContent = '오늘 ' + today.toLocaleString('ko-KR') + ' · 누적 ' + total.toLocaleString('ko-KR');
      if (mode === 'hit' && !testVisit) {
        try { sessionStorage.setItem(KEY, '1'); } catch (e) { /* ignore */ }
      }
    })
    .catch(function () { /* leave the footer empty if the counter cannot be reached */ });
})();
