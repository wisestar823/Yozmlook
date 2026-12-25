# -*- coding: utf-8 -*-
"""요즘룩 (YOZM LOOK) v3 — 로컬 Playwright 검증 스크립트.
사전: python3 _serve.py 8765 &
실행: LD_LIBRARY_PATH=/workspace/.local/chromium-libs/usr/lib/x86_64-linux-gnu python3 _verify.py
검증 항목(v3):
  1) 전 페이지 × 데스크톱/모바일: HTTP 200 · 콘솔/CSP 오류 0 · 가로 오버플로 0 · 깨진 이미지 0
  2) 첫 화면: 16컷(4:5 · 800×1000) · 카드 캡션 2줄 · AI 참고 이미지 태그 · 성별/연령/컨셉 필터 · 카운터
  3) 엄격 필터: 성별(남 8/여 8/전체 16) · 연령(키즈2/10대2/20대4/30대4/40대+4) · 컨셉(데일리8/미니멀4/비즈니스2/클래식3) · 조합/빈 결과
  4) 인라인 내 정보 바 성별·연령 ↔ 갤러리 필터 즉시 연동
  5) 드로어 기본: 기본 4종만 표시(선택 0) · 정확 상품 링크(product_url 원문) · 예상 합계 = 기본 4종 합
  6) 체크박스: 가방+향수+안경 토글 → 3행 추가 · 정확 링크 · 합계 증가 · localStorage 유지 · 다른 룩에서도 유지
  7) 벨트 null 룩: '벨트 (해당 없음)' 비활성 · 합계 제외
  8) 16룩 × 138개 상품 전수: 표시 링크 = catalog product_url 원문 / null 은 무신사 검색 + 쿠팡 검색 · 쿠팡 버튼은 모든 행에서 항상 맨 뒤(오른쪽 끝)
  9) 모바일 드로어 · 닫기 3종 · 사이즈 재계산 · 엔진 전수
 10) 정적 검사: 인라인 스타일/이벤트/스크립트 0 · 금지어 0 · canonical · lookbook 16컷 800×1000 · ?v=6
"""
import json
import os
import re
from urllib.parse import quote


def enc_js(q):
    """JS encodeURIComponent 와 동일한 인코딩 ( ' ! ( ) * ~ - _ . 는 그대로 )."""
    return quote(q, safe="-_.!~*'()")

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
BASE = "http://127.0.0.1:8765"
WS = os.path.dirname(os.path.dirname(ROOT))  # /workspace
DL = os.path.join(WS, "downloads")
SHOTS = os.path.join(ROOT, "_shots")
os.makedirs(SHOTS, exist_ok=True)
os.makedirs(DL, exist_ok=True)

PAGES = ["/", "/size-guide/", "/about/", "/privacy/", "/terms/", "/404.html"]
VIEWPORTS = {"desk": {"width": 1440, "height": 900}, "mob": {"width": 390, "height": 844}}
WORKER = "https://visit-counter.wisestar823.workers.dev/"
COUNTER_STUB = '{"today":12,"total":345}'
CORE = ["outer", "top", "bottom", "shoes"]
OPTIONAL = ["accessory", "sunglasses", "bag", "perfume", "belt"]
AGE_FROM_GROUP = {"키즈(10대 이하)": "kids", "10대": "10", "20대": "20", "30대": "30", "40대+": "40"}

with open(os.path.join(ROOT, "assets", "catalog_v3.json"), encoding="utf-8") as f:
    CATALOG = json.load(f)
LOOKS = {l["id"]: l for l in CATALOG["looks"]}
CATALOG_ORDER = [l["id"] for l in CATALOG["looks"]]


def concepts_of(look):
    hay = look["id"] + " " + look["title"]
    out = []
    if re.search(r"daily|데일리|casual", hay, re.I):
        out.append("daily")
    if re.search(r"minimal|미니멀", hay, re.I):
        out.append("minimal")
    if re.search(r"business|비즈니스", hay, re.I):
        out.append("business")
    if re.search(r"classic|클래식", hay, re.I):
        out.append("classic")
    return out


for _l in CATALOG["looks"]:
    _l["_age"] = AGE_FROM_GROUP.get(_l["age_group"], "all")
    _l["_concepts"] = concepts_of(_l)


def fmt_krw(n):
    return "{:,}원".format(int(n))


def core_sum(look):
    return sum(look["items"][k]["est_price_krw"] for k in CORE if look["items"].get(k))


def sum_for(look, keys):
    s = 0
    for k in keys:
        it = look["items"].get(k)
        if it:
            s += it["est_price_krw"]
    return s


def attach(page, bucket):
    def on_console(msg):
        if msg.type in ("error", "warning"):
            bucket.append("console.%s: %s" % (msg.type, msg.text))
    page.on("console", on_console)
    page.on("pageerror", lambda exc: bucket.append("pageerror: %s" % exc))
    page.on("requestfailed", lambda req: bucket.append("requestfailed: %s" % req.url))

    def on_request(req):
        u = req.url
        if not (u.startswith(BASE) or u.startswith("data:") or u.startswith("blob:") or u.startswith(WORKER)):
            bucket.append("external-request: " + u)
    page.on("request", on_request)
    page.route(WORKER + "**", lambda r: r.fulfill(status=200, content_type="application/json", body=COUNTER_STUB))


GALLERY_PROBE = """() => {
  const cards = Array.from(document.querySelectorAll('#look-grid .look-card'));
  const imgs = Array.from(document.querySelectorAll('#look-grid img.look-img'));
  const vh = window.innerHeight;
  const first = imgs[0] ? imgs[0].getBoundingClientRect() : null;
  const fullyVisible = imgs.filter(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.top >= 0 && r.bottom <= vh; }).length;
  const groups = {};
  document.querySelectorAll('.pill[data-fk]').forEach(b => { const k = b.dataset.fk; (groups[k] = groups[k] || []).push(b.dataset.fv); });
  const active = {};
  document.querySelectorAll('.pill[data-fk][aria-pressed="true"]').forEach(b => { active[b.dataset.fk] = b.dataset.fv; });
  return {
    count: cards.length,
    ids: cards.map(c => c.dataset.id),
    genders: cards.map(c => c.dataset.gender),
    ages: cards.map(c => c.dataset.age),
    concepts: cards.map(c => c.dataset.concepts),
    titles: cards.map(c => (c.querySelector('.look-title') || {}).textContent || ''),
    subs: cards.map(c => (c.querySelector('.look-sub') || {}).textContent || ''),
    capLines: cards.map(c => c.querySelectorAll('.look-cap > *').length),
    sizeLineEls: document.querySelectorAll('.look-size').length,
    tags: cards.map(c => (c.querySelector('.look-tag') || {}).textContent || ''),
    broken: imgs.filter(i => !i.complete || i.naturalWidth === 0).length,
    imgNatural: imgs.map(i => [i.naturalWidth, i.naturalHeight]),
    imgRendered: imgs.map(i => { const r = i.getBoundingClientRect(); return r.height ? +(r.width / r.height).toFixed(3) : 0; }),
    firstTop: first ? +first.top.toFixed(1) : null,
    firstBottom: first ? +first.bottom.toFixed(1) : null,
    fullyVisible: fullyVisible,
    vh: vh,
    bodyBg: getComputedStyle(document.body).backgroundColor,
    headerBg: getComputedStyle(document.querySelector('.site-header')).backgroundColor,
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    infoVisible: (() => { const i = document.getElementById('info'); if (!i) return false; const r = i.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.height <= 150; })(),
    infoFields: document.querySelectorAll('#info-form [data-pf]').length,
    filterGroups: groups,
    activePills: active,
    countLabel: (document.getElementById('look-count') || {}).textContent || '',
    counter: (document.getElementById('site-counter') || {}).textContent || '',
    emptyEls: document.querySelectorAll('#look-grid .look-empty').length,
    filterBarH: Math.round(document.getElementById('look-grid').getBoundingClientRect().top - document.querySelector('.filter-bar').getBoundingClientRect().top)
  };
}"""

DRAWER_PROBE = """() => {
  const d = document.getElementById('drawer');
  if (!d || d.hidden) return { open: false };
  const rows = Array.from(d.querySelectorAll('.spec-row')).map(r => {
    const a1 = r.querySelector('a.buy-primary');
    const a2 = r.querySelector('a.buy-search');
    return {
      slot: r.dataset.slot,
      label: ((r.querySelector('.spec-slot') || {}).textContent || '').trim(),
      brand: ((r.querySelector('.spec-brand') || {}).textContent || '').trim(),
      name: ((r.querySelector('.spec-name') || {}).textContent || '').trim(),
      meta: ((r.querySelector('.spec-fit') || {}).textContent || '').trim(),
      price: ((r.querySelector('.spec-price') || {}).textContent || '').trim(),
      chip: ((r.querySelector('.size-chip') || {}).textContent || '').trim(),
      note: ((r.querySelector('.spec-note') || {}).textContent || '').trim(),
      primary: a1 ? { href: a1.getAttribute('href'), label: a1.textContent.trim(), target: a1.getAttribute('target'), rel: a1.getAttribute('rel') } : null,
      secondary: a2 ? { href: a2.getAttribute('href'), label: a2.textContent.trim(), target: a2.getAttribute('target'), rel: a2.getAttribute('rel') } : null,
      buttons: Array.from(r.querySelectorAll('.buy-row a.buy')).map(a => ({ href: a.getAttribute('href'), label: a.textContent.trim(), cls: a.className, target: a.getAttribute('target'), rel: a.getAttribute('rel'), aria: a.getAttribute('aria-label') }))
    };
  });
  const checks = Array.from(d.querySelectorAll('input[data-opt]')).map(c => {
    const w = c.closest('.opt-check');
    return { key: c.dataset.opt, checked: c.checked, disabled: c.disabled, label: (w ? w.textContent : '').replace(/\\s+/g, ' ').trim(), cls: w ? w.className : '' };
  });
  const panel = d.querySelector('.drawer-panel');
  const pr = panel ? panel.getBoundingClientRect() : null;
  const imgs = Array.from(d.querySelectorAll('img'));
  return {
    open: true,
    id: window.YOZM_APP.getOpenDetail(),
    title: ((d.querySelector('.drawer-title') || {}).textContent || '').trim(),
    kicker: ((d.querySelector('.drawer-kicker') || {}).textContent || '').trim(),
    sub: ((d.querySelector('.drawer-sub') || {}).textContent || '').trim(),
    styleNote: ((d.querySelector('.style-note') || {}).textContent || '').trim(),
    palette: Array.from(d.querySelectorAll('.palette-item')).map(x => ({
      name: ((x.querySelector('.palette-name') || {}).textContent || '').trim(),
      hex: ((x.querySelector('.palette-hex') || {}).textContent || '').trim(),
      fill: x.querySelector('circle') ? x.querySelector('circle').getAttribute('fill') : ''
    })),
    rows: rows,
    coreRows: d.querySelectorAll('.spec-core-list .spec-row').length,
    optRows: d.querySelectorAll('.spec-optional-list .spec-row').length,
    slots: rows.map(r => r.slot),
    checks: checks,
    checkedCount: checks.filter(c => c.checked).length,
    disabledKeys: checks.filter(c => c.disabled).map(c => c.key),
    total: ((document.getElementById('total-value') || {}).textContent || '').trim(),
    scope: ((document.getElementById('total-scope') || {}).textContent || '').trim(),
    sizeStats: Array.from(d.querySelectorAll('.size-stat')).map(x => x.innerText.replace(/\\s+/g, ' ').trim()),
    sizeMeta: ((d.querySelector('#dyn-size-meta') || {}).textContent || '').trim(),
    chips: Array.from(d.querySelectorAll('.size-chip')).map(x => x.textContent.trim()),
    note: ((d.querySelector('.drawer-note') || {}).textContent || '').trim(),
    disclaimer: ((d.querySelector('.drawer-disclaimer') || {}).textContent || '').trim(),
    affMatches: (d.innerHTML.match(/(?:^|[?&])(af|tag|subid|utm_)=|link\\.coupang\\.com/gi) || []).length,
    imgsOk: imgs.length > 0 && imgs.every(i => i.complete && i.naturalWidth > 0),
    panelW: pr ? Math.round(pr.width) : 0,
    panelH: pr ? Math.round(pr.height) : 0,
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    panelOverflow: panel ? panel.scrollWidth - panel.clientWidth : -1,
    inlineFields: d.querySelectorAll('#drawer-profile [data-pf]').length,
    totalVisible: (() => { const t = document.getElementById('dyn-total'); if (!t) return false; const r = t.getBoundingClientRect(); return r.height > 0 && r.top < window.innerHeight && r.bottom > 0; })()
  };
}"""


def reset_filters(page):
    for k in ("gender", "age", "concept"):
        page.locator('.pill[data-fk="%s"][data-fv="all"]' % k).click()
    page.wait_for_timeout(120)


def main():
    report = {"pages": {}, "fold": {}, "filters": {}, "infobar": {}, "drawer": {}, "checkboxes": {}, "belt_null": {}, "all_looks": {}, "buy_order": {}, "mobile_drawer": {}, "support": {}, "static": {}, "failures": []}
    fails = report["failures"]

    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ── 1) 전 페이지 × 2 뷰포트 ──
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1)
            page = ctx.new_page()
            errs = []
            attach(page, errs)
            for path in PAGES:
                errs.clear()
                resp = page.goto(BASE + path, wait_until="load")
                page.wait_for_timeout(500)
                ov = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                h1 = page.locator("h1").count()
                broken = page.evaluate("Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).length")
                report["pages"]["%s %s" % (vp_name, path)] = {
                    "status": resp.status if resp else None, "overflow_px": ov, "h1": h1,
                    "broken_imgs": broken, "title": page.title(), "errors": list(errs),
                }
            ctx.close()

        # ── 2) 첫 화면 + 필터(성별·연령·컨셉) ──
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1)
            page = ctx.new_page()
            errs = []
            attach(page, errs)
            page.goto(BASE + "/", wait_until="load")
            page.wait_for_timeout(1100)
            g = page.evaluate(GALLERY_PROBE)
            fold_ok = bool(
                g["count"] == 16 and g["broken"] == 0 and g["overflow"] <= 0
                and g["bodyBg"] == "rgb(255, 255, 255)" and g["headerBg"] in ("rgb(255, 255, 255)", "rgba(255, 255, 255, 0.96)")
                and g["firstTop"] is not None and g["firstTop"] < vp["height"]
                and g["firstBottom"] is not None and g["firstBottom"] <= vp["height"]
                and g["fullyVisible"] >= (4 if vp_name == "desk" else 2)
                and g["infoVisible"] and g["infoFields"] == 4
                and all(t.strip() == "AI 참고 이미지" for t in g["tags"])
                and all(n == 2 for n in g["capLines"]) and g["sizeLineEls"] == 0
                and all(x == [800, 1000] for x in g["imgNatural"])
                and all(0.795 <= r <= 0.805 for r in g["imgRendered"])
                and g["counter"] == "오늘 12 · 누적 345"
                and g["filterGroups"].get("gender") == ["all", "m", "f"]
                and g["filterGroups"].get("age") == ["all", "kids", "10", "20", "30", "40"]
                and g["filterGroups"].get("concept") == ["all", "daily", "minimal", "business", "classic"]
                and g["activePills"] == {"gender": "all", "age": "all", "concept": "all"}
            )
            report["fold"][vp_name] = {**g, "errors": list(errs), "fold_ok": fold_ok}

            flt = {}
            # 성별
            for code, exp in (("m", 8), ("f", 8), ("all", 16)):
                page.locator('.pill[data-fk="gender"][data-fv="%s"]' % code).click()
                page.wait_for_timeout(160)
                info = page.evaluate("""() => ({
                  count: document.querySelectorAll('#look-grid .look-card').length,
                  genders: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.gender),
                  pressed: document.querySelector('.pill[data-fk="gender"][data-fv="' + window.YOZM_APP.getFilters().gender + '"]').getAttribute('aria-pressed'),
                  countLabel: document.getElementById('look-count').textContent
                })""")
                ok = info["count"] == exp and info["pressed"] == "true" and info["countLabel"].startswith(str(exp))
                if code != "all":
                    ok = ok and all(x == code for x in info["genders"])
                else:
                    ok = ok and info["genders"].count("m") == 8 and info["genders"].count("f") == 8
                flt["gender_" + code] = {"ok": bool(ok), **info}
            # 연령
            for code, exp in (("kids", 2), ("10", 2), ("20", 4), ("30", 4), ("40", 4), ("all", 16)):
                page.locator('.pill[data-fk="age"][data-fv="%s"]' % code).click()
                page.wait_for_timeout(160)
                info = page.evaluate("""() => ({
                  count: document.querySelectorAll('#look-grid .look-card').length,
                  ages: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.age),
                  countLabel: document.getElementById('look-count').textContent
                })""")
                ok = info["count"] == exp and info["countLabel"].startswith(str(exp))
                if code != "all":
                    ok = ok and all(x == code for x in info["ages"])
                flt["age_" + code] = {"ok": bool(ok), **info}
            # 컨셉
            for code, exp in (("daily", 8), ("minimal", 4), ("business", 2), ("classic", 3), ("all", 16)):
                page.locator('.pill[data-fk="concept"][data-fv="%s"]' % code).click()
                page.wait_for_timeout(160)
                info = page.evaluate("""() => ({
                  count: document.querySelectorAll('#look-grid .look-card').length,
                  concepts: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.concepts),
                  countLabel: document.getElementById('look-count').textContent
                })""")
                ok = info["count"] == exp and info["countLabel"].startswith(str(exp))
                if code != "all":
                    ok = ok and all(code in x.split() for x in info["concepts"])
                flt["concept_" + code] = {"ok": bool(ok), **info}
            # 조합 + 빈 결과
            page.locator('.pill[data-fk="gender"][data-fv="m"]').click()
            page.locator('.pill[data-fk="age"][data-fv="20"]').click()
            page.wait_for_timeout(150)
            comb = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["combo_m_20"] = {"ok": comb == ["m_20_daily_fw", "m_20_minimal_fw"], "ids": comb}
            reset_filters(page)
            page.locator('.pill[data-fk="gender"][data-fv="f"]').click()
            page.locator('.pill[data-fk="concept"][data-fv="classic"]').click()
            page.wait_for_timeout(150)
            comb2 = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["combo_f_classic"] = {"ok": comb2 == ["f_40_classic_fw"], "ids": comb2}
            reset_filters(page)
            page.locator('.pill[data-fk="gender"][data-fv="m"]').click()
            page.locator('.pill[data-fk="age"][data-fv="kids"]').click()
            page.locator('.pill[data-fk="concept"][data-fv="minimal"]').click()
            page.wait_for_timeout(150)
            empty = page.evaluate("() => ({cards: document.querySelectorAll('#look-grid .look-card').length, empty: document.querySelectorAll('#look-grid .look-empty').length, count: document.getElementById('look-count').textContent})")
            flt["empty_combo"] = {"ok": empty["cards"] == 0 and empty["empty"] == 1 and empty["count"].startswith("0"), **empty}
            reset_filters(page)
            page.locator('.pill[data-fk="gender"][data-fv="all"]').click()
            page.wait_for_timeout(150)
            after = page.evaluate("() => document.querySelectorAll('#look-grid .look-card').length")
            flt["reset_all"] = {"ok": after == 16, "count": after}
            report["filters"][vp_name] = flt
            ctx.close()

        # ── 3) 인라인 내 정보 바 ↔ 필터 연동 ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(900)
        ib = {}
        page.locator('.pill[data-fk="gender"][data-fv="m"]').click()
        page.wait_for_timeout(150)
        ib["pill_m_radio"] = page.evaluate("document.querySelector('#info-form input[type=radio]:checked').value")
        ib["pill_m_count"] = page.evaluate("document.querySelectorAll('#look-grid .look-card').length")
        page.locator('#info-form input[type=radio][value="f"]').check(force=True)
        page.wait_for_timeout(200)
        ib["radio_f"] = page.evaluate("""() => ({
          count: document.querySelectorAll('#look-grid .look-card').length,
          genders: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.gender),
          active: document.querySelector('.pill[data-fk="gender"][aria-pressed="true"]').dataset.fv,
          stored: JSON.parse(localStorage.getItem('yozm.profile.v3'))
        })""")
        page.select_option('#info-form [data-pf="a"]', "20")
        page.wait_for_timeout(200)
        ib["age_20_f"] = page.evaluate("""() => ({
          count: document.querySelectorAll('#look-grid .look-card').length,
          ids: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id),
          activeAge: document.querySelector('.pill[data-fk="age"][aria-pressed="true"]').dataset.fv,
          stored: JSON.parse(localStorage.getItem('yozm.profile.v3'))
        })""")
        page.fill('#info-form [data-pf="h"]', "162")
        page.fill('#info-form [data-pf="w"]', "50")
        page.select_option('#info-form [data-pf="f"]', "relaxed")
        page.locator('#info-apply').click()
        page.wait_for_timeout(400)
        ib["profile_saved"] = page.evaluate("JSON.parse(localStorage.getItem('yozm.profile.v3'))")
        ib["my_size_line"] = page.locator("#my-size-line").inner_text()
        # 새로고침 후 유지 (여성 + 20대 → 2컷만)
        page.reload(wait_until="load")
        page.wait_for_timeout(900)
        ib["after_reload"] = page.evaluate("""() => ({
          count: document.querySelectorAll('#look-grid .look-card').length,
          ids: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id),
          radio: document.querySelector('#info-form input[type=radio]:checked').value,
          age: document.querySelector('#info-form [data-pf="a"]').value,
          h: document.querySelector('#info-form [data-pf="h"]').value,
          activeGender: document.querySelector('.pill[data-fk="gender"][aria-pressed="true"]').dataset.fv,
          activeAge: document.querySelector('.pill[data-fk="age"][aria-pressed="true"]').dataset.fv
        })""")
        # 전체로 복원
        page.locator('#info-form input[type=radio][value="u"]').check(force=True)
        page.select_option('#info-form [data-pf="a"]', "all")
        page.wait_for_timeout(250)
        ib["restored_count"] = page.evaluate("document.querySelectorAll('#look-grid .look-card').length")
        ib["ok"] = bool(
            ib["pill_m_radio"] == "m" and ib["pill_m_count"] == 8
            and ib["radio_f"]["count"] == 8 and all(x == "f" for x in ib["radio_f"]["genders"]) and ib["radio_f"]["active"] == "f"
            and ib["radio_f"]["stored"]["g"] == "f"
            and ib["age_20_f"]["count"] == 2 and ib["age_20_f"]["ids"] == ["f_20_daily_fw", "f_20_minimal_fw"]
            and ib["age_20_f"]["activeAge"] == "20" and ib["age_20_f"]["stored"]["age"] == "20"
            and ib["profile_saved"] == {"g": "f", "age": "20", "h": 162, "w": 50, "f": "relaxed"}
            and "162cm" in ib["my_size_line"] and "여성" not in ib["my_size_line"] and "상의" in ib["my_size_line"]
            and ib["after_reload"]["count"] == 2 and ib["after_reload"]["radio"] == "f" and ib["after_reload"]["age"] == "20"
            and ib["after_reload"]["h"] == "162" and ib["after_reload"]["activeGender"] == "f" and ib["after_reload"]["activeAge"] == "20"
            and ib["restored_count"] == 16
        )
        ib["errors"] = list(errs)
        report["infobar"] = ib
        ctx.close()

        # ── 4) 드로어 기본 + 체크박스 + 유지 + 벨트 null + 닫기 (새 컨텍스트 = 깨끗한 localStorage) ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(900)
        L = LOOKS["m_20_daily_fw"]
        page.locator('.look-card[data-id="m_20_daily_fw"] .look-btn').click()
        page.wait_for_timeout(700)
        d0 = page.evaluate(DRAWER_PROBE)

        order_stats = {"rows": 0, "order_ok": 0, "null_rows": [], "bad": []}

        def is_coupang_href(h):
            return "coupang.com" in (h or "").lower()

        def btn_text(b):
            return (b or {}).get("label", "").replace("↗", "").strip()

        def check_rows(rows, look, expect_slots, with_chips):
            out = []
            for r in rows:
                it = look["items"].get(r["slot"])
                if it is None:
                    out.append({"slot": r["slot"], "ok": False, "why": "no catalog item"})
                    continue
                exp_url = it.get("product_url")
                cq = "https://www.coupang.com/np/search?q=" + enc_js(it["exact_search_query"])
                mq = "https://www.musinsa.com/search/goods?keyword=" + enc_js(it["exact_search_query"])
                btns = r.get("buttons") or []
                if exp_url:
                    p_ok = r["primary"] and r["primary"]["href"] == exp_url and r["primary"]["label"].startswith(("무신사", "29CM", "W컨셉", "KREAM", "올리브영", "오늘의집", "공식몰 보기"))
                    s_ok = r["secondary"] and r["secondary"]["href"] == cq and r["secondary"]["label"].startswith("쿠팡 검색")
                    exp_first = exp_url
                else:
                    p_ok = r["primary"] and r["primary"]["label"].startswith("무신사 검색") and r["primary"]["href"] == mq
                    s_ok = r["secondary"] and r["secondary"]["label"].startswith("쿠팡 검색") and r["secondary"]["href"] == cq
                    exp_first = mq
                    order_stats["null_rows"].append({"look": look["id"], "slot": r["slot"], "buttons": [btn_text(b) for b in btns]})
                # [버튼 순서] 비(非)쿠팡 버튼이 먼저 · 쿠팡 버튼('쿠팡'/'쿠팡 검색')은 항상 맨 뒤(오른쪽 끝)
                order_ok = bool(
                    len(btns) == 2
                    and btns[0]["href"] == exp_first and not is_coupang_href(btns[0]["href"])
                    and "buy-primary" in (btns[0]["cls"] or "")
                    and btns[-1]["href"] == cq and is_coupang_href(btns[-1]["href"]) and btn_text(btns[-1]) == "쿠팡 검색"
                    and "buy-search" in (btns[-1]["cls"] or "") and "buy-primary" not in (btns[-1]["cls"] or "")
                    and not any(is_coupang_href(b["href"]) for b in btns[:-1])
                )
                order_stats["rows"] += 1
                if order_ok:
                    order_stats["order_ok"] += 1
                else:
                    order_stats["bad"].append({"look": look["id"], "slot": r["slot"], "buttons": [{"label": btn_text(b), "href": b["href"], "cls": b["cls"]} for b in btns]})
                tg_ok = all((x or {}).get("target") == "_blank" and "noopener" in ((x or {}).get("rel") or "") for x in btns)
                price_ok = r["price"] == fmt_krw(it["est_price_krw"])
                brand_ok = r["brand"] == it["brand"] and r["name"] == it["model_name"]
                chip_ok = (not with_chips) or bool(r["chip"])
                out.append({
                    "slot": r["slot"], "brand_ok": brand_ok, "price_ok": price_ok, "primary_ok": bool(p_ok), "secondary_ok": bool(s_ok),
                    "order_ok": order_ok, "target_ok": tg_ok, "chip_ok": chip_ok, "primary": r["primary"], "secondary": r["secondary"],
                    "buttons": [{"label": btn_text(b), "href": b["href"], "cls": b["cls"]} for b in btns],
                    "ok": bool(brand_ok and price_ok and p_ok and s_ok and order_ok and tg_ok and chip_ok),
                })
            slots = [r["slot"] for r in rows]
            return {"ok": slots == expect_slots and all(x["ok"] for x in out), "slots": slots, "rows": out}

        d0_rows = check_rows(d0["rows"], L, CORE, True)
        d0_ok = bool(
            d0["open"] and d0["id"] == "m_20_daily_fw" and d0["title"] == L["title"]
            and d0["kicker"].startswith("LOOK · 남성 · 20대 · 데일리")
            and d0["styleNote"] == L["style_note"]
            and [x["hex"] for x in d0["palette"]] == [p[0] for p in L["palette"]]
            and all(x["fill"] == x["hex"] for x in d0["palette"])
            and d0["coreRows"] == 4 and d0["optRows"] == 0 and d0_rows["ok"]
            and d0["checkedCount"] == 0 and d0["disabledKeys"] == []
            and [c["key"] for c in d0["checks"]] == OPTIONAL
            and [c["label"] for c in d0["checks"]] == ["악세서리", "안경/선글라스", "가방", "향수", "벨트"]
            and d0["total"] == fmt_krw(core_sum(L)) and d0["total"] == "444,700원" and d0["scope"] == "기본 4종"
            and len(d0["sizeStats"]) == 4 and d0["imgsOk"] and d0["affMatches"] == 0 and d0["overflow"] <= 0 and d0["panelOverflow"] <= 0
            and d0["panelW"] >= 800 and d0["panelH"] == 900 and d0["inlineFields"] == 4 and d0["totalVisible"]
            and d0["note"].startswith("AI 스타일 참고 이미지") and "제휴" in d0["disclaimer"]
        )
        report["drawer"] = {"probe": d0, "rows_check": d0_rows, "ok": d0_ok}

        # 체크박스: 가방 + 향수 + 안경/선글라스
        for k in ("bag", "perfume", "sunglasses"):
            page.locator('input[data-opt="%s"]' % k).check(force=True)
            page.wait_for_timeout(120)
        page.wait_for_timeout(250)
        d1 = page.evaluate(DRAWER_PROBE)
        exp_slots = ["outer", "top", "bottom", "shoes", "sunglasses", "bag", "perfume"]
        d1_rows = check_rows(d1["rows"], L, exp_slots, False)
        exp_add = sum_for(L, ["sunglasses", "bag", "perfume"])
        d1_ok = bool(
            d1["coreRows"] == 4 and d1["optRows"] == 3 and d1_rows["ok"]
            and [r["slot"] for r in d1["rows"] if r["slot"] in OPTIONAL] == ["sunglasses", "bag", "perfume"]
            and d1["total"] == fmt_krw(core_sum(L) + exp_add) and d1["total"] == "1,121,700원"
            and d1["scope"] == "기본 4종 + 선택 3종"
            and d1["checkedCount"] == 3 and sorted(c["key"] for c in d1["checks"] if c["checked"]) == ["bag", "perfume", "sunglasses"]
            and all("is-checked" in c["cls"] for c in d1["checks"] if c["checked"])
            and d1["affMatches"] == 0 and d1["overflow"] <= 0
        )
        stored = page.evaluate("JSON.parse(localStorage.getItem('yozm.optional.v3'))")
        report["checkboxes"] = {"core_sum": core_sum(L), "added": exp_add, "expected_total": fmt_krw(core_sum(L) + exp_add), "probe_rows": d1_rows, "stored": stored, "stored_ok": stored == {"accessory": False, "sunglasses": True, "bag": True, "perfume": True, "belt": False}, "ok": bool(d1_ok and stored == {"accessory": False, "sunglasses": True, "bag": True, "perfume": True, "belt": False})}

        # 새로고침(?look 유지) → 체크 상태 그대로
        page.reload(wait_until="load")
        page.wait_for_timeout(1000)
        d2 = page.evaluate(DRAWER_PROBE)
        report["checkboxes"]["after_reload"] = {"open": d2.get("open"), "optRows": d2.get("optRows"), "total": d2.get("total"), "checked": sorted(c["key"] for c in d2.get("checks", []) if c["checked"]), "ok": bool(d2.get("open") and d2.get("optRows") == 3 and d2.get("total") == "1,121,700원" and sorted(c["key"] for c in d2.get("checks", []) if c["checked"]) == ["bag", "perfume", "sunglasses"])}

        # 닫기 ① ×
        page.locator('.drawer-close').click()
        page.wait_for_timeout(420)
        closed_x = page.evaluate("document.getElementById('drawer').hidden")
        # 다른 룩(f_30_business_fw) → 체크 상태 유지 + 벨트 체크
        page.locator('.look-card[data-id="f_30_business_fw"] .look-btn').click()
        page.wait_for_timeout(600)
        Lb = LOOKS["f_30_business_fw"]
        d3 = page.evaluate(DRAWER_PROBE)
        exp_b = sorted(["sunglasses", "bag", "perfume"])
        d3_ok = bool(d3["open"] and d3["optRows"] == 3 and d3["total"] == fmt_krw(core_sum(Lb) + sum_for(Lb, exp_b)) and d3["checkedCount"] == 3)
        # 벨트 추가 체크
        page.locator('input[data-opt="belt"]').check(force=True)
        page.wait_for_timeout(250)
        d4 = page.evaluate(DRAWER_PROBE)
        d4_ok = bool(d4["optRows"] == 4 and d4["total"] == fmt_krw(core_sum(Lb) + sum_for(Lb, exp_b + ["belt"])) and d4["scope"] == "기본 4종 + 선택 4종")
        rows_f30 = check_rows(d4["rows"], Lb, ["outer", "top", "bottom", "shoes"] + [s for s in ["sunglasses", "bag", "perfume", "belt"]], False)
        report["checkboxes"]["other_look"] = {"probe": {k: d3.get(k) for k in ("open", "optRows", "total", "checkedCount")}, "ok": bool(d3_ok and d4_ok and rows_f30["ok"]), "rows": rows_f30}
        # 닫기 ② 배경 클릭
        page.mouse.click(20, 450)
        page.wait_for_timeout(420)
        closed_bd = page.evaluate("document.getElementById('drawer').hidden")
        # 벨트 null 룩: 키즈
        Lk = LOOKS["m_kids_daily_fw"]
        page.locator('.look-card[data-id="m_kids_daily_fw"] .look-btn').click()
        page.wait_for_timeout(600)
        dk = page.evaluate(DRAWER_PROBE)
        belt_check = [c for c in dk["checks"] if c["key"] == "belt"][0]
        sg_check = [c for c in dk["checks"] if c["key"] == "sunglasses"][0]
        kids_opt = sorted(c["key"] for c in dk["checks"] if c["checked"])
        dk_rows = check_rows(dk["rows"], Lk, ["outer", "top", "bottom", "shoes"] + [s for s in ["bag", "perfume"]], False)
        dk_ok = bool(
            belt_check["disabled"] and (not belt_check["checked"]) and "해당 없음" in belt_check["label"]
            and sg_check["disabled"] and (not sg_check["checked"]) and "해당 없음" in sg_check["label"]
            and kids_opt == ["bag", "perfume"]
            and dk["total"] == fmt_krw(core_sum(Lk) + sum_for(Lk, ["bag", "perfume"]))
            and dk_rows["ok"] and dk["scope"] == "기본 4종 + 선택 2종"
        )
        report["belt_null"] = {"belt": belt_check, "sunglasses": sg_check, "checked": kids_opt, "total": dk["total"], "expected": fmt_krw(core_sum(Lk) + sum_for(Lk, ["bag", "perfume"])), "ok": dk_ok}
        # 닫기 ③ ESC
        page.keyboard.press("Escape")
        page.wait_for_timeout(420)
        closed_esc = page.evaluate("document.getElementById('drawer').hidden")
        unlocked = page.evaluate("!document.body.classList.contains('drawer-open')")
        report["drawer"]["close"] = {"x": closed_x, "backdrop": closed_bd, "esc": closed_esc, "unlocked": unlocked, "ok": bool(closed_x and closed_bd and closed_esc and unlocked)}

        # 사이즈 재계산 (드로어 인라인)
        page.locator('.look-card[data-id="m_30_business_fw"] .look-btn').click()
        page.wait_for_timeout(600)
        before = page.evaluate(DRAWER_PROBE)
        page.locator('#drawer-profile [data-pf="h"]').fill("186")
        page.locator('#drawer-profile [data-pf="h"]').dispatch_event("change")
        page.wait_for_timeout(350)
        after = page.evaluate(DRAWER_PROBE)
        report["drawer"]["resize"] = {"before": before["sizeStats"], "after": after["sizeStats"], "top_h": page.input_value('#info-form [data-pf="h"]'), "meta": after["sizeMeta"], "ok": bool(before["sizeStats"] != after["sizeStats"] and page.input_value('#info-form [data-pf="h"]') == "186")}
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        report["drawer"]["errors"] = list(errs)
        ctx.close()

        # ── 5) 16룩 × 전체 상품 138개 전수 검증 ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(900)
        all_ok = True
        all_detail = []
        # 모든 선택 아이템 ON 으로 모든 상품 링크 검증
        page.evaluate("() => { ['accessory','sunglasses','bag','perfume','belt'].forEach(k => window.YOZM_APP.setOptional(k, true)); }")
        # 버튼 순서 통계는 16룩 × 138개 전수 구간만 따로 집계
        order_stats.update({"rows": 0, "order_ok": 0, "null_rows": [], "bad": []})
        for lid in CATALOG_ORDER:
            look = LOOKS[lid]
            page.evaluate("(id) => window.YOZM_APP.openDetail(id)", lid)
            page.wait_for_timeout(120)
            dd = page.evaluate(DRAWER_PROBE)
            exp_items = [k for k in (CORE + OPTIONAL) if look["items"].get(k)]
            rows_check = check_rows(dd["rows"], look, exp_items, False)
            exp_total = fmt_krw(sum_for(look, exp_items))
            chosen = [k for k in OPTIONAL if look["items"].get(k)]
            exp_scope = "기본 4종 + 선택 %d종" % len(chosen) if chosen else "기본 4종"
            ok = bool(rows_check["ok"] and dd["total"] == exp_total and dd["scope"] == exp_scope and dd["affMatches"] == 0 and dd["title"] == look["title"])
            all_ok = all_ok and ok
            all_detail.append({"id": lid, "rows": len(dd["rows"]), "items": len(exp_items), "total": dd["total"], "expected_total": exp_total, "ok": ok, "bad_rows": [r["slot"] for r in rows_check["rows"] if not r["ok"]]})
            page.evaluate("() => window.YOZM_APP.closeDetail()")
            page.wait_for_timeout(260)
        report["all_looks"] = {"ok": bool(all_ok and len(all_detail) == 16 and sum(x["items"] for x in all_detail) == 138), "looks": all_detail, "errors": list(errs)}
        report["buy_order"] = {
            "ok": bool(order_stats["rows"] == 138 and order_stats["order_ok"] == 138 and len(order_stats["null_rows"]) == 5 and not order_stats["bad"]),
            "rows": order_stats["rows"], "order_ok": order_stats["order_ok"], "null_rows": order_stats["null_rows"], "bad": order_stats["bad"],
        }
        ctx.close()

        # ── 6) 모바일 드로어 ──
        ctx = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(1000)
        page.screenshot(path=os.path.join(SHOTS, "v3_home_mob.png"))
        page.screenshot(path=os.path.join(SHOTS, "v3_home_mob_full.png"), full_page=True)
        page.locator('.look-card[data-id="m_30_business_fw"] .look-btn').click()
        page.wait_for_timeout(700)
        dm = page.evaluate(DRAWER_PROBE)
        page.screenshot(path=os.path.join(SHOTS, "v3_drawer_mob.png"))
        page.locator('input[data-opt="bag"]').check(force=True)
        page.wait_for_timeout(300)
        dm2 = page.evaluate(DRAWER_PROBE)
        Lm = LOOKS["m_30_business_fw"]
        mob_ok = bool(dm["open"] and dm["panelW"] == 390 and dm["coreRows"] == 4 and dm["optRows"] == 0 and dm["total"] == fmt_krw(core_sum(Lm))
                      and dm["imgsOk"] and dm["overflow"] <= 0 and dm["panelOverflow"] <= 0
                      and dm2["optRows"] == 1 and dm2["total"] == fmt_krw(core_sum(Lm) + Lm["items"]["bag"]["est_price_krw"]))
        page.screenshot(path=os.path.join(SHOTS, "v3_drawer_mob_toggled.png"))
        report["mobile_drawer"] = {"first": {k: dm.get(k) for k in ("panelW", "coreRows", "optRows", "total", "overflow", "panelOverflow")}, "toggled": {k: dm2.get(k) for k in ("optRows", "total")}, "ok": mob_ok, "errors": list(errs)}
        ctx.close()

        # ── 7) 스크린샷 (데스크톱 QA) ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        attach(page, [])
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(1100)
        page.screenshot(path=os.path.join(SHOTS, "v3_home_desk.png"))
        page.screenshot(path=os.path.join(SHOTS, "v3_home_desk_full.png"), full_page=True)
        page.locator('.pill[data-fk="gender"][data-fv="f"]').click()
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SHOTS, "v3_female_filter_desk.png"))
        page.locator('.pill[data-fk="gender"][data-fv="all"]').click()
        page.wait_for_timeout(300)
        for slug, name in (("/size-guide/", "v3_size_guide_desk.png"), ("/about/", "v3_about_desk.png"), ("/privacy/", "v3_privacy_desk.png"), ("/terms/", "v3_terms_desk.png"), ("/404.html", "v3_404_desk.png")):
            page.goto(BASE + slug, wait_until="load")
            page.wait_for_timeout(400)
            page.screenshot(path=os.path.join(SHOTS, name))
        ctx.close()

        # ── 8) 엔진 전수 (16룩 × 프로필) ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"])
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(800)
        support = page.evaluate("""() => {
          const A = window.YOZM_APP, out = { combos: 0, failed: 0, samples: [] };
          const G = ['m','f','u'], FI = ['fitted','regular','relaxed','over'], AG = ['all','kids','10','20','30','40'];
          const looks = A.getLooks();
          for (const g of G) for (const f of FI) for (const a of AG) {
            out.combos++;
            try {
              A.setProfile({ g, age: a, h: 150 + (out.combos * 7) % 46, w: 42 + (out.combos * 11) % 75, f });
              for (const l of looks) {
                const sz = A.sizesForLook(l);
                if (!sz.top.label || !sz.bottom.inch || !sz.shoe.mm || !sz.outer.label) throw new Error('size ' + l.id);
              }
            } catch (e) { out.failed++; if (out.samples.length < 5) out.samples.push(g + '/' + f + '/' + a + ' :: ' + e.message); }
          }
          out.looks = looks.length; out.concepts = looks.map(l => [l.id, l.ageKey, l.concepts.join('+')]);
          return out;
        }""")
        report["support"] = support
        ctx.close()

        browser.close()

    # ── 정적 검사 ──
    static = {"inline_style_attrs": [], "inline_event_attrs": [], "inline_script_tags": [], "external_static_refs": [], "forbidden_words": [], "pages_dev_refs": [], "canonical": {}, "files": 0, "lookbook_files": {}, "asset_versions": {}, "csp": {}}
    site_files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in ("_shots", ".git")]
        for fn in filenames:
            if fn.endswith((".html", ".js", ".css", ".json", ".xml", ".txt", ".svg")) and not fn.startswith("_"):
                site_files.append(os.path.join(dirpath, fn))
    static["files"] = len(site_files)
    forbidden = ["더존", "현규", "임현규", "wisestar", "dujon", "af=", "tag=", "link.coupang", "picsum", "unsplash"]
    for f in site_files:
        txt = open(f, encoding="utf-8").read()
        rel = os.path.relpath(f, ROOT)
        for m in re.finditer(r'\sstyle\s*=\s*"', txt):
            static["inline_style_attrs"].append(rel)
        for m in re.finditer(r'\son[a-z]+\s*=\s*"', txt):
            static["inline_event_attrs"].append(rel)
        if rel.endswith(".html"):
            body = re.sub(r'<script type="application/ld\+json">.*?</script>', "", txt, flags=re.S)
            for m in re.finditer(r"<script(?![^>]*\bsrc=)[^>]*>", body):
                static["inline_script_tags"].append(rel)
            for m in re.finditer(r'(?:src|href)="(https?://[^"]+)"', txt):
                u = m.group(1)
                if not (u.startswith("https://yozmlook.com") or u.startswith("https://yozmlook.pages.dev")):
                    static["external_static_refs"].append((rel, u))
            m = re.search(r'<link rel="canonical" href="([^"]+)"', txt)
            if m:
                static["canonical"][rel] = m.group(1)
            vers = sorted(set(re.findall(r'/assets/([a-z]+\.(?:css|js)\?v=\d+)', txt)))
            static["asset_versions"][rel] = vers
        # 공개 방문 카운터 Worker 호스트(방문 집계 전용 · 개인 식별 정보 없음)는 금지어 검사에서 제외
        low = txt.lower().replace("visit-counter.wisestar823.workers.dev", "visit-counter.example.invalid")
        for w in forbidden:
            if w.lower() in low:
                static["forbidden_words"].append((rel, w))
        if rel.endswith((".html", ".xml", ".txt")) and "yozmlook.pages.dev" in txt:
            static["pages_dev_refs"].append(rel)
    try:
        from PIL import Image
        lbdir = os.path.join(ROOT, "assets", "lookbook")
        for fn in sorted(os.listdir(lbdir)):
            im = Image.open(os.path.join(lbdir, fn))
            static["lookbook_files"][fn] = list(im.size)
    except Exception as e:  # pragma: no cover
        static["lookbook_files"] = {"error": str(e)}

    headers = open(os.path.join(ROOT, "_headers"), encoding="utf-8").read()
    static["csp"] = {
        "cloudflareinsights": "static.cloudflareinsights.com" in headers and "https://cloudflareinsights.com" in headers,
        "worker": "https://visit-counter.wisestar823.workers.dev" in headers,
        "style_self_only": "style-src 'self'" in headers,
    }
    counter_js = open(os.path.join(ROOT, "assets", "counter.js"), encoding="utf-8").read()
    cfg_js = open(os.path.join(ROOT, "assets", "config.js"), encoding="utf-8").read()
    index_html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    static["integrations"] = {
        "footer_counter_el": 'class="footer-count" id="site-counter" data-site="yozmlook"' in index_html,
        "counter_js_worker": "visit-counter.wisestar823.workers.dev" in counter_js,
        "footer_count_css": ".footer-count" in open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8").read(),
        "catalog_url_cfg": "/assets/catalog_v3.json" in cfg_js,
        "catalog_file": os.path.exists(os.path.join(ROOT, "assets", "catalog_v3.json")),
        "v6_all_html": all(all("?v=6" in v for v in vs) for rel, vs in static["asset_versions"].items()) and all(not any("?v=3" in v or "?v=5" in v for v in vs) for vs in static["asset_versions"].values()),
        "index_has_data_js": "/assets/data.js?v=6" in index_html,
    }
    static["catalog"] = {
        "looks": len(CATALOG["looks"]), "items_total": sum(1 for l in CATALOG["looks"] for v in l["items"].values() if v),
        "with_url": sum(1 for l in CATALOG["looks"] for v in l["items"].values() if v and v.get("product_url")),
        "urls_https": all(v["product_url"].startswith("https://") for l in CATALOG["looks"] for v in l["items"].values() if v and v.get("product_url")),
        "images_exist": all(os.path.exists(os.path.join(ROOT, l["image"].lstrip("/"))) for l in CATALOG["looks"]),
        "image_paths_assets": all(l["image"].startswith("/assets/lookbook/") for l in CATALOG["looks"]),
        "forbidden_in_catalog": [w for w in forbidden if w.lower() in json.dumps(CATALOG, ensure_ascii=False).lower()],
    }
    report["static"] = static

    # ── 실패 집계 ──
    for k, v in report["pages"].items():
        if not (v["status"] == 200 and v["overflow_px"] <= 0 and not v["errors"] and v["broken_imgs"] == 0 and v["h1"] >= 1):
            fails.append("page " + k + " " + str(v))
    for k, v in report["fold"].items():
        if not (v["fold_ok"] and not v["errors"]):
            fails.append("fold " + k + " errors=" + str(v["errors"]))
    for vp_name, fl in report["filters"].items():
        for code, v in fl.items():
            if not v.get("ok"):
                fails.append("filter %s %s -> %s" % (vp_name, code, v))
    for name in ("infobar",):
        if not report[name].get("ok") or report[name].get("errors"):
            fails.append(name + " " + json.dumps({k: v for k, v in report[name].items() if k != "errors"}, ensure_ascii=False)[:600] + " err=" + str(report[name].get("errors")))
    if not report["drawer"].get("ok") or report["drawer"].get("errors"):
        fails.append("drawer default failed err=" + str(report["drawer"].get("errors")))
    if not report["drawer"].get("close", {}).get("ok"):
        fails.append("drawer close")
    if not report["drawer"].get("resize", {}).get("ok"):
        fails.append("drawer resize")
    if not report["checkboxes"].get("ok"):
        fails.append("checkboxes")
    if not report["checkboxes"].get("after_reload", {}).get("ok"):
        fails.append("checkboxes reload")
    if not report["checkboxes"].get("other_look", {}).get("ok"):
        fails.append("checkboxes other look")
    if not report["belt_null"].get("ok"):
        fails.append("belt null " + json.dumps(report["belt_null"], ensure_ascii=False))
    if not report["all_looks"].get("ok") or report["all_looks"].get("errors"):
        fails.append("all looks " + str([x for x in report["all_looks"]["looks"] if not x["ok"]])[:500])
    if not report["buy_order"].get("ok"):
        fails.append("buy order " + json.dumps(report["buy_order"], ensure_ascii=False)[:600])
    if not report["mobile_drawer"].get("ok") or report["mobile_drawer"].get("errors"):
        fails.append("mobile drawer " + str(report["mobile_drawer"].get("errors")))
    if report["support"].get("failed"):
        fails.append("support " + str(report["support"]))
    st = report["static"]
    if st["inline_style_attrs"] or st["inline_event_attrs"] or st["inline_script_tags"] or st["external_static_refs"] or st["forbidden_words"] or st["pages_dev_refs"]:
        fails.append("static hygiene " + json.dumps({k: st[k] for k in ("inline_style_attrs", "inline_event_attrs", "inline_script_tags", "external_static_refs", "forbidden_words", "pages_dev_refs")}, ensure_ascii=False)[:500])
    if not (len(st["lookbook_files"]) == 16 and all(v == [800, 1000] for v in st["lookbook_files"].values())):
        fails.append("lookbook files")
    if not all(st["csp"].values()):
        fails.append("csp " + str(st["csp"]))
    if not all(st["integrations"].values()):
        fails.append("integrations " + str(st["integrations"]))
    if not (st["catalog"]["looks"] == 16 and st["catalog"]["items_total"] == 138 and st["catalog"]["with_url"] == 133 and st["catalog"]["urls_https"] and st["catalog"]["images_exist"] and st["catalog"]["image_paths_assets"] and not st["catalog"]["forbidden_in_catalog"]):
        fails.append("catalog " + str(st["catalog"]))

    out_path = os.path.join(ROOT, "_verify_report.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    # ── 요약 출력 ──
    print("=== PAGES ===")
    for k, v in report["pages"].items():
        print(("OK  " if v["status"] == 200 and v["overflow_px"] <= 0 and not v["errors"] and v["broken_imgs"] == 0 else "FAIL"), k, "status=", v["status"], "ov=", v["overflow_px"], "broken=", v["broken_imgs"], "err=", v["errors"][:1])
    print("=== FOLD ===")
    for k, v in report["fold"].items():
        print(("OK  " if v["fold_ok"] else "FAIL"), k, "cards=", v["count"], "broken=", v["broken"], "imgNatural=", set(map(tuple, v["imgNatural"])), "ratio=", set(v["imgRendered"]), "first top/bottom=", v["firstTop"], v["firstBottom"], "vh=", v["vh"], "fully=", v["fullyVisible"], "counter=", v["counter"], "overflow=", v["overflow"], "err=", v["errors"][:1])
    print("=== FILTERS ===")
    for vp_name, fl in report["filters"].items():
        for code, v in fl.items():
            print(("OK  " if v["ok"] else "FAIL"), vp_name, code, {k: v[k] for k in v if k not in ("ok", "ids", "genders", "ages", "concepts")}, v.get("ids", ""))
    print("=== INFOBAR ===")
    print(" ok=", report["infobar"]["ok"], "radio_f=", report["infobar"]["radio_f"], "age_20_f=", report["infobar"]["age_20_f"], "saved=", report["infobar"]["profile_saved"], "my=", report["infobar"]["my_size_line"], "reload=", report["infobar"]["after_reload"], "restored=", report["infobar"]["restored_count"])
    print("=== DRAWER ===")
    d0 = report["drawer"]["probe"]
    print(" ok=", report["drawer"]["ok"], "title=", d0.get("title"), "kicker=", d0.get("kicker"), "coreRows=", d0.get("coreRows"), "optRows=", d0.get("optRows"), "total=", d0.get("total"), "scope=", d0.get("scope"), "panelW=", d0.get("panelW"), "palette=", d0.get("palette"))
    print(" rows:", [(r["slot"], r["primary"]["label"] if r["primary"] else None, r["primary"]["href"] if r["primary"] else None) for r in d0.get("rows", [])])
    print(" close=", report["drawer"].get("close"), "resize=", report["drawer"].get("resize"), "errors=", report["drawer"].get("errors"))
    print("=== CHECKBOXES ===")
    cb = report["checkboxes"]
    print(" ok=", cb["ok"], "core=", cb["core_sum"], "added=", cb["added"], "expected_total=", cb["expected_total"], "stored=", cb["stored"], "after_reload=", cb.get("after_reload"), "other_look=", cb.get("other_look", {}).get("ok"), cb.get("other_look", {}).get("probe"))
    print("=== BELT NULL ===")
    print(report["belt_null"])
    print("=== ALL LOOKS (138 items) ===")
    print(" ok=", report["all_looks"]["ok"], "looks=", len(report["all_looks"]["looks"]), "rows=", sum(x["rows"] for x in report["all_looks"]["looks"]), "bad=", [x for x in report["all_looks"]["looks"] if not x["ok"]], "errors=", report["all_looks"]["errors"])
    print("=== BUY ORDER (쿠팡 맨 뒤) ===")
    print(" ok=", report["buy_order"]["ok"], "rows=", report["buy_order"]["rows"], "order_ok=", report["buy_order"]["order_ok"], "null_rows=", report["buy_order"]["null_rows"], "bad=", report["buy_order"]["bad"][:3])
    print("=== MOBILE DRAWER ===")
    print(report["mobile_drawer"])
    print("=== SUPPORT ===")
    print({k: v for k, v in report["support"].items() if k not in ("concepts",)})
    print("=== STATIC ===")
    print({k: (v if not isinstance(v, dict) or k in ("csp", "integrations", "catalog") else len(v)) for k, v in st.items()})
    print("asset_versions:", st["asset_versions"])
    print("lookbook:", len(st["lookbook_files"]), set(map(tuple, st["lookbook_files"].values())))
    print("FAILURES:", len(fails))
    for x in fails:
        print(" -", x)


if __name__ == "__main__":
    main()
