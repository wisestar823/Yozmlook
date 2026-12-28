"""요즘룩 v21 (비슷한 스타일 검색 · 쿠팡 기본) 카탈로그 빌더 (2026-12-28)

목적
----
단품 오매칭 직접 링크(product_url)를 UI에서 없애고, 391룩 전 상품 행(3,479행)이
"AI 코디 이미지에 실제로 보이는 아이템"의 컬러·소재·핏·품목을 한국어 검색어(search_query)로
쿠팡(파트너스 AF8094267)·무신사·29CM 검색으로 연결되도록 한다.

- 보존: 룩 이미지·title·연령·컨셉·필터·palette·tags·style_note·fit_notes·model_spec,
        상품의 brand·model_name·color·fit·est_price_krw·product_url·exact_search_query·
        http_status·link_verified·link_note 는 그대로 둔다.
- 변경: 각 item 에 search_query / search_desc / search_type('image'|'addon') 추가,
        note 를 "AI 이미지 기준 검색어: ..." 형태의 정직 문구로 교체.

원칙
----
1. 이미지에 보이는 아이템(image): 각 상품 note 의 "이미지는 X — ..." / "이미지와 같은 X — ..."
   / "이미지의 X — ..." 에서 이미지 속 아이템 묘사 X 를 뽑아 정리한다.
   (구 단품 오매칭 메모 "실제 상품은 ... · 근접 매칭(...)" 은 버린다.)
2. 이미지에 없는 추가 옵션(addon): note 가 "미노출/미착용"이거나 묘사가 없을 때,
   상품 자체(브랜드 제외)의 컬러·종류로 검색어를 만든다. (MANUAL_ADDON)
3. 예전 룩(노트 비어 있음)의 기본 4종은 같은 상품이 다른 룩에서 보이는 묘사(최빈값)를 쓰고,
   그마저 없거나 부정확하면 CORE_OVERRIDE 로 직접 지정한다.
4. 검색어 Q = "{성별} {묘사}" — 여성/남성 (키즈는 여아/남아).
"""
import collections
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
CAT = os.path.join(ROOT, "assets", "catalog_v3.json")

CORE = ["outer", "top", "bottom", "shoes"]

NOUN = {
    "outer": ["코트", "자켓", "재킷", "블레이저", "점퍼", "파카", "푸퍼", "퍼퍼", "패딩", "가디건", "카디건",
              "무스탕", "시어링", "트렌치", "블루종", "집업", "야상", "케이프", "베스트", "조끼",
              "발마칸", "봄버", "스타디움", "바람막이", "스웨트셔츠", "후드", "후디"],
    "top": ["니트", "스웨터", "가디건", "셔츠", "블라우스", "티", "맨투맨", "후드", "후디", "스웻",
            "터틀넥", "크루넥", "폴로", "원피스", "슬리브리스", "나시", "캐미솔", "탑", "톱", "셔링"],
    "bottom": ["스커트", "팬츠", "슬랙스", "데님", "치노", "조거", "레깅스", "타이즈", "반바지",
               "숏팬츠", "카고", "트레이닝", "청바지", "치마", "원피스", "드레스", "플리츠", "맥시", "미니", "미디"],
    "shoes": ["부츠", "로퍼", "더비", "슈즈", "스니커즈", "운동화", "펌프스", "힐", "메리제인", "샌들",
              "뮬", "옥스포드", "첼시", "워커", "플랫", "발레리나", "슬라이드", "클로그", "레인부츠",
              "어그", "로우탑", "슬립온", "타즈먼"],
    "accessory": ["귀걸이", "이어링", "목걸이", "팔찌", "브레이슬릿", "시계", "머플러", "스카프", "비니",
                  "모자", "헤어핀", "헤어밴드", "벨트", "반지", "안경", "장갑", "양말", "넥워머", "숄",
                  "머리끈", "코인", "워치", "베레모"],
    "sunglasses": ["안경", "선글라스", "썬글라스"],
    "bag": ["백", "가방", "토트", "숄더백", "크로스백", "백팩", "브리프", "메신저", "호보", "클러치",
            "파우치", "에코백", "바구니", "크로스바디"],
    "perfume": ["향수", "퍼퓸"],
    "belt": ["벨트"],
}

# ── 이미지에 없는 추가 옵션(미노출/미착용) — 상품 자체의 컬러·종류로 만든 검색 묘사 ──
MANUAL_ADDON = {
    # accessory
    ("accessory", "B20307 쉬폰폼 헤어핀 세트", "4COLOR"): "리본 헤어핀",
    ("accessory", "G-SHOCK DW-5600E-1VDR", "블랙"): "블랙 디지털 손목시계",
    ("accessory", "Chunky oval Earings", "로즈골드"): "골드 청키 오벌 이어링",
    ("accessory", "[기프트] The Octagon Rosegold", "로즈골드"): "로즈골드 메탈 손목시계",
    ("accessory", "Dual Hoops Earings", "실버/골드 선택"): "후프 이어링",
    ("accessory", "Multilink Necklace", "실버"): "실버 체인 목걸이",
    ("accessory", "캐시미어 100 데일리 머플러 - 6 COLOR", "라이트 그레이"): "라이트 그레이 캐시미어 머플러",
    ("accessory", "Multi coins Bracelet", "실버/골드"): "실버 코인 팔찌",
    ("accessory", "[기프트] The Oval Pearl Gold Taupe", "골드/토프"): "펄 이어링",
    ("accessory", "MTP-1374D-1A 남성 메탈밴드 손목시계", "실버"): "실버 메탈 손목시계",
    ("accessory", "PRX 40mm 쿼츠 T137.410.11.041.00", "블루 다이얼/스틸 브레이슬릿"): "블루 다이얼 메탈 시계",
    ("accessory", "BABY-G BGA-10-7A1DR", "화이트"): "화이트 키즈 손목시계",
    ("accessory", "The Boxy XS Gold Mesh", "골드 메쉬"): "골드 메탈 손목시계",
    ("accessory", "시그니처 체크 머플러 (37컬러)", "체크(37컬러)"): "체크 머플러",
    ("accessory", "르로끌 파워매틱 80 남성 가죽시계 T006.407.16.033.00", "화이트 다이얼/소가죽 스트랩"): "가죽 스트랩 손목시계",
    ("accessory", "5 Sports SRPD55K1", "블랙 다이얼/스틸 브레이슬릿"): "블랙 다이얼 메탈 시계",
    ("accessory", "5 Sports SRPE55K1 (SRPE55)", "블랙 다이얼/스틸 브레이슬릿"): "블랙 다이얼 메탈 시계",
    ("accessory", "웜 골지 비니 (3color)", "블랙"): "블랙 골지 비니",
    ("accessory", "100%울 체크 데일리 머플러 -2color", "2color(체크)"): "체크 울 머플러",
    ("accessory", "MTP-1303D-7A 남성시계 메탈밴드 아날로그시계", "실버"): "실버 메탈 손목시계",
    # bag
    ("bag", "Square Low Bag 스퀘어 로우백 / 블랙", "블랙"): "블랙 스퀘어백",
    ("bag", "슬롯 벨티드 스웨이드 호보 크로스백 [브라운]", "브라운"): "브라운 스웨이드 호보 크로스백",
    ("bag", "CACTUS HOBO BAG [Suede Mocha]", "스웨이드 모카"): "브라운 스웨이드 호보백",
    ("bag", "[레아] 레더 플랩 숄더백 M - 버건디 AABA75360D3", "버건디"): "버건디 레더 숄더백",
    ("bag", "Oblong bag 오블롱백 / 마론", "마론"): "마론 오블롱백",
    ("bag", "TOTE BROCLE [STAIN BROWN]", "스테인 브라운"): "브라운 레더 토트백",
    ("bag", "모니카 미니 바게트백 탄 AP15-2174-TN", "탄"): "탄 미니 바게트백",
    ("bag", "Post Bag 포스트백 / 크림", "크림"): "크림 숄더백",
    ("bag", "애슬래저크로스바디 Athleisure Black", "블랙"): "블랙 크로스백",
    ("bag", "Alpha Bravo 칼훈 브리프 서류가방 TU-150188-1041", "블랙"): "블랙 브리프 서류가방",
    ("bag", "Oblong bag 오블롱백 / 블랙", "블랙"): "블랙 오블롱백",
    ("bag", "소가죽 숄더 & 크로스백 Margalette_burgundy", "버건디"): "버건디 레더 숄더백",
    ("bag", "TONI MINI [BLACK]", "블랙"): "블랙 미니 숄더백",
    ("bag", "TOTE BROCLE [VEIN BLACK]", "블랙"): "블랙 레더 토트백",
    ("bag", "Padded Pak'r 패디드 파커 백팩 EK0006200081", "블랙"): "블랙 백팩",
    ("bag", "[키즈] 올오버헬로우리본하트크로스백_BP51AB352", "멀티/레드 계열"): "레드 키즈 크로스백",
    ("bag", "Tanker Shoulder Bag (L) 622-66686", "블랙"): "블랙 숄더백",
    ("bag", "TONI HOBO [BLACK]", "블랙"): "블랙 호보 숄더백",
    ("bag", "TOTE BROCLE [STONE BLACK]", "스톤 블랙"): "블랙 레더 토트백",
    ("bag", "K'S BERKELEY PACK MINI NM2DS11T", "LIGHT_BLUE(사진은 네이비)"): "라이트블루 키즈 백팩",
    # belt
    ("belt", "우먼즈 베이식 이탈리안 레더 벨트_23mm", "블랙"): "블랙 레더 벨트",
    ("belt", "우먼즈 서클 이탈리안 레더 벨트_22mm", "블랙"): "블랙 레더 벨트",
    ("belt", "베이식 이탈리안 레더 벨트_30mm", "블랙"): "블랙 레더 벨트",
    ("belt", "베이식 이탈리안 레더 벨트_30mm", "블랙/브라운 옵션"): "블랙 브라운 레더 벨트",
    ("belt", "오토매틱 플레이트 레더 벨트_30mm", "블랙"): "블랙 레더 벨트",
    # outer (레이어드용 추가 옵션 — 이미지 미착용)
    ("outer", "울 블렌드 미니멀 블루종 재킷 [네이비]", "네이비"): "네이비 울 블렌드 블루종 재킷",
    ("outer", "우먼즈 램스울 가디건 [오트밀]", "오트밀"): "오트밀 램스울 가디건",
    ("outer", "우먼즈 램스울 가디건 [네이비]", "네이비"): "네이비 램스울 가디건",
    ("outer", "울 블렌드 미니멀 블루종 재킷 [차콜 그레이]", "차콜 그레이"): "차콜 그레이 울 블렌드 블루종 재킷",
    ("outer", "우먼즈 캐시미어 블렌드 핸드메이드 쇼트 맥 코트 [오트밀]", "오트밀"): "오트밀 캐시미어 숏 맥 코트",
    ("outer", "우먼즈 크롭 블레이저 [블랙]", "블랙"): "블랙 크롭 블레이저",
    ("outer", "우먼즈 신세틱 스웨이드 시어링 크롭 재킷 [카멜]", "카멜"): "카멜 스웨이드 시어링 크롭 재킷",
    ("outer", "우먼즈 베이식 블레이저 [미디엄 그레이]", "미디엄 그레이"): "그레이 베이식 블레이저",
    ("outer", "우먼즈 램스울 라운드 넥 크롭 가디건 [스카이 블루]", "스카이 블루"): "스카이 블루 크롭 가디건",
    ("outer", "우먼즈 램스울 니트 베스트 [아이보리]", "아이보리"): "아이보리 니트 베스트",
    ("outer", "헤비웨이트 오버사이즈 후디드 스웨트셔츠 [멜란지 라이트 그레이]", "멜란지 라이트 그레이"): "그레이 오버사이즈 후드 스웨트셔츠",
    ("outer", "우먼즈 캐시미어 블렌드 체스터 롱 코트 [베이지]", "베이지"): "베이지 캐시미어 체스터 롱 코트",
    ("outer", "미니멀 다운 숏 패딩 재킷 [그레이]", "그레이(차콜 계열)"): "차콜 숏 패딩",
    ("outer", "제인 베이비 울 체크 코트 BP54CT109", "Check(베이비 체크)"): "베이비 체크 울 코트",
    ("outer", "데일리 싱글 코트 [네이비]", "네이비"): "네이비 싱글 코트",
    ("outer", "다운 퍼퍼 숏 패딩 재킷 [블랙]", "블랙"): "블랙 퍼퍼 숏 패딩",
    ("outer", "우먼즈 라운드 넥 트위드 재킷 [블루]", "블루(네이비)"): "네이비 트위드 재킷",
    ("outer", "우먼즈 라운드 넥 트위드 재킷 [크림]", "크림"): "크림 트위드 재킷",
    ("outer", "우먼즈 캐시미어 블렌드 발마칸 로브 코트 [카멜]", "카멜"): "카멜 발마칸 롱 코트",
    ("outer", "헤리티지 리데스데일 퀼티드 자켓 MQU0240 OL71", "올리브(OLIVE)"): "올리브 퀼팅 자켓",
    ("outer", "우먼즈 데일리 퍼퍼 숏 패딩 재킷 [아이보리]", "아이보리"): "아이보리 크롭 퍼퍼",
    ("outer", "우먼즈 캐시미어 블렌드 핸드메이드 발마칸 로브 코트 [카멜]", "카멜"): "카멜 발마칸 롱 코트",
    ("outer", "캐시미어 블렌드 오버사이즈 발마칸 코트 [바로크 브라운]", "바로크 브라운"): "바로크 브라운 발마칸 코트",
    ("outer", "우먼즈 캐시미어 블렌드 더블 체스터 롱 코트 [오트밀]", "오트밀"): "오트밀 체스터 롱 코트",
    ("outer", "공용) 경량 퀼팅 패딩 점퍼_MKF1JP3021", "BK(블랙)/LBE(라이트베이지)/LKH(라이트카키)"): "경량 퀼팅 패딩 점퍼",
    ("outer", "울 블렌드 오버사이즈 쇼트 발마칸 코트 [차콜 그레이]", "차콜 그레이"): "차콜 쇼트 발마칸 코트",
    # bottom (타이즈 등 기본 슬롯 표기)
    ("bottom", "[힛탠다드] 우먼즈 타이즈 [블랙]", "블랙"): "블랙 타이즈",
    # perfume (이미지 미노출 추가 옵션 — 향 계열은 기존 note 의 향 설명 기준)
    ("perfume", "웜 코튼 오 드 퍼퓸 30ml", "—"): "코튼 비누 향수",
    ("perfume", "키즈 헤어 퍼퓸 미스트 150ml", "—"): "키즈 헤어 퍼퓸 미스트",
    ("perfume", "퍼퓸 이브닝글로우 50mL", "—"): "플로럴 머스크 향수",
    ("perfume", "어나더 13 오 드 퍼퓸 50mL", "—"): "우디 머스크 향수",
    ("perfume", "퍼퓸 라레 50mL", "—"): "우디 플로럴 향수",
    ("perfume", "마라케시 인텐스 오 드 퍼퓸 50mL", "—"): "우디 스파이시 향수",
    ("perfume", "퍼퓸 선샤인 50mL", "—"): "시트러스 플로럴 향수",
    ("perfume", "상탈 33 오 드 퍼퓸 50mL", "—"): "우디 앰버 향수",
    ("perfume", "퍼퓸 보타리 50mL", "—"): "향수",
    ("perfume", "퍼퓸 베이더인더레이크 50mL", "—"): "우디 보타닉 향수",
    ("perfume", "사일런틀리, 휠 오 드 퍼퓸 50mL (Hwyl)", "—"): "우디 그린 향수",
    ("perfume", "퍼퓸 블루히노키 50mL", "—"): "우디 앰버 향수",
    ("perfume", "퍼퓸 카모 50mL", "—"): "향수",
    ("perfume", "퍼퓸 썸머테일스 50mL", "—"): "향수",
    # sunglasses (이미지 미착용 — 컬러·종류)
    ("sunglasses", "CLAUDE black", "블랙"): "블랙 선글라스",
    ("sunglasses", "ASTER black", "블랙"): "블랙 선글라스",
    ("sunglasses", "뉴 허 01 (New Her 01)", "블랙 아세테이트"): "블랙 선글라스",
    ("sunglasses", "JENNER black", "블랙"): "블랙 선글라스",
    ("sunglasses", "BOND taupe crystal", "토프 크리스탈"): "토프 선글라스",
    ("sunglasses", "YUKI-S black", "블랙"): "블랙 선글라스",
    ("sunglasses", "New Her 01 Recycled", "블랙 아세테이트 리뉴"): "블랙 선글라스",
    ("sunglasses", "Clubmaster RB3016F W0366 55-19 아시안핏", "토터스/골드"): "토터스 골드 선글라스",
    ("sunglasses", "뉴 허 01 Recycled (New Her 01 Recycled)", "블랙 아세테이트 리뉴"): "블랙 선글라스",
    ("sunglasses", "MIA leopard", "레오파드"): "레오파드 선글라스",
}

# ── 이미지 묘사가 비어 있거나 부정확한 룩·상품 직접 지정 (look_id, slot) → 묘사 ──
CORE_OVERRIDE = {
    ("f_40_daily_fw", "outer"): "베이지 체스터 롱 코트",
    ("f_40_daily_fw", "top"): "버터크림 라운드 넥 니트",
    ("f_40_daily_fw", "bottom"): "다크 브라운 스트레이트 슬랙스",
    ("m_10_daily_fw", "outer"): "차콜 숏 패딩",
    ("m_10_daily_fw", "top"): "멜란지 그레이 스웨트셔츠",
    ("m_10_daily_fw", "bottom"): "미디엄 인디고 스트레이트 데님",
    ("m_30_business_fw", "top"): "카멜 하프집업 니트",
    ("m_20_daily_fw", "top"): "멜란지 그레이 후드",
    ("m_20_daily_fw", "bottom"): "라이트 인디고 스트레이트 데님",
    ("f_10_daily_fw", "top"): "네이비 스트라이프 니트",
    ("f_10_daily_fw", "bottom"): "딥 인디고 스트레이트 데님",
    ("f_20_gf_midi_slit_fw", "bottom"): "버건디 새틴 슬릿 스커트",
    ("f_20_minimal_fw", "outer"): "블랙 크롭 블레이저",
    ("f_20_minimal_fw", "top"): "멜란지 그레이 크루넥 니트",
    ("f_20_minimal_fw", "bottom"): "블랙 플리츠 미디 스커트",
    ("f_30_minimal_fw", "outer"): "카멜 발마칸 롱 코트",
    ("m_40_casual_fw", "top"): "더스티 베이지 크루넥 니트",
    ("m_40_casual_fw", "shoes"): "실버 블랙 로우탑 스니커즈",
    ("f_20_daily_fw", "outer"): "아이보리 크롭 퍼퍼",
    ("f_20_daily_fw", "top"): "아이보리 크루넥 니트",
    ("f_20_daily_fw", "bottom"): "라이트 인디고 스트레이트 데님",
    ("f_20_daily_fw", "shoes"): "화이트 레더 스니커즈",
    ("f_20_gf_knit_dress_fw", "top"): "오트밀 골지 라운드 니트 원피스",
    ("f_10_midi_skirt_fw", "top"): "화이트 코튼 티셔츠",
    ("f_30_business_fw", "outer"): "오트밀 체스터 롱 코트",
    ("f_30_business_fw", "bottom"): "카키 브라운 스트레이트 슬랙스",
    ("f_30_business_fw", "shoes"): "브라운 스웨이드 로퍼",
    ("m_kids_daily_fw", "outer"): "네이비 경량 퀼팅 점퍼",
    ("m_30_minimal_fw", "outer"): "차콜 쇼트 발마칸",
    # 시력교정 안경 착용 룩 (이미지는 안경 — 상품은 선글라스)
    ("t50_daily_f_02", "sunglasses"): "안경",
    ("t50_classic_m_03", "sunglasses"): "골드 라운드 안경",
    ("t50_bf_m_03", "sunglasses"): "블랙 안경",
    ("t50_minimal_m_05", "sunglasses"): "안경",
    ("t50_business_m_05", "sunglasses"): "실버 안경",
    # 묘사가 "펄 포인트" 등 상품명이 아닌 경우
    ("f_40_gf_wrap_dress_fw", "accessory"): "펄 이어링",
    ("f_40_straight_pants_fw", "accessory"): "펄 이어링",
    ("f_30_hline_skirt_fw", "accessory"): "펄 이어링",
    ("f_30_minimal_coat_fw", "accessory"): "펄 이어링",
    # 아우터 미착용인데 묘사가 색만 있는 경우 (kids 포함)
    ("m_kids_minimal_knit_fw", "outer"): "라이트카키 경량 퀼팅 패딩 점퍼",
    ("f_kids_business_quilt_fw", "outer"): "라이트베이지 경량 퀼팅 패딩 점퍼",
    ("m_kids_minimal_quilt_fw", "outer"): "라이트베이지 경량 퀼팅 패딩 점퍼",
    ("m_kids_daily_quilt_fw", "outer"): "블랙 경량 퀼팅 패딩 점퍼",
    ("f_kids_minimal_knit_fw", "outer"): "라이트베이지 경량 퀼팅 패딩 점퍼",
    ("f_kids_classic_cable_fw", "outer"): "라이트베이지 경량 퀼팅 패딩 점퍼",
    ("m_kids_daily_corduroy_fw", "outer"): "라이트카키 경량 퀼팅 패딩 점퍼",
    ("m_kids_business_quilt_fw", "outer"): "블랙 경량 퀼팅 패딩 점퍼",
    ("f_kids_minimal_denim_fw", "outer"): "라이트카키 경량 퀼팅 패딩 점퍼",
    ("m_kids_classic_cable_fw", "outer"): "라이트베이지 경량 퀼팅 패딩 점퍼",
    ("f_kids_minimal_quilt_fw", "outer"): "블랙 경량 퀼팅 패딩 점퍼",
    ("m_20_bf_knit_fw", "outer"): "차콜 캐시미어 싱글 코트",
    ("m_40_minimal_turtleneck_fw", "outer"): "차콜 캐시미어 싱글 코트",
    ("f_40_long_skirt_fw", "top"): "차콜 그레이 터틀넥 니트",
    ("v6_f_06_gf", "top"): "크림 캐시미어 크루넥 니트",
    ("f_20_classic_tweed_fw", "outer"): "크림 트위드 재킷",
    ("f_20_classic_tweed_fw", "top"): "아이보리 캐시미어 크루넥 니트",
    ("f_40_business_tweed_fw", "outer"): "다크 네이비 트위드 재킷",
    ("f_20_minimal_slacks_fw", "bottom"): "차콜 핀턱 스트레이트 슬랙스",
    ("f_10_denim_skirt_fw", "outer"): "네이비 크롭 램스울 가디건",
    ("f_10_midi_skirt_fw", "bag"): "크림 캔버스 숄더백",
    ("f_20_gf_leather_mini_fw", "top"): "크림 스퀘어넥 니트",
    ("f_20_gf_leather_mini_fw", "bottom"): "초콜릿 브라운 레더 미니스커트",
    ("f_10_cargo_fw", "bottom"): "카키 와이드 카고 팬츠",
    # 문장형·어색한 묘사 교정 (이미지에 보이는 아이템만 깔끔하게)
    ("v7_f_07_pencil", "bottom"): "블랙 그레이 하운드투스 체크 펜슬 미니스커트",
    ("t26_f_04_classic", "bottom"): "블랙 미디 스커트",
    ("t26_m_01_street", "shoes"): "체스넛 스웨이드 타즈먼 슬립온",
    ("t26_m_03_daily", "shoes"): "체스넛 스웨이드 타즈먼 슬립온",
    ("t26_f_01_street", "shoes"): "체스넛 스웨이드 타즈먼 슬립온",
    ("t26_f_09_daily", "shoes"): "타즈먼 슬립온",
    ("v6_f_01_daily", "top"): "크림 니트",
    ("f_40_business_tweed_fw", "top"): "블랙 니트",
    ("v6_f_02_minimal", "top"): "블랙 터틀넥",
    ("m_10_date_fw", "bag"): "와인빛 브라운 크로스백",
    ("f_30_gf_offshoulder_fw", "outer"): "블랙 블레이저",
    ("f_30_wide_pants_fw", "bag"): "스테인 브라운 토트백",
    ("f_20_bootcut_fw", "outer"): "라이트 카키 숏 코트",
    ("f_20_bootcut_fw", "bag"): "크림 포스트백",
    ("t50_business_f_04", "bottom"): "베이지 네이비 체크 플리츠 미디스커트",
}

# 위 CORE_OVERRIDE 중 슬롯 기본 묘사가 이미 유효한 경우를 덮지 않도록, 진짜 "bad" 판정만 override 로 쓴다.
# (예: ("outer","네이비 울 블렌드 블루종 재킷") 은 MANUAL_ADDON 이 담당)


def strip_brand_suffix(desc: str) -> str:
    """'...와 동일', '...과 같은 X' 같은 꼬리 정리."""
    s = desc.strip()
    m = re.search(r"(?:과|와)\s*같은\s+(.+)$", s)
    if m:
        s = m.group(1).strip()
    s = re.sub(r"\s*\([^)]*\)\s*", " ", s)
    s = re.sub(r"\s*(?:와|과)?\s*동일.*$", "", s).strip()
    s = re.sub(r"\s*(?:와|과)?\s*같은.*$", "", s).strip()
    if " + " in s:
        s = s.split(" + ")[0].strip()
    if "+" in s:
        s = s.split("+")[0].strip()
    s = re.sub(r"\s+(?:무드|톤|계열)$", "", s).strip()
    return re.sub(r"\s+", " ", s).strip()


def raw_desc_from_note(note: str):
    """note 에서 이미지 묘사 원문과 종류('vis'|'notvis'|'other'|'empty') 반환."""
    n = (note or "").strip()
    if not n:
        return None, "empty"
    head = n[:60]
    if ("미노출" in head or "미착용" in head or "착용하지 않음" in head):
        return None, "notvis"
    for pre in ("이미지는 ", "이미지와 같은 ", "이미지와 동일한 ", "이미지와 동일 ", "이미지의 "):
        if n.startswith(pre):
            rest = n[len(pre):]
            return re.split(r"\s+—\s+|\s+–\s+", rest)[0].strip(), "vis"
    if "이미지는 " in n:
        seg = n.split("이미지는 ", 1)[1]
        return re.split(r"\s+—\s+", seg)[0].strip(), "vis"
    if "이미지와 같은" in n or "이미지와 동일" in n:
        seg = re.split(r"이미지와 (?:같은|동일한?)\s*", n, 1)[1]
        return re.split(r"\s+—\s+", seg)[0].strip(), "vis"
    if "미노출" in n or "미착용" in n or "착용하지 않음" in n:
        return None, "notvis"
    return None, "other"


def is_valid_desc(slot: str, s: str) -> bool:
    if not s or len(s) < 2 or len(s) > 34:
        return False
    if any(w in s for w in ("자체", "시력교정", "실제 상품", "미노출", "미착용", "동일", "포인트")) and s not in ("펄 포인트",):
        return False
    if s in ("펄 포인트", "펄·골드 포인트", "안경(시력교정) 착용"):
        return False
    if not any(n in s for n in NOUN[slot]):
        return False
    if re.search(r"[A-Za-z]{4,}", s):
        return False
    return True


def gender_prefix(look) -> str:
    if look.get("age_group") == "키즈":
        return "여아" if look["gender"] == "f" else "남아"
    return "여성" if look["gender"] == "f" else "남성"


def main():
    with open(CAT, encoding="utf-8") as f:
        cat = json.load(f)
    looks = cat["looks"]
    assert len(looks) == 391, len(looks)
    assert "search_query" not in next(v for l in looks for v in l["items"].values() if v), \
        "catalog already built — git checkout -- assets/catalog_v3.json first"

    # 1) 같은 상품의 유효한 이미지 묘사 수집 (예전 룩 기본 4종 fallback 용)
    vis_by_prod = collections.defaultdict(collections.Counter)
    for l in looks:
        for k, v in l["items"].items():
            if not v:
                continue
            raw, kind = raw_desc_from_note(v.get("note", ""))
            if kind != "vis":
                continue
            c = strip_brand_suffix(raw)
            if is_valid_desc(k, c):
                vis_by_prod[(k, v["brand"], v["model_name"], v["color"])][c] += 1

    stats = collections.Counter()
    rows = []
    for l in looks:
        gp = gender_prefix(l)
        for k, v in l["items"].items():
            if not v:
                continue
            key = (k, v["brand"], v["model_name"], v["color"])
            akey = (k, v["model_name"], v["color"])
            raw, kind = raw_desc_from_note(v.get("note", ""))
            desc = None
            src = None

            # (a) 룩·슬롯 직접 지정 (색만/잘못된 묘사 교정 포함)
            if (l["id"], k) in CORE_OVERRIDE:
                desc = CORE_OVERRIDE[(l["id"], k)]
                src = "override"
            else:
                # (b) note 의 이미지 묘사
                if kind == "vis":
                    c = strip_brand_suffix(raw)
                    if is_valid_desc(k, c):
                        desc = c
                        src = "note"
                # (c) 추가 옵션 상품 (미노출/미착용) 또는 note 묘사 없음
                if desc is None and akey in MANUAL_ADDON:
                    desc = MANUAL_ADDON[akey]
                    src = "addon"
                # (d) 예전 룩 기본 4종: 같은 상품의 다른 룩 이미지 묘사 최빈값
                if desc is None and k in CORE and key in vis_by_prod:
                    desc = vis_by_prod[key].most_common(1)[0][0]
                    src = "product-canonical"
                # (e) 상품 자체 컬러·종류 (MANUAL_ADDON 에 없는 예외)
                if desc is None and akey in MANUAL_ADDON:
                    desc = MANUAL_ADDON[akey]
                    src = "addon"
            if desc is None:
                raise SystemExit("NO DESC: %s %s %s %s | note=%r" % (l["id"], k, v["brand"], v["model_name"], v.get("note")))
            if not is_valid_desc(k, desc) and desc not in ("안경",):
                raise SystemExit("INVALID: %s %s -> %r" % (l["id"], k, desc))

            q = gp + " " + desc
            v["search_desc"] = desc
            v["search_query"] = q
            v["search_type"] = "addon" if src == "addon" else "image"
            if v["search_type"] == "image":
                v["note"] = "AI 이미지 기준 검색어: " + desc
            else:
                v["note"] = "AI 이미지 미노출 추가 옵션 · 검색어: " + desc
            stats[src] += 1
            rows.append((l["id"], k, src, q))

    assert sum(stats.values()) == 3479, stats

    # 2) meta 기록
    m = cat["meta"]
    m["version"] = "v5.6-v21-search"
    m["updated_at"] = "2026-12-28"
    m["search_links_v21"] = {
        "date": "2026-12-28",
        "summary": "391룩 전 상품 행(3,479행) 구매 버튼을 쿠팡 비슷한 옷 찾기(파트너스 AF8094267) → 무신사 검색 → 29CM 검색 3종으로 통일. "
                   "검색어는 AI 코디 이미지에 보이는 아이템(성별+컬러+소재/핏+품목) 기준이며, 이미지에 없는 추가 옵션은 상품 자체의 컬러·종류 기준.",
        "source_counts": dict(stats),
        "q_origin": {"note": "상품 note 의 '이미지는 X' 묘사", "override": "직접 지정(묘사 없음/부정확 교정)",
                     "addon": "이미지 미노출 추가 옵션 — 상품 자체 컬러·종류", "product-canonical": "같은 상품의 다른 룩 이미지 묘사 최빈값"},
        "preserved": "title·image·age·concept·filter·palette·tags·style_note·fit_notes·model_spec·brand·model_name·est_price_krw·product_url",
    }

    tmp = CAT + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(cat, f, ensure_ascii=False, indent=1)
    os.replace(tmp, CAT)
    print("stats:", dict(stats))
    print("looks:", len(looks), "items:", sum(stats.values()))

    # 검수용 TSV
    out = os.path.join(os.path.dirname(ROOT), "yozmlook_v21", "search_queries.tsv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write("\t".join(r) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main()
