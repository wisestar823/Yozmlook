# -*- coding: utf-8 -*-
"""/gift/ 선물 추천 페이지 생성기 (2026-12-31)
- 입력: 아래 GIFTS 데이터(선물 카테고리 92종), ICONS(라인 SVG · 데이터 검증용), assets/gift-img/{id}.jpg (실사 스튜디오 컷 92장)
- 출력: gift/index.html (정적 HTML — JS 없이도 30종 전부 보이고, gift.js 가 대상·예산·상황 필터/공유 담당)
- 쿠팡 링크: 쿠팡 파트너스 AF8094267 검색 추적 링크 (app.js SEARCH_URL.coupang 과 동일한 형식)
- 수정 후: python3 _gen_gift.py → _serve.py 로 확인 → (배포 승인 시) git add/commit/push
"""
import os
from html import escape
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = "https://yozmlook.com"
PAGE_URL = SITE + "/gift/"

TO_LABEL = {"gf": "여친", "bf": "남친", "parents": "부모님", "friend": "친구", "coworker": "직장동료"}
BUDGET_LABEL = {"b1": "3만 원 이하", "b2": "3~5만 원", "b3": "5~10만 원", "b4": "10만 원+"}
OCC_LABEL = {"birthday": "생일", "anniv": "기념일", "seollal": "설날", "grad": "졸업·입학"}
TO_ORDER = ["gf", "bf", "parents", "friend", "coworker"]
OCC_ORDER = ["birthday", "anniv", "seollal", "grad"]


def enc_js(q):
    """JS encodeURIComponent 와 동일한 인코딩 ( ' ! ( ) * ~ - _ . 는 그대로 )."""
    return quote(q, safe="-_.!~*'()")


def coupang_url(q):
    e = enc_js(q)
    return ("https://www.coupang.com/np/search?q=" + e +
            "&src=1139000&spec=10799999&addtag=200&ctag=" + e +
            "&lptag=AF8094267&pageType=SEARCH&pageValue=" + e + "&redirect=landing")


# ── 라인 SVG 아이콘 (48x48 · stroke=currentColor · 특정 상품 사진 아님) ─────────────
ICONS = {
    "scarf": '<path d="M16 6h16v32a4 4 0 0 1-4 4h-8a4 4 0 0 1-4-4z"/><path d="M16 14h16M16 22h16M16 30h16"/><path d="M20 42v4M24 42v4M28 42v4"/>',
    "scarf-pad": '<path d="M7 17h24a5 5 0 0 1 0 10H7a5 5 0 0 1 0-10z"/><path d="M15 17v10M23 17v10"/><path d="M31 27h7v13a3.5 3.5 0 0 1-7 0z"/><path d="M34.5 37v4"/>',
    "scarf-gem": '<path d="M11 8h17v30a4 4 0 0 1-4 4h-9a4 4 0 0 1-4-4z"/><path d="M11 16h17M11 24h17"/><path d="M37 6l1.6 4.4L43 12l-4.4 1.6L37 18l-1.6-4.4L31 12l4.4-1.6z"/>',
    "glove": '<path d="M18 30V15a6 6 0 0 1 12 0v15z"/><path d="M18 22c-5 1-6 7-1 9v-5"/><path d="M17 30h14v6a2 2 0 0 1-2 2h-10a2 2 0 0 1-2-2z"/><path d="M22 31v5M27 31v5"/>',
    "beanie": '<path d="M11 30a13 13 0 0 1 26 0"/><path d="M10 30h28v5a3 3 0 0 1-3 3H13a3 3 0 0 1-3-3z"/><path d="M18 31v7M24 31v7M30 31v7"/><circle cx="24" cy="13" r="3.5"/>',
    "sock": '<path d="M14 8h10v14c0 3 1 5 3 6l8 3c3 1 4 5 2 7-2 2-6 2-9 1l-9-3c-4-1-6-4-6-8z"/><path d="M14 13h10"/>',
    "handcream": '<path d="M20 8h8v6h-8z"/><path d="M20 14h8l2 21a4 4 0 0 1-4 4h-4a4 4 0 0 1-4-4z"/><path d="M21 25h6M21 30h4"/>',
    "perfume": '<rect x="16" y="21" width="16" height="18" rx="3"/><path d="M22 17h4v4h-4z"/><path d="M21 8h6v5h-6z"/><path d="M30 10l5-3M31 14h4"/><path d="M20 29h8"/>',
    "diffuser": '<path d="M18 25h12l1.5 12a3 3 0 0 1-3 3.5h-9a3 3 0 0 1-3-3.5z"/><path d="M21 21h6v4h-6z"/><path d="M22 21L16 6M24 21V5M26 21l6-15"/>',
    "wallet": '<rect x="6" y="13" width="36" height="24" rx="3"/><path d="M6 21h36"/><circle cx="34" cy="29" r="1.6"/>',
    "cardholder": '<path d="M13 11h24a2 2 0 0 1 2 2v13"/><rect x="6" y="17" width="30" height="18" rx="3"/><path d="M6 24h30"/><path d="M11 29h8"/>',
    "belt": '<path d="M4 20h40v8H4z"/><rect x="14" y="15" width="12" height="18" rx="2"/><path d="M20 24h6"/><circle cx="34" cy="24" r="1"/><circle cx="38" cy="24" r="1"/>',
    "crossbag": '<path d="M17 25C8 4 40 4 31 25"/><rect x="14" y="24" width="20" height="15" rx="3"/><path d="M14 30h20"/><circle cx="24" cy="33" r="1.5"/>',
    "backpack": '<path d="M20 14a4 4 0 0 1 8 0"/><rect x="12" y="14" width="24" height="26" rx="5"/><path d="M12 23h24"/><rect x="18" y="28" width="12" height="8" rx="2"/>',
    "tumbler": '<path d="M16 14h16l-2 26a3 3 0 0 1-3 3h-6a3 3 0 0 1-3-3z"/><path d="M15 10h18v4H15z"/><path d="M17 22h14M18 30h12"/>',
    "earring": '<path d="M16 8v7"/><circle cx="16" cy="22" r="5.5"/><path d="M32 10v7"/><circle cx="32" cy="24" r="6"/>',
    "necklace": '<path d="M10 9c2 16 26 16 28 0"/><path d="M24 26v3"/><circle cx="24" cy="33" r="4"/>',
    "watch": '<circle cx="24" cy="24" r="9"/><path d="M24 24v-5M24 24l4 2"/><path d="M20 15l1-7h6l1 7M20 33l1 7h6l1-7"/><path d="M33 24h2"/>',
    "watch-square": '<rect x="15" y="15" width="18" height="18" rx="4"/><path d="M24 24v-5M24 24h3.5"/><path d="M19 15v-7h10v7M19 33v7h10v-7"/><path d="M33 24h3"/>',
    "band": '<path d="M19 15V8a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v7"/><rect x="16" y="15" width="16" height="18" rx="4"/><path d="M19 33v7a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2v-7"/><path d="M21 22h6M21 27h4"/>',
    "skincare": '<rect x="9" y="22" width="12" height="18" rx="3"/><path d="M13 22v-4h5v-3"/><path d="M18 15h5"/><rect x="26" y="20" width="11" height="20" rx="4"/><path d="M28 20v-6h7v6"/><path d="M29 29h6"/>',
    "coffee": '<path d="M12 20h20v10a7 7 0 0 1-7 7h-6a7 7 0 0 1-7-7z"/><path d="M32 22h3a4 4 0 0 1 0 8h-3"/><path d="M19 15c-2-2 2-3 0-5M26 15c-2-2 2-3 0-5"/><path d="M8 41h28"/>',
    "blanket": '<rect x="7" y="19" width="34" height="20" rx="4"/><path d="M7 27h34"/><path d="M15 15c-2-1.5 2-2.5 0-4s2-2.5 0-4M24 15c-2-1.5 2-2.5 0-4s2-2.5 0-4M33 15c-2-1.5 2-2.5 0-4s2-2.5 0-4"/>',
    "massager": '<path d="M14 12v12a10 10 0 0 0 20 0V12"/><circle cx="14" cy="10" r="3.5"/><circle cx="34" cy="10" r="3.5"/><path d="M20 33v3M28 33v3"/>',
    "sachet": '<rect x="7" y="11" width="9" height="30" rx="2"/><rect x="19.5" y="6" width="9" height="36" rx="2"/><rect x="32" y="11" width="9" height="30" rx="2"/><path d="M8 16h7M21 12h6M33 16h7"/>',
    "powerbank": '<rect x="10" y="14" width="28" height="20" rx="4"/><path d="M25 18l-6 8h5l-1 6 6-8h-5z"/><circle cx="14.5" cy="30" r="1"/><circle cx="18.5" cy="30" r="1"/>',
    "humidifier": '<path d="M15 24a9 4 0 0 1 18 0v14a3 3 0 0 1-3 3H18a3 3 0 0 1-3-3z"/><path d="M15 24h18"/><path d="M24 19v-6M19 20l-3-5M29 20l3-5"/>',
    "umbrella": '<path d="M8 25a16 16 0 0 1 32 0z"/><path d="M16 25a16 16 0 0 1 8-16M32 25a16 16 0 0 0-8-16"/><path d="M24 25v13a3.5 3.5 0 0 1-7 0"/><path d="M24 8V5"/>',
    "loafer": '<path d="M7 34v-5c6-1 10-4 13-9l2-4h7c1 5 4 9 8 11c3 2 4 4 4 7z"/><path d="M7 34h34"/><path d="M22 21h8"/>',
    "slipper": '<path d="M13 36V24c0-8 5-12 11-12s11 4 11 12v12z"/><path d="M13 36h22"/><path d="M14 23c6-4 14-4 20 0"/><path d="M17 15c4 3 10 3 14 0"/>',
    # v30 (2026-12-31): 선물 92종 확장용 라인 아이콘
    "candle": '<rect x="15" y="20" width="18" height="20" rx="3"/><path d="M15 27h18"/><path d="M24 20v-3"/><path d="M24 14c-3-3 1-6 1-9 2 3 4 6-1 9z"/>',
    "lipbalm": '<rect x="19" y="18" width="10" height="22" rx="3"/><rect x="21" y="10" width="6" height="8" rx="1.5"/><path d="M19 26h10"/>',
    "mug": '<path d="M12 18h20v14a6 6 0 0 1-6 6h-8a6 6 0 0 1-6-6z"/><path d="M32 21h3a5 5 0 0 1 0 10h-3"/><path d="M19 13c-2-2 2-3 0-5M26 13c-2-2 2-3 0-5"/>',
    "handwarmer": '<rect x="14" y="12" width="20" height="28" rx="10"/><path d="M24 8v4"/><circle cx="24" cy="21" r="2"/><path d="M19 28c3-2 7-2 10 0M19 33c3-2 7-2 10 0"/>',
    "cardiffuser": '<rect x="17" y="17" width="14" height="22" rx="4"/><path d="M20 17v-4h8v4"/><path d="M31 24h4a3 3 0 0 1 3 3v8"/><path d="M20 29c2-2 4 2 6 0s3 1 3 0"/>',
    "cable": '<path d="M9 24h9a6 6 0 0 1 6 6v3a6 6 0 0 0 6 6h9"/><rect x="4" y="20" width="6" height="8" rx="1.5"/><rect x="38" y="35" width="6" height="8" rx="1.5"/>',
    "neckpillow": '<path d="M24 11a13 13 0 0 0-13 13v6a5 5 0 0 0 5 5h3V25h10v10h3a5 5 0 0 0 5-5v-6a13 13 0 0 0-13-13z"/>',
    "sleepmask": '<path d="M10 20c0-3 5-5 14-5s14 2 14 5v4c0 6-6 9-14 9s-14-3-14-9z"/><path d="M10 22L4 18M38 22l6-4"/><path d="M16 24c2 1 5 1 8 0M26 24c2 1 4 1 6 0"/>',
    "scarf-silk": '<path d="M8 19l16-11 16 11-16 21z"/><path d="M8 19h32M24 8v32"/>',
    "teabag": '<path d="M9 21h22v10a8 8 0 0 1-8 8h-6a8 8 0 0 1-8-8z"/><path d="M15 26c4 3 9 3 12 0"/><path d="M27 21l5-9"/><rect x="30" y="7" width="8" height="6" rx="1"/>',
    "wineglass": '<path d="M14 8h20c0 10-4 15-10 15S14 18 14 8z"/><path d="M24 23v13"/><path d="M16 40h16"/><path d="M18 14h12"/>',
    "tray": '<rect x="5" y="17" width="38" height="16" rx="3"/><rect x="10" y="21" width="28" height="8" rx="1.5"/><path d="M5 22H3M45 22h-2"/>',
    "chargerpad": '<rect x="10" y="10" width="28" height="28" rx="6"/><path d="M25 16l-6 9h5l-1 7 6-9h-5z"/>',
    "speaker": '<rect x="14" y="7" width="20" height="34" rx="5"/><circle cx="24" cy="28" r="7"/><circle cx="24" cy="28" r="2.5"/><circle cx="24" cy="14" r="1.8"/>',
    "tube": '<path d="M18 12h12l2 26a3 3 0 0 1-3 3H19a3 3 0 0 1-3-3z"/><rect x="20" y="7" width="8" height="5" rx="1"/><path d="M19 22h10"/>',
    "tote": '<path d="M10 17h28l-3 22a3 3 0 0 1-3 3H16a3 3 0 0 1-3-3z"/><path d="M16 17c0-8 16-8 16 0"/>',
    "earbuds": '<rect x="12" y="20" width="24" height="18" rx="6"/><path d="M12 28h24"/><circle cx="18" cy="13" r="3"/><circle cx="30" cy="13" r="3"/><path d="M18 16v4M30 16v4"/>',
    "toothbrush": '<rect x="20" y="6" width="8" height="14" rx="4"/><path d="M22 9v6M26 9v6"/><rect x="21" y="20" width="6" height="22" rx="3"/><circle cx="24" cy="29" r="1.5"/>',
    "mat": '<rect x="6" y="16" width="30" height="22" rx="4"/><path d="M12 23h18M12 29h12"/><path d="M36 24h5a3 3 0 0 1 3 3v5"/>',
    "footmassager": '<rect x="8" y="26" width="32" height="12" rx="4"/><path d="M14 26c0-6 3-10 6-10s4 4 4 10"/><path d="M26 26c0-6 3-10 6-10s4 4 4 10"/><circle cx="14" cy="32" r="1.5"/><circle cx="34" cy="32" r="1.5"/>',
    "coffeemachine": '<rect x="9" y="8" width="30" height="34" rx="4"/><path d="M9 20h30"/><path d="M16 14h8"/><path d="M17 26h10v7a4 4 0 0 1-4 4h-2a4 4 0 0 1-4-4z"/><path d="M30 26v6"/>',
    "airfryer": '<rect x="12" y="14" width="24" height="28" rx="5"/><path d="M20 14V9a4 4 0 0 1 8 0v5"/><path d="M12 26h24"/><circle cx="24" cy="34" r="2.5"/>',
    "sunglasses": '<rect x="6" y="19" width="15" height="12" rx="5"/><rect x="27" y="19" width="15" height="12" rx="5"/><path d="M21 23c2-1 4-1 6 0M6 21L2 18M42 21l4-3"/>',
    "shaver": '<rect x="19" y="6" width="10" height="8" rx="2"/><path d="M22 14v8M26 14v8"/><rect x="17" y="22" width="14" height="20" rx="5"/><path d="M22 30h4"/>',
    "dryer": '<path d="M10 14h20a7 7 0 0 1 0 14H10z"/><path d="M10 14v14"/><path d="M18 28l2 12h7l-2-12"/><path d="M30 17l6-3M30 24l6 3"/>',
    "keyboard": '<rect x="5" y="15" width="38" height="18" rx="3"/><path d="M10 21h3M16 21h3M22 21h3M28 21h3M34 21h4M10 27h10M24 27h14"/>',
    "mouse": '<rect x="14" y="9" width="20" height="30" rx="10"/><path d="M24 9v10"/><rect x="22" y="14" width="4" height="6" rx="2"/>',
    "vitamin": '<rect x="15" y="14" width="18" height="26" rx="4"/><rect x="18" y="8" width="12" height="6" rx="2"/><path d="M19 24h10M19 30h6"/><circle cx="29" cy="33" r="2"/>',
    "nuts": '<ellipse cx="15" cy="25" rx="6" ry="9"/><ellipse cx="33" cy="25" rx="6" ry="9"/><path d="M24 16c4 4 4 12 0 16-4-4-4-12 0-16z"/>',
    "scalp": '<circle cx="24" cy="22" r="12"/><path d="M24 10v4M24 30v4M12 22h4M32 22h4M15 13l3 3M33 13l-3 3M15 31l3-3M33 31l-3-3"/><path d="M18 38h12"/>',
    "bucketbag": '<path d="M14 20h20l4 18a3 3 0 0 1-3 3H13a3 3 0 0 1-3-3z"/><path d="M15 20c1-11 17-11 18 0"/>',
    "briefcase": '<rect x="6" y="16" width="36" height="22" rx="3"/><path d="M18 16v-4a3 3 0 0 1 3-3h6a3 3 0 0 1 3 3v4"/><path d="M6 25h36"/><rect x="20" y="22" width="8" height="6" rx="1.5"/>',
    "headphone": '<path d="M11 28V22a13 13 0 0 1 26 0v6"/><rect x="7" y="26" width="8" height="14" rx="3"/><rect x="33" y="26" width="8" height="14" rx="3"/>',
    "bracelet": '<circle cx="24" cy="24" r="13"/><circle cx="24" cy="11" r="2.2"/><circle cx="35" cy="17" r="2.2"/><circle cx="35" cy="31" r="2.2"/><circle cx="24" cy="37" r="2.2"/><circle cx="13" cy="31" r="2.2"/><circle cx="13" cy="17" r="2.2"/>',
    "suitcase": '<rect x="13" y="14" width="22" height="26" rx="4"/><path d="M19 14v-5a2 2 0 0 1 2-2h6a2 2 0 0 1 2 2v5"/><path d="M19 20v14M29 20v14"/><circle cx="17" cy="42" r="2"/><circle cx="31" cy="42" r="2"/>',
    "airpurifier": '<rect x="15" y="8" width="18" height="34" rx="4"/><path d="M19 16h10M19 22h10M19 28h10"/><circle cx="24" cy="35" r="2"/><path d="M10 14c-2 3-2 6 0 9M38 14c2 3 2 6 0 9"/>',
    "giftbox": '<rect x="9" y="20" width="30" height="19" rx="2"/><path d="M6 15h36v5H6z"/><path d="M24 15v24"/><path d="M24 15c-5-7-13-3-9 1M24 15c5-7 13-3 9 1"/>',
    "bed": '<path d="M5 33V21a3 3 0 0 1 3-3h32a3 3 0 0 1 3 3v12"/><path d="M5 33h38v6H5z"/><rect x="10" y="23" width="10" height="6" rx="2"/><path d="M22 29h19"/>',
    "projector": '<rect x="8" y="16" width="28" height="18" rx="4"/><circle cx="30" cy="25" r="4"/><path d="M36 22l6-2M36 28l6 2"/><path d="M12 34v4M30 34v4M14 22h6"/>',
    "ring": '<circle cx="24" cy="29" r="9"/><path d="M20 18l4-6 4 6-4 6z"/>',
}

# ── 선물 92종 (v30 · 2026-12-31: 30종 → 92종 확장) ───────────────────────────────
# (id, kicker, name, why, price, budget, [to], [occ], query, tone, [chips], icon)
GIFTS = [
    ("scarf-cashmix", "머플러", "캐시미어 혼방 머플러",
     "색만 맞추면 실패가 거의 없는 겨울~초봄 대표 선물. 남녀 누구에게나 어울려요.",
     "3~5만 원", "b2", ["gf", "bf", "parents", "coworker"], ["birthday", "anniv", "seollal", "grad"],
     "캐시미어 머플러", "cream", ["camel", "ivory", "charcoal"], "scarf"),
    ("scarf-padded", "머플러", "경량 패딩 머플러",
     "목에 감는 패딩이라 보온은 챙기고 부피는 줄인 가성비 겨울 선물.",
     "1.5~3만 원", "b1", ["bf", "parents", "friend", "coworker"], ["seollal", "birthday", "grad"],
     "패딩 머플러", "mist", ["black", "charcoal", "ivory"], "scarf-pad"),
    ("gloves-knit", "장갑", "캐시미어 혼방 니트 장갑",
     "손이 닿는 곳이라 실제로 자주 쓰게 되는 선물. 터치 기능 여부를 함께 보세요.",
     "2~3만 원", "b1", ["gf", "parents", "friend"], ["seollal", "birthday", "anniv"],
     "캐시미어 니트 장갑", "sage", ["oat", "charcoal", "rose"], "glove"),
    ("beanie-knit", "모자", "골지 니트 비니",
     "어느 얼굴형에나 무난한 골지 비니. 색만 신경 쓰면 실패가 적어요.",
     "1.5~3만 원", "b1", ["bf", "friend", "coworker"], ["seollal", "birthday", "grad"],
     "골지 니트 비니", "stone", ["black", "navy", "ivory"], "beanie"),
    ("socks-giftset", "양말", "무지 양말 기프트세트 (5~7켤레)",
     "사이즈·취향 부담이 거의 없고 사무실·집에서 매일 쓰는 실용템.",
     "1~2만 원", "b1", ["parents", "friend", "bf", "coworker"], ["seollal", "birthday", "grad"],
     "무지 양말 선물세트", "cream", ["white", "grey", "black"], "sock"),
    ("handcream-set", "뷰티", "핸드크림 세트",
     "향이 강하지 않으면 누구에게나 무난한 겨울 필수템. 여러 개라 나눠 쓰기에도 좋아요.",
     "1.5~3만 원", "b1", ["gf", "parents", "friend", "coworker"], ["birthday", "seollal", "grad"],
     "핸드크림 세트", "rose", ["cream", "rose", "cocoa"], "handcream"),
    ("perfume-mini", "프래그런스", "미니 향수 트래블 세트",
     "향은 취향을 타니 미니 사이즈 여러 개로 골라 주는 게 실패가 가장 적어요.",
     "3~5만 원", "b2", ["gf", "bf", "friend", "coworker"], ["birthday", "anniv", "grad"],
     "미니 향수 세트", "mist", ["sky", "ivory", "amber"], "perfume"),
    ("diffuser", "리빙", "디퓨저 인테리어 방향제",
     "집이나 책상에 두기 좋은 크기. 향 선호를 모를 때 무난한 중간 옵션이에요.",
     "1.5~3만 원", "b1", ["parents", "friend", "coworker"], ["birthday", "seollal"],
     "디퓨저", "sage", ["sage", "ivory", "brown"], "diffuser"),
    ("wallet-women", "지갑", "여성 반지갑 (소가죽)",
     "오래 쓰는 기본 지갑은 무난한 색이면 거의 실패가 없어요.",
     "3~5만 원", "b2", ["gf", "coworker", "friend"], ["birthday", "anniv", "grad"],
     "여성 반지갑", "sand", ["cocoa", "black", "rose"], "wallet"),
    ("cardholder-men", "지갑", "남성 가죽 카드지갑",
     "얇아서 앞주머니에도 들어가는 실용 지갑. 부모님·선배에게도 부담 없어요.",
     "3~5만 원", "b2", ["bf", "parents", "coworker", "friend"], ["birthday", "seollal", "grad"],
     "남성 카드지갑", "stone", ["black", "brown", "navy"], "cardholder"),
    ("belt-men", "벨트", "남성 가죽 벨트",
     "정장·데님 모두에 쓰는 기본템. 허리 사이즈만 확인하면 됩니다.",
     "3~5만 원", "b2", ["bf", "parents", "coworker"], ["birthday", "seollal"],
     "남성 가죽 벨트", "cream", ["black", "brown", "charcoal"], "belt"),
    ("crossbag-mini", "가방", "미니 크로스백",
     "기념일·생일 선물로 만족도가 높은 가방. 블랙·카멜·아이보리가 무난해요.",
     "10~15만 원", "b4", ["gf", "friend"], ["birthday", "anniv", "grad"],
     "미니 크로스백", "rose", ["black", "camel", "ivory"], "crossbag"),
    ("backpack-laptop", "가방", "노트북 수납 백팩",
     "출근·등교·여행에 두루 쓰는 백팩. 15~16인치 노트북이 들어가는지 확인하세요.",
     "5~8만 원", "b3", ["bf", "coworker", "friend"], ["birthday", "grad"],
     "노트북 백팩", "mist", ["black", "grey", "navy"], "backpack"),
    ("tumbler-pouch", "주방·리빙", "보온 텀블러 + 파우치 세트",
     "직장동료·친구에게 부담 없는 실용 선물. 스테인리스 500ml 안팎이 무난해요.",
     "2~3만 원", "b1", ["bf", "friend", "coworker"], ["seollal", "birthday", "grad"],
     "보온 텀블러", "sage", ["silver", "white", "black"], "tumbler"),
    ("earring-silver", "주얼리", "925 실버 볼 귀걸이",
     "작고 은은한 볼 귀걸리는 취향을 덜 타서 주얼리 첫 선물로 좋아요.",
     "2~3만 원", "b1", ["gf", "friend"], ["birthday", "anniv", "grad"],
     "925 실버 볼 귀걸이", "mist", ["silver", "rose"], "earring"),
    ("necklace-silver", "주얼리", "925 실버 목걸이",
     "얇은 체인 한 줄은 옷에 따라 데일리로 착용하기 좋아요. 길이 조절 여부를 확인하세요.",
     "3~5만 원", "b2", ["gf", "friend"], ["birthday", "anniv", "grad"],
     "925 실버 목걸이", "rose", ["silver", "white"], "necklace"),
    ("scarf-cash100", "머플러", "캐시미어 100% 머플러",
     "기념일·중요한 날에 '제대로 된 선물' 느낌을 주는 프리미엄 머플러. 카멜·차콜이 무난해요.",
     "10~15만 원", "b4", ["gf", "bf", "parents", "coworker"], ["birthday", "anniv", "seollal"],
     "캐시미어 100% 머플러", "sand", ["camel", "charcoal", "ivory"], "scarf-gem"),
    ("watch-metal", "시계", "메탈 손목시계",
     "무광 스테인리스·화이트 다이얼이 가장 무난한 시계. 선물 상자 포함 여부를 확인하세요.",
     "10~15만 원", "b4", ["bf", "parents", "coworker"], ["birthday", "anniv", "grad"],
     "메탈 손목시계", "stone", ["silver", "white", "navy"], "watch"),
    ("watch-leather", "시계", "가죽 스트랩 손목시계",
     "각진 미니멀 케이스에 가죽 스트랩. 손목이 가는 편이면 케이스 지름을 확인하세요.",
     "6~9만 원", "b3", ["gf", "coworker"], ["birthday", "anniv", "grad"],
     "가죽 손목시계", "cream", ["brown", "black", "ivory"], "watch-square"),
    ("smartband-strap", "액세서리", "스마트워치 스트랩",
     "이미 쓰는 워치가 있으면 스트랩만 갈아 주는 것도 좋은 선물이에요. 연결부 규격을 확인하세요.",
     "1.5~3만 원", "b1", ["bf", "friend", "coworker"], ["birthday", "grad"],
     "스마트워치 스트랩", "mist", ["black", "sage", "navy"], "band"),
    ("skincare-men", "그루밍", "남성 올인원 스킨케어 세트",
     "향이 세지 않은 올인원 세트는 남성 그루밍 선물 중 실패가 적어요.",
     "3~5만 원", "b2", ["bf", "parents", "coworker"], ["birthday", "seollal"],
     "남성 스킨케어 세트", "sage", ["charcoal", "ivory", "sage"], "skincare"),
    ("coffee-drip", "커피", "드립백 커피 기프트세트",
     "사무실·집에서 매일 한 잔. 원두 취향을 몰라도 드립백 세트는 무난해요.",
     "3~5만 원", "b2", ["parents", "friend", "coworker"], ["seollal", "birthday"],
     "드립백 커피 선물세트", "cream", ["brown", "cream", "cocoa"], "coffee"),
    ("blanket-heat", "리빙", "전기 무릎 담요",
     "겨울·초봄 부모님께 실용적인 선물. 안전 인증(KC)과 온도 조절 단계를 확인하세요.",
     "3~5만 원", "b2", ["parents"], ["seollal", "birthday"],
     "전기 무릎 담요", "rose", ["cream", "grey"], "blanket"),
    ("massager-neck", "리빙", "전기 목 안마기",
     "장시간 앉아 일하는 분께 실용적인 선물. 소음·무게와 사용 위치를 확인하세요.",
     "5~10만 원", "b3", ["parents", "bf", "coworker"], ["seollal", "birthday"],
     "전기 목 안마기", "stone", ["charcoal", "ivory"], "massager"),
    ("redginseng-stick", "건강", "홍삼 스틱 기프트세트",
     "설날 부모님 선물로 무난한 건강 세트. 원료·함량 표기를 확인하세요.",
     "10~12만 원", "b4", ["parents"], ["seollal", "birthday"],
     "홍삼 스틱 선물세트", "sand", ["burgundy", "gold"], "sachet"),
    ("powerbank", "디지털", "슬림 보조배터리",
     "가방에 하나쯤 있는 것이 가장 고마운 선물. 용량과 안전 인증 여부를 확인하세요.",
     "2~3만 원", "b1", ["bf", "friend", "coworker"], ["grad", "birthday"],
     "보조배터리", "mist", ["black", "silver", "navy"], "powerbank"),
    ("humidifier-mini", "리빙", "미니 가습기",
     "책상 위에 두는 작은 가습기는 건조한 겨울·초봄 사무실 선물로 좋아요.",
     "2~3만 원", "b1", ["parents", "friend", "coworker"], ["seollal", "birthday"],
     "미니 가습기", "sage", ["white", "sage"], "humidifier"),
    ("umbrella-auto", "생활", "자동 접이식 우산",
     "입학·졸업 시즌에 비가 잦아요. 자동 개폐·경량 여부를 확인하면 실패가 적어요.",
     "1.5~3만 원", "b1", ["bf", "friend", "coworker"], ["grad", "seollal", "birthday"],
     "자동 접이식 우산", "stone", ["black", "navy", "sage"], "umbrella"),
    ("loafer", "신발", "무광 로퍼",
     "정장·캐주얼 모두 어울리는 로퍼. 발 사이즈를 정확히 아는 사이라면 무난해요.",
     "6~9만 원", "b3", ["bf", "parents", "coworker"], ["grad", "birthday", "seollal"],
     "남성 로퍼", "cream", ["black", "brown", "charcoal"], "loafer"),
    ("slipper-warm", "신발", "패딩 방한 슬리퍼",
     "집에서 쓰는 방한 슬리퍼는 사이즈가 여유로워 부모님·친구 선물로 실패가 적어요.",
     "1.5~3만 원", "b1", ["parents", "bf", "friend"], ["seollal", "birthday"],
     "방한 슬리퍼", "sand", ["grey", "cream", "black"], "slipper"),

    # ── v30 (2026-12-31): 30종 → 92종 확장 (대상 5 · 예산 4 · 상황 4 모두 20종 이상) ──
    # ── b1 (3만 원 이하) ──
    ("candle-soy", "캔들", "소이 캔들 2입 세트",
     "집에서 향으로 분위기를 바꾸는 무난한 선물. 은은한 시트러스·우디 계열이면 취향을 덜 타요.",
     "1.5~3만 원", "b1", ["gf", "friend", "coworker"], ["birthday", "anniv"],
     "소이 캔들 세트", "rose", ["cream", "amber", "rose"], "candle"),
    ("lipbalm-set", "뷰티", "무향 립밤 세트",
     "향과 색이 부담 없는 무향·보습 립밤 세트는 매일 쓰는 작은 선물로 좋아요.",
     "1~2만 원", "b1", ["gf", "friend"], ["birthday", "anniv"],
     "립밤 세트", "rose", ["rose", "cream", "ivory"], "lipbalm"),
    ("mug-ceramic", "주방·리빙", "세라믹 머그컵 2입 세트",
     "사무실·집에서 매일 쓰는 머그컵은 두 개 한 세트라 나눠 쓰기에도 좋아요.",
     "1.5~3만 원", "b1", ["parents", "friend", "coworker"], ["birthday", "seollal"],
     "세라믹 머그컵 세트", "cream", ["ivory", "cream", "brown"], "mug"),
    ("handwarmer-usb", "계절", "USB 충전식 손난로",
     "겨울~초봄 야외 활동에 쓰는 손난로. KC 인증과 온도 표시를 확인하세요.",
     "1.5~3만 원", "b1", ["bf", "friend", "parents", "coworker"], ["seollal", "grad", "birthday"],
     "USB 충전식 손난로", "mist", ["ivory", "sage", "grey"], "handwarmer"),
    ("blanket-fleece", "리빙", "극세사 무릎 담요",
     "전기 없이 쓰는 극세사 담요는 소파·사무실에서 가볍게 덮기 좋아요.",
     "1.5~3만 원", "b1", ["parents", "gf", "friend"], ["seollal", "birthday", "anniv"],
     "극세사 무릎 담요", "cream", ["cream", "grey", "rose"], "blanket"),
    ("car-diffuser", "차량용품", "차량용 방향제 클립",
     "차 안 냄새를 잡아 주는 클립형 방향제. 향이 은은한 타입이 무난해요.",
     "1~2만 원", "b1", ["bf", "coworker", "parents"], ["grad", "birthday"],
     "차량용 방향제", "stone", ["black", "silver", "brown"], "cardiffuser"),
    ("cable-3in1", "디지털", "3in1 멀티 충전 케이블",
     "C·라이트닝·마이크로 5핀을 한 줄로 쓰는 멀티 케이블. 가방에 하나 있으면 요긴해요.",
     "1~2만 원", "b1", ["bf", "friend", "coworker"], ["grad", "birthday"],
     "3in1 멀티 충전케이블", "mist", ["black", "white", "grey"], "cable"),
    ("neckpillow-mem", "여행", "메모리폼 여행 목베개",
     "기차·비행기에서 목을 받쳐 주는 목베개. 커버 분리 세탁 여부를 확인하세요.",
     "1.5~3만 원", "b1", ["bf", "gf", "coworker"], ["grad", "birthday", "anniv"],
     "여행용 목베개", "sage", ["grey", "navy", "cream"], "neckpillow"),
    ("sleepmask", "수면", "암막 수면 안대",
     "낮잠·이동 중 빛을 가려 주는 3D 암막 안대. 착용감이 부드러운 소재가 좋아요.",
     "1~2만 원", "b1", ["gf", "friend", "bf"], ["grad", "birthday"],
     "수면 안대", "mist", ["black", "rose", "grey"], "sleepmask"),

    # ── b2 (3~5만 원) ──
    ("scarf-silk", "스카프", "실크 혼방 스카프",
     "목에 가볍게 두르는 실크 혼합 스카프. 머플러보다 계절 폭이 넓어요.",
     "3~5만 원", "b2", ["gf", "parents", "coworker"], ["birthday", "anniv", "seollal"],
     "실크 스카프", "sand", ["ivory", "rose", "navy"], "scarf-silk"),
    ("gloves-leather-men", "장갑", "남성 가죽 장갑",
     "정장·코트에 어울리는 얇은 가죽 장갑. 손 사이즈를 알면 실패가 적어요.",
     "3~4만 원", "b2", ["bf", "parents"], ["seollal", "birthday"],
     "남성 가죽 장갑", "stone", ["black", "brown"], "glove"),
    ("tote-canvas", "가방", "캔버스 토트백",
     "노트북·책을 넣기 좋은 두꺼운 캔버스 토트백. 지퍼 여부와 수납 크기를 확인하세요.",
     "3~4만 원", "b2", ["gf", "friend", "coworker"], ["grad", "birthday"],
     "캔버스 토트백", "cream", ["ivory", "black", "sage"], "tote"),
    ("tea-herb", "커피·차", "허브티 선물세트",
     "카페인 부담이 적은 허브티 세트. 여러 종류가 들어 있어 취향을 덜 타요.",
     "3~4만 원", "b2", ["parents", "gf", "coworker"], ["seollal", "birthday", "anniv"],
     "허브티 선물세트", "sage", ["sage", "amber", "cream"], "teabag"),
    ("wineglass-2", "주방·리빙", "와인잔 2입 세트",
     "집에서 한 잔 할 때 쓰는 와인잔 세트. 납 함유 여부와 파손 포장을 확인하세요.",
     "3~5만 원", "b2", ["parents", "friend", "coworker"], ["seollal", "anniv", "birthday"],
     "와인잔 세트", "cream", ["white", "silver", "amber"], "wineglass"),
    ("wood-tray", "홈리빙", "우드 서빙 트레이",
     "차·커피를 내어 줄 때 쓰는 원목 트레이. 물기 닦이기 쉬운 마감이면 더 좋아요.",
     "3~4만 원", "b2", ["parents", "gf", "friend"], ["seollal", "birthday", "anniv"],
     "우드 트레이", "sand", ["brown", "cream", "amber"], "tray"),
    ("charger-wireless", "디지털", "무선 충전 패드",
     "책상 위에서 케이블 없이 충전하는 패드. 기기별 충전 정격(W)을 확인하세요.",
     "3~4만 원", "b2", ["bf", "coworker", "friend"], ["grad", "birthday"],
     "무선 충전 패드", "mist", ["black", "white", "grey"], "chargerpad"),
    ("speaker-mini", "디지털", "미니 블루투스 스피커",
     "방·책상에 두기 좋은 미니 스피커. 방수 등급과 재생 시간을 확인하세요.",
     "3~5만 원", "b2", ["bf", "friend", "coworker", "gf"], ["birthday", "grad", "anniv"],
     "미니 블루투스 스피커", "stone", ["black", "grey", "sage"], "speaker"),
    ("wallet-namecard", "지갑", "가죽 명함지갑",
     "명함을 들고 다니는 직장인에게 실용적인 가죽 명함지갑. 얇은 구조가 좋아요.",
     "3~4만 원", "b2", ["coworker", "bf", "parents"], ["grad", "birthday", "seollal"],
     "가죽 명함지갑", "stone", ["black", "brown", "navy"], "cardholder"),
    ("perfume-men-citrus", "프래그런스", "남성 시트러스 향수",
     "베르가못·레몬 계열의 가벼운 남성 향수. 처음 향을 선물한다면 30~50ml가 안전해요.",
     "4~5만 원", "b2", ["bf", "coworker"], ["birthday", "anniv", "grad"],
     "남성 시트러스 향수", "sage", ["sage", "navy", "amber"], "perfume"),
    ("bodywash-set", "바디케어", "바디워시·로션 세트",
     "매일 쓰는 바디워시와 로션을 한 세트로. 향이 은은한 무향·시트러스 계열이 무난해요.",
     "3~4만 원", "b2", ["parents", "friend", "bf"], ["seollal", "birthday"],
     "바디워시 세트", "sage", ["sage", "ivory", "cream"], "skincare"),
    ("suncream-set", "뷰티", "선크림 기획세트",
     "야외 활동이 늘어나는 봄·졸업 시즌에 쓰기 좋은 선크림 세트. 백탁이 적은 타입이 무난해요.",
     "3~4만 원", "b2", ["gf", "friend", "parents"], ["grad", "birthday"],
     "선크림 세트", "rose", ["white", "sky", "cream"], "tube"),
    ("umbrella-long", "생활", "자동 장우산",
     "바람에 뒤집힘을 줄인 장우산. 접이식보다 튼튼해 오래 쓰기 좋아요.",
     "3~5만 원", "b2", ["bf", "coworker", "parents"], ["seollal", "grad"],
     "자동 장우산", "stone", ["navy", "black", "charcoal"], "umbrella"),

    # ── b3 (5~10만 원) ──
    ("earbuds-bt", "디지털", "무선 블루투스 이어폰",
     "통화·운동에 두루 쓰는 무선 이어폰. 배터리 사용 시간과 방수 등급을 확인하세요.",
     "5~8만 원", "b3", ["bf", "friend", "coworker", "gf"], ["birthday", "grad"],
     "무선 블루투스 이어폰", "mist", ["white", "black"], "earbuds"),
    ("toothbrush-electric", "그루밍", "전동 칫솔",
     "매일 쓰는 전동 칫솔은 부모님·직장인 모두에게 실용적이에요. 칫솔모 교체 가격도 확인하세요.",
     "5~8만 원", "b3", ["parents", "bf", "friend", "gf"], ["birthday", "seollal"],
     "전동 칫솔", "sage", ["white", "sage", "black"], "toothbrush"),
    ("heating-mat", "리빙", "전기 매트 (싱글)",
     "겨울철 침대·소파에 까는 전기 매트. KC 인증과 온도 조절 단계를 확인하세요.",
     "6~9만 원", "b3", ["parents"], ["seollal", "birthday"],
     "전기 매트", "cream", ["cream", "grey", "brown"], "mat"),
    ("foot-massager", "리빙", "발 마사지기",
     "하루 종일 서 있는 분께 고마운 발 마사지기. 소음과 무게를 확인하면 실패가 적어요.",
     "8~10만 원", "b3", ["parents", "gf", "bf"], ["seollal", "birthday", "anniv"],
     "발 마사지기", "stone", ["ivory", "charcoal"], "footmassager"),
    ("coffee-machine-capsule", "주방·리빙", "캡슐 커피머신",
     "캡슐만 넣으면 간단히 내리는 커피머신. 사용할 캡슐 호환 여부를 먼저 확인하세요.",
     "7~10만 원", "b3", ["parents", "coworker", "friend"], ["birthday", "seollal"],
     "캡슐 커피머신", "cream", ["black", "white", "cream"], "coffeemachine"),
    ("airfryer", "주방·리빙", "에어프라이어 (4~5L)",
     "기름 없이 간편하게 요리하는 에어프라이어. 1~2인용은 4~5L가 적당해요.",
     "6~9만 원", "b3", ["parents", "friend", "gf"], ["seollal", "birthday"],
     "에어프라이어", "stone", ["black", "cream", "white"], "airfryer"),
    ("crossbag-leather-w", "가방", "여성 레더 크로스백",
     "가볍게 메는 레더 크로스백. 휴대폰·지갑·파우치가 들어가는 크기면 충분해요.",
     "6~9만 원", "b3", ["gf", "friend"], ["birthday", "anniv", "grad"],
     "여성 레더 크로스백", "rose", ["black", "camel", "ivory"], "crossbag"),
    ("backpack-daily-w", "가방", "여성 데일리 백팩",
     "노트북·교재를 넣기 좋은 가벼운 백팩. 14인치 수납 여부를 확인하세요.",
     "5~8만 원", "b3", ["gf", "friend"], ["grad", "birthday"],
     "여성 데일리 백팩", "mist", ["black", "ivory", "sage"], "backpack"),
    ("wallet-men-bifold", "지갑", "남성 반지갑 (소가죽)",
     "카드와 지폐를 함께 넣는 반지갑. 무광 소가죽이면 오래 써도 무난해요.",
     "5~7만 원", "b3", ["bf", "parents", "coworker"], ["seollal", "birthday"],
     "남성 소가죽 반지갑", "stone", ["black", "brown", "charcoal"], "wallet"),
    ("sunglasses-uv", "액세서리", "UV 차단 선글라스",
     "자외선을 막아 주는 선글라스. UV400 표시와 착용감이 편한 다리를 확인하세요.",
     "5~8만 원", "b3", ["gf", "bf", "friend"], ["grad", "birthday"],
     "UV 차단 선글라스", "stone", ["black", "brown", "silver"], "sunglasses"),
    ("shaver-electric", "그루밍", "전기 면도기",
     "매일 아침 쓰는 전기 면도기. 충전 시간과 세척 방식(수세척 여부)을 확인하세요.",
     "6~9만 원", "b3", ["bf", "parents"], ["birthday", "seollal"],
     "전기 면도기", "stone", ["black", "silver", "navy"], "shaver"),
    ("hairdryer", "그루밍", "헤어드라이어",
     "매일 머리 말리는 시간을 줄여 주는 헤어드라이어. 소음·무게와 풍량을 확인하세요.",
     "5~8만 원", "b3", ["gf", "parents", "friend"], ["birthday", "seollal"],
     "헤어드라이어", "rose", ["white", "rose", "charcoal"], "dryer"),
    ("perfume-women-50", "프래그런스", "여성 향수 (50ml)",
     "플로럴·머스크 계열의 무난한 여성 향수. 향을 모르면 시트러스·플로럴이 안전해요.",
     "6~9만 원", "b3", ["gf", "friend", "coworker"], ["birthday", "anniv"],
     "여성 향수 50ml", "rose", ["rose", "ivory", "gold"], "perfume"),
    ("keyboard-bt", "디지털", "블루투스 키보드",
     "태블릿·노트북에 연결해 쓰는 무선 키보드. 키 배열과 멀티 페어링을 확인하세요.",
     "5~8만 원", "b3", ["coworker", "bf", "friend"], ["grad", "birthday"],
     "블루투스 키보드", "mist", ["white", "grey", "black"], "keyboard"),
    ("mouse-ergo", "디지털", "무선 인체공학 마우스",
     "손목이 편한 인체공학 무선 마우스. 손 크기에 맞는지 길이를 확인하세요.",
     "5~8만 원", "b3", ["coworker", "bf", "friend"], ["grad", "birthday"],
     "무선 인체공학 마우스", "mist", ["black", "white", "grey"], "mouse"),
    ("vitamin-set", "건강", "종합비타민 선물세트",
     "매일 챙겨 먹는 종합비타민 세트. 원료 함량과 유통기한을 확인하세요.",
     "5~8만 원", "b3", ["parents", "coworker"], ["seollal", "birthday"],
     "종합비타민 선물세트", "sand", ["amber", "gold", "sage"], "vitamin"),
    ("nuts-premium", "건강", "프리미엄 견과류 선물세트",
     "설날·명절에 부담 없이 드리는 견과류 세트. 견과류 함량과 원산지를 확인하세요.",
     "5~8만 원", "b3", ["parents", "coworker"], ["seollal"],
     "프리미엄 견과류 선물세트", "sand", ["brown", "amber", "cream"], "nuts"),
    ("scalp-massager", "뷰티", "두피 마사지기",
     "샴푸할 때 쓰는 두피 마사지기. 방수 여부와 배터리 사용 시간을 확인하세요.",
     "5~8만 원", "b3", ["gf", "parents", "bf"], ["birthday", "anniv", "seollal"],
     "두피 마사지기", "sage", ["sage", "white", "black"], "scalp"),
    ("wallet-women-long", "지갑", "여성 장지갑 (소가죽)",
     "카드·영수증·현금을 한번에 넣는 장지갑. 가방 크기에 맞는지 길이를 확인하세요.",
     "5~8만 원", "b3", ["gf", "parents"], ["birthday", "anniv", "seollal"],
     "여성 장지갑", "sand", ["camel", "black", "rose"], "wallet"),

    # ── b4 (10만 원+) ──
    ("tote-leather", "가방", "가죽 토트백",
     "출근·외출 모두 어울리는 가죽 토트백. 노트북 수납 크기와 무게를 확인하세요.",
     "10~15만 원", "b4", ["gf", "coworker", "friend"], ["birthday", "anniv", "grad"],
     "가죽 토트백", "sand", ["camel", "black", "ivory"], "tote"),
    ("bucketbag", "가방", "버킷백 (소가죽)",
     "데일리로 드는 버킷백. 어깨끈 조절과 안쪽 포켓 수를 확인하세요.",
     "10~15만 원", "b4", ["gf", "friend"], ["birthday", "anniv"],
     "소가죽 버킷백", "rose", ["black", "camel", "ivory"], "bucketbag"),
    ("briefcase-leather", "가방", "가죽 서류가방",
     "취업·승진을 축하할 때 좋은 가죽 서류가방. 15인치 노트북 수납 여부를 확인하세요.",
     "10~15만 원", "b4", ["bf", "coworker", "parents"], ["grad", "birthday"],
     "가죽 서류가방", "stone", ["black", "brown", "navy"], "briefcase"),
    ("crossbag-men-leather", "가방", "남성 가죽 크로스백",
     "가볍게 메는 남성 가죽 크로스백. 수납 크기와 어깨끈 길이를 확인하세요.",
     "10~15만 원", "b4", ["bf", "coworker"], ["birthday", "grad", "anniv"],
     "남성 가죽 크로스백", "stone", ["black", "brown", "charcoal"], "crossbag"),
    ("earbuds-anc", "디지털", "노이즈캔슬링 무선 이어폰",
     "출퇴근·공부에 집중하기 좋은 노이즈캔슬링 이어폰. 배터리 시간과 케이스 크기를 확인하세요.",
     "12~20만 원", "b4", ["bf", "friend", "coworker", "gf"], ["birthday", "grad", "anniv"],
     "노이즈캔슬링 이어폰", "mist", ["white", "black", "silver"], "earbuds"),
    ("headphone-wireless", "디지털", "무선 헤드폰",
     "오래 착용해도 편한 무선 헤드폰. 노이즈캔슬링과 접이식 여부를 확인하세요.",
     "12~20만 원", "b4", ["bf", "friend", "coworker"], ["birthday", "grad"],
     "무선 헤드폰", "stone", ["black", "silver", "ivory"], "headphone"),
    ("smartwatch", "디지털", "스마트워치",
     "운동·알림을 챙기는 스마트워치. 사용 중인 휴대폰과의 호환을 먼저 확인하세요.",
     "15~25만 원", "b4", ["bf", "coworker", "parents", "gf"], ["birthday", "grad", "anniv"],
     "스마트워치", "mist", ["black", "silver", "rose"], "watch-square"),
    ("perfume-signature", "프래그런스", "시그니처 향수 (100ml)",
     "기념일·생일에 '제대로 된' 향수 선물. 좋아하는 향을 알고 있을 때 고르세요.",
     "10~15만 원", "b4", ["gf", "bf"], ["birthday", "anniv"],
     "시그니처 향수 100ml", "rose", ["gold", "ivory", "rose"], "perfume"),
    ("earring-gold14k", "주얼리", "14K 골드 귀걸이",
     "작고 단정한 14K 귀걸이는 기념일 선물로 오래 남아요. 각인·반품 조건을 확인하세요.",
     "10~15만 원", "b4", ["gf"], ["birthday", "anniv"],
     "14K 골드 귀걸이", "rose", ["gold", "white"], "earring"),
    ("necklace-gold14k", "주얼리", "14K 골드 목걸이",
     "얇은 체인의 14K 목걸이는 데일리로 착용하기 좋아요. 길이 조절 여부를 확인하세요.",
     "12~20만 원", "b4", ["gf"], ["birthday", "anniv", "grad"],
     "14K 골드 목걸이", "rose", ["gold", "white"], "necklace"),
    ("bracelet-silver", "주얼리", "925 실버 팔찌",
     "은은한 실버 팔찌는 커플·우정 선물로도 무난해요. 굵기와 길이를 확인하세요.",
     "10~15만 원", "b4", ["gf", "friend", "bf"], ["birthday", "anniv", "grad"],
     "925 실버 팔찌", "mist", ["silver", "white"], "bracelet"),
    ("shaver-premium", "그루밍", "프리미엄 전동 면도기",
     "교체 시기가 된 남성에게 좋은 프리미엄 전동 면도기. 수세척·충전 방식과 보증 기간을 확인하세요.",
     "12~18만 원", "b4", ["bf", "parents"], ["birthday", "seollal"],
     "프리미엄 전동 면도기", "stone", ["black", "silver"], "shaver"),
    ("watch-women-metal", "시계", "여성 메탈 손목시계",
     "화이트 다이얼과 메탈 밴드의 여성 시계. 손목 둘레 조절 여부를 확인하세요.",
     "10~15만 원", "b4", ["gf", "coworker"], ["birthday", "anniv", "grad"],
     "여성 메탈 손목시계", "cream", ["silver", "rose", "white"], "watch"),
    ("suitcase-cabin", "여행", "기내용 캐리어 (20인치)",
     "졸업 여행·출장에 좋은 기내용 캐리어. 무게와 바퀴 소음을 확인하세요.",
     "10~15만 원", "b4", ["gf", "friend", "bf", "coworker"], ["grad", "birthday", "anniv"],
     "기내용 캐리어", "mist", ["black", "silver", "ivory"], "suitcase"),
    ("airpurifier-mini", "리빙", "미니 공기청정기",
     "책상·침실에 두는 미니 공기청정기. 적용 면적과 필터 교체 비용을 확인하세요.",
     "10~15만 원", "b4", ["parents", "coworker"], ["seollal", "birthday"],
     "미니 공기청정기", "sage", ["white", "grey"], "airpurifier"),
    ("hanwoo-set", "건강", "한우 등심 선물세트",
     "설날·명절 부모님께 드리는 한우 세트. 원산지·등급 표기와 배송 포장을 확인하세요.",
     "10~15만 원", "b4", ["parents"], ["seollal", "birthday"],
     "한우 등심 선물세트", "sand", ["burgundy", "gold"], "giftbox"),
    ("bedding-set", "홈리빙", "극세사 차렵이불 세트",
     "겨울~초봄 침구를 새로 갈아 주는 차렵이불 세트. 침대 사이즈와 이불 솜량을 확인하세요.",
     "10~15만 원", "b4", ["parents", "friend"], ["seollal", "birthday"],
     "차렵이불 세트", "cream", ["cream", "grey", "ivory"], "bed"),
    ("projector-mini", "디지털", "미니 빔프로젝터",
     "방에서 영화를 보는 미니 프로젝터. 밝기(안시)와 HD 지원 여부를 확인하세요.",
     "10~20만 원", "b4", ["bf", "friend", "coworker"], ["birthday", "grad"],
     "미니 빔프로젝터", "mist", ["white", "grey", "black"], "projector"),
    ("couple-ring", "주얼리", "925 실버 커플링",
     "커플·기념일 선물로 무난한 실버 커플링. 호수 측정과 각인 옵션을 확인하세요.",
     "10~15만 원", "b4", ["gf", "bf"], ["anniv", "birthday"],
     "실버 커플링", "rose", ["silver", "gold"], "ring"),

    # ── b4 (10만 원+) +2 보충: 19 → 21 맞춤 ──
    ("cushion-massager", "리빙", "안마 쿠션",
     "의자·소파에 기대어 쓰는 안마 쿠션. 부모님·오래 앉아 일하는 분께 실용적이에요.",
     "10~15만 원", "b4", ["parents", "bf"], ["seollal", "birthday"],
     "안마 쿠션", "cream", ["grey", "cream"], "massager"),
    ("redginseng-concentrate", "건강", "홍삼 농축액 선물세트",
     "스틱형과 다른 홍삼 농축액 세트. 원료·함량 표기와 섭취 방법을 확인하세요.",
     "10~15만 원", "b4", ["parents"], ["seollal", "birthday"],
     "홍삼 농축액 선물세트", "sand", ["burgundy", "gold"], "sachet"),
]

FAQ = [
    ("선물 포장과 로켓배송은 어떻게 확인하나요?",
     "상품 페이지의 '로켓배송' 표시와 도착 예정일을 먼저 확인하고, 선물 포장 옵션(선물 포장·메시지 카드)이 있는 상품인지도 함께 보세요. 포장 옵션이 없는 상품은 판매처에 문의하거나 메시지 카드를 직접 준비하는 편이 안전합니다. 배송 기한이 정해진 선물은 하루 이틀 여유를 두고 주문하세요."),
    ("예산대별로는 무엇을 고르면 되나요?",
     "3만 원 이하: 양말·장갑·핸드크림·비니처럼 자주 쓰고 사이즈·취향 부담이 적은 것. 3~5만 원: 머플러·카드지갑·실버 목걸이·미니 향수처럼 '제대로 된 선물' 느낌이 나는 기본템. 5~10만 원: 가죽 시계·백팩·로퍼처럼 오래 쓰는 물건. 10만 원+: 미니 크로스백·메탈 시계·캐시미어 100%처럼 기념일·중요한 날에 어울리는 선물이 좋습니다."),
    ("실패 확률을 낮추려면 어떻게 하나요?",
     "사이즈나 취향을 모르면 의류·신발보다 머플러·지갑·무향 또는 시트러스 계열의 미니 향수 세트·핸드크림처럼 범용 아이템을 고르세요. 이미 가진 물건이 겹칠 수 있으니 블랙·차콜·카멜·아이보리 같은 무난한 색을 우선하고, 교환 가능 여부도 함께 확인해 두면 좋습니다."),
    ("'쿠팡에서 보기' 버튼은 어떤 링크인가요?",
     "각 버튼은 특정 상품이 아니라 카테고리 검색 결과로 연결되는 쿠팡 파트너스 추적 링크입니다. 요즘룩은 상품을 직접 판매하지 않으며, 링크를 통해 구매가 이루어지면 일정액의 수수료를 제공받습니다. 가격·재고·배송 조건은 쿠팡에서 확인하세요."),
]


def tags_html(g):
    _, _, _, _, _, _, tos, occs, _, _, _, _ = g
    lis = []
    for t in TO_ORDER:
        if t in tos:
            lis.append('<li class="gt-to">' + escape(TO_LABEL[t]) + "</li>")
    for o in OCC_ORDER:
        if o in occs:
            lis.append('<li class="gt-oc">' + escape(OCC_LABEL[o]) + "</li>")
    return "".join(lis)


def card_html(i, g):
    gid, kicker, name, why, price, budget, tos, occs, query, tone, chips, icon = g
    href = escape(coupang_url(query))
    to_attr = " ".join(t for t in TO_ORDER if t in tos)
    occ_attr = " ".join(o for o in OCC_ORDER if o in occs)
    return f'''<article class="gift-card" id="gift-{gid}" data-id="{gid}" data-to="{to_attr}" data-budget="{budget}" data-occasion="{occ_attr}">
  <div class="gift-tile tone-{tone}">
    <img class="gift-photo" src="/assets/gift-img/{gid}.jpg?v=1" alt="{escape(name)}" loading="lazy" decoding="async" width="800" height="800">
    <span class="gift-index" aria-hidden="true">{i:02d}</span>
  </div>
  <div class="gift-body">
    <p class="gift-kicker">{escape(kicker)}</p>
    <h3 class="gift-name">{escape(name)}</h3>
    <p class="gift-why">{escape(why)}</p>
    <p class="gift-price"><span>적정 가격대</span>{escape(price)}</p>
    <ul class="gift-tags" aria-label="어울리는 대상과 상황">{tags_html(g)}</ul>
    <div class="gift-actions">
      <a class="gift-buy" href="{href}" target="_blank" rel="sponsored noopener" aria-label="쿠팡에서 {escape(name)} 검색 결과 보기 (새 탭 · 쿠팡 파트너스)">쿠팡에서 보기 <span aria-hidden="true">→</span></a>
      <button class="gift-share" type="button" data-gift-share="{gid}" aria-label="{escape(name)} 공유 링크 복사">공유 링크</button>
    </div>
  </div>
</article>'''


CHIP_COLORS = {"camel", "ivory", "white", "cream", "oat", "charcoal", "black", "navy", "grey",
               "brown", "cocoa", "sage", "rose", "silver", "amber", "sky", "burgundy", "gold"}
TONES = {"cream", "sand", "sage", "mist", "rose", "stone"}


def price_band(price):
    import re
    nums = [float(x) for x in re.findall(r"[0-9]+(?:\.[0-9]+)?", price)]
    assert nums, price
    return min(nums), max(nums)


def validate_gifts():
    """확장 기준 강제: 총 85~100종 · 대상 5 / 예산 4 / 상황 4 모두 ≥ 20종 · id·품목·검색어 중복 0 · 가격대=예산 구간."""
    from collections import Counter
    n = len(GIFTS)
    assert 85 <= n <= 100, "gift count %d not in 85..100" % n
    assert len({g[0] for g in GIFTS}) == n, "duplicate gift id"
    assert len({g[2] for g in GIFTS}) == n, "duplicate gift name"
    assert len({g[8] for g in GIFTS}) == n, "duplicate gift query"
    for g in GIFTS:
        gid, kicker, name, why, price, budget, tos, occs, query, tone, chips, icon = g
        assert budget in BUDGET_LABEL, gid
        assert tone in TONES, (gid, tone)
        assert icon in ICONS, (gid, icon)
        assert tos and all(t in TO_LABEL for t in tos) and len(set(tos)) == len(tos), gid
        assert occs and all(o in OCC_LABEL for o in occs) and len(set(occs)) == len(occs), gid
        assert 1 <= len(chips) <= 3 and all(c in CHIP_COLORS for c in chips), gid
        assert kicker and name and why and query, gid
        lo, hi = price_band(price)
        if budget == "b1":
            assert hi <= 3, (gid, price, budget)
        elif budget == "b2":
            assert lo >= 3 and hi <= 5, (gid, price, budget)
        elif budget == "b3":
            assert lo >= 5 and hi <= 10, (gid, price, budget)
        elif budget == "b4":
            assert lo >= 10, (gid, price, budget)
    to_c = Counter(t for g in GIFTS for t in g[6])
    bud_c = Counter(g[5] for g in GIFTS)
    occ_c = Counter(o for g in GIFTS for o in g[7])
    for t in TO_ORDER:
        assert to_c[t] >= 20, ("target below 20", t, to_c[t])
    for b in ("b1", "b2", "b3", "b4"):
        assert bud_c[b] >= 20, ("budget below 20", b, bud_c[b])
    for o in OCC_ORDER:
        assert occ_c[o] >= 20, ("occasion below 20", o, occ_c[o])
    return {"total": n, "to": dict(to_c), "budget": dict(bud_c), "occ": dict(occ_c)}


def build():
    stats = validate_gifts()
    cards = "\n".join(card_html(i + 1, g) for i, g in enumerate(GIFTS))
    faq_html = "\n".join(
        '  <details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (escape(q), escape(a))
        for q, a in FAQ)

    import json
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "name": "실패 적은 선물 추천 %d종 — 대상·예산·상황별" % stats["total"], "url": PAGE_URL, "inLanguage": "ko",
             "description": META_DESC, "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": "요즘룩 (YOZM LOOK)"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "요즘룩", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "선물 추천", "item": PAGE_URL}]},
            {"@type": "ItemList", "name": "실패 적은 선물 추천 %d종" % stats["total"], "numberOfItems": stats["total"],
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g[2]} for i, g in enumerate(GIFTS)]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
        ],
    }
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":"))

    html = HTML_TEMPLATE.replace("{{CARDS}}", cards).replace("{{FAQ}}", faq_html).replace("{{LD}}", ld_json)
    html = html.replace("{{SHORTCUTS}}", hub_shortcuts_html())
    html = html.replace("{{TITLE}}", escape(TITLE)).replace("{{DESC}}", escape(META_DESC)).replace("{{KW}}", escape(KEYWORDS))
    html = html.replace("{{TOTAL}}", str(stats["total"]))
    for b in BANNED_TEXT:
        assert b.lower() not in html.lower(), ("banned", b)
    assert ' style="' not in html and "<style" not in html, "inline style"
    assert html.count("lptag=AF8094267") == stats["total"], "hub lptag count"
    assert html.count('rel="sponsored noopener"') == stats["total"], "hub rel count"
    out_dir = os.path.join(ROOT, "gift")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "index.html")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote", out, len(html), "chars ·", len(GIFTS), "cards")
    print("gift stats:", stats)
    build_landings()


N_TOTAL = len(GIFTS)
TITLE = f"선물 추천 {N_TOTAL}종 — 여친·남친·부모님·친구·직장동료·예산별 | 요즘룩 (YOZM LOOK)"
META_DESC = (f"여친·남친·부모님·친구·직장동료에게 줄 실패 적은 선물 {N_TOTAL}종을 대상·예산(3만 원 이하·3~5만 원·5~10만 원·10만 원+)·"
             "상황(생일·기념일·설날(2월)·졸업/입학)별로 골라 보세요. 캐시미어 머플러, 가죽 카드지갑, 미니 크로스백, 실버 목걸이, "
             "니트 장갑, 핸드크림 세트, 보온 텀블러까지 추천 이유와 적정 가격대를 함께 정리했습니다.")
KEYWORDS = ("선물 추천, 선물 고르기, 여친 선물, 남친 선물, 부모님 선물, 친구 선물, 직장동료 선물, 설날 선물, 생일 선물, 기념일 선물, "
            "졸업 선물, 입학 선물, 3만원 이하 선물, 가성비 선물, 캐시미어 머플러, 가죽 카드지갑, 미니 크로스백, 실버 목걸이, 핸드크림 세트")

HTML_TEMPLATE = '''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{TITLE}}</title>
<meta name="description" content="{{DESC}}">
<meta name="keywords" content="{{KW}}">
<link rel="canonical" href="https://yozmlook.com/gift/">
<meta property="og:type" content="website">
<meta property="og:site_name" content="요즘룩 (YOZM LOOK)">
<meta property="og:title" content="{{TITLE}}">
<meta property="og:description" content="{{DESC}}">
<meta property="og:url" content="https://yozmlook.com/gift/">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{{TITLE}}">
<meta name="twitter:description" content="{{DESC}}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg?v=28" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v=28">
<link rel="stylesheet" href="/assets/gift.css?v=3">
<script src="/assets/config.js?v=28" defer></script>
<script src="/assets/app.js?v=28" defer></script>
<script src="/assets/gift.js?v=1" defer></script>
<script src="/assets/counter.js?v=28" defer></script>
<script src="/assets/ga4.js" defer></script>
<script type="application/ld+json">{{LD}}</script>
</head>
<body>
<a class="skip-link" href="#gift-list">본문으로 건너뛰기</a>

<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="요즘룩 홈">
      <span class="brand-word">YOZM LOOK</span>
      <span class="brand-ko">요즘룩</span>
    </a>
    <nav class="site-nav" aria-label="주요 메뉴">
      <a href="/#lookbook">LOOK</a>
      <a href="/size-guide/">SIZE</a>
      <a href="/gift/" aria-current="page">GIFT</a>
      <a href="/about/">INFO</a>
    </nav>
    <a class="size-pill" href="/#info">내 사이즈</a>
  </div>
</header>

<main id="main">
  <!-- 쿠팡 파트너스 대가성 문구 — 페이지 첫 부분(상품 카드 목록보다 위) · 2024년 12월 개정 공정위 지침 -->
  <section class="affiliate-bar" id="affiliate-bar" aria-label="쿠팡 파트너스 수수료 안내">
    <div class="wrap affiliate-bar-inner">
      <p class="affiliate-bar-text" id="affiliate-disclosure-top">이 페이지는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
    </div>
  </section>

  <div class="wrap page-head gift-head">
    <p class="overline">GIFT GUIDE</p>
    <h1>실패 적은 선물 추천 {{TOTAL}}종</h1>
    <p>누구에게 줄지, 얼마를 쓸지, 어떤 날인지 세 가지만 고르면 됩니다. 겨울~초봄과 설날(2월)·졸업·입학 시즌에 맞춘 실용적인 선물 {{TOTAL}}종을 대상·예산·상황별로 정리했습니다. 가격대는 시중 판매가를 참고한 대략의 범위입니다.</p>
    <p class="gift-meta">선물 카테고리 {{TOTAL}}종 · 대상 5가지 · 예산 4구간 · 상황 4가지 · 특정 상품이 아닌 카테고리 검색으로 연결</p>
  </div>

  <section class="gift-filter" aria-label="선물 필터">
    <div class="wrap gift-filter-inner">
      <div class="gfgroup" role="group" aria-label="대상 필터">
        <span class="fgroup-label">대상</span>
        <div class="pills">
          <button class="pill is-active" type="button" data-gk="to" data-gv="all" aria-pressed="true">전체</button>
          <button class="pill" type="button" data-gk="to" data-gv="gf" aria-pressed="false">여친</button>
          <button class="pill" type="button" data-gk="to" data-gv="bf" aria-pressed="false">남친</button>
          <button class="pill" type="button" data-gk="to" data-gv="parents" aria-pressed="false">부모님</button>
          <button class="pill" type="button" data-gk="to" data-gv="friend" aria-pressed="false">친구</button>
          <button class="pill" type="button" data-gk="to" data-gv="coworker" aria-pressed="false">직장동료</button>
        </div>
      </div>
      <div class="gfgroup" role="group" aria-label="예산 필터">
        <span class="fgroup-label">예산</span>
        <div class="pills">
          <button class="pill is-active" type="button" data-gk="budget" data-gv="all" aria-pressed="true">전체</button>
          <button class="pill" type="button" data-gk="budget" data-gv="b1" aria-pressed="false">3만 원 이하</button>
          <button class="pill" type="button" data-gk="budget" data-gv="b2" aria-pressed="false">3~5만 원</button>
          <button class="pill" type="button" data-gk="budget" data-gv="b3" aria-pressed="false">5~10만 원</button>
          <button class="pill" type="button" data-gk="budget" data-gv="b4" aria-pressed="false">10만 원+</button>
        </div>
      </div>
      <div class="gfgroup" role="group" aria-label="상황 필터">
        <span class="fgroup-label">상황</span>
        <div class="pills">
          <button class="pill is-active" type="button" data-gk="occ" data-gv="all" aria-pressed="true">전체</button>
          <button class="pill" type="button" data-gk="occ" data-gv="birthday" aria-pressed="false">생일</button>
          <button class="pill" type="button" data-gk="occ" data-gv="anniv" aria-pressed="false">기념일</button>
          <button class="pill" type="button" data-gk="occ" data-gv="seollal" aria-pressed="false">설날(2월)</button>
          <button class="pill" type="button" data-gk="occ" data-gv="grad" aria-pressed="false">졸업/입학</button>
        </div>
      </div>
      <span class="filter-count gift-count" id="gift-count" aria-live="polite">{{TOTAL}}개 중 {{TOTAL}}개</span>
      <p class="gift-guide"><strong>안내</strong> · [쿠팡에서 보기]는 특정 상품이 아니라 카테고리 검색 결과로 연결되는 쿠팡 파트너스 추적 링크입니다. 실제 가격·할인·재고·배송·포장 옵션은 쿠팡에서 확인하세요.</p>
    </div>
  </section>

  <section class="gift-list wrap" id="gift-list" aria-label="선물 추천 목록">
    <div class="gift-grid" id="gift-grid">
{{CARDS}}
    </div>
    <p class="gift-empty" id="gift-empty" hidden>조건에 맞는 선물이 없어요. 대상·예산·상황 중 하나를 ‘전체’로 바꿔 보세요.</p>
    <p class="gift-note">적정 가격대는 시중 판매가를 참고한 대략의 범위이며 판매처·시즌에 따라 달라질 수 있습니다. 카드의 상품 컷은 AI로 생성한 연출용 스튜디오 이미지이며 실제 판매 상품·색상과 다를 수 있습니다. 요즘룩은 특정 상품의 재고·가격을 보증하지 않습니다.</p>
  </section>

{{SHORTCUTS}}

  <section class="gift-faq wrap" id="faq" aria-label="선물 추천 자주 묻는 질문">
    <h2>선물 고르기 전에 자주 묻는 질문</h2>
    <div class="gift-faq-list">
{{FAQ}}
    </div>
    <div class="cta-row">
      <a class="btn-primary" href="/#lookbook">요즘룩 룩북 보기 <span aria-hidden="true">→</span></a>
      <a class="btn-ghost" href="/size-guide/">사이즈 가이드</a>
      <a class="btn-ghost" href="/about/">요즘룩 소개</a>
    </div>
  </section>
</main>

<footer class="site-footer">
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
      <a href="/collections/20s-women-winter-date/">20대 여자 겨울 데이트룩</a>
      <a href="/collections/30s-men-office/">30대 남자 출근 코디</a>
      <a href="/collections/20s-men-daily/">20대 남자 데일리 캐주얼</a>
      <a href="/collections/30s-women-business/">30대 여자 오피스룩·하객룩</a>
      <a href="/collections/10s-student-winter/">10대 중·고등학생 겨울 사복</a>
      <a href="/collections/40s-modern-daily/">40대 모던·미니멀 데일리</a>
    </nav>
    <p class="footer-note">이 페이지는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
    <p class="footer-note">브랜드명·상표는 각 소유자의 자산이며, 브랜드 공식 사진·로고는 사용하지 않습니다. 선물 추천 카드의 상품 컷은 AI로 생성한 연출용 스튜디오 이미지이며 실제 판매 상품·색상과 다를 수 있습니다. 가격대는 시중 판매가를 참고한 대략의 범위입니다. 필터 선택은 서버로 전송되지 않고 브라우저 주소(URL)에만 반영됩니다.</p>
    <p class="footer-copy">© 2026 요즘룩 (YOZM LOOK). All rights reserved.</p>
    <p class="footer-count" id="site-counter" data-site="yozmlook"></p>
  </div>
</footer>

<div class="toast" id="toast" role="status" aria-live="polite"></div>
</body>
</html>
'''

# ── 롱테일 랜딩(대상·예산·상황·복합) 생성 (v29 · 2026-12-31) ──────────────────────────
from _gift_landings import LANDINGS, GROUP_LABEL

GROUP_ORDER = ["to", "budget", "occ", "combo"]
GROUP_TITLE = {"to": "대상별 선물", "budget": "예산별 선물", "occ": "상황별 선물", "combo": "상황·예산 복합 선물"}
AFFILIATE_TEXT = "이 페이지는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
BANNED_TEXT = ["musin" + "sa", "무" + "신사", "29" + "cm", "wisestar", "hello@", "mailto:", "현규", "더존", "dujon"]


def match_gifts(m):
    """랜딩 조건(match)에 맞는 GIFTS만 고른다(대상·예산·상황은 any-of, ids는 지정 목록)."""
    out = []
    for g in GIFTS:
        if "ids" in m and g[0] not in m["ids"]:
            continue
        if "to" in m and not any(t in g[6] for t in m["to"]):
            continue
        if "budget" in m and g[5] not in m["budget"]:
            continue
        if "occ" in m and not any(o in g[7] for o in m["occ"]):
            continue
        out.append(g)
    return out


def fill_n(text, n):
    return text.replace("{n}", str(n))


def hub_shortcuts_html():
    by = {k: [L for L in LANDINGS if L["group"] == k] for k in GROUP_ORDER}
    blocks = []
    for k in GROUP_ORDER:
        items = "".join('<li><a href="/gift/%s/">%s</a></li>' % (escape(L["slug"]), escape(L["label"])) for L in by[k])
        blocks.append('      <div class="gift-shortcut-group">\n        <h3>%s</h3>\n        <ul class="gift-shortcut-list">%s</ul>\n      </div>'
                      % (escape(GROUP_TITLE[k]), items))
    return ('  <section class="gift-shortcuts wrap" id="gift-shortcuts" aria-label="상황·예산·대상별 선물 바로가기">\n'
            '    <h2>상황·예산·대상별 바로가기</h2>\n'
            '    <p class="gift-shortcuts-desc">위 필터 대신 자주 찾는 조건별로 정리한 선물 페이지로 바로 이동할 수 있어요. 각 페이지에는 그 조건에 맞는 선물 카드와 고르는 팁만 모았습니다.</p>\n'
            '    <div class="gift-shortcut-groups">\n' + "\n".join(blocks) + '\n    </div>\n  </section>\n')


LANDING_TEMPLATE = '''<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{TITLE}}</title>
<meta name="description" content="{{DESC}}">
<meta name="keywords" content="{{KW}}">
<link rel="canonical" href="{{URL}}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="요즘룩 (YOZM LOOK)">
<meta property="og:title" content="{{TITLE}}">
<meta property="og:description" content="{{DESC}}">
<meta property="og:url" content="{{URL}}">
<meta property="og:locale" content="ko_KR">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{{TITLE}}">
<meta name="twitter:description" content="{{DESC}}">
<meta name="theme-color" content="#ffffff">
<link rel="icon" href="/favicon.svg?v=28" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="stylesheet" href="/assets/style.css?v=28">
<link rel="stylesheet" href="/assets/gift.css?v=3">
<script src="/assets/gift.js?v=1" defer></script>
<script src="/assets/counter.js?v=28" defer></script>
<script src="/assets/ga4.js" defer></script>
<script type="application/ld+json">{{LD}}</script>
</head>
<body>
<a class="skip-link" href="#gift-list">본문으로 건너뛰기</a>

<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="/" aria-label="요즘룩 홈">
      <span class="brand-word">YOZM LOOK</span>
      <span class="brand-ko">요즘룩</span>
    </a>
    <nav class="site-nav" aria-label="주요 메뉴">
      <a href="/#lookbook">LOOK</a>
      <a href="/size-guide/">SIZE</a>
      <a href="/gift/" aria-current="page">GIFT</a>
      <a href="/about/">INFO</a>
    </nav>
    <a class="size-pill" href="/#info">내 사이즈</a>
  </div>
</header>

<main id="main">
  <!-- 쿠팡 파트너스 대가성 문구 — 페이지 첫 부분(상품 카드 목록보다 위) · 2024년 12월 개정 공정위 지침 -->
  <section class="affiliate-bar" id="affiliate-bar" aria-label="쿠팡 파트너스 수수료 안내">
    <div class="wrap affiliate-bar-inner">
      <p class="affiliate-bar-text" id="affiliate-disclosure-top">{{AFF}}</p>
    </div>
  </section>

  <nav class="wrap gift-crumbs" aria-label="위치 안내">
    <ol>
      <li><a href="/">요즘룩</a></li>
      <li><a href="/gift/">선물 추천</a></li>
      <li aria-current="page">{{H1}}</li>
    </ol>
  </nav>

  <div class="wrap page-head gift-head gift-lt-head">
    <p class="overline">GIFT GUIDE · {{GROUP}}</p>
    <h1>{{H1}}</h1>
{{LEAD}}
    <p class="gift-meta">{{COND}} · 조건에 맞는 선물 {{N}}종 · 가격대는 시중 판매가를 참고한 대략의 범위</p>
    <div class="gift-lt-cta">
      <a class="btn-primary" href="/gift/">전체 선물 보기 <span aria-hidden="true">→</span></a>
      <a class="btn-ghost" href="/gift/?{{FILTER_Q}}">같은 조건으로 {{TOTAL}}종 필터 보기</a>
    </div>
  </div>

  <section class="gift-list wrap" id="gift-list" aria-label="{{H1}} 목록">
    <div class="gift-grid" id="gift-grid">
{{CARDS}}
    </div>
    <p class="gift-note">적정 가격대는 시중 판매가를 참고한 대략의 범위이며 판매처·시즌에 따라 달라질 수 있습니다. 카드의 상품 컷은 AI로 생성한 연출용 스튜디오 이미지이며 실제 판매 상품·색상과 다를 수 있습니다. 요즘룩은 특정 상품의 재고·가격을 보증하지 않습니다. [쿠팡에서 보기]는 특정 상품이 아니라 카테고리 검색 결과로 연결되는 쿠팡 파트너스 추적 링크입니다.</p>
  </section>

  <section class="gift-tips wrap" id="tips" aria-label="{{H1}} 고르는 팁">
    <h2>{{H1}} 고르는 팁</h2>
    <ol class="gift-tips-list">
{{TIPS}}
    </ol>
  </section>

  <section class="gift-faq wrap" id="faq" aria-label="{{H1}} 자주 묻는 질문">
    <h2>{{H1}} 자주 묻는 질문</h2>
    <div class="gift-faq-list">
{{FAQ}}
    </div>
  </section>

  <section class="gift-related wrap" aria-label="다른 선물 추천">
    <h2>다른 선물 추천도 함께 보세요</h2>
    <nav class="gift-related-links" aria-label="관련 선물 페이지">
{{RELATED}}
      <a href="/gift/">선물 추천 {{TOTAL}}종 전체 보기</a>
    </nav>
    <div class="cta-row">
      <a class="btn-primary" href="/gift/">전체 선물 보기 <span aria-hidden="true">→</span></a>
      <a class="btn-ghost" href="/#lookbook">요즘룩 룩북 보기</a>
      <a class="btn-ghost" href="/size-guide/">사이즈 가이드</a>
    </div>
  </section>
</main>

<footer class="site-footer">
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
    <p class="footer-note">이 페이지는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>
    <p class="footer-note">브랜드명·상표는 각 소유자의 자산이며, 브랜드 공식 사진·로고는 사용하지 않습니다. 선물 추천 카드의 상품 컷은 AI로 생성한 연출용 스튜디오 이미지이며 실제 판매 상품·색상과 다를 수 있습니다. 가격대는 시중 판매가를 참고한 대략의 범위입니다.</p>
    <p class="footer-copy">© 2026 요즘룩 (YOZM LOOK). All rights reserved.</p>
    <p class="footer-count" id="site-counter" data-site="yozmlook"></p>
  </div>
</footer>

<div class="toast" id="toast" role="status" aria-live="polite"></div>
</body>
</html>
'''


def landing_html(L):
    import json
    cards_g = match_gifts(L["match"])
    n = len(cards_g)
    slug = L["slug"]
    url = SITE + "/gift/" + slug + "/"
    title = fill_n(L["title"], n)
    h1 = fill_n(L["h1"], n)
    desc = fill_n(L["desc"], n)
    kw = fill_n(L["kw"], n)
    lead_html = "\n".join("    <p class=\"gift-lt-lead\">%s</p>" % escape(fill_n(p, n)) for p in L["lead"])
    tips_html = "\n".join("      <li><h3>%s</h3><p>%s</p></li>" % (escape(fill_n(h, n)), escape(fill_n(b, n))) for h, b in L["tips"])
    faq_items = [(fill_n(q, n), fill_n(a, n)) for q, a in L["faq"]]
    faq_html = "\n".join('      <details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (escape(q), escape(a)) for q, a in faq_items)
    by_slug = {x["slug"]: x for x in LANDINGS}
    related = "\n".join('      <a href="/gift/%s/">%s</a>' % (escape(r), escape(by_slug[r]["label"])) for r in L["related"])
    cards = "\n".join(card_html(i + 1, g) for i, g in enumerate(cards_g))
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "name": h1, "url": url, "inLanguage": "ko", "description": desc,
             "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": "요즘룩 (YOZM LOOK)"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "요즘룩", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "선물 추천", "item": SITE + "/gift/"},
                {"@type": "ListItem", "position": 3, "name": h1, "item": url}]},
            {"@type": "ItemList", "name": h1 + " 선물 목록", "numberOfItems": n,
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": g[2]} for i, g in enumerate(cards_g)]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq_items]},
        ],
    }
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":"))
    html = LANDING_TEMPLATE
    for k, v in (("{{TITLE}}", escape(title)), ("{{DESC}}", escape(desc)), ("{{KW}}", escape(kw)),
                 ("{{URL}}", escape(url)), ("{{H1}}", escape(h1)), ("{{GROUP}}", escape(GROUP_TITLE[L["group"]])),
                 ("{{LEAD}}", lead_html), ("{{COND}}", escape(fill_n(L["cond"], n))), ("{{N}}", str(n)),
                 ("{{TOTAL}}", str(len(GIFTS))),
                 ("{{FILTER_Q}}", escape(L["filter_q"])), ("{{CARDS}}", cards), ("{{TIPS}}", tips_html),
                 ("{{FAQ}}", faq_html), ("{{RELATED}}", related), ("{{AFF}}", escape(AFFILIATE_TEXT)), ("{{LD}}", ld_json)):
        html = html.replace(k, v)
    return html, n, cards_g


def build_landings():
    slugs = [L["slug"] for L in LANDINGS]
    assert len(slugs) == len(set(slugs)), "duplicate landing slug"
    assert 16 <= len(slugs) <= 20, len(slugs)
    for key in ("title", "h1", "desc", "kw"):
        vals = [L[key] for L in LANDINGS]
        assert len(vals) == len(set(vals)), "duplicate " + key
    for key, sub in (("faq", 0), ("tips", 0), ("lead", None)):
        vals = []
        for L in LANDINGS:
            for item in L[key]:
                vals.append(item if sub is None else item[sub])
        assert len(vals) == len(set(vals)), "duplicate " + key
    hub_faq_q = set(q for q, _ in FAQ)
    assert not (hub_faq_q & set(q for L in LANDINGS for q, _ in L["faq"])), "faq collides with hub"
    total_cards = 0
    for L in LANDINGS:
        cards_g = match_gifts(L["match"])
        assert len(cards_g) >= 3, "%s has %d cards (<3)" % (L["slug"], len(cards_g))
        assert L["slug"] not in L["related"] and all(r in slugs for r in L["related"]), L["slug"] + " related"
        html, n, _ = landing_html(L)
        title = fill_n(L["title"], n)
        desc = fill_n(L["desc"], n)
        assert len(title) <= 80 and 60 <= len(desc) <= 200, (L["slug"], len(title), len(desc))
        low = html.lower()
        for b in BANNED_TEXT:
            assert b.lower() not in low, (L["slug"], b)
        assert html.count('lptag=AF8094267') == n, (L["slug"], "lptag")
        assert html.count('rel="sponsored noopener"') == n, (L["slug"], "rel")
        assert ' style="' not in html, (L["slug"], "inline style")
        out_dir = os.path.join(ROOT, "gift", L["slug"])
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, "index.html")
        with open(out, "w", encoding="utf-8", newline="\n") as f:
            f.write(html)
        total_cards += n
        print("wrote", out, len(html), "chars ·", n, "cards")
    print("landings:", len(LANDINGS), "· cards total", total_cards)


if __name__ == "__main__":
    build()
