# -*- coding: utf-8 -*-
"""요즘룩 (YOZM LOOK) v2 — 로컬 Playwright 검증 스크립트.
사전: python3 _serve.py 8765 &
실행: LD_LIBRARY_PATH=/workspace/.local/chromium-libs/usr/lib/x86_64-linux-gnu python3 _verify.py
"""
import json
import os
import re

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
SAFE_BUY_RE = re.compile(
    r"^https://(www\.)?(coupang\.com/np/search\?q=|musinsa\.com/search/goods\?keyword=|29cm\.co\.kr/store/search\?keyword="
    r"|oliveyoung\.co\.kr/store/search/getSearchMain\.do\?query=|mytheresa\.com/kr/ko/search\?q=|yoox\.com/kr/)"
)


def attach(page, bucket):
    def on_console(msg):
        if msg.type in ("error", "warning"):
            bucket.append("console.%s: %s" % (msg.type, msg.text))
    page.on("console", on_console)
    page.on("pageerror", lambda exc: bucket.append("pageerror: %s" % exc))
    page.on("requestfailed", lambda req: bucket.append("requestfailed: %s" % req.url))

    def on_request(req):
        u = req.url
        if not (u.startswith(BASE) or u.startswith("data:") or u.startswith("blob:")):
            bucket.append("external-request: " + u)
    page.on("request", on_request)


GALLERY_PROBE = """() => {
  const cards = Array.from(document.querySelectorAll('#look-grid .look-card'));
  const imgs = Array.from(document.querySelectorAll('#look-grid img.look-img'));
  const vh = window.innerHeight;
  const first = imgs[0] ? imgs[0].getBoundingClientRect() : null;
  const fullyVisible = imgs.filter(i => { const r = i.getBoundingClientRect(); return r.width > 0 && r.top >= 0 && r.bottom <= vh; }).length;
  return {
    count: cards.length,
    ids: cards.map(c => c.dataset.id),
    genders: cards.map(c => c.dataset.gender),
    titles: cards.map(c => (c.querySelector('.look-title') || {}).textContent || ''),
    subs: cards.map(c => (c.querySelector('.look-sub') || {}).textContent || ''),
    badges: cards.map(c => (c.querySelector('.look-size') || {}).textContent || ''),
    tags: cards.map(c => (c.querySelector('.look-tag') || {}).textContent || ''),
    broken: imgs.filter(i => !i.complete || i.naturalWidth === 0).length,
    firstTop: first ? +first.top.toFixed(1) : null,
    firstBottom: first ? +first.bottom.toFixed(1) : null,
    firstW: first ? +first.width.toFixed(1) : null,
    firstH: first ? +first.height.toFixed(1) : null,
    fullyVisible: fullyVisible,
    vh: vh,
    bodyBg: getComputedStyle(document.body).backgroundColor,
    headerBg: getComputedStyle(document.querySelector('.site-header')).backgroundColor,
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    infoVisible: (() => { const i = document.getElementById('info'); if (!i) return false; const r = i.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.height <= 140; })(),
    infoFields: Array.from(document.querySelectorAll('#info-form [data-pf]')).length
  };
}"""

DRAWER_PROBE = """() => {
  const d = document.getElementById('drawer');
  if (!d || d.hidden) return { open: false };
  const links = Array.from(d.querySelectorAll('a.buy')).map(a => a.getAttribute('href') || '');
  const imgs = Array.from(d.querySelectorAll('img'));
  const panel = d.querySelector('.drawer-panel');
  const pr = panel ? panel.getBoundingClientRect() : null;
  return {
    open: true,
    title: (d.querySelector('.drawer-title') || {}).textContent || '',
    sub: (d.querySelector('.drawer-sub') || {}).textContent || '',
    note: (d.querySelector('.drawer-note') || {}).textContent || '',
    sizeStats: Array.from(d.querySelectorAll('.size-stat')).map(x => x.innerText.replace(/\\s+/g, ' ').trim()),
    sizeMeta: (d.querySelector('#dyn-size-meta') || {}).textContent || '',
    specRows: d.querySelectorAll('.spec-row').length,
    mainRows: d.querySelectorAll('.spec-main-list .spec-row').length,
    slots: Array.from(d.querySelectorAll('.spec-slot')).map(x => x.textContent.trim()),
    chips: Array.from(d.querySelectorAll('.size-chip')).map(x => x.textContent.trim()),
    buyCount: links.length,
    badLinks: links.filter(h => !/^https:\\/\\/(www\\.)?(coupang\\.com\\/np\\/search\\?q=|musinsa\\.com\\/search\\/goods\\?keyword=|29cm\\.co\\.kr\\/store\\/search\\?keyword=|oliveyoung\\.co\\.kr\\/store\\/search\\/getSearchMain\\.do\\?query=|mytheresa\\.com\\/kr\\/ko\\/search\\?q=|yoox\\.com\\/kr\\/)/.test(h)).length,
    linkHosts: Array.from(new Set(links.map(h => { try { return new URL(h).host; } catch (e) { return 'BAD'; } }))),
    affMatches: (links.join(' ').match(/(?:^|[?&])(af|tag|subid|utm_)=|link\\.coupang\\.com/gi) || []).length,
    imgsOk: imgs.every(i => i.complete && i.naturalWidth > 0),
    panelW: pr ? Math.round(pr.width) : 0,
    panelH: pr ? Math.round(pr.height) : 0,
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    inlineFields: d.querySelectorAll('#drawer-profile [data-pf]').length,
    details: d.querySelectorAll('details.highend').length
  };
}"""


def main():
    report = {"pages": {}, "fold": {}, "filters": {}, "interaction": {}, "support": {}, "static": {}, "errors": []}
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ── 1) 전 페이지 × 2 뷰포트: HTTP 200 · 오류 0 · 가로 오버플로 0 · 깨진 이미지 0 ──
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
                bgs = page.evaluate("Array.from(new Set(Array.from(document.querySelectorAll('header,main,section,footer,body')).map(e => getComputedStyle(e).backgroundColor).filter(c => c !== 'rgba(0, 0, 0, 0)'))).sort()")
                report["pages"]["%s %s" % (vp_name, path)] = {
                    "status": resp.status if resp else None,
                    "overflow_px": ov,
                    "h1": h1,
                    "broken_imgs": broken,
                    "bg_colors": bgs,
                    "title": page.title(),
                    "errors": list(errs),
                }
            ctx.close()

        # ── 2) 첫 화면(above the fold) — 룩북 사진이 바로 보이는지 + 필터 + 내 정보 바 ──
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1)
            page = ctx.new_page()
            errs = []
            attach(page, errs)
            page.goto(BASE + "/", wait_until="load")
            page.wait_for_timeout(900)
            g = page.evaluate(GALLERY_PROBE)
            report["fold"][vp_name] = {
                **g,
                "errors": list(errs),
                "fold_ok": bool(
                    g["count"] == 8 and g["broken"] == 0 and g["overflow"] <= 0
                    and g["bodyBg"] == "rgb(255, 255, 255)"
                    and g["firstTop"] is not None and g["firstTop"] < vp["height"]
                    and g["firstBottom"] is not None and g["firstBottom"] <= vp["height"]
                    and g["fullyVisible"] >= (4 if vp_name == "desk" else 2)
                    and g["infoVisible"] and g["infoFields"] == 4
                    and all(t.strip() == "AI 참고 이미지" for t in g["tags"])
                ),
            }
            # 필터: 전체 8 · 남성 4 · 여성 3 · 유니섹스 1
            filt = {}
            for code, exp in (("m", 4), ("f", 3), ("u", 1), ("all", 8)):
                page.locator('.pill[data-filter="%s"]' % code).click()
                page.wait_for_timeout(200)
                info = page.evaluate("""() => ({
                  count: document.querySelectorAll('#look-grid .look-card').length,
                  genders: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.gender),
                  pressed: document.querySelector('.pill[data-filter="' + window.YOZM_APP.getActiveFilter() + '"]').getAttribute('aria-pressed'),
                  countLabel: document.getElementById('look-count').textContent
                })""")
                ok = info["count"] == exp and info["pressed"] == "true" and info["countLabel"].startswith(str(exp))
                if code != "all":
                    ok = ok and all(code in x.split() for x in info["genders"])
                filt[code] = {"ok": bool(ok), **info}
            report["filters"][vp_name] = filt
            ctx.close()

        # ── 3) 상호작용: 인라인 내 정보 바 · 드로어 · 드로어 내 인라인 사이즈 · 닫기 3종 ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(800)
        inter = {}

        # 상단 인라인 바: 여성 / 20대 / 162 / 50 / 여유
        page.locator('#info-form input[type=radio][value="f"]').check(force=True)
        page.select_option('#info-form [data-pf="a"]', "20")
        page.fill('#info-form [data-pf="h"]', "162")
        page.fill('#info-form [data-pf="w"]', "50")
        page.select_option('#info-form [data-pf="f"]', "relaxed")
        page.locator('#info-apply').click()
        page.wait_for_timeout(500)
        inter["profile_saved"] = page.evaluate("JSON.parse(localStorage.getItem('yozm.profile.v1'))")
        inter["my_size_line"] = page.locator("#my-size-line").inner_text()
        g1 = page.evaluate(GALLERY_PROBE)
        inter["order_after_female"] = g1["ids"][:4]
        inter["badges_after_female"] = g1["badges"][:3]
        exp_badge = page.evaluate("""() => {
          const A = window.YOZM_APP;
          const e = A.LOOKBOOK.find(x => x.id === 'f_minimal_winter');
          return '내 추천 ' + A.sizeBadgeText(A.sizesForLook(e));
        }""")
        inter["expected_badge_female"] = exp_badge
        inter["badge_matches_engine"] = inter["badges_after_female"][0] == exp_badge

        # 새로고침 후에도 localStorage 프로필 유지
        page.reload(wait_until="load")
        page.wait_for_timeout(800)
        inter["profile_persist_h"] = page.input_value('#info-form [data-pf="h"]')
        inter["profile_persist_g"] = page.evaluate("document.querySelector('#info-form input[type=radio]:checked').value")
        inter["order_after_reload"] = page.evaluate(GALLERY_PROBE)["ids"][:4]

        # 카드 클릭 → 상세 드로어
        page.locator('.look-card[data-id="f_minimal_winter"] .look-btn').click()
        page.wait_for_timeout(600)
        d1 = page.evaluate(DRAWER_PROBE)
        inter["drawer_open"] = d1
        inter["drawer_ok"] = bool(
            d1.get("open") and d1.get("title") == "여성 미니멀 겨울" and len(d1.get("sizeStats", [])) == 4
            and d1.get("mainRows") == 4 and d1.get("specRows", 0) >= 8 and d1.get("details") == 1
            and d1.get("badLinks") == 0 and d1.get("affMatches") == 0 and d1.get("imgsOk")
            and any(h.endswith("coupang.com") for h in d1.get("linkHosts", []))
            and any(h.endswith("musinsa.com") for h in d1.get("linkHosts", []))
            and any(h.endswith("29cm.co.kr") for h in d1.get("linkHosts", []))
            and any(h.endswith("oliveyoung.co.kr") for h in d1.get("linkHosts", []))
            and any(h.endswith("mytheresa.com") for h in d1.get("linkHosts", []))
            and any(h.endswith("yoox.com") for h in d1.get("linkHosts", []))
            and d1.get("note", "").startswith("AI 스타일 참고 이미지")
            and d1.get("overflow", 0) <= 0 and d1.get("panelW", 0) >= 800
        )
        inter["drawer_main_slots"] = d1.get("slots", [])[:4]
        inter["drawer_chips"] = d1.get("chips", [])[:4]

        # 드로어 안 인라인 사이즈 변경 → 추천 사이즈 즉시 갱신
        before = d1.get("sizeStats")
        page.locator('#drawer-profile [data-pf="h"]').fill("172")
        page.locator('#drawer-profile [data-pf="w"]').fill("68")
        page.locator('#drawer-profile [data-pf="h"]').dispatch_event("change")
        page.wait_for_timeout(400)
        d2 = page.evaluate(DRAWER_PROBE)
        inter["drawer_size_before"] = before
        inter["drawer_size_after"] = d2.get("sizeStats")
        inter["drawer_chips_after"] = d2.get("chips", [])[:4]
        inter["inline_size_updated"] = bool(before != d2.get("sizeStats") and d2.get("badLinks") == 0)
        inter["top_bar_synced_after_drawer"] = page.input_value('#info-form [data-pf="h"]')
        inter["profile_after_drawer"] = page.evaluate("JSON.parse(localStorage.getItem('yozm.profile.v1'))")

        # 닫기 ① × 버튼
        page.locator('.drawer-close').click()
        page.wait_for_timeout(450)
        inter["closed_by_x"] = page.evaluate("document.getElementById('drawer').hidden")
        # 닫기 ② 배경 클릭
        page.locator('.look-card[data-id="m_minimal_winter"] .look-btn').click()
        page.wait_for_timeout(500)
        page.mouse.click(20, 450)
        page.wait_for_timeout(450)
        inter["closed_by_backdrop"] = page.evaluate("document.getElementById('drawer').hidden")
        # 닫기 ③ ESC
        page.locator('.look-card[data-id="m_minimal_winter"] .look-btn').click()
        page.wait_for_timeout(500)
        page.keyboard.press("Escape")
        page.wait_for_timeout(450)
        inter["closed_by_esc"] = page.evaluate("document.getElementById('drawer').hidden")
        inter["body_unlocked"] = page.evaluate("!document.body.classList.contains('drawer-open')")

        # 헤더 '내 사이즈' → 인라인 바 포커스
        page.locator('#size-focus-btn').click()
        page.wait_for_timeout(500)
        inter["size_focus_active_pf"] = page.evaluate("(document.activeElement && document.activeElement.getAttribute('data-pf')) || document.activeElement.tagName")
        inter["errors"] = list(errs)
        report["interaction"] = inter
        ctx.close()

        # ── 4) 모바일 드로어: 풀스크린 시트 + 인라인 사이즈 ──
        ctx = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(800)
        page.locator('.look-card[data-id="m_daily_winter"] .look-btn').click()
        page.wait_for_timeout(600)
        dm = page.evaluate(DRAWER_PROBE)
        report["mob_drawer"] = {
            **dm,
            "ok": bool(dm.get("open") and dm.get("panelW") == 390 and dm.get("mainRows") == 4 and dm.get("badLinks") == 0
                       and dm.get("overflow", 0) <= 0 and dm.get("imgsOk") and dm.get("note")),
            "errors": list(errs),
        }
        ctx.close()

        # ── 5) 전체 조합 지원 검증 (브라우저 내 엔진으로 전수 · 2,700개) ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"])
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(700)
        support = page.evaluate(
            """() => {
          const A = window.YOZM_APP;
          const out = { total: 0, failed: 0, samples: [], brands: new Set(), accBrands: new Set(), noHighend: 0, noPerfume: 0 };
          const G = ['m','f','u'], AG = [10,20,30,40,50], ST = ['daily','minimal','street','business','outdoor'];
          const SE = ['winter','fw','summer'], BU = ['value','basic','upgrade'], FI = ['fitted','regular','relaxed','over'];
          let i = 0;
          for (const f of FI) for (const b of BU) for (const s of SE) for (const st of ST) for (const a of AG) for (const g of G) {
            i++;
            const h = 150 + (i * 7) % 46;
            const w = 42 + (i * 11) % 75;
            out.total++;
            try {
              const res = A.computeResult(A.sanitizeState({ g, a, h, w, f, st, s, b }));
              if (!res.looks || res.looks.length !== 3) throw new Error('looks');
              for (const l of res.looks) {
                if (l.pieces.length !== 4 || l.accs.length !== 2) throw new Error('pieces');
                for (const p of l.pieces.concat(l.accs)) {
                  if (!p.brand || !p.item) throw new Error('brand');
                  if (!(p.price[0] > 0 && p.price[1] >= p.price[0])) throw new Error('price');
                  if (!A.marketplaceUrl('coupang', p.query, res.state).startsWith('https://www.coupang.com/np/search?q=')) throw new Error('coupang url');
                  if (!A.marketplaceUrl('musinsa', p.query, res.state).startsWith('https://www.musinsa.com/search/goods?keyword=')) throw new Error('musinsa url');
                  if (!A.marketplaceUrl('29cm', p.query, res.state).startsWith('https://www.29cm.co.kr/store/search?keyword=')) throw new Error('29cm url');
                  if (p.slot === 'acc') out.accBrands.add(p.brand); else out.brands.add(p.brand);
                }
              }
              if (res.picks.length < 6) throw new Error('picks ' + res.picks.length);
              if (!res.picks.some(p => p.kind === 'perfume')) out.noPerfume++;
              if (!res.highend.length) out.noHighend++;
              if (!res.sizes.top.label || !res.sizes.bottom.inch) throw new Error('size');
            } catch (e) {
              out.failed++;
              if (out.samples.length < 5) out.samples.push(g + '/' + a + '/' + st + '/' + s + '/' + b + '/' + f + ' :: ' + e.message);
            }
          }
          out.brands = Array.from(out.brands); out.accBrands = Array.from(out.accBrands);
          /* 룩북 8컷 × 프로필 8종: 사이즈·스펙 계산 전수 */
          let lb = 0;
          out.lookbookCombos = 0;
          for (const e of A.LOOKBOOK) for (const g of G) for (const f of FI) {
            lb++;
            try {
              const A2 = A;
              A2.setProfile({ g, a: 30, h: 160 + (lb * 5) % 30, w: 50 + (lb * 7) % 30, f });
              const sz = A2.sizesForLook(e);
              if (!sz.top.label || !sz.bottom.inch || !sz.shoe.mm) throw new Error('size');
              const st = A2.stateForLookbook(e);
              const res = A2.computeResult(st);
              if (!res.looks.length) throw new Error('res');
            } catch (err) {
              out.failed++;
              if (out.samples.length < 8) out.samples.push('lookbook ' + e.id + ' ' + g + '/' + f + ' :: ' + err.message);
            }
          }
          out.lookbookCombos = lb;
          out.mainCombos = 3 * 5 * 5 * 3 * 3;
          out.withFit = out.mainCombos * 4;
          return out;
        }"""
        )
        report["support"] = support
        ctx.close()

        # ── 6) 스크린샷 (요구 산출물 4장 + QA 컷) ──
        # 6-1. 데스크톱 홈 첫 화면
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(1100)
        page.screenshot(path=os.path.join(DL, "yozmlook_v2_home_desk_1225.png"))
        page.screenshot(path=os.path.join(SHOTS, "v2_home_desk_full.png"), full_page=True)
        # 6-2. 데스크톱 상세 드로어 열림
        page.locator('.look-card[data-id="m_minimal_winter"] .look-btn').click()
        page.wait_for_timeout(900)
        page.screenshot(path=os.path.join(DL, "yozmlook_v2_detail_desk_1225.png"))
        # QA: 여성 룩 드로어
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        page.locator('.look-card[data-id="f_minimal_winter"] .look-btn').click()
        page.wait_for_timeout(700)
        page.screenshot(path=os.path.join(SHOTS, "v2_detail_desk_female.png"))
        ctx.close()

        # 6-3/6-4. 모바일 홈 첫 화면 · 상세 시트
        ctx = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(1100)
        page.screenshot(path=os.path.join(DL, "yozmlook_v2_home_mob_1225.png"))
        page.screenshot(path=os.path.join(SHOTS, "v2_home_mob_full.png"), full_page=True)
        page.locator('.look-card[data-id="f_daily_winter"] .look-btn').click()
        page.wait_for_timeout(900)
        page.screenshot(path=os.path.join(DL, "yozmlook_v2_detail_mob_1225.png"))
        ctx.close()

        # 서브페이지 QA 컷
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        for slug, name in (("/size-guide/", "v2_size_guide_desk.png"), ("/about/", "v2_about_desk.png"), ("/terms/", "v2_terms_desk.png"), ("/404.html", "v2_404_desk.png")):
            page.goto(BASE + slug, wait_until="load")
            page.wait_for_timeout(400)
            page.screenshot(path=os.path.join(SHOTS, name))
        ctx.close()

        browser.close()

    # ── 7) 정적 검사 ──
    static = {"inline_style_attrs": [], "inline_event_attrs": [], "inline_script_tags": [], "external_static_refs": [],
              "forbidden_words": [], "pages_dev_refs": [], "canonical": {}, "files": 0, "lookbook_files": {}}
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
        low = txt.lower()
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
    report["static"] = static

    out_path = os.path.join(ROOT, "_verify_report.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    # ── 요약 출력 ──
    print("=== PAGES ===")
    bad_pages = 0
    for k, v in report["pages"].items():
        ok = v["status"] == 200 and v["overflow_px"] <= 0 and not v["errors"] and v["broken_imgs"] == 0 and v["h1"] >= 1
        if not ok:
            bad_pages += 1
        print(("OK  " if ok else "FAIL"), k, "status=", v["status"], "ov=", v["overflow_px"], "broken=", v["broken_imgs"], "bg=", v["bg_colors"][:3], "err=", v["errors"][:2])
    print("=== FOLD (첫 화면) ===")
    bad_fold = 0
    for k, v in report["fold"].items():
        if not v["fold_ok"]:
            bad_fold += 1
        print(("OK  " if v["fold_ok"] else "FAIL"), k, "| cards:", v["count"], "| first img top/bottom:", v["firstTop"], "/", v["firstBottom"], "vh:", v["vh"], "| fully visible imgs:", v["fullyVisible"], "| body bg:", v["bodyBg"], "| info bar slim:", v["infoVisible"], "fields:", v["infoFields"], "| overflow:", v["overflow"], "| err:", v["errors"][:2])
    print("=== FILTERS ===")
    bad_filters = 0
    for vp_name, fl in report["filters"].items():
        for code, v in fl.items():
            if not v["ok"]:
                bad_filters += 1
            print(("OK  " if v["ok"] else "FAIL"), vp_name, code, "count=", v["count"], "label=", v["countLabel"], "genders=", [g for g in v["genders"]][:5])
    print("=== INTERACTION ===")
    for k in ("profile_saved", "my_size_line", "order_after_female", "badges_after_female", "expected_badge_female", "badge_matches_engine",
              "profile_persist_h", "profile_persist_g", "order_after_reload", "drawer_ok", "drawer_main_slots", "drawer_chips",
              "drawer_size_before", "drawer_size_after", "drawer_chips_after", "inline_size_updated", "top_bar_synced_after_drawer",
              "profile_after_drawer", "closed_by_x", "closed_by_backdrop", "closed_by_esc", "body_unlocked", "size_focus_active_pf", "errors"):
        print(" ", k, "=", report["interaction"].get(k))
    d1 = report["interaction"].get("drawer_open") or {}
    print("  drawer hosts:", d1.get("linkHosts"), "| specRows:", d1.get("specRows"), "| note:", d1.get("note"))
    print("=== MOBILE DRAWER ===")
    md = report["mob_drawer"]
    print(("OK  " if md.get("ok") else "FAIL"), "panelW=", md.get("panelW"), "mainRows=", md.get("mainRows"), "badLinks=", md.get("badLinks"), "overflow=", md.get("overflow"), "err=", md.get("errors"))
    print("=== SUPPORT ===")
    s = report["support"]
    print({k: (len(v) if isinstance(v, list) else v) for k, v in s.items() if k not in ("samples",)})
    print("samples:", s.get("samples"))
    print("=== STATIC ===")
    print({k: (v if not isinstance(v, list) else v[:8]) for k, v in static.items() if k != "lookbook_files"})
    print("lookbook:", static["lookbook_files"])
    lb_ok = len(static["lookbook_files"]) == 8 and all(v == [800, 1000] for v in static["lookbook_files"].values())
    print("bad_pages=", bad_pages, "bad_fold=", bad_fold, "bad_filters=", bad_filters, "lookbook_ok=", lb_ok)


if __name__ == "__main__":
    main()
