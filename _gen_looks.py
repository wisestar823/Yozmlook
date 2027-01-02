#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요즘룩 v35 — 정적 룩 상세 페이지 /look/<id>/index.html 생성기 (620룩) + sitemap.xml 갱신

- 620룩 각각에 크롤 가능한 고유 정적 URL(/look/<id>/)을 부여한다.
- 크림/차콜 매거진 톤 정적 HTML: 고유 title(35~55자) · description(120~150자) · canonical
  · og/twitter · CreativeWork/ImageObject/WebPage/BreadcrumbList JSON-LD(허위 가격 0) · 사진 alt
  · 코디 아이템/상황 설명 · '쿠팡 비슷한 옷 찾기'(쿠팡 파트너스 AF8094267 · sponsored)
  · 관련 같은 연령대·컨셉 룩 4개 내부 링크 · 홈/컬렉션 돌아가기
  · <script src="/assets/ga4.js" defer></script> 1회 + 방문 카운터(footer-count)
  · 인라인 스크립트/스타일 0 (CSP style-src 'self' / script-src 'self' 준수)
- sitemap.xml: 기존 34 URL 유지 + /look/<id>/ 620개 추가 (총 654 URL)
- 실행: python3 _gen_looks.py          (생성 + sitemap 갱신 + 자체 검사)
        python3 _gen_looks.py --check  (파일을 고치지 않고 검사만)
"""
import html
import io
import json
import os
import re
import sys
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://yozmlook.com"
V = "28"
COUPANG_PARTNER_TAG = "AF8094267"
COUPANG_SHORT = "https://link.coupang.com/a/jQO8GZUb6W"
COUPANG_DISC = "이 사이트는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
SEARCH_NOTICE = "AI 코디 이미지 기준 비슷한 스타일 검색 결과로 연결됩니다."
LOOKBOOK_NOTICE = "AI 스타일 참고 이미지 · 실제 판매 상품과 색상·디테일이 다를 수 있습니다."
DESC_TAIL = "추천 사이즈와 비슷한 스타일 쿠팡 검색 링크를 확인하세요."
LASTMOD = "2027-01-02"
FORBIDDEN = ["더존", "현규", "임현규", "wisestar", "dujon", "picsum", "unsplash", "musin" + "sa", "무" + "신사"]
REMOVED_STORE_RE = re.compile(r"(?<![0-9])" + "29" + r"cm", re.I)

CORE = ["outer", "top", "bottom", "shoes"]
CORE_LABELS = {"outer": "아우터", "top": "상의", "bottom": "하의", "shoes": "신발"}
OPT_LABELS = {"accessory": "악세서리", "sunglasses": "안경/선글라스", "bag": "가방", "perfume": "향수", "belt": "벨트"}

COLLECTION_NAMES = {
    "20s-women-winter-date": "20대 여자 겨울 데이트룩",
    "30s-men-office": "30대 남자 출근 코디",
    "20s-men-daily": "20대 남자 데일리 캐주얼",
    "30s-women-business": "30대 여자 오피스룩·하객룩",
    "10s-student-winter": "10대 중·고등학생 겨울 사복",
    "40s-modern-daily": "40대 모던·미니멀 데일리",
}
COLLECTION_ORDER = list(COLLECTION_NAMES.keys())

CONCEPT_KR = {"daily": "데일리", "minimal": "미니멀", "business": "비즈니스", "classic": "클래식", "gf": "여친룩", "bf": "남친룩"}


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def clean(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def concepts_of(l):
    if l.get("concept") in CONCEPT_KR:
        return l["concept"]
    hay = l["id"] + " " + l["title"]
    for c, pat in (("daily", r"daily|데일리|casual"), ("minimal", r"minimal|미니멀"), ("business", r"business|비즈니스"),
                   ("classic", r"classic|클래식"), ("gf", r"gf[_\-]|여친룩"), ("bf", r"bf[_\-]|남친룩")):
        if re.search(pat, hay, re.I):
            return c
    return "daily"


def age_word(l):
    return {"키즈": "키즈", "10대": "10대", "20대": "20대", "30대": "30대", "40대": "40대", "40대+": "40대"}.get(l["age_group"], l["age_group"])


def gender_word(l):
    if l["age_group"] == "키즈":
        return "여아" if l["gender"] == "f" else "남아"
    if l["age_group"] == "10대":
        return "여학생" if l["gender"] == "f" else "남학생"
    return "여성" if l["gender"] == "f" else "남성"


def concept_word(l):
    c = concepts_of(l)
    ag = l["age_group"]
    if ag == "10대" and c in ("gf", "bf"):
        return "주말 나들이룩"
    if c == "business":
        return "출근룩" if ag not in ("키즈", "10대") else "비즈니스룩"
    return {"daily": "데일리룩", "minimal": "미니멀룩", "classic": "클래식룩", "gf": "여친룩", "bf": "남친룩"}[c]


def concept_label(l):
    c = concepts_of(l)
    if l["age_group"] == "10대" and c in ("gf", "bf"):
        return "주말 나들이"
    return CONCEPT_KR[c]


def item_name(l, k):
    return clean((l["items"].get(k) or {}).get("search_desc") or "")


def coupang_search_url(q):
    e = quote(str(q), safe="-_.!~*'()")
    return ("https://www.coupang.com/np/search?q=" + e +
            "&src=1139000&spec=10799999&addtag=200&ctag=" + e +
            "&lptag=" + COUPANG_PARTNER_TAG + "&pageType=SEARCH&pageValue=" + e + "&redirect=landing")


def build_title(l, used):
    base = "%s %s 겨울 %s" % (age_word(l), gender_word(l), concept_word(l))
    outer, top, bottom, shoes = item_name(l, "outer"), item_name(l, "top"), item_name(l, "bottom"), item_name(l, "shoes")
    cands = []
    for kp in ("%s·%s" % (outer, bottom), "%s·%s" % (outer, top), outer, "%s·%s" % (bottom, top),
               "%s·%s·%s" % (outer, bottom, shoes), "%s·%s" % (top, bottom), top):
        if kp:
            cands.append("%s %s 코디 | 요즘룩" % (base, kp))
    loc = (l.get("location") or "").split()[0] if l.get("location") else ""
    if loc and outer:
        cands.append("%s %s %s 코디 | 요즘룩" % (base, loc, outer))
    ok = [t for t in cands if 35 <= len(t) <= 55]
    pick = None
    for t in ok:
        if t not in used:
            pick = t
            break
    if pick is None:
        for t in ok:  # 같은 조합이 이미 있어도 제목은 고유해야 함 → 나머지 아이템으로 구분
            for extra in (top, shoes, loc):
                if not extra:
                    continue
                alt = t[:-len(" | 요즘룩")].rstrip()
                alt = alt[:-len(" 코디")] if alt.endswith(" 코디") else alt
                cand = ("%s %s 코디 | 요즘룩" % (alt, extra))
                cand = re.sub(r"\s+", " ", cand)
                if 35 <= len(cand) <= 55 and cand not in used:
                    pick = cand
                    break
            if pick:
                break
    if pick is None:
        raise AssertionError("title fail: " + l["id"])
    return pick


def build_desc(l, used):
    ag, gw, cw = age_word(l), gender_word(l), concept_word(l)
    head = "%s %s 겨울 %s." % (ag, gw, cw)
    its = [x for x in (item_name(l, "outer"), item_name(l, "top"), item_name(l, "bottom"), item_name(l, "shoes")) if x]
    loc = clean(l.get("location") or "")
    mids = []
    if loc:
        mids.append("%s에서 연출한 %s." % (loc, cw))
    mids.append("컬러는 %s 조합." % clean(l.get("subtitle") or ""))
    mids.append("AI 스타일 참고 이미지 기준 아이템 구성입니다.")
    mids.append(clean(l.get("style_note") or ""))
    mids.append("모델 " + clean(l.get("model_spec") or "").replace("모델 기준 ", "") + ".")
    pick = None
    for drop in range(0, 3):
        use = its[:len(its) - drop] if drop else its
        if not use:
            continue
        base = clean(head + " " + " · ".join(use) + " 조합.")
        if len(clean(base + " " + DESC_TAIL)) > 150:
            continue
        s = base
        for m in mids:
            if len(s) >= 128 or not m:
                break
            cand = clean(s + " " + m)
            if len(clean(cand + " " + DESC_TAIL)) <= 150:
                s = cand
        cand = clean(s + " " + DESC_TAIL)
        if 120 <= len(cand) <= 150 and cand not in used:
            pick = cand
            break
    if pick is None:
        base = clean(head + " " + " · ".join(its) + " 조합.")
        s = base
        for w in clean(l.get("style_note") or "").split():
            if len(clean(s + " " + w + " " + DESC_TAIL)) > 150:
                break
            s = clean(s + " " + w)
        cand = clean(s + " " + DESC_TAIL)
        if 120 <= len(cand) <= 150 and cand not in used:
            pick = cand
    if pick is None:
        raise AssertionError("desc fail: " + l["id"])
    return pick


def load_collection_member():
    """컬렉션 페이지(/collections/<slug>/)에 실제로 실린 룩 id → slug 매핑."""
    member = {}
    for slug in COLLECTION_ORDER:
        p = os.path.join(ROOT, "collections", slug, "index.html")
        if not os.path.exists(p):
            continue
        h = open(p, encoding="utf-8").read()
        for lid in re.findall(r'<article class="look-card" data-id="([^"]+)">', h):
            member.setdefault(lid, slug)
    return member


def build_related(looks, concept_by_id):
    by_tight, by_age, by_concept = {}, {}, {}
    for i, l in enumerate(looks):
        c = concept_by_id[l["id"]]
        by_tight.setdefault((l["gender"], l["age_group"], c), []).append(l["id"])
        by_age.setdefault((l["gender"], l["age_group"]), []).append(l["id"])
        by_concept.setdefault((l["gender"], c), []).append(l["id"])

    rel = {}
    for i, l in enumerate(looks):
        c = concept_by_id[l["id"]]
        lid = l["id"]
        out = []

        def add(x):
            if x and x != lid and x not in out:
                out.append(x)

        tight = by_tight[(l["gender"], l["age_group"], c)]
        p = tight.index(lid)
        add(tight[(p + 1) % len(tight)])
        add(tight[(p + 2) % len(tight)])
        add(tight[(p - 1) % len(tight)])
        pool = by_age[(l["gender"], l["age_group"])]
        p = pool.index(lid)
        for step in range(1, len(pool)):
            if len(out) >= 3:
                break
            add(pool[(p + step) % len(pool)])
        cc = by_concept[(l["gender"], c)]
        p = cc.index(lid)
        for step in range(1, len(cc)):
            if len(out) >= 4:
                break
            add(cc[(p + step) % len(cc)])
        for step in range(1, len(looks)):
            if len(out) >= 4:
                break
            add(looks[(i + step) % len(looks)]["id"])
        rel[lid] = out[:4]
    return rel


def header_html(active=""):
    def cur(key):
        return ' aria-current="page"' if active == key else ""
    return f'''<a class="skip-link" href="#main">본문으로 건너뛰기</a>

<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="요즘룩 홈">
      <span class="brand-word">YOZM LOOK</span>
      <span class="brand-ko">요즘룩</span>
    </a>
    <nav class="site-nav" aria-label="주요 메뉴">
      <a href="/#lookbook">LOOK</a>
      <a href="/size-guide/"{cur("size-guide")}>SIZE</a>
      <a href="/gift/"{cur("gift")}>GIFT</a>
      <a href="/about/"{cur("about")}>INFO</a>
    </nav>
    <a class="size-pill" href="/#info">내 사이즈</a>
  </div>
</header>'''


def footer_html():
    others = "\n".join(f'      <a href="/collections/{s}/">{esc(n)}</a>' for s, n in COLLECTION_NAMES.items())
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <a class="brand" href="/" aria-label="요즘룩 홈"><span class="brand-word">YOZM LOOK</span><span class="brand-ko">요즘룩</span></a>
        <p>실착 룩북으로 요즘 코디를 먼저 보고, 선택하면 내 사이즈와 이미지 속 아이템 구성·비슷한 스타일 검색 링크를 보여 주는 독립 패션 가이드입니다. 각 브랜드의 공식 앱이 아닙니다.</p>
      </div>
      <nav class="footer-nav" aria-label="바닥 메뉴">
        <a href="/">룩북</a>
        <a href="/collections/">추천 컬렉션</a>
        <a href="/gift/">선물 추천</a>
        <a href="/size-guide/">사이즈 가이드</a>
        <a href="/about/">소개</a>
        <a href="/inquiry/">비공개 문의</a>
        <a href="/privacy/">개인정보 처리방침</a>
        <a href="/terms/">이용약관</a>
      </nav>
    </div>
    <nav class="footer-nav footer-collections" aria-label="추천 코디 컬렉션">
      <span class="footer-collections-label">추천 컬렉션</span>
{others}
    </nav>
    <p class="footer-note" id="affiliate-notice-foot">{COUPANG_DISC}</p>
    <p class="footer-note">브랜드명·상표는 각 소유자의 자산이며, 브랜드 공식 사진·로고는 사용하지 않습니다. 비주얼은 스타일 참고용 AI 생성 룩북 이미지(실제 판매 상품 아님)로 구성됩니다. 룩북 입력값은 서버로 전송되지 않고 브라우저에만 저장되며, 비공개 문의게시판에 작성한 글만 서버에 저장됩니다.</p>
    <p class="footer-copy">© 2026 요즘룩 (YOZM LOOK). All rights reserved.</p>
    <p class="footer-count" id="site-counter" data-site="yozmlook"></p>
  </div>
</footer>'''


AGE_AUDIENCE = {"키즈": (4, 10), "10대": (14, 17), "20대": (20, 29), "30대": (30, 39), "40대": (40, 49), "40대+": (40, 59)}


def palette_html(l):
    out = []
    for p in (l.get("palette") or []):
        hexv = str(p[0]) if re.match(r"^#[0-9a-fA-F]{3,8}$", str(p[0])) else "#cccccc"
        out.append('<li><svg class="swatch-dot" viewBox="0 0 20 20" width="16" height="16" aria-hidden="true" focusable="false">'
                   '<circle cx="10" cy="10" r="8.5" fill="%s" stroke="#000000" stroke-opacity="0.14" stroke-width="1"></circle></svg>'
                   '<span>%s</span></li>' % (hexv, esc(p[1])))
    return '<ul class="ld-palette" aria-label="컬러 팔레트">' + "".join(out) + "</ul>" if out else ""


def related_card_html(rl, V):
    img = rl["image"] + ("?v=" + V if "?" not in rl["image"] else "")
    alt = rl["title"] + " — " + (rl.get("subtitle") or "") + " (AI 스타일 참고 이미지)"
    return ('<article class="look-card"><a class="look-btn" href="/look/%s/" aria-label="%s">'
            '<div class="look-media"><img class="look-img" src="%s" width="800" height="1000" alt="%s" loading="lazy" decoding="async">'
            '<span class="look-tag">AI 참고 이미지</span></div>'
            '<div class="look-cap"><h3 class="look-title">%s</h3><p class="look-sub">%s</p></div>'
            '</a></article>') % (
        esc(rl["id"]), esc(rl["title"] + " 룩 상세 보기"), esc(img), esc(alt), esc(rl["title"]), esc(rl.get("subtitle") or ""))


def build_page(l, meta, by_id, V):
    lid = l["id"]
    canonical = "%s/look/%s/" % (SITE, lid)
    title = meta["title"]
    desc = meta["desc"]
    short_title = title[:-len(" | 요즘룩")] if title.endswith(" | 요즘룩") else title
    img_abs = SITE + l["image"]
    img_src = l["image"] + ("?v=" + V if "?" not in l["image"] else "")
    alt = "%s — %s (AI 스타일 참고 이미지)" % (l["title"], l.get("subtitle") or "")
    loc = clean(l.get("location") or "")
    slug = meta["collection"]
    coll_name = COLLECTION_NAMES.get(slug) if slug else None
    crumb2_name = coll_name if coll_name else "추천 컬렉션"
    crumb2_url = ("%s/collections/%s/" % (SITE, slug)) if slug else (SITE + "/collections/")
    # 컬렉션에 속하지 않은 룩은 상위 "추천 컬렉션"과 같은 링크가 한 번 더 찍혀 중복되므로 중간 단계를 생략
    crumb2_path = esc(crumb2_url.replace(SITE, ""))
    crumb_coll_html = ('<a href="%s">%s</a><span aria-hidden="true">›</span>' % (crumb2_path, esc(crumb2_name))) if slug else ""

    # JSON-LD ── 허위 가격 0 · 코디 가이드 CreativeWork + ImageObject + WebPage + BreadcrumbList
    # (가격·리뷰가 없는 룩북은 Product가 아니라 CreativeWork — Product는 offers/review/aggregateRating 필수, 2027-01-02 GSC 제품 스니펫 오류 수정)
    amin, amax = AGE_AUDIENCE.get(l["age_group"], (20, 39))
    tags = l.get("tags") or []
    kw = list(dict.fromkeys(tags + [
        "%s %s 코디" % (age_word(l), gender_word(l)), "겨울 %s" % concept_word(l),
        "%s %s %s" % (age_word(l), gender_word(l), concept_word(l)), "요즘룩", "YOZM LOOK"]))
    keywords = ", ".join(kw[:22])
    guide_topic = "패션 코디 · %s %s %s" % (age_word(l), gender_word(l), concept_word(l))
    bc_items = [
        {"@type": "ListItem", "position": 1, "name": "요즘룩", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": crumb2_name, "item": crumb2_url},
        {"@type": "ListItem", "position": 3, "name": short_title, "item": canonical},
    ]
    graph = [
        {"@type": "WebPage", "@id": canonical + "#webpage", "url": canonical, "name": title, "description": desc,
         "inLanguage": "ko", "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": "요즘룩 (YOZM LOOK)"},
         "primaryImageOfPage": {"@id": canonical + "#image"},
         "breadcrumb": {"@id": canonical + "#breadcrumb"},
         "mainEntity": {"@id": canonical + "#look"}},
        {"@type": "ImageObject", "@id": canonical + "#image", "url": img_abs, "contentUrl": img_abs,
         "width": 800, "height": 1000, "caption": "%s (AI 스타일 참고 이미지)" % l["title"]},
        {"@type": "CreativeWork", "@id": canonical + "#look", "name": short_title, "description": desc,
         "image": {"@id": canonical + "#image"}, "url": canonical, "inLanguage": "ko",
         "genre": "패션 코디 가이드",
         "about": {"@type": "Thing", "name": guide_topic},
         "keywords": keywords,
         "audience": {"@type": "PeopleAudience", "suggestedGender": "female" if l["gender"] == "f" else "male",
                      "suggestedMinAge": amin, "suggestedMaxAge": amax}},
        {"@type": "BreadcrumbList", "@id": canonical + "#breadcrumb", "itemListElement": bc_items},
    ]
    jsonld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("</", "<\\/")

    # 아이템 구성 (기본 4종 + 쿠팡 비슷한 옷 찾기 버튼)
    item_rows = []
    for k in CORE:
        it = l["items"].get(k) or {}
        name = clean(it.get("search_desc") or "")
        q = it.get("search_query") or it.get("exact_search_query") or ""
        if not name:
            continue
        if q:
            url = coupang_search_url(q)
            btn = ('<a class="buy buy-primary buy-coupang" href="%s" target="_blank" rel="sponsored noopener noreferrer" '
                   'aria-label="%s — 쿠팡 비슷한 옷 찾기 (새 탭)">쿠팡 비슷한 옷 찾기<span class="buy-arrow" aria-hidden="true">↗</span></a>') % (
                esc(url), esc(name))
        else:
            btn = ""
        item_rows.append('<li class="ld-item" data-slot="%s"><span class="ld-slot">%s</span>'
                         '<p class="ld-item-name">%s</p>%s</li>' % (esc(k), esc(CORE_LABELS[k]), esc(name), btn))
    opt_names = []
    for k in ("accessory", "sunglasses", "bag", "perfume", "belt"):
        nm = item_name(l, k)
        if nm:
            opt_names.append("%s(%s)" % (OPT_LABELS[k], nm))
    extra_line = ('<p class="ld-extra">함께 매치한 아이템: %s — AI 코디 이미지 기준 아이템명입니다.</p>' % esc(" · ".join(opt_names))) if opt_names else ""

    # 핏 노트
    fit = l.get("fit_notes") or {}
    fit_html = ""
    if fit.get("pros") or fit.get("cons"):
        li = ""
        if fit.get("pros"):
            li += '<li class="fit-pro"><span class="fit-k">장점</span><p>%s</p></li>' % esc(clean(fit["pros"]))
        if fit.get("cons"):
            li += '<li class="fit-con"><span class="fit-k">주의점</span><p>%s</p></li>' % esc(clean(fit["cons"]))
        fit_html = ('<section class="ld-section" aria-labelledby="ld-fit-h">'
                    '<div class="ld-sec-head"><h2 id="ld-fit-h">에디터 핏·체형 노트</h2><span class="ld-sec-meta">가짜 후기 없음 · 편집부 스타일링 조언</span></div>'
                    '<ul class="ld-fit">%s</ul></section>') % li

    tags_html = ('<section class="ld-section" aria-labelledby="ld-tags-h">'
                 '<div class="ld-sec-head"><h2 id="ld-tags-h">스타일 태그</h2></div>'
                 '<ul class="ld-tags">%s</ul></section>') % "".join("<li>%s</li>" % esc(t) for t in tags)

    rel_html = "\n".join(related_card_html(by_id[r], V) for r in meta["related"])
    rel_names = ", ".join(by_id[r]["title"] for r in meta["related"])

    model_txt = clean(l.get("model_spec") or "").replace("모델 기준 ", "")
    age_txt = l["age_group"] + ((" · " + l["age"]) if l.get("age") else "")
    meta_rows = [("모델 기준", model_txt), ("연령", age_txt), ("컨셉", concept_label(l))]
    if loc:
        meta_rows.append(("배경", loc))
    meta_html = "".join("<div><dt>%s</dt><dd>%s</dd></div>" % (esc(k), esc(v)) for k, v in meta_rows if v)


    body = f'''<section class="affiliate-bar" id="affiliate-bar" aria-label="쿠팡 파트너스 수수료 안내">
    <div class="wrap affiliate-bar-inner">
      <p class="affiliate-bar-text" id="affiliate-disclosure-top">{COUPANG_DISC}</p>
      <a class="affiliate-bar-link" id="coupang-review-link" href="{COUPANG_SHORT}" target="_blank" rel="noopener noreferrer sponsored" aria-label="쿠팡 겨울 코트 특가 보기 — 쿠팡 파트너스 공식 간편링크 (새 탭)">쿠팡 겨울 코트 특가 보기 <span aria-hidden="true">→</span></a>
    </div>
  </section>
  <div class="ld-cream">
    <nav class="wrap ld-crumb" aria-label="현재 위치">
      <a href="/">요즘룩 홈</a><span aria-hidden="true">›</span><a href="/collections/">추천 컬렉션</a><span aria-hidden="true">›</span>{crumb_coll_html}<span class="ld-crumb-cur" aria-current="page">{esc(short_title)}</span>
    </nav>
    <article class="wrap ld-article">
      <header class="ld-head">
        <p class="ld-kicker">LOOK · {esc(age_word(l))} {esc(gender_word(l))} · {esc(concept_label(l))}</p>
        <h1 class="ld-title">{esc(l["title"])}</h1>
        <p class="ld-sub">{esc(l.get("subtitle") or "")}</p>
      </header>
      <div class="ld-grid">
        <figure class="ld-media">
          <img class="ld-img" src="{esc(img_src)}" width="800" height="1000" alt="{esc(alt)}" decoding="async">
          <figcaption class="ld-cap">{esc(LOOKBOOK_NOTICE)}</figcaption>
        </figure>
        <div class="ld-side">
          {palette_html(l)}
          <p class="ld-note">{esc(clean(l.get("style_note") or ""))}</p>
          <dl class="ld-meta">
            {meta_html}
          </dl>
          <div class="ld-actions">
            <a class="btn-primary" href="/#lookbook">요즘룩 룩북 전체 보기 <span aria-hidden="true">→</span></a>
            <a class="btn-ghost" href="{esc(crumb2_url.replace(SITE, ""))}">{esc(crumb2_name)}</a>
            <a class="btn-ghost" href="/size-guide/">사이즈 가이드</a>
          </div>
        </div>
      </div>
      <section class="ld-section" aria-labelledby="ld-items-h">
        <div class="ld-sec-head"><h2 id="ld-items-h">추천 아이템 구성</h2><span class="ld-sec-meta">기본 {len(item_rows)}종 · AI 이미지 기준 아이템명</span></div>
        <p class="affiliate-inline" role="note">{COUPANG_DISC}</p>
        <p class="search-notice" role="note">{SEARCH_NOTICE}</p>
        <ul class="ld-items">
          {"".join(item_rows)}
        </ul>
        {extra_line}
      </section>
      {fit_html}
      {tags_html}
      <section class="ld-section ld-related" aria-labelledby="ld-rel-h">
        <div class="ld-sec-head"><h2 id="ld-rel-h">비슷한 연령대·컨셉 룩</h2><span class="ld-sec-meta">{esc(age_word(l))} {esc(gender_word(l))} · {esc(concept_label(l))} 추천</span></div>
        <div class="ld-rel-grid">
{rel_html}
        </div>
      </section>
      <nav class="ld-back" aria-label="돌아가기">
        <a href="/">요즘룩 홈</a>
        <a href="/collections/">추천 컬렉션 전체</a>
        <a href="{esc(crumb2_url.replace(SITE, ""))}">{esc(crumb2_name)}</a>
        <a href="/size-guide/">사이즈 가이드</a>
        <a href="/gift/">선물 추천</a>
      </nav>
    </article>
  </div>'''

    doc = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="keywords" content="{esc(keywords)}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="요즘룩 (YOZM LOOK)">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{esc(img_abs)}">
<meta property="og:image:width" content="800">
<meta property="og:image:height" content="1000">
<meta property="og:image:alt" content="{esc(alt)}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{esc(img_abs)}">
<meta name="twitter:image:alt" content="{esc(alt)}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg?v={V}" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v={V}">
<script src="/assets/counter.js?v={V}" defer></script>
<script src="/assets/ga4.js" defer></script>
<script type="application/ld+json">{jsonld}</script>
</head>
<body>
{header_html()}

<main id="main">
{body}
</main>

{footer_html()}
<div class="toast" id="toast" role="status" aria-live="polite"></div>
</body>
</html>
'''
    return doc


def build_sitemap_text(existing_txt, looks):
    entries = re.findall(
        r"<url>\s*<loc>(.*?)</loc>\s*<lastmod>(.*?)</lastmod>\s*<changefreq>(.*?)</changefreq>\s*<priority>(.*?)</priority>\s*</url>",
        existing_txt, re.S)
    keep = []
    seen = set()
    for loc, lastmod, freq, prio in entries:
        if "/look/" in loc or loc in seen:
            continue
        seen.add(loc)
        if loc == SITE + "/":
            lastmod = LASTMOD
        keep.append((loc, lastmod, freq, prio))
    out = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, freq, prio in keep:
        out += ["  <url>", "    <loc>%s</loc>" % loc, "    <lastmod>%s</lastmod>" % lastmod,
                "    <changefreq>%s</changefreq>" % freq, "    <priority>%s</priority>" % prio, "  </url>"]
    for l in looks:
        out += ["  <url>", "    <loc>%s/look/%s/</loc>" % (SITE, l["id"]), "    <lastmod>%s</lastmod>" % LASTMOD,
                "    <changefreq>weekly</changefreq>", "    <priority>0.6</priority>", "  </url>"]
    out.append("</urlset>")
    return "\n".join(out) + "\n", len(keep)


def main():
    check_only = "--check" in sys.argv
    with open(os.path.join(ROOT, "assets", "catalog_v3.json"), encoding="utf-8") as f:
        cat = json.load(f)
    looks = cat["looks"]
    by_id = {l["id"]: l for l in looks}
    assert len(looks) == 620 and len(by_id) == 620, "catalog looks != 620"

    concept_by_id = {l["id"]: concepts_of(l) for l in looks}
    used_t, used_d = set(), set()
    metas = {}
    for l in looks:
        t = build_title(l, used_t)
        used_t.add(t)
        d = build_desc(l, used_d)
        used_d.add(d)
        metas[l["id"]] = {"title": t, "desc": d}
    member = load_collection_member()
    related = build_related(looks, concept_by_id)
    for lid, m in metas.items():
        m["related"] = related[lid]
        m["collection"] = member.get(lid)

    if not check_only:
        look_root = os.path.join(ROOT, "look")
        os.makedirs(look_root, exist_ok=True)
        # 카탈로그에서 사라진 룩 폴더 정리
        for d in sorted(os.listdir(look_root)):
            dp = os.path.join(look_root, d)
            if os.path.isdir(dp) and d not in by_id:
                for fn in os.listdir(dp):
                    os.remove(os.path.join(dp, fn))
                os.rmdir(dp)
        for l in looks:
            d = os.path.join(look_root, l["id"])
            os.makedirs(d, exist_ok=True)
            doc = build_page(l, metas[l["id"]], by_id, V)
            with io.open(os.path.join(d, "index.html"), "w", encoding="utf-8") as f:
                f.write(doc)
        sm_path = os.path.join(ROOT, "sitemap.xml")
        sm_txt, kept = build_sitemap_text(open(sm_path, encoding="utf-8").read(), looks)
        with io.open(sm_path, "w", encoding="utf-8") as f:
            f.write(sm_txt)
        print("wrote look/<id>/index.html x %d (sitemap: %d existing + %d look = %d URLs)" % (
            len(looks), kept, len(looks), kept + len(looks)))

    # ── 자체 검사 ─────────────────────────────────────────────
    fails = []
    titles, descs, canons = {}, {}, {}
    ga4_tag = '<script src="/assets/ga4.js" defer></script>'
    for l in looks:
        lid = l["id"]
        p = os.path.join(ROOT, "look", lid, "index.html")
        if not os.path.exists(p):
            fails.append("missing " + lid)
            continue
        h = open(p, encoding="utf-8").read()
        m = metas[lid]
        t = re.search(r"<title>(.*?)</title>", h)
        d = re.search(r'<meta name="description" content="([^"]*)"', h)
        c = re.search(r'<link rel="canonical" href="([^"]*)"', h)
        if not t or not d or not c:
            fails.append("meta missing " + lid)
            continue
        tt, dd, cc = html.unescape(t.group(1)), html.unescape(d.group(1)), c.group(1)
        if not (35 <= len(tt) <= 55):
            fails.append("title len %d %s" % (len(tt), lid))
        if not (120 <= len(dd) <= 150):
            fails.append("desc len %d %s" % (len(dd), lid))
        if cc != "%s/look/%s/" % (SITE, lid):
            fails.append("canonical " + lid)
        if tt in titles:
            fails.append("dup title %s %s" % (lid, titles[tt]))
        if dd in descs:
            fails.append("dup desc %s %s" % (lid, descs[dd]))
        if cc in canons:
            fails.append("dup canonical " + lid)
        titles[tt], descs[dd], canons[cc] = lid, lid, lid
        if h.count(ga4_tag) != 1:
            fails.append("ga4 count %s %d" % (lid, h.count(ga4_tag)))
        if "/assets/counter.js?v=28" not in h or 'id="site-counter" data-site="yozmlook"' not in h:
            fails.append("counter " + lid)
        body = re.sub(r'<script type="application/ld\+json">.*?</script>', "", h, flags=re.S)
        if re.search(r"<script(?![^>]*\bsrc=)[^>]*>", body):
            fails.append("inline script " + lid)
        if " style=" in h or "<style" in h:
            fails.append("inline style " + lid)
        for w in FORBIDDEN:
            if w.lower() in h.lower():
                fails.append("forbidden %s %s" % (lid, w))
        if REMOVED_STORE_RE.search(h):
            fails.append("removed store " + lid)
        for u in re.findall(r'(?:src|href)="(https?://[^"]+)"', h):
            if not (u.startswith(SITE) or u == COUPANG_SHORT or
                    (u.startswith("https://www.coupang.com/np/search?") and "lptag=" + COUPANG_PARTNER_TAG in u)):
                fails.append("external ref %s %s" % (lid, u))
        if 'rel="sponsored noopener noreferrer"' not in h:
            fails.append("coupang rel " + lid)
        if len(re.findall(r'class="buy buy-primary buy-coupang"', h)) < 1:
            fails.append("coupang btn " + lid)
        if '"@type": "CreativeWork"' not in h or '"@type": "ImageObject"' not in h:
            fails.append("jsonld " + lid)
        if '"@type": "Product"' in h or '"aggregateRating"' in h or '"review"' in h:
            fails.append("product/rating jsonld " + lid)
        if re.search(r'"price"|"offers"', h):
            fails.append("price in jsonld " + lid)
        for rid in metas[lid]["related"]:
            if ('href="/look/%s/"' % rid) not in h:
                fails.append("related href %s %s" % (lid, rid))
        if len(metas[lid]["related"]) not in (3, 4):
            fails.append("related count " + lid)
        if ('og:image" content="%s%s"' % (SITE, l["image"])) not in h:
            fails.append("og:image " + lid)
        if h.count("<h1") != 1:
            fails.append("h1 count " + lid)
        if "/look/" in h and 'href="/look/' not in h:
            fails.append("look link " + lid)

    sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    if len(locs) != 654:
        fails.append("sitemap count %d" % len(locs))
    for l in looks:
        if ("%s/look/%s/" % (SITE, l["id"])) not in locs:
            fails.append("sitemap missing " + l["id"])
            break
    if len(set(locs)) != len(locs):
        fails.append("sitemap dup")
    for must in (SITE + "/", SITE + "/collections/", SITE + "/gift/", SITE + "/size-guide/", SITE + "/about/",
                 SITE + "/inquiry/", SITE + "/privacy/", SITE + "/terms/"):
        if must not in locs:
            fails.append("sitemap lost " + must)
    idx = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    dm = re.search(r'<meta name="description" content="([^"]*)"', idx)
    if not dm or not (120 <= len(html.unescape(dm.group(1))) <= 150):
        fails.append("home description len %s" % (len(html.unescape(dm.group(1))) if dm else "none"))
    print("look pages: %d | titles unique %d (len %d~%d) | descs unique %d (len %d~%d) | sitemap %d URLs" % (
        len(titles), len(set(titles.values())), min(map(len, titles)) if titles else 0, max(map(len, titles)) if titles else 0,
        len(set(descs.values())), min(map(len, descs)) if descs else 0, max(map(len, descs)) if descs else 0, len(locs)))
    print("FAILURES:", len(fails))
    for x in fails[:40]:
        print(" -", x)
    if fails:
        sys.exit(1)


if __name__ == "__main__":
    main()
