# -*- coding: utf-8 -*-
"""/gift/ 선물 추천 페이지 생성기 (2026-12-31)
- 입력: 아래 GIFTS 데이터(선물 카테고리 30종), ICONS(라인 SVG)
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
}

# ── 선물 30종 ────────────────────────────────────────────────────────────────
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
    chip_html = "".join('<i class="chip chip-%s"></i>' % c for c in chips)
    to_attr = " ".join(t for t in TO_ORDER if t in tos)
    occ_attr = " ".join(o for o in OCC_ORDER if o in occs)
    return f'''<article class="gift-card" id="gift-{gid}" data-id="{gid}" data-to="{to_attr}" data-budget="{budget}" data-occasion="{occ_attr}">
  <div class="gift-tile tone-{tone}">
    <span class="gift-index" aria-hidden="true">{i:02d}</span>
    <svg class="gift-icon" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">{ICONS[icon]}</svg>
    <span class="gift-chips" aria-hidden="true">{chip_html}</span>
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


def build():
    cards = "\n".join(card_html(i + 1, g) for i, g in enumerate(GIFTS))
    faq_html = "\n".join(
        '  <details class="faq-item"><summary>%s</summary><p>%s</p></details>' % (escape(q), escape(a))
        for q, a in FAQ)

    import json
    ld = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "name": "실패 적은 선물 추천 30종 — 대상·예산·상황별", "url": PAGE_URL, "inLanguage": "ko",
             "description": META_DESC, "isPartOf": {"@type": "WebSite", "url": SITE + "/", "name": "요즘룩 (YOZM LOOK)"}},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "요즘룩", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "선물 추천", "item": PAGE_URL}]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
        ],
    }
    ld_json = json.dumps(ld, ensure_ascii=False, separators=(",", ":"))

    html = HTML_TEMPLATE.replace("{{CARDS}}", cards).replace("{{FAQ}}", faq_html).replace("{{LD}}", ld_json)
    html = html.replace("{{SHORTCUTS}}", hub_shortcuts_html())
    html = html.replace("{{TITLE}}", escape(TITLE)).replace("{{DESC}}", escape(META_DESC)).replace("{{KW}}", escape(KEYWORDS))
    out_dir = os.path.join(ROOT, "gift")
    os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, "index.html")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(html)
    print("wrote", out, len(html), "chars ·", len(GIFTS), "cards")
    build_landings()


TITLE = "선물 추천 30종 — 여친·남친·부모님·친구·직장동료·예산별 | 요즘룩 (YOZM LOOK)"
META_DESC = ("여친·남친·부모님·친구·직장동료에게 줄 실패 적은 선물 30종을 대상·예산(3만 원 이하·3~5만 원·5~10만 원·10만 원+)·"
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
<link rel="stylesheet" href="/assets/gift.css?v=2">
<script src="/assets/config.js?v=28" defer></script>
<script src="/assets/app.js?v=28" defer></script>
<script src="/assets/gift.js?v=1" defer></script>
<script src="/assets/counter.js?v=28" defer></script>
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
    <h1>실패 적은 선물 추천 30종</h1>
    <p>누구에게 줄지, 얼마를 쓸지, 어떤 날인지 세 가지만 고르면 됩니다. 겨울~초봄과 설날(2월)·졸업·입학 시즌에 맞춘 실용적인 선물 30종을 대상·예산·상황별로 정리했습니다. 가격대는 시중 판매가를 참고한 대략의 범위입니다.</p>
    <p class="gift-meta">선물 카테고리 30종 · 대상 5가지 · 예산 4구간 · 상황 4가지 · 특정 상품이 아닌 카테고리 검색으로 연결</p>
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
      <span class="filter-count gift-count" id="gift-count" aria-live="polite">30개 중 30개</span>
      <p class="gift-guide"><strong>안내</strong> · [쿠팡에서 보기]는 특정 상품이 아니라 카테고리 검색 결과로 연결되는 쿠팡 파트너스 추적 링크입니다. 실제 가격·할인·재고·배송·포장 옵션은 쿠팡에서 확인하세요.</p>
    </div>
  </section>

  <section class="gift-list wrap" id="gift-list" aria-label="선물 추천 목록">
    <div class="gift-grid" id="gift-grid">
{{CARDS}}
    </div>
    <p class="gift-empty" id="gift-empty" hidden>조건에 맞는 선물이 없어요. 대상·예산·상황 중 하나를 ‘전체’로 바꿔 보세요.</p>
    <p class="gift-note">적정 가격대는 시중 판매가를 참고한 대략의 범위이며 판매처·시즌에 따라 달라질 수 있습니다. 카드의 아이콘·컬러 칩은 특정 상품 사진이 아닌 편집용 삽화이며, 요즘룩은 특정 상품의 재고·가격을 보증하지 않습니다.</p>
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
    <p class="footer-note">브랜드명·상표는 각 소유자의 자산이며, 브랜드 공식 사진·로고는 사용하지 않습니다. 선물 추천 카드의 아이콘·컬러 칩은 특정 상품 사진이 아닌 편집용 삽화이며, 가격대는 시중 판매가를 참고한 대략의 범위입니다. 필터 선택은 서버로 전송되지 않고 브라우저 주소(URL)에만 반영됩니다.</p>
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
<link rel="stylesheet" href="/assets/gift.css?v=2">
<script src="/assets/gift.js?v=1" defer></script>
<script src="/assets/counter.js?v=28" defer></script>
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
      <a class="btn-ghost" href="/gift/?{{FILTER_Q}}">같은 조건으로 30종 필터 보기</a>
    </div>
  </div>

  <section class="gift-list wrap" id="gift-list" aria-label="{{H1}} 목록">
    <div class="gift-grid" id="gift-grid">
{{CARDS}}
    </div>
    <p class="gift-note">적정 가격대는 시중 판매가를 참고한 대략의 범위이며 판매처·시즌에 따라 달라질 수 있습니다. 카드의 아이콘·컬러 칩은 특정 상품 사진이 아닌 편집용 삽화이며, 요즘룩은 특정 상품의 재고·가격을 보증하지 않습니다. [쿠팡에서 보기]는 특정 상품이 아니라 카테고리 검색 결과로 연결되는 쿠팡 파트너스 추적 링크입니다.</p>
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
      <a href="/gift/">선물 추천 30종 전체 보기</a>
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
    <p class="footer-note">브랜드명·상표는 각 소유자의 자산이며, 브랜드 공식 사진·로고는 사용하지 않습니다. 선물 추천 카드의 아이콘·컬러 칩은 특정 상품 사진이 아닌 편집용 삽화이며, 가격대는 시중 판매가를 참고한 대략의 범위입니다.</p>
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
