# -*- coding: utf-8 -*-
"""요즘룩 (YOZM LOOK) — 로컬 Playwright 검증 스크립트.
사전: python3 _serve.py 8765 &
실행: python3 _verify.py
"""
import json
import os
import re
import sys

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

COMBOS = [
    ("m30-minimal-winter", "?g=m&a=30&h=178&w=74&st=minimal&s=winter&f=regular&b=basic"),
    ("f20-daily-winter", "?g=f&a=20&h=162&w=50&st=daily&s=winter&f=regular&b=basic"),
    ("m40-business-winter-upgrade", "?g=m&a=40&h=172&w=82&st=business&s=winter&f=regular&b=upgrade"),
    ("f30-street-summer-over-value", "?g=f&a=30&h=165&w=55&st=street&s=summer&f=over&b=value"),
    ("u20-outdoor-fw-relaxed-upgrade", "?g=u&a=20&h=175&w=68&st=outdoor&s=fw&f=relaxed&b=upgrade"),
    ("m50-minimal-fw-fitted-value", "?g=m&a=50&h=168&w=70&st=minimal&s=fw&f=fitted&b=value"),
    ("f50-business-summer-basic", "?g=f&a=50&h=160&w=58&st=business&s=summer&f=regular&b=basic"),
    ("m10-street-winter-over-upgrade", "?g=m&a=10&h=158&w=48&st=street&s=winter&f=over&b=upgrade"),
]

BAD_LINK_RE = re.compile(
    r"^https://(www\.)?(coupang\.com/np/search\?q=|musinsa\.com/search/goods\?keyword=|29cm\.co\.kr/store/search\?keyword="
    r"|oliveyoung\.co\.kr/store/search/getSearchMain\.do\?query=|mytheresa\.com/kr/ko/search\?q=|yoox\.com/kr/)"
)
AFF_RE = re.compile(r"(?:^|[?&])(af|tag|subid|utm_)=|link\.coupang\.com", re.I)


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


def result_probe(page):
    return page.evaluate(
        """() => {
      const r = document.querySelector('#result');
      if (!r) return { missing: true };
      const q = s => Array.from(r.querySelectorAll(s));
      const links = q('.buy').map(a => a.getAttribute('href') || '');
      return {
        hidden: r.hidden,
        h2: (r.querySelector('.result-mast h2') || {}).textContent || '',
        summary: (r.querySelector('.result-summary') || {}).textContent || '',
        sizeBigs: q('.size-big').map(e => e.textContent.trim()),
        fitBadge: (r.querySelector('.fit-badge') || {}).textContent || '',
        tips: q('.tip').length,
        looks: q('.look-card').length,
        lookNames: q('.look-name').map(e => e.textContent.trim()),
        lookTotals: q('.look-total strong').map(e => e.textContent.trim()),
        cardsPerLook: q('.look-card').map(l => l.querySelectorAll('.item-card').length),
        pickCats: q('.pick-cat').map(e => e.textContent.trim()),
        perks: q('.pick-name').map(e => e.textContent.trim()),
        highend: q('.highend-item').length,
        lookbook: (function () {
          const b = r.querySelector('.lookbook-block'); if (!b) return null;
          const i = b.querySelector('img.lookbook-img'), f = b.querySelector('.lookbook-frame').getBoundingClientRect();
          return {
            id: b.getAttribute('data-lookbook'), src: i && i.getAttribute('src'),
            natural: i ? [i.naturalWidth, i.naturalHeight] : null, complete: i ? i.complete : null,
            ratio: +(f.width / f.height).toFixed(3),
            badge: (b.querySelector('.lookbook-badge') || {}).textContent || '',
            notice: (b.querySelector('.lookbook-notice') || {}).textContent || '',
            fitNote: !!b.querySelector('.lookbook-fitnote')
          };
        })(),
        buyCount: links.length,
        linkHosts: Array.from(new Set(links.map(h => { try { return new URL(h).host; } catch(e) { return 'BAD:'+h; } }))),
        badLinks: links.filter(h => !/^https:\\/\\/(www\\.)?(coupang\\.com\\/np\\/search\\?q=|musinsa\\.com\\/search\\/goods\\?keyword=|29cm\\.co\\.kr\\/store\\/search\\?keyword=|oliveyoung\\.co\\.kr\\/store\\/search\\/getSearchMain\\.do\\?query=|mytheresa\\.com\\/kr\\/ko\\/search\\?q=|yoox\\.com\\/kr\\/)/.test(h)).length,
        affMatches: (links.join(' ').match(/(?:^|[?&])(af|tag|subid|utm_)=|link\\.coupang\\.com/gi) || []).length,
        externalImgs: q('img').filter(i => /^https?:/.test(i.getAttribute('src') || '')).length,
        overflow: document.documentElement.scrollWidth - window.innerWidth,
        firstLookPieces: q('.look-card')[0] ? Array.from(q('.look-card')[0].querySelectorAll('.item-card')).map(c => ({
          brand: c.querySelector('.item-brand').textContent.trim(),
          name: c.querySelector('.item-name').textContent.trim(),
          meta: c.querySelector('.item-meta').textContent.trim(),
          price: c.querySelector('.item-price').textContent.trim()
        })) : []
      };
    }"""
    )


def main():
    report = {"pages": {}, "combos": {}, "interaction": {}, "support": {}, "static": {}, "errors": []}
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ── 1) 전 페이지 × 2 뷰포트: HTTP 200 · 오류 0 · 가로 오버플로 0 ──
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1)
            page = ctx.new_page()
            errs = []
            attach(page, errs)
            for path in PAGES:
                errs.clear()
                resp = page.goto(BASE + path, wait_until="load")
                page.wait_for_timeout(450)
                ov = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                h1 = page.locator("h1").count()
                report["pages"]["%s %s" % (vp_name, path)] = {
                    "status": resp.status if resp else None,
                    "overflow_px": ov,
                    "h1": h1,
                    "title": page.title(),
                    "errors": list(errs),
                }
            ctx.close()

        # ── 2) 조합 스팟체크 (데스크톱 + 모바일) ──
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1)
            page = ctx.new_page()
            errs = []
            attach(page, errs)
            for name, query in COMBOS:
                errs.clear()
                resp = page.goto(BASE + "/" + query, wait_until="load")
                page.wait_for_timeout(350)
                probe = result_probe(page)
                probe["status"] = resp.status if resp else None
                probe["errors"] = list(errs)
                report["combos"]["%s | %s" % (vp_name, name)] = probe
            ctx.close()

        # ── 3) 폼 상호작용 · URL 복원 · 링크 복사 ──
        ctx = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(400)
        # 기본값(계절 자동)
        inter = {}
        inter["auto_season_checked"] = page.evaluate("document.querySelector('input[name=s]:checked').value")
        inter["initial_result_hidden"] = page.evaluate("document.getElementById('result').hidden")
        inter["season_hint"] = page.locator("#season-hint").inner_text()
        inter["edition_badge"] = page.locator("#edition-text").inner_text()
        # 폼 입력: 여성 / 20대 / 162 / 50 / 살짝 넉넉 / 미니멀 / 겨울 / 업그레이드
        page.locator('input[name="g"][value="f"]').check(force=True)
        page.locator('input[name="a"][value="20"]').check(force=True)
        page.fill("#h-num", "162")
        page.fill("#w-num", "50")
        page.locator('input[name="f"][value="relaxed"]').check(force=True)
        page.locator('input[name="st"][value="minimal"]').check(force=True)
        page.locator('input[name="s"][value="winter"]').check(force=True)
        page.locator('input[name="b"][value="upgrade"]').check(force=True)
        page.wait_for_timeout(150)
        inter["range_follows_number"] = page.evaluate("({h: document.getElementById('h-range').value, w: document.getElementById('w-range').value})")
        page.locator("#pref-form button[type=submit]").click()
        page.wait_for_timeout(700)
        inter["after_submit_hidden"] = page.evaluate("document.getElementById('result').hidden")
        inter["after_submit_query"] = page.evaluate("location.search")
        inter["after_submit_probe"] = result_probe(page)
        # 새로고침 없이 URL만으로 복원되는지 (새 페이지)
        q = inter["after_submit_query"]
        page2 = ctx.new_page()
        errs2 = []
        attach(page2, errs2)
        page2.goto(BASE + "/" + q, wait_until="load")
        page2.wait_for_timeout(500)
        inter["restore_hidden"] = page2.evaluate("document.getElementById('result').hidden")
        inter["restore_inputs"] = page2.evaluate(
            "({g: document.querySelector('input[name=g]:checked').value, a: document.querySelector('input[name=a]:checked').value, h: document.getElementById('h-num').value, w: document.getElementById('w-num').value, f: document.querySelector('input[name=f]:checked').value, st: document.querySelector('input[name=st]:checked').value, s: document.querySelector('input[name=s]:checked').value, b: document.querySelector('input[name=b]:checked').value})"
        )
        inter["restore_h2"] = (result_probe(page2) or {}).get("h2")
        inter["restore_errors"] = list(errs2)
        # 링크 복사 버튼
        page2.locator("#copy-link").click()
        page2.wait_for_timeout(350)
        inter["toast_after_copy"] = page2.locator("#toast").inner_text()
        # 슬라이더 라이브 업데이트
        page2.evaluate("() => { const r = document.getElementById('h-range'); r.value = 170; r.dispatchEvent(new Event('input', {bubbles:true})); }")
        page2.wait_for_timeout(350)
        inter["live_h_after_slider"] = page2.evaluate("document.getElementById('h-num').value")
        inter["live_query_after_slider"] = page2.evaluate("location.search")
        inter["live_errors"] = list(errs) + list(errs2)
        report["interaction"] = inter
        ctx.close()

        # ── 4) 전체 조합 지원 검증 (브라우저 내 엔진으로 전수) ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"])
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(500)
        support = page.evaluate(
            """() => {
          const A = window.YOZM_APP;
          const out = { total: 0, failed: 0, samples: [], brands: new Set(), accBrands: new Set(), noHighend: 0, noPerfume: 0, base: {} };
          const G = ['m','f','u'], AG = [10,20,30,40,50], ST = ['daily','minimal','street','business','outdoor'];
          const SE = ['winter','fw','summer'], BU = ['value','basic','upgrade'], FI = ['fitted','regular','relaxed','over'];
          let i = 0;
          for (const f of FI) for (const b of BU) for (const s of SE) for (const st of ST) for (const a of AG) for (const g of G) {
            i++;
            const h = 150 + (i * 7) % 46;      // 150~195
            const w = 42 + (i * 11) % 75;      // 42~116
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
          out.mainCombos = 3 * 5 * 5 * 3 * 3;      // 675
          out.withFit = out.mainCombos * 4;       // 2700
          out.trends = (function(){ const t = A.getTrends(); return { perfumes: (t.perfumes||[]).length, highend: (t.highend||[]).length, edition: t.meta && t.meta.editionBySeason }; })();
          return out;
        }"""
        )
        report["support"] = support

        # ── 4b) image_url 실사 사진 슬롯 동작 (성공: 사진 표시 / 실패: SVG 폴백) ──
        img_initial = page.evaluate(
            """() => {
          const A = window.YOZM_APP;
          const st = A.sanitizeState({ g:'m', a:30, h:178, w:74, f:'regular', st:'minimal', s:'winter', b:'basic' });
          const res = A.computeResult(st);
          res.looks[0].pieces[0].image_url = '/favicon.svg';
          res.looks[0].pieces[1].image_url = '/no-such-image.jpg';
          A.renderResult(res);
          return { hasPhoto: document.querySelectorAll('#result .item-art.has-photo').length, imgs: document.querySelectorAll('#result img.art-img').length };
        }"""
        )
        page.wait_for_timeout(700)
        img_settled = page.evaluate(
            """() => {
          const f = document.querySelector('#result .item-frame');
          const r = f ? f.getBoundingClientRect() : null;
          return {
            hasPhoto: document.querySelectorAll('#result .item-art.has-photo').length,
            imgs: document.querySelectorAll('#result img.art-img').length,
            ratio: r && r.height ? +(r.width / r.height).toFixed(3) : null
          };
        }"""
        )
        report["image_slot"] = {"initial": img_initial, "settled": img_settled}
        ctx.close()

        # ── 4c) AI 에디토리얼 룩북 8컷 매핑·로딩·고지 검증 ──
        LOOKBOOK_CASES = [
            ("m|minimal|winter", "?g=m&a=30&h=178&w=74&st=minimal&s=winter&f=regular&b=basic", "m_minimal_winter", False),
            ("m|daily|winter", "?g=m&a=20&h=175&w=68&st=daily&s=winter&f=regular&b=basic", "m_daily_winter", False),
            ("m|business|winter", "?g=m&a=40&h=172&w=82&st=business&s=winter&f=regular&b=upgrade", "m_business_winter", False),
            ("m|street|winter", "?g=m&a=20&h=178&w=70&st=street&s=winter&f=over&b=basic", "m_street_winter", False),
            ("f|minimal|winter", "?g=f&a=30&h=165&w=55&st=minimal&s=winter&f=regular&b=basic", "f_minimal_winter", False),
            ("f|daily|winter", "?g=f&a=20&h=162&w=50&st=daily&s=winter&f=regular&b=basic", "f_daily_winter", False),
            ("f|business|winter", "?g=f&a=40&h=163&w=56&st=business&s=winter&f=regular&b=basic", "f_business_winter", False),
            ("u|outdoor|fw", "?g=u&a=20&h=175&w=68&st=outdoor&s=fw&f=relaxed&b=upgrade", "u_casual_all", False),
            ("f|street|winter", "?g=f&a=20&h=163&w=50&st=street&s=winter&f=regular&b=basic", "f_daily_winter", True),
            ("m|minimal|fw", "?g=m&a=50&h=168&w=70&st=minimal&s=fw&f=fitted&b=value", "u_casual_all", True),
            ("f|street|summer", "?g=f&a=30&h=165&w=55&st=street&s=summer&f=over&b=value", "u_casual_all", True),
        ]
        lb_report = {}
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1)
            page = ctx.new_page()
            errs = []
            attach(page, errs)
            for name, query, exp_id, exp_note in LOOKBOOK_CASES:
                errs.clear()
                page.goto(BASE + "/" + query, wait_until="load")
                page.wait_for_timeout(300)
                page.wait_for_function("() => { const i = document.querySelector('#result img.lookbook-img'); return i && i.complete && i.naturalWidth > 0; }", timeout=6000)
                lb = (result_probe(page) or {}).get("lookbook") or {}
                lb["ok"] = bool(
                    lb.get("id") == exp_id and lb.get("natural") == [800, 1000] and lb.get("ratio") == 0.8
                    and lb.get("notice", "").strip() == "스타일 참고용 AI 생성 이미지 · 실제 판매 상품과 다를 수 있음"
                    and lb.get("fitNote") == exp_note and not errs
                )
                lb["errors"] = list(errs)
                lb_report["%s | %s" % (vp_name, name)] = lb
            ctx.close()
        report["lookbook"] = {
            "cases": lb_report,
            "files": sorted(os.listdir(os.path.join(ROOT, "assets", "lookbook"))) if os.path.isdir(os.path.join(ROOT, "assets", "lookbook")) else [],
            "all_ok": all(v["ok"] for v in lb_report.values()),
        }

        # ── 5) 스크린샷 ──
        # 5-1. 요구 산출물: 모바일 홈
        ctx = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(900)
        page.screenshot(path=os.path.join(DL, "yojeum_fashion_home_mob_1225.png"))
        page.screenshot(path=os.path.join(SHOTS, "home_mob_full.png"), full_page=True)
        ctx.close()

        # 5-1b. AI 룩북 쇼케이스 산출물: 데스크톱 (남성 30대 178/74 미니멀 겨울) / 모바일 (여성 20대 162/50 데일리 겨울)
        ctx = browser.new_context(viewport={"width": 1440, "height": 1000}, device_scale_factor=1)
        page = ctx.new_page()
        page.goto(BASE + "/?g=m&a=30&h=178&w=74&st=minimal&s=winter&f=regular&b=basic", wait_until="load")
        page.wait_for_function("() => { const i = document.querySelector('#result img.lookbook-img'); return i && i.complete && i.naturalWidth > 0; }")
        page.wait_for_timeout(900)
        page.evaluate("() => { const r = document.getElementById('result'); window.scrollTo(0, r.getBoundingClientRect().top + window.scrollY - 80); }")
        page.wait_for_timeout(700)
        page.screenshot(path=os.path.join(DL, "yozmlook_lookbook_desk_1225.png"))
        ctx.close()
        ctx = browser.new_context(viewport={"width": 390, "height": 1000}, device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        page.goto(BASE + "/?g=f&a=20&h=162&w=50&st=daily&s=winter&f=regular&b=basic", wait_until="load")
        page.wait_for_function("() => { const i = document.querySelector('#result img.lookbook-img'); return i && i.complete && i.naturalWidth > 0; }")
        page.wait_for_timeout(900)
        page.evaluate("() => { const l = document.querySelector('.lookbook-block'); window.scrollTo(0, l.getBoundingClientRect().top + window.scrollY - 64); }")
        page.wait_for_timeout(700)
        page.screenshot(path=os.path.join(DL, "yozmlook_lookbook_mob_1225.png"))
        ctx.close()

        # 5-2. 요구 산출물: 데스크톱 결과 (남성 30대 178/74 미니멀 겨울)
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        page.goto(BASE + "/?g=m&a=30&h=178&w=74&st=minimal&s=winter&f=regular&b=basic", wait_until="load")
        page.wait_for_timeout(900)
        page.evaluate("() => { const r = document.getElementById('result'); window.scrollTo(0, r.getBoundingClientRect().top + window.scrollY - 60); }")
        page.wait_for_timeout(900)
        page.screenshot(path=os.path.join(DL, "yojeum_fashion_result_desk_1225.png"))
        # QA용 추가 컷
        page.screenshot(path=os.path.join(SHOTS, "home_desk_full.png"), full_page=True)
        page.evaluate("window.scrollTo(0, 0)")
        page.wait_for_timeout(300)
        page.screenshot(path=os.path.join(SHOTS, "home_desk_top.png"))
        page.evaluate("() => { const l = document.querySelector('.look-card'); window.scrollTo(0, l.getBoundingClientRect().top + window.scrollY - 70); }")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SHOTS, "result_desk_look.png"))
        page.evaluate("() => { const l = document.querySelector('.picks-block'); window.scrollTo(0, l.getBoundingClientRect().top + window.scrollY - 70); }")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SHOTS, "result_desk_picks.png"))
        page.evaluate("() => { const l = document.querySelector('.highend-card'); window.scrollTo(0, l.getBoundingClientRect().top + window.scrollY - 90); }")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SHOTS, "result_desk_highend.png"))
        ctx.close()

        # 모바일 결과 QA
        ctx = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True)
        page = ctx.new_page()
        page.goto(BASE + "/?g=f&a=20&h=162&w=50&st=daily&s=winter&f=regular&b=upgrade", wait_until="load")
        page.wait_for_timeout(900)
        page.evaluate("() => { const r = document.getElementById('result'); window.scrollTo(0, r.getBoundingClientRect().top + window.scrollY - 60); }")
        page.wait_for_timeout(800)
        page.screenshot(path=os.path.join(SHOTS, "result_mob_top.png"))
        page.evaluate("() => { const l = document.querySelector('.look-card'); window.scrollTo(0, l.getBoundingClientRect().top + window.scrollY - 60); }")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SHOTS, "result_mob_look.png"))
        page.evaluate("() => { const l = document.querySelector('.picks-block'); window.scrollTo(0, l.getBoundingClientRect().top + window.scrollY - 60); }")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SHOTS, "result_mob_picks.png"))
        ctx.close()

        # 다크모드 데스크톱 + 서브페이지
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], color_scheme="dark")
        page = ctx.new_page()
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(700)
        report["dark_theme_attr"] = page.evaluate("document.documentElement.getAttribute('data-theme')")
        page.screenshot(path=os.path.join(SHOTS, "home_dark_top.png"))
        page.goto(BASE + "/size-guide/", wait_until="load")
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SHOTS, "size_guide_desk.png"))
        ctx.close()

        browser.close()

    # ── 6) 정적 검사 ──
    static = {"inline_style_attrs": [], "inline_event_attrs": [], "inline_script_tags": [], "external_static_refs": [], "forbidden_words": [], "files": 0}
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
                if not u.startswith("https://yozmlook.pages.dev"):
                    static["external_static_refs"].append((rel, u))
        low = txt.lower()
        for w in forbidden:
            if w.lower() in low:
                static["forbidden_words"].append((rel, w))
    report["static"] = static

    out_path = os.path.join(ROOT, "_verify_report.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    # ── 요약 출력 ──
    print("=== PAGES ===")
    bad_pages = 0
    for k, v in report["pages"].items():
        ok = v["status"] == 200 and v["overflow_px"] <= 0 and not v["errors"]
        if not ok:
            bad_pages += 1
        print(("OK  " if ok else "FAIL"), k, "status=", v["status"], "ov=", v["overflow_px"], "err=", v["errors"][:2])
    print("=== COMBOS ===")
    bad_combos = 0
    for k, v in report["combos"].items():
        ok = (not v.get("hidden")) and v.get("sizeBigs") and len(v["sizeBigs"]) == 4 and v.get("looks") == 3 \
            and v.get("cardsPerLook") == [6, 6, 6] and v.get("highend", 0) >= 2 and v.get("badLinks") == 0 \
            and v.get("affMatches") == 0 and v.get("externalImgs") == 0 and v.get("overflow", 0) <= 0 and not v.get("errors")
        if not ok:
            bad_combos += 1
        print(("OK  " if ok else "FAIL"), k)
        print("     h2:", v.get("h2"), "| sizes:", v.get("sizeBigs"), "| badge:", v.get("fitBadge"), "| totals:", v.get("lookTotals"))
        print("     looks:", v.get("lookNames"), "| picks:", v.get("pickCats"), "| highend:", v.get("highend"), "| buys:", v.get("buyCount"), "| hosts:", v.get("linkHosts"), "| bad:", v.get("badLinks"), "| aff:", v.get("affMatches"), "| extImg:", v.get("externalImgs"), "| ov:", v.get("overflow"))
        if v.get("errors"):
            print("     errors:", v["errors"][:3])
    print("=== INTERACTION ===")
    for k, v in report["interaction"].items():
        if k in ("after_submit_probe",):
            print(k, "hidden=", v.get("hidden"), "h2=", v.get("h2"), "sizes=", v.get("sizeBigs"), "looks=", v.get("looks"), "picks=", len(v.get("pickCats") or []), "highend=", v.get("highend"), "bad=", v.get("badLinks"))
        else:
            print(k, "=", v)
    print("=== SUPPORT ===")
    s = report["support"]
    print({k: (len(v) if isinstance(v, list) else v) for k, v in s.items() if k not in ("samples",)})
    print("samples:", s.get("samples"))
    print("=== IMAGE SLOT ===")
    print(report.get("image_slot"))
    print("=== LOOKBOOK ===")
    lb = report.get("lookbook") or {}
    for k, v in (lb.get("cases") or {}).items():
        print(("OK  " if v.get("ok") else "FAIL"), k, "| id:", v.get("id"), "| natural:", v.get("natural"), "| ratio:", v.get("ratio"), "| fitNote:", v.get("fitNote"), "| badge:", v.get("badge"), "| err:", (v.get("errors") or [])[:2])
    print("files:", lb.get("files"), "| all_ok:", lb.get("all_ok"))
    print("=== STATIC ===")
    print({k: (v if not isinstance(v, list) else v[:8]) for k, v in static.items()})
    print("bad_pages=", bad_pages, "bad_combos=", bad_combos, "lookbook_ok=", bool(lb.get("all_ok")))


if __name__ == "__main__":
    main()
