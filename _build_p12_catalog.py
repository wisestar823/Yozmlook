#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요즘룩 Phase 12 카탈로그 빌더 (v5.4 · 291룩 · 10대 50컷 · 2026-12-28)

- 기존 241룩(이미지·제목·상품·엔트리)은 한 글자도 수정·삭제하지 않고, 맨 앞(0~49번)에
  10대(중·고등학생) 50컷을 새로 추가한다.
    · 5컨셉(daily·minimal·business·classic·주말[gf/bf]) × 남·여 × 5컷 = 50컷 (여 25 · 남 25)
    · id: t50_{concept}_{f|m}_{01..05} — 남학생 주말(gf)은 사이트 남성 5번째 컨셉 표기(남친룩=bf)에 맞춰 bf 키 사용
    · 라운드로빈 교차 배치: idx 1..5 × (daily f, daily m, minimal f, minimal m, business f, business m, classic f, classic m, gf f, bf m)
- 이미지: downloads/lookbook_teen_v2_50/jpg/{cut_id}.jpg → assets/lookbook/t50_*.jpg
  (800×1000 progressive · EXIF 0 · 무손실 단순 복사)
- 상품: 기존 검증 풀(catalog_v3.json 241룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건.
  10대 학생에게 맞지 않는 키즈·베이비 사이즈 브랜드(베베드피노·탑텐키즈·뉴발란스 키즈)는 쓰지 않는다.
  이미지와 다른 부분(색상·소재·실루엣·여성 라인 등)은 각 상품 note에 솔직히 기재한다.
- 실행: python3 _build_p12_catalog.py [--dry]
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

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(ROOT))
MAN_PATH = os.path.join(WS, "downloads", "lookbook_teen_v2_50", "manifest.json")
IMG_SRC = os.path.join(WS, "downloads", "lookbook_teen_v2_50", "jpg")
CAT = os.path.join(ROOT, "assets", "catalog_v3.json")
LB = os.path.join(ROOT, "assets", "lookbook")

DRY = "--dry" in sys.argv
OLD241_SHA256 = "7a908daa3552d628315a81c525e8edadb42e08aeef3bc7591749954962d975ed"
OLD241_IMGS_SHA256 = "eddd7bccb486c4843f818e14cb4b25c733381e80cd61f83cca2753f2223e4dc6"

spec = importlib.util.spec_from_file_location("p8", os.path.join(ROOT, "_build_p8_catalog.py"))
p8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p8)

CORE = ["outer", "top", "bottom", "shoes"]
OPT5 = ["accessory", "sunglasses", "bag", "perfume", "belt"]
ALL9 = CORE + OPT5

P12_NOTES = ("Phase 12 (v19 · 10대 50컷 · 2026-12-28) 룩 — 예상가는 기존 검증 상품(2026-12-26~28 확인) 기준 정가, "
             "링크는 검증 결과를 함께 표기. 후기는 원사이트 상품 페이지 후기 탭에서 확인.")

CONCEPT_KR = {"daily": "데일리", "minimal": "미니멀", "business": "비즈니스", "classic": "클래식", "gf": "주말 나들이", "bf": "주말 나들이"}
GENDER_KR = {"f": "여학생", "m": "남학생"}
GENDER_FULL = {"f": "여", "m": "남"}
AGE_MODEL_TEEN = {  # (키, 몸무게, 상의, 하의) — 중·고등학생 참고 비율(가상)
    ("f", 14): (158, 47, "S", 26), ("f", 15): (160, 49, "S", 26), ("f", 16): (161, 50, "S", 26), ("f", 17): (162, 51, "S", 27),
    ("m", 14): (165, 53, "M", 28), ("m", 15): (168, 56, "M", 28), ("m", 16): (172, 60, "L", 30), ("m", 17): (175, 64, "L", 30),
}
SCHOOL_PRO = {"중2": "중학교 2학년", "중3": "중학교 3학년", "고1": "고등학교 1학년", "고2": "고등학교 2학년"}

# ── 상품 별칭 (기존 검증 풀에서 brand·model·color 로 해석) ────────────────────
ALIAS = {
    # outer
    "O_NAVY_BLU": ("MUSINSA STANDARD", "울 블렌드 미니멀 블루종 재킷 [네이비]", "네이비"),
    "O_CHAR_BLU": ("MUSINSA STANDARD", "울 블렌드 미니멀 블루종 재킷 [차콜 그레이]", "차콜 그레이"),
    "O_GRY_PAD": ("MUSINSA STANDARD", "미니멀 다운 숏 패딩 재킷 [그레이]", "그레이(차콜 계열)"),
    "O_BLK_PAD": ("MUSINSA STANDARD", "다운 퍼퍼 숏 패딩 재킷 [블랙]", "블랙"),
    "O_HOOD_PAD": ("무드인사이드", "미니멀 경량 후디드 패딩 자켓 _Glossy Black", "Glossy Black"),
    "O_OD_KHK": ("오드스튜디오", "글로시 푸퍼 숏패딩 - KHAKI", "카키(올리브)"),
    "O_IV_PAD": ("MUSINSA STANDARD WOMAN", "우먼즈 데일리 퍼퍼 숏 패딩 재킷 [아이보리]", "아이보리"),
    "O_DOWN_VEST": ("MUSINSA STANDARD WOMAN", "우먼즈 트랜스폼 라운드 넥 라이트 다운 베스트 [블랙]", "블랙"),
    "O_RAM_OT": ("MUSINSA STANDARD WOMAN", "우먼즈 램스울 가디건 [오트밀]", "오트밀"),
    "O_RAM_NV": ("MUSINSA STANDARD WOMAN", "우먼즈 램스울 가디건 [네이비]", "네이비"),
    "O_RAM_SKY": ("MUSINSA STANDARD WOMAN", "우먼즈 램스울 라운드 넥 크롭 가디건 [스카이 블루]", "스카이 블루"),
    "O_BLAZ_GRY": ("MUSINSA STANDARD WOMAN", "우먼즈 베이식 블레이저 [미디엄 그레이]", "미디엄 그레이"),
    "O_TWEED_BLUE": ("MUSINSA STANDARD WOMAN", "우먼즈 라운드 넥 트위드 재킷 [블루]", "블루(네이비)"),
    "O_TWEED_CR": ("MUSINSA STANDARD WOMAN", "우먼즈 라운드 넥 트위드 재킷 [크림]", "크림"),
    "O_TWEED_KHK": ("MUSINSA STANDARD WOMAN", "우먼즈 울 블렌드 부클 트위드 재킷 [라이트 카키]", "라이트 카키"),
    "O_CITY_NV": ("해브해드", "시티 울 하프 코트 (네이비)", "네이비"),
    "O_SINGLE_NV": ("MUSINSA STANDARD", "데일리 싱글 코트 [네이비]", "네이비"),
    "O_SHORT_MACK_OT": ("MUSINSA STANDARD WOMAN", "우먼즈 캐시미어 블렌드 핸드메이드 쇼트 맥 코트 [오트밀]", "오트밀"),
    "O_FORMAL_CAMEL": ("MUSINSA STANDARD WOMAN", "우먼즈 캐시미어 블렌드 핸드메이드 발마칸 로브 코트 [카멜]", "카멜"),
    "O_BARBOUR": ("BARBOUR (바버)", "헤리티지 리데스데일 퀼티드 자켓 MQU0240 OL71", "올리브(OLIVE)"),
    "O_SUEDE_BOMBER": ("트릴리온", "투 포켓 버튼 스웨이드 봄버 자켓_브라운", "브라운"),
    "O_LEATHER_BLU": ("MUSINSA STANDARD", "신세틱 레더 오버사이즈 블루종 재킷 [블랙]", "블랙"),
    "O_MISO_GRY": ("미쏘", "울블렌디드 반더블 스탠카라 숏코트_MIWJHGV32B", "그레이(차콜 계열)"),
    # top
    "T_CREW_IV": ("MUSINSA STANDARD", "캐시미어 블렌드 크루 넥 니트 [아이보리]", "아이보리"),
    "T_CREW_BEIGE": ("MUSINSA STANDARD", "메리노 울 블렌드 하이게이지 크루 넥 니트 [더스티 베이지]", "더스티 베이지"),
    "T_CABLE_CR": ("MUSINSA STANDARD", "케이블 크루 넥 니트 [크림]", "크림"),
    "T_SWEAT_GRY": ("MUSINSA STANDARD", "헤비웨이트 오버사이즈 스웨트셔츠 [멜란지 라이트 그레이]", "멜란지 라이트 그레이"),
    "T_HOOD_GRY": ("MUSINSA STANDARD", "헤비웨이트 오버사이즈 후디드 스웨트셔츠 [멜란지 라이트 그레이]", "멜란지 라이트 그레이"),
    "T_TEE_WH": ("MUSINSA STANDARD WOMAN", "우먼즈 베이식 크루 넥 티셔츠 [화이트]", "화이트"),
    "T_TURTLE_BLK": ("MUSINSA STANDARD", "캐시미어 블렌드 터틀 넥 니트 [블랙]", "블랙"),
    "T_TURTLE_IV": ("MUSINSA STANDARD", "캐시미어 블렌드 터틀 넥 니트 [아이보리]", "아이보리"),
    "T_TURTLE_DG": ("MUSINSA STANDARD", "[프리미엄] 캐시미어 100 터틀 넥 니트 [다크 그레이]", "다크 그레이"),
    "T_SHIRT_WH": ("MUSINSA STANDARD", "베이식 드레스 셔츠 [화이트]", "화이트"),
    "T_POLO_IV": ("MUSINSA STANDARD", "케이블 니티드 폴로 셔츠 [아이보리]", "아이보리"),
    "T_POLO_FL_IV": ("MUSINSA STANDARD WOMAN", "우먼즈 오버사이즈 폴라 플리스 후디드 스웨트셔츠 [아이보리]", "아이보리"),
    "T_W_CREW_IV": ("MUSINSA STANDARD WOMAN", "[플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리]", "아이보리"),
    "T_W_TURTLE_BLK": ("MUSINSA STANDARD WOMAN", "[프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]", "블랙"),
    "T_W_TURTLE_IV": ("MUSINSA STANDARD WOMAN", "우먼즈 캐시미어 100 터틀 넥 니트 [아이보리]", "아이보리"),
    "T_W_ESSENT_BC": ("MUSINSA STANDARD WOMAN", "우먼즈 에센셜 라운드 넥 니트 [버터 크림]", "버터 크림"),
    "T_W_MIX_GRY": ("MUSINSA STANDARD WOMAN", "우먼즈 믹스드 얀 크루 넥 니트 [멜란지 그레이]", "멜란지 그레이"),
    "T_W_MIN_BEIGE": ("MUSINSA STANDARD WOMAN", "우먼즈 미니멀 크루 넥 니트 [베이지]", "베이지"),
    "T_W_STRIPE": ("MUSINSA STANDARD WOMAN", "우먼즈 볼드 스트라이프 칼라드 니트 [블루]", "블루/네이비 스트라이프"),
    "T_W_BLOUSE_IV": ("MUSINSA STANDARD WOMAN", "우먼즈 볼륨 셔링 타이 블라우스 [아이보리]", "아이보리"),
    "T_W_SCARF_BL": ("MUSINSA STANDARD WOMAN", "우먼즈 스카프 타이 블라우스 [아이보리]", "아이보리"),
    "T_W_RIBBED_IV": ("MUSINSA STANDARD WOMAN", "우먼즈 리브드 슬림 가디건 [아이보리]", "아이보리"),
    "T_W_SQ_BLK": ("MUSINSA STANDARD WOMAN", "우먼즈 리브드 슬림 스퀘어 넥 니트 [블랙]", "블랙"),
    "T_W_VEST_IV": ("MUSINSA STANDARD WOMAN", "우먼즈 램스울 니트 베스트 [아이보리]", "아이보리"),
    # bottom
    "B_DENIM_WIDE_LT": ("MUSINSA STANDARD", "와이드 데님 팬츠 [라이트 인디고]", "라이트 인디고"),
    "B_DENIM_ST_LT": ("MUSINSA STANDARD", "스트레이트 데님 팬츠 [라이트 인디고]", "라이트 인디고"),
    "B_DENIM_ST_MD": ("MUSINSA STANDARD", "스트레이트 데님 팬츠 [미디엄 인디고]", "미디엄 인디고"),
    "B_DENIM_W_DB": ("MUSINSA STANDARD WOMAN", "우먼즈 부츠 컷 데님 팬츠 [다크 블루]", "다크 블루"),
    "B_DENIM_W_DEEP": ("MUSINSA STANDARD WOMAN", "우먼즈 스트레이트 데님 팬츠 [딥 인디고]", "딥 인디고"),
    "B_DENIM_W_LT": ("MUSINSA STANDARD WOMAN", "우먼즈 스트레이트 데님 팬츠 [라이트 인디고]", "라이트 인디고"),
    "B_SLACKS_BLK": ("MUSINSA STANDARD", "스트레이트 히든 밴딩 슬랙스 [블랙]", "블랙"),
    "B_SLACKS_NV": ("MUSINSA STANDARD", "울 블렌드 테이퍼드 히든 밴딩 10부 슬랙스 [네이비]", "네이비"),
    "B_SLACKS_GRY": ("MUSINSA STANDARD", "울 블렌드 테이퍼드 히든 밴딩 10부 슬랙스 [미디엄 그레이]", "미디엄 그레이"),
    "B_SLACKS_CHAR_W": ("MUSINSA STANDARD", "[플러스] 스트레이트 울 슬랙스 [차콜 그레이]", "차콜 그레이"),
    "B_SLACKS_LB": ("MUSINSA STANDARD", "테이퍼드 히든 밴딩 10부 슬랙스 [라이트 베이지]", "라이트 베이지"),
    "B_SLACKS_W_CR": ("MUSINSA STANDARD WOMAN", "우먼즈 와이드 히든 밴딩 슬랙스 [크림]", "크림"),
    "B_SLACKS_W_NV": ("MUSINSA STANDARD WOMAN", "우먼즈 하이 웨이스트 와이드 히든 밴딩 슬랙스 [네이비]", "네이비"),
    "B_SLACKS_W_GRY": ("MUSINSA STANDARD WOMAN", "우먼즈 핀 턱 스트레이트 히든 밴딩 슬랙스 [그레이]", "그레이"),
    "B_SLACKS_W_CHAR": ("MUSINSA STANDARD WOMAN", "우먼즈 헤비웨이트 속기모 와이드 히든 밴딩 슬랙스 [차콜 그레이]", "차콜 그레이"),
    "B_SLACKS_W_NV2": ("MUSINSA STANDARD WOMAN", "우먼즈 스트레이트 히든 밴딩 슬랙스 [네이비]", "네이비"),
    "B_SLACKS_W_KHKB": ("MUSINSA STANDARD WOMAN", "우먼즈 스트레이트 히든 밴딩 슬랙스 [카키 브라운]", "카키 브라운"),
    "B_PLEATS_MIDI_BLK": ("MUSINSA STANDARD WOMAN", "우먼즈 플리츠 미디 스커트 [블랙]", "블랙"),
    "B_PLEATS_MIDI_CHAR": ("썸플레이스", "[구효민 PICK] 플리츠 레이어드 볼륨 실루엣 하이웨스트 포켓 버튼 베이직 미디 스커트 [챠콜]", "챠콜"),
    "B_PLEATS_LONG_BLK": ("MUSINSA STANDARD WOMAN", "우먼즈 플리츠 롱 스커트 [블랙]", "블랙"),
    "B_CORD_MIDI_KHK": ("MUSINSA STANDARD WOMAN", "우먼즈 코듀로이 미디 스커트 [카키 브라운]", "카키 브라운"),
    "B_CORD_MIDI_CR": ("MUSINSA STANDARD WOMAN", "우먼즈 코듀로이 미디 스커트 [크림]", "크림"),
    "B_CARGO_W_SAGE": ("MUSINSA STANDARD WOMAN", "우먼즈 와이드 카고 팬츠 [세이지]", "세이지"),
    # shoes
    "S_CONV": ("CONVERSE (컨버스)", "[스탠다드] 척 70 클래식 화이트 162065C", "화이트"),
    "S_NB530": ("NEW BALANCE", "NBPDGF718W / MR530SG (WHITE)", "화이트/실버"),
    "S_NB2002R": ("NEW BALANCE", "NBP7GF727G / ML2002R0 2002R (GRAY)", "그레이"),
    "S_AF1": ("NIKE (나이키)", "에어 포스 1 07 W 화이트 DD8959-100", "트리플 화이트"),
    "S_MSW_LOAFER_BLK": ("MUSINSA STANDARD WOMAN", "우먼즈 셔링 페니 로퍼 [블랙]", "블랙"),
    "S_MSW_LOAFER_BR": ("MUSINSA STANDARD WOMAN", "우먼즈 스웨이드 셔링 페니 로퍼 [브라운]", "브라운"),
    "S_MS_LOAFER_DB": ("MUSINSA STANDARD", "스웨이드 클래식 페니 로퍼 [다크 브라운]", "다크 브라운"),
    "S_MIAMI_LOAFER": ("마이애미프로젝트", "0891 코즈웨이 베이직 페니 로퍼 밴타블랙", "밴타블랙"),
    "S_AND_BOOT": ("ANDBUTTERUM (앤버터럼)", "스웨이드 앵클부츠 폴드 버클 미들부츠_Beige, Brown", "브라운"),
    "S_DRM_DERBY": ("DR. MARTENS (닥터마틴)", "1461 블랙 스무스 3홀 더비", "블랙"),
    # bag
    "BAG_EASTPAK_PACK": ("EASTPAK (이스트팩)", "Padded Pak'r 패디드 파커 백팩 EK0006200081", "블랙"),
    "BAG_EASTPAK_CROSS": ("EASTPAK (이스트팩)", "애슬래저크로스바디 Athleisure Black", "블랙"),
    "BAG_CANVAS_TOTE": ("디스이즈네버댓", "Washed Canvas Tote Bag Natural", "내추럴"),
    "BAG_SQ_BLACK": ("STAND OIL (스탠드오일)", "Square Low Bag 스퀘어 로우백 / 블랙", "블랙"),
    "BAG_POST_CREAM": ("STAND OIL (스탠드오일)", "Post Bag 포스트백 / 크림", "크림"),
    "BAG_OBLONG_BROWN": ("STAND OIL (스탠드오일)", "Oblong bag 오블롱백 / 마론", "마론"),
    "BAG_MONGSAK_TAN": ("몽삭", "모니카 미니 바게트백 탄 AP15-2174-TN", "탄"),
    "BAG_ALICE_BROWN": ("알리스", "슬롯 벨티드 스웨이드 호보 크로스백 [브라운]", "브라운"),
    # accessory
    "ACC_GSHOCK": ("CASIO (카시오)", "G-SHOCK DW-5600E-1VDR", "블랙"),
    "ACC_BABYG": ("CASIO (카시오)", "BABY-G BGA-10-7A1DR", "화이트"),
    "ACC_MTP1374": ("CASIO (카시오)", "MTP-1374D-1A 남성 메탈밴드 손목시계", "실버"),
    "ACC_MTP1303": ("CASIO (카시오)", "MTP-1303D-7A 남성시계 메탈밴드 아날로그시계", "실버"),
    "ACC_HAIRPIN": ("BABYBLEE (베이비블리)", "B20307 쉬폰폼 헤어핀 세트", "4COLOR"),
    "ACC_BEANIE": ("무신사 스탠다드 스포츠", "웜 골지 비니 (3color)", "블랙"),
    "ACC_MUFFLER_CHECK": ("무센트", "시그니처 체크 머플러 (37컬러)", "체크(37컬러)"),
    "ACC_MUFFLER_CASH": ("수아레", "캐시미어 100 데일리 머플러 - 6 COLOR", "라이트 그레이"),
    # sunglasses
    "SG_CLAUDE": ("BLUE ELEPHANT (블루엘리펀트)", "CLAUDE black", "블랙"),
    "SG_ASTER": ("BLUE ELEPHANT (블루엘리펀트)", "ASTER black", "블랙"),
    "SG_JENNER": ("BLUE ELEPHANT (블루엘리펀트)", "JENNER black", "블랙"),
    "SG_YUKI": ("BLUE ELEPHANT (블루엘리펀트)", "YUKI-S black", "블랙"),
    # perfume
    "PF_CLEAN": ("CLEAN (클린)", "웜 코튼 오 드 퍼퓸 30ml", "—"),
    "PF_ATOPALM": ("ATOPALM (아토팜)", "키즈 헤어 퍼퓸 미스트 150ml", "—"),
    # belt
    "BELT_W23": ("MUSINSA STANDARD WOMAN", "우먼즈 베이식 이탈리안 레더 벨트_23mm", "블랙"),
    "BELT_W22": ("MUSINSA STANDARD WOMAN", "우먼즈 서클 이탈리안 레더 벨트_22mm", "블랙"),
    "BELT_M30": ("MUSINSA STANDARD", "베이식 이탈리안 레더 벨트_30mm", "블랙"),
    "BELT_M30B": ("MUSINSA STANDARD", "베이식 이탈리안 레더 벨트_30mm", "블랙/브라운 옵션"),
}

# ── 50컷 슬롯 매핑 ─────────────────────────────────────────────────────────────
# 각 슬롯: (상품 별칭, 이미지 설명, [선택] 추가 솔직 메모)
#   None 설명이면 '이미지에 미노출 — 추가 옵션' 문구로 자동 생성
WOM = "여성 라인(우먼즈) 상품"
LAYER = "레이어드용 추가 옷으로 이미지에는 미착용"
PULL = "집업이 아닌 풀오버 후디드 스웨트셔츠"

CUT_MAP = {
    # ── daily 여 ──
    "daily_f_01": {
        "outer": ("T_HOOD_GRY", "그레이 집업 후드", [PULL]),
        "top": ("T_TEE_WH", "화이트 반팔 티셔츠", None),
        "bottom": ("B_DENIM_WIDE_LT", "연청 와이드 데님", None),
        "shoes": ("S_CONV", "화이트 캔버스 스니커즈", None),
        "bag": ("BAG_EASTPAK_PACK", "크림 캔버스 백팩", None),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "daily_f_02": {
        "outer": ("O_RAM_OT", None, [LAYER]),
        "top": ("T_SWEAT_GRY", "크림 크루넥 맨투맨(흰 셔츠 칼라 레이어드)", ["이미지의 흰 셔츠 칼라 레이어드 미포함"]),
        "bottom": ("B_SLACKS_W_CHAR", "차콜 와이드 스웻팬츠", ["종류는 슬랙스(이미지 스웻팬츠)"]),
        "shoes": ("S_CONV", "화이트 로우탑 스니커즈", None),
        "bag": ("BAG_EASTPAK_CROSS", "블랙 크로스백", None),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_ASTER", "안경(시력교정) 착용", ["이미지는 안경 — 상품은 선글라스(안경 아님)"]), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "daily_f_03": {
        "outer": ("O_RAM_OT", "오트밀 청키 니트 가디건", None),
        "top": ("T_TURTLE_IV", "크림 골지 터틀넥", None),
        "bottom": ("B_SLACKS_W_CHAR", "그레이 울 와이드 슬랙스", None),
        "shoes": ("S_CONV", "블랙 캔버스 스니커즈", ["색상은 화이트(이미지 블랙)"]),
        "bag": ("BAG_CANVAS_TOTE", "크림 캔버스 토트백", None),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "daily_f_04": {
        "outer": ("O_DOWN_VEST", "올리브 플리스 베스트", ["소재는 다운(이미지 플리스)", "색상은 블랙(이미지 올리브)"]),
        "top": ("T_CREW_BEIGE", "러스트 니트", ["색상은 더스티 베이지(이미지 러스트)"]),
        "bottom": ("B_DENIM_W_DEEP", "인디고 스트레이트 데님", None),
        "shoes": ("S_NB530", "오프화이트 청키 스니커즈", None),
        "bag": ("BAG_EASTPAK_PACK", "크림 백팩", ["색상은 블랙(이미지 크림)"]),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_W22", None, None),
    },
    "daily_f_05": {
        "outer": ("T_HOOD_GRY", "포레스트 그린 집업 후드", [PULL, "색상은 멜란지 라이트 그레이(이미지 포레스트 그린)"]),
        "top": ("T_TEE_WH", "화이트 박시 티", None),
        "bottom": ("B_SLACKS_W_CHAR", "블랙 와이드 카고 팬츠", ["종류는 슬랙스(이미지 카고 팬츠)"]),
        "shoes": ("S_NB530", "화이트/네이비 스니커즈", None),
        "bag": ("BAG_EASTPAK_PACK", "그레이 백팩", ["색상은 블랙(이미지 그레이)"]),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_JENNER", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    # ── daily 남 ──
    "daily_m_01": {
        "outer": ("O_NAVY_BLU", None, [LAYER]),
        "top": ("T_SWEAT_GRY", "네이비/그린 배색 오버핏 스웻셔츠", ["색상은 멜란지 라이트 그레이(이미지 네이비/그린 배색)"]),
        "bottom": ("B_SLACKS_LB", "베이지 와이드 치노", ["종류는 슬랙스(이미지 치노)", "실루엣은 테이퍼드(이미지 와이드)"]),
        "shoes": ("S_NB530", "화이트 스니커즈", None),
        "bag": ("BAG_EASTPAK_PACK", "블랙 백팩", None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "daily_m_02": {
        "outer": ("T_POLO_FL_IV", "아이보리 플리스 자켓", [WOM]),
        "top": ("T_HOOD_GRY", "블랙 후드", ["색상은 멜란지 라이트 그레이(이미지 블랙)"]),
        "bottom": ("B_SLACKS_W_CHAR", "블랙 와이드 카고 팬츠", ["종류는 슬랙스(이미지 카고 팬츠)", WOM]),
        "shoes": ("S_NB530", "화이트/그레이 스니커즈", None),
        "bag": ("BAG_EASTPAK_CROSS", None, None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30B", None, None),
    },
    "daily_m_03": {
        "outer": ("O_HOOD_PAD", "블랙 경량 패딩", None),
        "top": ("T_SWEAT_GRY", "헤더 그레이 맨투맨", None),
        "bottom": ("B_DENIM_WIDE_LT", "다크 블루 와이드 데님", ["색상은 라이트 인디고(이미지 다크 블루)"]),
        "shoes": ("S_CONV", "화이트 스니커즈", None),
        "bag": ("BAG_EASTPAK_CROSS", "네이비 슬링백", ["종류는 크로스바디(이미지 슬링백)", "색상은 블랙(이미지 네이비)"]),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "daily_m_04": {
        "outer": ("O_NAVY_BLU", None, [LAYER]),
        "top": ("T_CABLE_CR", "베이지 케이블 니트(+네이비 칼라 셔츠 레이어드)", ["이미지의 네이비 칼라 셔츠 레이어드 미포함", "색상은 크림(이미지 베이지)"]),
        "bottom": ("B_SLACKS_LB", "카키 와이드 치노", ["종류는 슬랙스(이미지 치노)", "색상은 라이트 베이지(이미지 카키)"]),
        "shoes": ("S_CONV", "네이비 캔버스 스니커즈", ["색상은 화이트(이미지 네이비)"]),
        "bag": ("BAG_EASTPAK_CROSS", "올리브 메신저백", ["종류는 크로스바디(이미지 메신저백)", "색상은 블랙(이미지 올리브)"]),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_JENNER", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_M30B", None, None),
    },
    "daily_m_05": {
        "outer": ("O_BARBOUR", "올리브 봄버 자켓", ["종류는 퀼티드 자켓(이미지 봄버)"]),
        "top": ("T_HOOD_GRY", "차콜 후디드 스웻셔츠", ["색상은 멜란지 라이트 그레이(이미지 차콜)"]),
        "bottom": ("B_DENIM_ST_MD", "스태킹 블루 스트레이트 데님", None),
        "shoes": ("S_NB2002R", "블랙/화이트 스니커즈", ["색상은 그레이(이미지 블랙/화이트)"]),
        "bag": ("BAG_EASTPAK_PACK", "블랙 백팩", None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    # ── minimal 여 ──
    "minimal_f_01": {
        "outer": ("O_BLAZ_GRY", None, [LAYER]),
        "top": ("T_TURTLE_IV", "아이보리 무지 목폴라 니트", None),
        "bottom": ("B_SLACKS_W_CHAR", "차콜 와이드 슬랙스", None),
        "shoes": ("S_MSW_LOAFER_BLK", "블랙 레더 로퍼", None),
        "bag": ("BAG_SQ_BLACK", "블랙 스트럭처드 토트백", ["종류는 숄더·로우백(이미지 토트백)"]),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "minimal_f_02": {
        "outer": ("O_TWEED_KHK", "베이지 코튼 자켓", ["소재는 트위드(이미지 코튼 트윌)"]),
        "top": ("T_TEE_WH", "화이트 무지 티", None),
        "bottom": ("B_SLACKS_W_CHAR", "그레이 와이드 코튼 치노", ["색상은 차콜 그레이(이미지 그레이)", "종류는 슬랙스(이미지 치노)"]),
        "shoes": ("S_AF1", "화이트 레더 스니커즈", None),
        "bag": ("BAG_POST_CREAM", "크림 숄더백", None),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "minimal_f_03": {
        "outer": ("O_FORMAL_CAMEL", "카멜 울 롱 코트", None),
        "top": ("T_SWEAT_GRY", "오트밀 무지 맨투맨", ["색상은 멜란지 라이트 그레이(이미지 오트밀)"]),
        "bottom": ("B_SLACKS_W_CHAR", "차콜 와이드 슬랙스", None),
        "shoes": ("S_MSW_LOAFER_BLK", "블랙 레더 로퍼", None),
        "bag": ("BAG_SQ_BLACK", "블랙 레더 토트백", ["종류는 숄더·로우백(이미지 토트백)"]),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "minimal_f_04": {
        "outer": ("O_RAM_OT", None, [LAYER]),
        "top": ("T_SWEAT_GRY", "화이트 무지 맨투맨", ["색상은 멜란지 라이트 그레이(이미지 화이트)"]),
        "bottom": ("B_SLACKS_W_NV", "네이비 크롭 와이드 슬랙스", None),
        "shoes": ("S_CONV", "화이트 캔버스 스니커즈", None),
        "bag": ("BAG_EASTPAK_CROSS", "네이비 크로스백", ["색상은 블랙(이미지 네이비)"]),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_JENNER", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_W22", None, None),
    },
    "minimal_f_05": {
        "outer": ("O_RAM_OT", "라이트그레이 무지 가디건", ["색상은 오트밀(이미지 라이트 그레이)"]),
        "top": ("T_TEE_WH", "화이트 티", None),
        "bottom": ("B_SLACKS_BLK", "블랙 스트레이트 슬랙스", None),
        "shoes": ("S_MSW_LOAFER_BLK", "블랙 레더 로퍼", None),
        "bag": ("BAG_CANVAS_TOTE", "베이지 캔버스 토트백", None),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    # ── minimal 남 ──
    "minimal_m_01": {
        "outer": ("O_NAVY_BLU", None, [LAYER]),
        "top": ("T_CREW_IV", "네이비 무지 니트", ["색상은 아이보리(이미지 네이비)"]),
        "bottom": ("B_SLACKS_GRY", "라이트그레이 와이드 슬랙스", ["실루엣은 테이퍼드(이미지 와이드)"]),
        "shoes": ("S_MS_LOAFER_DB", "다크브라운 레더 로퍼", None),
        "bag": ("BAG_EASTPAK_CROSS", None, None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "minimal_m_02": {
        "outer": ("O_RAM_OT", "아이보리 코튼 집업 가디건", [WOM, "집업이 아닌 단추 여밈"]),
        "top": ("T_TEE_WH", "화이트 티", None),
        "bottom": ("B_SLACKS_W_CHAR", "차콜 와이드 치노", ["종류는 슬랙스(이미지 치노)", WOM]),
        "shoes": ("S_CONV", "화이트 캔버스 스니커즈", None),
        "bag": ("BAG_CANVAS_TOTE", "베이지 캔버스 토트백", None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "minimal_m_03": {
        "outer": ("O_SINGLE_NV", "그레이 울 싱글 코트", ["색상은 네이비(이미지 그레이)"]),
        "top": ("T_TURTLE_BLK", "블랙 파인니트 터틀넥", None),
        "bottom": ("B_SLACKS_BLK", "블랙 스트레이트 슬랙스", None),
        "shoes": ("S_MIAMI_LOAFER", "블랙 레더 로퍼", None),
        "bag": ("BAG_EASTPAK_CROSS", "블랙 크로스백", None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "minimal_m_04": {
        "outer": ("O_NAVY_BLU", None, [LAYER]),
        "top": ("T_SWEAT_GRY", "그레이 멜란지 무지 맨투맨", None),
        "bottom": ("B_SLACKS_NV", "네이비 와이드 코튼 슬랙스", ["실루엣은 테이퍼드(이미지 와이드)"]),
        "shoes": ("S_NB530", "화이트 레더 스니커즈", None),
        "bag": ("BAG_CANVAS_TOTE", "네이비 캔버스 토트백", ["색상은 내추럴(이미지 네이비)"]),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_M30B", None, None),
    },
    "minimal_m_05": {
        "outer": ("O_CHAR_BLU", None, [LAYER]),
        "top": ("T_CREW_BEIGE", "스톤그레이 무지 니트", ["색상은 더스티 베이지(이미지 스톤그레이)"]),
        "bottom": ("B_SLACKS_BLK", "블랙 와이드 슬랙스", ["실루엣은 스트레이트(이미지 와이드)"]),
        "shoes": ("S_MIAMI_LOAFER", "블랙 레더 로퍼", None),
        "bag": ("BAG_EASTPAK_CROSS", "블랙 레더 메신저백", ["종류는 크로스바디(이미지 메신저백)"]),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_YUKI", "안경(시력교정) 착용", ["이미지는 안경 — 상품은 선글라스(안경 아님)"]), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    # ── business 여 ──
    "business_f_01": {
        "outer": ("O_RAM_NV", "차콜 니트 가디건", ["색상은 네이비(이미지 차콜)", WOM]),
        "top": ("T_SHIRT_WH", "화이트 칼라 셔츠", None),
        "bottom": ("B_SLACKS_W_NV", "네이비 와이드 슬랙스", None),
        "shoes": ("S_MSW_LOAFER_BR", "다크브라운 레더 로퍼", None),
        "bag": ("BAG_SQ_BLACK", "블랙 토트백", ["종류는 숄더·로우백(이미지 토트백)"]),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "business_f_02": {
        "outer": ("O_RAM_OT", "크림 트림 가디건", None),
        "top": ("T_SHIRT_WH", "라이트블루 셔츠", ["색상은 화이트(이미지 라이트블루)"]),
        "bottom": ("B_PLEATS_MIDI_CHAR", "그레이 미디 플리츠", ["색상은 차콜(이미지 그레이)"]),
        "shoes": ("S_MSW_LOAFER_BLK", "블랙 로퍼", None),
        "bag": ("BAG_POST_CREAM", "아이보리 탑핸들백", None),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "business_f_03": {
        "outer": ("O_RAM_OT", "라이트그레이 니트 가디건", ["색상은 오트밀(이미지 라이트 그레이)"]),
        "top": ("T_W_BLOUSE_IV", "화이트 칼라 블라우스", ["색상은 아이보리(이미지 화이트)"]),
        "bottom": ("B_SLACKS_W_CHAR", "차콜 와이드 슬랙스", None),
        "shoes": ("S_MSW_LOAFER_BLK", "블랙 레더 로퍼", None),
        "bag": ("BAG_POST_CREAM", "크림 크로스백", None),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_JENNER", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "business_f_04": {
        "outer": ("O_RAM_NV", "네이비 금장 가디건", None),
        "top": ("T_SHIRT_WH", "화이트 셔츠", None),
        "bottom": ("B_PLEATS_MIDI_CHAR", "베이지/네이비 체크 미디 플리츠", ["패턴은 단색(이미지 체크)", "색상은 차콜(이미지 베이지/네이비)"]),
        "shoes": ("S_MSW_LOAFER_BLK", "블랙 로퍼", None),
        "bag": ("BAG_SQ_BLACK", "블랙 토트백", ["종류는 숄더·로우백(이미지 토트백)"]),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "business_f_05": {
        "outer": ("O_RAM_SKY", "스카이블루 니트 가디건", None),
        "top": ("T_SHIRT_WH", "화이트 셔츠", None),
        "bottom": ("B_PLEATS_MIDI_CHAR", "그레이 미디 플리츠", ["색상은 차콜(이미지 그레이)"]),
        "shoes": ("S_MSW_LOAFER_BLK", "블랙 로퍼", None),
        "bag": ("BAG_SQ_BLACK", "네이비 숄더백", ["색상은 블랙(이미지 네이비)"]),
        "accessory": ("ACC_HAIRPIN", "리본 헤어밴드", ["상품은 헤어핀 세트(이미지 헤어밴드)"]), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_W22", None, None),
    },
    # ── business 남 ──
    "business_m_01": {
        "outer": ("O_RAM_NV", "네이비 니트 가디건", [WOM]),
        "top": ("T_SHIRT_WH", "화이트 칼라 셔츠", None),
        "bottom": ("B_SLACKS_CHAR_W", "차콜 와이드 슬랙스", ["실루엣은 스트레이트(이미지 와이드)"]),
        "shoes": ("S_MS_LOAFER_DB", "다크브라운 레더 로퍼", None),
        "bag": ("BAG_SQ_BLACK", "네이비 토트백", ["종류는 숄더·로우백(이미지 토트백)", "색상은 블랙(이미지 네이비)"]),
        "accessory": ("ACC_MTP1374", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "business_m_02": {
        "outer": ("O_RAM_OT", "그레이 니트 가디건", ["색상은 오트밀(이미지 그레이)", WOM]),
        "top": ("T_SHIRT_WH", "화이트 칼라 셔츠", None),
        "bottom": ("B_SLACKS_NV", "네이비 와이드 슬랙스", ["실루엣은 테이퍼드(이미지 와이드)"]),
        "shoes": ("S_MIAMI_LOAFER", "블랙 레더 로퍼", None),
        "bag": ("BAG_CANVAS_TOTE", "블랙 캔버스 토트백", ["색상은 내추럴(이미지 블랙)"]),
        "accessory": ("ACC_MTP1374", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "business_m_03": {
        "outer": ("T_W_VEST_IV", "차콜 니트 조끼", ["색상은 아이보리(이미지 차콜)", WOM]),
        "top": ("T_SHIRT_WH", "라이트블루 칼라 셔츠", ["색상은 화이트(이미지 라이트블루)"]),
        "bottom": ("B_SLACKS_BLK", "블랙 와이드 슬랙스", ["실루엣은 스트레이트(이미지 와이드)"]),
        "shoes": ("S_MIAMI_LOAFER", "블랙 레더 로퍼", None),
        "bag": ("BAG_CANVAS_TOTE", "그레이 울 토트백", ["소재는 캔버스(이미지 울)", "색상은 내추럴(이미지 그레이)"]),
        "accessory": ("ACC_MTP1374", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "business_m_04": {
        "outer": ("O_RAM_OT", "오트밀 니트 가디건", [WOM]),
        "top": ("T_SHIRT_WH", "화이트 칼라 셔츠", None),
        "bottom": ("B_SLACKS_LB", "카키 와이드 슬랙스", ["색상은 라이트 베이지(이미지 카키)", "실루엣은 테이퍼드(이미지 와이드)"]),
        "shoes": ("S_MS_LOAFER_DB", "다크브라운 레더 로퍼", None),
        "bag": ("BAG_EASTPAK_CROSS", "다크브라운 크로스 새들백", ["종류는 크로스바디(이미지 새들백)", "색상은 블랙(이미지 다크브라운)"]),
        "accessory": ("ACC_MTP1303", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_M30B", None, None),
    },
    "business_m_05": {
        "outer": ("O_RAM_NV", "네이비 케이블 가디건", [WOM, "케이블 패턴 아님"]),
        "top": ("T_SHIRT_WH", "화이트 칼라 셔츠", None),
        "bottom": ("B_SLACKS_GRY", "그레이 와이드 슬랙스", ["실루엣은 테이퍼드(이미지 와이드)"]),
        "shoes": ("S_MIAMI_LOAFER", "블랙 레더 로퍼", None),
        "bag": ("BAG_SQ_BLACK", "네이비 숄더백", ["색상은 블랙(이미지 네이비)"]),
        "accessory": ("ACC_MTP1374", None, None), "sunglasses": ("SG_ASTER", "안경(시력교정) 착용", ["이미지는 안경 — 상품은 선글라스(안경 아님)"]), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    # ── classic 여 ──
    "classic_f_01": {
        "outer": ("O_RAM_NV", "네이비/크림 니트 가디건", None),
        "top": ("T_SHIRT_WH", "화이트 셔츠", None),
        "bottom": ("B_PLEATS_MIDI_BLK", "네이비 체크 플리츠 스커트", ["패턴은 단색(이미지 체크)", "색상은 블랙(이미지 네이비)"]),
        "shoes": ("S_MSW_LOAFER_BR", "다크브라운 로퍼", None),
        "bag": ("BAG_CANVAS_TOTE", "베이지 캔버스 토트백", None),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "classic_f_02": {
        "outer": ("T_W_VEST_IV", "네이비·크림 아가일 니트 베스트", ["패턴은 무지(이미지 아가일)", "색상은 아이보리(이미지 네이비·크림)"]),
        "top": ("T_SHIRT_WH", "화이트 스트라이프 셔츠", ["패턴은 무지(이미지 스트라이프)"]),
        "bottom": ("B_PLEATS_MIDI_BLK", "네이비 타탄 미디 플리츠", ["패턴은 단색(이미지 타탄)", "색상은 블랙(이미지 네이비)"]),
        "shoes": ("S_MSW_LOAFER_BR", "다크브라운 로퍼", None),
        "bag": ("BAG_ALICE_BROWN", "브라운 새들백", ["종류는 호보·크로스백(이미지 새들백)"]),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "classic_f_03": {
        "outer": ("O_RAM_OT", "크림 케이블 가디건", ["색상은 오트밀(이미지 크림)", "케이블 패턴 아님"]),
        "top": ("T_SHIRT_WH", "스트라이프 셔츠", ["패턴은 무지(이미지 스트라이프)"]),
        "bottom": ("B_CORD_MIDI_KHK", "브라운 체크 미디 플리츠", ["패턴은 무지(이미지 체크)", "소재는 코듀로이(이미지 플리츠)"]),
        "shoes": ("S_MSW_LOAFER_BR", "다크브라운 로퍼", None),
        "bag": ("BAG_OBLONG_BROWN", "탄 레더 숄더백", ["종류는 오블롱 숄더백", "색상은 마론(이미지 탄)"]),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "classic_f_04": {
        "outer": ("O_RAM_NV", None, [LAYER]),
        "top": ("T_CABLE_CR", "아이보리 케이블 니트(흰 셔츠 칼라·커프스 레이어드)", ["이미지의 흰 셔츠 칼라·커프스 레이어드 미포함"]),
        "bottom": ("B_PLEATS_LONG_BLK", "네이비 플리츠 롱스커트", ["색상은 블랙(이미지 네이비)"]),
        "shoes": ("S_MSW_LOAFER_BR", "다크브라운 로퍼", None),
        "bag": ("BAG_MONGSAK_TAN", "탄 레더 숄더백", None),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "classic_f_05": {
        "outer": ("O_RAM_OT", "포레스트 그린 케이블 가디건", ["색상은 오트밀(이미지 포레스트 그린)", "케이블 패턴 아님"]),
        "top": ("T_SHIRT_WH", "크림 스트라이프 셔츠", ["패턴은 무지(이미지 스트라이프)"]),
        "bottom": ("B_CORD_MIDI_CR", "베이지 타탄 미디", ["패턴은 무지(이미지 타탄)", "소재는 코듀로이(이미지 타탄)"]),
        "shoes": ("S_MSW_LOAFER_BR", "다크브라운 로퍼", None),
        "bag": ("BAG_POST_CREAM", "베이지 토트백", None),
        "accessory": ("ACC_HAIRPIN", "리본 헤어밴드", ["상품은 헤어핀 세트(이미지 리본 헤어밴드)"]), "sunglasses": ("SG_JENNER", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_W22", None, None),
    },
    # ── classic 남 ──
    "classic_m_01": {
        "outer": ("O_NAVY_BLU", None, [LAYER]),
        "top": ("T_CABLE_CR", "네이비 케이블 니트(+스트라이프 셔츠 레이어드)", ["이미지의 스트라이프 셔츠 레이어드 미포함", "색상은 크림(이미지 네이비)"]),
        "bottom": ("B_SLACKS_LB", "베이지 와이드 치노", ["종류는 슬랙스(이미지 치노)", "실루엣은 테이퍼드(이미지 와이드)"]),
        "shoes": ("S_MS_LOAFER_DB", "다크브라운 로퍼", None),
        "bag": ("BAG_OBLONG_BROWN", "브라운 레더 메신저백", ["종류는 숄더백(이미지 메신저백)"]),
        "accessory": ("ACC_MTP1374", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "classic_m_02": {
        "outer": ("T_W_VEST_IV", "아가일 니트 베스트", ["패턴은 무지(이미지 아가일)", "색상은 아이보리(이미지 네이비·크림)", WOM]),
        "top": ("T_SHIRT_WH", "블루 스트라이프 셔츠", ["색상·패턴은 화이트 무지(이미지 블루 스트라이프)"]),
        "bottom": ("B_SLACKS_LB", "카키 스트레이트 치노", ["종류는 슬랙스(이미지 치노)", "색상은 라이트 베이지(이미지 카키)"]),
        "shoes": ("S_MS_LOAFER_DB", "다크브라운 로퍼", None),
        "bag": ("BAG_EASTPAK_PACK", "네이비 캔버스 책가방", ["색상은 블랙(이미지 네이비)"]),
        "accessory": ("ACC_MTP1374", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_M30", None, None),
    },
    "classic_m_03": {
        "outer": ("O_CHAR_BLU", None, [LAYER]),
        "top": ("T_CABLE_CR", "크림 케이블 니트(+스트라이프 셔츠 레이어드)", ["이미지의 스트라이프 셔츠 레이어드 미포함"]),
        "bottom": ("B_SLACKS_CHAR_W", "차콜 스트레이트 치노", ["종류는 슬랙스(이미지 치노)"]),
        "shoes": ("S_MS_LOAFER_DB", "다크브라운 로퍼", None),
        "bag": ("BAG_OBLONG_BROWN", "브라운 레더 새들백", ["종류는 숄더백(이미지 새들백)"]),
        "accessory": ("ACC_MTP1374", None, None), "sunglasses": ("SG_ASTER", "안경(시력교정) 착용", ["이미지는 안경 — 상품은 선글라스(안경 아님)"]), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "classic_m_04": {
        "outer": ("O_RAM_NV", "네이비 케이블 가디건", [WOM, "케이블 패턴 아님"]),
        "top": ("T_SHIRT_WH", "화이트 칼라 셔츠", None),
        "bottom": ("B_SLACKS_LB", "베이지 치노", ["종류는 슬랙스(이미지 치노)", "실루엣은 테이퍼드(이미지 스트레이트)"]),
        "shoes": ("S_MS_LOAFER_DB", "다크브라운 로퍼", None),
        "bag": ("BAG_OBLONG_BROWN", "브라운 레더 숄더백", None),
        "accessory": ("ACC_MTP1303", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_M30", None, None),
    },
    "classic_m_05": {
        "outer": ("O_RAM_NV", "네이비·크림 아가일 가디건", [WOM, "패턴은 무지(이미지 아가일)"]),
        "top": ("T_SHIRT_WH", "화이트 셔츠", None),
        "bottom": ("B_SLACKS_LB", "카키 와이드 치노", ["종류는 슬랙스(이미지 치노)", "색상은 라이트 베이지(이미지 카키)", "실루엣은 테이퍼드(이미지 와이드)"]),
        "shoes": ("S_MS_LOAFER_DB", "다크브라운 로퍼", None),
        "bag": ("BAG_OBLONG_BROWN", "브라운 레더 토트백", ["종류는 오블롱 숄더백(이미지 토트백)"]),
        "accessory": ("ACC_MTP1374", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    # ── 주말 나들이(gf) 여 ──
    "gf_f_01": {
        "outer": ("O_TWEED_CR", "크림 크롭 트위드 자켓", None),
        "top": ("T_CREW_IV", "화이트 골지 니트", ["실루엣은 무지 크루넥(이미지 골지)"]),
        "bottom": ("B_PLEATS_MIDI_CHAR", "차콜 체크 미디", ["패턴은 단색(이미지 체크)"]),
        "shoes": ("S_MSW_LOAFER_BR", "다크브라운 로퍼", None),
        "bag": ("BAG_MONGSAK_TAN", "탄 레더 숄더백", None),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "gf_f_02": {
        "outer": ("O_NAVY_BLU", "연청 데님 자켓", ["소재는 울 블렌드(이미지 연청 데님)"]),
        "top": ("T_W_ESSENT_BC", "크림 니트", None),
        "bottom": ("B_PLEATS_MIDI_BLK", "네이비 코튼 미디", ["색상은 블랙(이미지 네이비)", "실루엣은 플리츠(이미지 코튼 미디)"]),
        "shoes": ("S_CONV", "화이트 캔버스 스니커즈", None),
        "bag": ("BAG_CANVAS_TOTE", "크림 캔버스 토트백", None),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "gf_f_03": {
        "outer": ("O_NAVY_BLU", "다크 데님 셔파카라 자켓", ["소재는 울 블렌드(이미지 데님)", "셔파카라 아님"]),
        "top": ("T_TURTLE_BLK", "버건디 니트", ["색상은 블랙(이미지 버건디)"]),
        "bottom": ("B_DENIM_W_DEEP", "블랙 스트레이트 데님", ["색상은 딥 인디고(이미지 블랙)"]),
        "shoes": ("S_AND_BOOT", "브라운 앵클부츠", None),
        "bag": ("BAG_MONGSAK_TAN", "탄 토트백", ["종류는 미니 바게트(이미지 토트백)"]),
        "accessory": ("ACC_BABYG", None, None), "sunglasses": ("SG_JENNER", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W23", None, None),
    },
    "gf_f_04": {
        "outer": ("O_TWEED_KHK", "라이트그레이 트위드 자켓", ["색상은 라이트 카키(이미지 라이트 그레이)"]),
        "top": ("T_TURTLE_BLK", "블랙 니트 탑", None),
        "bottom": ("B_PLEATS_MIDI_CHAR", "차콜 미디 플리츠", None),
        "shoes": ("S_MSW_LOAFER_BLK", "블랙 로퍼", None),
        "bag": ("BAG_POST_CREAM", "크림 토트백", None),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_W22", None, None),
    },
    "gf_f_05": {
        "outer": ("O_RAM_OT", "크림 골지 가디건", None),
        "top": ("T_W_BLOUSE_IV", "화이트 블라우스", ["색상은 아이보리(이미지 화이트)"]),
        "bottom": ("B_CORD_MIDI_KHK", "브라운 플레이드 미디", ["패턴은 무지(이미지 플레이드)", "소재는 코듀로이(이미지 플레이드)"]),
        "shoes": ("S_MSW_LOAFER_BR", "다크브라운 로퍼", None),
        "bag": ("BAG_ALICE_BROWN", "브라운 크로스백", None),
        "accessory": ("ACC_HAIRPIN", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_W22", None, None),
    },
    # ── 주말 나들이(bf) 남 ──
    "gf_m_01": {
        "outer": ("O_HOOD_PAD", "네이비 경량 패딩", ["색상은 블랙(이미지 네이비)"]),
        "top": ("T_CABLE_CR", "크림 케이블 니트", None),
        "bottom": ("B_DENIM_ST_MD", "블랙 스트레이트 데님", ["색상은 미디엄 인디고(이미지 블랙)"]),
        "shoes": ("S_NB530", "화이트 레더 스니커즈", None),
        "bag": ("BAG_EASTPAK_CROSS", "블랙 크로스백", None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "gf_m_02": {
        "outer": ("O_SUEDE_BOMBER", "캐러멜 코듀로이 자켓", ["소재는 스웨이드(이미지 코듀로이)", "색상은 브라운(이미지 캐러멜)"]),
        "top": ("T_CREW_IV", "크림 니트", None),
        "bottom": ("B_SLACKS_LB", "다크브라운 코듀로이 팬츠", ["종류는 슬랙스(이미지 코듀로이)", "색상은 라이트 베이지(이미지 다크브라운)"]),
        "shoes": ("S_NB2002R", "브라운/화이트 스니커즈", ["색상은 그레이(이미지 브라운/화이트)"]),
        "bag": ("BAG_CANVAS_TOTE", "탄 캔버스 토트백", None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "gf_m_03": {
        "outer": ("O_CHAR_BLU", None, [LAYER]),
        "top": ("T_TURTLE_BLK", "다크그린 니트(흰 티 밑단 레이어드)", ["색상은 블랙(이미지 다크그린)", "이미지의 흰 티 밑단 레이어드 미포함"]),
        "bottom": ("B_SLACKS_LB", "베이지 코듀로이 팬츠", ["종류는 슬랙스(이미지 코듀로이)", "색상은 라이트 베이지(이미지 베이지)"]),
        "shoes": ("S_NB530", "화이트 레더 스니커즈", None),
        "bag": ("BAG_EASTPAK_PACK", "블랙 백팩", None),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_ASTER", "안경(시력교정) 착용", ["이미지는 안경 — 상품은 선글라스(안경 아님)"]), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "gf_m_04": {
        "outer": ("O_NAVY_BLU", "셔파칼라 데님 자켓", ["소재는 울 블렌드(이미지 데님)", "셔파칼라 아님"]),
        "top": ("T_HOOD_GRY", "그레이 후드", None),
        "bottom": ("B_CARGO_W_SAGE", "올리브 코듀로이 팬츠", ["종류는 카고 팬츠(이미지 코듀로이)", "색상은 세이지(이미지 올리브)", WOM]),
        "shoes": ("S_NB530", "브라운 스웨이드 스니커즈", ["색상은 화이트/실버(이미지 브라운)"]),
        "bag": ("BAG_EASTPAK_PACK", "탄 캔버스 백팩", ["색상은 블랙(이미지 탄)"]),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_CLEAN", None, None), "belt": ("BELT_M30", None, None),
    },
    "gf_m_05": {
        "outer": ("O_RAM_NV", "보틀그린 바시티 가디건", ["색상은 네이비(이미지 보틀그린)", WOM]),
        "top": ("T_TEE_WH", "화이트 티", None),
        "bottom": ("B_DENIM_ST_MD", "다크 인디고 스트레이트 데님", None),
        "shoes": ("S_CONV", "화이트 캔버스 스니커즈", None),
        "bag": ("BAG_CANVAS_TOTE", "네이비 캔버스 토트백", ["색상은 내추럴(이미지 네이비)"]),
        "accessory": ("ACC_GSHOCK", None, None), "sunglasses": ("SG_CLAUDE", None, None), "perfume": ("PF_ATOPALM", None, None), "belt": ("BELT_M30B", None, None),
    },
}

# manifest concept → 사이트 컨셉 키 (남학생 주말 나들이 gf → bf: 사이트 남성 5번째 컨셉 표기)
def site_concept(manifest_concept, gender):
    if manifest_concept == "gf" and gender == "m":
        return "bf"
    return manifest_concept


def site_id(cut):
    return "t50_%s_%s_%02d" % (site_concept(cut["concept"], cut["gender"]), cut["gender"], cut["idx"])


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


CONCEPT_SENTENCE = {
    "daily": "편하게 움직이기 좋은 실루엣으로 등하교·학원·주말 외출에 두루 어울립니다.",
    "minimal": "무지 아이템 중심으로 짝을 맞춰 다른 옷과도 편하게 섞어 입기 좋습니다.",
    "business": "단정한 세미캐주얼 구성으로 학교 행사·발표·면접 준비에도 어울립니다.",
    "classic": "프레피 감성의 단정한 조합으로 단체 행사·가족 모임에도 잘 어울립니다.",
    "gf": "주말 나들이·카페·산책에 어울리는 밝고 단정한 조합입니다.",
    "bf": "주말 나들이·카페·산책에 어울리는 밝고 단정한 조합입니다.",
}


def make_cons(outfit, gender):
    bits = []
    if any(k in outfit for k in ("니트", "가디건", "맨투맨", "후드")):
        bits.append("니트·스웨트 소재는 보풀과 늘어남이 생기지 않게 접어서 보관하세요.")
    if "데님" in outfit:
        bits.append("데님은 첫 세탁 때 단독으로 세탁하고 물빠짐에 주의하세요.")
    if any(k in outfit for k in ("패딩", "퍼", "플리스")):
        bits.append("패딩·플리스는 세탁 시 보온재가 뭉칠 수 있어 관리표를 확인하세요.")
    if "코트" in outfit:
        bits.append("울 코트는 오염에 약해 드라이클리닝을 권장합니다.")
    if "코듀로이" in outfit:
        bits.append("코듀로이는 골이 눌리면 자국이 남으니 접어서 보관하세요.")
    if "스커트" in outfit or "미디" in outfit:
        bits.append("스커트는 계단·승하차 때 밟히지 않게 기장을 확인하고, 겨울에는 기모 타이즈로 보온을 더하세요.")
    if any(k in outfit for k in ("슬랙스", "치노", "팬츠")):
        bits.append("바지는 허리 밴딩과 실제 기장을 실측표에서 확인하세요.")
    if "로퍼" in outfit:
        bits.append("로퍼는 새 신발일 때 뒤꿈치가 쓸릴 수 있어 양말과 함께 길들이세요.")
    if "스니커즈" in outfit:
        bits.append("밝은 스니커즈는 오염에 약하니 가벼운 손세탁으로 관리하세요.")
    if "부츠" in outfit:
        bits.append("앵클부츠는 눈·비 오는 날 미끄럼에 주의하세요.")
    if not bits:
        bits.append("예상 가격은 확인 시점 기준이며 실제 판매가·재고는 판매처에서 확인하세요.")
    if gender == "m":
        bits.append("등하교에는 가방 끈을 양쪽으로 메어 어깨에 무리가 가지 않게 해 주세요.")
    else:
        bits.append("등하교에는 가방 무게를 분산해 어깨에 무리가 가지 않게 해 주세요.")
    return " ".join(bits[:3] + bits[-1:])


def _prune_extras(msgs, extras):
    out = []
    heads = [m.split(" ")[0] for m in msgs]
    for e in extras or []:
        if e == LAYER:
            continue
        if e.split(" ")[0] in heads:
            continue
        out.append(e)
    return out


def build_note(slot, desc, prod, extras):
    rv = p8.review_snippet(prod.get("note"))
    tail = (" · " + rv) if rv else ""
    layer = LAYER in (extras or [])
    extras = [e for e in (extras or []) if e != LAYER]
    extra_txt = (" · " + "; ".join(extras)) if extras else ""
    if desc is None:
        label = {"bag": "이미지에 가방 미노출", "accessory": "이미지에 악세서리 미노출",
                 "sunglasses": "이미지에 선글라스 미착용", "perfume": "이미지에 향수 미노출",
                 "belt": "이미지에 벨트 미노출", "outer": "이미지에는 아우터 미착용"}.get(slot, "이미지에 미노출")
        return "%s — 추가 옵션 · 실제 상품은 %s %s (%s)%s%s" % (
            label, prod["brand"], prod["model_name"], prod["color"], extra_txt, tail)
    if slot == "outer" and layer:
        return "이미지에는 아우터 미착용 — 레이어드용 추가 옵션 · 실제 상품은 %s %s (%s)%s%s" % (
            prod["brand"], prod["model_name"], prod["color"], extra_txt, tail)
    attr = p8.tokens_of(prod["model_name"] + " " + prod["color"])
    desc_t = p8.tokens_of(desc)
    msgs = [m for m in p8.diff_msgs(slot, desc_t, attr) if not re.match(r"^[^()]+ \(이미지", m)]
    if slot == "outer" and "후드" in desc and "후디드 스웨트셔츠" in prod["model_name"]:
        msgs = [m for m in msgs if not m.startswith("소재는")]
        msgs.insert(0, "집업이 아닌 풀오버 후디드 스웨트셔츠")
    extras2 = _prune_extras(msgs, extras)
    extra_txt = (" · " + "; ".join(extras2)) if extras2 else ""
    if msgs:
        diff = "근접 매칭(" + "; ".join(msgs) + ")"
    else:
        diff = "색상·소재·실루엣 근접 매칭"
    return "이미지는 %s — 실제 상품은 %s %s (%s) · %s%s%s" % (
        desc, prod["brand"], prod["model_name"], prod["color"], diff, extra_txt, tail)


def clean_location(bg):
    s = re.sub(r"\s*\([^)]*\)\s*", " ", str(bg or "")).strip()
    return re.sub(r"\s+", " ", s)


def make_palette_from_text(outfit):
    seq = []
    for piece in str(outfit).split("+"):
        seq += p8.ordered_colors(piece)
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
        if len(picked) < 3 and c not in picked:
            picked.append(c)
    return [[p8.COLOR_HEX[c], c] for c in picked[:3]]


def build_look(cut, pool):
    cid = site_id(cut)
    gender = cut["gender"]
    concept = site_concept(cut["concept"], gender)
    mp = CUT_MAP[cut["id"]]
    assert set(mp.keys()) == set(ALL9), (cut["id"], sorted(mp.keys()))
    items = {}
    for slot in ALL9:
        alias, desc, extras = mp[slot]
        prod = pool[alias]
        it = copy.deepcopy(prod)
        it["note"] = build_note(slot, desc, prod, extras or [])
        items[slot] = it
    items_ordered = {k: items[k] for k in ALL9}

    age = int(cut["age"])
    school = cut["school"]
    age_txt = "%d세 %s" % (age, school)
    loc = clean_location(cut["background"])
    concept_kr = CONCEPT_KR[concept]
    title = "10대 %s · %s %s" % (GENDER_FULL[gender], cut["title"], concept_kr)
    palette = make_palette_from_text(cut["outfit"])
    subtitle = " · ".join(p[1] for p in palette)
    tags = []
    for t in list(cut.get("tags") or []) + [concept_kr, loc]:
        if t and t not in tags:
            tags.append(t)
    h, w, top, bottom = AGE_MODEL_TEEN[(gender, age)]
    hh = int(hashlib.md5(cid.encode()).hexdigest(), 16)
    h2 = h + (hh % 3) - 1
    w2 = w + ((hh // 3) % 2)
    model_spec = "모델 기준 %dcm · %dkg · 상의 %s / 하의 %d" % (h2, w2, top, bottom)
    pros = ("%s 구성으로 %s에서 입기 좋은 %s %s의 %s 룩입니다. %s"
            % (cut["title"], loc, age_txt, GENDER_KR[gender], concept_kr, CONCEPT_SENTENCE[concept]))
    cons = make_cons(cut["outfit"], gender)
    style_note = ("%s %s. %s에서 %s 차림의 %s 룩입니다."
                  % (age_txt, GENDER_KR[gender], loc, cut["outfit"], concept_kr))
    verified_count = sum(1 for v in items_ordered.values() if v and v.get("link_verified"))
    look = {
        "id": cid,
        "title": title,
        "subtitle": subtitle,
        "age_group": "10대",
        "age": age_txt,
        "school": school,
        "gender": gender,
        "concept": concept,
        "season": "fw",
        "image": "/assets/lookbook/%s.jpg" % cid,
        "location": loc,
        "outfit_summary": cut["outfit"],
        "palette": palette,
        "tags": tags,
        "model_spec": model_spec,
        "fit_notes": {"pros": pros, "cons": cons},
        "style_note": style_note,
        "items": items_ordered,
        "item_count": sum(1 for x in items_ordered.values() if x),
        "verified_count": verified_count,
        "notes": P12_NOTES,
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
    assert all(items_ordered[k] for k in ALL9), cid
    return look


def main():
    cat = json.load(open(CAT, encoding="utf-8"))
    old_looks = list(cat["looks"])
    assert len(old_looks) == 241, len(old_looks)
    assert not any(l["id"].startswith("t50_") for l in old_looks)
    assert _sha(old_looks) == OLD241_SHA256, ("old241 sha mismatch", _sha(old_looks))
    assert _dir_sha(LB) == OLD241_IMGS_SHA256, "old 241 lookbook images changed"

    # 기존 풀 생성 + 별칭 해석
    raw_pool = collections.OrderedDict()
    for l in old_looks:
        for k, it in l["items"].items():
            if it:
                key = (it["brand"], it["model_name"], it["color"])
                raw_pool.setdefault(key, it)
    pool = {}
    for alias, key in ALIAS.items():
        assert key in raw_pool, ("alias not in pool", alias, key)
        pool[alias] = raw_pool[key]
    # 키즈·베이비 브랜드는 10대(중·고생)에게 쓰지 않는다
    for alias, prod in pool.items():
        assert not any(b in prod["brand"] for b in ("TOPTEN KIDS", "BEBE DE PINO", "NEW BALANCE KIDS")), (alias, prod["brand"])

    man = json.load(open(MAN_PATH, encoding="utf-8"))
    cuts = man["cuts"]
    assert len(cuts) == 50 and len({c["id"] for c in cuts}) == 50
    assert set(CUT_MAP.keys()) == {c["id"] for c in cuts}, (set(CUT_MAP) ^ {c["id"] for c in cuts})
    # 라운드로빈 교차 배치: idx 1..5 × (daily f, daily m, minimal f, minimal m, business f, business m, classic f, classic m, gf f, gf m)
    order_plan = []
    for idx in range(1, 6):
        for concept, g in (("daily", "f"), ("daily", "m"), ("minimal", "f"), ("minimal", "m"),
                           ("business", "f"), ("business", "m"), ("classic", "f"), ("classic", "m"),
                           ("gf", "f"), ("gf", "m")):
            order_plan.append((concept, g, idx))
    by_key = {(c["concept"], c["gender"], c["idx"]): c for c in cuts}
    ordered_cuts = [by_key[k] for k in order_plan]

    # 이미지 복사 (무손실 단순 복사)
    new_ids = [site_id(c) for c in ordered_cuts]
    if not DRY:
        for c, cid in zip(ordered_cuts, new_ids):
            src = os.path.join(IMG_SRC, c["id"] + ".jpg")
            dst = os.path.join(LB, cid + ".jpg")
            assert os.path.exists(src), src
            shutil.copyfile(src, dst)

    new_looks = [build_look(c, pool) for c in ordered_cuts]
    assert len(new_looks) == 50
    assert len(set(new_ids)) == 50

    for l in new_looks[:3] + new_looks[-2:]:
        print("[%s] %s" % (l["id"], l["title"]))
        print("   subtitle:", l["subtitle"], "| palette:", l["palette"])
        for slot in ALL9:
            it = l["items"][slot]
            print("   %-10s %s | %s (%s) %d원 | %s" % (slot, it["brand"], it["model_name"], it["color"], it["est_price_krw"], it["note"]))

    if DRY:
        print("DRY RUN — catalog not written")
        return

    # 기존 241룩 무변경 확인
    assert _sha(old_looks) == OLD241_SHA256
    d = dict(cat)
    d["looks"] = new_looks + old_looks
    after_old = d["looks"][50:]
    assert after_old == old_looks and _sha(after_old) == OLD241_SHA256
    assert _dir_sha(LB, skip_prefix="t50_") == OLD241_IMGS_SHA256, "old 241 images changed"
    d["meta"] = update_meta(cat["meta"], d["looks"], new_looks)

    with open(CAT, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    st = d["meta"]["stats"]
    print("WROTE", CAT)
    print("looks", len(d["looks"]), "women", sum(1 for l in d["looks"] if l["gender"] == "f"), "men", sum(1 for l in d["looks"] if l["gender"] == "m"))
    print("items", st)
    print("order head:", [l["id"] for l in d["looks"][:12]])


def update_meta(m, all_looks, new_looks):
    items = [v for l in all_looks for v in l["items"].values() if v]
    m = dict(m)
    m["version"] = "v5.4-phase12"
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
    m["lookbook_style"] = base + (" + Phase 12 v19 10대 50 cuts (중·고등학생 일상 사복 5컨셉×남·여×5컷 · "
                                  "데일리·미니멀·비즈니스·클래식·주말 나들이 · 2026-12-28) = 291 cuts")
    m["teen_note"] = ("10대 50컷은 14~17세 중·고등학생 일상 사복(정면/3·4 정면) AI 룩북이며, 상품은 기존 검증 풀에서 "
                      "학생에게 맞는 아이템만 매칭(키즈·베이비 브랜드 제외)하고 이미지와 다른 부분은 각 상품 note에 솔직히 기재합니다.")
    agc = collections.Counter(l["age_group"] for l in all_looks)
    m["phase12"] = {
        "built_at": "2026-12-28",
        "mode": "prepend (기존 241룩 보존 · 신규 10대 50컷을 카탈로그 맨 앞 0~49번에 추가)",
        "new_looks_count": len(new_looks),
        "women_looks": sum(1 for l in all_looks if l["gender"] == "f"),
        "men_looks": sum(1 for l in all_looks if l["gender"] == "m"),
        "age_group_after": {k: agc.get(k, 0) for k in ("키즈", "10대", "20대", "30대", "40대", "40대+")},
        "filter_10": agc.get("10대", 0),
        "concept_note": "여학생 5번째 컨셉 주말 나들이 = gf(여친룩), 남학생 5번째 컨셉 주말 나들이 = bf(남친룩) — 사이트 기존 남성 컨셉 표기",
        "source_images": "downloads/lookbook_teen_v2_50/jpg/{cut_id}.jpg (50장 · 800×1000 progressive JPEG · EXIF 0 · 무손실 단순 복사)",
        "image_spec": "800×1000 progressive JPEG · EXIF 0 · 184,939~199,784B",
        "product_pool": "기존 검증 풀(catalog_v3.json 241룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건. 키즈·베이비 브랜드(베베드피노·탑텐키즈·뉴발란스 키즈) 제외. 차이는 각 note에 솔직히 기재.",
        "freeze_note": "기존 241룩(이미지·제목·상품·엔트리)은 데이터 변경 0건 — 순서만 신규 50룩 뒤(50~290번)로 이동 · "
                       "old241 sha256 %s · old241 images sha256 %s." % (OLD241_SHA256, OLD241_IMGS_SHA256),
    }
    return m


if __name__ == "__main__":
    main()
