#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요즘룩 Phase 13 카탈로그 빌더 (v5.5 · v20 · 391룩 · 20·30대 100컷 추가 · 2026-12-28)

- 기존 291룩(이미지·제목·상품·엔트리)은 한 글자도 수정·삭제하지 않고 보존한다.
- downloads/lookbook_v11_2030/jpg/{cut_id}.jpg 100컷(20대 여 25 · 30대 여 25 · 20대 남 25 · 30대 남 25,
  5컨셉×5컷)을 v11_ prefix 룩으로 추가한다.
    · site id: v11_{group}_{concept}_{idx} — 남성 gf(남친룩)는 사이트 남성 5번째 컨셉 표기(bf)로 매핑
    · 신규 100컷은 전원 정면/3·4 정면 → 맨 앞 구간에 기존 10대 50컷(t50_)과 교차 배치(라운드로빈)
        front 150 = new100(20/30 · 남/여 균형 라운드로빈) ↔ t50 50(짝수 자리마다) 교차
        이후 기존 241룩(v10 3 + 나머지 238)은 순서 그대로 보존.
- 상품: 기존 검증 풀(catalog_v3.json 291룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건.
  키즈·베이비 전용 상품(베베드피노·탑텐키즈·뉴발란스 키즈·노스페이스 KIDS 미니팩·아토팜 키즈 헤어퍼퓸)은 제외.
  이미지와 다른 부분(색상·소재·실루엣·길이·종류 등)은 각 상품 note에 솔직히 기재한다.
- 실행: python3 _build_p13_catalog.py [--dry] [--review]
"""
import collections
import copy
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sys
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(ROOT))
MAN_PATH = os.path.join(WS, "downloads", "lookbook_v11_2030", "manifest.json")
IMG_SRC = os.path.join(WS, "downloads", "lookbook_v11_2030", "jpg")
CAT = os.path.join(ROOT, "assets", "catalog_v3.json")
LB = os.path.join(ROOT, "assets", "lookbook")

DRY = "--dry" in sys.argv
REVIEW = "--review" in sys.argv

OLD291_SHA256 = "c1db0f9aeea77a7bcf06ddb9e588275f48196ae6de8b1811ab9ded8bdd19816f"
OLD291_IMGS_SHA256 = "09e5dbcddf098bbce22287ef573dbfcb7dfa9ce292e792536f261ceafb0c0d08"

spec = importlib.util.spec_from_file_location("p8", os.path.join(ROOT, "_build_p8_catalog.py"))
p8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p8)

CORE = ["outer", "top", "bottom", "shoes"]
OPT5 = ["accessory", "sunglasses", "bag", "perfume", "belt"]
ALL9 = CORE + OPT5

P13_NOTES = ("Phase 13 (v20 · 20·30대 100컷 · 2026-12-28) 룩 — 예상가는 기존 검증 상품(2026-12-26~28 확인) 기준 정가, "
             "링크는 검증 결과를 함께 표기. 후기는 원사이트 상품 페이지 후기 탭에서 확인.")

CONCEPT_KR = {"daily": "데일리", "minimal": "미니멀", "business": "비즈니스", "classic": "클래식", "gf": "여친룩", "bf": "남친룩"}
CONCEPT_SENTENCE = {
    "daily": "편하게 움직이기 좋은 실루엣으로 출근·외출·주말 나들이에 두루 어울립니다.",
    "minimal": "무지 아이템 중심으로 짝을 맞춰 다른 옷과도 편하게 섞어 입기 좋습니다.",
    "business": "단정한 테일러드 구성으로 오피스·미팅·격식 있는 자리에도 어울립니다.",
    "classic": "트위드·체크·케이블 같은 클래식 아이템으로 단정하고 격식 있는 분위기를 냅니다.",
    "gf": "데이트·카페·산책에 어울리는 여성스럽고 단정한 조합입니다.",
    "bf": "데이트·카페·산책에 어울리는 단정하고 부드러운 남성 조합입니다.",
}
GENDER_KR = {"f": "여성", "m": "남성"}
GENDER_FULL = {"f": "여", "m": "남"}

# 기준 모델(참고 비율 · 가상) — (키, 몸무게, 상의, 하의)
AGE_MODEL = {
    ("f", 20): (164, 46, "S", 25), ("f", 30): (167, 49, "S", 26),
    ("m", 20): (181, 70, "L", 31), ("m", 30): (182, 71, "L", 31),
}


def site_concept(manifest_concept, gender):
    if manifest_concept == "gf" and gender == "m":
        return "bf"
    return manifest_concept


def site_id(cut):
    return "v11_%s_%s_%02d" % (cut["group"], site_concept(cut["concept"], cut["gender"]), cut["idx"])


def _sha(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _dir_sha(d, skip_prefix=None):
    h = hashlib.sha256()
    for fn in sorted(os.listdir(d)):
        if skip_prefix and fn.startswith(skip_prefix):
            continue
        h.update(fn.encode())
        h.update(open(os.path.join(d, fn), "rb").read())
    return h.hexdigest()


# ── 제외 상품 (키즈·베이비 전용) ───────────────────────────────────────────────
EXCLUDE_SUBSTR = ("BEBE DE PINO", "TOPTEN KIDS", "NEW BALANCE KIDS", "BERKELEY PACK MINI", "키즈 헤어 퍼퓸")


def is_excluded(prod):
    txt = (prod["brand"] + " " + prod["model_name"])
    return any(s in txt for s in EXCLUDE_SUBSTR)


# ── 토큰 보강 (영문 상품명·축약 표기) ─────────────────────────────────────────
HINTS = [
    ("Belted Funnel-Neck", {"벨티드", "울", "하프", "코트", "차콜", "싱글"}),
    ("TULIP DOUBLE HALF WOOL COAT", {"더블", "하프", "울", "코트", "브라운"}),
    ("Hoodie double button coat", {"후드", "더블", "코트", "차콜"}),
    ("리데스데일 퀼티드", {"퀼팅", "올리브", "자켓"}),
    ("Glossy Black", {"블랙"}),
    ("시어링 페인터", {"시어링", "버건디", "자켓"}),
    ("울블렌디드 더블 숏자켓", {"울", "더블", "숏", "자켓", "블랙"}),
    ("울블렌디드 반더블 스탠카라 숏코트", {"울", "더블", "숏", "코트", "그레이"}),
    ("논퀼팅 벨티드 하프", {"패딩", "점퍼", "하프", "벨티드", "크림"}),
    ("타이디 맥시 코트", {"롱", "벨티드", "맥시", "코트", "카멜"}),
    ("HALF ZIP-UP RIBBED WOOL SWEATER", {"하프집", "리브", "울", "니트", "카멜"}),
    ("랩스타일 슬리브리스 원피스", {"원피스", "랩", "베이지"}),
    ("투골지 라운드 니트 원피스", {"원피스", "골지", "라운드넥", "니트", "오트밀", "베이지"}),
    ("Tweed H-Line Back Slit Skirt", {"트위드", "H라인", "미디", "슬릿", "블랙"}),
    ("Satin slit skirt", {"새틴", "롱", "미디", "슬릿", "브라운", "모카"}),
    ("MAXI WOOL SKIRT", {"울", "맥시", "플레어", "그레이", "멜란지"}),
    ("Chess Tweed Mini Skirt", {"트위드", "미니", "A라인", "블랙"}),
    ("Satin Slit Long Skirt", {"새틴", "롱", "블랙", "슬릿"}),
    ("SNUG MERMAID LONG SKIRT", {"머메이드", "니트", "롱", "블랙"}),
    ("배럴 다트 데님", {"데님", "팬츠", "와이드", "그레이"}),
    ("VINTAGE WASHED SLIT DENIM SKIRT", {"데님", "롱", "미디", "슬릿", "인디고"}),
    ("see through layered midi skirt", {"시어", "레이어드", "미디", "블랙", "튤"}),
    ("셰퍼드 체크 미니 스커트", {"펜슬"}),
    ("스웨이드 벨티드 미디 스커트", {"A라인", "랩"}),
    ("비건 레더 절개 슬릿 스커트", {"H라인", "미디"}),
    ("우먼즈 신세틱 레더 미니 스커트", {"A라인"}),
    ("COMMON PROJECTS", {"스니커즈", "실버", "블랙"}),
    ("척 70", {"스니커즈", "화이트"}),
    ("2002R", {"스니커즈", "그레이"}),
    ("MR530SG", {"스니커즈", "화이트", "실버"}),
    ("에어 포스 1", {"스니커즈", "화이트"}),
    ("메리 제인", {"메리제인", "블랙"}),
    ("슬라우치 부츠", {"앵클", "부츠", "힐"}),
    ("롱부츠", {"니하이", "롱", "부츠"}),
    ("어그", {"어그", "부츠", "브라운", "미니"}),
    ("첼시 레인 부츠", {"첼시", "레인", "부츠", "블랙"}),
    ("데저트 스웨이드", {"슬립온", "스웨이드", "데저트", "탄"}),
    ("TONI HOBO", {"호보", "숄더", "블랙"}),
    ("TONI MINI", {"미니", "숄더", "블랙"}),
    ("TOTE BROCLE", {"토트"}),
    ("Tanker Shoulder Bag", {"숄더", "블랙"}),
    ("Oblong bag", {"숄더", "오블롱"}),
    ("Post Bag", {"숄더", "크로스", "크림"}),
    ("Square Low Bag", {"숄더", "블랙"}),
    ("서류가방", {"브리프", "블랙"}),
    ("Washed Canvas Tote", {"토트", "캔버스", "내추럴"}),
    ("CACTUS HOBO", {"호보", "크로스", "스웨이드", "모카", "브라운"}),
    ("Padded Pak'r", {"백팩", "블랙"}),
]

# ── 성별 플래그(성별별 매칭 페널티용) — 풀 정렬 인덱스 기준 ────────────────────
# 'w' = 여성 라인, 'm' = 남성 라인, 'u' = 공용, 'x' = 제외(키즈·베이비 전용)
GFLAG = {
    "outer": {0: "m", 1: "u", 3: "m", 4: "m", 5: "m", 6: "m", 7: "m", 8: "m", 9: "m", 10: "m", 11: "m", 12: "m", 13: "m",
              14: "w", 15: "w", 16: "w", 17: "w", 18: "w", 19: "w", 20: "w", 21: "w", 22: "w", 23: "w", 24: "w", 25: "w",
              26: "w", 27: "w", 28: "w", 29: "w", 30: "w", 31: "w", 32: "w", 33: "w", 34: "w", 35: "w", 37: "u", 38: "w",
              39: "w", 40: "m", 41: "w", 42: "u", 43: "w", 44: "w", 45: "w", 46: "w", 47: "w", 48: "m", 49: "w", 50: "w",
              51: "m", 52: "u", 53: "u", 54: "m", 55: "u", 56: "m"},
    "top": {1: "u", 2: "m", 3: "m", 4: "u", 5: "m", 6: "m", 7: "m", 8: "m", 9: "u", 10: "m", 11: "m",
            12: "w", 13: "w", 14: "w", 15: "w", 16: "w", 17: "w", 18: "w", 19: "w", 20: "w", 21: "w", 22: "w", 23: "w",
            24: "w", 25: "w", 26: "w", 27: "w", 28: "w", 29: "w"},
    "bottom": {0: "w", 1: "m", 2: "m", 3: "m", 4: "m", 5: "m", 6: "m", 7: "m", 8: "m", 9: "x",
               10: "w", 11: "w", 12: "w", 13: "w", 14: "w", 15: "w", 16: "w", 17: "w", 18: "w", 19: "w", 20: "w", 21: "w",
               22: "w", 23: "w", 24: "w", 25: "w", 26: "w", 27: "w", 28: "w", 29: "w", 30: "w", 31: "w", 32: "w", 33: "w",
               36: "w", 37: "w", 38: "w", 39: "w", 40: "w", 41: "m", 42: "m", 43: "w", 44: "w", 45: "w", 46: "w",
               47: "m", 48: "w", 49: "w", 50: "w", 51: "w", 52: "w", 53: "m", 54: "m", 55: "w"},
    "shoes": {0: "w", 2: "w", 3: "w", 4: "m", 5: "u", 6: "m", 7: "m", 8: "w", 9: "m", 10: "m", 11: "w", 12: "w", 13: "w",
              14: "w", 15: "w", 16: "m", 17: "m", 19: "w", 20: "u", 21: "m", 22: "m", 23: "w", 24: "w", 25: "m",
              26: "m", 27: "w", 28: "w", 29: "m"},
    "bag": {0: "w", 2: "m", 3: "u", 4: "w", 5: "w", 6: "w", 7: "w", 8: "w", 9: "m", 10: "m", 11: "m", 12: "w",
            13: "u", 15: "m", 16: "u", 17: "w", 18: "w", 19: "w", 20: "w"},
    "accessory": {0: "w", 1: "w", 2: "m", 3: "m", 4: "m", 5: "w", 6: "w", 7: "w", 8: "w", 9: "w", 10: "w", 11: "w",
                  12: "m", 13: "m", 14: "m", 15: "m", 16: "u", 17: "w", 18: "u", 19: "u", 20: "u", 21: "w", 22: "u"},
}

# 악세서리(선택 5종) 토큰 — 풀 인덱스 기준 (p8 ACC_ATTR 과 같은 인덱스)
ACC_ATTR = {
    0: {"헤어핀", "화이트"}, 5: {"귀걸이", "골드"}, 6: {"귀걸이", "골드"}, 7: {"팔찌", "실버"},
    8: {"목걸이", "실버"}, 9: {"시계", "골드"}, 10: {"시계", "골드"}, 11: {"귀걸이", "골드", "펄"},
    16: {"머플러", "체크", "울", "차콜"}, 17: {"머플러", "체크", "크림", "화이트", "스카프"},
    18: {"비니", "블랙"}, 19: {"머플러", "스카프", "그레이", "캐시미어"}, 20: {"머플러", "체크", "그레이", "스카프"},
    21: {"머플러", "버건디", "울", "니트"}, 22: {"머플러", "울", "버터", "베이지", "스카프"},
    1: {"시계", "화이트"}, 2: {"시계", "블랙"}, 3: {"시계", "실버"}, 4: {"시계", "실버"},
    12: {"시계", "블랙"}, 13: {"시계", "블랙"}, 14: {"시계", "블루"}, 15: {"시계", "화이트"},
}

# 옵션 기본 로테이션 (이미지에 해당 아이템이 없을 때)
ROT = {
    "bag": {
        "f": {"daily": [13, 12, 5, 19, 18, 17, 20, 4, 0], "minimal": [12, 13, 5, 7, 6, 17, 0, 19],
              "business": [8, 7, 6, 13, 12, 5, 0], "classic": [6, 7, 0, 12, 17, 5, 20], "gf": [17, 19, 12, 5, 18, 4, 0]},
        "m": {"daily": [3, 2, 16, 10, 13], "minimal": [9, 11, 10, 17, 19], "business": [15, 9, 11, 10, 16],
              "classic": [10, 16, 19, 11, 9], "bf": [3, 13, 10, 18, 19]},
    },
    "accessory": {
        "f": {"daily": [6, 7, 8], "minimal": [8, 11, 17], "business": [5, 10, 9], "classic": [11, 5, 19], "gf": [5, 11, 0]},
        "m": {"daily": [2, 4, 16], "minimal": [4, 14, 18], "business": [14, 15, 12], "classic": [15, 13, 16], "bf": [2, 18, 19]},
    },
    "sunglasses": {
        "f": {"daily": [0, 2, 3, 5], "minimal": [2, 0, 7, 5], "business": [5, 1, 7, 0],
              "classic": [7, 6, 0, 5], "gf": [3, 0, 2, 5]},
        "m": {"daily": [2, 0, 5, 9], "minimal": [5, 9, 2, 7], "business": [9, 8, 2, 0],
              "classic": [8, 9, 0, 5], "bf": [5, 2, 0, 9]},
    },
    "perfume": {
        "f": {"daily": [11, 9, 10, 13], "minimal": [13, 5, 1, 12], "business": [8, 6, 0, 7],
              "classic": [6, 4, 12, 10], "gf": [12, 10, 7, 11]},
        "m": {"daily": [5, 9, 7, 3], "minimal": [7, 1, 5, 4], "business": [8, 0, 6, 7],
              "classic": [4, 6, 5, 10], "bf": [5, 7, 9, 0]},
    },
    "belt": {"f": [3, 4], "m": [0, 1, 2]},
}

# 아우터 미착용 컷 — 레이어드용 추가 옵션 로테이션 (풀 인덱스)
OUTER_LAYER_ROT = {
    "f": {"daily": [18, 17, 34], "minimal": [33, 34, 19], "business": [21, 34, 22], "classic": [24, 16, 25], "gf": [45, 20, 17]},
    "m": {"daily": [7, 8, 42], "minimal": [8, 13, 56], "business": [4, 12, 48], "classic": [7, 56, 9], "bf": [7, 40, 42]},
}

# 수동 오버라이드 (자동 매칭 검토 후 고정) — (site cut id, slot) -> 풀 인덱스
OVERRIDE = {
    ("v11_f30_business_03", "outer"): 24,   # 베이지 트위드 크롭 자켓 → MSW 부클 트위드 [라이트 카키]
    ("v11_f30_minimal_05", "outer"): 43,    # 블랙 롱 울코트 → 오헤시오 더블 하프 [차콜 그레이]
    ("v11_f30_daily_05", "top"): 26,        # 아이보리 골지 터틀넥 → MSW 캐시미어 100 터틀넥 [아이보리]
    ("v11_f20_daily_04", "top"): 26,        # 크림 리브드 터틀넥 → MSW 캐시미어 100 터틀넥 [아이보리]
    ("v11_f20_business_05", "outer"): 33,   # 카멜 더블페이스 크롭 코트 → MSW 쇼트 맥 코트 [오트밀]
    ("v11_m30_bf_04", "bottom"): 8,         # 베이지 와이드 치노 → MS 테이퍼드 10부 슬랙스 [라이트 베이지]
    ("v11_f30_daily_02", "top"): 26,        # 오트밀 터틀넥 → MSW 캐시미어 100 터틀넥 [아이보리]
    ("v11_m20_daily_03", "bottom"): 54,     # 그레이 와이드 슬랙스 → 파브레가 울 와이드 슬랙스 [차콜]
    ("v11_f30_gf_04", "bottom"): 48,        # 차콜 A라인 미디스커트 → 썸플레이스 플리츠 미디 [차콜]
    ("v11_f20_gf_03", "shoes"): 3,          # 화이트 힐 앵클부츠 → 찰스앤키스 힐 앵클부츠 [블랙]
    ("v11_f20_classic_04", "bottom"): 38,   # 그레이 하운드투스 미디 → 델리센트 셰퍼드 체크 미니 [그레이]
}

# ── 설명 문자열 분류 ──────────────────────────────────────────────────────────
SHOES_KW = ("부츠", "로퍼", "메리제인", "펌프스", "더비", "스니커즈", "더비슈즈", "슬립온", "옥스포드", "힐")
BAG_KW = ("백팩", "토트", "크로스백", "숄더백", "메신저백", "슬링백", "크로스바디", "바게트백", "호보백", "미니백", "가방", "클러치", "파우치")
ACC_KW = ("귀걸이", "헤어핀", "스카프", "머플러", "비니", "목걸이", "팔찌", "시계")
OUTER_KW = ("자켓", "재킷", "코트", "블레이저", "가디건", "카디건", "푸퍼", "패딩", "시어링", "베스트", "점퍼", "무스탕",
            "트렌치", "퀼팅", "퀄팅", "조끼", "봄버", "블루종", "오버셔츠", "필드", "헤링본", "파카")
BOTTOM_KW = ("스커트", "슬랙스", "팬츠", "치노", "데님", "바지")


def split_roles(desc):
    parts = [p.strip() for p in str(desc).split("·") if p.strip()]
    roles = {k: [] for k in ("outer", "top", "bottom", "shoes", "bag", "accessory", "eyewear", "belt", "tights")}
    for raw in parts:
        p = raw
        m = re.search(r"\(([^)]*안경[^)]*)\)", p)
        if m:
            roles["eyewear"].append(m.group(1).strip())
            p = re.sub(r"\s*\([^)]*안경[^)]*\)", "", p).strip()
        p_no_cut = p.replace("부츠컷", "").replace("부츠 컷", "")
        if any(k in p for k in ("타이츠", "스타킹")):
            roles["tights"].append(p)
        elif any(k in p_no_cut for k in SHOES_KW):
            roles["shoes"].append(p)
        elif "백" in p or any(k in p for k in BAG_KW):
            roles["bag"].append(p)
        elif any(k in p for k in ACC_KW):
            roles["accessory"].append(p)
        elif "벨트" in p:
            roles["belt"].append(p)
        elif any(k in p for k in OUTER_KW):
            roles["outer"].append(p)
        elif any(k in p for k in BOTTOM_KW):
            roles["bottom"].append(p)
        else:
            roles["top"].append(p)
    return roles


# ── 풀·속성 구성 ──────────────────────────────────────────────────────────────
def build_pool(old_looks):
    slot = collections.defaultdict(dict)
    for l in old_looks:
        for k, it in l["items"].items():
            if it:
                key = (it["brand"], it["model_name"], it.get("color"))
                slot[k].setdefault(key, it)
    pool = {}
    for k in ALL9:
        pool[k] = [v[1] for v in sorted(slot[k].items(), key=lambda x: (x[0][0], x[0][1], str(x[0][2])))]
    return pool


def attr_tokens(slot, prod):
    toks = p8.tokens_of(prod["model_name"] + " " + prod["color"] + " " + prod["brand"])
    nm = prod["model_name"]
    for sub, extra in HINTS:
        if sub in nm:
            toks |= extra
    if slot == "bottom":
        if "스커트" in nm or "skirt" in nm.lower():
            toks.add("스커트")
        elif "슬랙스" in nm:
            toks.add("슬랙스")
        elif "팬츠" in nm:
            toks.add("팬츠")
    if slot == "top":
        if "원피스" in nm:
            toks.add("원피스")
    return toks


def build_attr(pool):
    attrs = {}
    for slot in ("outer", "top", "bottom", "shoes", "bag"):
        arr = []
        for i, prod in enumerate(pool[slot]):
            if is_excluded(prod):
                arr.append(None)
                continue
            flag = GFLAG[slot].get(i, "u")
            if flag == "x":
                arr.append(None)
                continue
            arr.append((attr_tokens(slot, prod), flag))
        attrs[slot] = arr
    return attrs


def desc_tokens(text):
    s = str(text or "")
    for a, b in (("맨투맨", "스웨트셔츠"), ("스웻셔츠", "스웨트셔츠"), ("조끼", "베스트"), ("골지", "리브"),
                 ("퀄팅", "퀼팅"), ("푸퍼", "퍼퍼"), ("반더블", "더블"), ("더블브레스티드", "더블"),
                 ("하이게이지", ""), ("치노", "팬츠"), ("카키", "베이지"), ("체스넛", "브라운"),
                 ("하운드투스", "체크"), ("더스티로즈", "핑크"), ("포레스트 그린", "딥그린"), ("숏 ", "크롭 숏 ")):
        s = s.replace(a, b)
    return p8.tokens_of(s)


# 색상 가중치를 p8 기본값보다 약간 높여(가시적인 색상 차이를 줄임) 매칭
_COLOR_W = {"outer": 2.8, "top": 2.6, "bottom": 2.4, "shoes": 2.8, "bag": 2.6}


def slot_weight2(slot, tok):
    w = p8.slot_weight(slot, tok)
    if tok in p8.COLORS and slot in _COLOR_W:
        return max(w, _COLOR_W[slot])
    return w


def match_score2(slot, desc, attr):
    s = 0.0
    for t in desc:
        w = slot_weight2(slot, t)
        if w and t in attr:
            s += w
    for t in desc & p8.COLORS:
        if t not in attr:
            fam = p8.COLOR_FAMILY.get(t)
            if fam and any(p8.COLOR_FAMILY.get(a) == fam for a in (attr & p8.COLORS)):
                s += 0.6
    return s


def pick(slot, desc_text, attrs, usage, cut_id, gender):
    key = (cut_id, slot)
    if key in OVERRIDE:
        i = OVERRIDE[key]
        usage[slot][i] += 1
        return i
    arr = attrs[slot]
    desc = desc_tokens(desc_text)
    cands = []
    for i, ent in enumerate(arr):
        if ent is None:
            continue
        toks, flag = ent
        s = match_score2(slot, desc, toks)
        if gender == "f" and flag == "m":
            s -= 6.0
        if gender == "m" and flag == "w":
            s -= 6.0
        for st, pen in p8.SALIENT_PENALTY.items():
            if st in toks and st not in desc and pen:
                s -= pen
        cands.append((s, i))
    best = max(c[0] for c in cands)
    if best <= 0.01:
        cand_pool = [c for c in cands if c[0] == best]
    else:
        cand_pool = [c for c in cands if c[0] >= best - 0.05 and c[0] > 0]
    cand_pool.sort(key=lambda c: (-round(c[0], 2), usage[slot][c[1]], c[1]))
    i = cand_pool[0][1]
    usage[slot][i] += 1
    return i


def pick_rot(slot, rot_list, usage):
    lst = sorted(rot_list, key=lambda i: (usage[slot][i], rot_list.index(i)))
    i = lst[0]
    usage[slot][i] += 1
    return i


def pick_acc(desc_text, gender, usage, cut_id):
    key = (cut_id, "accessory")
    if key in OVERRIDE:
        i = OVERRIDE[key]
        usage["accessory"][i] += 1
        return i
    desc = desc_tokens(desc_text)
    best_s, best_i = -9, None
    cands = []
    for i, toks in ACC_ATTR.items():
        if GFLAG["accessory"].get(i) == "x":
            continue
        flag = GFLAG["accessory"].get(i, "u")
        if gender == "f" and flag == "m":
            continue
        if gender == "m" and flag == "w":
            continue
        s = match_score2("accessory", desc, toks)
        cands.append((s, i))
    best = max(c[0] for c in cands)
    pool_c = [c for c in cands if c[0] == best]
    pool_c.sort(key=lambda c: (-round(c[0], 2), usage["accessory"][c[1]], c[1]))
    i = pool_c[0][1]
    usage["accessory"][i] += 1
    return i


# ── note 문구 ─────────────────────────────────────────────────────────────────
def type_of(slot, text):
    s = str(text or "")
    if slot == "bottom":
        if "스커트" in s or "skirt" in s.lower():
            return "스커트"
        if "데님" in s:
            return "데님 팬츠"
        if "슬랙스" in s:
            return "슬랙스"
        if "치노" in s:
            return "치노"
        if "팬츠" in s:
            return "팬츠"
        return None
    if slot == "outer":
        if "트렌치" in s:
            return "트렌치"
        for k, v in (("코트", "코트"), ("자켓", "자켓"), ("재킷", "자켓"), ("블레이저", "블레이저"), ("가디건", "가디건"),
                     ("베스트", "베스트"), ("조끼", "베스트"), ("패딩", "패딩"), ("퍼퍼", "패딩"), ("푸퍼", "패딩"),
                     ("시어링", "시어링"), ("무스탕", "시어링"), ("점퍼", "점퍼"), ("블루종", "블루종"), ("봄버", "봄버")):
            if k in s:
                return v
        return None
    if slot == "top":
        if "원피스" in s:
            return "원피스"
        if "가디건" in s:
            return "가디건"
        if "티셔츠" in s:
            return "티셔츠"
        if "스웨트셔츠" in s or "맨투맨" in s or "후드" in s:
            return "스웨트셔츠"
        if "블라우스" in s:
            return "블라우스"
        if "셔츠" in s:
            return "셔츠"
        if "폴로" in s:
            return "폴로"
        if any(k in s for k in ("니트", "터톨넥", "크루넥", "라운드넥", "스퀘어넥", "리브", "케이블")):
            return "니트"
        return None
    if slot == "shoes":
        if any(k in s for k in ("부츠", "첼시", "앵클", "니하이", "슬라우치")):
            return "부츠"
        if "로퍼" in s:
            return "로퍼"
        if any(k in s for k in ("펌프스", "스틸레토")):
            return "펌프스"
        if "메리제인" in s or "메리 제인" in s:
            return "메리제인"
        if "더비" in s:
            return "더비"
        if "스니커즈" in s:
            return "스니커즈"
        if "슬립온" in s:
            return "슬립온"
        if "옥스포드" in s:
            return "옥스포드"
        if "어그" in s:
            return "어그"
        return None
    if slot == "bag":
        for k, v in (("백팩", "백팩"), ("바게트", "바게트"), ("브리프", "브리프"), ("토트", "토트"), ("호보", "호보"),
                     ("크로스", "크로스"), ("메신저", "크로스"), ("슬링", "크로스"), ("숄더", "숄더"), ("미니", "미니")):
            if k in s:
                return v
        return None
    return None


def make_note(slot, desc_text, prod, attr, extra_flags=None, default_kind=None):
    rv = p8.review_snippet(prod.get("note"))
    tail = (" · " + rv) if rv else ""
    if default_kind == "bag":
        return "이미지에 가방 미노출 — 추가 옵션 · 실제 상품은 %s %s (%s)%s" % (prod["brand"], prod["model_name"], prod["color"], tail)
    if default_kind == "accessory":
        return "이미지에 악세서리 미노출 — 추가 옵션 · 실제 상품은 %s %s (%s)%s" % (prod["brand"], prod["model_name"], prod["color"], tail)
    if default_kind == "outer":
        return "이미지에는 아우터 미착용 — 레이어드용 추가 옵션 · 실제 상품은 %s %s (%s)%s" % (prod["brand"], prod["model_name"], prod["color"], tail)
    if default_kind == "sunglasses":
        return "이미지에 선글라스 미착용 — 추가 옵션 · 실제 상품은 %s %s (%s)%s" % (prod["brand"], prod["model_name"], prod["color"], tail)
    if default_kind == "perfume":
        return "이미지에 향수 미노출 — 추가 옵션 · 실제 상품은 %s %s (%s)%s" % (prod["brand"], prod["model_name"], prod["color"], tail)
    if default_kind == "belt":
        return "이미지에 벨트 미노출 — 추가 옵션 · 실제 상품은 %s %s (%s)%s" % (prod["brand"], prod["model_name"], prod["color"], tail)
    if default_kind == "belt_builtin":
        return "이미지의 벨트는 의상 자체 벨트 — 별도 벨트는 추가 옵션 · 실제 상품은 %s %s (%s)%s" % (prod["brand"], prod["model_name"], prod["color"], tail)
    if default_kind == "eyewear":
        return ("이미지는 %s — 실제 상품은 %s %s (%s) · 이미지는 안경 — 상품은 선글라스(안경 아님)%s"
                % (desc_text, prod["brand"], prod["model_name"], prod["color"], tail))
    desc = desc_tokens(desc_text)
    msgs = p8.diff_msgs(slot, desc, attr)
    if slot == "outer" and "후드" in desc_text and "후디드 스웨트셔츠" in prod["model_name"]:
        msgs = [m for m in msgs if not m.startswith("소재는")]
        msgs.insert(0, "집업이 아닌 풀오버 후디드 스웨트셔츠")
    dt = type_of(slot, desc_text)
    pt = type_of(slot, prod["model_name"] + " " + prod["color"])
    if dt and pt and dt != pt and not any(m.startswith("종류는") for m in msgs):
        msgs.append("종류는 %s(이미지 %s)" % (pt, dt))
    if msgs:
        diff = "근접 매칭(" + "; ".join(msgs) + ")"
    else:
        diff = "색상·소재·실루엣 근접 매칭"
    ex = (" · " + extra_flags) if extra_flags else ""
    return "이미지는 %s — 실제 상품은 %s %s (%s) · %s%s%s" % (
        desc_text, prod["brand"], prod["model_name"], prod["color"], diff, ex, tail)


# ── 팔레트·태그·핏 노트 ───────────────────────────────────────────────────────
def make_palette(desc):
    seq = p8.ordered_colors(desc)
    picked, fams = [], set()
    for c in seq:
        fam = p8.COLOR_FAMILY.get(c, c)
        if fam in fams:
            continue
        fams.add(fam)
        picked.append(c)
        if len(picked) == 3:
            break
    for c in ["차콜", "아이보리", "블랙"]:
        if len(picked) < 3 and c not in picked and p8.COLOR_FAMILY.get(c, c) not in fams:
            picked.append(c)
            fams.add(p8.COLOR_FAMILY.get(c, c))
    for c in ["차콜", "아이보리", "블랙"]:
        if len(picked) < 3 and c not in picked:
            picked.append(c)
    return [[p8.COLOR_HEX[c], c] for c in picked[:3]]


def bottom_kind(desc):
    if "미니스커트" in desc:
        return "미니스커트"
    if "미디스커트" in desc:
        return "미디스커트"
    if "맥시" in desc and "스커트" in desc:
        return "맥시스커트"
    if "롱스커트" in desc or ("롱" in desc and "스커트" in desc):
        return "롱스커트"
    if "슬랙스" in desc:
        return "슬랙스"
    if "치노" in desc:
        return "치노"
    if "데님" in desc:
        return "데님 팬츠"
    if "스커트" in desc:
        return "스커트"
    return "팬츠"


TAG_SIL = ["머메이드", "H라인", "A라인", "펜슬", "플리츠", "랩", "플레어", "스트레이트", "테이퍼드", "와이드", "부츠컷", "슬림", "핀턱"]
TAG_MAT = ["트위드", "레더", "새틴", "코듀로이", "데님", "니트", "울", "시어", "튤", "벨벳", "스웨이드", "시어링", "푸퍼", "패딩", "퀼팅", "플리스", "케이블", "골지", "리브", "체크", "스트라이프", "헤링본", "하운드투스", "스웨트"]


def make_tags(cut, roles, concept_kr, place):
    desc = cut["description"]
    tags = []
    bk = bottom_kind(roles["bottom"][0] if roles.get("bottom") else desc)
    for kw in TAG_SIL:
        if kw in desc and kw not in tags:
            tags.append(kw)
    for kw in TAG_MAT:
        if kw in desc and kw not in tags:
            tags.append(kw)
    for kw in ("하이웨스트", "벨티드", "더블브레스티드", "터틀넥", "크루넥", "라운드넥", "케이블", "하프집", "랩", "오버사이즈", "트렌치", "발마칸", "더플코트", "맥코트", "오버코트", "블레이저", "가디건", "조끼", "치노", "부츠컷", "첼시부츠", "앵클부츠", "로퍼", "더비", "스니커즈", "힐", "메리제인", "펌프스", "크로스백", "숄더백", "토트", "백팩", "메신저백", "귀걸이", "헤어핀", "스카프", "머플러"):
        if kw in desc and kw not in tags:
            tags.append(kw)
    if bk in ("미니스커트", "미디스커트", "롱스커트", "맥시스커트", "슬랙스", "데님 팬츠", "치노"):
        if bk not in tags:
            tags.append(bk)
    elif "스커트" in desc and "스커트" not in tags:
        tags.append("스커트")
    elif "데님" in desc and "데님" not in tags:
        tags.append("데님")
    # 주요 아이템 이름(색상 제외)
    for slot in ("outer", "top", "shoes", "bag", "accessory"):
        if roles.get(slot):
            t = p8.strip_color_prefix(roles[slot][0])
            t = re.sub(r"\s*\([^)]*\)", "", t).strip()
            if t and t not in tags and len(t) <= 18:
                tags.append(t)
    if concept_kr not in tags:
        tags.append(concept_kr)
    if place not in tags:
        tags.append(place)
    # 중복 제거 유지
    out = []
    for t in tags:
        if t not in out:
            out.append(t)
    return out[:14]


CON_CARE = [
    ("트위드", "트위드 소재는 보풀·올뜯김에 주의하고 마찰을 줄여 드라이클리닝을 권장합니다."),
    ("코듀로이", "코듀로이는 골이 눌리면 자국이 남으니 옷걸이보다 접어서 보관하세요."),
    ("새틴", "새틴·실크 소재는 주름과 수분에 약해 세탁 후 저온 스팀을 권장합니다."),
    ("레더", "레더·스웨이드가 섞인 아이템은 눈·비에 젖지 않게 관리하고 가죽 전용 클리너를 사용하세요."),
    ("시어링", "시어링·무스탕은 습기에 약해 비 오는 날 착용을 피하고 통풍되는 곳에 보관하세요."),
    ("데님", "데님은 물빠짐이 있을 수 있어 첫 세탁은 단독으로 하세요."),
    ("울", "울·캐시미어 니트는 보풀과 늘어남에 주의해 접어서 보관하세요."),
    ("시스루", "시스루 타이츠는 올이 나기 쉬워 가방 장식·손톱과의 마찰에 주의하세요."),
    ("플리츠", "플리츠 주름은 열·습기에 펴질 수 있어 스팀을 피하고 세탁 후 모양을 잡아 말리세요."),
    ("머메이드", "머메이드 라인은 보폭이 좁을 수 있어 계단·승하차 때 기장을 확인하세요."),
    ("미니스커트", "미니 기장은 한겨울에 추울 수 있어 기모 타이즈나 니하이부츠로 보온을 보강하세요."),
    ("롱스커트", "롱 기장은 계단·에스컬레이터에서 밟힐 수 있어 기장을 실측으로 확인하세요."),
    ("힐", "힐이 높은 신발은 장시간 착용에 발이 피로할 수 있어 쿠션을 권장합니다."),
    ("부츠", "앵클·첼시부츠는 눈·비 오는 날 미끄럼에 주의하세요."),
]


def make_cons(desc, gender):
    bits = []
    for kw, msg in CON_CARE:
        if kw in desc and msg not in bits:
            bits.append(msg)
    if not bits:
        bits.append("예상 가격은 확인 시점 기준이며 실제 판매가·재고는 판매처에서 확인하세요.")
    if gender == "f":
        bits.append("니트·스커트는 정면·옷걸이 상태로 보관하면 실루엣이 오래 유지됩니다.")
    else:
        bits.append("셔츠·니트는 단독 세탁하고 옷걸이에 말려 형태를 잡아 주세요.")
    return " ".join(bits[:3])


def nfc(s):
    return unicodedata.normalize("NFC", s)


def build_look(cut, pool, attrs, usage):
    cid = site_id(cut)
    gender = cut["gender"]
    concept = site_concept(cut["concept"], gender)
    concept_kr = CONCEPT_KR[concept]
    desc = nfc(cut["description"])
    roles = split_roles(desc)
    # 상의 없이 아우터(가디건·조끼 등)를 단독으로 입은 컷 → 그 아우터를 상의로 보고, 아우터 슬롯은 레이어드 추가 옵션
    if not roles["top"] and roles["outer"]:
        roles["top"].append(roles["outer"].pop(0))
    assert len(roles["shoes"]) == 1, (cut["id"], roles)
    assert len(roles["bottom"]) == 1, (cut["id"], roles)
    assert 1 <= len(roles["top"]) <= 2, (cut["id"], roles)
    assert 0 <= len(roles["outer"]) <= 2, (cut["id"], roles)
    assert len(roles["bag"]) <= 1 and len(roles["accessory"]) <= 1 and len(roles["eyewear"]) <= 1, (cut["id"], roles)

    # 대표 상의/아우터 (여러 개면 레이어드 아닌 쪽이 대표)
    tops = roles["top"]
    if len(tops) == 2:
        mains = [t for t in tops if "레이어드" not in t]
        top_desc = mains[0] if mains else tops[0]
        top_extra = [t for t in tops if t != top_desc]
    else:
        top_desc, top_extra = tops[0], []
    outers = roles["outer"]
    outer_desc = outers[0] if outers else None
    outer_extra = outers[1:] if len(outers) > 1 else []
    bottom_desc = roles["bottom"][0]
    shoes_desc = roles["shoes"][0]
    bag_desc = roles["bag"][0] if roles["bag"] else None
    acc_desc = roles["accessory"][0] if roles["accessory"] else None
    eye_desc = roles["eyewear"][0] if roles["eyewear"] else None
    belt_desc = roles["belt"][0] if roles["belt"] else None

    # ── 핵심 4종 매칭 ──
    oidx = pick("outer", outer_desc, attrs, usage, cid, gender) if outer_desc else pick_rot(
        "outer", OUTER_LAYER_ROT[gender][concept], usage)
    tidx = pick("top", top_desc, attrs, usage, cid, gender)
    bidx = pick("bottom", bottom_desc, attrs, usage, cid, gender)
    sidx = pick("shoes", shoes_desc, attrs, usage, cid, gender)

    # ── 선택 5종 ──
    if bag_desc:
        bgidx = pick("bag", bag_desc, attrs, usage, cid, gender)
        bg_default = None
    else:
        bgidx = pick_rot("bag", ROT["bag"][gender][concept], usage)
        bg_default = "bag"

    if acc_desc:
        aidx = pick_acc(acc_desc, gender, usage, cid)
        acc_default = None
    else:
        aidx = pick_rot("accessory", ROT["accessory"][gender][concept], usage)
        acc_default = "accessory"

    if eye_desc:
        sgidx = sorted(ROT["sunglasses"][gender][concept], key=lambda i: (usage["sunglasses"][i], ROT["sunglasses"][gender][concept].index(i)))[0]
        usage["sunglasses"][sgidx] += 1
        sg_default = "eyewear"
    else:
        sgidx = pick_rot("sunglasses", ROT["sunglasses"][gender][concept], usage)
        sg_default = "sunglasses"

    pfidx = pick_rot("perfume", ROT["perfume"][gender][concept], usage)

    if belt_desc:
        bldx = pick_rot("belt", ROT["belt"][gender], usage)
        belt_default = None
    else:
        bldx = pick_rot("belt", ROT["belt"][gender], usage)
        if "벨티드" in desc:
            belt_default = "belt_builtin"
        else:
            belt_default = "belt"

    items = {}
    po = pool["outer"][oidx]
    items["outer"] = copy.deepcopy(po)
    if outer_desc:
        ex = ("이미지의 %s 레이어드 미포함" % ", ".join(outer_extra)) if outer_extra else None
        items["outer"]["note"] = make_note("outer", outer_desc, po, attrs["outer"][oidx][0], extra_flags=ex)
    else:
        items["outer"]["note"] = make_note("outer", "", po, attrs["outer"][oidx][0], default_kind="outer")
    pt = pool["top"][tidx]
    items["top"] = copy.deepcopy(pt)
    tex = ("이미지의 %s 레이어드 미포함" % ", ".join(top_extra)) if top_extra else None
    items["top"]["note"] = make_note("top", top_desc, pt, attrs["top"][tidx][0], extra_flags=tex)
    pb = pool["bottom"][bidx]
    items["bottom"] = copy.deepcopy(pb)
    items["bottom"]["note"] = make_note("bottom", bottom_desc, pb, attrs["bottom"][bidx][0])
    ps = pool["shoes"][sidx]
    items["shoes"] = copy.deepcopy(ps)
    items["shoes"]["note"] = make_note("shoes", shoes_desc, ps, attrs["shoes"][sidx][0])

    pbg = pool["bag"][bgidx]
    items["bag"] = copy.deepcopy(pbg)
    items["bag"]["note"] = make_note("bag", bag_desc or "", pbg, attrs["bag"][bgidx][0] if attrs["bag"][bgidx] else set(), default_kind=bg_default)
    pacc = pool["accessory"][aidx]
    items["accessory"] = copy.deepcopy(pacc)
    items["accessory"]["note"] = make_note("accessory", acc_desc or "", pacc, ACC_ATTR.get(aidx, set()), default_kind=acc_default)
    items["sunglasses"] = copy.deepcopy(pool["sunglasses"][sgidx])
    if sg_default == "eyewear":
        items["sunglasses"]["note"] = make_note("sunglasses", eye_desc, items["sunglasses"], set(), default_kind="eyewear")
    else:
        items["sunglasses"]["note"] = make_note("sunglasses", "", items["sunglasses"], set(), default_kind="sunglasses")
    items["perfume"] = copy.deepcopy(pool["perfume"][pfidx])
    items["perfume"]["note"] = make_note("perfume", "", items["perfume"], set(), default_kind="perfume")
    items["belt"] = copy.deepcopy(pool["belt"][bldx])
    if belt_desc:
        items["belt"]["note"] = make_note("belt", belt_desc, items["belt"], set())
    else:
        items["belt"]["note"] = make_note("belt", "", items["belt"], set(), default_kind=belt_default)

    items_ordered = {k: items[k] for k in ALL9}
    assert all(items_ordered[k] for k in ALL9), cid

    age = int(cut["age"])
    age_group = cut["age_group"]
    place = cut["location"].split()[0]
    title = "%s %s · %s %s %s" % (age_group, GENDER_FULL[gender], place, p8.clean_parentheses(cut["title"]), concept_kr)
    palette = make_palette(desc)
    subtitle = " · ".join(p[1] for p in palette)
    tags = make_tags(cut, roles, concept_kr, place)
    h, w, top, bottom = AGE_MODEL[(gender, 20 if age_group == "20대" else 30)]
    hh = int(hashlib.md5(cid.encode()).hexdigest(), 16)
    h2 = h + (hh % 3) - 1
    w2 = w + ((hh // 3) % 2)
    model_spec = "모델 기준 %dcm · %dkg · 상의 %s / 하의 %d" % (h2, w2, top, bottom)
    age_txt = "%d세" % age
    pros = ("%s 구성으로 %s에서 입기 좋은 %s %s의 %s 룩입니다. %s"
            % (cut["title"], cut["location"], age_txt, GENDER_KR[gender], concept_kr, CONCEPT_SENTENCE[concept]))
    cons = make_cons(desc, gender)
    style_note = ("%s %s. %s에서 %s 차림의 %s 룩입니다."
                  % (age_txt, GENDER_KR[gender], cut["location"], desc, concept_kr))
    verified_count = sum(1 for v in items_ordered.values() if v and v.get("link_verified"))
    look = {
        "id": cid,
        "title": title,
        "subtitle": subtitle,
        "age_group": age_group,
        "age": age_txt,
        "gender": gender,
        "concept": concept,
        "season": "fw",
        "image": "/assets/lookbook/%s.jpg" % cid,
        "location": cut["location"],
        "outfit_summary": desc,
        "palette": palette,
        "tags": tags,
        "model_spec": model_spec,
        "fit_notes": {"pros": pros, "cons": cons},
        "style_note": style_note,
        "items": items_ordered,
        "item_count": sum(1 for x in items_ordered.values() if x),
        "verified_count": verified_count,
        "notes": P13_NOTES,
    }
    # 컨셉 파생 검증 (app.js deriveConcepts 미러)
    hay = cid + " " + title
    cs = []
    if re.search(r"daily|데일리|casual", hay, re.I): cs.append("daily")
    if re.search(r"minimal|미니멀", hay, re.I): cs.append("minimal")
    if re.search(r"business|비즈니스", hay, re.I): cs.append("business")
    if re.search(r"classic|클래식", hay, re.I): cs.append("classic")
    if re.search(r"gf[_\-]|여친룩", hay, re.I): cs.append("gf")
    if re.search(r"bf[_\-]|남친룩", hay, re.I): cs.append("bf")
    assert cs == [concept], (cid, title, cs, concept)
    return look


def front_mix(new_looks, teen_looks):
    """front 150: new100(20/30·남/여 라운드로빈) ↔ t50 50(짝수 자리마다) 교차."""
    front = []
    ti = 0
    for i, lk in enumerate(new_looks):
        front.append(lk)
        if i % 2 == 0 and ti < len(teen_looks):
            front.append(teen_looks[ti])
            ti += 1
    assert ti == len(teen_looks) and len(front) == len(new_looks) + len(teen_looks)
    return front


def main():
    cat = json.load(open(CAT, encoding="utf-8"))
    old_looks = list(cat["looks"])
    assert len(old_looks) == 291, len(old_looks)
    assert not any(l["id"].startswith("v11_") for l in old_looks)
    assert _sha(old_looks) == OLD291_SHA256, ("old291 sha mismatch", _sha(old_looks))
    assert _dir_sha(LB) == OLD291_IMGS_SHA256, "old 291 lookbook images changed"

    pool = build_pool(old_looks)
    attrs = build_attr(pool)
    # p8 풀 길이(루프 순서) 확인 — attr 길이 = 풀 길이
    for s in ("outer", "top", "bottom", "shoes", "bag"):
        assert len(attrs[s]) == len(pool[s]), (s, len(attrs[s]), len(pool[s]))

    man = json.load(open(MAN_PATH, encoding="utf-8"))
    cuts = man["cuts"]
    assert len(cuts) == 100 and len({c["id"] for c in cuts}) == 100
    by_key = {(c["group"], c["concept"], c["idx"]): c for c in cuts}
    # 균형 라운드로빈: idx 1..5 × concept(daily·minimal·business·classic·gf) × group(f20·f30·m20·m30)
    ordered_cuts = []
    for idx in range(1, 6):
        for concept in ("daily", "minimal", "business", "classic", "gf"):
            for group in ("f20", "f30", "m20", "m30"):
                ordered_cuts.append(by_key[(group, concept, idx)])
    assert len(ordered_cuts) == 100 and len({site_id(c) for c in ordered_cuts}) == 100

    usage = {k: collections.Counter() for k in ALL9}
    new_looks = []
    for c in ordered_cuts:
        look = build_look(c, pool, attrs, usage)
        new_looks.append(look)
        if REVIEW:
            print("[%s] %s" % (look["id"], look["title"]))
            print("   outfit:", look["outfit_summary"])
            for slot in ALL9:
                it = look["items"][slot]
                print("   %-10s %s | %s (%s) %d원" % (slot, it["brand"][:22], it["model_name"][:52], it["color"][:14], it["est_price_krw"]))
                print("              note:", it["note"][:230])
            print("   tags:", look["tags"])

    if DRY:
        print("DRY RUN — catalog not written")
        print("usage:", {k: sum(v.values()) for k, v in usage.items()})
        return

    # 이미지 복사 (무손실 단순 복사)
    new_ids = [l["id"] for l in new_looks]
    for c, cid in zip(ordered_cuts, new_ids):
        src = os.path.join(IMG_SRC, c["id"] + ".jpg")
        dst = os.path.join(LB, cid + ".jpg")
        assert os.path.exists(src), src
        shutil.copyfile(src, dst)

    # ── 맨 앞 150 (new100 + t50 교차) + 기존 241룩(비 t50) 순서 그대로 ──
    teen_looks = [l for l in old_looks if l["id"].startswith("t50_")]
    old_non_teen = [l for l in old_looks if not l["id"].startswith("t50_")]
    assert len(teen_looks) == 50 and len(old_non_teen) == 241
    front = front_mix(new_looks, teen_looks)
    d = dict(cat)
    d["looks"] = front + old_non_teen
    assert len(d["looks"]) == 391 and len({l["id"] for l in d["looks"]}) == 391
    # 기존 룩 엔트리 무변경 확인 (참조 동일성·값 해시)
    back = d["looks"][150:]
    assert back == old_non_teen
    old_map = {l["id"]: l for l in old_looks}
    assert all(l == old_map[l["id"]] for l in d["looks"][150:])
    back150 = d["looks"][0:150]
    assert all(l == old_map[l["id"]] for l in back150 if l["id"].startswith("t50_"))
    assert sorted(l["id"] for l in old_looks) == sorted([l["id"] for l in back150 if l["id"].startswith("t50_")] + [l["id"] for l in back])
    assert _dir_sha(LB, skip_prefix="v11_") == OLD291_IMGS_SHA256, "old 291 images changed"

    d["meta"] = update_meta(cat["meta"], d["looks"], new_looks)
    with open(CAT, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    st = d["meta"]["stats"]
    print("WROTE", CAT)
    print("looks", len(d["looks"]), "women", sum(1 for l in d["looks"] if l["gender"] == "f"), "men", sum(1 for l in d["looks"] if l["gender"] == "m"))
    print("items", st)
    print("order head:", [l["id"] for l in d["looks"][:12]])
    print("order 150..156:", [l["id"] for l in d["looks"][150:157]])


def update_meta(m, all_looks, new_looks):
    items = [v for l in all_looks for v in l["items"].values() if v]
    m = dict(m)
    m["version"] = "v5.5-phase13"
    m["updated_at"] = "2026-12-28"
    m["total_looks"] = len(all_looks)
    m["stats"] = {
        "items_total": len(items),
        "items_with_url": sum(1 for v in items if v.get("product_url")),
        "links_verified_http200_or_content": sum(1 for v in items if v.get("link_verified")),
        "links_pdp_but_botblocked": sum(1 for v in items if v.get("product_url") and not v.get("link_verified")),
        "links_no_deeplink": sum(1 for v in items if not v.get("product_url")),
        "unique_products": len(set((v["brand"], v["model_name"], v.get("color")) for v in items)),
    }
    base = re.sub(r"\s*=\s*\d+ cuts\s*$", "", m.get("lookbook_style", ""))
    m["lookbook_style"] = base + (" + Phase 13 v20 20·30대 100 cuts (20대 여 25·30대 여 25·20대 남 25·30대 남 25 · "
                                  "5컨셉×5컷 · 2026-12-28) = 391 cuts")
    agc = collections.Counter(l["age_group"] for l in all_looks)
    m["phase13"] = {
        "built_at": "2026-12-28",
        "mode": "insert-front-mix (기존 291룩 보존 · 신규 20·30대 100컷을 맨 앞 0~149번 구간에 기존 10대 50컷(t50_)과 교차 배치 · 기존 241룩은 150~390번에 순서 그대로)",
        "new_looks_count": len(new_looks),
        "women_looks": sum(1 for l in all_looks if l["gender"] == "f"),
        "men_looks": sum(1 for l in all_looks if l["gender"] == "m"),
        "age_group_after": {k: agc.get(k, 0) for k in ("키즈", "10대", "20대", "30대", "40대", "40대+")},
        "filter_20": agc.get("20대", 0),
        "filter_30": agc.get("30대", 0),
        "concept_note": "남성 gf(남친룩) 10컷은 사이트 기존 남성 5번째 컨셉 표기 bf로 매핑 (v11_*_bf_*)",
        "source_images": "downloads/lookbook_v11_2030/jpg/{cut_id}.jpg (100장 · 800×1000 progressive JPEG · EXIF 0 · 무손실 단순 복사)",
        "product_pool": "기존 검증 풀(catalog_v3.json 291룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건. 키즈·베이비 전용 상품 제외. 차이는 각 note에 솔직히 기재.",
        "freeze_note": "기존 291룩(이미지·제목·상품·엔트리)은 데이터 변경 0건 — 순서만 신규 교차 구간(0~149번) 뒤로 이동 · old291 sha256 %s · old291 images sha256 %s." % (OLD291_SHA256, OLD291_IMGS_SHA256),
        "coupang": "Phase 13 v20에서 쿠팡 파트너스(AF8094267) 상단 대가성 문구·공식 간편링크 반영 (?v=20)",
    }
    return m


if __name__ == "__main__":
    main()
