#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요즘룩 v23 — 검색(SEO) 롱테일 정적 모음 페이지 6종 생성 (/collections/<slug>/index.html)

- v22 기준 유지: 가짜 가격·브랜드 0건 (카드에는 룩 제목·컬러·태그만) · 상단 쿠팡 파트너스 대가성 문구·간편링크 유지
- canonical · meta · og · JSON-LD(CollectionPage + ItemList + BreadcrumbList) · 실제 해당 룩 카드 12~24장 + 메인 링크
- 실행: python3 _gen_collections.py
"""
import html
import io
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://yozmlook.com"
V = "28"
COUPANG_SHORT = "https://link.coupang.com/a/jQO8GZUb6W"
COUPANG_DISC = "이 사이트는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."

with open(os.path.join(ROOT, "assets", "catalog_v3.json"), encoding="utf-8") as f:
    CAT = json.load(f)
LOOKS = CAT["looks"]
BY_ID = {l["id"]: l for l in LOOKS}

AGE_KEY = {"키즈": "kids", "키즈(10대 이하)": "kids", "10대": "10", "20대": "20", "30대": "30", "40대": "40", "40대+": "40"}


def concepts_of(l):
    hay = l["id"] + " " + l["title"]
    out = []
    if re.search(r"daily|데일리|casual", hay, re.I): out.append("daily")
    if re.search(r"minimal|미니멀", hay, re.I): out.append("minimal")
    if re.search(r"business|비즈니스", hay, re.I): out.append("business")
    if re.search(r"classic|클래식", hay, re.I): out.append("classic")
    if re.search(r"gf[_\-]|여친룩", hay, re.I): out.append("gf")
    if re.search(r"bf[_\-]|남친룩", hay, re.I): out.append("bf")
    return out


for _l in LOOKS:
    _l["_age"] = AGE_KEY.get(_l["age_group"], "all")
    _l["_c"] = concepts_of(_l)

# 정면·3/4 정면 컷 우선 — _verify.py 의 BACK_IDS(뒷모습 컷 목록)를 읽어 컬렉션 카드에서는 제외한다.
_vsrc = open(os.path.join(ROOT, "_verify.py"), encoding="utf-8").read()
_m = re.search(r'BACK_IDS = set\("""(.*?)"""\.split\(\)\)', _vsrc, re.S)
BACK_IDS = (set(_m.group(1).split()) if _m else set()) - {"v8_daily_04", "v8_gf_02", "v8_gf_17"}


def front(seq):
    return [l for l in seq if l["id"] not in BACK_IDS]


def hay_of(l):
    return (l["title"] + " " + " ".join(l.get("tags") or []) + " " + (l.get("outfit_summary") or "") + " " + l["id"]).lower()


def sel(gender=None, age=None, concepts=None, kw=None):
    out = []
    for l in LOOKS:
        if gender and l["gender"] != gender:
            continue
        if age and l["_age"] != age:
            continue
        if concepts and not any(c in l["_c"] for c in concepts):
            continue
        if kw and not any(k in hay_of(l) for k in kw):
            continue
        out.append(l)
    return out


def uniq(seq):
    seen, out = set(), []
    for x in seq:
        if x["id"] not in seen:
            seen.add(x["id"])
            out.append(x)
    return out


DATE_TAGS = ("미니스커트", "미디스커트", "원피스", "플리츠", "a라인", "h라인", "머메이드", "트위드", "니트")

# ── 컬렉션 정의 (카드 12~24장) ─────────────────────────────────────────────
COLLECTIONS = [
    {
        "slug": "20s-women-winter-date",
        "nav": "20대 여자 겨울 데이트룩",
        "h1": "20대 여자 겨울 데이트룩",
        "heading": "20대 여자 겨울 데이트룩 · 여친룩 모음",
        "title": "20대 여자 겨울 데이트룩 추천 — 니트·미니스커트·레더 재킷 코디 | 요즘룩 (YOZM LOOK)",
        "desc": "20대 여자 겨울 데이트룩 모음. 스카이블루 케이블 니트·플리츠 미니스커트, 브라운 레더 라이더 재킷, 버터옐로 앙고라 가디건, 크림 크롭 집업 후드, 샴페인 새틴 원피스까지 20대 여성 여친룩·데이트 코디를 룩북으로 보고 추천 사이즈와 비슷한 스타일 검색 링크를 확인하세요.",
        "lead": "20대 여성의 겨울 데이트에 어울리는 코디를 한곳에 모았습니다. 여친룩 필터의 20대 룩과 미니스커트·미디스커트·원피스·트위드처럼 데이트에 자주 입는 실루엣을 함께 담았어요. 카드를 누르면 그 룩의 상세 페이지에서 이미지 기준 아이템명·쿠팡 비슷한 옷 찾기 링크·비슷한 룩을 볼 수 있습니다.",
        "meta": "20대 · 여성 · 여친룩(gf) + 데이트 실루엣 · {n}컷",
        "keywords": "20대 여자 겨울 데이트룩, 20대 여친룩, 겨울 데이트 코디, 니트 미니스커트 코디, 레더 자켓 코디, 앙고라 가디건, 새틴 원피스 코디",
        "filter": "/?g=f&age=20",
        "filter_label": "20대 여성 룩 전체 보기",
        "picks": lambda: front(uniq(
            sel("f", "20", ["gf"]) + sel("f", "20", None, DATE_TAGS)))[:24],
    },
    {
        "slug": "30s-men-office",
        "nav": "30대 남자 출근 코디",
        "h1": "30대 남자 출근 코디",
        "heading": "30대 남자 출근 코디 · 비즈니스·클래식 모음",
        "title": "30대 남자 출근 코디 추천 — 블레이저·핀스트라이프 슈트·코트 | 요즘룩 (YOZM LOOK)",
        "desc": "30대 남자 출근 코디 모음. 네이비·차콜 테일러드 블레이저, 핀스트라이프 슈트, 브라운 니트 베스트, 카멜·네이비 롱코트, 옥스퍼드와 로퍼까지 30대 남성 비즈니스·클래식 출근 룩을 룩북으로 확인하고 추천 사이즈와 비슷한 스타일 검색 링크를 받아 보세요.",
        "lead": "30대 남성의 출근 코디를 비즈니스·클래식 룩 중심으로 모았습니다. 더블브레스티드 블레이저와 핀스트라이프 슈트, 니트 베스트 레이어드, 롱코트와 옥스퍼드·로퍼 조합까지. 출근길에 바로 응용할 수 있는 단정한 조합을 골랐어요.",
        "meta": "30대 · 남성 · 비즈니스·클래식 · {n}컷",
        "keywords": "30대 남자 출근 코디, 남자 오피스룩, 남자 블레이저 코디, 핀스트라이프 슈트, 남자 롱코트 코디, 남자 옥스퍼드 로퍼",
        "filter": "/?g=m&age=30",
        "filter_label": "30대 남성 룩 전체 보기",
        "picks": lambda: front(uniq(
            sel("m", "30", ["business"]) + sel("m", "30", ["classic"])))[:22],
    },
    {
        "slug": "20s-men-daily",
        "nav": "20대 남자 데일리 캐주얼",
        "h1": "20대 남자 데일리 캐주얼",
        "heading": "20대 남자 데일리 캐주얼 · 데일리·남친룩 모음",
        "title": "20대 남자 데일리 캐주얼 추천 — 워크자켓·카고·바시티·데님 코디 | 요즘룩 (YOZM LOOK)",
        "desc": "20대 남자 데일리 캐주얼 코디 모음. 브라운 덕 워크자켓과 카고 팬츠, 테크니컬 쉘과 플리스, 올리브 숏 다운, 데님 트러커 자켓, 네이비 바시티와 조거팬츠까지 20대 남성 데일리·남친룩 캐주얼을 룩북으로 보고 추천 사이즈를 확인하세요.",
        "lead": "20대 남성의 데일리 캐주얼 룩을 모았습니다. 워크자켓·카고 팬츠, 고프코어 플리스, 숏 다운 패딩, 데님 온 데님, 바시티 자켓과 조거팬츠처럼 매일 입기 좋은 조합이에요. 남친룩(bf) 데이트 캐주얼도 함께 담았습니다.",
        "meta": "20대 · 남성 · 데일리·남친룩 · {n}컷",
        "keywords": "20대 남자 데일리 캐주얼, 남자 워크자켓 코디, 남자 카고팬츠 코디, 고프코어 코디, 남자 바시티 자켓, 데님 온 데님",
        "filter": "/?g=m&age=20",
        "filter_label": "20대 남성 룩 전체 보기",
        "picks": lambda: front(uniq(
            sel("m", "20", ["daily"]) + sel("m", "20", ["bf"])))[:22],
    },
    {
        "slug": "30s-women-business",
        "nav": "30대 여자 오피스룩·하객룩",
        "h1": "30대 여자 오피스룩·하객룩",
        "heading": "30대 여자 오피스룩·하객룩 · 비즈니스·클래식 모음",
        "title": "30대 여자 오피스룩·하객룩 추천 — 블레이저·펜슬 미디·트위드·롱코트 | 요즘룩 (YOZM LOOK)",
        "desc": "30대 여자 오피스룩·하객룩 모음. 그레이·네이비 테일러드 블레이저, 핀스트라이프 슈트, 펜슬 미디스커트, H라인·머메이드 스커트, 트위드 자켓과 롱코트까지 30대 여성 비즈니스·클래식 룩을 룩북으로 확인하세요.",
        "lead": "30대 여성의 오피스룩과 하객룩을 비즈니스·클래식 컨셉으로 모았습니다. 더블브레스티드·싱글 블레이저, 핀스트라이프 슈트, 펜슬·H라인 미디스커트, 트위드 자켓과 롱코트 조합을 담았어요. 출근·미팅·격식 있는 자리에 응용하기 좋은 룩입니다.",
        "meta": "30대 · 여성 · 비즈니스·클래식 · {n}컷",
        "keywords": "30대 여자 오피스룩, 30대 여자 하객룩, 여자 블레이저 코디, 펜슬 미디스커트, 트위드 자켓 코디, 여자 롱코트 코디",
        "filter": "/?g=f&age=30",
        "filter_label": "30대 여성 룩 전체 보기",
        "picks": lambda: front(uniq(
            sel("f", "30", ["business"]) + sel("f", "30", ["classic"])))[:24],
    },
    {
        "slug": "10s-student-winter",
        "nav": "10대 중·고등학생 겨울 사복",
        "h1": "10대 중·고등학생 겨울 사복",
        "heading": "10대 중·고등학생 겨울 사복 · 5컨셉 모음",
        "title": "10대 중·고등학생 겨울 사복 추천 — 후드집업·와이드 데님·패딩·가디건 | 요즘룩 (YOZM LOOK)",
        "desc": "10대 중·고등학생 겨울 사복 코디 모음. 후드집업과 와이드 데님, 스웻셔츠와 와이드 치노, 니트 가디건과 와이드 슬랙스, 패딩과 케이블 니트까지 14~17세 학생에게 맞는 데일리·미니멀·비즈니스·클래식·주말 나들이 룩을 룩북으로 확인하세요.",
        "lead": "10대 중·고등학생(14~17세)의 겨울 사복을 5가지 컨셉으로 모았습니다. 후드집업·맨투맨·와이드 데님 같은 데일리, 무지 니트 미니멀, 가디건 비즈니스, 케이블 니트 클래식, 주말 나들이 룩까지. 등교·방과 후·주말에 입기 좋은 단정한 조합입니다.",
        "meta": "10대(14~17세) · 중·고등학생 · 5컨셉 · {n}컷",
        "keywords": "10대 겨울 사복, 중학생 겨울 코디, 고등학생 사복 코디, 10대 후드집업 코디, 10대 와이드 데님, 10대 패딩 코디",
        "filter": "/?age=10",
        "filter_label": "10대 룩 전체 보기",
        "picks": lambda: front(uniq(sel(age="10")))[:24],
    },
    {
        "slug": "40s-modern-daily",
        "nav": "40대 모던·미니멀 데일리",
        "h1": "40대 모던·미니멀 데일리",
        "heading": "40대 모던·미니멀 데일리 · 미니멀·클래식 모음",
        "title": "40대 모던·미니멀 데일리 추천 — 체스터 코트·와이드 팬츠·니트 | 요즘룩 (YOZM LOOK)",
        "desc": "40대 모던·미니멀 데일리 코디 모음. 체스터필드 코트, 와이드 팬츠, 미디·롱 스커트, 터틀넥 니트와 케이블 니트까지 40대 여성·남성의 미니멀·클래식 데일리 룩을 룩북으로 확인하고 추천 사이즈와 비슷한 스타일 검색 링크를 받아 보세요.",
        "lead": "40대 여성·남성의 모던·미니멀 데일리 룩을 미니멀·클래식 컨셉으로 모았습니다. 체스터필드 코트와 롱코트, 와이드 팬츠와 슬랙스, 미디·롱 스커트, 터틀넥·케이블 니트처럼 과하지 않고 단정한 조합이에요.",
        "meta": "40대+ · 여성·남성 · 미니멀·클래식 · {n}컷",
        "keywords": "40대 데일리 코디, 40대 여자 미니멀 코디, 40대 남자 코디, 체스터 코트, 40대 와이드 팬츠, 40대 니트 코디",
        "filter": "/?age=40",
        "filter_label": "40대+ 룩 전체 보기",
        "picks": lambda: front(uniq(
            [l for l in sel(age="40", concepts=["minimal"])] + [l for l in sel(age="40", concepts=["classic"])]))[:24],
    },
]

OTHER_LINKS = [(c["slug"], c["nav"]) for c in COLLECTIONS]


def esc(s):
    return html.escape(str(s if s is not None else ""), quote=True)


def header(active=""):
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


def footer():
    others = "\n".join(f'      <a href="/collections/{s}/">{esc(n)}</a>' for s, n in OTHER_LINKS)
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="footer-top">
      <div class="footer-brand">
        <a class="brand" href="/" aria-label="요즘룩 홈"><span class="brand-word">YOZM LOOK</span><span class="brand-ko">요즘룩</span></a>
        <p>실착 룩북으로 요즘 코디를 먼저 보고, 선택하면 내 사이즈와 이미지 속 아이템 구성·비슷한 스타일 검색 링크를 보여 주는 독립 패션 가이드입니다. 각 브랜드의 공식 앱이 아닙니다.</p>
      </div>
      <nav class="footer-nav" aria-label="바닥 메뉴">
        <a href="/">룩북</a>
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
</footer>

<div class="toast" id="toast" role="status" aria-live="polite"></div>'''


def card_html(l):
    alt = l["title"] + " — " + (l.get("subtitle") or "") + " (AI 스타일 참고 이미지)"
    tags = (l.get("tags") or [])[:3]
    tag_li = "".join(f"<li>{esc(t)}</li>" for t in tags)
    more = len(l.get("tags") or []) - len(tags)
    if more > 0:
        tag_li += f'<li class="look-tags-more">+{more}</li>'
    img = l["image"] + ("?v=" + V if "?" not in l["image"] else "")
    return (f'<article class="look-card" data-id="{esc(l["id"])}">'
            f'<a class="look-btn" href="/look/{esc(l["id"])}/" aria-label="{esc(l["title"] + " — 요즘룩 룩 상세 페이지 보기")}">'
            f'<div class="look-media">'
            f'<img class="look-img" src="{esc(img)}" width="800" height="1000" alt="{esc(alt)}" loading="lazy" decoding="async">'
            f'<span class="look-tag">AI 참고 이미지</span>'
            f'</div>'
            f'<div class="look-cap">'
            f'<h3 class="look-title">{esc(l["title"])}</h3>'
            f'<p class="look-sub">{esc(l.get("subtitle") or "")}</p>'
            f'<div class="look-tagline"><ul class="look-tags" aria-label="스타일 태그">{tag_li}</ul></div>'
            f'</div></a></article>')


def build(c):
    looks = c["picks"]()
    assert 12 <= len(looks) <= 24, (c["slug"], len(looks))
    path = os.path.join(ROOT, "collections", c["slug"], "index.html")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    canonical = f"{SITE}/collections/{c['slug']}/"
    cards = "\n".join(card_html(l) for l in looks)
    others = "\n".join(
        f'        <a href="/collections/{s}/">{esc(n)}</a>' for s, n in OTHER_LINKS if s != c["slug"])
    meta_line = c["meta"].format(n=len(looks))
    jsonld = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "CollectionPage", "name": c["heading"], "url": canonical, "inLanguage": "ko",
             "description": c["desc"], "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": "요즘룩 (YOZM LOOK)"}},
            {"@type": "ItemList", "name": c["heading"], "numberOfItems": len(looks),
             "itemListElement": [
                 {"@type": "ListItem", "position": i + 1, "name": l["title"], "url": f"{SITE}/look/{l['id']}/"}
                 for i, l in enumerate(looks)]},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "요즘룩", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "추천 컬렉션", "item": SITE + "/collections/"},
                {"@type": "ListItem", "position": 3, "name": c["h1"], "item": canonical}]},
        ],
    }, ensure_ascii=False)
    body = f'''<section class="affiliate-bar" id="affiliate-bar" aria-label="쿠팡 파트너스 수수료 안내">
    <div class="wrap affiliate-bar-inner">
      <p class="affiliate-bar-text" id="affiliate-disclosure-top">{COUPANG_DISC}</p>
      <a class="affiliate-bar-link" id="coupang-review-link" href="{COUPANG_SHORT}" target="_blank" rel="noopener noreferrer sponsored" aria-label="쿠팡 겨울 코트 특가 보기 — 쿠팡 파트너스 공식 간편링크 (새 탭)">쿠팡 겨울 코트 특가 보기 <span aria-hidden="true">→</span></a>
    </div>
  </section>
  <div class="wrap collection-head">
    <p class="overline">COLLECTION · 요즘룩 룩북</p>
    <h1>{esc(c["h1"])}</h1>
    <p class="collection-lead">{esc(c["lead"])}</p>
    <p class="collection-meta">{esc(meta_line)} · 580컷 룩북에서 발췌</p>
  </div>
  <section class="wrap collection-section" aria-label="{esc(c["heading"])}">
    <h2>{esc(c["heading"])}</h2>
    <div class="collection-grid">
{cards}
    </div>
    <div class="collection-cta">
      <a class="btn-primary" href="{c["filter"]}">{esc(c["filter_label"])} <span aria-hidden="true">→</span></a>
      <a class="btn-ghost" href="/#lookbook">요즘룩 룩북 홈</a>
      <a class="btn-ghost" href="/size-guide/">사이즈 가이드</a>
    </div>
    <p class="collection-note">모든 룩북 사진은 스타일 참고용 AI 생성 이미지이며 실제 판매 상품과 색상·디테일이 다를 수 있습니다. 카드에는 룩 제목·컬러·태그만 표시하며 가격·브랜드 정보는 표시하지 않습니다. 카드를 누르면 해당 룩의 상세 페이지(/look/)에서 이미지 기준 아이템명·쿠팡 비슷한 옷 찾기 링크·비슷한 룩을 볼 수 있습니다.</p>
    <div class="collection-more">
      <h2>다른 추천 컬렉션</h2>
      <nav class="footer-nav" aria-label="다른 추천 컬렉션">
{others}
        <a href="/">룩북 전체 보기</a>
      </nav>
    </div>
  </section>'''
    html_doc = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(c["title"])}</title>
<meta name="description" content="{esc(c["desc"])}">
<meta name="keywords" content="{esc(c["keywords"])}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="요즘룩 (YOZM LOOK)">
<meta property="og:title" content="{esc(c["title"])}">
<meta property="og:description" content="{esc(c["desc"])}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{esc(c["title"])}">
<meta name="twitter:description" content="{esc(c["desc"])}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg?v={V}" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v={V}">
<script src="/assets/config.js?v={V}" defer></script>
<script src="/assets/app.js?v={V}" defer></script>
<script src="/assets/counter.js?v={V}" defer></script>
<script src="/assets/ga4.js" defer></script>
<script type="application/ld+json">{jsonld}</script>
</head>
<body>
{header()}

<main id="main">
{body}
</main>

{footer()}
</body>
</html>
'''
    with io.open(path, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print("wrote collections/%s/index.html (%d looks)" % (c["slug"], len(looks)))
    return looks


def main():
    # /collections/ 안내 인덱스 (검색엔진·사용자용 목록)
    idx = os.path.join(ROOT, "collections", "index.html")
    os.makedirs(os.path.dirname(idx), exist_ok=True)
    items = []
    for c in COLLECTIONS:
        looks = c["picks"]()
        first = looks[0]
        items.append(
            f'<article class="look-card"><a class="look-btn" href="/collections/{c["slug"]}/" aria-label="{esc(c["h1"] + " 컬렉션 보기")}">'
            f'<div class="look-media"><img class="look-img" src="{esc(first["image"])}?v={V}" width="800" height="1000" alt="{esc(first["title"] + " (AI 스타일 참고 이미지)")}" loading="lazy" decoding="async"><span class="look-tag">AI 참고 이미지</span></div>'
            f'<div class="look-cap"><h3 class="look-title">{esc(c["h1"])}</h3><p class="look-sub">{len(looks)}컷 · {esc(c["meta"].split("·")[0].strip())}</p></div>'
            f'</a></article>')
    html_doc = f'''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>추천 코디 컬렉션 6종 — 20대 데이트룩·30대 출근 코디·10대 겨울 사복 | 요즘룩 (YOZM LOOK)</title>
<meta name="description" content="요즘룩 추천 코디 컬렉션 6종. 20대 여자 겨울 데이트룩, 30대 남자 출근 코디, 20대 남자 데일리 캐주얼, 30대 여자 오피스룩·하객룩, 10대 중·고등학생 겨울 사복, 40대 모던·미니멀 데일리 룩을 한곳에서 봅니다.">
<link rel="canonical" href="{SITE}/collections/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="요즘룩 (YOZM LOOK)">
<meta property="og:title" content="추천 코디 컬렉션 6종 | 요즘룩 (YOZM LOOK)">
<meta property="og:description" content="20대 데이트룩·30대 출근 코디·10대 겨울 사복·40대 미니멀 데일리까지 요즘룩 추천 컬렉션 6종.">
<meta property="og:url" content="{SITE}/collections/">
<meta property="og:locale" content="ko_KR">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg?v={V}" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v={V}">
<script src="/assets/config.js?v={V}" defer></script>
<script src="/assets/app.js?v={V}" defer></script>
<script src="/assets/counter.js?v={V}" defer></script>
<script src="/assets/ga4.js" defer></script>
</head>
<body>
{header()}
<main id="main">
  <section class="affiliate-bar" id="affiliate-bar" aria-label="쿠팡 파트너스 수수료 안내">
    <div class="wrap affiliate-bar-inner">
      <p class="affiliate-bar-text" id="affiliate-disclosure-top">{COUPANG_DISC}</p>
      <a class="affiliate-bar-link" id="coupang-review-link" href="{COUPANG_SHORT}" target="_blank" rel="noopener noreferrer sponsored" aria-label="쿠팡 겨울 코트 특가 보기 — 쿠팡 파트너스 공식 간편링크 (새 탭)">쿠팡 겨울 코트 특가 보기 <span aria-hidden="true">→</span></a>
    </div>
  </section>
  <div class="wrap collection-head">
    <p class="overline">COLLECTIONS</p>
    <h1>추천 코디 컬렉션 6종</h1>
    <p class="collection-lead">연령·성별·상황별로 자주 찾는 코디를 모은 추천 컬렉션입니다. 580컷 룩북에서 해당 룩만 골라 12~24컷씩 정리했어요.</p>
  </div>
  <section class="wrap collection-section">
    <div class="collection-grid">
{chr(10).join(items)}
    </div>
    <div class="collection-cta"><a class="btn-primary" href="/#lookbook">580컷 룩북 전체 보기 <span aria-hidden="true">→</span></a></div>
  </section>
</main>
{footer()}
</body>
</html>
'''
    with io.open(idx, "w", encoding="utf-8") as f:
        f.write(html_doc)
    print("wrote collections/index.html")
    for c in COLLECTIONS:
        build(c)


if __name__ == "__main__":
    main()
