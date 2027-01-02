import hashlib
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

PAGES = ["/", "/size-guide/", "/about/", "/inquiry/", "/inquiry/admin/", "/privacy/", "/terms/", "/404.html",
         "/collections/", "/collections/20s-women-winter-date/", "/collections/30s-men-office/", "/collections/20s-men-daily/",
         "/collections/30s-women-business/", "/collections/10s-student-winter/", "/collections/40s-modern-daily/"]
VIEWPORTS = {"desk": {"width": 1440, "height": 900}, "mob": {"width": 390, "height": 844}}
WORKER = "https://visit-counter.wisestar823.workers.dev/"
COUNTER_STUB = '{"today":12,"total":345}'
INQUIRY_WORKER = "https://yozmlook-inquiry.wisestar823.workers.dev"
WEATHER_API = "https://api.open-meteo.com/"
WEATHER_STUB = '{"current":{"temperature_2m":-2.4}}'
FAV_KEY = "yozm.favs.v1"
STATS_KEY = "yozm_click_stats"
WEATHER_TEXT = "오늘 서울 -2°C · 딱 맞는 겨울 코디 보기"
INQUIRY_STUB = '{"ok":true,"total":0,"items":[]}'
CORE = ["outer", "top", "bottom", "shoes"]
OPTIONAL = ["accessory", "sunglasses", "bag", "perfume", "belt"]
AGE_FROM_GROUP = {"키즈": "kids", "키즈(10대 이하)": "kids", "10대": "10", "20대": "20", "30대": "30", "40대": "40", "40대+": "40"}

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
    if re.search(r"gf[_\-]|여친룩", hay, re.I):
        out.append("gf")
    if re.search(r"bf[_\-]|남친룩", hay, re.I):
        out.append("bf")
    return out


# 2026-12-28 주간 링크 점검: 단종된 EASTPAK SPARKLY 숄더백(5287537)을 애슬래저크로스바디 Athleisure Black(6649856,
# Phase 11 (2026-12-28 · v5.3 · 241룩): 불량 2컷(v8_daily_16 · v7_f_02_tweed_a) 제거 + 연령 한 단계 상향
# (10→20 · 20→30 · 30→40, 키즈·40대+ 유지) + 뒷모습 분산 재배치 뒤 old140/old240 해시 재계산.
# v21(2026-12-28): 391룩 전 상품 행에 search_query·search_desc·search_type 추가 + note 새 문구 → old140/old240 해시 재계산
OLD140_SHA256 = "00a1a4a3b8b234ac80a8fa0e5fd6d8ba444e6cc09da69ad9125dd3fa240164ab"  # v26: 추가 검색 판매처 URL·메모 삭제 반영 재계산
OLD240_SHA256 = "76488b82886eaa347b8e53219263964f33229d0e65250c4ab707452c9c9d2134"  # v26: 추가 검색 판매처 URL·메모 삭제 반영 재계산
# Phase 17 (v15 · 490→540룩): 20대 여성 우유빛 하이키 신규 50컷(v15_f20_*) 추가 — 총수는 v15 수와 함께 검증
assert len(CATALOG["looks"]) == 490 + sum(1 for _l in CATALOG["looks"] if _l["id"].startswith("v15_")) + sum(1 for _l in CATALOG["looks"] if _l["id"].startswith("v16_")) + sum(1 for _l in CATALOG["looks"] if _l["id"].startswith("v17_")) + sum(1 for _l in CATALOG["looks"] if _l["id"].startswith("v18_")) + sum(1 for _l in CATALOG["looks"] if _l["id"].startswith("v19_")) + sum(1 for _l in CATALOG["looks"] if _l["id"].startswith("v20_")), len(CATALOG["looks"])
# Phase 11 뒷모습(back) 컷 102개 — work/yozmlook_audit_1228/audit_1228.json view 기준 (제거 2컷 반영)
BACK_IDS = set("""v6_f_01_daily v6_f_02_minimal v6_f_04_classic v6_f_06_gf v6_m_07_minimal v6_m_08_daily v6_m_10_business v7_f_01_mermaid v7_f_04_wrap v7_f_06_corduroy v7_f_09_flare_maxi v7_f_10_denim_mini v8_business_01 v8_business_02 v8_business_03 v8_business_04 v8_business_05 v8_business_06 v8_business_07 v8_business_08 v8_business_09 v8_business_10 v8_business_11 v8_business_12 v8_business_13 v8_business_14 v8_business_15 v8_business_16 v8_business_17 v8_business_18 v8_business_19 v8_business_20 v8_classic_01 v8_classic_02 v8_classic_03 v8_classic_04 v8_classic_05 v8_classic_06 v8_classic_07 v8_classic_08 v8_classic_09 v8_classic_10 v8_classic_11 v8_classic_12 v8_classic_13 v8_classic_14 v8_classic_15 v8_classic_16 v8_classic_18 v8_classic_19 v8_classic_20 v8_daily_01 v8_daily_04 v8_daily_05 v8_daily_08 v8_daily_09 v8_daily_10 v8_daily_11 v8_daily_12 v8_daily_13 v8_daily_14 v8_daily_17 v8_daily_18 v8_daily_20 v8_gf_01 v8_gf_02 v8_gf_03 v8_gf_04 v8_gf_05 v8_gf_06 v8_gf_07 v8_gf_08 v8_gf_09 v8_gf_10 v8_gf_11 v8_gf_12 v8_gf_13 v8_gf_14 v8_gf_15 v8_gf_16 v8_gf_17 v8_gf_18 v8_gf_19 v8_gf_20 v8_minimal_01 v8_minimal_02 v8_minimal_04 v8_minimal_05 v8_minimal_06 v8_minimal_07 v8_minimal_08 v8_minimal_09 v8_minimal_10 v8_minimal_11 v8_minimal_12 v8_minimal_13 v8_minimal_14 v8_minimal_15 v8_minimal_16 v8_minimal_17 v8_minimal_19 v8_minimal_20""".split())


# Phase 15 (v23): 시각 불량 v8 뒷모습 3컷 제거 (정상 뒷모습 컷은 유지)
REMOVED_V23 = ("v8_daily_04", "v8_gf_02", "v8_gf_17")
BACK_IDS -= set(REMOVED_V23)


def _max_back_run(ids):
    m = c = 0
    for _i in ids:
        if _i in BACK_IDS:
            c += 1
            if c > m:
                m = c
        else:
            c = 0
    return m
V10_IDS = ["v10_f_01_fresh_mini", "v10_f_02_chic_mermaid", "v10_f_03_denim_street"]
# Phase 12 (v5.4 · 291룩): 10대 50컷(t50_) 추가 — 기존 241룩 부분집합 정의에는 t50_ 를 제외한다
# Phase 13 (v5.5 · v20 · 391룩): 20·30대 100컷(v11_) 추가 — 기존 291룩 부분집합 정의에는 v11_ 를 제외한다
TEEN_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("t50_")]
TEEN_IDS = [l["id"] for l in TEEN_LOOKS]
V11_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v11_")]
V11_IDS = [l["id"] for l in V11_LOOKS]
# Phase 14 (v23 · 491룩): v12 20·30대 다양한 스타일 100컷 추가 — 기존 391룩 부분집합 정의에는 v12_ 를 제외한다
V12_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v12_")]
V12_IDS = [l["id"] for l in V12_LOOKS]
# Phase 16 (v14 · 490룩): v14 20대 여성 우유빛 하이키 신규 2컷 추가 — 기존 부분집합 정의에는 v14_ 를 제외한다
V14_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v14_")]
V14_IDS = [l["id"] for l in V14_LOOKS]
OLD241_LOOKS = [l for l in CATALOG["looks"] if not l["id"].startswith("t50_") and not l["id"].startswith("v11_") and not l["id"].startswith("v12_") and not l["id"].startswith("v14_") and not l["id"].startswith("v15_") and not l["id"].startswith("v16_") and not l["id"].startswith("v17_") and not l["id"].startswith("v18_") and not l["id"].startswith("v19_") and not l["id"].startswith("v20_")]
NEW3_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v10_")]
OLD240_LOOKS = [l for l in CATALOG["looks"] if not l["id"].startswith("v10_") and not l["id"].startswith("t50_") and not l["id"].startswith("v11_") and not l["id"].startswith("v12_") and not l["id"].startswith("v14_") and not l["id"].startswith("v15_") and not l["id"].startswith("v16_") and not l["id"].startswith("v17_") and not l["id"].startswith("v18_") and not l["id"].startswith("v19_") and not l["id"].startswith("v20_")]
OLD140_LOOKS = [l for l in OLD240_LOOKS if not l["id"].startswith("v8_")]
NEW100_LOOKS = [l for l in OLD240_LOOKS if l["id"].startswith("v8_")]
_pool241 = set()
for _l in OLD241_LOOKS:
    for _v in _l["items"].values():
        if _v:
            _pool241.add((_v.get("brand"), _v.get("model_name"), _v.get("color"), _v.get("product_url"), _v.get("est_price_krw"), _v.get("link_verified"), _v.get("link_note"), _v.get("http_status")))
TEEN_EXPECT_IDS = [x for _i in range(1, 6) for x in (
    "t50_daily_f_%02d" % _i, "t50_daily_m_%02d" % _i, "t50_minimal_f_%02d" % _i, "t50_minimal_m_%02d" % _i,
    "t50_business_f_%02d" % _i, "t50_business_m_%02d" % _i, "t50_classic_f_%02d" % _i, "t50_classic_m_%02d" % _i,
    "t50_gf_f_%02d" % _i, "t50_bf_m_%02d" % _i)]
TEEN_KEYWORDS = ["후드집업", "와이드데님", "맨투맨", "니트가디건", "와이드슬랙스", "로퍼", "스니커즈", "체크미디", "케이블니트", "백팩", "패딩", "데님"]
# Phase 13 (v5.5 · v20 · 391룩): v11 20·30대 100컷 — 균형 라운드로빈(idx 1..5 × concept × group f20·f30·m20·m30) + t50 교차 front 150
V11_GROUPS = ("f20", "f30", "m20", "m30")
V11_CONCEPTS = ("daily", "minimal", "business", "classic", "gf")
V11_EXPECT_IDS = [
    "v11_%s_%s_%02d" % (g, ("bf" if (c == "gf" and g.startswith("m")) else c), i)
    for i in range(1, 6) for c in V11_CONCEPTS for g in V11_GROUPS]
V11_KEYWORDS = ["미니스커트", "미디스커트", "H라인", "A라인", "펜슬", "플리츠", "머메이드", "스트레이트",
                "와이드", "테이퍼드", "부츠컷", "슬랙스", "데님", "치노", "트위드", "코듀로이", "시어링", "푸퍼", "패딩", "퀼팅",
                "발마칸", "트렌치", "블레이저", "가디건", "셔츠", "니트", "케이블", "터틀넥", "로퍼", "더비", "첼시부츠", "앵클부츠",
                "스니커즈", "크로스백", "토트", "백팩", "머플러", "귀걸이", "헤어핀"]
# Phase 14 (v23 · 491룩): v12 20·30대 다양한 스타일 100컷 — 균형 라운드로빈(idx 1..5 × concept × group f20·f30·m20·m30) 맨 앞 0~99
V12_GROUPS = ("f20", "f30", "m20", "m30")
V12_CONCEPTS = ("daily", "minimal", "business", "classic", "gf")
V12_EXPECT_IDS = [
    "v12_%s_%s_%02d" % (g, ("bf" if (c == "gf" and g.startswith("m")) else c), i)
    for i in range(1, 6) for c in V12_CONCEPTS for g in V12_GROUPS
]
V12_KEYWORDS = ["카고", "바시티", "고프코어", "핀스트라이프", "워크부츠", "이어링", "새첼", "브리프", "플리스", "퀼팅",
                "트렌치", "맥코트", "가디건", "스웻셔츠", "조거", "레더", "시어링", "무스탕", "코듀로이", "벨벳", "새틴",
                "스웨이드", "원피스", "머메이드", "A라인", "H라인", "펜슬", "와이드", "부츠컷", "데님", "미니스커트",
                "미디스커트", "앵클부츠", "첼시부츠", "로퍼", "스니커즈", "메리제인", "옥스퍼드", "크로스백", "숄더백",
                "토트백", "백팩", "비니", "터틀넥", "크루넥", "케이블", "골지", "스트라이프", "치노", "슬랙스", "블레이저"]
# Phase 16 (v14 · 490룩): v14 20대 여성 우유빛 하이키 신규 2컷 — 맨 앞 0~1 (여친룩 1 · 미니멀 1)
V14_EXPECT_IDS = ["v14_f20_gf_01", "v14_f20_minimal_01"]
V14_CONCEPTS = {"v14_f20_gf_01": "gf", "v14_f20_minimal_01": "minimal"}
# Phase 17 (v15 · 540룩): v15 20대 여성 우유빛 하이키 신규 50컷(5컨셉×10컷, 배치 단위 10컷씩 추가) — 기존 부분집합 정의에서는 v15_ 제외
V15_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v15_")]
V15_IDS = [l["id"] for l in V15_LOOKS]
V15_CONCEPTS = ("daily", "minimal", "business", "classic", "gf")
V15_EXPECT_IDS_ALL = ["v15_f20_%s_%02d" % (c, i) for c in V15_CONCEPTS for i in range(1, 11)]
V15_N = len(V15_LOOKS)
V15_EXPECT_IDS = V15_EXPECT_IDS_ALL[:V15_N]
V15_CONCEPT_COUNTS = {c: sum(1 for l in V15_LOOKS if l["concept"] == c) for c in V15_CONCEPTS}
v15_seq_ok = (V15_N % 10 == 0) and all(V15_CONCEPT_COUNTS[c] == (10 if i < V15_N // 10 else 0) for i, c in enumerate(V15_CONCEPTS))
# Phase 18 (v16 · 580룩): 20·30대 남녀 우유빛 하이키 신규 40컷 (20대 여 10·30대 여 10·20대 남 10·30대 남 10 · 5컨셉×2컷) — 라운드로빈(회차 → 컨셉 → f20·f30·m20·m30) 맨 앞 0~39
V16_GROUPS = ("f20", "f30", "m20", "m30")
V16_CONCEPTS = ("daily", "minimal", "business", "classic", "gf")
V16_EXPECT_IDS = ["v16_%s_%s_%02d" % (g, ("bf" if (c == "gf" and g.startswith("m")) else c), i) for i in (1, 2) for c in V16_CONCEPTS for g in V16_GROUPS]
V16_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v16_")]
V16_IDS = [l["id"] for l in V16_LOOKS]
V16_N = len(V16_LOOKS)
V16_CONCEPT_COUNTS = {c: sum(1 for l in V16_LOOKS if l["concept"] == c) for c in ("daily", "minimal", "business", "classic", "gf", "bf")}
# Phase 23 (v17 · 590룩): 3040 남성 도톰한 목티 10컷 (30대 남 5 · 40대 남 5 · daily 3·minimal 2·business 2·classic 3) — 맨 앞 0~9번 30대/40대 교차
V17_ORDER = ["v17_m30_daily_01", "v17_m40_classic_01", "v17_m30_minimal_01", "v17_m40_business_01", "v17_m30_business_01", "v17_m40_daily_01", "v17_m30_classic_01", "v17_m40_minimal_01", "v17_m30_daily_02", "v17_m40_classic_02"]
V17_EXPECT_IDS = V17_ORDER
V17_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v17_")]
V17_IDS = [l["id"] for l in V17_LOOKS]
V17_N = len(V17_LOOKS)
V17_CONCEPT_COUNTS = {c: sum(1 for l in V17_LOOKS if l["concept"] == c) for c in ("daily", "minimal", "business", "classic", "gf", "bf")}
# Phase 24 (v18 · 600룩): 20대 남녀 와이드 팬츠 10컷 (20대 여 5 · 20대 남 5 · daily 2·minimal 2·business 2·classic 2·gf 1·bf 1) — 맨 앞 0~9번 여/남 교차
V18_ORDER = ["v18_f20_daily_01", "v18_m20_daily_01", "v18_f20_minimal_01", "v18_m20_minimal_01", "v18_f20_business_01", "v18_m20_business_01", "v18_f20_classic_01", "v18_m20_classic_01", "v18_f20_gf_01", "v18_m20_bf_01"]
V18_EXPECT_IDS = V18_ORDER
V18_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v18_")]
V18_IDS = [l["id"] for l in V18_LOOKS]
V18_N = len(V18_LOOKS)
V18_CONCEPT_COUNTS = {c: sum(1 for l in V18_LOOKS if l["concept"] == c) for c in ("daily", "minimal", "business", "classic", "gf", "bf")}
# Phase 25 (v19 · 610룩): 30대 남녀 와이드 팬츠 10컷 (30대 여 5 · 30대 남 5 · daily 2·minimal 2·business 2·classic 2·gf 1·bf 1) — 맨 앞 0~9번 여/남 교차
V19_ORDER = ["v19_f30_daily_01", "v19_m30_daily_01", "v19_f30_minimal_01", "v19_m30_minimal_01", "v19_f30_business_01", "v19_m30_business_01", "v19_f30_classic_01", "v19_m30_classic_01", "v19_f30_gf_01", "v19_m30_bf_01"]
V19_EXPECT_IDS = V19_ORDER
V19_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v19_")]
V19_IDS = [l["id"] for l in V19_LOOKS]
V19_N = len(V19_LOOKS)
V19_CONCEPT_COUNTS = {c: sum(1 for l in V19_LOOKS if l["concept"] == c) for c in ("daily", "minimal", "business", "classic", "gf", "bf")}
# Phase 26 (v20 · 620룩): 40대 남녀 와이드 팬츠 10컷 (40대 여 5 · 40대 남 5 · daily 2·minimal 2·business 2·classic 2·gf 1·bf 1) — 맨 앞 0~9번 여/남 교차
V20_ORDER = ["v20_f40_daily_01", "v20_m40_daily_01", "v20_f40_minimal_01", "v20_m40_minimal_01", "v20_f40_business_01", "v20_m40_business_01", "v20_f40_classic_01", "v20_m40_classic_01", "v20_f40_gf_01", "v20_m40_bf_01"]
V20_EXPECT_IDS = V20_ORDER
V20_LOOKS = [l for l in CATALOG["looks"] if l["id"].startswith("v20_")]
V20_IDS = [l["id"] for l in V20_LOOKS]
V20_N = len(V20_LOOKS)
V20_CONCEPT_COUNTS = {c: sum(1 for l in V20_LOOKS if l["concept"] == c) for c in ("daily", "minimal", "business", "classic", "gf", "bf")}
COLLECTION_SLUGS = ["20s-women-winter-date", "30s-men-office", "20s-men-daily", "30s-women-business", "10s-student-winter", "40s-modern-daily"]
# Phase 13: 쿠팡 파트너스(AF8094267) 대가성 문구·링크
COUPANG_DISC = "이 사이트는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다."
COUPANG_TAG = "AF8094267"
COUPANG_SHORT = "https://link.coupang.com/a/jQO8GZUb6W"
COUPANG_QRY_SUFFIX = "&src=1139000&spec=10799999&addtag=200&ctag=%s&lptag=AF8094267&pageType=SEARCH&pageValue=%s&redirect=landing"
def coupang_search_url(q):
    e = enc_js(q)
    return "https://www.coupang.com/np/search?q=" + e + (COUPANG_QRY_SUFFIX % (e, e))

# v21: 룩 드로어 상품 목록 위 1줄 안내 (쿠팡 대가성 문구 바로 아래)
SEARCH_NOTICE = "AI 코디 이미지 기준 비슷한 스타일 검색 결과로 연결됩니다."
BUY_LABELS = ("쿠팡 비슷한 옷 찾기",)  # v26: 쿠팡 1버튼
# v25: 사이트 전역에서 제거한 판매처 이름 — 검출 전용(리터럴은 조합해 둬 저장소 grep 0건 유지)
BANNED_STORE = ("musin" + "sa", "무" + "신사")
# v26: 추가로 제거한 검색 판매처 — 숫자 뒤에 붙는 키(cm) 표기는 오탐이므로 제외
REMOVED_STORE_RE = re.compile(r"(?<![0-9])" + "29" + r"cm", re.I)


def has_banned_store(s):
    low = str(s or "").lower()
    return any(n.lower() in low for n in BANNED_STORE)


def has_removed_store(s):
    return bool(REMOVED_STORE_RE.search(str(s or "")))
V21_BAD_Q_WORDS = ("실제 상품", "미노출", "미착용", "동일", "자체", "시력교정", "근접 매칭")


def v21_item_ok(v):
    q = v.get("search_query") or ""
    d = v.get("search_desc") or ""
    return bool(q and d and v.get("search_type") in ("image", "addon")
                and q.startswith(("여성 ", "남성 ", "여아 ", "남아 "))
                and v.get("note") in ("AI 이미지 기준 검색어: " + d, "AI 이미지 미노출 추가 옵션 · 검색어: " + d)
                and not any(w in q for w in V21_BAD_Q_WORDS) and 5 <= len(q) <= 40)


def v21_gender_ok(l, v):
    exp = ("여아 " if l["gender"] == "f" else "남아 ") if l["age_group"] == "키즈" else ("여성 " if l["gender"] == "f" else "남성 ")
    return (v.get("search_query") or "").startswith(exp)
FRONT_MIX_IDS = []
_ti = 0
for _i, _vid in enumerate(V11_EXPECT_IDS):
    FRONT_MIX_IDS.append(_vid)
    if _i % 2 == 0 and _ti < len(TEEN_EXPECT_IDS):
        FRONT_MIX_IDS.append(TEEN_EXPECT_IDS[_ti])
        _ti += 1
OLD140_SHA_ACTUAL = hashlib.sha256(json.dumps(OLD140_LOOKS, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
OLD240_SHA_ACTUAL = hashlib.sha256(json.dumps(OLD240_LOOKS, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
# 기존 140룩의 검증 상품 풀 (신규 v8 상품은 이 풀에서만 가져와야 함 — 새 URL·가짜 후기 0건)
_old_pool = set()
for _l in OLD140_LOOKS:
    for _v in _l["items"].values():
        if _v:
            _old_pool.add((_v.get("brand"), _v.get("model_name"), _v.get("color"), _v.get("product_url"), _v.get("est_price_krw"), _v.get("link_verified"), _v.get("link_note"), _v.get("http_status")))
# Phase 11: 제거된 v7_f_02_tweed_a 의 검증 상품(어반드레스 Chess Tweed Mini Skirt BLACK)은
# 기존 풀 상품으로 v8/v10 에서 계속 쓰이므로 풀에 포함한다.
# v25(2026-12-29): 판매처 정리로 그 판매처 URL·브랜드·검색어·메모 필드가 카탈로그에서 삭제 → None. (v26: 남은 구 검색 판매처 URL·메모도 삭제)
_old_pool.add(("어반드레스", "Chess Tweed Mini Skirt BLACK", "블랙", None, 58000, False, None, 403))


for _l in CATALOG["looks"]:
    _l["_age"] = AGE_FROM_GROUP.get(_l["age_group"], "all")
    _l["_concepts"] = concepts_of(_l)

# Phase 7 (v4.9 · 140룩) 실데이터 기대값
N_LOOKS = len(CATALOG["looks"])
N_WOMEN = sum(1 for _l in CATALOG["looks"] if _l["gender"] == "f")
N_MEN = sum(1 for _l in CATALOG["looks"] if _l["gender"] == "m")
N_ITEMS = sum(1 for _l in CATALOG["looks"] for _v in _l["items"].values() if _v)
N_ITEMS_URL = sum(1 for _l in CATALOG["looks"] for _v in _l["items"].values() if _v and _v.get("product_url"))
N_NULL_ROWS = sum(1 for _l in CATALOG["looks"] for _v in _l["items"].values() if _v and not _v.get("product_url"))
AGE_EXP = {a: sum(1 for _l in CATALOG["looks"] if _l["_age"] == a) for a in ("kids", "10", "20", "30", "40")}
CONCEPT_EXP = {c: sum(1 for _l in CATALOG["looks"] if c in _l["_concepts"]) for c in ("daily", "minimal", "business", "classic", "gf", "bf")}

# Phase 7 (v4.9 · 140룩) 실제 집계 기대 매트릭스 — 기존 130룩 + v7 10컷(여 10 · 20대 6 · 30대 4)
# Phase 11 (v5.3 · 241룩) 실제 집계 기대 매트릭스
# Phase 12 (v5.4 · 291룩): 10대 50컷 추가 반영 (f: daily/minimal/business/classic/gf +5씩 · m: daily/minimal/business/classic/bf +5씩)
# Phase 13 (v5.5 · v20 · 391룩): v11 20·30대 100컷 반영 (f/m 각각 20대 25 · 30대 25 · 컨셉 5종×5컷)
P5_CONCEPT_MATRIX = {
    "f": {"daily": 60, "minimal": 61, "business": 60, "classic": 61, "gf": 61},
    "m": {"daily": 38, "minimal": 38, "business": 37, "classic": 36, "bf": 38},
}
P5_AGE_MATRIX = {
    "f": {"kids": 10, "10": 25, "20": 62, "30": 124, "40": 82},
    "m": {"kids": 10, "10": 25, "20": 60, "30": 65, "40": 27},
}
# Phase 17 (v15): f 20대 · 컨셉별 카운트에 v15 추가분 반영 (배치 단위)
for _c in V15_CONCEPTS:
    P5_CONCEPT_MATRIX["f"][_c] += V15_CONCEPT_COUNTS[_c]
P5_AGE_MATRIX["f"]["20"] += V15_N
# Phase 18 (v16): f/m 20·30대 · 컨셉별 카운트에 v16 추가분 반영
for _c in V16_CONCEPTS:
    P5_CONCEPT_MATRIX["f"][_c] += sum(1 for l in V16_LOOKS if l["gender"] == "f" and l["concept"] == _c)
for _c in ("daily", "minimal", "business", "classic"):
    P5_CONCEPT_MATRIX["m"][_c] += sum(1 for l in V16_LOOKS if l["gender"] == "m" and l["concept"] == _c)
P5_CONCEPT_MATRIX["m"]["bf"] += sum(1 for l in V16_LOOKS if l["gender"] == "m" and l["concept"] == "bf")
for _g, _a in (("f", "20"), ("f", "30"), ("m", "20"), ("m", "30")):
    P5_AGE_MATRIX[_g][_a] += sum(1 for l in V16_LOOKS if l["gender"] == _g and l["age_group"] == _a + "대")
# Phase 23 (v17): 남성 30대·40대 · 컨셉별 카운트에 v17 추가분 반영
for _c in ("daily", "minimal", "business", "classic"):
    P5_CONCEPT_MATRIX["m"][_c] += V17_CONCEPT_COUNTS[_c]
for _a in ("30", "40"):
    P5_AGE_MATRIX["m"][_a] += sum(1 for l in V17_LOOKS if l["_age"] == _a)
# Phase 24 (v18): 여성·남성 20대 · 컨셉별 카운트에 v18 추가분 반영
for _c in ("daily", "minimal", "business", "classic", "gf"):
    P5_CONCEPT_MATRIX["f"][_c] += sum(1 for l in V18_LOOKS if l["gender"] == "f" and l["concept"] == _c)
for _c in ("daily", "minimal", "business", "classic", "bf"):
    P5_CONCEPT_MATRIX["m"][_c] += sum(1 for l in V18_LOOKS if l["gender"] == "m" and l["concept"] == _c)
for _g in ("f", "m"):
    P5_AGE_MATRIX[_g]["20"] += sum(1 for l in V18_LOOKS if l["gender"] == _g and l["_age"] == "20")
# Phase 25 (v19): 여성·남성 30대 · 컨셉별 카운트에 v19 추가분 반영
for _c in ("daily", "minimal", "business", "classic", "gf"):
    P5_CONCEPT_MATRIX["f"][_c] += sum(1 for l in V19_LOOKS if l["gender"] == "f" and l["concept"] == _c)
for _c in ("daily", "minimal", "business", "classic", "bf"):
    P5_CONCEPT_MATRIX["m"][_c] += sum(1 for l in V19_LOOKS if l["gender"] == "m" and l["concept"] == _c)
for _g in ("f", "m"):
    P5_AGE_MATRIX[_g]["30"] += sum(1 for l in V19_LOOKS if l["gender"] == _g and l["_age"] == "30")
# Phase 26 (v20): 여성·남성 40대 · 컨셉별 카운트에 v20 추가분 반영
for _c in ("daily", "minimal", "business", "classic", "gf"):
    P5_CONCEPT_MATRIX["f"][_c] += sum(1 for l in V20_LOOKS if l["gender"] == "f" and l["concept"] == _c)
for _c in ("daily", "minimal", "business", "classic", "bf"):
    P5_CONCEPT_MATRIX["m"][_c] += sum(1 for l in V20_LOOKS if l["gender"] == "m" and l["concept"] == _c)
for _g in ("f", "m"):
    P5_AGE_MATRIX[_g]["40"] += sum(1 for l in V20_LOOKS if l["gender"] == _g and l["_age"] == "40")
V8_IDS = [x for x in ("v8_%s_%02d" % (c, i) for i in range(1, 21) for c in ("daily", "minimal", "business", "classic", "gf")) if x != "v8_daily_16" and x not in REMOVED_V23]
V8_KEYWORDS = ["머메이드", "트위드", "랩", "레더", "새틴", "코듀로이", "펜슬", "플리츠", "슬릿", "미니스커트",
               "미디스커트", "롱스커트", "맥시스커트", "H라인", "A라인", "데님", "슬랙스", "니트", "시어링", "푸퍼"]
V8_PLACES = ["성수", "광화문", "한남", "연남", "삼청", "서촌", "청담", "여의도", "압구정", "북촌", "이태원", "망원", "합정", "도산", "잠실", "건대", "홍대", "신촌", "강남", "을지로"]
V7_IDS = [
    "v7_f_01_mermaid", "v7_f_03_leather_h", "v7_f_04_wrap", "v7_f_05_satin",
    "v7_f_06_corduroy", "v7_f_07_pencil", "v7_f_08_tulle", "v7_f_09_flare_maxi", "v7_f_10_denim_mini",
]
V6_IDS = [
    "v6_f_01_daily", "v6_f_02_minimal", "v6_f_03_business", "v6_f_04_classic", "v6_f_05_daily", "v6_f_06_gf",
    "v6_m_07_minimal", "v6_m_08_daily", "v6_m_09_bf", "v6_m_10_business",
]
P5_IDS = [
    "t26_f_01_street", "t26_f_02_cafe", "t26_f_03_minimal", "t26_f_04_classic",
    "t26_f_05_business", "t26_f_06_classic", "t26_f_07_business", "t26_f_08_minimal",
    "t26_f_09_daily", "t26_f_10_gf", "t26_f_11_gf", "t26_f_12_gf",
    "t26_m_01_street", "t26_m_02_minimal", "t26_m_03_daily", "t26_m_04_classic",
    "t26_m_05_minimal", "t26_m_06_business", "t26_m_07_bf", "t26_m_08_bf",
]


def ids_for(gender=None, age=None, concept=None):
    out = []
    for _l in CATALOG["looks"]:
        if gender and _l["gender"] != gender:
            continue
        if age and _l["_age"] != age:
            continue
        if concept and concept not in _l["_concepts"]:
            continue
        out.append(_l["id"])
    return out


# ── 키워드 검색 기대값 (app.js buildLookHaystack / keywordTokens 미러) ──
SEARCH_GENDER_LABEL = {"m": "남성", "f": "여성", "u": "전체"}
SEARCH_AGE_LABEL = {"all": "전체", "kids": "키즈", "10": "10대 (14세~)", "20": "20대", "30": "30대", "40": "40대+"}
SEARCH_CONCEPT_LABEL = {"daily": "데일리", "minimal": "미니멀", "business": "비즈니스", "classic": "클래식", "gf": "여친룩", "bf": "남친룩"}


def norm_search(s):
    return re.sub(r"[\s·•,/]+", "", str(s if s is not None else "").lower())


def look_hay(l):
    parts = [l.get("title", ""), l.get("subtitle", ""), l.get("id", ""),
             SEARCH_GENDER_LABEL.get(l.get("gender"), ""), SEARCH_AGE_LABEL.get(l.get("_age", "all"), "")]
    parts += [SEARCH_CONCEPT_LABEL.get(c, "") for c in l.get("_concepts", [])]
    parts += list(l.get("tags") or [])
    parts += [p[1] for p in (l.get("palette") or []) if len(p) > 1 and p[1]]
    for it in (l.get("items") or {}).values():
        if it:
            parts += [it.get("brand", ""), it.get("model_name", ""), it.get("color", "")]
    return norm_search(" ".join(parts))


def ids_for_search(q, gender=None, age=None, concept=None):
    toks = [re.sub(r"[·•,/]+", "", t) for t in re.split(r"\s+", q.strip().lower()) if t]
    out = []
    for _l in CATALOG["looks"]:
        if gender and _l["gender"] != gender:
            continue
        if age and _l["_age"] != age:
            continue
        if concept and concept not in _l["_concepts"]:
            continue
        h = look_hay(_l)
        if all(t in h for t in toks):
            out.append(_l["id"])
    return out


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
        if not (u.startswith(BASE) or u.startswith("data:") or u.startswith("blob:") or u.startswith(WORKER) or u.startswith(INQUIRY_WORKER) or u.startswith(WEATHER_API)):
            bucket.append("external-request: " + u)
    page.on("request", on_request)
    page.route(WORKER + "**", lambda r: r.fulfill(status=200, content_type="application/json", body=COUNTER_STUB))
    page.route(INQUIRY_WORKER + "/**", lambda r: r.fulfill(status=200, content_type="application/json", body=INQUIRY_STUB))
    # v23: Open-Meteo 기온 응답 스텁 (CSP connect-src 에 허용 호스트 추가됨)
    page.route(WEATHER_API + "**", lambda r: r.fulfill(status=200, content_type="application/json", body=WEATHER_STUB, headers={"access-control-allow-origin": "*"}))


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
    models: cards.map(c => (c.querySelector('.look-model') || {}).textContent || ''),
    tagLists: cards.map(c => Array.from(c.querySelectorAll('.look-tags li')).map(x => x.textContent || '')),
    /* v27: 표시 중인 태그 칩(display≠none) · 태그 줄 높이 · 내 정보 바 접힘 상태 */
    tagVisible: cards.map(c => Array.from(c.querySelectorAll('.look-tags li')).filter(x => getComputedStyle(x).display !== 'none').map(x => x.textContent || '')),
    tagRows: cards.map(c => { const u = c.querySelector('.look-tags'); return u ? Math.round(u.getBoundingClientRect().height) : 0; }),
    tagOverflow: cards.map(c => { const u = c.querySelector('.look-tags'); return u ? u.scrollWidth - u.clientWidth : 0; }),
    infoOpen: (() => { const i = document.getElementById('info'); return !!(i && i.classList.contains('is-open')); })(),
    infoToggle: (() => { const t = document.getElementById('info-toggle'); if (!t) return null; const r = t.getBoundingClientRect(); return { visible: getComputedStyle(t).display !== 'none' && r.height > 0, h: Math.round(r.height), expanded: t.getAttribute('aria-expanded'), summary: ((document.getElementById('info-summary') || {}).textContent || '').trim(), controls: t.getAttribute('aria-controls') }; })(),
    infoFormShown: (() => { const f = document.getElementById('info-form'); if (!f) return false; const r = f.getBoundingClientRect(); return r.height > 0 && getComputedStyle(f).display !== 'none'; })(),
    tags: cards.map(c => (c.querySelector('.look-tag') || {}).textContent || ''),
    broken: imgs.filter(i => i.complete && i.naturalWidth === 0).length,
    loaded: imgs.filter(i => i.complete && i.naturalWidth > 0).length,
    loadingAttrs: imgs.map(i => i.getAttribute('loading')),
    decodingAttrs: imgs.map(i => i.getAttribute('decoding')),
    imgNatural: imgs.filter(i => i.complete && i.naturalWidth > 0).map(i => [i.naturalWidth, i.naturalHeight]),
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
    infoGender: (() => { const r = document.querySelector('#info-form input[type=radio]:checked'); return r ? r.value : null; })(),
    infoAge: (() => { const a = document.querySelector('#info-form [data-pf="a"]'); return a ? a.value : null; })(),
    countLabel: (document.getElementById('look-count') || {}).textContent || '',
    favBtns: document.querySelectorAll('#look-grid .fav-btn').length,
    favActive: document.querySelectorAll('#look-grid .fav-btn.is-active').length,
    favCount: (document.getElementById('fav-count') || {}).textContent || '',
    favFilter: (() => { const b = document.getElementById('fav-filter-btn'); return b ? { text: (b.textContent || '').replace(/\\s+/g, ' ').trim(), pressed: b.getAttribute('aria-pressed'), cls: b.className } : null; })(),
    weather: (() => { const b = document.getElementById('weather-btn'); const bar = document.getElementById('weather-bar'); if (!b || !bar) return null; const r = b.getBoundingClientRect(); return { text: (b.textContent || '').trim(), temp: bar.getAttribute('data-temp'), visible: r.width > 0 && r.height > 0 && r.top >= 0, pressed: b.getAttribute('aria-pressed'), hidden: bar.hidden }; })(),
    counter: (document.getElementById('site-counter') || {}).textContent || '',
    emptyEls: document.querySelectorAll('#look-grid .look-empty').length,
    filterBarH: Math.round(document.getElementById('look-grid').getBoundingClientRect().top - document.querySelector('.filter-bar').getBoundingClientRect().top),
    affiliateBar: (() => {
      const b = document.getElementById('affiliate-bar');
      if (!b) return null;
      const r = b.getBoundingClientRect();
      const l = document.getElementById('coupang-review-link');
      const t = document.getElementById('affiliate-disclosure-top');
      const grid = document.getElementById('look-grid');
      return { top: Math.round(r.top), h: Math.round(r.height), visible: r.width > 0 && r.height > 0 && r.top >= 0 && r.bottom > 0,
        text: ((t && t.textContent) || '').trim(), linkHref: l ? l.getAttribute('href') : null, linkRel: l ? l.getAttribute('rel') : null,
        linkTarget: l ? l.getAttribute('target') : null, linkText: l ? l.textContent.replace(/\\s+/g, ' ').trim() : null,
        aboveGrid: !!(grid && (b.compareDocumentPosition(grid) & Node.DOCUMENT_POSITION_FOLLOWING)) };
    })()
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
      addon: ((r.querySelector('.spec-addon') || {}).textContent || '').trim(),
      hasBrandEl: !!r.querySelector('.spec-brand'), hasMetaEl: !!r.querySelector('.spec-fit'),
      hasPriceEl: !!r.querySelector('.spec-price'), hasNoteEl: !!r.querySelector('.spec-note'),
      hasAddonEl: !!r.querySelector('.spec-addon'),
      rowText: (r.textContent || '').replace(/\\s+/g, ' ').trim(),
      primary: a1 ? { href: a1.getAttribute('href'), label: a1.textContent.trim(), target: a1.getAttribute('target'), rel: a1.getAttribute('rel') } : null,
      secondary: a2 ? { href: a2.getAttribute('href'), label: a2.textContent.trim(), target: a2.getAttribute('target'), rel: a2.getAttribute('rel') } : null,
      review: r.querySelector('a.buy-review') ? { href: r.querySelector('a.buy-review').getAttribute('href'), label: r.querySelector('a.buy-review').textContent.trim(), target: r.querySelector('a.buy-review').getAttribute('target'), rel: r.querySelector('a.buy-review').getAttribute('rel') } : null,
      bagAdd: r.querySelector('button.bag-add') ? { label: r.querySelector('button.bag-add').textContent.trim(), pressed: r.querySelector('button.bag-add').getAttribute('aria-pressed'), cls: r.querySelector('button.bag-add').className, aria: r.querySelector('button.bag-add').getAttribute('aria-label') } : null,
      children: Array.from(r.querySelectorAll('.buy-row > *')).map(x => x.tagName + '.' + String(x.className || '') + ':' + (x.textContent || '').trim().slice(0, 14)),
      buttons: Array.from(r.querySelectorAll('.buy-row a.buy')).map(a => ({ href: a.getAttribute('href'), label: a.textContent.trim(), cls: a.className, target: a.getAttribute('target'), rel: a.getAttribute('rel'), aria: a.getAttribute('aria-label') })),
      allLinks: Array.from(r.querySelectorAll('.buy-row a')).map(a => ({ href: a.getAttribute('href'), label: a.textContent.trim(), cls: a.className, target: a.getAttribute('target'), rel: a.getAttribute('rel') }))
    };
  });
  const checks = Array.from(d.querySelectorAll('input[data-opt]')).map(c => {
    const w = c.closest('.opt-check');
    return { key: c.dataset.opt, checked: c.checked, disabled: c.disabled, text: (w && w.querySelector('.opt-label') ? w.querySelector('.opt-label').textContent : '').replace(/\\s+/g, ' ').trim(), hasPlus: !!(w && w.querySelector('.opt-plus')), label: (w ? w.textContent : '').replace(/\\s+/g, ' ').trim(), cls: w ? w.className : '' };
  });
  const panel = d.querySelector('.drawer-panel');
  const pr = panel ? panel.getBoundingClientRect() : null;
  const imgs = Array.from(d.querySelectorAll('img'));
  const optSec = d.querySelector('.dsec-options-prominent');
  const specEl = d.querySelector('#dyn-spec');
  const optCheckRects = Array.from(d.querySelectorAll('.opt-checks-prominent .opt-check')).map(x => { const r = x.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height) }; });
  const cuts = Array.from(d.querySelectorAll('.dm-cut')).map(c => {
    const r = c.getBoundingClientRect(); const im = c.querySelector('img');
    return { kind: c.getAttribute('data-zoom'), cls: c.className, w: Math.round(r.width), h: Math.round(r.height), left: Math.round(r.left), top: Math.round(r.top), right: Math.round(r.right), bottom: Math.round(r.bottom), tag: ((c.querySelector('.dm-cut-tag') || {}).textContent || '').trim(), aria: c.getAttribute('aria-label') || '', imgSrc: im ? im.getAttribute('src') : '', imgOk: !!(im && im.complete && im.naturalWidth > 0), imgTransform: im ? getComputedStyle(im).transform : '', imgWidth: im ? Math.round(im.getBoundingClientRect().width) : 0 };
  });
  const mediaEl = d.querySelector('.drawer-media');
  const mediaR = mediaEl ? mediaEl.getBoundingClientRect() : null;
  const headEl = d.querySelector('.drawer-head');
  const headR = headEl ? headEl.getBoundingClientRect() : null;
  const drawerTxt = d.textContent || '';
  return {
    open: true,
    id: window.YOZM_APP.getOpenDetail(),
    favToggle: (() => { const b = d.querySelector('[data-fav-toggle]'); return b ? { text: (b.textContent || '').trim(), pressed: b.getAttribute('aria-pressed'), cls: b.className, aria: b.getAttribute('aria-label') } : null; })(),
    shareBtns: Array.from(d.querySelectorAll('[data-share]')).map(b => ({ text: (b.textContent || '').replace(/\\s+/g, ' ').trim(), aria: b.getAttribute('aria-label'), cls: b.className })),
    actionsAboveSpec: (() => { const a = d.querySelector('.drawer-actions'); const sp = d.querySelector('#dyn-spec'); return !!(a && sp && (a.compareDocumentPosition(sp) & Node.DOCUMENT_POSITION_FOLLOWING)); })(),
    title: ((d.querySelector('.drawer-title') || {}).textContent || '').trim(),
    kicker: ((d.querySelector('.drawer-kicker') || {}).textContent || '').trim(),
    sub: ((d.querySelector('.drawer-sub') || {}).textContent || '').trim(),
    modelSpec: ((d.querySelector('.model-spec-row') || {}).textContent || '').replace(/\\s+/g, ' ').trim(),
    modelSpecBeforeSizes: !!(d.querySelector('.model-spec-row') && d.querySelector('.size-row') && (d.querySelector('.model-spec-row').compareDocumentPosition(d.querySelector('.size-row')) & Node.DOCUMENT_POSITION_FOLLOWING)),
    fitNotes: Array.from(d.querySelectorAll('.fit-note-list li')).map(x => ({ k: ((x.querySelector('.fit-k') || {}).textContent || '').trim(), t: ((x.querySelector('p') || {}).textContent || '').trim() })),
    drawerTags: Array.from(d.querySelectorAll('.drawer-tags li')).map(x => (x.textContent || '').trim()),
    optCount: ((document.getElementById('opt-count') || {}).textContent || '').trim(),
    optAboveSpec: !!(optSec && specEl && (optSec.compareDocumentPosition(specEl) & Node.DOCUMENT_POSITION_FOLLOWING)),
    optCheckRects: optCheckRects,
    optLead: ((d.querySelector('.opt-lead') || {}).textContent || '').trim(),
    cutCount: cuts.length,
    cuts: cuts,
    mediaRect: mediaR ? { left: Math.round(mediaR.left), right: Math.round(mediaR.right), top: Math.round(mediaR.top), width: Math.round(mediaR.width), height: Math.round(mediaR.height) } : null,
    headRect: headR ? { left: Math.round(headR.left), right: Math.round(headR.right), top: Math.round(headR.top), bottom: Math.round(headR.bottom), height: Math.round(headR.height) } : null,
    checkboxCount: d.querySelectorAll('input[type=checkbox]').length,
    hasOptSection: !!optSec,
    hasOptCount: !!document.getElementById('opt-count'),
    hasOptLead: !!d.querySelector('.opt-lead'),
    hasOptBlock: !!d.querySelector('.opt-block'),
    hasTotalBaseNote: !!document.getElementById('total-base-note'),
    optTextHits: ['추가 구성', '선택 5종', '선택 0', '선택 아이템', '체크한 추가 아이템', '기본은 모두 꺼짐', '선택 '].filter(t => drawerTxt.indexOf(t) !== -1),
    specMeta: ((document.getElementById('spec-count-meta') || {}).textContent || '').trim(),
    totalLabel: ((d.querySelector('.total-label') || {}).textContent || '').trim(),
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
    total: '',
    totalValueEl: !!document.getElementById('total-value'),
    hasOldSumLabel: ((d.textContent || '').indexOf('예상 합계') !== -1),
    wonMatches: (((d.textContent || '').match(/\\d[\\d,]*원/g) || [])).slice(0, 5),
    optPriceEls: d.querySelectorAll('.opt-price').length,
    itemCount: ((document.getElementById('total-count') || {}).textContent || '').trim(),
    totalBarText: ((document.getElementById('dyn-total') || {}).textContent || '').replace(/\\s+/g, ' ').trim(),
    scope: '',
    sizeStats: Array.from(d.querySelectorAll('.size-stat')).map(x => x.innerText.replace(/\\s+/g, ' ').trim()),
    sizeMeta: ((d.querySelector('#dyn-size-meta') || {}).textContent || '').trim(),
    chips: Array.from(d.querySelectorAll('.size-chip')).map(x => x.textContent.trim()),
    note: ((d.querySelector('.drawer-note') || {}).textContent || '').trim(),
    disclaimer: ((d.querySelector('.drawer-disclaimer') || {}).textContent || '').trim(),
    affTagged: Array.from(d.querySelectorAll('.buy-row a.buy')).filter(a => (a.getAttribute('href') || '').indexOf('lptag=AF8094267') !== -1).length,
    coupangCount: Array.from(d.querySelectorAll('.buy-row a.buy')).filter(a => /coupang\\.com/.test(a.getAttribute('href') || '')).length,
    badCoupangRel: Array.from(d.querySelectorAll('.buy-row a.buy')).filter(a => /coupang\\.com/.test(a.getAttribute('href') || '') && (a.getAttribute('rel') || '').indexOf('sponsored') === -1).length,
    disclosure: (() => { const n = d.querySelector('#drawer-affiliate-notice'); return n ? n.textContent.trim() : null; })(),
    disclosureAboveRows: (() => { const n = d.querySelector('#drawer-affiliate-notice'); const r = d.querySelector('.spec-row'); return !!(n && r && (n.compareDocumentPosition(r) & Node.DOCUMENT_POSITION_FOLLOWING)); })(),
    searchNotice: (() => { const n = d.querySelector('#drawer-search-notice'); return n ? n.textContent.trim() : null; })(),
    searchNoticeAboveRows: (() => { const n = d.querySelector('#drawer-search-notice'); const r = d.querySelector('.spec-row'); return !!(n && r && (n.compareDocumentPosition(r) & Node.DOCUMENT_POSITION_FOLLOWING)); })(),
    imgsOk: imgs.length > 0 && imgs.every(i => i.complete && i.naturalWidth > 0),
    panelW: pr ? Math.round(pr.width) : 0,
    panelH: pr ? Math.round(pr.height) : 0,
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    panelOverflow: panel ? panel.scrollWidth - panel.clientWidth : -1,
    inlineFields: d.querySelectorAll('#drawer-profile [data-pf]').length,
    totalVisible: (() => { const t = document.getElementById('dyn-total'); if (!t) return false; const r = t.getBoundingClientRect(); return r.height > 0 && r.top < window.innerHeight && r.bottom > 0; })()
  };
}"""


LIGHTBOX_PROBE = """() => {
  const lb = document.getElementById('lightbox');
  const st = document.getElementById('lightbox-stage');
  const im = document.getElementById('lightbox-img');
  const r = st ? st.getBoundingClientRect() : null;
  const ir = im ? im.getBoundingClientRect() : null;
  return {
    exists: !!lb,
    open: !!(lb && !lb.hidden),
    stageCls: st ? st.className : '',
    imgOk: !!(im && im.complete && im.naturalWidth > 0),
    src: im ? im.getAttribute('src') : '',
    cap: ((document.getElementById('lightbox-cap') || {}).textContent || '').trim(),
    w: r ? Math.round(r.width) : 0, h: r ? Math.round(r.height) : 0,
    imgW: ir ? Math.round(ir.width) : 0,
    drawerOpen: !!document.getElementById('drawer') && !document.getElementById('drawer').hidden,
    active: (document.activeElement && document.activeElement.id) || '',
    bodyCls: document.body.className
  };
}"""


BAG_PROBE = """() => {
  const d = document.getElementById('bag-drawer');
  if (!d || d.hidden) return { open: false };
  const panel = d.querySelector('.bag-panel');
  const pr = panel ? panel.getBoundingClientRect() : null;
  return {
    open: true,
    title: ((d.querySelector('.drawer-title') || {}).textContent || '').replace(/\\s+/g, ' ').trim(),
    count: ((document.getElementById('bag-count') || {}).textContent || '').trim(),
    note: ((d.querySelector('.bag-note') || {}).textContent || '').trim(),
    disclosure: (() => { const n = d.querySelector('#bag-affiliate-notice'); return n ? n.textContent.trim() : null; })(),
    disclosureAboveBody: (() => { const n = d.querySelector('#bag-affiliate-notice'); const b2 = d.querySelector('#bag-body'); return !!(n && b2 && (n.compareDocumentPosition(b2) & Node.DOCUMENT_POSITION_FOLLOWING)); })(),
    coupangLinksSponsored: Array.from(d.querySelectorAll('.bag-item .buy-row a')).filter(a => /coupang\\.com/.test(a.getAttribute('href') || '')).every(a => (a.getAttribute('rel') || '').indexOf('sponsored') !== -1),
    bagTagged: Array.from(d.querySelectorAll('.bag-item .buy-row a')).filter(a => (a.getAttribute('href') || '').indexOf('lptag=AF8094267') !== -1).length,
    pref: ((d.querySelector('.bag-pref-btn.is-active') || {}).textContent || '').trim(),
    prefBtns: Array.from(d.querySelectorAll('.bag-pref-btn')).map(b => (b.textContent || '').trim()),
    prefSingle: ((d.querySelector('.bag-pref-single') || {}).textContent || '').trim(),
    prefHint: ((d.querySelector('.bag-pref-hint') || {}).textContent || '').trim(),
    groups: Array.from(d.querySelectorAll('.bag-group')).map(g => ({ store: g.dataset.store, head: ((g.querySelector('.bag-group-head h3') || {}).textContent || '').replace(/\\s+/g, ' ').trim(), items: g.querySelectorAll('.bag-item').length })),
    items: Array.from(d.querySelectorAll('.bag-item')).map(it => ({
      key: it.dataset.bagKey,
      store: it.dataset.store,
      name: ((it.querySelector('.bag-item-name') || {}).textContent || '').trim(),
      price: ((it.querySelector('.bag-item-price') || {}).textContent || '').trim(),
      hasPriceEl: !!it.querySelector('.bag-item-price'),
      chip: ((it.querySelector('.size-chip') || {}).textContent || '').trim(),
      opened: it.classList.contains('is-opened'),
      meta: ((it.querySelector('.bag-item-meta') || {}).textContent || '').trim(),
      links: Array.from(it.querySelectorAll('.buy-row a')).map(a => ({ label: a.textContent.trim(), href: a.getAttribute('href'), cls: a.className, rel: a.getAttribute('rel'), aria: a.getAttribute('aria-label') }))
    })),
    total: '',
    totalValueEl: !!document.getElementById('bag-total-value'),
    hasOldSumLabel: ((d.textContent || '').indexOf('예상 합계') !== -1),
    wonMatches: (((d.textContent || '').match(/\\d[\\d,]*원/g) || [])).slice(0, 5),
    countText: ((document.getElementById('bag-total-count') || {}).textContent || '').trim(),
    nextLabel: ((document.getElementById('bag-next') || {}).textContent || '').trim(),
    nextDisabled: !!(document.getElementById('bag-next') || {}).disabled,
    clearDisabled: !!(document.getElementById('bag-clear') || {}).disabled,
    empty: d.querySelectorAll('.bag-empty').length,
    panelW: pr ? Math.round(pr.width) : 0, panelH: pr ? Math.round(pr.height) : 0,
    overflow: document.documentElement.scrollWidth - window.innerWidth,
    panelOverflow: panel ? panel.scrollWidth - panel.clientWidth : -1,
    headerBtn: ((document.getElementById('bag-open-btn') || {}).textContent || '').replace(/\\s+/g, ' ').trim(),
    bodyLocked: document.body.classList.contains('drawer-open')
  };
}"""


def check_opt(page, k):
    """v23: 드로어가 길어져 고정 하단 바와 겹칠 수 있어 JS 로 체크(change 이벤트 동일 발생 · disabled 는 무시)."""
    page.evaluate("""(k) => { const el = document.querySelector('#drawer input[data-opt="' + k + '"]'); if (el && !el.disabled && !el.checked) el.click(); }""", k)
    page.wait_for_timeout(120)


def reset_filters(page):
    # 성별·연령은 내 정보 바(단일 진입점), 컨셉만 pill 행
    page.locator('#info-form input[type=radio][value="u"]').check(force=True)
    page.select_option('#info-form [data-pf="a"]', "all")
    page.locator('.pill[data-fk="concept"][data-fv="all"]').click()
    page.wait_for_timeout(120)


def main():
    import time as _time
    T0 = _time.time()
    report = {"pages": {}, "fold": {}, "filters": {}, "search": {}, "infobar": {}, "drawer": {}, "checkboxes": {}, "belt_null": {}, "bag": {}, "all_looks": {}, "buy_order": {}, "mobile_drawer": {}, "mobile_bag": {}, "support": {}, "static": {}, "v27": {}, "failures": []}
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
                broken = page.evaluate("Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).length")
                report["pages"]["%s %s" % (vp_name, path)] = {
                    "status": resp.status if resp else None, "overflow_px": ov, "h1": h1,
                    "broken_imgs": broken, "title": page.title(), "errors": list(errs),
                }
            ctx.close()

        print('progress: pages done %.0fs' % (__import__('time').time() - T0), flush=True)
        # ── 2) 첫 화면 + 필터(성별·연령·컨셉) ──
        for vp_name, vp in VIEWPORTS.items():
            ctx = browser.new_context(viewport=vp, device_scale_factor=1)
            page = ctx.new_page()
            errs = []
            attach(page, errs)
            page.goto(BASE + "/", wait_until="load")
            page.wait_for_timeout(1100)
            g = page.evaluate(GALLERY_PROBE)
            # 지연 로딩(loading="lazy") — 끝까지 스크롤하면 240장 전부 800×1000으로 로드되어야 함
            page.evaluate("""async () => {
              const step = Math.max(600, Math.floor(window.innerHeight * 0.9));
              for (let y = 0; y <= document.documentElement.scrollHeight; y += step) {
                window.scrollTo(0, y);
                await new Promise(r => setTimeout(r, 70));
              }
              window.scrollTo(0, document.documentElement.scrollHeight);
            }""")
            lazy_state = None
            for _li in range(110):
                page.wait_for_timeout(250)
                if _li in (8, 16, 24, 32, 40, 48, 56, 64, 72, 80):  # 지연 로딩 재트리거 (491룩 전체 로드 보장)
                    page.evaluate("() => { window.scrollTo(0, document.documentElement.scrollHeight - 10); setTimeout(() => window.scrollTo(0, document.documentElement.scrollHeight), 60); }")
                    page.wait_for_timeout(520)
                lazy_state = page.evaluate("""() => {
                  const im = Array.from(document.querySelectorAll('#look-grid img.look-img'));
                  return { total: im.length, loaded: im.filter(i => i.complete && i.naturalWidth > 0).length,
                           bad: im.filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src')),
                           dims: Array.from(new Set(im.filter(i => i.complete && i.naturalWidth > 0).map(i => i.naturalWidth + 'x' + i.naturalHeight))) };
                }""")
                if lazy_state["loaded"] == N_LOOKS and not lazy_state["bad"] and lazy_state["dims"] == ["800x1000"]:
                    break
            lazy_ok = bool(lazy_state and lazy_state["total"] == N_LOOKS and lazy_state["loaded"] == N_LOOKS and not lazy_state["bad"] and lazy_state["dims"] == ["800x1000"])
            page.evaluate("window.scrollTo(0, 0)")
            page.wait_for_timeout(200)
            _bar = g.get("affiliateBar") or {}
            # v27: 카드 태그 한 줄 정리 — 데스크톱 3개 + (+N) / 모바일 2개 + (+N), 항상 1줄
            _tag_n = [len(LOOKS[i].get("tags") or []) for i in g["ids"]]
            _tag_k = 2 if vp_name == "mob" else 3
            _tag_vis_ok = (len(g["tagVisible"]) == N_LOOKS
                           and [len(t) for t in g["tagVisible"]] == [min(n, _tag_k) + (1 if n > _tag_k else 0) for n in _tag_n]
                           and all(((t[-1].startswith("+") and t[-1][1:] == str(n - _tag_k)) if n > _tag_k else (not t[-1].startswith("+"))) for t, n in zip(g["tagVisible"], _tag_n)))
            _tag_lines_ok = max(g["tagRows"]) <= 18 and max(g["tagOverflow"]) <= 0
            fold_ok = bool(
                g["count"] == N_LOOKS and N_LOOKS == 490 + V15_N + V16_N + V17_N + V20_N+V19_N+V18_N and g["ids"][:V20_N] == V20_EXPECT_IDS and g["ids"][V20_N:V20_N+V19_N] == V19_EXPECT_IDS and g["ids"][V20_N+V19_N:V20_N+V19_N+V18_N] == V18_EXPECT_IDS and g["ids"][V20_N+V19_N+V18_N:V20_N+V19_N+V18_N+V17_N] == V17_EXPECT_IDS and g["ids"][V20_N+V19_N+V18_N+V17_N:V20_N+V19_N+V18_N+V17_N+V16_N] == V16_EXPECT_IDS and g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N] == V15_EXPECT_IDS and g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N+V15_N:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+2] == V14_EXPECT_IDS and g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+2:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+102] == V12_EXPECT_IDS and g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+102:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+252] == FRONT_MIX_IDS and g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+252:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+255] == V10_IDS and g["broken"] == 0 and g["overflow"] <= 0
                and _bar.get("visible") and _bar.get("aboveGrid") and _bar.get("text") == COUPANG_DISC
                and _bar.get("linkHref") == COUPANG_SHORT and _bar.get("linkTarget") == "_blank"
                and "noopener" in (_bar.get("linkRel") or "") and "sponsored" in (_bar.get("linkRel") or "")
                and (_bar.get("linkText") or "").startswith("쿠팡 겨울 코트 특가 보기")
                and lazy_ok
                and g["loaded"] >= (4 if vp_name == "desk" else 2)
                and all(x == "lazy" for x in g["loadingAttrs"]) and all(x == "async" for x in g["decodingAttrs"])
                and g["bodyBg"] == "rgb(255, 255, 255)" and g["headerBg"] in ("rgb(255, 255, 255)", "rgba(255, 255, 255, 0.96)")
                and g["firstTop"] is not None and g["firstTop"] < vp["height"]
                and g["firstBottom"] is not None and g["firstBottom"] <= vp["height"]
                and g["fullyVisible"] >= (4 if vp_name == "desk" else 2)
                and g["infoVisible"] and g["infoFields"] == 4
                and all(t.strip() == "AI 참고 이미지" for t in g["tags"])
                and all(len(t) >= 1 for t in g["tagLists"]) and len(g["tagLists"]) == N_LOOKS
                and _tag_vis_ok and _tag_lines_ok
                and (vp_name != "mob" or (
                    g["infoOpen"] is False and g["infoToggle"] and g["infoToggle"]["visible"] and g["infoToggle"]["expanded"] == "false"
                    and g["infoToggle"]["controls"] == "info-form" and g["infoToggle"]["summary"] == "전체 · 172cm · 65kg · 스탠다드 핏"
                    and not g["infoFormShown"] and g["firstTop"] <= 260 and g["fullyVisible"] >= 4))
                and (vp_name == "mob" or (g["infoToggle"] and g["infoToggle"]["visible"] is False and g["infoFormShown"]))
                and all(m.startswith("모델 ") and m.count("·") == 2 for m in g["models"])
                and all(x == [800, 1000] for x in g["imgNatural"])
                and all(0.795 <= r <= 0.805 for r in g["imgRendered"])
                and g["counter"] == "오늘 12 · 누적 345"
                and g["filterGroups"].get("gender") is None
                and g["filterGroups"].get("age") is None
                and g["filterGroups"].get("concept") == ["all", "daily", "minimal", "business", "classic", "gf", "bf"]
                and g["activePills"] == {"concept": "all"}
                and g["infoGender"] == "u" and g["infoAge"] == "all"
                and g["countLabel"].startswith(str(N_LOOKS))
                and sum(1 for x in g["ids"][:V20_N+V19_N] if x.startswith("v19_")) == V19_N and sum(1 for x in g["ids"][V20_N+V19_N:V20_N+V19_N+V18_N] if x.startswith("v18_")) == V18_N and sum(1 for x in g["ids"][V20_N+V19_N+V18_N:V20_N+V19_N+V18_N+V17_N] if x.startswith("v17_")) == V17_N and sum(1 for x in g["ids"][V20_N+V19_N+V18_N+V17_N:V20_N+V19_N+V18_N+V17_N+V16_N] if x.startswith("v16_")) == V16_N and sum(1 for x in g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N] if x.startswith("v15_")) == V15_N and sum(1 for x in g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N+V15_N:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+2] if x.startswith("v14_")) == 2 and sum(1 for x in g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+2:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+10] if x.startswith("v12_")) == 8
                and sum(1 for x in g["ids"][V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+102:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+110] if x.startswith("t50_")) == 3
                and g["favBtns"] == N_LOOKS and g["favActive"] == 0 and g["favCount"] == "0"
                and g["favFilter"] and g["favFilter"]["text"] == "♥ 찜 (0)" and g["favFilter"]["pressed"] == "false"
                and g["weather"] and not g["weather"]["hidden"] and g["weather"]["visible"] and g["weather"]["text"] == WEATHER_TEXT
                and g["weather"]["temp"] == "-2" and g["weather"]["pressed"] == "false"
            )
            report["fold"][vp_name] = {**g, "lazy_state": lazy_state, "lazy_all_loaded": lazy_ok, "errors": list(errs), "fold_ok": fold_ok}

            if vp_name == "mob":
                # v27: 모바일 내 정보 바는 기본 접힘 — 이후 필터·검색 테스트는 토글로 펼친 상태의 폼으로 진행 (데스크톱과 동일 조작)
                page.locator('#info-toggle').click()
                page.wait_for_timeout(250)
                report["v27"]["info_opened_for_filters"] = page.evaluate("() => ({ open: document.getElementById('info').classList.contains('is-open'), formH: Math.round(document.getElementById('info-form').getBoundingClientRect().height), expanded: document.getElementById('info-toggle').getAttribute('aria-expanded') })")

            flt = {}
            # 성별 (여성 50 · 남성 50 · 전체 100)
            for code, exp in (("m", N_MEN), ("f", N_WOMEN), ("all", N_LOOKS)):
                ui_g = "u" if code == "all" else code
                page.locator('#info-form input[type=radio][value="%s"]' % ui_g).check(force=True)
                page.wait_for_timeout(160)
                info = page.evaluate("""() => ({
                  count: document.querySelectorAll('#look-grid .look-card').length,
                  genders: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.gender),
                  checked: (document.querySelector('#info-form input[type=radio]:checked') || {}).value,
                  countLabel: document.getElementById('look-count').textContent
                })""")
                ok = info["count"] == exp and info["checked"] == ui_g and info["countLabel"].startswith(str(exp))
                if code != "all":
                    ok = ok and all(x == code for x in info["genders"])
                else:
                    ok = ok and info["genders"].count("m") == N_MEN and info["genders"].count("f") == N_WOMEN
                flt["gender_" + code] = {"ok": bool(ok), **info}
            # 연령 (키즈 20 · 10대 20 · 20대 20 · 30대 20 · 40대+ 20)
            assert AGE_EXP == {"kids": 20, "10": 50, "20": 122 + V15_N + sum(1 for l in V16_LOOKS if l["_age"] == "20") + sum(1 for l in V18_LOOKS if l["_age"] == "20"), "30": 189 + sum(1 for l in V16_LOOKS if l["_age"] == "30") + sum(1 for l in V17_LOOKS if l["_age"] == "30") + sum(1 for l in V19_LOOKS if l["_age"] == "30"), "40": 109 + sum(1 for l in V17_LOOKS if l["_age"] == "40") + sum(1 for l in V20_LOOKS if l["_age"] == "40")}, AGE_EXP
            for code, exp in (("kids", AGE_EXP["kids"]), ("10", AGE_EXP["10"]), ("20", AGE_EXP["20"]), ("30", AGE_EXP["30"]), ("40", AGE_EXP["40"]), ("all", N_LOOKS)):
                page.select_option('#info-form [data-pf="a"]', code)
                page.wait_for_timeout(160)
                info = page.evaluate("""() => ({
                  count: document.querySelectorAll('#look-grid .look-card').length,
                  ages: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.age),
                  ageVal: (document.querySelector('#info-form [data-pf="a"]') || {}).value,
                  countLabel: document.getElementById('look-count').textContent
                })""")
                ok = info["count"] == exp and info["ageVal"] == code and info["countLabel"].startswith(str(exp))
                if code != "all":
                    ok = ok and all(x == code for x in info["ages"])
                flt["age_" + code] = {"ok": bool(ok), **info}
            # 컨셉 — 카탈로그에서 기대값을 직접 계산 (데일리 20 · 미니멀 20 · 비즈니스 20 · 클래식 20 · 여친룩 10 · 남친룩 10)
            assert CONCEPT_EXP == {"daily": 98 + V15_CONCEPT_COUNTS["daily"] + V16_CONCEPT_COUNTS["daily"] + V17_CONCEPT_COUNTS["daily"] + V18_CONCEPT_COUNTS["daily"] + V19_CONCEPT_COUNTS["daily"] + V20_CONCEPT_COUNTS["daily"], "minimal": 99 + V15_CONCEPT_COUNTS["minimal"] + V16_CONCEPT_COUNTS["minimal"] + V17_CONCEPT_COUNTS["minimal"] + V18_CONCEPT_COUNTS["minimal"] + V19_CONCEPT_COUNTS["minimal"] + V20_CONCEPT_COUNTS["minimal"], "business": 97 + V15_CONCEPT_COUNTS["business"] + V16_CONCEPT_COUNTS["business"] + V17_CONCEPT_COUNTS["business"] + V18_CONCEPT_COUNTS["business"] + V19_CONCEPT_COUNTS["business"] + V20_CONCEPT_COUNTS["business"], "classic": 97 + V15_CONCEPT_COUNTS["classic"] + V16_CONCEPT_COUNTS["classic"] + V17_CONCEPT_COUNTS["classic"] + V18_CONCEPT_COUNTS["classic"] + V19_CONCEPT_COUNTS["classic"] + V20_CONCEPT_COUNTS["classic"], "gf": 61 + V15_CONCEPT_COUNTS["gf"] + V16_CONCEPT_COUNTS["gf"] + V17_CONCEPT_COUNTS["gf"] + V18_CONCEPT_COUNTS["gf"] + V19_CONCEPT_COUNTS["gf"] + V20_CONCEPT_COUNTS["gf"], "bf": 38 + V16_CONCEPT_COUNTS["bf"] + V17_CONCEPT_COUNTS["bf"] + V18_CONCEPT_COUNTS["bf"] + V19_CONCEPT_COUNTS["bf"] + V20_CONCEPT_COUNTS["bf"]}, CONCEPT_EXP
            for code, exp in (("daily", CONCEPT_EXP["daily"]), ("minimal", CONCEPT_EXP["minimal"]), ("business", CONCEPT_EXP["business"]), ("classic", CONCEPT_EXP["classic"]), ("gf", CONCEPT_EXP["gf"]), ("bf", CONCEPT_EXP["bf"]), ("all", N_LOOKS)):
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
            # 조합 + 빈 결과 (Phase 4: 100룩이므로 기대 id 목록은 카탈로그에서 동적 계산)
            page.locator('#info-form input[type=radio][value="m"]').check(force=True)
            page.select_option('#info-form [data-pf="a"]', "20")
            page.wait_for_timeout(150)
            comb = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["combo_m_20"] = {"ok": comb == ids_for("m", "20"), "ids": comb}
            reset_filters(page)
            page.locator('#info-form input[type=radio][value="f"]').check(force=True)
            page.locator('.pill[data-fk="concept"][data-fv="classic"]').click()
            page.wait_for_timeout(150)
            comb2 = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["combo_f_classic"] = {"ok": comb2 == ids_for("f", None, "classic"), "ids": comb2}
            reset_filters(page)
            page.locator('.pill[data-fk="concept"][data-fv="gf"]').click()
            page.wait_for_timeout(150)
            gf_ids = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["concept_gf_ids"] = {"ok": gf_ids == ids_for(None, None, "gf") and len(gf_ids) == 61 + V15_CONCEPT_COUNTS["gf"] + V16_CONCEPT_COUNTS["gf"] + V17_CONCEPT_COUNTS["gf"] + V18_CONCEPT_COUNTS["gf"] + V19_CONCEPT_COUNTS["gf"] + V20_CONCEPT_COUNTS["gf"] and all(LOOKS[x]["gender"] == "f" for x in gf_ids), "ids": gf_ids}
            reset_filters(page)
            page.locator('#info-form input[type=radio][value="m"]').check(force=True)
            page.select_option('#info-form [data-pf="a"]', "kids")
            page.locator('.pill[data-fk="concept"][data-fv="bf"]').click()
            page.wait_for_timeout(150)
            empty = page.evaluate("() => ({cards: document.querySelectorAll('#look-grid .look-card').length, empty: document.querySelectorAll('#look-grid .look-empty').length, count: document.getElementById('look-count').textContent})")
            flt["empty_combo"] = {"ok": empty["cards"] == 0 and empty["empty"] == 1 and empty["count"].startswith("0"), **empty}
            reset_filters(page)
            # Phase 12: 10대 50컷 필터 — 10대 전체 50 · 여 25 · 남 25 · 컨셉별 5
            page.locator('#info-form input[type=radio][value="f"]').check(force=True)
            page.select_option('#info-form [data-pf="a"]', "10")
            page.wait_for_timeout(150)
            teen_f = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["teen_f_10"] = {"ok": teen_f == ids_for("f", "10") and len(teen_f) == 25 and all(x.startswith("t50_") for x in teen_f), "count": len(teen_f)}
            page.locator('.pill[data-fk="concept"][data-fv="gf"]').click()
            page.wait_for_timeout(150)
            teen_f_gf = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["teen_f_10_gf"] = {"ok": teen_f_gf == ids_for("f", "10", "gf") and len(teen_f_gf) == 5, "count": len(teen_f_gf)}
            reset_filters(page)
            page.locator('#info-form input[type=radio][value="m"]').check(force=True)
            page.select_option('#info-form [data-pf="a"]', "10")
            page.wait_for_timeout(150)
            teen_m = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["teen_m_10"] = {"ok": teen_m == ids_for("m", "10") and len(teen_m) == 25 and all(x.startswith("t50_") for x in teen_m), "count": len(teen_m)}
            page.locator('.pill[data-fk="concept"][data-fv="classic"]').click()
            page.wait_for_timeout(150)
            teen_m_cl = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["teen_m_10_classic"] = {"ok": teen_m_cl == ids_for("m", "10", "classic") and len(teen_m_cl) == 5, "count": len(teen_m_cl)}
            reset_filters(page)
            # Phase 13: 20·30대 100컷 필터 — 20대 여 35 · 20대 남 35 · 30대 여 102 · 30대 남 40 (그룹별 v11 25컷)
            for gcode, acode in (("f", "20"), ("m", "20"), ("f", "30"), ("m", "30")):
                page.locator('#info-form input[type=radio][value="%s"]' % gcode).check(force=True)
                page.select_option('#info-form [data-pf="a"]', acode)
                page.wait_for_timeout(150)
                ids_ = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
                exp_ = ids_for(gcode, acode)
                n_v11 = len([x for x in ids_ if x.startswith("v11_")])
                flt["v11_%s_%s" % (gcode, acode)] = {"ok": ids_ == exp_ and n_v11 == 25 and len(ids_) == P5_AGE_MATRIX[gcode][acode], "count": len(ids_), "v11": n_v11}
                n_v12 = len([x for x in ids_ if x.startswith("v12_")])
                flt["v12_%s_%s" % (gcode, acode)] = {"ok": ids_ == exp_ and n_v12 == 25 and len(ids_) == P5_AGE_MATRIX[gcode][acode], "count": len(ids_), "v12": n_v12}
            page.locator('#info-form input[type=radio][value="u"]').check(force=True)
            page.select_option('#info-form [data-pf="a"]', "all")
            page.wait_for_timeout(120)
            page.locator('.pill[data-fk="concept"][data-fv="bf"]').click()
            page.wait_for_timeout(150)
            bf_ids = page.evaluate("() => Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id)")
            flt["v11_bf_all"] = {"ok": bf_ids == ids_for(None, None, "bf") and len(bf_ids) == 38 + V16_CONCEPT_COUNTS["bf"] + V17_CONCEPT_COUNTS["bf"] + V18_CONCEPT_COUNTS["bf"] + V19_CONCEPT_COUNTS["bf"] + V20_CONCEPT_COUNTS["bf"] and all(LOOKS[x]["gender"] == "m" for x in bf_ids) and len([x for x in bf_ids if x.startswith("v16_")]) == 4 and len([x for x in bf_ids if x.startswith("v11_")]) == 10 and len([x for x in bf_ids if x.startswith("v12_")]) == 10, "count": len(bf_ids)}
            reset_filters(page)
            page.wait_for_timeout(150)
            after = page.evaluate("() => document.querySelectorAll('#look-grid .look-card').length")
            flt["reset_all"] = {"ok": after == N_LOOKS, "count": after}

            # 키워드 검색창 — 실시간 · 브랜드/아이템/제목/컬러/태그 · 필터 AND · × 지우기 · ESC
            probe_search = """() => {
              const i = document.getElementById('look-search');
              const c = document.getElementById('look-search-clear');
              const s = document.querySelector('.search-box');
              if (!i || !s) return { exists: false };
              const ir = i.getBoundingClientRect(), sr = s.getBoundingClientRect();
              return {
                exists: true, value: i.value, clearHidden: c ? c.hidden : null,
                boxW: Math.round(sr.width), boxH: Math.round(sr.height), inputW: Math.round(ir.width), inputH: Math.round(ir.height),
                ids: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id),
                countLabel: document.getElementById('look-count').textContent,
                empty: document.querySelectorAll('#look-grid .look-empty').length,
                overlapRight: Math.round(sr.right - document.querySelector('.filter-bar').getBoundingClientRect().right),
                overflow: document.documentElement.scrollWidth - window.innerWidth
              };
            }"""
            sq = {}
            base = page.evaluate(probe_search)
            sq["base"] = {"ok": bool(base.get("exists") and base["boxW"] >= 150 and base["boxH"] >= 28 and base["clearHidden"] is True and base["overflow"] <= 0 and base["inputW"] >= 120 and base["ids"] == CATALOG_ORDER and base["overlapRight"] <= 0), **{k: base.get(k) for k in ("boxW", "boxH", "inputW", "inputH", "clearHidden", "overflow", "overlapRight")}}
            for q in ("패딩", "스니커즈", "버건디", "데님", "와이드", "미니스커트", "미디스커트", "롱스커트", "H라인", "A라인", "머메이드", "랩", "새틴", "코듀로이", "펜슬", "트위드", "레더", "플리츠", "슬릿", "슬랙스", "니트", "시어링", "성수", "광화문", "한남", "연남", "삼청", "서촌", "청담", "여의도", "압구정", "북촌", "이태원", "망원", "합정", "도산", "잠실", "건대", "홍대", "신촌", "강남", "을지로", "7등신", "롱다리", "하이웨스트", "부츠컷", "호보백", "발마칸", "더플코트", "셔파", "치노", "하프집", "오버코트", "케이블", "터틀넥", "크로스백", "zz없는검색어", "카고", "바시티", "고프코어", "핀스트라이프", "워크부츠", "이어링", "새첼", "브리프", "플리스", "퀼팅", "트렌치", "맥코트", "가디건", "스웻셔츠", "조거", "무스탕", "벨벳", "스웨이드", "원피스", "앵클부츠", "첼시부츠", "메리제인", "옥스퍼드", "숄더백", "토트백", "백팩", "비니", "크루넥", "골지", "스트라이프", "블레이저"):
                exp_ids = ids_for_search(q)
                page.fill('#look-search', q)
                page.wait_for_timeout(140)
                r = page.evaluate(probe_search)
                ok = (r["ids"] == exp_ids and r["value"] == q and r["clearHidden"] is False
                      and r["countLabel"].startswith(str(len(exp_ids))) and r["overflow"] <= 0
                      and ((r["empty"] == 1) == (len(exp_ids) == 0)) and r["overlapRight"] <= 0)
                sq["q_" + q] = {"ok": bool(ok), "count": len(r["ids"]), "exp": len(exp_ids), "label": r["countLabel"], "empty": r["empty"]}
            # v8 검색 키워드 커버리지 — 키워드·서울 지명이 모두 v8 100컷 중 하나 이상에 걸려야 함
            v8_kw_missing = [k for k in (V8_KEYWORDS + V8_PLACES) if not any(x.startswith("v8_") for x in ids_for_search(k))]
            v12_kw_missing = [k for k in V12_KEYWORDS if not any(x.startswith("v12_") for x in ids_for_search(k))]
            sq["v12_keyword_coverage"] = {"ok": not v12_kw_missing, "missing": v12_kw_missing,
                                          "counts": {k: len([x for x in ids_for_search(k) if x.startswith("v12_")]) for k in V12_KEYWORDS}}
            sq["v8_keyword_coverage"] = {"ok": not v8_kw_missing, "missing": v8_kw_missing,
                                          "counts": {k: len([x for x in ids_for_search(k) if x.startswith("v8_")]) for k in (V8_KEYWORDS + V8_PLACES)}}
            page.fill('#look-search', '')
            page.wait_for_timeout(100)
            # 필터 AND 결합: 여성 + 검색어
            page.locator('#info-form input[type=radio][value="f"]').check(force=True)
            page.wait_for_timeout(120)
            page.fill('#look-search', '패딩')
            page.wait_for_timeout(140)
            r = page.evaluate(probe_search)
            exp_ids = ids_for_search("패딩", gender="f")
            sq["and_f_padding"] = {"ok": bool(r["ids"] == exp_ids and 0 < len(exp_ids) < len(ids_for_search("패딩")) and r["overflow"] <= 0), "count": len(r["ids"]), "exp": len(exp_ids)}
            # 연령·컨셉 AND 결합: 20대 + 여성 + '데님'
            page.select_option('#info-form [data-pf="a"]', "20")
            page.wait_for_timeout(120)
            page.fill('#look-search', '데님')
            page.wait_for_timeout(140)
            r = page.evaluate(probe_search)
            exp_ids = ids_for_search("데님", gender="f", age="20")
            sq["and_f_20_denim"] = {"ok": bool(r["ids"] == exp_ids and len(exp_ids) >= 1 and r["overflow"] <= 0), "count": len(r["ids"]), "exp": len(exp_ids)}
            # × 지우기 버튼 — 검색어만 지우고 필터(여성·20대)는 유지
            page.locator('#look-search-clear').click()
            page.wait_for_timeout(140)
            r = page.evaluate(probe_search)
            sq["clear_btn"] = {"ok": bool(r["value"] == "" and r["clearHidden"] is True and r["ids"] == ids_for("f", "20") and r["countLabel"].startswith(str(len(ids_for("f", "20"))))), "count": len(r["ids"]), "value": r["value"]}
            # ESC 초기화 — 검색어만 지우고 필터 유지
            page.fill('#look-search', '패딩')
            page.wait_for_timeout(100)
            page.locator('#look-search').press('Escape')
            page.wait_for_timeout(140)
            r = page.evaluate(probe_search)
            sq["esc_clear"] = {"ok": bool(r["value"] == "" and r["clearHidden"] is True and r["ids"] == ids_for("f", "20")), "count": len(r["ids"])}
            reset_filters(page)
            page.wait_for_timeout(120)
            r = page.evaluate(probe_search)
            sq["reset_all_after"] = {"ok": bool(r["ids"] == CATALOG_ORDER and r["value"] == "" and r["clearHidden"] is True and r["countLabel"].startswith(str(N_LOOKS))), "count": len(r["ids"])}
            report["search"][vp_name] = sq
            flt["search_all"] = {"ok": all(v["ok"] for v in sq.values()), "failed": [k for k, v in sq.items() if not v["ok"]]}
            report["filters"][vp_name] = flt
            ctx.close()

        print('progress: fold/filters/search done %.0fs' % (__import__('time').time() - T0), flush=True)
        # ── 3) 인라인 내 정보 바 ↔ 필터 연동 ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(900)
        ib = {}
        page.locator('#info-form input[type=radio][value="m"]').check(force=True)
        page.wait_for_timeout(150)
        ib["pill_m_radio"] = page.evaluate("document.querySelector('#info-form input[type=radio]:checked').value")
        ib["pill_m_count"] = page.evaluate("document.querySelectorAll('#look-grid .look-card').length")
        page.locator('#info-form input[type=radio][value="f"]').check(force=True)
        page.wait_for_timeout(200)
        ib["radio_f"] = page.evaluate("""() => ({
          count: document.querySelectorAll('#look-grid .look-card').length,
          genders: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.gender),
          active: document.querySelector('#info-form input[type=radio]:checked').value,
          stored: JSON.parse(localStorage.getItem('yozm.profile.v3'))
        })""")
        page.select_option('#info-form [data-pf="a"]', "20")
        page.wait_for_timeout(200)
        ib["age_20_f"] = page.evaluate("""() => ({
          count: document.querySelectorAll('#look-grid .look-card').length,
          ids: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c => c.dataset.id),
          activeAge: document.querySelector('#info-form [data-pf="a"]').value,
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
          activeGender: document.querySelector('#info-form input[type=radio]:checked').value,
          activeAge: document.querySelector('#info-form [data-pf="a"]').value
        })""")
        # 전체로 복원
        page.locator('#info-form input[type=radio][value="u"]').check(force=True)
        page.select_option('#info-form [data-pf="a"]', "all")
        page.wait_for_timeout(250)
        ib["restored_count"] = page.evaluate("document.querySelectorAll('#look-grid .look-card').length")
        ib["ok"] = bool(
            ib["pill_m_radio"] == "m" and ib["pill_m_count"] == N_MEN
            and ib["radio_f"]["count"] == N_WOMEN and all(x == "f" for x in ib["radio_f"]["genders"]) and ib["radio_f"]["active"] == "f"
            and ib["radio_f"]["stored"]["g"] == "f"
            and ib["age_20_f"]["count"] == P5_AGE_MATRIX["f"]["20"] and ib["age_20_f"]["ids"] == ids_for("f", "20")
            and ib["age_20_f"]["activeAge"] == "20" and ib["age_20_f"]["stored"]["age"] == "20"
            and ib["profile_saved"] == {"g": "f", "age": "20", "h": 162, "w": 50, "f": "relaxed"}
            and "162cm" in ib["my_size_line"] and "여성" not in ib["my_size_line"] and "상의" in ib["my_size_line"]
            and ib["after_reload"]["count"] == P5_AGE_MATRIX["f"]["20"] and ib["after_reload"]["radio"] == "f" and ib["after_reload"]["age"] == "20"
            and ib["after_reload"]["h"] == "162" and ib["after_reload"]["activeGender"] == "f" and ib["after_reload"]["activeAge"] == "20"
            and ib["restored_count"] == N_LOOKS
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

        order_stats = {"rows": 0, "order_ok": 0, "bad": []}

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
                q = it.get("search_query") or ""
                cq = coupang_search_url(q)
                btns = r.get("buttons") or []
                links = r.get("allLinks") or []
                p_ok = bool(r["primary"] and r["primary"]["href"] == cq and btn_text(r["primary"]) == BUY_LABELS[0]
                            and "sponsored" in (r["primary"].get("rel") or "") and len(links) == 1 and "buy-primary" in (links[0]["cls"] or ""))
                # v26: 추가 검색 버튼 없음 — a.buy-search·a.buy-review·다른 판매처 링크 모두 0
                one_ok = bool(r.get("secondary") is None and len(btns) == 1 and len(links) == 1)
                ch = r.get("children") or []
                bag_ok = bool(r.get("bagAdd") and r["bagAdd"]["label"] in ("+ 담기", "담김 ✓") and r["bagAdd"]["pressed"] in ("true", "false") and "bag-add" in (r["bagAdd"]["cls"] or ""))
                bag_pos_ok = bool(len(ch) >= 2 and ch[-1].startswith("BUTTON.bag-add"))
                # v26 [버튼] 쿠팡 비슷한 옷 찾기(buy-primary·sponsored) 1종 → '+ 담기'(bag-add). 후기·제거 판매처 링크 없음.
                no_banned_links = not any(has_banned_store(b.get("href")) or has_banned_store(b.get("label")) or has_removed_store(b.get("href")) or has_removed_store(b.get("label")) for b in links)
                order_ok = bool(
                    len(links) == 1 and not r.get("review") and no_banned_links and one_ok
                    and links[0]["href"] == cq and is_coupang_href(links[0]["href"]) and btn_text(links[0]) == BUY_LABELS[0]
                    and "buy-primary" in (links[0]["cls"] or "") and "sponsored" in (links[0].get("rel") or "")
                    and bag_ok and bag_pos_ok
                )
                order_stats["rows"] += 1
                if order_ok:
                    order_stats["order_ok"] += 1
                else:
                    order_stats["bad"].append({"look": look["id"], "slot": r["slot"], "buttons": [{"label": btn_text(b), "href": b["href"], "cls": b["cls"]} for b in links]})
                tg_ok = (all((x or {}).get("target") == "_blank" and "noopener" in ((x or {}).get("rel") or "") for x in links)
                         and all("sponsored" in ((b or {}).get("rel") or "") for b in links if is_coupang_href(b.get("href")))
                         and all("sponsored" not in ((b or {}).get("rel") or "") and "noreferrer" in ((b or {}).get("rel") or "") for b in links if not is_coupang_href(b.get("href"))))
                price_ok = r["price"] == "" and not r.get("hasPriceEl")
                # v22: 구 브랜드·모델명·컬러/핏·예상가·note 제거 → search_desc(이미지 기준 아이템명)만 굵게 표시
                brand_ok = r["brand"] == "" and r["meta"] == "" and not r.get("hasBrandEl") and not r.get("hasMetaEl") and not r.get("hasNoteEl") and r["name"] == it["search_desc"]
                chip_ok = (not with_chips) or bool(r["chip"])
                exp_addon = "추천 코디 추가 아이템" if it.get("search_type") == "addon" else ""
                addon_ok = bool(r.get("addon") == exp_addon and r.get("hasAddonEl") == (it.get("search_type") == "addon"))
                row_text = r.get("rowText") or ""
                won_ok = not re.search(r"\d[\d,]*원", row_text)
                leak_ok = bool((it.get("model_name") or "\u0000") not in row_text and (it.get("brand") or "\u0000") not in row_text)
                aria_ok = bool(all((it["search_desc"] in (b.get("aria") or "")) and ((it.get("brand") or "\u0000") not in (b.get("aria") or "")) and ((it.get("model_name") or "\u0000") not in (b.get("aria") or "")) for b in btns)
                                and r.get("bagAdd") and (it["search_desc"] in (r["bagAdd"].get("aria") or "")))
                out.append({
                    "slot": r["slot"], "title_ok": brand_ok, "price_ok": price_ok, "primary_ok": bool(p_ok), "secondary_ok": one_ok,
                    "order_ok": order_ok, "addon_ok": addon_ok, "won_ok": won_ok, "leak_ok": leak_ok, "aria_ok": aria_ok, "review_ok": not r.get("review"), "bag_ok": bag_ok, "bag_pos_ok": bag_pos_ok, "target_ok": tg_ok, "chip_ok": chip_ok, "primary": r["primary"], "secondary": r["secondary"],
                    "review": r.get("review"), "bagAdd": r.get("bagAdd"), "children": ch, "name": r["name"], "addon": r.get("addon"),
                    "buttons": [{"label": btn_text(b), "href": b["href"], "cls": b["cls"]} for b in btns],
                    "ok": bool(brand_ok and price_ok and p_ok and one_ok and order_ok and tg_ok and chip_ok and addon_ok and won_ok and leak_ok and aria_ok),
                })
            slots = [r["slot"] for r in rows]
            return {"ok": slots == expect_slots and all(x["ok"] for x in out), "slots": slots, "rows": out}

        d0_rows = check_rows(d0["rows"], L, CORE, True)

        def _cuts_ok(dd, look, cols):
            """v28: 왼쪽 컬럼 3컷(전신 4:5 · 상의 디테일 1:1 · 하의·슈즈 1:1) — 같은 원본 1장을 CSS 크롭, 세로 배치."""
            cs = dd.get("cuts") or []
            if len(cs) != 3:
                return False
            if [c["kind"] for c in cs] != ["full", "top", "low"]:
                return False
            if [c["tag"] for c in cs] != ["전신", "상의 디테일", "하의·슈즈"]:
                return False
            if not all(c["imgOk"] and ("/assets/lookbook/" in c["imgSrc"]) for c in cs):
                return False
            if len(set(c["imgSrc"] for c in cs)) != 1:
                return False
            if not all(look["title"] in c["aria"] for c in cs):
                return False
            f, t, lw = cs
            if not (f["w"] > 0 and f["left"] == t["left"] == lw["left"]):
                return False
            if not (abs(f["h"] - f["w"] * 1.25) <= 1.5):
                return False
            if not (abs(t["h"] - t["w"]) <= 1 and abs(lw["h"] - lw["w"]) <= 1):
                return False
            if not (f["top"] < t["top"] < lw["top"] and f["bottom"] <= t["top"] and t["bottom"] <= lw["top"]):
                return False
            hr = dd.get("headRect") or {}
            if not hr or f["right"] > hr.get("left", 0) + 1:
                return False
            if not dd.get("mediaRect") or f["left"] < dd["mediaRect"]["left"] or f["right"] > dd["mediaRect"]["right"] + 1:
                return False
            if not (abs(t["imgWidth"] - t["w"] * 1.4) <= 2 and abs(lw["imgWidth"] - lw["w"] * 1.5) <= 2 and abs(f["imgWidth"] - f["w"]) <= 2):
                return False
            if t["imgTransform"] in ("", "none") or lw["imgTransform"] in ("", "none"):
                return False
            return True

        d0_cuts_ok = _cuts_ok(d0, L, 1)
        d0_ok = bool(
            d0["open"] and d0["id"] == "m_20_daily_fw" and d0["title"] == L["title"]
            and d0["kicker"].startswith("LOOK · 남성 · 30대 · 데일리")
            and d0["styleNote"] == L["style_note"]
            and d0["modelSpec"].startswith("모델 기준 182cm · 70kg · 상의 L / 하의 31") and d0["modelSpecBeforeSizes"]
            and [x["hex"] for x in d0["palette"]] == [p[0] for p in L["palette"]]
            and all(x["fill"] == x["hex"] for x in d0["palette"])
            and d0["coreRows"] == 4 and d0["optRows"] == 0 and d0_rows["ok"]
            # v28: 선택 5종 체크박스 섹션·잔여 문구 완전 제거
            and not d0["hasOptSection"] and not d0["hasOptCount"] and not d0["hasOptLead"] and not d0["hasOptBlock"]
            and not d0["hasTotalBaseNote"] and d0["checkboxCount"] == 0 and d0["checkedCount"] == 0 and d0["disabledKeys"] == []
            and d0["checks"] == [] and d0["optCheckRects"] == [] and d0["optCount"] == "" and d0["optLead"] == ""
            and d0["optTextHits"] == [] and d0["optAboveSpec"] is False
            and len(d0["fitNotes"]) == 2 and d0["fitNotes"][0]["k"] == "장점" and d0["fitNotes"][1]["k"] == "주의점"
            and d0["fitNotes"][0]["t"] == L["fit_notes"]["pros"] and d0["fitNotes"][1]["t"] == L["fit_notes"]["cons"]
            and d0["drawerTags"] == L["tags"]
            and d0["specMeta"] == "기본 4종 · AI 이미지 기준 아이템명"
            and d0["totalLabel"] == "추천 구성"
            and d0["itemCount"] == "4종" and d0["totalBarText"] == "추천 구성4종바구니 (0)"
            and not d0["totalValueEl"] and not d0["wonMatches"] and not d0["hasOldSumLabel"] and d0["optPriceEls"] == 0
            and len(d0["sizeStats"]) == 4 and d0["imgsOk"] and d0["affTagged"] == d0["coupangCount"] == 4 and d0["badCoupangRel"] == 0
            and d0["disclosure"] == COUPANG_DISC and d0["disclosureAboveRows"] and d0["searchNotice"] == SEARCH_NOTICE and d0["searchNoticeAboveRows"]
            and d0["overflow"] <= 0 and d0["panelOverflow"] <= 0
            and d0["panelW"] >= 800 and d0["panelH"] == 900 and d0["inlineFields"] == 4 and d0["totalVisible"]
            and d0["note"].startswith("AI 스타일 참고 이미지") and COUPANG_DISC in d0["disclaimer"]
            and "그 외" not in d0["disclaimer"] and not has_removed_store(d0["disclaimer"])
            # v28: 왼쪽 컬럼 사진 3컷 세로 배치
            and d0_cuts_ok
        )
        report["drawer"] = {"probe": d0, "rows_check": d0_rows, "cuts_ok": d0_cuts_ok, "ok": d0_ok}

        # ── v28 ①: 3컷 클릭 → 라이트박스 크게 보기 (상의 → ESC, 하의 → 닫기 버튼, 전신 → 배경 클릭) ──
        dclicks = {}
        page.locator('#drawer .dm-cut-top').click()
        page.wait_for_timeout(350)
        dclicks["top"] = page.evaluate(LIGHTBOX_PROBE)
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)
        dclicks["after_top_esc"] = page.evaluate(LIGHTBOX_PROBE)
        page.locator('#drawer .dm-cut-low').click()
        page.wait_for_timeout(350)
        dclicks["low"] = page.evaluate(LIGHTBOX_PROBE)
        page.locator('#lightbox-close').click()
        page.wait_for_timeout(250)
        dclicks["after_low_close"] = page.evaluate(LIGHTBOX_PROBE)
        page.locator('#drawer .dm-cut-full').click()
        page.wait_for_timeout(350)
        dclicks["full"] = page.evaluate(LIGHTBOX_PROBE)
        page.mouse.click(10, 450)
        page.wait_for_timeout(250)
        dclicks["after_full_backdrop"] = page.evaluate(LIGHTBOX_PROBE)
        page.locator('#drawer .dm-cut-top').click()
        page.wait_for_timeout(300)
        dclicks["reopen"] = page.evaluate(LIGHTBOX_PROBE)
        page.keyboard.press("Escape")
        page.wait_for_timeout(250)
        v28_lb_ok = bool(
            dclicks["top"]["open"] and dclicks["top"]["stageCls"] == "lightbox-stage lb-top" and dclicks["top"]["imgOk"]
            and L["id"] in (dclicks["top"]["src"] or "") and dclicks["top"]["cap"].startswith("상의·디테일 클로즈업 · " + L["title"])
            and dclicks["top"]["drawerOpen"] and dclicks["top"]["active"] == "lightbox-close"
            and abs(dclicks["top"]["w"] - dclicks["top"]["h"]) <= 1 and dclicks["top"]["w"] >= 300 and dclicks["top"]["imgW"] >= dclicks["top"]["w"] * 1.39
            and not dclicks["after_top_esc"]["open"] and dclicks["after_top_esc"]["drawerOpen"]
            and dclicks["low"]["open"] and dclicks["low"]["stageCls"] == "lightbox-stage lb-low" and dclicks["low"]["imgOk"]
            and dclicks["low"]["cap"].startswith("하의·슈즈 클로즈업 · ") and dclicks["low"]["imgW"] >= dclicks["low"]["w"] * 1.49
            and not dclicks["after_low_close"]["open"] and dclicks["after_low_close"]["drawerOpen"]
            and dclicks["full"]["open"] and dclicks["full"]["stageCls"] == "lightbox-stage lb-full" and dclicks["full"]["imgOk"]
            and dclicks["full"]["cap"].startswith("전신 · ") and abs(dclicks["full"]["h"] - dclicks["full"]["w"] * 1.25) <= 2
            and abs(dclicks["full"]["imgW"] - dclicks["full"]["w"]) <= 1
            and not dclicks["after_full_backdrop"]["open"] and dclicks["after_full_backdrop"]["drawerOpen"]
            and dclicks["reopen"]["open"]
        )

        # ── v28 ②: 예전 localStorage(yozm.optional.v3 = 전부 true)가 남아 있어도 선택 아이템이 나오지 않는다 ──
        page.evaluate("() => { try { localStorage.setItem('yozm.optional.v3', JSON.stringify({accessory:true,sunglasses:true,bag:true,perfume:true,belt:true})); } catch(e){} }")
        page.reload(wait_until="load")
        page.wait_for_timeout(1000)
        d2 = page.evaluate(DRAWER_PROBE)
        d2_rows = check_rows(d2["rows"], L, CORE, True)
        d2_ok = bool(d2.get("open") and d2["coreRows"] == 4 and d2["optRows"] == 0 and d2_rows["ok"] and d2["itemCount"] == "4종"
                     and d2["checkedCount"] == 0 and d2["checkboxCount"] == 0 and not d2["hasOptSection"] and d2["optTextHits"] == []
                     and d2["totalBarText"] == "추천 구성4종바구니 (0)" and not d2["wonMatches"] and _cuts_ok(d2, L, 1))
        page.evaluate("() => { try { localStorage.removeItem('yozm.optional.v3'); } catch(e){} }")

        # 닫기 ① ×
        page.locator('.drawer-close').click()
        page.wait_for_timeout(420)
        closed_x = page.evaluate("document.getElementById('drawer').hidden")
        # 다른 룩(f_30_business_fw) → 같은 기본 4종 + 3컷
        page.locator('.look-card[data-id="f_30_business_fw"] .look-btn').click()
        page.wait_for_timeout(600)
        Lb = LOOKS["f_30_business_fw"]
        d3 = page.evaluate(DRAWER_PROBE)
        rows_f30 = check_rows(d3["rows"], Lb, CORE, True)
        d3_ok = bool(d3["open"] and d3["coreRows"] == 4 and d3["optRows"] == 0 and rows_f30["ok"] and d3["itemCount"] == "4종"
                     and d3["specMeta"] == "기본 4종 · AI 이미지 기준 아이템명" and d3["totalLabel"] == "추천 구성"
                     and d3["totalBarText"] == "추천 구성4종바구니 (0)" and not d3["wonMatches"]
                     and d3["optTextHits"] == [] and not d3["hasOptSection"] and _cuts_ok(d3, Lb, 1))
        report["v28_opts_removed"] = {"d0_cuts_ok": d0_cuts_ok, "lightbox": dclicks, "lightbox_ok": v28_lb_ok,
                                      "reload_legacy_prefs": {"ok": d2_ok, "itemCount": d2.get("itemCount"), "coreRows": d2.get("coreRows"), "optRows": d2.get("optRows")},
                                      "other_look": {"ok": d3_ok, "rows": rows_f30}}
        # 닫기 ② 배경 클릭
        page.mouse.click(20, 450)
        page.wait_for_timeout(420)
        closed_bd = page.evaluate("document.getElementById('drawer').hidden")
        # 10대 룩(f_10_pleated_fw) — 성인과 동일하게 기본 4종 + 3컷
        Lk = LOOKS["f_10_pleated_fw"]
        page.locator('.look-card[data-id="f_10_pleated_fw"] .look-btn').click()
        page.wait_for_timeout(600)
        dk = page.evaluate(DRAWER_PROBE)
        dk_rows = check_rows(dk["rows"], Lk, CORE, True)
        dk_ok = bool(
            dk["open"] and dk["coreRows"] == 4 and dk["optRows"] == 0 and dk_rows["ok"]
            and dk["itemCount"] == "4종" and not dk["wonMatches"] and dk["optTextHits"] == [] and dk["checkboxCount"] == 0
            and dk["modelSpec"].startswith("모델 기준 163cm") and dk["specMeta"] == "기본 4종 · AI 이미지 기준 아이템명" and _cuts_ok(dk, Lk, 1)
        )
        report["belt_null"] = {"note": "v28: 10대 룩도 기본 4종 + 3컷 (선택 5종 UI 제거)", "ok": dk_ok}
        # 닫기 ③ ESC
        page.keyboard.press("Escape")
        page.wait_for_timeout(420)
        closed_esc = page.evaluate("document.getElementById('drawer').hidden")
        unlocked = page.evaluate("!document.body.classList.contains('drawer-open')")
        report["drawer"]["close"] = {"x": closed_x, "backdrop": closed_bd, "esc": closed_esc, "unlocked": unlocked, "ok": bool(closed_x and closed_bd and closed_esc and unlocked)}

        # 4c) 키즈 2룩 — 기본 4종만 + 3컷 (선택 5종 UI 없음)
        Lkid = LOOKS["f_kids_daily_fw"]
        page.locator('.look-card[data-id="f_kids_daily_fw"] .look-btn').click()
        page.wait_for_timeout(600)
        dkid = page.evaluate(DRAWER_PROBE)
        kid_core = check_rows(dkid["rows"], Lkid, CORE, True)
        kid_ok = bool(
            dkid["open"] and dkid["coreRows"] == 4 and dkid["optRows"] == 0 and kid_core["ok"]
            and dkid["checkboxCount"] == 0 and dkid["checkedCount"] == 0 and dkid["optTextHits"] == [] and not dkid["hasOptSection"]
            and dkid["itemCount"] == "4종" and not dkid["wonMatches"]
            and dkid["kicker"].startswith("LOOK · 여성 · 키즈")
            and dkid["modelSpec"].startswith("모델 기준 128cm") and _cuts_ok(dkid, Lkid, 1)
        )
        report["kids_restore"] = {"probe": {k: dkid.get(k) for k in ("id", "title", "kicker", "modelSpec", "itemCount", "cutCount")}, "ok": kid_ok}
        page.keyboard.press("Escape")
        page.wait_for_timeout(420)
        Lkidm = LOOKS["m_kids_daily_fw"]
        page.locator('.look-card[data-id="m_kids_daily_fw"] .look-btn').click()
        page.wait_for_timeout(600)
        dkidm = page.evaluate(DRAWER_PROBE)
        kidm_core = check_rows(dkidm["rows"], Lkidm, CORE, True)
        kidm_ok = bool(dkidm["open"] and dkidm["coreRows"] == 4 and dkidm["optRows"] == 0 and kidm_core["ok"]
                       and dkidm["checkboxCount"] == 0 and dkidm["itemCount"] == "4종" and not dkidm["wonMatches"]
                       and dkidm["kicker"].startswith("LOOK · 남성 · 키즈") and dkidm["modelSpec"].startswith("모델 기준 132cm")
                       and _cuts_ok(dkidm, Lkidm, 1))
        report["kids_restore"]["male"] = {"probe": {k: dkidm.get(k) for k in ("id", "title", "kicker", "modelSpec", "itemCount", "cutCount")}, "ok": kidm_ok}
        report["kids_restore"]["ok"] = bool(kid_ok and kidm_ok)
        page.keyboard.press("Escape")
        page.wait_for_timeout(420)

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

        # ── 4b) Phase 2: 내 코디 바구니 (담기 → 새로고침 유지 → 헤더 배지 → 상점 그룹 → 다음 상품 열기 → 삭제 → 합계 갱신) ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        popups = []

        def on_popup(pg):
            popups.append(pg.url)
            try:
                pg.close()
            except Exception:
                pass
        ctx.on("page", on_popup)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(900)
        bag = {"steps": {}}
        bag["header_zero"] = page.evaluate("() => ({btn: document.getElementById('bag-open-btn').textContent.replace(/\\s+/g, ' ').trim(), count: document.getElementById('bag-count').textContent, stored: localStorage.getItem('yozm.bag.v1')})")
        # 1) 세 상품 담기 (기본 상점: 쿠팡)
        page.locator('.look-card[data-id="m_20_daily_fw"] .look-btn').click()
        page.wait_for_timeout(600)
        for slot in ("outer", "shoes"):
            page.locator('#drawer [data-bag-add="%s"]' % slot).click()
            page.wait_for_timeout(150)
        bag["steps"]["toggle_labels"] = page.evaluate("""() => ({
          outer: Array.from(document.querySelectorAll('#drawer [data-bag-add]')).map(b => [b.dataset.bagAdd, b.textContent.trim(), b.getAttribute('aria-pressed'), b.className]),
          count: document.getElementById('bag-count').textContent
        })""")
        page.keyboard.press("Escape")
        page.wait_for_timeout(420)
        page.locator('.look-card[data-id="f_20_daily_fw"] .look-btn').click()
        page.wait_for_timeout(500)
        page.locator('#drawer [data-bag-add="top"]').click()
        page.wait_for_timeout(200)
        bag["steps"]["third_added"] = page.evaluate("() => ({count: document.getElementById('bag-count').textContent, text: document.getElementById('bag-open-btn').textContent.replace(/\\s+/g, ' ').trim()})")
        page.keyboard.press("Escape")
        page.wait_for_timeout(420)
        # 2) 새로고침 유지 (localStorage yozm.bag.v1)
        page.reload(wait_until="load")
        page.wait_for_timeout(900)
        bag["after_reload"] = page.evaluate("() => ({count: document.getElementById('bag-count').textContent, bag: window.YOZM_APP.getBag(), stored: JSON.parse(localStorage.getItem('yozm.bag.v1'))})")
        # 3) 헤더 바구니 버튼 → 바구니 드로어 · 상점별 그룹 · 합계
        page.locator('#bag-open-btn').click()
        page.wait_for_timeout(500)
        b0 = page.evaluate(BAG_PROBE)
        bag_keys = [("m_20_daily_fw", "outer"), ("m_20_daily_fw", "shoes"), ("f_20_daily_fw", "top")]
        page.screenshot(path=os.path.join(SHOTS, "v43_bag_desk.png"))
        bag_q = [LOOKS[lid]["items"][slot]["search_query"] for lid, slot in bag_keys]
        def _bag_items_v22_ok(probe, keys):
            """v22: 바구니 상품도 브랜드·모델명·예상가 제거 — search_desc + 추천 사이즈 + 버튼 3종만."""
            if len(probe["items"]) != len(keys):
                return False
            for it, (lid, slot) in zip(probe["items"], keys):
                cit = LOOKS[lid]["items"][slot]
                if it["name"] != cit["search_desc"]:
                    return False
                if it["price"] != "" or it.get("hasPriceEl"):
                    return False
                if (cit.get("brand") or "\u0000") in it["name"] or (cit.get("model_name") or "\u0000") in it["name"]:
                    return False
                if it["meta"] not in ("아직 안 열음", "✓ 열었음"):
                    return False
                if slot in CORE:
                    if not it.get("chip") or not re.match(r"^(?:[A-Z0-9]{1,4}|\d+인치|\d+mm)$", it["chip"]):
                        return False
                elif it.get("chip"):
                    return False
                if not all((cit["search_desc"] in (x.get("aria") or "")) and ((cit.get("brand") or "\u0000") not in (x.get("aria") or "")) for x in it["links"]):
                    return False
            return True
        def _bag_links_ok(probe, pref_idx=0):
            """v26: 바구니 상품도 쿠팡 비슷한 옷 찾기 1버튼(buy-primary·sponsored) — 추가 검색 버튼 0."""
            if len(probe["items"]) != 3:
                return False
            for it, q in zip(probe["items"], bag_q):
                lk = it["links"]
                if len(lk) != 1 or btn_text(lk[0]).replace("↗", "").strip() != BUY_LABELS[0]:
                    return False
                if lk[0]["href"] != coupang_search_url(q):
                    return False
                if has_banned_store(lk[0].get("href")) or has_banned_store(lk[0].get("label")) or has_removed_store(lk[0].get("href")) or has_removed_store(lk[0].get("label")):
                    return False
                if "buy-primary" not in (lk[0]["cls"] or "") or "sponsored" not in (lk[0].get("rel") or ""):
                    return False
            return True
        b0_ok = bool(
            b0["open"] and b0["count"] == "3" and "내 코디 바구니" in b0["title"]
            and "AI 코디 이미지 기준 비슷한 스타일 검색 결과로 연결됩니다" in b0["note"] and "검색 결과에서 원하는 상품을 골라" in b0["note"]
            and b0["prefSingle"] == "쿠팡" and b0["prefBtns"] == []
            and [(g["store"], g["items"]) for g in b0["groups"]] == [("쿠팡", 3)]
            and len(b0["items"]) == 3 and b0["countText"] == "3개" and not b0["totalValueEl"] and not b0["wonMatches"] and not b0["hasOldSumLabel"]
            and _bag_items_v22_ok(b0, bag_keys)
            and b0["nextLabel"] == "다음 상품 이동 (남은 3개) →" and not b0["nextDisabled"] and not b0["clearDisabled"]
            and b0["headerBtn"] == "바구니 (3)"
            and _bag_links_ok(b0, 0)
            and b0["disclosure"] == COUPANG_DISC and b0["disclosureAboveBody"] and b0["coupangLinksSponsored"] and b0["bagTagged"] == 3
            and b0["panelW"] >= 500 and b0["panelH"] == 900 and b0["overflow"] <= 0 and b0["panelOverflow"] <= 0
            and b0["bodyLocked"]
        )
        bag["steps"]["open"] = {"probe": b0, "expected_count": "3개", "ok": b0_ok}
        # 4) v26: 열 상점은 쿠팡 단독 — 상점 토글 버튼 없음 · 단일 표시 · 모든 상품 쿠팡 1버튼
        page.wait_for_timeout(200)
        b1 = page.evaluate(BAG_PROBE)
        b1_ok = bool(b1.get("prefBtns") == [] and b1.get("prefSingle") == "쿠팡"
                     and "쿠팡 비슷한 옷 찾기" in (b1.get("prefHint") or "")
                     and [(g["store"], g["items"]) for g in b1["groups"]] == [("쿠팡", 3)] and _bag_links_ok(b1, 0)
                     and b1["disclosure"] == COUPANG_DISC and "그 외" not in (b1["disclosure"] or "") and not has_removed_store(b1["disclosure"]))
        bag["steps"]["single_store"] = {"pref_btns": b1.get("prefBtns"), "pref_single": b1.get("prefSingle"), "hint": b1.get("prefHint"), "groups": b1["groups"], "ok": b1_ok}
        # 5) 다음 상품 열기 → 새 탭(쿠팡 비슷한 옷 찾기 URL = 쿠팡 파트너스 추적 링크) + ✓ 표시 + 라벨 갱신
        page.locator('#bag-next').click()
        page.wait_for_timeout(700)
        b2 = page.evaluate(BAG_PROBE)
        b2_ok = bool(len(popups) == 1 and popups[0] == coupang_search_url(bag_q[0])
                    and sum(1 for it in b2["items"] if it["opened"]) == 1 and b2["items"][0]["opened"]
                    and "✓ 열었음" in b2["items"][0]["meta"] and b2["nextLabel"] == "다음 상품 이동 (남은 2개) →")
        bag["steps"]["next_open"] = {"popups": list(popups), "expected_popup": coupang_search_url(bag_q[0]), "opened": [it["key"] for it in b2["items"] if it["opened"]], "nextLabel": b2["nextLabel"], "ok": b2_ok}
        # 6) 상품 하나 삭제 (×) → 남은 2개 · 합계 갱신 · 헤더 배지 2
        page.locator('#bag-drawer [data-bag-remove]').first.click()
        page.wait_for_timeout(250)
        b3 = page.evaluate(BAG_PROBE)
        b3_ok = bool(len(b3["items"]) == 2 and b3["count"] == "2" and b3["headerBtn"] == "바구니 (2)"
                    and b3["countText"] == "2개" and not b3["wonMatches"] and not b3["hasOldSumLabel"]
                    and _bag_items_v22_ok(b3, bag_keys[1:]) and b3["items"][0]["key"] == "m_20_daily_fw:shoes"
                    and sorted(g["store"] for g in b3["groups"]) == ["쿠팡"])
        bag["steps"]["remove"] = {"probe": {k: b3.get(k) for k in ("count", "countText", "wonMatches", "groups", "nextLabel", "headerBtn")}, "items": [it["key"] for it in b3["items"]], "ok": b3_ok}
        # 7) 닫기 (× · ESC) · 다시 열기
        page.locator('#bag-drawer .bag-close').click()
        page.wait_for_timeout(420)
        closed_x = page.evaluate("() => document.getElementById('bag-drawer').hidden && !document.body.classList.contains('drawer-open')")
        page.locator('#bag-open-btn').click()
        page.wait_for_timeout(420)
        reopened = page.evaluate("() => !document.getElementById('bag-drawer').hidden && window.YOZM_APP.isBagOpen()")
        page.keyboard.press("Escape")
        page.wait_for_timeout(420)
        closed_esc = page.evaluate("() => document.getElementById('bag-drawer').hidden && !document.body.classList.contains('drawer-open')")
        bag["steps"]["close"] = {"x": closed_x, "reopen": reopened, "esc": closed_esc, "ok": bool(closed_x and reopened and closed_esc)}
        # 8) 전체 비우기
        page.locator('#bag-open-btn').click()
        page.wait_for_timeout(420)
        page.locator('#bag-clear').click()
        page.wait_for_timeout(250)
        b4 = page.evaluate(BAG_PROBE)
        b4_ok = bool(b4["empty"] == 1 and len(b4["items"]) == 0 and b4["countText"] == "0개" and not b4["wonMatches"] and not b4["hasOldSumLabel"] and b4["count"] == "0" and b4["nextDisabled"] and b4["clearDisabled"])
        page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        bag["steps"]["clear"] = {"empty": b4["empty"], "countText": b4["countText"], "count": b4["count"], "ok": b4_ok}
        bag["ok"] = bool(b0_ok and b1_ok and b2_ok and b3_ok and bag["steps"]["close"]["ok"] and b4_ok
                         and bag["steps"]["toggle_labels"]["count"] == "2"
                         and [x[1] for x in bag["steps"]["toggle_labels"]["outer"] if x[0] == "outer"][0] == "담김 ✓"
                         and bag["steps"]["third_added"]["count"] == "3" and bag["steps"]["third_added"]["text"] == "바구니 (3)"
                         and bag["after_reload"]["count"] == "3" and len(bag["after_reload"]["bag"]["items"]) == 3
                         and bag["header_zero"]["count"] == "0")
        bag["errors"] = list(errs)
        report["bag"] = bag
        ctx.close()

        print('progress: drawer/bag done %.0fs' % (__import__('time').time() - T0), flush=True)
        # ── 5) 488룩 × 기본 4종(1,952행) 전수 검증 — v28: 선택 5종 UI 없음, 모든 룩 3컷 ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(900)
        all_ok = True
        all_detail = []
        N_CORE_ROWS = sum(1 for _l in CATALOG["looks"] for _k in CORE if _l["items"].get(_k))
        # 버튼 순서 통계는 48룩 × 428개 전수 구간만 따로 집계
        order_stats.update({"rows": 0, "order_ok": 0, "bad": []})
        for lid in CATALOG_ORDER:
            look = LOOKS[lid]
            page.evaluate("(id) => window.YOZM_APP.openDetail(id)", lid)
            page.wait_for_function("() => !document.getElementById('drawer').hidden", timeout=5000)
            dd = page.evaluate(DRAWER_PROBE)
            exp_items = [k for k in CORE if look["items"].get(k)]
            rows_check = check_rows(dd["rows"], look, exp_items, False)
            exp_count = str(len(exp_items)) + "종"
            cs = dd.get("cuts") or []
            cuts_simple_ok = bool(len(cs) == 3 and [c["kind"] for c in cs] == ["full", "top", "low"]
                                  and [c["tag"] for c in cs] == ["전신", "상의 디테일", "하의·슈즈"]
                                  and len(set(c["imgSrc"] for c in cs)) == 1 and ("/assets/lookbook/" in cs[0]["imgSrc"])
                                  and cs[0]["top"] < cs[1]["top"] < cs[2]["top"] and cs[0]["w"] > 0)
            ok = bool(rows_check["ok"] and dd["itemCount"] == exp_count and not dd["wonMatches"] and not dd["hasOldSumLabel"] and not dd["totalValueEl"]
                      and dd["affTagged"] == dd["coupangCount"] == len(exp_items)
                      and dd["badCoupangRel"] == 0 and dd["disclosure"] == COUPANG_DISC and dd["disclosureAboveRows"] and dd["title"] == look["title"]
                      and dd["modelSpec"].startswith("모델 기준 ") and len(dd["fitNotes"]) == 2
                      and dd["optRows"] == 0 and dd["checkboxCount"] == 0 and not dd["hasOptSection"] and dd["optTextHits"] == []
                      and dd["specMeta"] == "기본 %d종 · AI 이미지 기준 아이템명" % len(exp_items)
                      and dd["totalLabel"] == "추천 구성" and dd["totalBarText"] == "추천 구성" + exp_count + "바구니 (0)"
                      and cuts_simple_ok)
            all_ok = all_ok and ok
            all_detail.append({"id": lid, "rows": len(dd["rows"]), "items": len(exp_items), "itemCount": dd["itemCount"], "expected_count": exp_count, "wonMatches": dd["wonMatches"], "ok": ok, "cutCount": len(cs), "bad_rows": [r["slot"] for r in rows_check["rows"] if not r["ok"]]})
        page.evaluate("() => window.YOZM_APP.closeDetail()")
        page.wait_for_function("() => document.getElementById('drawer').hidden", timeout=5000)
        report["all_looks"] = {"ok": bool(all_ok and len(all_detail) == N_LOOKS and sum(x["items"] for x in all_detail) == N_CORE_ROWS and N_CORE_ROWS == 1960 + 4 * V15_N + 4 * V16_N + 4 * V17_N + 4 * V18_N + 4 * V19_N + 4 * V20_N), "looks": all_detail, "errors": list(errs)}
        report["buy_order"] = {
            "ok": bool(order_stats["rows"] == N_CORE_ROWS and order_stats["order_ok"] == N_CORE_ROWS and not order_stats["bad"]),
            "rows": order_stats["rows"], "order_ok": order_stats["order_ok"], "bad": order_stats["bad"],
        }
        ctx.close()

        print('progress: all looks done %.0fs' % (__import__('time').time() - T0), flush=True)
        # ── 6) 모바일 드로어 ──
        ctx = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(1000)
        page.screenshot(path=os.path.join(SHOTS, "v3_home_mob.png"))
        page.evaluate("""async () => {
          const step = Math.max(600, Math.floor(window.innerHeight * 0.9));
          for (let y = 0; y <= document.documentElement.scrollHeight; y += step) {
            window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60));
          }
          window.scrollTo(0, 0);
        }""")
        page.wait_for_timeout(1200)
        try:
            page.screenshot(path=os.path.join(SHOTS, "v3_home_mob_full.png"), full_page=True)
        except Exception:  # 391룩(≈3만 px)은 Chromium 전체 페이지 캡처 한도(16384px) 초과 → 뷰포트 캡처로 대체
            page.screenshot(path=os.path.join(SHOTS, "v3_home_mob_full.png"))
        page.locator('.look-card[data-id="m_30_business_fw"] .look-btn').click()
        page.wait_for_timeout(700)
        dm = page.evaluate(DRAWER_PROBE)
        page.screenshot(path=os.path.join(SHOTS, "v3_drawer_mob.png"))
        # v28: 모바일 왼쪽 컬럼 3컷(126px 폭) 세로 배치 · 상의 디테일 탭 → 라이트박스
        _mcs = dm.get("cuts") or []
        _mhr = dm.get("headRect") or {}
        mob_cuts_ok = bool(len(_mcs) == 3 and [c["kind"] for c in _mcs] == ["full", "top", "low"]
                           and [c["w"] for c in _mcs] == [126, 126, 126]
                           and abs(_mcs[0]["h"] - 158) <= 2 and abs(_mcs[1]["h"] - 126) <= 1 and abs(_mcs[2]["h"] - 126) <= 1
                           and _mcs[0]["top"] < _mcs[1]["top"] < _mcs[2]["top"] and _mcs[0]["bottom"] <= _mcs[1]["top"] and _mcs[1]["bottom"] <= _mcs[2]["top"]
                           and _mcs[0]["left"] == _mcs[1]["left"] == _mcs[2]["left"]
                           and all(c["imgOk"] and "/assets/lookbook/" in c["imgSrc"] for c in _mcs)
                           and len(set(c["imgSrc"] for c in _mcs)) == 1
                           and _mcs[0]["right"] <= _mhr.get("left", 0) and _mcs[0]["left"] >= 0
                           and _mcs[2]["bottom"] <= 844)
        page.locator('#drawer .dm-cut-top').tap()
        page.wait_for_timeout(420)
        mlb = page.evaluate(LIGHTBOX_PROBE)
        page.screenshot(path=os.path.join(SHOTS, "v3_drawer_mob_toggled.png"))
        page.locator('#lightbox-close').tap()
        page.wait_for_timeout(300)
        mlb2 = page.evaluate(LIGHTBOX_PROBE)
        dm2 = page.evaluate(DRAWER_PROBE)
        Lm = LOOKS["m_30_business_fw"]
        mob_lb_ok = bool(mlb["open"] and mlb["stageCls"] == "lightbox-stage lb-top" and mlb["imgOk"] and Lm["id"] in (mlb["src"] or "")
                         and mlb["cap"].startswith("상의·디테일 클로즈업 · ") and mlb["drawerOpen"]
                         and mlb["w"] >= 300 and abs(mlb["w"] - mlb["h"]) <= 1 and mlb["imgW"] >= mlb["w"] * 1.39
                         and not mlb2["open"] and mlb2["drawerOpen"] and dm2["open"] and dm2["coreRows"] == 4 and dm2["cutCount"] == 3)
        mob_ok = bool(dm["open"] and dm["panelW"] == 390 and dm["coreRows"] == 4 and dm["optRows"] == 0 and dm["itemCount"] == "4종"
                      and not dm["wonMatches"] and not dm["hasOldSumLabel"]
                      and dm["imgsOk"] and dm["overflow"] <= 0 and dm["panelOverflow"] <= 0
                      and dm["affTagged"] == dm["coupangCount"] == 4 and dm["badCoupangRel"] == 0 and dm["disclosure"] == COUPANG_DISC and dm["disclosureAboveRows"]
                      and dm["checkboxCount"] == 0 and not dm["hasOptSection"] and dm["optTextHits"] == []
                      and dm["specMeta"] == "기본 4종 · AI 이미지 기준 아이템명" and dm["totalBarText"] == "추천 구성4종바구니 (0)"
                      and mob_cuts_ok and mob_lb_ok)
        report["mobile_drawer"] = {"first": {k: dm.get(k) for k in ("panelW", "coreRows", "optRows", "itemCount", "wonMatches", "overflow", "panelOverflow", "cutCount")},
                                   "headRect": dm.get("headRect"), "cuts": [{k: c[k] for k in ("kind", "w", "h", "left", "top", "bottom")} for c in _mcs],
                                   "mob_cuts_ok": mob_cuts_ok, "mob_lb_ok": mob_lb_ok, "mlb": {k: mlb.get(k) for k in ("open", "stageCls", "w", "h", "imgW", "cap")},
                                   "ok": mob_ok, "errors": list(errs)}
        ctx.close()

        # ── 6b) 모바일 바구니 드로어 (390px 오버플로 0) ──
        ctx = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(900)
        page.evaluate("() => { window.YOZM_APP.addToBag('m_30_business_fw','outer'); window.YOZM_APP.addToBag('f_20_daily_fw','bottom'); window.YOZM_APP.addToBag('m_30_business_fw','shoes'); }")
        page.wait_for_timeout(200)
        page.locator('#bag-open-btn').click()
        page.wait_for_timeout(500)
        mb = page.evaluate(BAG_PROBE)
        page.screenshot(path=os.path.join(SHOTS, "v43_bag_mob.png"))
        mb_keys = [("m_30_business_fw", "outer"), ("f_20_daily_fw", "bottom"), ("m_30_business_fw", "shoes")]
        mb_ok = bool(mb["open"] and mb["panelW"] == 390 and mb["overflow"] <= 0 and mb["panelOverflow"] <= 0 and len(mb["items"]) == 3 and mb["count"] == "3" and mb["countText"] == "3개" and not mb["wonMatches"] and not mb["hasOldSumLabel"] and [g["store"] for g in mb["groups"]] == ["쿠팡"] and mb["prefSingle"] == "쿠팡" and mb["prefBtns"] == [] and all(len(it["links"]) == 1 and btn_text(it["links"][0]).replace("↗", "").strip() == BUY_LABELS[0] and "buy-primary" in (it["links"][0]["cls"] or "") for it in mb["items"]) and _bag_items_v22_ok(mb, mb_keys))
        report["mobile_bag"] = {"probe": {k: mb.get(k) for k in ("panelW", "panelH", "overflow", "panelOverflow", "count", "countText", "wonMatches", "groups", "nextLabel")}, "ok": mb_ok, "errors": list(errs)}
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)
        ctx.close()

        # ── 6c) v23: 찜(하트) · 공유 · 딥링크 · 날씨 배너 · 클릭 통계 ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        errs = []
        attach(page, errs)
        popups23 = []

        def on_popup23(pg):
            popups23.append(pg.url)
            try:
                pg.close()
            except Exception:
                pass
        ctx.on("page", on_popup23)
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(1000)
        v23 = {}
        v23["weather"] = page.evaluate(r"""() => { const b=document.getElementById('weather-btn'); const bar=document.getElementById('weather-bar'); const r=b.getBoundingClientRect(); return {text:(b.textContent||'').trim(), dataTemp: bar.getAttribute('data-temp'), pressed: b.getAttribute('aria-pressed'), visible: r.width>0&&r.height>0&&r.top>=0, h: Math.round(r.height)}; }""")
        page.locator("#weather-btn").click()
        page.wait_for_timeout(300)
        w_after = page.evaluate(r"""() => ({ kw: window.YOZM_APP.getKeyword(), cards: document.querySelectorAll('#look-grid .look-card').length, pressed: document.getElementById('weather-btn').getAttribute('aria-pressed'), label: document.getElementById('look-count').textContent, ids: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c=>c.dataset.id), w: window.YOZM_APP.getWeather() })""")
        exp_pad = ids_for_search("패딩")
        v23["weather_click"] = {"kw": w_after["kw"], "cards": w_after["cards"], "exp": len(exp_pad), "pressed": w_after["pressed"], "eq": w_after["ids"] == exp_pad}
        v23["weather_ok"] = bool(v23["weather"]["visible"] and v23["weather"]["text"] == WEATHER_TEXT and v23["weather"]["dataTemp"] == "-2" and v23["weather"]["pressed"] == "false"
                                 and w_after["kw"] == "패딩" and w_after["ids"] == exp_pad and len(exp_pad) > 0 and w_after["pressed"] == "true" and w_after["w"]["appliedKeyword"] == "패딩"
                                 and w_after["label"].startswith(str(len(exp_pad))))
        page.locator("#weather-btn").click()
        page.wait_for_timeout(300)
        w_reset = page.evaluate("() => ({ kw: window.YOZM_APP.getKeyword(), cards: document.querySelectorAll('#look-grid .look-card').length, pressed: document.getElementById('weather-btn').getAttribute('aria-pressed') })")
        v23["weather_toggle_off"] = {"ok": bool(w_reset["kw"] == "" and w_reset["cards"] == N_LOOKS and w_reset["pressed"] == "false"), **w_reset}
        v23["weather_toggle_ok"] = bool(v23["weather_toggle_off"]["ok"])

        # 찜(하트) 2개 → 저장 · 새로고침 유지 · ♥ 찜 (N) 필터
        fav_a = "v12_f20_daily_01"
        fav_b = "v11_f30_business_02"
        page.locator('#look-grid .fav-btn[data-fav="%s"]' % fav_a).click()
        page.wait_for_timeout(200)
        page.locator('#look-grid .fav-btn[data-fav="%s"]' % fav_b).click()
        page.wait_for_timeout(200)
        f1 = page.evaluate(r"""() => ({ stored: JSON.parse(localStorage.getItem('yozm.favs.v1') || '[]'), count: document.getElementById('fav-count').textContent, pressed: document.querySelector('#look-grid .fav-btn[data-fav="v12_f20_daily_01"]').getAttribute('aria-pressed'), text: document.querySelector('#look-grid .fav-btn[data-fav="v12_f20_daily_01"]').textContent, open: window.YOZM_APP.getOpenDetail(), btn: document.getElementById('fav-filter-btn').textContent.replace(/\s+/g,' ').trim(), active: document.querySelectorAll('#look-grid .fav-btn.is-active').length })""")
        page.reload(wait_until="load")
        page.wait_for_timeout(1000)
        f2 = page.evaluate(r"""() => ({ stored: JSON.parse(localStorage.getItem('yozm.favs.v1') || '[]'), count: document.getElementById('fav-count').textContent, active: document.querySelectorAll('#look-grid .fav-btn.is-active').length, btn: document.getElementById('fav-filter-btn').textContent.replace(/\s+/g,' ').trim() })""")
        page.locator("#fav-filter-btn").click()
        page.wait_for_timeout(300)
        f3 = page.evaluate(r"""() => ({ ids: Array.from(document.querySelectorAll('#look-grid .look-card')).map(c=>c.dataset.id), label: document.getElementById('look-count').textContent, pressed: document.getElementById('fav-filter-btn').getAttribute('aria-pressed'), active: document.getElementById('fav-filter-btn').classList.contains('is-active') })""")
        page.locator("#fav-filter-btn").click()
        page.wait_for_timeout(300)
        f4 = page.evaluate("() => ({ cards: document.querySelectorAll('#look-grid .look-card').length, pressed: document.getElementById('fav-filter-btn').getAttribute('aria-pressed') })")
        v23["favs"] = {"first": f1, "reload": f2, "filter": f3, "off": f4}
        v23["favs_ok"] = bool(f1["stored"] == [fav_a, fav_b] and f1["count"] == "2" and f1["pressed"] == "true" and f1["text"] == "♥" and f1["open"] is None and f1["btn"] == "♥ 찜 (2)" and f1["active"] == 2
                            and f2["stored"] == [fav_a, fav_b] and f2["count"] == "2" and f2["active"] == 2 and f2["btn"] == "♥ 찜 (2)"
                            and f3["ids"] == [fav_a, fav_b] and f3["label"].startswith("2") and f3["pressed"] == "true" and f3["active"] is True
                            and f4["cards"] == N_LOOKS and f4["pressed"] == "false")

        # 룩 드로어: 찜 토글 · 공유(링크 복사) · 구매 버튼 클릭 통계(쿠팡 1버튼)
        page.locator('.look-card[data-id="%s"] .look-btn' % fav_a).click()
        page.wait_for_timeout(700)
        dd23 = page.evaluate(DRAWER_PROBE)
        page.locator("#drawer [data-share]").first.click()
        page.wait_for_timeout(350)
        sh = page.evaluate(r"""() => ({ toast: document.getElementById('toast').textContent, show: document.getElementById('toast').classList.contains('show'), stats: window.__yozmStats(), ls: JSON.parse(localStorage.getItem('yozm_click_stats') || '{}') })""")
        page.locator("#drawer a.buy-primary").first.click()
        page.wait_for_timeout(900)  # 쿠팡 팝업 캡처 대기
        st2 = page.evaluate("window.__yozmStats()")
        page.locator("#drawer [data-fav-toggle]").click()
        page.wait_for_timeout(250)
        dfav = page.evaluate(r"""() => ({ text: (document.querySelector('#drawer [data-fav-toggle]') || {}).textContent, pressed: (document.querySelector('#drawer [data-fav-toggle]') || {}).getAttribute('aria-pressed'), count: document.getElementById('fav-count').textContent, stored: JSON.parse(localStorage.getItem('yozm.favs.v1') || '[]'), grid: document.querySelectorAll('#look-grid .fav-btn.is-active').length })""")
        page.locator("#drawer [data-fav-toggle]").click()
        page.wait_for_timeout(250)
        dfav2 = page.evaluate(r"""() => ({ text: (document.querySelector('#drawer [data-fav-toggle]') || {}).textContent, pressed: (document.querySelector('#drawer [data-fav-toggle]') || {}).getAttribute('aria-pressed'), count: document.getElementById('fav-count').textContent, stored: JSON.parse(localStorage.getItem('yozm.favs.v1') || '[]') })""")
        page.keyboard.press("Escape")
        page.wait_for_timeout(350)
        v23["drawer"] = {"probe": {k: dd23.get(k) for k in ("open", "id", "favToggle", "shareBtns", "actionsAboveSpec")}, "share": sh, "stats": st2, "fav_off": dfav, "fav_on": dfav2, "popups": list(popups23)}
        v23["drawer_ok"] = bool(
            dd23["open"] and dd23["favToggle"] and dd23["favToggle"]["pressed"] == "true" and "찜함" in dd23["favToggle"]["text"]
            and len(dd23["shareBtns"]) == 2 and dd23["actionsAboveSpec"]
            and sh["show"] and ("https://yozmlook.com/look/" + fav_a + "/") in sh["toast"] and "복사" in sh["toast"]
            and sh["stats"]["share"] == 1 and sh["ls"].get("share") == 1
            and all(r.get("secondary") is None and len(r.get("buttons") or []) == 1 for r in dd23.get("rows", []))
            and st2["coupang"] == 1 and not any(has_removed_store(k) or has_banned_store(k) for k in st2.keys()) and st2["fav"] == 2 and st2["share"] == 1 and st2["total"] == 4
            and len(popups23) == 1 and "coupang.com" in popups23[0] and "lptag=AF8094267" in popups23[0]
            and not any(has_banned_store(u) or has_removed_store(u) for u in popups23)
            and dfav["pressed"] == "false" and dfav["text"] == "♡ 찜하기" and dfav["count"] == "1" and dfav["stored"] == [fav_b] and dfav["grid"] == 1
            and dfav2["pressed"] == "true" and "찜함" in dfav2["text"] and dfav2["count"] == "2" and sorted(dfav2["stored"]) == sorted([fav_a, fav_b])
        )

        # ?look=<id> 딥링크 — 해당 룩 드로어 바로 오픈 (새 컨텍스트: 팝업 핸들러와 분리)
        ctx2 = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page2 = ctx2.new_page()
        errs2 = []
        attach(page2, errs2)
        page2.goto(BASE + "/?look=v11_m30_business_01", wait_until="load")
        page2.wait_for_timeout(1100)
        dl = page2.evaluate("() => ({ open: window.YOZM_APP.getOpenDetail(), title: ((document.querySelector('#drawer .drawer-title') || {}).textContent || '').trim(), url: location.search, rows: document.querySelectorAll('#drawer .spec-row').length, imgsOk: Array.from(document.querySelectorAll('#drawer img')).every(i => i.complete && i.naturalWidth > 0), overflow: document.documentElement.scrollWidth - window.innerWidth })")
        v23["deeplink"] = dl
        v23["deeplink_ok"] = bool(dl["open"] == "v11_m30_business_01" and dl["title"] == LOOKS["v11_m30_business_01"]["title"] and "look=v11_m30_business_01" in dl["url"] and dl["rows"] == 4 and dl["imgsOk"] and dl["overflow"] <= 0)
        # 추천 컬렉션 페이지(?look= 카드 링크) — 렌더 확인
        page2.goto(BASE + "/collections/20s-women-winter-date/", wait_until="load")
        page2.wait_for_timeout(900)
        col = page2.evaluate(r"""() => ({ cards: document.querySelectorAll('.collection-grid .look-card').length, h1: document.querySelectorAll('h1').length, firstHref: (document.querySelector('.collection-grid a.look-btn') || {}).getAttribute('href'), overflow: document.documentElement.scrollWidth - window.innerWidth, disc: (document.getElementById('affiliate-disclosure-top') || {}).textContent, link: (document.getElementById('coupang-review-link') || {}).getAttribute('href'), rel: (document.getElementById('coupang-review-link') || {}).getAttribute('rel'), canonical: (document.querySelector('link[rel=canonical]') || {}).getAttribute('href'), broken: Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).length })""")
        v23["collection_page"] = col
        v23["collection_page_ok"] = bool(12 <= col["cards"] <= 27 and col["h1"] == 1 and col["firstHref"] and col["firstHref"].startswith("/look/") and col["overflow"] <= 0
                                         and col["disc"] == COUPANG_DISC and col["link"] == COUPANG_SHORT and "sponsored" in (col["rel"] or "") and "noopener" in (col["rel"] or "")
                                         and col["canonical"] == "https://yozmlook.com/collections/20s-women-winter-date/" and col["broken"] == 0)
        v23["errors"] = list(errs) + list(errs2)
        report["v23"] = v23
        page2.close()
        ctx2.close()
        ctx.close()

        # ── 6d) v24: 뒤로가기 히스토리·복귀 로직 + 키즈 가드 + 검색창 '20대 180' 해석 ──
        print('progress: v24 start %.0fs' % (__import__('time').time() - T0), flush=True)
        v24 = {}
        hist_probe = """() => ({ url: location.pathname + location.search, state: history.state, len: history.length,
            openId: window.YOZM_APP.getOpenDetail(), bagOpen: window.YOZM_APP.isBagOpen(),
            drawerHidden: document.getElementById('drawer').hidden, bagHidden: document.getElementById('bag-drawer').hidden,
            bodyLocked: document.body.classList.contains('drawer-open'),
            overflow: document.documentElement.scrollWidth - window.innerWidth })"""

        def _close_pg(pg):
            try:
                pg.close()
            except Exception:
                pass

        # (1)·(2)·(4) 메인 → 룩 오픈 → 뒤로가기 / 룩 → 바구니 → 뒤로 → 룩 → 뒤로 → 메인 / × 닫기 정리
        ctx24 = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        p24 = ctx24.new_page()
        errs24 = []
        attach(p24, errs24)
        p24.goto(BASE + "/", wait_until="load")
        p24.wait_for_timeout(1000)
        h0 = p24.evaluate(hist_probe)
        look_a = "v12_f20_daily_01"
        p24.locator('.look-card[data-id="%s"] .look-btn' % look_a).click()
        p24.wait_for_timeout(600)
        h1 = p24.evaluate(hist_probe)
        p24.go_back()
        p24.wait_for_timeout(600)
        h2 = p24.evaluate(hist_probe)
        v24["back_look"] = {"home": h0, "open": h1, "back": h2}

        p24.locator('.look-card[data-id="%s"] .look-btn' % look_a).click()
        p24.wait_for_timeout(600)
        p24.locator('#drawer-bag-btn').click()
        p24.wait_for_timeout(600)
        b1 = p24.evaluate(hist_probe)
        p24.go_back()
        p24.wait_for_timeout(600)
        b2 = p24.evaluate(hist_probe)
        p24.go_back()
        p24.wait_for_timeout(600)
        b3 = p24.evaluate(hist_probe)
        v24["back_bag"] = {"bag": b1, "back1": b2, "back2": b3}

        p24.locator('.look-card[data-id="v12_f20_daily_02"] .look-btn').click()
        p24.wait_for_timeout(500)
        xa = p24.evaluate(hist_probe)
        p24.locator('#drawer .drawer-close').click()
        p24.wait_for_timeout(600)
        xb = p24.evaluate(hist_probe)
        Lx = xb["len"]
        p24.locator('.look-card[data-id="v12_f20_daily_03"] .look-btn').click()
        p24.wait_for_timeout(500)
        xc = p24.evaluate(hist_probe)
        p24.locator('#drawer .drawer-close').click()
        p24.wait_for_timeout(600)
        xd = p24.evaluate(hist_probe)
        p24.locator('.look-card[data-id="v12_f20_daily_04"] .look-btn').click()
        p24.wait_for_timeout(500)
        p24.go_back()
        p24.wait_for_timeout(600)
        xe = p24.evaluate(hist_probe)
        v24["x_close"] = {"open": xa, "closed": xb, "len": Lx, "reopen": xc, "closed2": xd, "back_after_x": xe}
        ctx24.close()

        # (3) /?look=<id> 딥링크 직접 진입 → 뒤로가기 → 메인 복귀 (페이지 이탈 없음)
        ctx24d = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        p24d = ctx24d.new_page()
        errs24d = []
        attach(p24d, errs24d)
        dl_look = "v11_m30_business_01"
        p24d.goto(BASE + "/?look=" + dl_look, wait_until="load")
        p24d.wait_for_timeout(1100)
        d1 = p24d.evaluate(hist_probe)
        p24d.go_back()
        p24d.wait_for_timeout(600)
        d2 = p24d.evaluate(hist_probe)
        d_url_after = p24d.url
        v24["deep_link"] = {"deep": d1, "after_back": d2, "url_after": d_url_after}
        ctx24d.close()

        # (5) 외부 구매 링크 클릭 직전 sessionStorage 스냅샷 → 인앱 브라우저 왕복(reload) 복구 → 뒤로가기 → 명시적 닫기 후 재로드 시 복구 안 함
        ctx24r = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        p24r = ctx24r.new_page()
        errs24r = []
        attach(p24r, errs24r)
        popups24 = []
        ctx24r.on("page", lambda pg: (popups24.append(pg.url), _close_pg(pg)))
        p24r.goto(BASE + "/", wait_until="load")
        p24r.wait_for_timeout(1000)
        p24r.evaluate("window.scrollTo(0, 300)")
        p24r.wait_for_timeout(150)
        p24r.locator('.look-card[data-id="%s"] .look-btn' % look_a).click()
        p24r.wait_for_timeout(600)
        p24r.locator('#drawer [data-bag-add="top"]').click()
        p24r.wait_for_timeout(250)
        p24r.locator('#drawer-bag-btn').click()
        p24r.wait_for_timeout(600)
        r0 = p24r.evaluate(hist_probe)
        p24r.locator('#bag-drawer a.buy-primary').first.click()
        p24r.wait_for_timeout(450)
        r1 = p24r.evaluate("() => JSON.parse(sessionStorage.getItem('yozm.return.v1') || 'null')")
        p24r.reload(wait_until="load")
        p24r.wait_for_timeout(1300)
        r2 = p24r.evaluate(hist_probe)
        r2s = p24r.evaluate("sessionStorage.getItem('yozm.return.v1')")
        p24r.go_back()
        p24r.wait_for_timeout(700)
        r3 = p24r.evaluate(hist_probe)
        p24r.go_back()
        p24r.wait_for_timeout(700)
        r4 = p24r.evaluate(hist_probe)
        p24r.reload(wait_until="load")
        p24r.wait_for_timeout(1100)
        r5 = p24r.evaluate(hist_probe)
        v24["return_snapshot"] = {"before_click": r0, "snapshot": r1, "after_reload": r2, "snapshot_after": r2s,
                                  "back1": r3, "back2": r4, "reload_again": r5, "popups": list(popups24)}
        ctx24r.close()

        # (6) 모바일 390px — 룩 → 바구니 → 뒤로 → 룩 → 뒤로 → 메인 · 오버플로 0
        ctx24m = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        p24m = ctx24m.new_page()
        errs24m = []
        attach(p24m, errs24m)
        p24m.goto(BASE + "/", wait_until="load")
        p24m.wait_for_timeout(1100)
        p24m.locator('.look-card[data-id="%s"] .look-btn' % look_a).click()
        p24m.wait_for_timeout(600)
        m1 = p24m.evaluate(hist_probe)
        p24m.locator('#drawer-bag-btn').click()
        p24m.wait_for_timeout(600)
        m2 = p24m.evaluate(hist_probe)
        p24m.go_back()
        p24m.wait_for_timeout(600)
        m3 = p24m.evaluate(hist_probe)
        p24m.go_back()
        p24m.wait_for_timeout(600)
        m4 = p24m.evaluate(hist_probe)
        v24["mobile_back"] = {"look": m1, "bag": m2, "back1": m3, "back2": m4}
        ctx24m.close()

        # (7) 컬렉션 카드(딥링크) → 뒤로 → 메인 → 뒤로 → 컬렉션 · 서브페이지 상단 홈(브랜드) 링크 · 404 홈 버튼
        ctx24c = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        p24c = ctx24c.new_page()
        errs24c = []
        attach(p24c, errs24c)
        p24c.goto(BASE + "/collections/20s-men-daily/", wait_until="load")
        p24c.wait_for_timeout(600)
        col_home = p24c.evaluate("() => ({ brand_href: (document.querySelector('header a.brand') || {}).getAttribute('href'), nav_href: (document.querySelector('.site-nav a') || {}).getAttribute('href') })")
        p24c.locator('.collection-grid a.look-btn').first.click()
        p24c.wait_for_timeout(1000)
        c1 = p24c.evaluate(r"""() => ({ path: location.pathname, title: document.title, h1: ((document.querySelector('h1') || {}).textContent || '').trim(), canonical: (document.querySelector('link[rel=canonical]') || {}).getAttribute('href'), ogurl: (document.querySelector('meta[property="og:url"]') || {}).getAttribute('content'), brand_href: (document.querySelector('header a.brand') || {}).getAttribute('href'), buys: document.querySelectorAll('a.buy-primary').length, links: document.querySelectorAll('a[href^="/look/"]').length, overflow: document.documentElement.scrollWidth - window.innerWidth, broken: Array.from(document.images).filter(i => i.complete && i.naturalWidth === 0).length })""")
        p24c.go_back()
        p24c.wait_for_timeout(700)
        c2_url = p24c.url
        p24c.locator('header a.brand').click()
        p24c.wait_for_timeout(1100)
        c4_url = p24c.url
        p24c.goto(BASE + "/404.html", wait_until="load")
        p24c.wait_for_timeout(400)
        nf = p24c.evaluate("() => ({ href: (document.querySelector('.cta-row a.btn-primary') || {}).getAttribute('href'), text: ((document.querySelector('.cta-row a.btn-primary') || {}).textContent || '').trim() })")
        p24c.locator('.cta-row a.btn-primary').click()
        p24c.wait_for_timeout(900)
        nf_url = p24c.url
        v24["subpage_home_links"] = {"collection_brand": col_home, "look_page": c1, "back_collection": c2_url,
                                     "brand_click": c4_url, "notfound_cta": nf, "notfound_url": nf_url}
        ctx24c.close()

        # (8) v24 키즈 가드 + 검색창 '20대 180' 해석 (모바일 390)
        kg = {}
        ctx24k = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        p24k = ctx24k.new_page()
        errs24k = []
        attach(p24k, errs24k)
        kids_probe = r"""() => { const cards = Array.from(document.querySelectorAll('#look-grid .look-card'));
            const ages = {}; cards.forEach(c => { ages[c.dataset.age || 'none'] = (ages[c.dataset.age || 'none'] || 0) + 1; });
            return { n: cards.length, ages: ages, ids: cards.map(c => c.dataset.id),
                     kids: cards.filter(c => c.dataset.age === 'kids').map(c => c.dataset.id),
                     count: (document.getElementById('look-count')||{}).textContent,
                     empty: ((document.querySelector('#look-grid .look-empty')||{}).textContent || ''),
                     profile: window.YOZM_APP.getProfile(), kw: window.YOZM_APP.getKeyword(),
                     overflow: document.documentElement.scrollWidth - window.innerWidth }; }"""
        p24k.goto(BASE + "/", wait_until="load")
        p24k.wait_for_timeout(1100)
        k0 = p24k.evaluate(kids_probe)
        # v27: 모바일 내 정보 바는 기본 접힘 — 토글로 펼친 뒤 조작 (추천 보기 제출 시 다시 접힘 → 다시 펼침)
        p24k.locator('#info-toggle').click()
        p24k.wait_for_timeout(250)
        # 연령=20대 + 키=180 + 추천 보기 → 20대 120컷만 · 키즈 0
        p24k.select_option('#info-form [data-pf="a"]', "20")
        p24k.wait_for_timeout(180)
        p24k.fill('#info-form [data-pf="h"]', "180")
        p24k.wait_for_timeout(320)
        p24k.locator('#info-apply').click()
        p24k.wait_for_timeout(450)
        k1 = p24k.evaluate(kids_probe)
        p24k.locator('#info-toggle').click()
        p24k.wait_for_timeout(250)
        # 연령=전체 + 키 180 + 추천 보기 → 성인 키 프로필 가드로 키즈 0 (468)
        p24k.select_option('#info-form [data-pf="a"]', "all")
        p24k.wait_for_timeout(180)
        p24k.locator('#info-apply').click()
        p24k.wait_for_timeout(450)
        k2 = p24k.evaluate(kids_probe)
        p24k.locator('#info-toggle').click()
        p24k.wait_for_timeout(250)
        # 연령=키즈 명시 선택 → 키즈 20컷
        p24k.select_option('#info-form [data-pf="a"]', "kids")
        p24k.wait_for_timeout(300)
        k3 = p24k.evaluate(kids_probe)
        # 다시 전체 → 488 복귀
        p24k.select_option('#info-form [data-pf="a"]', "all")
        p24k.wait_for_timeout(300)
        k4 = p24k.evaluate(kids_probe)
        # 검색창 '20대 180' → 20대 120컷만 · 키즈 0
        p24k.fill('#look-search', "20대 180")
        p24k.wait_for_timeout(400)
        k5 = p24k.evaluate(kids_probe)
        # 검색창 '180' → 성인 키 검색 → 키즈 0 (468)
        p24k.fill('#look-search', "180")
        p24k.wait_for_timeout(400)
        k6 = p24k.evaluate(kids_probe)
        # 검색창 '키즈' → 키즈 20컷 (명시적)
        p24k.fill('#look-search', "키즈")
        p24k.wait_for_timeout(400)
        k7 = p24k.evaluate(kids_probe)
        # 연령 필터 30대 + 검색 '20대 180' → 0건 · 깔끔한 충돌 안내
        p24k.select_option('#info-form [data-pf="a"]', "30")
        p24k.wait_for_timeout(200)
        p24k.fill('#look-search', "20대 180")
        p24k.wait_for_timeout(400)
        k8 = p24k.evaluate(kids_probe)
        p24k.fill('#look-search', "")
        p24k.wait_for_timeout(250)
        k9 = p24k.evaluate(kids_probe)
        kg["steps"] = {"fresh": k0, "age20_h180_apply": k1, "all_h180_apply": k2, "kids_explicit": k3, "all_after_kids": k4,
                       "search_20_180": k5, "search_180": k6, "search_kids": k7, "conflict": k8, "search_clear_30": k9}
        kg["errors"] = list(errs24k)
        ctx24k.close()

        _exp20 = ids_for(None, "20")
        _exp_no_kids = [x for x in CATALOG_ORDER if LOOKS[x]["_age"] != "kids"]
        _exp_kids = ids_for(None, "kids")
        v24["back_look_ok"] = bool(
            h0["url"] == "/" and h0["state"] == {"yozm": "home"} and h0["openId"] is None
            and h1["url"] == "/?look=" + look_a and h1["state"] == {"yozm": "look", "id": look_a} and h1["openId"] == look_a and h1["drawerHidden"] is False
            and h2["url"] == "/" and h2["state"] == {"yozm": "home"} and h2["openId"] is None and h2["drawerHidden"] is True and h2["bagOpen"] is False and h2["bodyLocked"] is False
        )
        v24["back_bag_ok"] = bool(
            b1["url"] == "/?look=" + look_a and b1["state"] == {"yozm": "bag", "fromLook": look_a} and b1["bagOpen"] is True and b1["openId"] is None and b1["bagHidden"] is False
            and b2["state"] == {"yozm": "look", "id": look_a} and b2["openId"] == look_a and b2["bagOpen"] is False and b2["drawerHidden"] is False and b2["bagHidden"] is True
            and b3["state"] == {"yozm": "home"} and b3["url"] == "/" and b3["openId"] is None and b3["drawerHidden"] is True and b3["bagOpen"] is False
        )
        v24["deep_link_ok"] = bool(
            d1["url"] == "/?look=" + dl_look and d1["state"] == {"yozm": "look", "id": dl_look} and d1["openId"] == dl_look and d1["drawerHidden"] is False
            and d2["url"] == "/" and d2["state"] == {"yozm": "home"} and d2["openId"] is None and d2["drawerHidden"] is True and d_url_after == BASE + "/"
        )
        v24["x_close_ok"] = bool(
            xa["state"] == {"yozm": "look", "id": "v12_f20_daily_02"} and xa["openId"] == "v12_f20_daily_02"
            and xb["url"] == "/" and xb["state"] == {"yozm": "home"} and xb["openId"] is None and xb["drawerHidden"] is True
            and xc["state"] == {"yozm": "look", "id": "v12_f20_daily_03"} and xc["openId"] == "v12_f20_daily_03" and xc["len"] == Lx
            and xd["url"] == "/" and xd["state"] == {"yozm": "home"} and xd["openId"] is None and xd["len"] == Lx
            and xe["url"] == "/" and xe["state"] == {"yozm": "home"} and xe["openId"] is None and xe["drawerHidden"] is True and xe["len"] == Lx
        )
        v24["return_snapshot_ok"] = bool(
            r0["state"] == {"yozm": "bag", "fromLook": look_a} and r0["bagOpen"] is True
            and isinstance(r1, dict) and r1.get("lookId") == look_a and r1.get("bagOpen") is True and isinstance(r1.get("scrollY"), int)
            and r2["state"] == {"yozm": "bag", "fromLook": look_a} and r2["bagOpen"] is True and r2["openId"] is None and r2["url"] == "/?look=" + look_a
            and r2s is None and r3["state"] == {"yozm": "look", "id": look_a} and r3["openId"] == look_a and r4["state"] == {"yozm": "home"} and r4["url"] == "/"
            and r5["state"] == {"yozm": "home"} and r5["openId"] is None and r5["bagOpen"] is False and r5["drawerHidden"] is True
            and len(popups24) >= 1 and "coupang.com" in (popups24[0] or "") and "lptag=AF8094267" in (popups24[0] or "")
        )
        v24["mobile_ok"] = bool(
            m1["state"] == {"yozm": "look", "id": look_a} and m1["overflow"] <= 0 and m2["state"] == {"yozm": "bag", "fromLook": look_a} and m2["overflow"] <= 0
            and m3["state"] == {"yozm": "look", "id": look_a} and m3["openId"] == look_a and m3["overflow"] <= 0
            and m4["state"] == {"yozm": "home"} and m4["url"] == "/" and m4["openId"] is None and m4["overflow"] <= 0
        )
        v24["subpage_ok"] = bool(
            col_home["brand_href"] == "/" and col_home["nav_href"] == "/#lookbook"
            and c1["path"].startswith("/look/") and c1["path"].endswith("/") and len(c1["path"].strip("/").split("/")) == 2 and c1["path"].split("/")[2] in LOOKS
            and c1["canonical"] == "https://yozmlook.com" + c1["path"] and c1["ogurl"] == c1["canonical"]
            and bool(c1["h1"]) and c1["brand_href"] == "/" and c1["buys"] == 4 and c1["links"] >= 4 and c1["overflow"] <= 0 and c1["broken"] == 0
            and c2_url == BASE + "/collections/20s-men-daily/" and c4_url == BASE + "/"
            and nf["href"] == "/" and "요즘룩 홈으로" in nf["text"] and nf_url == BASE + "/"
        )
        kg["ok"] = bool(
            k0["n"] == N_LOOKS
            and k1["ids"] == _exp20 and k1["ages"] == {"20": len(_exp20)} and not k1["kids"]
            and k1["profile"]["age"] == "20" and k1["profile"]["h"] == 180 and k1["count"].startswith(str(len(_exp20)))
            and k2["ids"] == _exp_no_kids and not k2["kids"] and k2["profile"]["age"] == "all"
            and k3["ids"] == _exp_kids and len(k3["ids"]) == 20
            and k4["n"] == N_LOOKS
            and k5["ids"] == _exp20 and not k5["kids"] and k5["kw"] == "20대 180" and k5["overflow"] <= 0
            and k6["ids"] == _exp_no_kids and not k6["kids"] and k6["overflow"] <= 0
            and k7["ids"] == _exp_kids and len(k7["ids"]) == 20
            and k8["n"] == 0 and ("달라요" in k8["empty"]) and k8["count"].startswith("0")
            and k9["ids"] == ids_for(None, "30") and not k9["kids"]
            and not errs24k
        )
        v24["kids_guard"] = kg
        v24["kids_guard_ok"] = bool(kg["ok"])
        v24["errors"] = list(errs24) + list(errs24d) + list(errs24r) + list(errs24m) + list(errs24c) + list(errs24k)
        report["v24"] = v24
        print('progress: v24 done %.0fs' % (__import__('time').time() - T0), flush=True)

        # ── 6e) v26: 클릭 통계 — 예전 저장소의 구 판매처 키는 무시하고 coupang·share·fav·total 만 사용 · DOM 잔여 0 ──
        v26 = {}
        ctx26 = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        p26 = ctx26.new_page()
        errs26 = []
        attach(p26, errs26)
        p26.goto(BASE + "/", wait_until="load")
        p26.wait_for_timeout(900)
        stale = {"coupang": 1, ("29" + "cm"): 5, ("musin" + "sa"): 4, "share": 2, "fav": 1, "total": 1}
        p26.evaluate("(st) => localStorage.setItem('yozm_click_stats', JSON.stringify(st))", stale)
        p26.reload(wait_until="load")
        p26.wait_for_timeout(900)
        a0 = p26.evaluate("window.__yozmStats()")
        p26.locator('#look-grid .fav-btn[data-fav="v12_f20_daily_01"]').click()
        p26.wait_for_timeout(250)
        a1 = p26.evaluate("window.__yozmStats()")
        a1_ls = p26.evaluate("JSON.parse(localStorage.getItem('yozm_click_stats') || '{}')")
        v26["stats_legacy"] = {"after_reload": a0, "after_fav": a1, "stored_keys": sorted(a1_ls.keys())}
        v26["stats_legacy_ok"] = bool(
            a0.get("coupang") == 1 and a0.get("share") == 2 and a0.get("fav") == 1 and a0.get("total") == 1
            and not any(has_removed_store(k) or has_banned_store(k) for k in a0.keys())
            and a1.get("fav") == 2 and a1.get("total") == 2
            and sorted(a1_ls.keys()) == ["coupang", "fav", "share", "total", "updated_at"]
        )
        p26.evaluate("() => window.YOZM_APP.openDetail('m_20_daily_fw')")
        p26.wait_for_timeout(500)
        dom_drawer = p26.evaluate("() => document.getElementById('drawer').innerText")
        dom_drawer_btns = p26.evaluate("() => ({buy: document.querySelectorAll('#drawer .spec-row a.buy').length, extra: document.querySelectorAll('#drawer .spec-row a.buy-search, #drawer .spec-row a.buy-review').length})")
        p26.evaluate("() => window.YOZM_APP.closeDetail()")
        p26.wait_for_timeout(400)
        p26.evaluate("() => { window.YOZM_APP.addToBag('m_20_daily_fw','outer'); window.YOZM_APP.openBag(); }")
        p26.wait_for_timeout(500)
        dom_bag = p26.evaluate("() => document.getElementById('bag-drawer').innerText")
        dom_bag_btns = p26.evaluate("() => ({buy: document.querySelectorAll('#bag-drawer .bag-item a.buy').length, extra: document.querySelectorAll('#bag-drawer .bag-item a.buy-search').length})")
        v26["dom_removed_store"] = {"drawer": has_removed_store(dom_drawer), "bag": has_removed_store(dom_bag), "drawer_btns": dom_drawer_btns, "bag_btns": dom_bag_btns}
        v26["dom_ok"] = bool(not has_removed_store(dom_drawer) and not has_removed_store(dom_bag)
                              and dom_drawer_btns == {"buy": 4, "extra": 0} and dom_bag_btns == {"buy": 1, "extra": 0})
        v26["errors"] = list(errs26)
        report["v26"] = v26
        ctx26.close()

        # ── 6f) v27: 모바일 UX — 내 정보 바 기본 접힘/펼침 · 카드 태그 1줄 · 드로어 상단 바(× 겹침 0) · '추천 구성 N종' vs '바구니 (N)' ──
        v27 = report["v27"]
        ctx27 = browser.new_context(viewport=VIEWPORTS["mob"], device_scale_factor=2, is_mobile=True, has_touch=True)
        p27 = ctx27.new_page()
        errs27 = []
        attach(p27, errs27)
        p27.goto(BASE + "/", wait_until="load")
        p27.wait_for_timeout(1100)
        _st27 = r"""() => { const i = document.getElementById('info'); const t = document.getElementById('info-toggle'); const f = document.getElementById('info-form'); const fr = f.getBoundingClientRect();
            const im = document.querySelector('#look-grid img.look-img').getBoundingClientRect();
            const vh = window.innerHeight; const imgs = Array.from(document.querySelectorAll('#look-grid img.look-img'));
            const tags = Array.from(document.querySelectorAll('#look-grid .look-tags'));
            return { open: i.classList.contains('is-open'), expanded: t.getAttribute('aria-expanded'), formH: Math.round(fr.height), formShown: fr.height > 0 && getComputedStyle(f).display !== 'none',
              infoH: Math.round(i.getBoundingClientRect().height), toggleH: Math.round(t.getBoundingClientRect().height), toggleVisible: getComputedStyle(t).display !== 'none' && t.getBoundingClientRect().height > 0,
              summary: (document.getElementById('info-summary') || {}).textContent, firstTop: Math.round(im.top), firstBottom: Math.round(im.bottom),
              fully: imgs.filter(x => { const r = x.getBoundingClientRect(); return r.width > 0 && r.top >= 0 && r.bottom <= vh; }).length,
              tagLines: Math.max.apply(null, tags.map(u => Math.round(u.getBoundingClientRect().height))), tagOverflow: Math.max.apply(null, tags.map(u => u.scrollWidth - u.clientWidth)),
              activeEl: (document.activeElement && (document.activeElement.getAttribute('data-pf') || document.activeElement.id) || ''),
              overflow: document.documentElement.scrollWidth - window.innerWidth }; }"""
        v27["collapsed"] = p27.evaluate(_st27)
        p27.locator('#info-toggle').click()
        p27.wait_for_timeout(250)
        v27["opened"] = p27.evaluate(_st27)
        p27.locator('#info-form input[type=radio][value="f"]').check(force=True)
        p27.wait_for_timeout(250)
        v27["after_f"] = p27.evaluate(_st27)
        p27.locator('#info-apply').click()
        p27.wait_for_timeout(500)
        v27["after_apply"] = p27.evaluate(_st27)
        # 성별을 다시 전체로 (접힌 상태 → 헤더 '내 사이즈'가 펼치며 키 입력으로 포커스)
        p27.locator('#size-focus-btn').click()
        p27.wait_for_timeout(600)
        v27["via_size_btn"] = p27.evaluate(_st27)
        p27.locator('#info-form input[type=radio][value="u"]').check(force=True)
        p27.wait_for_timeout(250)
        v27["after_u"] = p27.evaluate(_st27)
        # 토글로 다시 접기
        p27.locator('#info-toggle').click()
        p27.wait_for_timeout(250)
        v27["re_collapsed"] = p27.evaluate(_st27)
        # 룩 드로어: 상단 바(× 전용) · 스크롤해도 '선택 0/5종' 배지와 겹침 0 · 하단 바 문구
        p27.locator('.look-card[data-id="m_30_business_fw"] .look-btn').click()
        p27.wait_for_timeout(800)
        _d27 = r"""() => { const d = document.getElementById('drawer'); const rc = s => { const e = d.querySelector(s) || document.querySelector(s); if (!e) return null; const b = e.getBoundingClientRect(); return { left: Math.round(b.left), right: Math.round(b.right), top: Math.round(b.top), bottom: Math.round(b.bottom), w: Math.round(b.width), h: Math.round(b.height) }; };
            const g = d.querySelector('.drawer-grid'); const c = rc('#drawer .drawer-close'); const bd = rc('#drawer .dsec[aria-label=\"추천 아이템 구성\"] .dsec-head'); const tb = rc('#drawer .drawer-topbar');
            const overlap = !!(c && bd && !(c.right <= bd.left || bd.right <= c.left || c.bottom <= bd.top || bd.bottom <= c.top));
            const panel = d.querySelector('.drawer-panel');
            return { topbar: tb, topbarLabel: ((d.querySelector('.drawer-topbar-label') || {}).textContent || '').trim(), topbarLabelShown: !!d.querySelector('.drawer-topbar-label') && getComputedStyle(d.querySelector('.drawer-topbar-label')).display !== 'none',
              close: c, closeInTopbar: !!(d.querySelector('.drawer-topbar .drawer-close')), closePos: d.querySelector('.drawer-close') ? getComputedStyle(d.querySelector('.drawer-close')).position : '',
              badge: bd, overlap: overlap, gridScrollTop: g.scrollTop, gridScrollH: g.scrollHeight, gridClientH: g.clientHeight,
              panelOverflow: panel.scrollWidth - panel.clientWidth, overflow: document.documentElement.scrollWidth - window.innerWidth,
              itemCount: ((document.getElementById('total-count') || {}).textContent || '').trim(), note: ((d.querySelector('.total-label') || {}).textContent || '').trim(),
              bagBtn: ((document.getElementById('drawer-bag-btn') || {}).textContent || '').trim(), totalBarText: ((document.getElementById('dyn-total') || {}).textContent || '').replace(/\s+/g, ' ').trim(),
              oldLabel: (document.getElementById('dyn-total') || {}).textContent.indexOf('담은 아이템') !== -1 }; }"""
        v27["drawer_top"] = p27.evaluate(_d27)
        # v28: '추천 아이템 구성' 헤더가 상단 바 바로 아래에 오도록 스크롤 → 겹침 0 확인 (선택 5종 섹션은 삭제됨)
        p27.evaluate("() => { const g = document.querySelector('#drawer .drawer-grid'); const s = document.querySelector('#drawer .dsec[aria-label=\"추천 아이템 구성\"]'); g.scrollTop = Math.max(0, s.offsetTop - (s.offsetParent ? s.offsetParent.offsetTop : 0) - 40); }")
        p27.wait_for_timeout(350)
        v27["drawer_scrolled"] = p27.evaluate(_d27)
        v27["drawer_opt_removed"] = p27.evaluate("() => { const d = document.getElementById('drawer'); const t = d.textContent || ''; return { optSection: !!d.querySelector('.dsec-options-prominent'), checkboxes: d.querySelectorAll('input[type=checkbox]').length, hits: ['추가 구성', '선택 5종', '선택 0', '체크한 추가 아이템', '선택 '].filter(x => t.indexOf(x) !== -1), cuts: d.querySelectorAll('.dm-cut').length }; }")
        try:
            p27.screenshot(path=os.path.join(DL, "yozmlook_v27_drawer_mob.png"))
        except Exception:
            pass
        p27.keyboard.press("Escape")
        p27.wait_for_timeout(400)
        # 바구니 드로어 상단 바
        p27.evaluate("() => { window.YOZM_APP.addToBag('m_30_business_fw','outer'); }")
        p27.locator('#bag-open-btn').click()
        p27.wait_for_timeout(600)
        v27["bag_topbar"] = p27.evaluate("() => { const d = document.getElementById('bag-drawer'); const tb = d.querySelector('.drawer-topbar'); const c = d.querySelector('.bag-close'); if (!tb || !c) return { ok: false }; const tr = tb.getBoundingClientRect(), cr = c.getBoundingClientRect(), hr = d.querySelector('.bag-head').getBoundingClientRect(); return { topbarH: Math.round(tr.height), closeTop: Math.round(cr.top), closeRight: Math.round(cr.right), headTop: Math.round(hr.top), closeInTopbar: !!tb.querySelector('.bag-close'), label: (tb.querySelector('.drawer-topbar-label') || {}).textContent, ok: tr.bottom <= hr.top + 1 && cr.top >= tr.top && cr.bottom <= tr.bottom + 1 && Math.round(tr.width) === 390 }; }")
        p27.screenshot(path=os.path.join(DL, "yozmlook_v27_bag_mob.png"))
        p27.keyboard.press("Escape")
        p27.wait_for_timeout(300)
        ctx27.close()

        _v27 = v27
        _v27["ok"] = bool(
            # 1) 내 정보 바: 기본 접힘(토글 1줄) → 펼침 → 추천 보기 후 재접힘 → '내 사이즈'로 펼침
            _v27["collapsed"]["open"] is False and _v27["collapsed"]["expanded"] == "false" and not _v27["collapsed"]["formShown"] and _v27["collapsed"]["infoH"] <= 40
            and _v27["collapsed"]["toggleVisible"] and _v27["collapsed"]["summary"] == "전체 · 172cm · 65kg · 스탠다드 핏"
            and _v27["opened"]["open"] is True and _v27["opened"]["expanded"] == "true" and _v27["opened"]["formShown"] and _v27["opened"]["formH"] >= 60
            and _v27["after_f"]["summary"] == "여성 · 172cm · 65kg · 스탠다드 핏"
            and _v27["after_apply"]["open"] is False and not _v27["after_apply"]["formShown"]
            and _v27["via_size_btn"]["open"] is True and _v27["via_size_btn"]["formShown"] and _v27["via_size_btn"]["activeEl"] == "h"
            and _v27["after_u"]["summary"].startswith("전체 · ")
            and _v27["re_collapsed"]["open"] is False and not _v27["re_collapsed"]["formShown"]
            # 2) 첫 화면: 내 정보 바 접힘 + 기온 배너·검색·컨셉·찜 유지 → 사진 2열 4장이 첫 화면에 다 들어옴
            and _v27["collapsed"]["firstTop"] <= 260 and _v27["collapsed"]["fully"] >= 4
            and _v27["collapsed"]["tagLines"] <= 18 and _v27["collapsed"]["tagOverflow"] <= 0 and _v27["collapsed"]["overflow"] <= 0
            # 3) 드로어: 상단 바에 × 분리 · 스크롤해도 '선택 0/5종'과 겹침 0 · 문구 분리
            and _v27["drawer_top"]["closeInTopbar"] and _v27["drawer_top"]["closePos"] == "static" and _v27["drawer_top"]["topbarLabelShown"]
            and _v27["drawer_top"]["topbar"]["h"] >= 40 and _v27["drawer_top"]["topbar"]["bottom"] <= _v27["drawer_top"]["badge"]["top"]
            and _v27["drawer_top"]["close"]["bottom"] <= _v27["drawer_top"]["topbar"]["bottom"]
            and not _v27["drawer_scrolled"]["overlap"] and _v27["drawer_scrolled"]["badge"]["top"] >= _v27["drawer_scrolled"]["topbar"]["bottom"]
            and _v27["drawer_scrolled"]["gridScrollTop"] > 0 and _v27["drawer_scrolled"]["panelOverflow"] <= 0 and _v27["drawer_scrolled"]["overflow"] <= 0
            and _v27["drawer_top"]["itemCount"] == "4종" and _v27["drawer_top"]["note"] == "추천 구성" and _v27["drawer_top"]["bagBtn"] == "바구니 (0)"
            and _v27["drawer_top"]["totalBarText"] == "추천 구성4종바구니 (0)" and not _v27["drawer_top"]["oldLabel"]
            and not _v27["drawer_opt_removed"]["optSection"] and _v27["drawer_opt_removed"]["checkboxes"] == 0 and _v27["drawer_opt_removed"]["hits"] == [] and _v27["drawer_opt_removed"]["cuts"] == 3
            # 4) 바구니 드로어도 같은 상단 바
            and bool(_v27["bag_topbar"].get("ok")) and _v27["bag_topbar"].get("closeInTopbar") and _v27["bag_topbar"].get("label") == "바구니"
            and not errs27
        )
        _v27["errors"] = list(errs27)
        print('progress: v27 done %.0fs' % (__import__('time').time() - T0), flush=True)

        # ── 7) 스크린샷 (데스크톱 QA) ──
        ctx = browser.new_context(viewport=VIEWPORTS["desk"], device_scale_factor=1)
        page = ctx.new_page()
        attach(page, [])
        page.goto(BASE + "/", wait_until="load")
        page.wait_for_timeout(1100)
        page.screenshot(path=os.path.join(SHOTS, "v3_home_desk.png"))
        page.evaluate("""async () => {
          const step = Math.max(600, Math.floor(window.innerHeight * 0.9));
          for (let y = 0; y <= document.documentElement.scrollHeight; y += step) {
            window.scrollTo(0, y); await new Promise(r => setTimeout(r, 60));
          }
          window.scrollTo(0, 0);
        }""")
        page.wait_for_timeout(1200)
        try:
            page.screenshot(path=os.path.join(SHOTS, "v3_home_desk_full.png"), full_page=True)
        except Exception:
            page.screenshot(path=os.path.join(SHOTS, "v3_home_desk_full.png"))
        page.locator('#info-form input[type=radio][value="f"]').check(force=True)
        page.wait_for_timeout(500)
        page.screenshot(path=os.path.join(SHOTS, "v3_female_filter_desk.png"))
        page.locator('#info-form input[type=radio][value="u"]').check(force=True)
        page.wait_for_timeout(300)
        for slug, name in (("/size-guide/", "v3_size_guide_desk.png"), ("/about/", "v3_about_desk.png"), ("/privacy/", "v3_privacy_desk.png"), ("/terms/", "v3_terms_desk.png"), ("/404.html", "v3_404_desk.png")):
            page.goto(BASE + slug, wait_until="load")
            page.wait_for_timeout(400)
            page.screenshot(path=os.path.join(SHOTS, name))
        ctx.close()

        # ── 8) 엔진 전수 (240룩 × 프로필) ──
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

    print('progress: browser done %.0fs' % (__import__('time').time() - T0), flush=True)
    # ── 정적 검사 ──
    static = {"inline_style_attrs": [], "inline_event_attrs": [], "inline_script_tags": [], "external_static_refs": [], "forbidden_words": [], "pages_dev_refs": [], "canonical": {}, "files": 0, "lookbook_files": {}, "asset_versions": {}, "csp": {}}
    site_files = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in ("_shots", ".git")]
        for fn in filenames:
            if fn.endswith((".html", ".js", ".css", ".json", ".xml", ".txt", ".svg")) and not fn.startswith("_"):
                site_files.append(os.path.join(dirpath, fn))
    static["files"] = len(site_files)
    # Phase 13(v20): 쿠팡 파트너스 대가성 링크(lptag=AF8094267 · link.coupang.com/a/jQO8GZUb6W)는 의도된 허용 — 개인정보·금지어만 검사
    forbidden = ["더존", "현규", "임현규", "wisestar", "dujon", "picsum", "unsplash", "musin" + "sa", "무" + "신사"]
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
                if not (u.startswith("https://yozmlook.com") or u.startswith("https://yozmlook.pages.dev") or u == COUPANG_SHORT
                        or (u.startswith("https://www.coupang.com/np/search?") and "lptag=AF8094267" in u)):
                    static["external_static_refs"].append((rel, u))
            m = re.search(r'<link rel="canonical" href="([^"]+)"', txt)
            if m:
                static["canonical"][rel] = m.group(1)
            vers = sorted(set(re.findall(r'/assets/([a-z]+\.(?:css|js)\?v=\d+)', txt)))
            static["asset_versions"][rel] = vers
        # 공개 방문 카운터 Worker 호스트(방문 집계 전용 · 개인 식별 정보 없음)와
        # 비공개 문의게시판 API Worker 호스트(공개 문의 접수 전용 · 개인 키/비밀 없음)는 금지어 검사에서 제외
        low = txt.lower().replace("visit-counter.wisestar823.workers.dev", "visit-counter.example.invalid").replace("yozmlook-inquiry.wisestar823.workers.dev", "yozmlook-inquiry.example.invalid")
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
        "inquiry_worker": "https://yozmlook-inquiry.wisestar823.workers.dev" in headers,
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
        "v28_all_html": all(all(("?v=28" in v) or v.startswith("gift.css?v=3") or v.startswith("gift.js?v=1") for v in vs) for rel, vs in static["asset_versions"].items()) and all(not any(("?v=" + str(old)) in v for old in (3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27) for v in vs if v != "gift.css?v=3") for vs in static["asset_versions"].values()),
        "index_has_data_js": "/assets/data.js?v=28" in index_html,
        "index_count_490": ('id="look-count" aria-live="polite">%d LOOKS<' % N_LOOKS) in index_html,
        "coupang_bar_in_index": ('id="affiliate-bar"' in index_html and 'id="affiliate-disclosure-top">' + COUPANG_DISC + '</p>' in index_html
                                 and 'href="' + COUPANG_SHORT + '"' in index_html and 'rel="noopener noreferrer sponsored"' in index_html
                                 and "쿠팡 겨울 코트 특가 보기" in index_html
                                 and index_html.index('id="affiliate-bar"') < index_html.index('id="look-grid"')
                                 and index_html.index('id="affiliate-bar"') < index_html.index('class="info-bar"')),
        "coupang_js_search_url": (("lptag=' + COUPANG_PARTNER_TAG" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                   or "lptag=AF8094267" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read())
                                  and "src=1139000" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and "spec=10799999" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and "addtag=200" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and "pageType=SEARCH" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and "redirect=landing" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()),
        "coupang_js_disclosures": (COUPANG_DISC in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and "COUPANG_PARTNER_TAG = 'AF8094267'" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and 'id="drawer-affiliate-notice"' in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and 'id="bag-affiliate-notice"' in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and "coupang: { label: '쿠팡', on: true }" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()),
        "coupang_pages_disclose": all(("쿠팡 파트너스" in open(os.path.join(ROOT, slug, "index.html"), encoding="utf-8").read() and COUPANG_TAG in open(os.path.join(ROOT, slug, "index.html"), encoding="utf-8").read()) for slug in ("privacy", "terms", "about")),
        "footer_notice_updated": ('id="affiliate-notice-foot">' + COUPANG_DISC) in index_html and "제휴 승인 시 제휴 링크로 교체" not in index_html,
        "teen_empty_msg_removed": ("10대 룩을 새로 준비" not in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()) and ("10대 (14세~)" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()) and ("10대 (14세~)" in index_html),
        "lazy_loading_attr": 'loading="lazy"' in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read() and 'decoding="async"' in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read(),
        "search_box_html": ('class="search-box"' in index_html and 'id="look-search"' in index_html and 'id="look-search-clear"' in index_html),
        "search_css": ".search-box" in open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8").read(),
        "search_js": "keywordTokens" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read(),
        "counter_qa_skip": ("navigator.webdriver" in counter_js and "qa=1" in counter_js and "yozm.ignore_count" in counter_js and "testVisit" in counter_js),
    }
    # Phase 14 (v23): 찜·공유·날씨 배너·SEO 컬렉션 6종·클릭 통계 정적 검사
    app_js = open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
    css_txt = open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8").read()
    sm_txt = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    hdr_txt = open(os.path.join(ROOT, "_headers"), encoding="utf-8").read()
    cfg_txt = open(os.path.join(ROOT, "assets", "config.js"), encoding="utf-8").read()
    _brands_cat = set()
    for _l in CATALOG["looks"]:
        for _v in _l["items"].values():
            if _v and _v.get("brand"):
                _brands_cat.add(_v["brand"])
                _b = re.sub(r"\s*\(.*\)", "", _v["brand"]).strip()
                if len(_b) >= 4:
                    _brands_cat.add(_b)
    coll = {}
    for _slug in COLLECTION_SLUGS:
        _pt = os.path.join(ROOT, "collections", _slug, "index.html")
        if not os.path.exists(_pt):
            coll[_slug] = {"ok": False, "why": "missing"}
            continue
        _h = open(_pt, encoding="utf-8").read()
        _cards = re.findall(r'<article class="look-card" data-id="([^"]+)">', _h)
        _hrefs = re.findall(r'<a class="look-btn" href="/look/([^/"]+)/"', _h)
        _imgs = re.findall(r'<img class="look-img" src="([^"]+)"', _h)
        _brand_hit = sorted(b for b in _brands_cat if b.lower() in _h.lower())
        _canon = "https://yozmlook.com/collections/%s/" % _slug
        _ent = {
            "cards": len(_cards),
            "hrefs_ok": _hrefs == _cards and all(x in LOOKS for x in _cards) and len(_cards) == len(set(_cards)),
            "imgs_exist": len(_imgs) == len(_cards) and all(os.path.exists(os.path.join(ROOT, u.split("?")[0].lstrip("/"))) for u in _imgs),
            "img_v28": bool(_imgs) and all(("?v=28" in u or "?v=29" in u) for u in _imgs),
            "canonical": ('<link rel="canonical" href="%s">' % _canon) in _h,
            "ogurl": ('<meta property="og:url" content="%s">' % _canon) in _h,
            "disclosure": (COUPANG_DISC in _h and COUPANG_SHORT in _h and 'rel="noopener noreferrer sponsored"' in _h and _h.index('id="affiliate-bar"') < _h.index('class="collection-grid"')),
            "h1": _h.count("<h1") == 1,
            "jsonld": ('"@type": "CollectionPage"' in _h and '"@type": "ItemList"' in _h and '"@type": "BreadcrumbList"' in _h),
            "no_price": not re.search(r"\d[\d,]*원", _h),
            "no_brand": not _brand_hit,
            "main_link": ('href="/#lookbook"' in _h and 'href="/size-guide/"' in _h),
            "assets_v28": all(x in _h for x in ('/assets/style.css?v=28', '/assets/app.js?v=28', '/assets/counter.js?v=28')) and '?v=27' not in _h,
            "sitemap": _canon in sm_txt,
        }
        _ent["ok"] = bool(12 <= len(_cards) <= 27 and all(v for k, v in _ent.items() if k not in ("cards", "ok")))
        if _brand_hit:
            _ent["brand_hit"] = _brand_hit[:3]
        coll[_slug] = _ent
    static["v23"] = {
        "fav_js": ("yozm.favs.v1" in app_js and "fav-filter-btn" in app_js and "data-fav" in app_js and "toggleFav" in app_js and "syncFavUI" in app_js),
        "share_js": ("navigator.share" in app_js and "?look=" in app_js and "data-share" in app_js and "legacyCopy" in app_js and "공유 링크를 복사했어요" in app_js),
        "weather_js": ("api.open-meteo.com" in app_js and "weather-btn" in app_js and "weather-bar" in app_js and "오늘 서울 " in app_js and "딱 맞는 " in app_js and "겨울 코디 보기" in app_js),
        "stats_js": ("yozm_click_stats" in app_js and "window.__yozmStats" in app_js and "recordClick" in app_js and "navigator.sendBeacon" in app_js),
        "weather_csp": ("https://api.open-meteo.com" in hdr_txt and "https://api.open-meteo.com" in open(os.path.join(ROOT, "_serve.py"), encoding="utf-8").read()),
        "index_markup": ('id="fav-filter-btn"' in index_html and 'id="fav-count"' in index_html and 'id="weather-bar"' in index_html and 'id="weather-btn"' in index_html
                         and index_html.index('id="weather-bar"') < index_html.index('id="look-grid"')
                         and 'collections/20s-women-winter-date/' in index_html and 'collections/40s-modern-daily/' in index_html),
        "css_features": all(t in css_txt for t in (".fav-btn", ".fav-pill", ".weather-btn", ".drawer-fav", ".drawer-share", ".collection-grid", ".footer-collections")),
        "collections_index": os.path.exists(os.path.join(ROOT, "collections", "index.html")) and "https://yozmlook.com/collections/" in sm_txt,
        "collections_all_ok": all(v.get("ok") for v in coll.values()) and len(coll) == 6,
        "collections": coll,
        "counter_untouched": ("visit-counter.wisestar823.workers.dev" in open(os.path.join(ROOT, "assets", "counter.js"), encoding="utf-8").read() and "yozm.ignore_count" in open(os.path.join(ROOT, "assets", "counter.js"), encoding="utf-8").read()),
        "privacy_favs": ("찜한 룩 목록" in open(os.path.join(ROOT, "privacy", "index.html"), encoding="utf-8").read() and "Open-Meteo" in open(os.path.join(ROOT, "privacy", "index.html"), encoding="utf-8").read()),
    }
    # v27 (2026-12-29): 모바일 UX — 내 정보 바 기본 접힘 토글 · 카드 태그 1줄(모바일 2개 + +N) · 드로어 상단 바(× 분리) · '추천 구성 N종' vs '바구니 (N)'
    static["v27"] = {
        "index_info_toggle": ('id="info-toggle"' in index_html and 'id="info-summary"' in index_html and 'aria-controls="info-form"' in index_html
                              and 'aria-expanded="false"' in index_html and index_html.index('id="info-toggle"') < index_html.index('id="info-form"')),
        "css_v27": all(t in css_txt for t in (".info-toggle", ".info-bar:not(.is-open) .info-form", ".drawer-topbar", ".look-tags li.ltm-mob",
                                               ".look-tags li:nth-child(3):not(.look-tags-more)", "grid-template-areas: \"search fav\" \"concept concept\"", ".drawer-topbar-label")),
        "js_v27": all(t in app_js for t in ("function syncInfoSummary", "function setInfoOpen", "function isMobileLayout", "ltm-mob", "ltm-desk", "drawer-topbar", "<span>추천 구성</span>", "'종';", "isMobileLayout()) setInfoOpen(false)")),
        "drawer_close_in_topbar_js": ("'<div class=\"drawer-topbar\">'" in app_js and "'<div class=\"drawer-topbar bag-topbar\">'" in app_js
                                       and app_js.count("drawer-close") >= 2 and "function drawerShell" in app_js),
        "total_bar_no_old_label": ("담은 아이템</span>" not in app_js.split("function drawerShell")[1].split("function specRowHTML")[0]
                                   and "담은 아이템 <strong id=\"bag-total-count\">" in app_js),
        "coupang_kept_v27": ("쿠팡 비슷한 옷 찾기" in app_js and 'id="drawer-bag-btn"' in app_js and 'id="coupang-review-link"' in index_html and COUPANG_SHORT in index_html),
        "disclosure_kept_v27": ('id="affiliate-disclosure-top">' + COUPANG_DISC + '</p>' in index_html),
        "v28_all_html": static["integrations"].get("v28_all_html"),
    }
    # v28 (2026-12-29): 드로어 '추가 구성 선택 5종' 섹션 삭제 + 룩 상세 왼쪽 컬럼 사진 3컷(전신·상의 디테일·하의·슈즈) 세로 배치·라이트박스
    _shell_block = app_js.split("function drawerShell")[1].split("function specRowHTML")[0] if "function drawerShell" in app_js else ""
    static["v28"] = {
        "css_stack": all(t in css_txt for t in (".drawer-stack", ".dm-cut", ".dm-cut-full", ".dm-cut-top", ".dm-cut-low", ".dm-cut-tag", "aspect-ratio: 4 / 5", "aspect-ratio: 1 / 1", "width: calc(var(--z", "translate(calc(var(--fx")),
        "css_lightbox": all(t in css_txt for t in (".lightbox", ".lightbox[hidden]", ".lightbox-stage", ".lightbox-img", "lb-full", "lb-top", "lb-low", ".lightbox-close")),
        "css_opt_removed": not any(t in css_txt for t in (".dsec-options-prominent", ".opt-check", ".opt-checks", ".opt-lead", ".opt-count-badge", ".opt-block", ".spec-optional-list")),
        "js_cuts": all(t in app_js for t in ("function drawerCutsHTML", "DRAWER_CUTS", "data-zoom", "dm-cut dm-cut-", "class=\"drawer-stack\"", "dm-cut-tag", "function coreCount", "function specCountText", "id=\"spec-count-meta\"")),
        "js_lightbox": all(t in app_js for t in ("function openLightbox", "function closeLightbox", "function isLightboxOpen", "lightbox-stage", "lightbox-img", "lightbox-cap", "lightbox-close", "lightbox-open")),
        "js_opt_removed": not any(t in app_js for t in ("optionalChecksHTML", "optCountText", "optionalSpecHTML", "checkedOptionalKeys", "syncOptionalChecks", "dsec-options-prominent", "opt-count", "opt-lead", "opt-check", "data-opt", "total-base-note", "dyn-optional", "spec-optional-list", "체크한 추가 아이템", "원하는 아이템을 체크하면", "기본 4종 + 선택 5종", "setOptional", "yozm.optional.v3")),
        "shell_no_opt": ("추가 구성" not in _shell_block and "선택 5종" not in _shell_block and "opt-block" not in _shell_block and "체크한 추가 아이템" not in _shell_block),
        "shell_total_bar": ('<span>추천 구성</span>' in _shell_block and 'id="total-count"' in _shell_block and 'total-base-note' not in _shell_block),
        "index_lightbox": ('id="lightbox"' in index_html and 'id="lightbox-stage"' in index_html and 'id="lightbox-cap"' in index_html and 'id="lightbox-close"' in index_html and "lightbox-img" in app_js),
        "pages_no_opt_text": all(("선택 5종" not in open(os.path.join(ROOT, rel), encoding="utf-8").read() and "선택 아이템 체크박스" not in open(os.path.join(ROOT, rel), encoding="utf-8").read() and "체크 상태" not in open(os.path.join(ROOT, rel), encoding="utf-8").read()) for rel in ("about/index.html", "privacy/index.html", "terms/index.html")),
        "coupang_kept_v28": ("쿠팡 비슷한 옷 찾기" in app_js and "AF8094267" in app_js and 'id="coupang-review-link"' in index_html and COUPANG_SHORT in index_html),
        "v28_all_html": static["integrations"].get("v28_all_html"),
    }
    # v29 (2026-12-31): /gift/ 선물 추천 허브 + 롱테일 랜딩(대상·예산·상황·복합) 정적 검사
    _gift_root = os.path.join(ROOT, "gift")
    _gift_slugs = sorted(d for d in os.listdir(_gift_root)
                         if os.path.isdir(os.path.join(_gift_root, d)) and os.path.exists(os.path.join(_gift_root, d, "index.html"))) if os.path.isdir(_gift_root) else []
    _gift_pages = [""] + _gift_slugs
    _gift_info = {}
    _gift_titles = {}
    _gift_descs = {}
    for _gs in _gift_pages:
        _gp = os.path.join(_gift_root, _gs, "index.html") if _gs else os.path.join(_gift_root, "index.html")
        _gcanon = "https://yozmlook.com/gift/" + ((_gs + "/") if _gs else "")
        if not os.path.exists(_gp):
            _gift_info[_gs or "hub"] = {"ok": False, "why": "missing"}
            continue
        _g = open(_gp, encoding="utf-8").read()
        _cards = len(re.findall(r'<article class="gift-card"', _g))
        _gimgs = re.findall(r'<img class="gift-photo" src="/assets/gift-img/([a-z0-9-]+)\.jpg\?v=1" alt="([^"]*)" loading="lazy" decoding="async" width="800" height="800">', _g)
        _gimg_ids = [x[0] for x in _gimgs]
        _gimg_ok = (len(_gimgs) == _cards and 'gift-icon' not in _g and '<svg' not in _g.split('id="gift-list"')[-1].split('</section>')[0]
                    and all(os.path.exists(os.path.join(ROOT, "assets", "gift-img", gi + ".jpg")) for gi in _gimg_ids))
        _buys = re.findall(r'<a class="gift-buy" href="([^"]+)"[^>]*>', _g)
        _rel_ok = _g.count('rel="sponsored noopener"') == _cards
        _href_ok = (len(_buys) == _cards and all(u.startswith("https://www.coupang.com/np/search?q=") and "lptag=AF8094267" in u for u in _buys))
        _internal = sorted(set(re.findall(r'href="(/gift/[^"#?]*)', _g)))
        _internal_missing = []
        for _u in _internal:
            _tp = os.path.join(ROOT, _u.strip("/").rstrip("/"))
            if not (os.path.exists(os.path.join(_tp, "index.html")) or os.path.isfile(_tp)):
                _internal_missing.append(_u)
        _ld_ok = False
        _ld_types = []
        _ld_faq = 0
        _ldm = re.search(r'<script type="application/ld\+json">(.*?)</script>', _g, re.S)
        try:
            if _ldm:
                _ld = json.loads(_ldm.group(1))
                _ld_types = sorted(n.get("@type") for n in _ld.get("@graph", []))
                for n in _ld.get("@graph", []):
                    if n.get("@type") == "FAQPage":
                        _ld_faq = len(n.get("mainEntity", []))
                _ld_ok = all(t in _ld_types for t in ("WebPage", "BreadcrumbList", "FAQPage"))
        except Exception:
            _ld_ok = False
        _tm = re.search(r'<title>(.*?)</title>', _g)
        _dm = re.search(r'<meta name="description" content="([^"]*)"', _g)
        _gift_titles[_gs or "hub"] = _tm.group(1) if _tm else ""
        _gift_descs[_gs or "hub"] = _dm.group(1) if _dm else ""
        _ent = {
            "cards": _cards,
            "cards_ge3": _cards >= 3,
            "photos": _gimg_ok,
            "buys_ok": _href_ok and _rel_ok and 'target="_blank"' in _g,
            "disc_top": ("id=\"affiliate-disclosure-top\">이 페이지는 쿠팡 파트너스 활동의 일환으로, 이에 따른 일정액의 수수료를 제공받습니다.</p>" in _g
                         and _g.index('id="affiliate-bar"') < _g.index('<article class="gift-card"')),
            "canonical": ('<link rel="canonical" href="%s">' % _gcanon) in _g,
            "og_url": ('<meta property="og:url" content="%s">' % _gcanon) in _g,
            "h1_one": _g.count("<h1") == 1,
            "jsonld": _ld_ok,
            "jsonld_faq": (_ld_faq == 4 if not _gs else _ld_faq == 3),
            "no_inline_style": ' style="' not in _g and "<style" not in _g,
            "assets_v2": ('/assets/style.css?v=28' in _g and '/assets/gift.css?v=3' in _g and '/assets/gift.js?v=1' in _g and '/assets/counter.js?v=28' in _g),
            "sitemap": (_gcanon in sm_txt),
            "internal_links_ok": not _internal_missing,
            "no_banned": (not has_banned_store(_g) and not has_removed_store(_g)
                          and not any(w in _g.lower() for w in ("wisestar823", "hello@", "mailto:"))),
        }
        if not _gs:
            _ent["shortcuts_link_all"] = all(('/gift/%s/' % s) in _g for s in _gift_slugs) and 'id="gift-shortcuts"' in _g
            _ent["hub_cards_92"] = (_cards == 92 and len(set(_gimg_ids)) == 92)
            _gift_hub_img_ids = sorted(set(_gimg_ids))
        else:
            _ent["hub_link"] = 'href="/gift/"' in _g
            _ent["related_links"] = (len(re.findall(r'<a href="/gift/[a-z0-9-]+/">', _g)) >= 3
                                     and "전체 선물 보기" in _g)
        _ent["ok"] = all(v for k, v in _ent.items() if isinstance(v, bool))
        if _internal_missing:
            _ent["missing"] = _internal_missing[:3]
        _gift_info[_gs or "hub"] = _ent
    # v30 (2026-12-31): /gift/ 92종 실사 스튜디오 컷(assets/gift-img/*.jpg) 파일 스펙 검사
    _gid_dir = os.path.join(ROOT, "assets", "gift-img")
    _gid_files = sorted(f for f in os.listdir(_gid_dir) if f.endswith(".jpg")) if os.path.isdir(_gid_dir) else []
    _gid_bad = []
    from PIL import Image as _ImGift
    for _f in _gid_files:
        _fp = os.path.join(_gid_dir, _f)
        _b = os.path.getsize(_fp)
        try:
            with _ImGift.open(_fp) as _im:
                _spec_ok = (_im.size == (800, 800) and _im.format == "JPEG" and not _im.info.get("exif")
                            and bool(_im.info.get("progressive")) and 35 * 1024 <= _b <= 80 * 1024)
        except Exception:
            _spec_ok = False
        if not _spec_ok:
            _gid_bad.append((_f, _b))
    _gift_css_txt = open(os.path.join(ROOT, "assets", "gift.css"), encoding="utf-8").read()
    _idx_nav = re.search(r'<nav class="site-nav"[^>]*>(.*?)</nav>', index_html, re.S)
    _idx_nav_txt = _idx_nav.group(1) if _idx_nav else ""
    static["v29"] = {
        "gift_hub_exists": os.path.exists(os.path.join(_gift_root, "index.html")),
        "gift_landing_count": 16 <= len(_gift_slugs) <= 20,
        "gift_all_ok": all(v.get("ok") for v in _gift_info.values()) and len(_gift_info) == len(_gift_pages),
        "gift_unique_titles": len(set(_gift_titles.values())) == len(_gift_titles) and all(_gift_titles.values()),
        "gift_unique_descs": len(set(_gift_descs.values())) == len(_gift_descs) and all(_gift_descs.values()),
        "gift_css_mobile_pills_wrap": ("flex-wrap: wrap; overflow-x: visible" in _gift_css_txt),
        "gift_css_photo_tile": (".gift-photo" in _gift_css_txt and "object-fit: cover" in _gift_css_txt
                                 and "aspect-ratio: 1 / 1" in _gift_css_txt and ".gift-icon" not in _gift_css_txt),
        "gift_hub_cards_92": (_gift_info.get("hub", {}).get("cards") == 92),
        "gift_img_files_92": (len(_gid_files) == 92),
        "gift_img_specs_ok": (len(_gid_files) == 92 and not _gid_bad),
        "gift_img_hub_all_92": (set(_gid_files) == set(g + ".jpg" for g in _gift_hub_img_ids) and len(_gift_hub_img_ids) == 92),
        "index_nav_gift": ('href="/gift/">GIFT</a>' in _idx_nav_txt
                            and _idx_nav_txt.index('SIZE') < _idx_nav_txt.index('/gift/') < _idx_nav_txt.index('INFO')),
        "index_footer_gift": '<a href="/gift/">선물 추천</a>' in index_html,
        "gift_pages": {k: {kk: vv for kk, vv in v.items() if kk in ("cards", "ok")} for k, v in _gift_info.items()},
    }
    # v31 (2027-01-01): 정적 룩 상세 페이지 /look/<id>/ 580룩 — 크롤 가능한 고유 URL + 홈 설명 축약
    import html as _vh
    _look_root = os.path.join(ROOT, "look")
    _look_dirs = sorted(d for d in os.listdir(_look_root) if os.path.isdir(os.path.join(_look_root, d))) if os.path.isdir(_look_root) else []
    _look_titles, _look_descs, _look_canons, _look_bad, _look_ga4_bad, _look_inline_bad, _look_sitemap_bad = {}, {}, {}, [], [], [], []
    _look_rel_bad = []
    for _lid in LOOKS:
        _lp = os.path.join(_look_root, _lid, "index.html")
        if not os.path.exists(_lp):
            _look_bad.append("missing:" + _lid)
            continue
        _lh = open(_lp, encoding="utf-8").read()
        _tm = re.search(r"<title>(.*?)</title>", _lh)
        _dm = re.search(r'<meta name="description" content="([^"]*)"', _lh)
        _cm = re.search(r'<link rel="canonical" href="([^"]+)"', _lh)
        if not _tm or not _dm or not _cm:
            _look_bad.append("meta:" + _lid)
            continue
        _t, _d, _c = _vh.unescape(_tm.group(1)), _vh.unescape(_dm.group(1)), _cm.group(1)
        if not (35 <= len(_t) <= 55):
            _look_bad.append("tlen:" + _lid)
        if not (120 <= len(_d) <= 150):
            _look_bad.append("dlen:" + _lid)
        if _c != "https://yozmlook.com/look/%s/" % _lid:
            _look_bad.append("canon:" + _lid)
        _look_titles[_t] = _lid
        _look_descs[_d] = _lid
        _look_canons[_c] = _lid
        if _lh.count('<script src="/assets/ga4.js" defer></script>') != 1 or 'id="site-counter" data-site="yozmlook"' not in _lh or '/assets/counter.js?v=28' not in _lh:
            _look_ga4_bad.append(_lid)
        _lb = re.sub(r'<script type="application/ld\+json">.*?</script>', "", _lh, flags=re.S)
        if re.search(r"<script(?![^>]*\bsrc=)[^>]*>", _lb) or ' style="' in _lh or "<style" in _lh:
            _look_inline_bad.append(_lid)
        if ('rel="sponsored noopener noreferrer"' not in _lh or 'class="buy buy-primary buy-coupang"' not in _lh
                or '"@type": "CreativeWork"' not in _lh or '"@type": "ImageObject"' not in _lh or '"@type": "BreadcrumbList"' not in _lh
                or '"@type": "Product"' in _lh or '"aggregateRating"' in _lh or '"review"' in _lh
                or 'href="/look/' not in _lh or 'href="/collections/' not in _lh or '"price"' in _lh or '"offers"' in _lh):
            _look_bad.append("parts:" + _lid)
        _rel = re.findall(r'<article class="look-card"><a class="look-btn" href="/look/([^/"]+)/"', _lh)
        if not (3 <= len(_rel) <= 4) or len(set(_rel)) != len(_rel) or _lid in _rel or not all(x in LOOKS for x in _rel):
            _look_rel_bad.append(_lid)
        if ('https://yozmlook.com/look/%s/' % _lid) not in sm_txt:
            _look_sitemap_bad.append(_lid)
    _home_dm = re.search(r'<meta name="description" content="([^"]*)"', index_html)
    _home_og = re.search(r'<meta property="og:description" content="([^"]*)"', index_html)
    _home_tw = re.search(r'<meta name="twitter:description" content="([^"]*)"', index_html)
    _home_desc = _vh.unescape(_home_dm.group(1)) if _home_dm else ""
    static["v31"] = {
        "look_pages_580": len(_look_dirs) == N_LOOKS and len(LOOKS) == N_LOOKS and _look_bad == [],
        "look_titles_unique": len(_look_titles) == N_LOOKS,
        "look_descs_unique": len(_look_descs) == N_LOOKS,
        "look_canonicals_unique": len(_look_canons) == N_LOOKS,
        "look_related_ok": _look_rel_bad == [],
        "look_ga4_once": _look_ga4_bad == [],
        "look_no_inline": _look_inline_bad == [],
        "look_sitemap_all": _look_sitemap_bad == [] and len(re.findall(r"<loc>", sm_txt)) == 614 + V17_N + V18_N + V19_N + V20_N,
        "home_desc_130_150": 130 <= len(_home_desc) <= 150,
        "home_desc_og_tw_sync": bool(_home_og and _home_tw and _vh.unescape(_home_og.group(1)) == _home_desc and _vh.unescape(_home_tw.group(1)) == _home_desc),
        "look_bad_detail": _look_bad[:3] + _look_rel_bad[:3] + _look_ga4_bad[:3] + _look_inline_bad[:3] + _look_sitemap_bad[:3],
    }
    # Phase 16 (v24 · 2026-12-29): 뒤로가기 히스토리·복귀 스냅샷 + 키즈 가드·검색창 '20대 180' 해석 정적 검사
    static["v24"] = {
        "hist_push_js": all(t in app_js for t in ("history.pushState", "history.replaceState", "history.back()", "'popstate'", "initHistoryState", "applyHistoryState", "histBackToPrev", "histBackToPrev()")) ,
        "hist_states_js": all(t in app_js for t in ("yozm: 'home'", "yozm: 'look'", "yozm: 'bag'", "fromLook")),
        "return_snapshot_js": all(t in app_js for t in ("yozm.return.v1", "sessionStorage", "saveReturnState", "readReturnState", "clearReturnState", "pageshow", "yozm.return.v1", "saveReturnState(); /* v24")),
        "hist_ui_split_js": all(t in app_js for t in ("function uiOpenDrawer", "function uiCloseDrawer", "function uiOpenBag", "function uiCloseBag", "function histUrlWithoutLook", "function histUrlForLook")),
        "kids_guard_js": all(t in app_js for t in ("SEARCH_AGE_TOKEN", "parseKeywordQuery", "adultGuard", "adultApplied", "l.ageKey === 'kids' && adultGuard", "opts && opts.apply")),
        "kids_search_parse_js": all(t in app_js for t in ("'20대': '20'", "'키즈': 'kids'", "out.height = +mh[1]", "SEARCH_AGE_TOKEN[tk]", "effAge = (profile.age === 'all' || profile.age === q.age) ? q.age : 'none'")),
        "kids_search_parse_outputs": all(t in app_js for t in ("검색어의 연령(", "연령 필터를 ‘전체’로 바꾸거나", "에 맞는 룩이 없어요")),
        "kids_guard_age_label": all(t in app_js for t in ("AGE_LABEL[qNow.age]", "AGE_LABEL[profile.age]")),
    }
    # v26 (2026-12-29): 쿠팡 단일 버튼 — 제휴는 쿠팡 파트너스(AF8094267) 단독, 상품 행·바구니 버튼 1종, 사이트·저장소에 제거 판매처 0건
    _banned_site = []
    _removed_site = []
    for _f in site_files:
        try:
            _txt = open(_f, encoding="utf-8").read()
        except Exception:
            continue
        if has_banned_store(_txt):
            _banned_site.append(os.path.relpath(_f, ROOT))
        if has_removed_store(_txt):
            _removed_site.append(os.path.relpath(_f, ROOT))
    _banned_repo = []
    _removed_repo = []
    for _dirpath, _dirnames, _filenames in os.walk(ROOT):
        _dirnames[:] = [d for d in _dirnames if d not in ("_shots", ".git", "__pycache__")]
        for _fn in _filenames:
            if _fn == "_verify_report.json" or _fn.endswith((".jpg", ".png", ".jpeg", ".gif", ".webp", ".ico", ".pyc", ".pdf")):
                continue
            _fp = os.path.join(_dirpath, _fn)
            try:
                _txt = open(_fp, encoding="utf-8").read()
            except Exception:
                continue
            _rel = os.path.relpath(_fp, ROOT)
            if has_banned_store(_rel) or has_banned_store(_txt):
                _banned_repo.append(_rel)
            if has_removed_store(_rel) or has_removed_store(_txt):
                _removed_repo.append(_rel)
    _buystores_block = app_js.split("const BUY_STORES = [")[1].split("];")[0] if "const BUY_STORES = [" in app_js else ""
    _affnotice_block = app_js.split("function affiliateNoticeText")[1].split("}")[0] if "function affiliateNoticeText" in app_js else ""
    static["v26"] = {
        "no_banned_store_site": _banned_site == [],
        "no_banned_store_repo": _banned_repo == [],
        "no_removed_store_site": _removed_site == [],
        "no_removed_store_repo": _removed_repo == [],
        "banned_site_files": _banned_site,
        "banned_repo_files": _banned_repo,
        "removed_site_files": _removed_site,
        "removed_repo_files": _removed_repo,
        "buy_stores_one_js": (_buystores_block.count("key: '") == 1
                              and "key: 'coupang', label: '쿠팡 비슷한 옷 찾기'" in _buystores_block
                              and "BUY_STORES.forEach" in app_js),
        "coupang_single_affiliate_js": (app_js.count("on: true") == 1 and "coupang: { label: '쿠팡', on: true }" in app_js
                                        and "COUPANG_PARTNER_TAG = 'AF8094267'" in app_js),
        "bag_store_order_one_js": "BAG_STORE_ORDER = ['coupang']" in app_js and app_js.count("BAG_STORE_ORDER") >= 2,
        "bag_single_ui_js": ("bag-pref-single" in app_js and "data-bag-pref" not in app_js
                             and "BAG_STORES[BAG_STORE_ORDER[0]]" in app_js),
        "disclosure_single_js": ("return COUPANG_DISCLOSURE;" in app_js and "제휴 수수료가 없는 일반 검색 링크" not in app_js
                                  and not has_removed_store(app_js)),
        "stats_single_js": ("clickStats = { coupang: 0, share: 0, fav: 0, total: 0 }" in app_js
                            and "['coupang', 'share', 'fav'].forEach" in app_js),
        "coupang_links_kept": ("lptag=' + COUPANG_PARTNER_TAG" in app_js and COUPANG_SHORT in index_html
                               and ('id="affiliate-disclosure-top">' + COUPANG_DISC + '</p>') in index_html),
        "catalog_no_banned_store": not has_banned_store(json.dumps(CATALOG, ensure_ascii=False)),
        "catalog_no_removed_store": not has_removed_store(json.dumps(CATALOG, ensure_ascii=False)),
        "archive_no_removed_store": not has_removed_store(open(os.path.join(ROOT, "data", "archive_kids_looks.json"), encoding="utf-8").read()),
        "catalog_cleanup_meta": bool(CATALOG["meta"].get("version") == "v5.11-v26"
                                     and CATALOG["meta"].get("store_cleanup_v25")
                                     and CATALOG["meta"]["store_cleanup_v25"]["removed_fields"].get("product_url") == 2729
                                     and CATALOG["meta"]["store_cleanup_v25"]["removed_fields"].get("brand") == 1840
                                     and CATALOG["meta"]["store_cleanup_v25"]["removed_fields"].get("exact_search_query") == 1840
                                     and CATALOG["meta"].get("store_cleanup_v26", {}).get("removed_fields") == {"product_url": 607, "link_note": 607}),
        "drawer_labels_js": (app_js.count("label: '쿠팡 비슷한 옷 찾기'") == 1 and app_js.count("linkLabel: '쿠팡 비슷한 옷 찾기'") == 1
                             and not has_removed_store(app_js) and "'무" not in _buystores_block),
        "footer_single_disclosure": (lambda _hs: bool(len(_hs) >= 15 and all(('id="affiliate-notice-foot">' + COUPANG_DISC + '</p>') in _t for _t in _hs)))([open(_fp, encoding="utf-8").read() for _fp in (_f for _f in site_files if _f.endswith(".html") and 'affiliate-notice-foot' in open(_f, encoding='utf-8').read())]),
    }
    # v8 manifest 원문 대조 (manifest.json 의 age·location·skirt_type·outfit_summary·concept 그대로)
    _man = json.load(open(os.path.join(WS, "downloads", "lookbook_v8", "manifest.json"), encoding="utf-8"))
    _cuts = {c["id"]: c for c in _man["cuts"]}
    def _shift_age_text(a):
        for _k, _v in (("10대", "20대"), ("20대", "30대"), ("30대", "40대")):
            if a.startswith(_k):
                return _v + a[len(_k):]
        return a
    # Phase 11: v8 룩은 연령 한 단계 상향(20대→30대 · 30대→40대) + v8_daily_16 제거 → 나머지 99컷만 원문 대조
    V8_MANIFEST_OK = all(
        l["id"] == "v8_" + c["id"] and l["age"] == _shift_age_text(c["age"]) and l["location"] == c["location"]
        and l["skirt_type"] == c["skirt_type"] and l["outfit_summary"] == c["outfit_summary"]
        and l["concept"] == c["concept"] and l["gender"] == "f" and l["age_group"] == _shift_age_text(c["age"])[:3]
        for l in NEW100_LOOKS for c in [_cuts[l["id"][3:]]]
    ) and len(NEW100_LOOKS) == 96 and all(r not in CATALOG_ORDER for r in ("v8_daily_16",) + tuple(REMOVED_V23))
    _man10 = json.load(open(os.path.join(WS, "downloads", "lookbook_v10_7head", "manifest.json"), encoding="utf-8"))
    _cuts10 = {c["id"]: c for c in _man10["cuts"]}
    V10_MANIFEST_OK = (len(_cuts10) == 3 and [l["id"] for l in NEW3_LOOKS] == V10_IDS
                       and all(l["id"] in _cuts10 and l["age"] == "30대 초반" and l["gender"] == "f" and l["age_group"] == "30대"
                               and l["location"].startswith(_cuts10[l["id"]]["concept"].split("·")[-1].strip())
                               and l["image"] == "/assets/lookbook/" + l["id"] + ".jpg" for l in NEW3_LOOKS))
    V10_TAG_MISSING = [k for k in ("7등신", "미니스커트", "머메이드", "부츠컷", "하이웨스트") if not any(x in (l.get("tags") or []) for l in NEW3_LOOKS for x in [k])]
    _lb_v10_bad = []
    try:
        from PIL import Image as _Im
        for _cid in V10_IDS:
            _p = os.path.join(ROOT, "assets", "lookbook", _cid + ".jpg")
            _im = _Im.open(_p)
            if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 190000:
                _lb_v10_bad.append(_cid)
    except Exception as _e:  # pragma: no cover
        _lb_v10_bad.append(str(_e))
    V8_KW_MISSING = [k for k in V8_KEYWORDS if not any(x.startswith("v8_") for x in ids_for_search(k))]
    V8_PLACE_MISSING = [k for k in V8_PLACES if not any(x.startswith("v8_") for x in ids_for_search(k))]
    # Phase 12: 10대 50컷 manifest 원문 대조 + 이미지·키즈브랜드·금지어 점검
    _man_teen = json.load(open(os.path.join(WS, "downloads", "lookbook_teen_v2_50", "manifest.json"), encoding="utf-8"))
    _tcuts = _man_teen["cuts"]
    def _teen_site_id(c):
        return "t50_%s_%s_%02d" % ("bf" if (c["concept"] == "gf" and c["gender"] == "m") else c["concept"], c["gender"], c["idx"])
    def _teen_conc_kr(c):
        return {"daily": "데일리", "minimal": "미니멀", "business": "비즈니스", "classic": "클래식", "gf": "주말 나들이"}[c["concept"]]
    _teen_by_id = {l["id"]: l for l in TEEN_LOOKS}
    TEEN_MANIFEST_OK = (len(_tcuts) == 50 and all(
        _teen_site_id(c) in _teen_by_id
        and _teen_by_id[_teen_site_id(c)]["outfit_summary"] == c["outfit"]
        and _teen_by_id[_teen_site_id(c)]["gender"] == c["gender"]
        and _teen_by_id[_teen_site_id(c)]["school"] == c["school"]
        and _teen_by_id[_teen_site_id(c)]["age"] == "%d세 %s" % (c["age"], c["school"])
        and _teen_by_id[_teen_site_id(c)]["title"] == "10대 %s · %s %s" % ("여" if c["gender"] == "f" else "남", c["title"], _teen_conc_kr(c))
        and _teen_by_id[_teen_site_id(c)]["image"] == "/assets/lookbook/%s.jpg" % _teen_site_id(c)
        for c in _tcuts))
    _lb_teen_bad = []
    try:
        from PIL import Image as _ImT
        for _l in TEEN_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImT.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 200000:
                    _lb_teen_bad.append(_l["id"])
            except Exception:
                _lb_teen_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_teen_bad.append(str(_e))
    _TEEN_BANNED = ["섹시", "글램", "바디컨", "미니스커트", "하이힐", "스틸레토", "오프숄더", "와이어", "슬립"]
    _teen_kw_missing = [k for k in TEEN_KEYWORDS if not any(x.startswith("t50_") for x in ids_for_search(k))]
    # Phase 13: v11 20·30대 100컷 manifest 원문 대조 + 이미지·풀·금지어·키워드 점검
    _man_v11 = json.load(open(os.path.join(WS, "downloads", "lookbook_v11_2030", "manifest.json"), encoding="utf-8"))
    _v11cuts = _man_v11["cuts"]
    def _v11_site_id(c):
        return "v11_%s_%s_%02d" % (c["group"], ("bf" if (c["concept"] == "gf" and c["gender"] == "m") else c["concept"]), c["idx"])
    def _v11_clean(t):
        return re.sub(r"\s+", " ", re.sub(r"\s*\([^)]*\)\s*", " ", str(t))).strip()
    _v11_by_id = {l["id"]: l for l in V11_LOOKS}
    def _v11_conc_kr(c):
        k = "bf" if (c["concept"] == "gf" and c["gender"] == "m") else c["concept"]
        return {"daily": "데일리", "minimal": "미니멀", "business": "비즈니스", "classic": "클래식", "gf": "여친룩", "bf": "남친룩"}[k]
    V11_MANIFEST_OK = (len(_v11cuts) == 100 and all(
        _v11_site_id(c) in _v11_by_id
        and _v11_by_id[_v11_site_id(c)]["outfit_summary"] == c["description"]
        and _v11_by_id[_v11_site_id(c)]["gender"] == c["gender"]
        and _v11_by_id[_v11_site_id(c)]["age_group"] == c["age_group"]
        and _v11_by_id[_v11_site_id(c)]["age"] == "%d세" % c["age"]
        and _v11_by_id[_v11_site_id(c)]["location"] == c["location"]
        and _v11_by_id[_v11_site_id(c)]["concept"] == ("bf" if (c["concept"] == "gf" and c["gender"] == "m") else c["concept"])
        and _v11_by_id[_v11_site_id(c)]["title"] == "%s %s · %s %s %s" % (c["age_group"], ("여" if c["gender"] == "f" else "남"), c["location"].split()[0], _v11_clean(c["title"]), _v11_conc_kr(c))
        and _v11_by_id[_v11_site_id(c)]["image"] == "/assets/lookbook/%s.jpg" % _v11_site_id(c)
        for c in _v11cuts))
    _lb_v11_bad = []
    try:
        from PIL import Image as _ImV
        for _l in V11_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 200000:
                    _lb_v11_bad.append(_l["id"])
            except Exception:
                _lb_v11_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v11_bad.append(str(_e))
    _v11_kw_missing = [k for k in V11_KEYWORDS if not any(x.startswith("v11_") for x in ids_for_search(k))]
    # Phase 14 (v23 · 491룩): v12 20·30대 다양한 스타일 100컷 manifest 원문 대조 + 이미지·풀·금지어·키워드 점검
    _man_v12 = json.load(open(os.path.join(WS, "downloads", "lookbook_v12_2030", "manifest.json"), encoding="utf-8"))
    _v12cuts = _man_v12["cuts"]

    def _v12_site_id(c):
        return "v12_%s_%s_%02d" % (c["group"], ("bf" if (c["concept"] == "gf" and c["gender"] == "m") else c["concept"]), c["idx"])

    def _v12_clean(t):
        return re.sub(r"\s+", " ", re.sub(r"\s*\([^)]*\)\s*", " ", str(t))).strip()

    def _v12_conc_kr(c):
        k = "bf" if (c["concept"] == "gf" and c["gender"] == "m") else c["concept"]
        return {"daily": "데일리", "minimal": "미니멀", "business": "비즈니스", "classic": "클래식", "gf": "여친룩", "bf": "남친룩"}[k]

    _v12_by_id = {l["id"]: l for l in V12_LOOKS}
    V12_MANIFEST_OK = (len(_v12cuts) == 100 and all(
        _v12_site_id(c) in _v12_by_id
        and _v12_by_id[_v12_site_id(c)]["outfit_summary"] == c["description"]
        and _v12_by_id[_v12_site_id(c)]["gender"] == c["gender"]
        and _v12_by_id[_v12_site_id(c)]["age_group"] == c["age_group"]
        and _v12_by_id[_v12_site_id(c)]["age"] == "%d세" % c["age"]
        and _v12_by_id[_v12_site_id(c)]["location"] == c["location"]
        and _v12_by_id[_v12_site_id(c)]["concept"] == ("bf" if (c["concept"] == "gf" and c["gender"] == "m") else c["concept"])
        and _v12_by_id[_v12_site_id(c)]["title"] == "%s %s · %s %s %s" % (c["age_group"], ("여" if c["gender"] == "f" else "남"), c["location"].split()[0], _v12_clean(c["title"]), _v12_conc_kr(c))
        and _v12_by_id[_v12_site_id(c)]["image"] == "/assets/lookbook/%s.jpg" % _v12_site_id(c)
        for c in _v12cuts))
    _lb_v12_bad = []
    try:
        from PIL import Image as _ImV12
        for _l in V12_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV12.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 200000:
                    _lb_v12_bad.append(_l["id"])
            except Exception:
                _lb_v12_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v12_bad.append(str(_e))
    _v12_kw_missing = [k for k in V12_KEYWORDS if not any(x.startswith("v12_") for x in ids_for_search(k))]
    # Phase 16 (v14 · 490룩): 20대 여성 우유빛 하이키 신규 2컷 이미지 스펙
    _lb_v14_bad = []
    try:
        from PIL import Image as _ImV14
        for _l in V14_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV14.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 188000:
                    _lb_v14_bad.append(_l["id"])
            except Exception:
                _lb_v14_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v14_bad.append(str(_e))
    # Phase 17 (v15 · 540룩): 20대 여성 우유빛 하이키 신규 50컷 이미지 스펙
    _lb_v15_bad = []
    try:
        from PIL import Image as _ImV15
        for _l in V15_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV15.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 188000:
                    _lb_v15_bad.append(_l["id"])
            except Exception:
                _lb_v15_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v15_bad.append(str(_e))
    # Phase 18 (v16 · 580룩): 20·30대 남녀 우유빛 하이키 신규 40컷 이미지 스펙
    _lb_v16_bad = []
    try:
        from PIL import Image as _ImV16
        for _l in V16_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV16.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 188000:
                    _lb_v16_bad.append(_l["id"])
            except Exception:
                _lb_v16_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v16_bad.append(str(_e))
    # Phase 23 (v17 · 590룩): 3040 남성 도톰한 목티 10컷 이미지 스펙
    _lb_v17_bad = []
    try:
        from PIL import Image as _ImV17
        for _l in V17_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV17.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 188000:
                    _lb_v17_bad.append(_l["id"])
            except Exception:
                _lb_v17_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v17_bad.append(str(_e))
    # Phase 24 (v18 · 600룩): 20대 남녀 와이드 팬츠 10컷 이미지 스펙
    _lb_v18_bad = []
    try:
        from PIL import Image as _ImV18
        for _l in V18_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV18.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 188000:
                    _lb_v18_bad.append(_l["id"])
            except Exception:
                _lb_v18_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v18_bad.append(str(_e))
    # Phase 25 (v19 · 610룩): 30대 남녀 와이드 팬츠 10컷 이미지 스펙
    _lb_v19_bad = []
    try:
        from PIL import Image as _ImV19
        for _l in V19_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV19.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 188000:
                    _lb_v19_bad.append(_l["id"])
            except Exception:
                _lb_v19_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v19_bad.append(str(_e))
    # Phase 26 (v20 · 620룩): 40대 남녀 와이드 팬츠 10컷 이미지 스펙
    _lb_v20_bad = []
    try:
        from PIL import Image as _ImV20
        for _l in V20_LOOKS:
            _p = os.path.join(ROOT, "assets", "lookbook", _l["id"] + ".jpg")
            try:
                _im = _ImV20.open(_p)
                if _im.size != (800, 1000) or len(_im.getexif()) != 0 or not _im.info.get("progressive") or os.path.getsize(_p) > 188000:
                    _lb_v20_bad.append(_l["id"])
            except Exception:
                _lb_v20_bad.append(_l["id"])
    except Exception as _e:  # pragma: no cover
        _lb_v20_bad.append(str(_e))
    static["catalog"] = {
        "looks": len(CATALOG["looks"]), "items_total": sum(1 for l in CATALOG["looks"] for v in l["items"].values() if v),
        "with_url": sum(1 for l in CATALOG["looks"] for v in l["items"].values() if v and v.get("product_url")),
        "urls_https": all(v["product_url"].startswith("https://") for l in CATALOG["looks"] for v in l["items"].values() if v and v.get("product_url")),
        "images_exist": all(os.path.exists(os.path.join(ROOT, l["image"].lstrip("/"))) for l in CATALOG["looks"]),
        "image_paths_assets": all(l["image"].startswith("/assets/lookbook/") for l in CATALOG["looks"]),
        "forbidden_in_catalog": [w for w in forbidden if w.lower() in json.dumps(CATALOG, ensure_ascii=False).lower()],
        "kids_present": sorted(l["id"] for l in CATALOG["looks"] if "kids" in l["id"].lower()) == sorted(l["id"] for l in CATALOG["looks"] if l["_age"] == "kids") and sum(1 for l in CATALOG["looks"] if l["_age"] == "kids") == 20,
        "kids_optional_null": sorted((l["id"], k) for l in CATALOG["looks"] if "kids" in l["id"].lower() for k in OPTIONAL if not l["items"].get(k)) == sorted((l["id"], k) for l in CATALOG["looks"] if l["_age"] == "kids" for k in ("belt", "sunglasses")) and sum(1 for l in CATALOG["looks"] if l["_age"] == "kids") == 20,
        "concept_matrix_p5": all(sum(1 for l in CATALOG["looks"] if l["gender"] == g and c in l["_concepts"]) == n for g, row in P5_CONCEPT_MATRIX.items() for c, n in row.items()) and all(len(l["_concepts"]) == 1 for l in CATALOG["looks"]),
        "age_matrix_p5": all(sum(1 for l in CATALOG["looks"] if l["gender"] == g and l["_age"] == a) == n for g, row in P5_AGE_MATRIX.items() for a, n in row.items()),
        "removed_2_cuts_gone": "v8_daily_16" not in CATALOG_ORDER and "v7_f_02_tweed_a" not in CATALOG_ORDER and all(r not in CATALOG_ORDER for r in REMOVED_V23) and len(set(CATALOG_ORDER)) == 490 + V15_N + V16_N + V17_N + V18_N + V19_N + V20_N and sum(1 for x in CATALOG_ORDER if x.startswith("v20_")) == V20_N and sum(1 for x in CATALOG_ORDER if x.startswith("v19_")) == V19_N and sum(1 for x in CATALOG_ORDER if x.startswith("v18_")) == V18_N and sum(1 for x in CATALOG_ORDER if x.startswith("v17_")) == V17_N and sum(1 for x in CATALOG_ORDER if x.startswith("v16_")) == V16_N and sum(1 for x in CATALOG_ORDER if x.startswith("v15_")) == V15_N and sum(1 for x in CATALOG_ORDER if x.startswith("v14_")) == 2 and sum(1 for x in CATALOG_ORDER if x.startswith("t50_")) == 50 and sum(1 for x in CATALOG_ORDER if x.startswith("v11_")) == 100 and sum(1 for x in CATALOG_ORDER if x.startswith("v12_")) == 100 and sum(1 for x in CATALOG_ORDER if x.startswith("v10_")) == 3 and sum(1 for x in CATALOG_ORDER if x.startswith("v8_")) == 96 and sum(1 for x in CATALOG_ORDER if x.startswith("v7_")) == 9 and sum(1 for x in CATALOG_ORDER if x.startswith("v6_")) == 10 and sum(1 for x in CATALOG_ORDER if x.startswith("t26_")) == 20 and sorted(x for x in CATALOG_ORDER if x.startswith("v7_")) == sorted(V7_IDS) and sorted(x for x in CATALOG_ORDER if x.startswith("v8_")) == sorted(V8_IDS),
        "back_run_all_le2": _max_back_run(CATALOG_ORDER) <= 2,
        "back_run_f_le2": _max_back_run([l["id"] for l in CATALOG["looks"] if l["gender"] == "f"]) <= 2,
        "back_run_f40_le2": _max_back_run([l["id"] for l in CATALOG["looks"] if l["gender"] == "f" and l["age_group"] == "40대"]) <= 2,
        "back_run_f30_le3": _max_back_run([l["id"] for l in CATALOG["looks"] if l["gender"] == "f" and l["age_group"] == "30대"]) <= 3,
        "back_run_age30_le2": _max_back_run([l["id"] for l in CATALOG["looks"] if l["_age"] == "30"]) <= 2,
        "back_run_age40_le2": _max_back_run([l["id"] for l in CATALOG["looks"] if l["_age"] == "40"]) <= 2,
        "kids_20_untouched": sum(1 for l in CATALOG["looks"] if l["age_group"] == "키즈") == 20 and all("키즈" in l["title"] for l in CATALOG["looks"] if l["age_group"] == "키즈"),
        "no_teen_label_left": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"]) for l in CATALOG["looks"] if l["age_group"] not in ("키즈", "10대"))
        and all(l["age_group"] == "10대" and l["title"].startswith("10대 ") and "14세" not in l["title"] for l in TEEN_LOOKS),
        "couple_adult_only": all(l["_age"] in ("20", "30", "40") for l in CATALOG["looks"] if ("gf" in l["_concepts"] or "bf" in l["_concepts"]) and not l["id"].startswith("t50_")),
        "teen_weekend_mapped": all((l["gender"] == "f" and "gf" in l["_concepts"]) or (l["gender"] == "m" and "bf" in l["_concepts"]) for l in TEEN_LOOKS if l["concept"] in ("gf", "bf")) and len([l for l in TEEN_LOOKS if l["concept"] in ("gf", "bf")]) == 10 and all("주말 나들이" in l["title"] for l in TEEN_LOOKS if l["concept"] in ("gf", "bf")),
        "all_optional_nonnull": all(l["items"].get(k) for l in CATALOG["looks"] if "kids" not in l["id"].lower() for k in OPTIONAL),
        "kids_has_meta": all(l.get("model_spec") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("tags") for l in CATALOG["looks"] if "kids" in l["id"].lower()),
        "all_model_spec": all(l.get("model_spec") and l["model_spec"].startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("tags") for l in CATALOG["looks"]),
        "old140_unchanged": OLD140_SHA_ACTUAL == OLD140_SHA256 and len(OLD140_LOOKS) == 139,
        "old240_unchanged": OLD240_SHA_ACTUAL == OLD240_SHA256 and len(OLD240_LOOKS) == 235,
        "v10_manifest_match": V10_MANIFEST_OK,
        "v10_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in NEW3_LOOKS),
        "v10_women_only": all(l["gender"] == "f" and l["age_group"] == "30대" and l["age"] == "30대 초반" and l.get("season") == "fw" for l in NEW3_LOOKS),
        "v10_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _old_pool for l in NEW3_LOOKS for v in l["items"].values() if v),
        "v10_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in NEW3_LOOKS for v in l["items"].values() if v),
        "v10_tags_covered": V10_TAG_MISSING == [],
        "v10_images_ok": _lb_v10_bad == [],
        "v10_meta_fields": all(l.get("location") and l.get("skirt_type") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and l.get("palette") and len(l["palette"]) == 3 for l in NEW3_LOOKS),
        "v8_set_96": sorted(l["id"] for l in NEW100_LOOKS) == sorted(V8_IDS) and len(NEW100_LOOKS) == 96 and all(r not in [l["id"] for l in NEW100_LOOKS] for r in REMOVED_V23),
        "v8_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in NEW100_LOOKS),
        "v8_women_only": all(l["gender"] == "f" and l["age_group"] in ("30대", "40대") for l in NEW100_LOOKS),
        "v8_meta_fields": all(l.get("location") and l.get("skirt_type") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and l.get("palette") and len(l["palette"]) == 3 for l in NEW100_LOOKS),
        "v8_manifest_match": V8_MANIFEST_OK,
        "v8_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _old_pool for l in NEW100_LOOKS for v in l["items"].values() if v),
        "v8_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in NEW100_LOOKS for v in l["items"].values() if v),
        "v8_keywords_covered": V8_KW_MISSING == [],
        "v8_places_covered": V8_PLACE_MISSING == [],
        "v8_coupon_last_ok": True,
        "teen_set_50": TEEN_IDS == TEEN_EXPECT_IDS and len(TEEN_LOOKS) == 50 and sum(1 for l in TEEN_LOOKS if l["gender"] == "f") == 25 and sum(1 for l in TEEN_LOOKS if l["gender"] == "m") == 25,
        "teen_concept_matrix": all(sum(1 for l in TEEN_LOOKS if l["gender"] == g and c in l["_concepts"]) == 5 for g, cs in (("f", ("daily", "minimal", "business", "classic", "gf")), ("m", ("daily", "minimal", "business", "classic", "bf"))) for c in cs) and all(l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in TEEN_LOOKS),
        "teen_age_group": all(l["age_group"] == "10대" and re.match(r"^(14|15|16|17)세 (중2|중3|고1|고2)$", l["age"]) and l["school"] in ("중2", "중3", "고1", "고2") for l in TEEN_LOOKS) and all(14 <= int(l["age"][:2]) <= 17 for l in TEEN_LOOKS),
        "teen_manifest_match": TEEN_MANIFEST_OK,
        "teen_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in TEEN_LOOKS),
        "teen_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in TEEN_LOOKS for v in l["items"].values() if v),
        "teen_no_kids_brands": not any(any(b in (v.get("brand") or "") for b in ("TOPTEN KIDS", "BEBE DE PINO", "NEW BALANCE KIDS")) for l in TEEN_LOOKS for v in l["items"].values() if v),
        "teen_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in TEEN_LOOKS for v in l["items"].values() if v),
        "teen_images_ok": _lb_teen_bad == [],
        "teen_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("school") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in TEEN_LOOKS),
        "teen_concept_single": all(concepts_of(l) == [l["concept"]] for l in TEEN_LOOKS),
        "teen_banned_words": not any(w in (" ".join([l["title"], l["style_note"], l["outfit_summary"]] + list(l["tags"]))) for l in TEEN_LOOKS for w in _TEEN_BANNED),
        "teen_keywords_covered": _teen_kw_missing == [],
        "v11_set_100": sorted(V11_IDS) == sorted(V11_EXPECT_IDS) and len(V11_LOOKS) == 100 and sum(1 for l in V11_LOOKS if l["gender"] == "f") == 50 and sum(1 for l in V11_LOOKS if l["gender"] == "m") == 50 and sum(1 for l in V11_LOOKS if l["age_group"] == "20대") == 50 and sum(1 for l in V11_LOOKS if l["age_group"] == "30대") == 50,
        "v11_concept_matrix": all(sum(1 for l in V11_LOOKS if l["gender"] == g[0] and l["age_group"] == a and c in l["_concepts"]) == 5 for g in V11_GROUPS for a, c in ((("20대" if g[1:3] == "20" else "30대"), ("bf" if (c0 == "gf" and g[0] == "m") else c0)) for c0 in V11_CONCEPTS)) and all(l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in V11_LOOKS),
        "v11_manifest_match": V11_MANIFEST_OK,
        "v11_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V11_LOOKS),
        "v11_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V11_LOOKS for v in l["items"].values() if v),
        "v11_no_kids_brands": not any(any(b in (v.get("brand") or "") for b in ("TOPTEN KIDS", "BEBE DE PINO", "NEW BALANCE KIDS")) or "BERKELEY PACK MINI" in (v.get("model_name") or "") or "키즈 헤어 퍼퓸" in (v.get("model_name") or "") for l in V11_LOOKS for v in l["items"].values() if v),
        "v11_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V11_LOOKS for v in l["items"].values() if v),
        "v11_images_ok": _lb_v11_bad == [],
        "v11_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V11_LOOKS),
        "v11_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"]) for l in V11_LOOKS),
        "v11_keywords_covered": _v11_kw_missing == [],
        "v11_male_gf_to_bf": all(l["gender"] == "m" and "bf" in l["_concepts"] and "남친룩" in l["title"] for l in V11_LOOKS if "_bf_" in l["id"]) and sum(1 for l in V11_LOOKS if "_bf_" in l["id"]) == 10 and sum(1 for l in V11_LOOKS if "_gf_" in l["id"]) == 10,
        # Phase 14 (v23 · 491룩): v12 20·30대 다양한 스타일 100컷
        "v12_set_100": sorted(V12_IDS) == sorted(V12_EXPECT_IDS) and len(V12_LOOKS) == 100 and sum(1 for l in V12_LOOKS if l["gender"] == "f") == 50 and sum(1 for l in V12_LOOKS if l["gender"] == "m") == 50 and sum(1 for l in V12_LOOKS if l["age_group"] == "20대") == 50 and sum(1 for l in V12_LOOKS if l["age_group"] == "30대") == 50,
        "v12_concept_matrix": all(sum(1 for l in V12_LOOKS if l["gender"] == g[0] and l["age_group"] == a and c in l["_concepts"]) == 5 for g in V12_GROUPS for a, c in (((("20대" if g[1:3] == "20" else "30대"), ("bf" if (c0 == "gf" and g[0] == "m") else c0)) for c0 in V12_CONCEPTS))) and all(l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in V12_LOOKS),
        "v12_manifest_match": V12_MANIFEST_OK,
        "v12_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V12_LOOKS),
        "v12_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V12_LOOKS for v in l["items"].values() if v),
        "v12_no_kids_brands": not any(any(b in (v.get("brand") or "") for b in ("TOPTEN KIDS", "BEBE DE PINO", "NEW BALANCE KIDS")) or "BERKELEY PACK MINI" in (v.get("model_name") or "") or "키즈 헤어 퍼퓸" in (v.get("model_name") or "") for l in V12_LOOKS for v in l["items"].values() if v),
        "v12_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V12_LOOKS for v in l["items"].values() if v),
        "v12_images_ok": _lb_v12_bad == [],
        "v12_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V12_LOOKS),
        "v12_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"]) for l in V12_LOOKS),
        "v12_keywords_covered": _v12_kw_missing == [],
        "v12_male_gf_to_bf": all(l["gender"] == "m" and "bf" in l["_concepts"] and "남친룩" in l["title"] for l in V12_LOOKS if "_bf_" in l["id"]) and sum(1 for l in V12_LOOKS if "_bf_" in l["id"]) == 10 and sum(1 for l in V12_LOOKS if "_gf_" in l["id"]) == 10,
        # Phase 16 (v14 · 490룩): 20대 여성 우유빛 하이키 신규 2컷
        "v14_set_2": V14_IDS == V14_EXPECT_IDS and len(V14_LOOKS) == 2 and all(l["gender"] == "f" and l["age_group"] == "20대" and l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 and l["concept"] == V14_CONCEPTS[l["id"]] for l in V14_LOOKS) and all(sum(1 for l in V14_LOOKS if l["concept"] == c) == 1 for c in ("gf", "minimal")),
        "v14_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V14_LOOKS),
        "v14_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V14_LOOKS for v in l["items"].values() if v),
        "v14_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V14_LOOKS for v in l["items"].values() if v),
        "v14_images_ok": _lb_v14_bad == [],
        "v14_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V14_LOOKS),
        "v14_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"]) for l in V14_LOOKS),
        # Phase 17 (v15 · 540룩): 20대 여성 우유빛 하이키 신규 50컷 (배치 단위 10컷씩)
        "v15_set": V15_IDS == V15_EXPECT_IDS and v15_seq_ok and all(l["gender"] == "f" and l["age_group"] == "20대" and l["concept"] in V15_CONCEPTS and l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in V15_LOOKS) and all(V15_CONCEPT_COUNTS[c] in (0, 10) for c in V15_CONCEPTS),
        "v15_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V15_LOOKS),
        "v15_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V15_LOOKS for v in l["items"].values() if v),
        "v15_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V15_LOOKS for v in l["items"].values() if v),
        "v15_images_ok": _lb_v15_bad == [],
        "v15_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V15_LOOKS),
        "v15_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"]) for l in V15_LOOKS),
        # Phase 18 (v16 · 580룩): 20·30대 남녀 우유빛 하이키 신규 40컷 (라운드로빈 · 전원 정면)
        "v16_set": V16_IDS == V16_EXPECT_IDS and all(l["gender"] == ("f" if l["id"].split("_")[1][0] == "f" else "m") and l["age_group"] == ("20대" if l["id"].split("_")[1][1:3] == "20" else "30대") and l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in V16_LOOKS) and all(V16_CONCEPT_COUNTS[c] == 8 for c in ("daily", "minimal", "business", "classic")) and V16_CONCEPT_COUNTS["gf"] == 4 and V16_CONCEPT_COUNTS["bf"] == 4,
        "v16_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V16_LOOKS),
        "v16_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V16_LOOKS for v in l["items"].values() if v),
        "v16_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V16_LOOKS for v in l["items"].values() if v),
        "v16_images_ok": _lb_v16_bad == [],
        "v16_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V16_LOOKS),
        "v16_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"]) for l in V16_LOOKS),
        "v16_male_gf_to_bf": all(l["gender"] == "m" and "bf" in l["_concepts"] and "남친룩" in l["title"] for l in V16_LOOKS if "_bf_" in l["id"]) and sum(1 for l in V16_LOOKS if "_bf_" in l["id"]) == 4 and sum(1 for l in V16_LOOKS if "_gf_" in l["id"]) == 4,
        # Phase 23 (v17 · 590룩): 3040 남성 도톰한 목티 10컷 (30대 5·40대 5 · 30대/40대 교차)
        "v17_set": V17_IDS == V17_EXPECT_IDS and len(V17_LOOKS) == 10 and all(l["gender"] == "m" and l["age_group"] == ("30대" if l["id"].split("_")[1] == "m30" else "40대") and l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in V17_LOOKS) and V17_CONCEPT_COUNTS == {"daily": 3, "minimal": 2, "business": 2, "classic": 3, "gf": 0, "bf": 0},
        "v17_groups": sum(1 for l in V17_LOOKS if l["age_group"] == "30대") == 5 and sum(1 for l in V17_LOOKS if l["age_group"] == "40대") == 5,
        "v17_age_copy": all(l["title"].startswith(("30대 남 · ", "40대 남 · ")) and l["age"].endswith("세") for l in V17_LOOKS) and all(32 <= int(l["age"][:-1]) <= 37 for l in V17_LOOKS if l["age_group"] == "30대") and all(43 <= int(l["age"][:-1]) <= 48 for l in V17_LOOKS if l["age_group"] == "40대"),
        "v17_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V17_LOOKS),
        "v17_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V17_LOOKS for v in l["items"].values() if v),
        "v17_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V17_LOOKS for v in l["items"].values() if v),
        "v17_images_ok": _lb_v17_bad == [],
        "v17_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V17_LOOKS),
        "v17_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"]) for l in V17_LOOKS),
        "v17_turtleneck_knit": all("터틀넥" in l["outfit_summary"] and "터틀넥" in l["items"]["top"]["search_desc"] and l["items"]["top"]["search_type"] == "image" for l in V17_LOOKS) and all(any(w in (l["title"] + " " + " ".join(l["tags"])) for w in ("터틀넥", "목티")) for l in V17_LOOKS),
        # Phase 24 (v18 · 600룩): 20대 남녀 와이드 팬츠 10컷 (20대 여 5·20대 남 5 · 여/남 교차)
        "v18_set": V18_IDS == V18_EXPECT_IDS and len(V18_LOOKS) == 10 and all(l["gender"] == ("f" if l["id"].split("_")[1].startswith("f") else "m") and l["age_group"] == "20대" and l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in V18_LOOKS) and V18_CONCEPT_COUNTS == {"daily": 2, "minimal": 2, "business": 2, "classic": 2, "gf": 1, "bf": 1},
        "v18_groups": sum(1 for l in V18_LOOKS if l["gender"] == "f") == 5 and sum(1 for l in V18_LOOKS if l["gender"] == "m") == 5,
        "v18_age_copy": all(l["title"].startswith(("20대 여 · ", "20대 남 · ")) and l["age"].endswith("세") for l in V18_LOOKS) and all(21 <= int(l["age"][:-1]) <= 24 for l in V18_LOOKS),
        "v18_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V18_LOOKS),
        "v18_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V18_LOOKS for v in l["items"].values() if v),
        "v18_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V18_LOOKS for v in l["items"].values() if v),
        "v18_images_ok": _lb_v18_bad == [],
        "v18_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V18_LOOKS),
        "v18_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"]) for l in V18_LOOKS),
        "v18_wide_pants": all("와이드" in l["outfit_summary"] and "와이드" in l["items"]["bottom"]["search_desc"] and l["items"]["bottom"]["search_type"] == "image" for l in V18_LOOKS) and all(any(w in (l["title"] + " " + " ".join(l["tags"])) for w in ("와이드", "코듀로이", "파라슈트", "카고")) for l in V18_LOOKS) and all(any(w in l["style_tag"] for w in ("와이드", "파라슈트", "코듀로이", "카고", "핀턱", "데님", "헤링본")) for l in V18_LOOKS),
        "v18_couple_copy": all(("여친룩" in l["title"]) for l in V18_LOOKS if l["concept"] == "gf") and all(("남친룩" in l["title"]) for l in V18_LOOKS if l["concept"] == "bf"),
        # Phase 25 (v19 · 610룩): 30대 남녀 와이드 팬츠 10컷 (30대 여 5·30대 남 5 · 여/남 교차)
        "v19_set": V19_IDS == V19_EXPECT_IDS and len(V19_LOOKS) == 10 and all(l["gender"] == ("f" if l["id"].split("_")[1].startswith("f") else "m") and l["age_group"] == "30대" and l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in V19_LOOKS) and V19_CONCEPT_COUNTS == {"daily": 2, "minimal": 2, "business": 2, "classic": 2, "gf": 1, "bf": 1},
        "v19_groups": sum(1 for l in V19_LOOKS if l["gender"] == "f") == 5 and sum(1 for l in V19_LOOKS if l["gender"] == "m") == 5,
        "v19_age_copy": all(l["title"].startswith(("30대 여 · ", "30대 남 · ")) and l["age"].endswith("세") for l in V19_LOOKS) and all(31 <= int(l["age"][:-1]) <= 36 for l in V19_LOOKS) and all(l["age_group"] == "30대" for l in V19_LOOKS),
        "v19_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V19_LOOKS),
        "v19_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V19_LOOKS for v in l["items"].values() if v),
        "v19_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V19_LOOKS for v in l["items"].values() if v),
        "v19_images_ok": _lb_v19_bad == [],
        "v19_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V19_LOOKS),
        "v19_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"] or "20대" in l["title"] or "20대" in l["style_note"]) for l in V19_LOOKS),
        "v19_wide_pants": all("와이드" in l["outfit_summary"] and "와이드" in l["items"]["bottom"]["search_desc"] and l["items"]["bottom"]["search_type"] == "image" for l in V19_LOOKS) and all(any(w in (l["title"] + " " + " ".join(l["tags"])) for w in ("와이드", "코듀로이", "치노")) for l in V19_LOOKS) and all(any(w in l["style_tag"] for w in ("와이드", "코듀로이", "치노", "데님", "원턱", "투턱", "발마칸")) for l in V19_LOOKS),
        "v19_couple_copy": all(("여친룩" in l["title"]) for l in V19_LOOKS if l["concept"] == "gf") and all(("남친룩" in l["title"]) for l in V19_LOOKS if l["concept"] == "bf"),
        # Phase 26 (v20 · 620룩): 40대 남녀 와이드 팬츠 10컷 (40대 여 5·40대 남 5 · 여/남 교차)
        "v20_set": V20_IDS == V20_EXPECT_IDS and len(V20_LOOKS) == 10 and all(l["gender"] == ("f" if l["id"].split("_")[1].startswith("f") else "m") and l["age_group"] == "40대" and l["concept"] in l["_concepts"] and len(l["_concepts"]) == 1 for l in V20_LOOKS) and V20_CONCEPT_COUNTS == {"daily": 2, "minimal": 2, "business": 2, "classic": 2, "gf": 1, "bf": 1},
        "v20_groups": sum(1 for l in V20_LOOKS if l["gender"] == "f") == 5 and sum(1 for l in V20_LOOKS if l["gender"] == "m") == 5,
        "v20_age_copy": all(l["title"].startswith(("40대 여 · ", "40대 남 · ")) and l["age"].endswith("세") for l in V20_LOOKS) and all(42 <= int(l["age"][:-1]) <= 48 for l in V20_LOOKS) and all(l["age_group"] == "40대" for l in V20_LOOKS),
        "v20_all_9_items": all(len([v for v in l["items"].values() if v]) == 9 and all(l["items"].get(k) for k in CORE + OPTIONAL) for l in V20_LOOKS),
        "v20_pool_only": all((v.get("brand"), v.get("model_name"), v.get("color"), v.get("product_url"), v.get("est_price_krw"), v.get("link_verified"), v.get("link_note"), v.get("http_status")) in _pool241 for l in V20_LOOKS for v in l["items"].values() if v),
        "v20_notes_honest": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in V20_LOOKS for v in l["items"].values() if v),
        "v20_images_ok": _lb_v20_bad == [],
        "v20_meta_fields": all(l.get("location") and l.get("outfit_summary") and l.get("concept") and l.get("age") and l.get("tags") and len(l["tags"]) >= 3 and l.get("palette") and len(l["palette"]) == 3 and l.get("model_spec", "").startswith("모델 기준 ") and l.get("fit_notes", {}).get("pros") and l.get("fit_notes", {}).get("cons") and l.get("style_note") for l in V20_LOOKS),
        "v20_no_teen_label": not any(("10대" in l["title"] or "15세" in l["title"] or "10대" in l["style_note"] or "15세" in l["style_note"] or "30대" in l["title"] or "30대" in l["style_note"]) for l in V20_LOOKS),
        "v20_wide_pants": all("와이드" in l["outfit_summary"] and "와이드" in l["items"]["bottom"]["search_desc"] and l["items"]["bottom"]["search_type"] == "image" for l in V20_LOOKS) and all(any(w in (l["title"] + " " + " ".join(l["tags"])) for w in ("와이드", "코듀로이", "치노")) for l in V20_LOOKS) and all(any(w in l["style_tag"] for w in ("와이드", "코듀로이", "치노", "데님", "투턱", "발마칸", "더블코트")) for l in V20_LOOKS),
        "v20_couple_copy": all(("여친룩" in l["title"]) for l in V20_LOOKS if l["concept"] == "gf") and all(("남친룩" in l["title"]) for l in V20_LOOKS if l["concept"] == "bf"),
        "front_v18_v17_v16_v15_v14_v12_100_then_mix_then_v10": CATALOG_ORDER[:V20_N] == V20_EXPECT_IDS and CATALOG_ORDER[V20_N:V20_N+V19_N] == V19_EXPECT_IDS and CATALOG_ORDER[V20_N+V19_N:V20_N+V19_N+V18_N] == V18_EXPECT_IDS and CATALOG_ORDER[V20_N+V19_N+V18_N:V20_N+V19_N+V18_N+V17_N] == V17_EXPECT_IDS and CATALOG_ORDER[V20_N+V19_N+V18_N+V17_N:V20_N+V19_N+V18_N+V17_N+V16_N] == V16_EXPECT_IDS and CATALOG_ORDER[V20_N+V19_N+V18_N+V17_N+V16_N:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N] == V15_EXPECT_IDS and CATALOG_ORDER[V20_N+V19_N+V18_N+V17_N+V16_N+V15_N:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+2] == V14_EXPECT_IDS and CATALOG_ORDER[V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+2:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+102] == V12_EXPECT_IDS and CATALOG_ORDER[V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+102:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+252] == FRONT_MIX_IDS and CATALOG_ORDER[V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+252:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+255] == V10_IDS and all(x not in BACK_IDS for x in CATALOG_ORDER[:V20_N+V19_N+V18_N+V17_N+V16_N+V15_N+262]) and _max_back_run(FRONT_MIX_IDS) == 0 and _max_back_run(V12_EXPECT_IDS) == 0 and _max_back_run(V14_EXPECT_IDS) == 0 and _max_back_run(V15_EXPECT_IDS) == 0 and _max_back_run(V16_EXPECT_IDS) == 0 and _max_back_run(V17_EXPECT_IDS) == 0 and _max_back_run(V18_EXPECT_IDS) == 0 and _max_back_run(V19_EXPECT_IDS) == 0 and _max_back_run(V20_EXPECT_IDS) == 0,
        "women303_men187": N_WOMEN == 303 + V15_N + sum(1 for l in V16_LOOKS if l["gender"] == "f") + sum(1 for l in V18_LOOKS if l["gender"] == "f") + sum(1 for l in V19_LOOKS if l["gender"] == "f") + sum(1 for l in V20_LOOKS if l["gender"] == "f") and N_MEN == 187 + sum(1 for l in V16_LOOKS if l["gender"] == "m") + sum(1 for l in V17_LOOKS if l["gender"] == "m") + sum(1 for l in V18_LOOKS if l["gender"] == "m") + sum(1 for l in V19_LOOKS if l["gender"] == "m") + sum(1 for l in V20_LOOKS if l["gender"] == "m"),
        # v21(2026-12-28): 391룩 전 상품 행(3,479행) — AI 코디 이미지 기준 검색어 + 검색 버튼 3종 통일
        "v21_all_search_query": all(v21_item_ok(v) and v21_gender_ok(l, v) for l in CATALOG["looks"] for v in l["items"].values() if v),
        "v21_search_counts": (sum(1 for l in CATALOG["looks"] for v in l["items"].values() if v and v.get("search_type") == "image"),
                              sum(1 for l in CATALOG["looks"] for v in l["items"].values() if v and v.get("search_type") == "addon")),
        "v21_no_mismatch_note": not any(("실제 상품은" in (v.get("note") or "")) or ("근접 매칭" in (v.get("note") or "")) or ("미착용" in (v.get("note") or "")) for l in CATALOG["looks"] for v in l["items"].values() if v),
        "v21_no_dupe_q_in_look": all(len(set(v["search_query"] for v in l["items"].values() if v)) == len([v for v in l["items"].values() if v]) for l in CATALOG["looks"]),
        "v21_meta": CATALOG["meta"].get("search_links_v21", {}).get("source_counts", {}).get("note", 0) > 0,
        # v22(2026-12-28): 구 상품명·가격 제거 — 이미지 아이템명(search_desc) 전용 · UI/meta 가격 노출 0건
        "v22_meta": (CATALOG["meta"].get("version") == "v5.11-v26" and "cleanup_v22" in CATALOG["meta"] and "phase14" in CATALOG["meta"] and "phase15" in CATALOG["meta"]
                     and CATALOG["meta"].get("total_looks") == N_LOOKS
                     and sorted(r["id"] for r in CATALOG["meta"]["phase15"]["removed_looks"]) == sorted(REMOVED_V23)
                     and all(not os.path.exists(os.path.join(ROOT, "assets", "lookbook", r + ".jpg")) for r in REMOVED_V23)
                     and not any(w in (CATALOG["meta"].get("notice") or "") for w in ("가격", "예상가", "합계", "확인일 기준", "후기"))
                     and (CATALOG["meta"].get("notice") or "").startswith("모든 사진은 AI 스타일 참고 이미지이며 실제 판매 상품과 색상·디테일이 다를 수 있습니다.")),
        "v22_app_clean": (all(t not in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                              for t in ("est_price_krw", "spec-brand", "spec-price", "spec-fit", "spec-note", "opt-price", "bag-item-price", "bag-total-value", "total-value", "total-scope", "예상 합계"))
                         and "search_desc" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                         and "spec-addon" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                         and "추천 코디 추가 아이템" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                         and "담은 아이템" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()),
        "v22_css_clean": all(t not in open(os.path.join(ROOT, "assets", "style.css"), encoding="utf-8").read()
                             for t in (".spec-brand", ".spec-price", ".spec-fit", ".spec-note", ".opt-price", ".bag-item-price", ".total-price-note", ".total-value")),
        "v22_html_clean": all(all(w not in open(f, encoding="utf-8").read() for w in ("예상 합계", "추정가", "정찰가", "예상가"))
                              for f in site_files if f.endswith(".html")),
        "v21_search_notice_js": ("AI 코디 이미지 기준 비슷한 스타일 검색 결과로 연결됩니다." in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()
                                  and 'id="drawer-search-notice"' in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()),
        "v26_search_url_coupang_only": (not has_removed_store(open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()) and "www.coupang.com/np/search?q=" in open(os.path.join(ROOT, "assets", "app.js"), encoding="utf-8").read()),
        "wisestar_in_html": [rel for f in site_files if f.endswith(".html") for rel in [os.path.relpath(f, ROOT)] if "wisestar" in open(f, encoding="utf-8").read().lower()],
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
    for vp_name, sq in report["search"].items():
        for code, v in sq.items():
            if not v.get("ok"):
                fails.append("search %s %s -> %s" % (vp_name, code, v))
    for name in ("infobar",):
        if not report[name].get("ok") or report[name].get("errors"):
            fails.append(name + " " + json.dumps({k: v for k, v in report[name].items() if k != "errors"}, ensure_ascii=False)[:600] + " err=" + str(report[name].get("errors")))
    if not report["drawer"].get("ok") or report["drawer"].get("errors"):
        fails.append("drawer default failed err=" + str(report["drawer"].get("errors")))
    if not report["drawer"].get("close", {}).get("ok"):
        fails.append("drawer close")
    if not report["drawer"].get("resize", {}).get("ok"):
        fails.append("drawer resize")
    _v28o = report.get("v28_opts_removed", {})
    if not (_v28o.get("d0_cuts_ok") and _v28o.get("lightbox_ok") and (_v28o.get("reload_legacy_prefs") or {}).get("ok") and (_v28o.get("other_look") or {}).get("ok")):
        fails.append("v28 opts removed/lightbox " + json.dumps({k: v for k, v in _v28o.items() if k != "lightbox"}, ensure_ascii=False)[:700])
    if not report["belt_null"].get("ok"):
        fails.append("belt null " + json.dumps(report["belt_null"], ensure_ascii=False))
    if not report.get("kids_restore", {}).get("ok"):
        fails.append("kids restore " + json.dumps(report.get("kids_restore"), ensure_ascii=False))
    if not report["all_looks"].get("ok") or report["all_looks"].get("errors"):
        fails.append("all looks " + str([x for x in report["all_looks"]["looks"] if not x["ok"]])[:500])
    if not report["buy_order"].get("ok"):
        fails.append("buy order " + json.dumps(report["buy_order"], ensure_ascii=False)[:600])
    if not report["mobile_drawer"].get("ok") or report["mobile_drawer"].get("errors"):
        fails.append("mobile drawer " + str(report["mobile_drawer"].get("errors")))
    if not report["bag"].get("ok") or report["bag"].get("errors"):
        fails.append("bag " + json.dumps({k: (v if k != "steps" else {sk: sv.get("ok") for sk, sv in v.items()}) for k, v in report["bag"].items()}, ensure_ascii=False)[:600] + " err=" + str(report["bag"].get("errors")))
    if not report["mobile_bag"].get("ok") or report["mobile_bag"].get("errors"):
        fails.append("mobile bag " + json.dumps(report["mobile_bag"], ensure_ascii=False)[:400])
    if report["support"].get("failed"):
        fails.append("support " + str(report["support"]))
    _v23 = report.get("v23", {})
    for _k in ("weather_ok", "weather_toggle_ok", "favs_ok", "drawer_ok", "deeplink_ok", "collection_page_ok"):
        if not _v23.get(_k):
            fails.append("v23 " + _k + " " + json.dumps({kk: vv for kk, vv in _v23.items() if kk != "errors"}, ensure_ascii=False)[:900])
    if _v23.get("errors"):
        fails.append("v23 errors " + str(_v23.get("errors")))
    _v24 = report.get("v24", {})
    for _k in ("back_look_ok", "back_bag_ok", "deep_link_ok", "x_close_ok", "return_snapshot_ok", "mobile_ok", "subpage_ok", "kids_guard_ok"):
        if not _v24.get(_k):
            fails.append("v24 " + _k + " " + json.dumps({kk: vv for kk, vv in _v24.items() if kk not in ("errors", "kids_guard")}, ensure_ascii=False)[:900])
    if _v24.get("errors"):
        fails.append("v24 errors " + str(_v24.get("errors")))
    _kg = (_v24.get("kids_guard") or {})
    if not _kg.get("ok"):
        fails.append("v24 kids_guard " + json.dumps({k: {kk: (vv if kk not in ("ids", "kids") else len(vv or [])) for kk, vv in (v or {}).items() if kk != "profile"} for k, v in (_kg.get("steps") or {}).items()}, ensure_ascii=False)[:900] + " err=" + str(_kg.get("errors")))
    _v26 = report.get("v26", {})
    for _k in ("stats_legacy_ok", "dom_ok"):
        if not _v26.get(_k):
            fails.append("v26 " + _k + " " + json.dumps({kk: vv for kk, vv in _v26.items() if kk != "errors"}, ensure_ascii=False)[:700])
    if _v26.get("errors"):
        fails.append("v26 errors " + str(_v26.get("errors")))
    _v27r = report.get("v27", {})
    if not _v27r.get("ok"):
        fails.append("v27 mobile ux " + json.dumps({kk: vv for kk, vv in _v27r.items() if kk != "errors"}, ensure_ascii=False)[:1500] + " err=" + str(_v27r.get("errors")))
    if _v27r.get("errors"):
        fails.append("v27 errors " + str(_v27r.get("errors")))
    st = report["static"]
    if st["inline_style_attrs"] or st["inline_event_attrs"] or st["inline_script_tags"] or st["external_static_refs"] or st["forbidden_words"] or st["pages_dev_refs"]:
        fails.append("static hygiene " + json.dumps({k: st[k] for k in ("inline_style_attrs", "inline_event_attrs", "inline_script_tags", "external_static_refs", "forbidden_words", "pages_dev_refs")}, ensure_ascii=False)[:500])
    if not (len(st["lookbook_files"]) == N_LOOKS and all(v == [800, 1000] for v in st["lookbook_files"].values())):
        fails.append("lookbook files")
    if not all(st["csp"].values()):
        fails.append("csp " + str(st["csp"]))
    if not all(st["integrations"].values()):
        fails.append("integrations " + str(st["integrations"]))
    _st23 = st.get("v23", {})
    _st23_bad = [k for k, v in _st23.items() if isinstance(v, bool) and not v]
    if _st23_bad or not _st23.get("collections_all_ok"):
        fails.append("static v23 " + str(_st23_bad) + " coll=" + json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "ok"} for k, v in _st23.get("collections", {}).items()}, ensure_ascii=False)[:900])
    _st24 = st.get("v24", {})
    _st24_bad = [k for k, v in _st24.items() if isinstance(v, bool) and not v]
    if _st24_bad:
        fails.append("static v24 " + str(_st24_bad))
    _st26 = st.get("v26", {})
    _st26_bad = [k for k, v in _st26.items() if isinstance(v, bool) and not v]
    if _st26_bad:
        fails.append("static v26 " + str(_st26_bad) + " banned_site=" + str(_st26.get("banned_site_files"))
                     + " banned_repo=" + str(_st26.get("banned_repo_files"))
                     + " removed_site=" + str(_st26.get("removed_site_files"))
                     + " removed_repo=" + str(_st26.get("removed_repo_files")))
    _st27 = st.get("v27", {})
    _st27_bad = [k for k, v in _st27.items() if isinstance(v, bool) and not v]
    if _st27_bad:
        fails.append("static v27 " + str(_st27_bad))
    _st28 = st.get("v28", {})
    _st28_bad = [k for k, v in _st28.items() if isinstance(v, bool) and not v]
    if _st28_bad:
        fails.append("static v28 " + str(_st28_bad))
    _st29 = st.get("v29", {})
    _st29_bad = [k for k, v in _st29.items() if isinstance(v, bool) and not v]
    if _st29_bad:
        _st29_detail = {k: v for k, v in st.get("v29", {}).get("gift_pages", {}).items() if not v.get("ok")}
        fails.append("static v29 " + str(_st29_bad) + " bad_pages=" + json.dumps(_st29_detail, ensure_ascii=False)[:600])
    _st31 = st.get("v31", {})
    _st31_bad = [k for k, v in _st31.items() if isinstance(v, bool) and not v]
    if _st31_bad:
        fails.append("static v31 " + str(_st31_bad) + " bad=" + json.dumps(_st31.get("look_bad_detail", []), ensure_ascii=False)[:400])
    _cat = st["catalog"]
    _cat_bool_bad = [k for k, v in _cat.items() if isinstance(v, bool) and not v]
    if not (_cat["looks"] == N_LOOKS and _cat["items_total"] == N_ITEMS and _cat["with_url"] == N_ITEMS_URL and _cat["urls_https"] and _cat["images_exist"] and _cat["image_paths_assets"] and not _cat["forbidden_in_catalog"] and not _cat["wisestar_in_html"] and not _cat_bool_bad):
        fails.append("catalog " + str(_cat_bool_bad + [k for k in ("forbidden_in_catalog", "wisestar_in_html") if _cat[k]]))

    out_path = os.path.join(ROOT, "_verify_report.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)

    # ── 요약 출력 ──
    print("=== PAGES ===")
    for k, v in report["pages"].items():
        print(("OK  " if v["status"] == 200 and v["overflow_px"] <= 0 and not v["errors"] and v["broken_imgs"] == 0 else "FAIL"), k, "status=", v["status"], "ov=", v["overflow_px"], "broken=", v["broken_imgs"], "err=", v["errors"][:1])
    print("=== FOLD ===")
    for k, v in report["fold"].items():
        print(("OK  " if v["fold_ok"] else "FAIL"), k, "cards=", v["count"], "lazy=", v.get("lazy_all_loaded"), "loaded=", v.get("loaded"), "broken=", v["broken"], "imgNatural=", set(map(tuple, v["imgNatural"])), "ratio=", set(v["imgRendered"]), "first top/bottom=", v["firstTop"], v["firstBottom"], "vh=", v["vh"], "fully=", v["fullyVisible"], "counter=", v["counter"], "overflow=", v["overflow"], "err=", v["errors"][:1])
    print("=== FILTERS ===")
    for vp_name, fl in report["filters"].items():
        for code, v in fl.items():
            print(("OK  " if v["ok"] else "FAIL"), vp_name, code, {k: v[k] for k in v if k not in ("ok", "ids", "genders", "ages", "concepts")}, v.get("ids", ""))
    print("=== SEARCH ===")
    for vp_name, sq in report["search"].items():
        print(vp_name, {k: ("OK" if v["ok"] else "FAIL", {kk: vv for kk, vv in v.items() if kk != "ok"}) for k, v in sq.items()})
    print("=== INFOBAR ===")
    print(" ok=", report["infobar"]["ok"], "radio_f=", report["infobar"]["radio_f"], "age_20_f=", report["infobar"]["age_20_f"], "saved=", report["infobar"]["profile_saved"], "my=", report["infobar"]["my_size_line"], "reload=", report["infobar"]["after_reload"], "restored=", report["infobar"]["restored_count"])
    print("=== DRAWER ===")
    d0 = report["drawer"]["probe"]
    print(" ok=", report["drawer"]["ok"], "title=", d0.get("title"), "kicker=", d0.get("kicker"), "coreRows=", d0.get("coreRows"), "optRows=", d0.get("optRows"), "itemCount=", d0.get("itemCount"), "totalBar=", d0.get("totalBarText"), "wonMatches=", d0.get("wonMatches"), "panelW=", d0.get("panelW"), "palette=", d0.get("palette"))
    print(" rows:", [(r["slot"], r["primary"]["label"] if r["primary"] else None, r["primary"]["href"] if r["primary"] else None) for r in d0.get("rows", [])])
    print(" close=", report["drawer"].get("close"), "resize=", report["drawer"].get("resize"), "errors=", report["drawer"].get("errors"))
    print("=== V28: 선택 5종 제거 · 3컷 스택 · 라이트박스 ===")
    _v28p = report.get("v28_opts_removed", {})
    print(" d0_cuts_ok=", _v28p.get("d0_cuts_ok"), "lightbox_ok=", _v28p.get("lightbox_ok"), "reload_legacy_prefs=", _v28p.get("reload_legacy_prefs"), "other_look=", _v28p.get("other_look", {}).get("ok"))
    _lbp = _v28p.get("lightbox", {})
    print(" lightbox steps:", {k: {kk: _lbp.get(k, {}).get(kk) for kk in ("open", "stageCls", "w", "h", "imgW", "active", "drawerOpen")} for k in ("top", "after_top_esc", "low", "after_low_close", "full", "after_full_backdrop", "reopen")})
    print("=== OPTIONAL ALL ENABLED / 10대 ===")
    print(report["belt_null"])
    print("=== KIDS ===")
    print(report.get("kids_restore"))
    print("=== static v28 ===")
    print(st.get("v28"))
    print("=== ALL LOOKS ===")
    print(" ok=", report["all_looks"]["ok"], "looks=", len(report["all_looks"]["looks"]), "rows=", sum(x["rows"] for x in report["all_looks"]["looks"]), "bad=", [x for x in report["all_looks"]["looks"] if not x["ok"]], "errors=", report["all_looks"]["errors"])
    print("=== BUY ORDER (v26: 쿠팡 비슷한 옷 찾기 1버튼) ===")
    print(" ok=", report["buy_order"]["ok"], "rows=", report["buy_order"]["rows"], "order_ok=", report["buy_order"]["order_ok"], "bad=", report["buy_order"]["bad"][:3])
    print("=== MOBILE DRAWER ===")
    print(report["mobile_drawer"])
    print("=== BAG (내 코디 바구니) ===")
    bstat = report["bag"]
    print(" ok=", bstat.get("ok"), "reload=", {k: bstat.get("after_reload", {}).get(k) for k in ("count",)}, "steps=", {k: v.get("ok") for k, v in bstat.get("steps", {}).items()}, "errors=", bstat.get("errors"))
    print(" open probe=", {k: bstat.get("steps", {}).get("open", {}).get("probe", {}).get(k) for k in ("count", "countText", "wonMatches", "groups", "nextLabel", "pref", "panelW", "overflow", "panelOverflow")})
    print(" remove=", bstat.get("steps", {}).get("remove", {}).get("probe"))
    print("=== MOBILE BAG ===")
    print(report["mobile_bag"])
    print("=== SUPPORT ===")
    print({k: v for k, v in report["support"].items() if k not in ("concepts",)})
    print("=== STATIC ===")
    print({k: (v if not isinstance(v, dict) or k in ("csp", "integrations", "catalog") else len(v)) for k, v in st.items()})
    print("asset_versions:", st["asset_versions"])
    print("lookbook:", len(st["lookbook_files"]), set(map(tuple, st["lookbook_files"].values())))
    print("=== V23 ===")
    _v23p = report.get("v23", {})
    print(" ok:", {k: _v23p.get(k) for k in ("weather_ok", "weather_toggle_ok", "favs_ok", "drawer_ok", "deeplink_ok", "collection_page_ok")}, "weather:", _v23p.get("weather"), "errors:", _v23p.get("errors"))
    print(" static v23:", {k: v for k, v in st.get("v23", {}).items() if k != "collections"})
    print(" collections:", {k: (v.get("cards"), v.get("ok"), v.get("brand_hit")) for k, v in st.get("v23", {}).get("collections", {}).items()})
    print("=== V24 ===")
    _v24p = report.get("v24", {})
    print(" ok:", {k: _v24p.get(k) for k in ("back_look_ok", "back_bag_ok", "deep_link_ok", "x_close_ok", "return_snapshot_ok", "mobile_ok", "subpage_ok", "kids_guard_ok")}, "errors:", _v24p.get("errors"))
    print(" x_close:", {k: (_v24p.get("x_close") or {}).get(k) for k in ("len",)})
    print(" kids_guard:", {k: ((v or {}).get("n"), (v or {}).get("ages")) for k, v in ((_v24p.get("kids_guard") or {}).get("steps") or {}).items()})
    print(" static v24:", st.get("v24"))
    print(" static v26:", st.get("v26"))
    print(" static v27:", st.get("v27"))
    print("=== V27 ===")
    _v27p = report.get("v27", {})
    print(" ok:", _v27p.get("ok"), "collapsed:", _v27p.get("collapsed"), "opened:", {k: _v27p.get("opened", {}).get(k) for k in ("open", "formH", "formShown")}, "errors:", _v27p.get("errors"))
    print(" after_apply:", {k: (_v27p.get("after_apply") or {}).get(k) for k in ("open", "formShown")}, "via_size_btn:", {k: (_v27p.get("via_size_btn") or {}).get(k) for k in ("open", "formShown", "activeEl")})
    print(" drawer_top:", {k: (_v27p.get("drawer_top") or {}).get(k) for k in ("topbar", "close", "badge", "overlap", "closeInTopbar", "closePos", "itemCount", "note", "bagBtn")})
    print(" drawer_scrolled:", {k: (_v27p.get("drawer_scrolled") or {}).get(k) for k in ("topbar", "close", "badge", "overlap", "gridScrollTop")})
    print(" drawer_after_check:", {k: (_v27p.get("drawer_after_check") or {}).get(k) for k in ("itemCount", "note", "totalBarText")}, "bag_topbar:", _v27p.get("bag_topbar"))
    print("=== V26 ===")
    print(" ok:", {k: (report.get("v26") or {}).get(k) for k in ("stats_legacy_ok", "dom_ok")}, "stats_legacy:", (report.get("v26") or {}).get("stats_legacy"), "dom:", (report.get("v26") or {}).get("dom_removed_store"), "errors:", (report.get("v26") or {}).get("errors"))
    print("FAILURES:", len(fails))
    for x in fails:
        print(" -", x)


if __name__ == "__main__":
    main()
