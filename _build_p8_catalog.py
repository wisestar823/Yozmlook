#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요즘룩 Phase 8 카탈로그 빌더 (v5.0 · 240룩 · v8 100컷 · 2026-12-27)
- 기존 140룩(이미지·제목·상품·엔트리)은 한 글자도 수정·삭제하지 않고, 맨 앞(0~99번)에 v8 100컷을 새로 추가한다.
  · 2030 여성 5컨셉 × 20컷 = 100컷 (daily · minimal · business · classic · gf)
  · idx 기준 라운드로빈 교차 배치: daily_01, minimal_01, business_01, classic_01, gf_01, daily_02, ...
  · 전체 240룩 (여 178 · 남 62) — 신규 룩 id 는 모두 `v8_` prefix (기존 id 와 겹치지 않음)
- 이미지: downloads/lookbook_v8/jpg/{concept}_{idx:02d}.jpg → assets/lookbook/v8_{concept}_{idx:02d}.jpg
  (800×1000 progressive · EXIF 0 · 무손실 단순 복사)
- 상품: 기존 검증 243종 풀(catalog_v3.json 내 기존 140룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건.
  skirt_type·컬러·계절·컨셉·소재가 가장 근접한 상품으로 스마트 매칭하고, 이미지와 다른 부분은 각 상품 note에 솔직히 기재.
"""
import collections
import copy
import hashlib
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(ROOT))
MAN_PATH = os.path.join(WS, 'downloads', 'lookbook_v8', 'manifest.json')
IMG_SRC = os.path.join(WS, 'downloads', 'lookbook_v8', 'jpg')
CAT = os.path.join(ROOT, 'assets', 'catalog_v3.json')
LB = os.path.join(ROOT, 'assets', 'lookbook')

DRY = '--dry' in sys.argv
OLD140_SHA256 = '38f2dcab4cd8e6722edb671dd51bbeea03e27e22e2b84b26bcb536a98c6d713a'
CONCEPTS = ['daily', 'minimal', 'business', 'classic', 'gf']
CONCEPT_LABEL = {'daily': '데일리', 'minimal': '미니멀', 'business': '비즈니스', 'classic': '클래식', 'gf': '여친룩'}
CORE = ['outer', 'top', 'bottom', 'shoes']
OPT5 = ['accessory', 'sunglasses', 'bag', 'perfume', 'belt']
AGE_GROUP = {'20대 초반': '20대', '20대 중반': '20대', '20대 후반': '20대',
             '30대 초반': '30대', '30대 중반': '30대', '30대 후반': '30대'}
AGE_MODEL = {  # 기준 모델(참고 비율 · 가상) — 키·몸무게·상의/하의
    '20대 초반': (164, 46, 'S', 25), '20대 중반': (165, 47, 'S', 25), '20대 후반': (166, 48, 'S', 26),
    '30대 초반': (167, 49, 'S', 26), '30대 중반': (168, 50, 'M', 27), '30대 후반': (167, 50, 'M', 27),
}

# ── 한글 조사 ────────────────────────────────────────────────────────────────
def _batchim(word):
    ch = str(word).strip()[-1:]
    if not ch:
        return False
    c = ord(ch)
    if 0xAC00 <= c <= 0xD7A3:
        return (c - 0xAC00) % 28 != 0
    return False


def josa(word, with_b, without_b):
    return str(word) + (with_b if _batchim(word) else without_b)


# ── 토큰 사전 (색·소재·실루엣·길이·종류) ─────────────────────────────────────────
COLOR_LEX = [
    ('블랙', r'블랙'), ('차콜', r'차콜|챠콜'), ('미드그레이', r'미드\s*그레이'), ('다크그레이', r'(?:다크|딥)\s*그레이'),
    ('멜란지', r'멜란지'), ('그레이', r'그레이'), ('오프화이트', r'오프화이트'), ('화이트', r'화이트'),
    ('아이보리', r'아이보리'), ('크림', r'크림'), ('오트밀', r'오트밀'), ('베이지', r'베이지'),
    ('카멜', r'카멜'), ('다크브라운', r'다크\s*브라운'), ('브라운', r'브라운'), ('탄', r'탄(?=\s|$)'),
    ('토프', r'토프'), ('모카', r'모카'), ('버건디', r'버건디'), ('와인', r'와인'), ('레드', r'레드'),
    ('핑크', r'핑크'), ('라벤더', r'라벤더'), ('스카이블루', r'스카이\s*블루'), ('네이비', r'네이비'),
    ('블루', r'블루'), ('딥인디고', r'딥\s*인디고'), ('인디고', r'인디고'), ('세이지', r'세이지'),
    ('올리브', r'올리브'), ('딥그린', r'딥\s*그린'), ('버터', r'버터'), ('옐로우', r'옐로우'),
    ('골드', r'골드'), ('펄', r'펄'), ('실버', r'실버'),
]
COLORS = {c for c, _ in COLOR_LEX}
COLOR_FAMILY = {
    '블랙': 'black', '차콜': 'black',
    '그레이': 'gray', '미드그레이': 'gray', '다크그레이': 'gray', '멜란지': 'gray',
    '화이트': 'white', '오프화이트': 'white', '아이보리': 'white', '크림': 'white', '펄': 'white',
    '베이지': 'beige', '오트밀': 'beige', '카멜': 'beige', '버터': 'beige', '골드': 'gold', '실버': 'silver',
    '브라운': 'brown', '다크브라운': 'brown', '탄': 'brown', '토프': 'brown', '모카': 'brown',
    '네이비': 'blue', '블루': 'blue', '스카이블루': 'blue', '인디고': 'blue', '딥인디고': 'blue',
    '버건디': 'red', '와인': 'red', '레드': 'red', '핑크': 'red',
    '세이지': 'green', '올리브': 'green', '딥그린': 'green',
}
COLOR_HEX = {
    '블랙': '#141414', '차콜': '#3b3c40', '다크그레이': '#4a4b4f', '그레이': '#8a8c90', '미드그레이': '#7c7f85',
    '멜란지': '#9a9da0', '화이트': '#f2f0ea', '오프화이트': '#ece9e2', '아이보리': '#f0e8d6', '크림': '#efe6d5',
    '오트밀': '#d6c7ad', '베이지': '#d8c3a5', '카멜': '#c49a6c', '브라운': '#6b4a36', '다크브라운': '#4b3224',
    '탄': '#c2a07a', '토프': '#8a7a6a', '모카': '#7a5c4a', '버건디': '#6d1f2b', '와인': '#5a1f2c',
    '레드': '#a8202b', '핑크': '#e7a6b4', '라벤더': '#b8a6d9', '스카이블루': '#a9cbe8', '네이비': '#1f2a44',
    '블루': '#3d5a80', '인디고': '#2f4163', '딥인디고': '#25324d', '세이지': '#9caf88', '올리브': '#5b5a3a',
    '딥그린': '#2f4a3c', '버터': '#e6cf8b', '옐로우': '#e8cf6a', '골드': '#b8964a', '펄': '#eee9df', '실버': '#b8bcc2',
}

LEX_RAW = [
    ('미니', r'미니'), ('미디', r'미디'), ('롱', r'롱'), ('맥시', r'맥시'),
    ('숏', r'숏'), ('하프', r'하프'), ('크롭', r'크롭'), ('오버사이즈', r'오버사이즈'),
    ('하프집', r'하프집'), ('앵클', r'앵클'), ('니하이', r'니하이'), ('미들', r'미들'),
    ('H라인', r'h\s*라인'), ('A라인', r'a\s*라인'), ('펜슬', r'펜슬'), ('플리츠', r'플리츠'),
    ('머메이드', r'머메이드'), ('랩', r'랩'), ('슬릿', r'슬릿'), ('플레어', r'플레어'),
    ('스트레이트', r'스트레이트'), ('슬림', r'슬림'), ('와이드', r'와이드'), ('테이퍼드', r'테이퍼드'),
    ('벨티드', r'벨티드'), ('하이웨스트', r'하이\s*웨이스트'), ('핀턱', r'핀\s*턱'), ('바이어스컷', r'바이어스컷'),
    ('더블', r'더블'), ('싱글', r'싱글'), ('체스터', r'체스터'), ('발마칸', r'발마칸'),
    ('부츠컷', r'부츠\s*컷'), ('오프숄더', r'오프\s*숄더'), ('레이어드', r'레이어드'),
    ('무스탕', r'무스탕'), ('봄버', r'봄버'), ('보머', r'보머'), ('터틀넥', r'터틀\s*넥|터틀넥'),
    ('크루넥', r'크루\s*넥|크루넥'), ('라운드넥', r'라운드\s*넥|라운드넥'), ('스퀘어넥', r'스퀘어\s*넥'),
    ('데님', r'데님'), ('트위드', r'트위드'), ('코듀로이', r'코듀로이'), ('레더', r'레더'),
    ('새틴', r'새틴'), ('니트', r'니트'), ('케이블', r'케이블'), ('리브', r'리브'), ('캐시미어', r'캐시미어'),
    ('울', r'울'), ('시어', r'시어(?!링)'), ('튤', r'튤'), ('벨벳', r'벨벳'), ('스웨이드', r'스웨이드'),
    ('나일론', r'나일론'), ('퀼팅', r'퀼팅'), ('시어링', r'시어링'), ('푸퍼', r'푸퍼'), ('패딩', r'패딩'),
    ('실크', r'실크'), ('블라우스', r'블라우스'), ('셔츠', r'셔츠'), ('플리스', r'플리스'), ('골지', r'골지'),
    ('가디건', r'가디건|카디건'), ('블레이저', r'블레이저'), ('자켓', r'자켓|재킷'), ('코트', r'코트'),
    ('트렌치', r'트렌치'), ('베스트', r'베스트'), ('원피스', r'원피스'), ('스웨트셔츠', r'스웨트셔츠'),
    ('후드', r'후드'), ('폴로', r'폴로'), ('슬립', r'슬립'), ('앙고라', r'앙고라'), ('체크', r'체크'),
    ('스트라이프', r'스트라이프'), ('옥스포드', r'옥스포드'), ('더블페이스', r'더블페이스'), ('테일러드', r'테일러드'),
    ('스커트', r'스커트'), ('슬랙스', r'슬랙스'), ('팬츠', r'팬츠'),
    ('부츠', r'부츠'), ('첼시', r'첼시'), ('펌프스', r'펌프스'), ('스틸레토', r'스틸레토'),
    ('로퍼', r'로퍼'), ('메리제인', r'메리제인'), ('더비', r'더비'), ('스니커즈', r'스니커즈'),
    ('슬립온', r'슬립온'), ('어그', r'어그'), ('레인', r'레인'), ('힐', r'힐'),
    ('토트', r'토트'), ('숄더', r'숄더'), ('크로스', r'크로스'), ('호보', r'호보'), ('백팩', r'백팩'),
    ('바게트', r'바게트'), ('브리프', r'브리프'),
    ('귀걸이', r'귀걸이'), ('목걸이', r'목걸이'), ('팔찌', r'팔찌'), ('스카프', r'스카프'), ('머플러', r'머플러'),
    ('비니', r'비니'), ('헤어핀', r'헤어핀'), ('베레모', r'베레모'), ('시계', r'시계'),
] + COLOR_LEX
LEX = [(c, re.compile(p)) for c, p in LEX_RAW]
COLOR_PATS = [(c, re.compile(p)) for c, p in COLOR_LEX]

LEN = {'미니', '미디', '롱', '맥시', '숏', '하프', '크롭', '앵클', '니하이', '미들'}
SIL = {'H라인', 'A라인', '펜슬', '플리츠', '머메이드', '랩', '슬릿', '플레어', '스트레이트', '슬림', '와이드',
       '테이퍼드', '벨티드', '하이웨스트', '핀턱', '바이어스컷', '더블', '싱글', '체스터', '발마칸', '부츠컷',
       '오버사이즈', '하프집', '오프숄더', '레이어드', '터틀넥', '크루넥', '라운드넥', '스퀘어넥'}
MAT = {'데님', '트위드', '코듀로이', '레더', '새틴', '니트', '케이블', '리브', '캐시미어', '울', '시어', '튤',
       '벨벳', '스웨이드', '나일론', '퀼팅', '시어링', '푸퍼', '패딩', '실크', '블라우스', '셔츠', '플리스',
       '골지', '가디건', '블레이저', '자켓', '코트', '트렌치', '베스트', '원피스', '스웨트셔츠', '후드', '폴로',
       '슬립', '앙고라', '체크', '스트라이프', '더블페이스', '테일러드', '무스탕', '봄버', '보머', '옥스포드'}
SHOES_TYPE = {'부츠', '첼시', '펌프스', '스틸레토', '로퍼', '메리제인', '더비', '옥스포드', '스니커즈', '슬립온', '어그', '레인'}
SHOES_MOD = {'힐'}
BAG_TYPE = {'토트', '숄더', '크로스', '호보', '미니', '백팩', '바게트', '브리프'}
ACC_TYPE = {'귀걸이', '목걸이', '팔찌', '스카프', '머플러', '비니', '헤어핀', '베레모', '시계'}


def tokens_of(text):
    t = str(text or '').lower()
    out = set()
    for canon, rx in LEX:
        if rx.search(t):
            out.add(canon)
    return out


def ordered_colors(text):
    t = str(text or '').lower()
    hits = []
    for canon, rx in COLOR_PATS:
        for m in rx.finditer(t):
            hits.append((m.start(), canon))
    hits.sort()
    out = []
    for _, c in hits:
        if c not in out:
            out.append(c)
    return out


CAT_TOKENS = {'스커트', '슬랙스', '팬츠'}
# 상품에 있으나 이미지 설명에 없으면 감점하는 '두드러진 종류' 토큰 (원피스·베스트·스포츠웨어 등)
SALIENT_PENALTY = {'원피스': 3.0, '베스트': 2.5, '레인': 2.0, '스니커즈': 3.0, '어그': 3.0, '브리프': 2.5,
                   '백팩': 2.5, '스웨트셔츠': 2.0, '후드': 2.0, '플리스': 2.0, '슬립온': 2.0,
                   '옥스포드': 1.5, '더비': 1.0, '폴로': 1.5}


def slot_weight(slot, tok):
    if slot == 'bottom':
        if tok in SIL:
            return 3.0
        if tok in LEN:
            return 3.0
        if tok in MAT:
            return 2.6
        if tok in COLORS:
            return 2.2
        if tok in CAT_TOKENS:
            return 2.0
        return 0.0
    if slot == 'outer':
        if tok in MAT:
            return 3.0
        if tok in LEN:
            return 2.6
        if tok in SIL:
            return 2.0
        if tok in COLORS:
            return 2.0
        return 0.0
    if slot == 'top':
        if tok in MAT:
            return 3.0
        if tok in SIL:
            return 3.0
        if tok in COLORS:
            return 1.8
        if tok in LEN:
            return 0.8
        return 0.0
    if slot == 'shoes':
        if tok in SHOES_TYPE:
            return 4.0
        if tok in SHOES_MOD:
            return 0.8
        if tok in COLORS:
            return 2.4
        if tok in LEN:
            return 1.4
        if tok in MAT:
            return 1.2
        return 0.0
    if slot == 'bag':
        if tok in BAG_TYPE:
            return 3.0
        if tok in COLORS:
            return 2.4
        if tok in MAT:
            return 1.0
        return 0.0
    if slot == 'accessory':
        if tok in ACC_TYPE:
            return 3.5
        if tok in COLORS:
            return 1.0
        if tok in MAT:
            return 0.5
        return 0.0
    return 0.0


def match_score(slot, desc, attr):
    s = 0.0
    for t in desc:
        w = slot_weight(slot, t)
        if w and t in attr:
            s += w
    for t in desc & COLORS:
        if t not in attr:
            fam = COLOR_FAMILY.get(t)
            if fam and any(COLOR_FAMILY.get(a) == fam for a in (attr & COLORS)):
                s += 0.6
    return s


# ── 상품 풀 (기존 140룩의 검증 상품 243종) ─────────────────────────────────────
def build_pool(old_looks):
    slot = collections.defaultdict(dict)
    for l in old_looks:
        for k, it in l['items'].items():
            if it:
                key = (it['brand'], it['model_name'], it.get('color'))
                slot[k].setdefault(key, it)
    pool = {}
    for k in CORE + OPT5:
        pool[k] = [v[1] for v in sorted(slot[k].items(), key=lambda x: (x[0][0], x[0][1], str(x[0][2])))]
    return pool


# ── 상품 속성(스마트 매칭용 · 인덱스는 풀 정렬 순서) ─────────────────────────────
# 각 항목: (토큰 set, 'm' 이면 남성 라인 페널티)
BOTTOM_ATTR = [
    ({'트위드', 'H라인', '미디', '슬릿', '블랙'}, None),                # 0 320쇼룸 Tweed H-Line Back Slit
    ({'울', '슬랙스', '스트레이트', '차콜', '그레이'}, 'm'),            # 1 MS 스트레이트 울 슬랙스
    ({'데님', '팬츠', '스트레이트', '라이트인디고'}, 'm'),            # 2
    ({'데님', '팬츠', '스트레이트', '인디고'}, 'm'),                 # 3
    ({'슬랙스', '스트레이트', '블랙'}, 'm'),                          # 4
    ({'데님', '팬츠', '와이드', '라이트인디고'}, 'm'),               # 5
    ({'울', '슬랙스', '테이퍼드', '네이비'}, 'm'),                     # 6
    ({'울', '슬랙스', '테이퍼드', '그레이'}, 'm'),                     # 7
    ({'슬랙스', '테이퍼드', '베이지'}, 'm'),                          # 8
    None,                                                           # 9 타이즈
    ({'데님', '미디', '인디고'}, None),                               # 10 MSW 데님 미디
    ({'맥시', '브라운'}, None),                                      # 11 MSW 맥시 다크브라운
    ({'미니', '블랙'}, None),                                        # 12 MSW 베이식 미니 블랙
    ({'벨벳', '미디', '블랙'}, None),                                 # 13 MSW 벨베틴 미디 블랙
    ({'데님', '팬츠', '부츠컷', '인디고', '딥인디고'}, None),         # 14 MSW 부츠컷 데님
    ({'데님', '팬츠', '스트레이트', '인디고', '딥인디고'}, None),     # 15 MSW 스트레이트 데님 딥인디고
    ({'데님', '팬츠', '스트레이트', '라이트인디고'}, None),           # 16 MSW 스트레이트 데님 라이트인디고
    ({'슬랙스', '스트레이트', '네이비'}, None),                        # 17 MSW 스트레이트 슬랙스 네이비
    ({'슬랙스', '스트레이트', '브라운'}, None),                        # 18 MSW 스트레이트 슬랙스 카키브라운
    ({'슬랙스', '스트레이트', '슬림', '브라운'}, None),                 # 19 MSW 슬림 스트레이트 슬랙스 라이트브라운
    ({'슬랙스', '스트레이트', '슬림', '크림', '아이보리'}, None),       # 20 MSW 슬림 스트레이트 슬랙스 크림
    ({'플리츠', '롱', '그레이', '시어'}, None),                        # 21 MSW 시어 나일론 플리츠 롱
    ({'레더', 'A라인', '미니', '블랙'}, None),                         # 22 MSW 레더 미니 블랙
    ({'와이드', '세이지'}, None),                                     # 23 MSW 카고 세이지
    ({'슬랙스', '와이드', '크림', '아이보리'}, None),                   # 24 MSW 와이드 슬랙스 크림
    ({'코듀로이', '미디', 'A라인', '브라운'}, None),                    # 25 MSW 코듀로이 미디 카키브라운
    ({'코듀로이', '미디', 'A라인', '크림', '아이보리'}, None),          # 26 MSW 코듀로이 미디 크림
    ({'플리츠', '롱', '블랙'}, None),                                 # 27 MSW 플리츠 롱 블랙
    ({'플리츠', '미니', '네이비'}, None),                              # 28 MSW 플리츠 미니 네이비
    ({'플리츠', '미니', '블랙'}, None),                                # 29 MSW 플리츠 미니 블랙
    ({'플리츠', '미디', '블랙'}, None),                                # 30 MSW 플리츠 미디 블랙
    ({'슬랙스', '스트레이트', '그레이', '핀턱'}, None),                  # 31 MSW 핀턱 스트레이트 슬랙스 그레이
    ({'슬랙스', '와이드', '네이비', '하이웨스트'}, None),               # 32 MSW 하이웨스트 와이드 슬랙스 네이비
    ({'슬랙스', '와이드', '차콜', '그레이', '울'}, None),               # 33 MSW 속기모 와이드 슬랙스 차콜그레이
    None,                                                           # 34 키즈
    None,                                                           # 35 키즈
    ({'스웨이드', '벨티드', '미디', '카멜', 'A라인', '랩'}, None),       # 36 노이어 벨티드 미디 카멜
    ({'레더', 'H라인', '미디', '브라운', '슬릿'}, None),                # 37 논앤논 레더 슬릿 브라운
    ({'체크', '미니', '그레이', '펜슬'}, None),                         # 38 델리센트 셰퍼드 체크 미니
    ({'새틴', '미디', '롱', '슬릿', '랩', '브라운'}, None),             # 39 르반르꼬르 새틴 슬릿 모카
    ({'울', '맥시', '플레어', '그레이', '멜란지'}, None),               # 40 마조네 맥시 울 멜란지그레이
    ({'울', '슬랙스', '테이퍼드', '차콜', '그레이'}, 'm'),             # 41 무신사 스탠다드 울 원턱 테이퍼드
    ({'데님', '팬츠', '스트레이트', '인디고', '딥인디고'}, 'm'),      # 42 무신사 스탠다드 셀비지 데님
    ({'스웨이드', '미니', '브라운', 'A라인'}, None),                   # 43 스웨이드 미니 브라운
    ({'데님', 'A라인', '미니', '블랙', '차콜'}, None),                   # 44 데님 미니 워시드블랙
    ({'새틴', '롱', '아이보리', '슬립'}, None),                        # 45 새틴 롱 아이보리
    ({'코듀로이', '미니', '버건디', 'A라인'}, None),                    # 46 코듀로이 미니 버건디
    ({'데님', '팬츠', '와이드', '블랙'}, 'm'),                       # 47 세터 뉴트로 블랙 데님
    ({'플리츠', '미디', 'A라인', '차콜'}, None),                        # 48 썸플레이스 플리츠 미디 차콜
    ({'시어', '레이어드', '미디', '블랙', '튤'}, None),                 # 49 어다울 레이어드 미디 블랙
    ({'트위드', '미니', 'A라인', '블랙'}, None),                        # 50 어반드레스 트위드 미니 블랙
    ({'새틴', '롱', '블랙', '슬릿'}, None),                            # 51 카인더베이비 새틴 슬릿 롱 블랙
    ({'머메이드', '니트', '롱', '블랙'}, None),                        # 52 쿨시스 머메이드 롱 블랙
    ({'데님', '팬츠', '와이드', '그레이'}, 'm'),                     # 53 트릴리온 배럴 데님
    ({'울', '슬랙스', '와이드', '차콜'}, 'm'),                        # 54 파브레가 울 와이드 슬랙스 차콜
    ({'데님', '롱', '슬릿', '인디고'}, None),                         # 55 펜필드 슬릿 데님 인디고
]

OUTER_ATTR = [
    ({'카멜', '발마칸', '롱', '코트'}, 'm'),                           # 0 210에디트 남성 발마칸 롱 코트
    ({'올리브', '퀼팅', '자켓'}, None),                               # 1 BARBOUR 퀼티드 올리브
    None,                                                           # 2 키즈
    ({'블랙', '퍼퍼', '숏', '패딩', '자켓'}, 'm'),                    # 3 MS 다운 퍼퍼 숏 패딩
    ({'네이비', '싱글', '코트', '롱'}, 'm'),                          # 4 MS 데일리 싱글 코트 네이비
    ({'그레이', '차콜', '패딩', '숏', '퍼퍼', '자켓'}, 'm'),           # 5 MS 미니멀 다운 숏 패딩 그레이
    ({'블랙', '레더', '블루종', '자켓', '오버사이즈'}, 'm'),           # 6 MS 레더 블루종 블랙
    ({'네이비', '울', '블루종', '자켓'}, 'm'),                        # 7 MS 울 블루종 네이비
    ({'차콜', '그레이', '울', '블루종', '자켓'}, 'm'),                 # 8 MS 울 블루종 차콜
    ({'차콜', '그레이', '울', '숏', '하프', '발마칸', '코트', '오버사이즈'}, 'm'),  # 9 MS 쇼트 발마칸 차콜
    ({'차콜', '그레이', '캐시미어', '울', '체스터', '롱', '코트'}, 'm'),  # 10 MS 체스터필드 롱 코트 차콜
    ({'브라운', '캐시미어', '발마칸', '롱', '코트', '오버사이즈'}, 'm'),   # 11 MS 발마칸 코트 브라운
    ({'블랙', '캐시미어', '싱글', '롱', '코트', '오버사이즈'}, 'm'),     # 12 MS 싱글 코트 블랙
    ({'아이보리', '크림', '퍼퍼', '숏', '패딩', '자켓'}, None),         # 13 MSW 데일리 퍼퍼 숏 패딩 아이보리
    ({'네이비', '블루', '트위드', '자켓'}, None),                      # 14 MSW 트위드 재킷 블루
    ({'크림', '아이보리', '트위드', '자켓'}, None),                    # 15 MSW 트위드 재킷 크림
    ({'네이비', '울', '가디건'}, None),                               # 16 MSW 램스울 가디건 네이비
    ({'오트밀', '울', '가디건'}, None),                               # 17 MSW 램스울 가디건 오트밀
    ({'스카이블루', '블루', '울', '크롭', '가디건'}, None),             # 18 MSW 크롭 가디건 스카이블루
    ({'그레이', '블레이저'}, None),                                   # 19 MSW 베이식 블레이저 미디엄그레이
    ({'네이비', '블레이저', '오버사이즈'}, None),                      # 20 MSW 오버사이즈 블레이저 네이비
    ({'트위드', '울', '자켓', '카키', '베이지'}, None),                 # 21 MSW 부클 트위드 라이트카키
    ({'블랙', '트위드', '울', '자켓'}, None),                          # 22 MSW 테리 부클 트위드 블랙
    ({'네이비', '블레이저', '울'}, None),                              # 23 MSW 프레피 블레이저 네이비
    ({'오트밀', '베이지', '캐시미어', '더블', '체스터', '롱', '코트'}, None),  # 24 MSW 더블 체스터 롱 오트밀
    ({'카멜', '캐시미어', '발마칸', '롱', '코트'}, None),               # 25 MSW 발마칸 로브 카멜
    ({'베이지', '캐시미어', '체스터', '롱', '코트'}, None),            # 26 MSW 체스터 롱 베이지
    ({'카멜', '버터', '캐시미어', '벨티드', '맥시', '롱', '코트'}, None),  # 27 MSW 타이디 맥시 코트 버터
    ({'카멜', '캐시미어', '발마칸', '롱', '코트'}, None),               # 28 MSW 핸드메이드 발마칸 카멜
    ({'카키', '베이지', '캐시미어', '숏', '하프', '코트'}, None),       # 29 MSW 쇼트 맥 코트 라이트카키
    ({'오트밀', '베이지', '캐시미어', '숏', '하프', '코트'}, None),     # 30 MSW 쇼트 맥 코트 오트밀
    ({'블랙', '크롭', '블레이저'}, None),                              # 31 MSW 크롭 블레이저 블랙
    ({'블랙', '퀼팅', '베스트', '패딩'}, None),                        # 32 MSW 라이트 다운 베스트 블랙
    None,                                                           # 33 키즈
    ({'버건디', '시어링', '자켓'}, None),                              # 34 디키즈 시어링 버건디
    ({'차콜', '울', '벨티드', '하프', '코트'}, None),                   # 35 로제프란츠 벨티드 하프 코트
    ({'와인', '버건디', '벨티드', '하프', '코트'}, None),               # 36 마레몬떼 벨티드 하프코트 와인
    ({'차콜', '캐시미어', '발마칸', '하프', '코트', '오버사이즈'}, None),  # 37 마인드브릿지 발마칸 하프 차콜
    ({'크림', '벨티드', '하프', '패딩', '퍼퍼', '점퍼'}, None),         # 38 마인드브릿지 우먼 논퀼팅 벨티드 덕다운
    ({'블랙', '패딩', '자켓'}, None),                                 # 39 무드인사이드 경량 패딩 자켓
    ({'차콜', '그레이', '캐시미어', '더블', '하프', '코트'}, None),     # 40 오헤시오 더블 하프 코트 차콜
    ({'브라운', '스웨이드', '시어링', '하프', '코트'}, None),           # 41 한소희 리버서블 시어링 하프 코트
    ({'카멜', '스웨이드', '시어링', '크롭', '자켓'}, None),             # 42 시어링 크롭 자켓 카멜
    ({'와인', '버건디', '퍼퍼', '크롭', '숏', '패딩'}, None),           # 43 미니멀프로젝트 글로시 크롭 푸퍼 와인
    ({'브라운', '울', '더블', '하프', '코트'}, None),                   # 44 미레코 TULIP 더블 하프 브라운
    ({'차콜', '더블', '하프', '코트'}, None),                          # 45 미세키서울 후드 더블 코트 차콜
    ({'블랙', '차콜', '울', '더블', '숏', '크롭', '자켓'}, None),       # 46 미쏘 더블 숏자켓 블랙
    ({'차콜', '그레이', '울', '숏', '크롭', '하프', '코트'}, None),     # 47 미쏘 스탠카라 숏코트 그레이
    ({'브라운', '시어링', '무스탕', '자켓'}, None),                     # 48 배드블러드 시어링 무스탕 브라운
    ({'블랙', '퍼퍼', '숏', '패딩'}, None),                            # 49 오드스튜디오 글로시 푸퍼 블랙
    ({'올리브', '카키', '퍼퍼', '숏', '패딩'}, None),                   # 50 오드스튜디오 글로시 푸퍼 카키
    ({'브라운', '레더', '자켓'}, None),                                # 51 오우사 빈티지 레더 브라운
    ({'브라운', '스웨이드', '봄버', '자켓'}, None),                    # 52 트릴리온 스웨이드 봄버 브라운
    ({'네이비', '울', '하프', '코트'}, None),                          # 53 해브해드 시티 울 하프 코트 네이비
]

TOP_ATTR = [
    None,                                                           # 0 키즈
    ({'카멜', '울', '리브', '하프집', '니트'}, None),                  # 1 DUNST 하프집 리브 울 스웨터 카멜
    ({'다크그레이', '그레이', '캐시미어', '터틀넥', '니트'}, 'm'),      # 2 MS 캐시미어 100 터틀넥 다크그레이
    ({'베이지', '울', '크루넥', '니트'}, 'm'),                        # 3 MS 메리노 울 크루넥 더스티베이지
    ({'화이트', '셔츠'}, 'm'),                                       # 4 MS 베이식 드레스 셔츠 화이트
    ({'아이보리', '캐시미어', '크루넥', '니트'}, 'm'),                 # 5 MS 캐시미어 크루넥 아이보리
    ({'블랙', '캐시미어', '터틀넥', '니트'}, 'm'),                    # 6 MS 캐시미어 터틀넥 블랙
    ({'아이보리', '캐시미어', '터틀넥', '니트'}, 'm'),                 # 7 MS 캐시미어 터틀넥 아이보리
    ({'아이보리', '케이블', '니트', '폴로', '셔츠'}, 'm'),             # 8 MS 케이블 니티드 폴로 셔츠 아이보리
    ({'크림', '케이블', '크루넥', '니트'}, 'm'),                      # 9 MS 케이블 크루넥 크림
    ({'그레이', '멜란지', '스웨트셔츠', '오버사이즈'}, 'm'),           # 10 MS 헤비웨이트 스웨트셔츠
    ({'그레이', '멜란지', '후드', '스웨트셔츠'}, 'm'),                 # 11 MS 후디드 스웨트셔츠
    ({'블랙', '캐시미어', '터틀넥', '니트', '슬림'}, None),             # 12 MSW 캐시미어 100 터틀넥 블랙
    ({'아이보리', '캐시미어', '크루넥', '니트'}, None),                 # 13 MSW 캐시미어 100 크루넥 아이보리
    ({'아이보리', '울', '니트', '베스트'}, None),                      # 14 MSW 램스울 니트 베스트 아이보리
    ({'아이보리', '리브', '가디건', '슬림'}, None),                    # 15 MSW 리브드 슬림 가디건 아이보리
    ({'블랙', '리브', '니트', '슬림'}, None),                          # 16 MSW 리브드 슬림 스퀘어넥 니트 블랙
    ({'베이지', '크루넥', '니트'}, None),                              # 17 MSW 미니멀 크루넥 베이지
    ({'그레이', '멜란지', '크루넥', '니트'}, None),                    # 18 MSW 믹스드 얀 크루넥 멜란지그레이
    ({'화이트', '티셔츠'}, None),                                     # 19 MSW 베이식 크루넥 티셔츠 화이트
    ({'블루', '네이비', '스트라이프', '니트'}, None),                   # 20 MSW 볼드 스트라이프 칼라드 니트 블루
    ({'아이보리', '실크', '블라우스', '타이'}, None),                   # 21 MSW 볼륨 셔링 타이 블라우스 아이보리
    ({'아이보리', '실크', '블라우스', '타이'}, None),                   # 22 MSW 스카프 타이 블라우스 아이보리
    ({'크림', '오트밀', '라운드넥', '니트'}, None),                    # 23 MSW 에센셜 라운드넥 버터크림
    ({'아이보리', '플리스', '후드', '스웨트셔츠', '오버사이즈'}, None),  # 24 MSW 폴라 플리스 후디드
    ({'아이보리', '리브', '니트', '슬림', '오프숄더'}, None),           # 25 MSW 와이드 리브드 오프숄더
    ({'아이보리', '캐시미어', '터틀넥', '니트'}, None),                 # 26 MSW 캐시미어 100 터틀넥 아이보리
    ({'아이보리', '랩', '블라우스', '실크'}, None),                     # 27 더엘로 크로스 랩 블라우스
    ({'베이지', '랩', '원피스'}, None),                                # 28 씨씨콜렉트 랩스타일 원피스
    ({'베이지', '오트밀', '블랙', '골지', '니트', '원피스'}, None),     # 29 웬위윌 투골지 니트 원피스
]

SHOES_ATTR = [
    ({'스웨이드', '앵클', '부츠', '브라운', '미들'}, None),             # 0 앤버터럼 스웨이드 앵클부츠 브라운
    None,                                                           # 1 키즈
    ({'펌프스', '미들', '힐', '블랙'}, None),                          # 2 세스띠 미들 펌프스 블랙
    ({'스웨이드', '앵클', '부츠', '힐', '블랙'}, None),                # 3 찰스앤키스 스웨이드 힐 앵클부츠
    ({'스니커즈'}, 'm'),                                             # 4 커먼프로젝트
    ({'스니커즈', '화이트'}, None),                                   # 5 컨버스 척70
    ({'더비', '블랙'}, 'm'),                                         # 6 닥터마틴 1461 더비
    ({'첼시', '부츠', '앵클', '블랙'}, 'm'),                          # 7 닥터마틴 2976 첼시
    ({'앵클', '부츠', '블랙', '레더'}, None),                          # 8 MS 라운드 스퀘어 앵클부츠 블랙
    ({'로퍼', '스웨이드', '브라운', '다크브라운'}, 'm'),               # 9 MS 스웨이드 페니 로퍼 다크브라운
    ({'더비', '블랙'}, 'm'),                                         # 10 MS 플레인 더비 블랙
    ({'메리제인', '블랙'}, None),                                     # 11 MSW 메리제인 블랙
    ({'로퍼', '블랙'}, None),                                         # 12 MSW 셔링 페니 로퍼 블랙
    ({'로퍼', '스웨이드', '브라운'}, None),                            # 13 MSW 스웨이드 셔링 로퍼 브라운
    ({'앵클', '부츠', '브라운', '다크브라운', '레더', '힐'}, None),     # 14 MSW 스트랩 슬라우치 부츠 다크브라운
    ({'앵클', '부츠', '블랙', '스웨이드', '힐'}, None),                # 15 MSW 스트랩 슬라우치 부츠 블랙
    ({'스니커즈', '그레이'}, 'm'),                                    # 16 NB 2002R
    ({'스니커즈', '화이트'}, 'm'),                                    # 17 NB 530
    None,                                                           # 18 키즈
    ({'스니커즈', '화이트'}, None),                                   # 19 나이키 AF1
    ({'첼시', '부츠', '블랙', '레인'}, None),                          # 20 락피쉬 첼시 레인부츠
    ({'로퍼', '블랙'}, 'm'),                                         # 21 마이애미 페니 로퍼
    ({'스웨이드', '슬립온', '데저트'}, 'm'),                          # 22 BSQT 슬립온
    ({'펌프스', '스틸레토', '힐', '블랙'}, None),                      # 23 세스띠 스틸레토 펌프스
    ({'롱부츠', '니하이', '부츠', '블랙'}, None),                      # 24 솔트앤초콜릿 스퀘어 토 롱부츠
    ({'첼시', '부츠', '앵클', '블랙', '스웨이드'}, 'm'),               # 25 슈페너 스웨이드 첼시 부츠
    ({'어그', '부츠', '체스넛', '브라운'}, 'm'),                       # 26 어그 MEN
    ({'어그', '부츠', '체스넛', '브라운'}, None),                     # 27 어그 WOMEN
    ({'롱부츠', '니하이', '부츠', '스웨이드', '블랙'}, None),           # 28 코모레비 스웨이드 롱부츠
    ({'옥스포드', '블랙'}, 'm'),                                      # 29 피렌체 옥스포드
]

BAG_ATTR = [
    ({'숄더', '버건디', '레더'}, None),                                # 0 아떼 레더 플랩 숄더백 버건디
    None,                                                           # 1 키즈
    ({'백팩', '블랙'}, None),                                         # 2 이스트팩 백팩
    ({'숄더', '크로스'}, None),                                       # 3 이스트팩 애슬래저크로스바디(2026-12-28 단종 교체)
    ({'호보', '블랙', '숄더'}, None),                                  # 4 OSOI TONI HOBO 블랙
    ({'미니', '블랙', '숄더'}, None),                                  # 5 OSOI TONI MINI 블랙
    ({'토트', '브라운'}, None),                                       # 6 OSOI TOTE BROCLE 스테인브라운
    ({'토트', '블랙'}, None),                                         # 7 OSOI TOTE BROCLE 스톤블랙
    ({'토트', '블랙'}, None),                                         # 8 OSOI TOTE BROCLE 베인블랙
    ({'숄더', '블랙'}, 'm'),                                          # 9 포터 Tanker 숄더백
    ({'숄더', '브라운'}, 'm'),                                        # 10 스탠드오일 오블롱백 마론
    ({'숄더', '블랙'}, 'm'),                                          # 11 스탠드오일 오블롱백 블랙
    ({'숄더', '크로스', '크림', '아이보리'}, None),                    # 12 스탠드오일 포스트백 크림
    ({'숄더', '블랙'}, None),                                         # 13 스탠드오일 스퀘어 로우백 블랙
    None,                                                           # 14 키즈
    ({'브리프', '블랙'}, None),                                       # 15 투미 브리프
    ({'토트', '캔버스', '내추럴', '화이트'}, None),                    # 16 디스이즈네버댓 캔버스 토트
    ({'미니', '숄더', '크로스', '탄', '베이지'}, None),                 # 17 몽삭 모니카 미니 바게트백 탄
    ({'호보', '크로스', '브라운', '스웨이드'}, None),                   # 18 샌드뮤지엄 CACTUS HOBO 모카
    ({'호보', '크로스', '브라운'}, None),                              # 19 알리스 슬롯 벨티드 호보 크로스백 브라운
    ({'숄더', '크로스', '버건디'}, None),                              # 20 프리그 Margalette 버건디
]

ACC_ATTR = {
    0: {'헤어핀', '화이트'},
    5: {'귀걸이', '골드'},
    6: {'귀걸이', '골드'},
    7: {'팔찌', '실버'},
    8: {'목걸이', '실버'},
    9: {'시계', '골드'},
    10: {'시계', '골드'},
    11: {'귀걸이', '골드', '펄'},
    16: {'머플러', '체크', '울', '차콜'},
    17: {'머플러', '체크', '크림', '화이트', '스카프'},
    18: {'비니', '블랙'},
    19: {'머플러', '스카프', '그레이', '캐시미어'},
    20: {'머플러', '체크', '그레이', '스카프'},
    21: {'머플러', '버건디', '울', '니트'},
    22: {'머플러', '울', '버터', '베이지', '스카프'},
}
ACC_DEFAULT = {
    'daily': [6, 7, 8],
    'minimal': [8, 6, 17],
    'business': [5, 6, 10],
    'classic': [11, 5, 19],
    'gf': [5, 11, 0],
}
SUNGLASSES_ROT = {
    'daily': [0, 2, 3, 5],
    'minimal': [2, 0, 7, 5],
    'business': [5, 1, 7, 0],
    'classic': [7, 6, 0, 5],
    'gf': [3, 0, 2, 5],
}
PERFUME_ROT = {
    'daily': [11, 9, 10, 13],
    'minimal': [13, 5, 1, 12],
    'business': [8, 6, 0, 7],
    'classic': [6, 4, 12, 10],
    'gf': [12, 10, 7, 11],
}
BELT_ROT = [3, 4]
BAG_DEFAULT_ROT = [13, 5, 12, 19, 18, 17, 0, 20, 10, 6, 4]
ACC_ROT_ALL = [6, 5, 11, 7, 8, 17, 19, 16, 22, 21, 20, 0, 18]

# ── 수동 오버라이드 (자동 매칭 검토 후 필요 시) ────────────────────────────────
OVERRIDE = {
    ('v8_daily_01', 'bottom'): 44,
    ('v8_daily_01', 'top'): 9,
    ('v8_daily_03', 'bottom'): 36,
    ('v8_minimal_04', 'bottom'): 51,
    ('v8_classic_08', 'bottom'): 51,
}


def pick(slot, desc_text, attr_list, usage, cut_id=''):
    if (cut_id, slot) in OVERRIDE:
        i = OVERRIDE[(cut_id, slot)]
        usage[slot][i] += 1
        return i
    desc = tokens_of(desc_text)
    cands = []
    for i, ent in enumerate(attr_list):
        if ent is None:
            continue
        toks, flag = ent
        s = match_score(slot, desc, toks)
        if flag == 'm':
            s -= 1.4 if slot != 'top' else 1.0
        for st, pen in SALIENT_PENALTY.items():
            if st in toks and st not in desc and pen:
                s -= pen
        cands.append((s, i))
    best = max(c[0] for c in cands)
    if best <= 0.01:
        cand_pool = [c for c in cands if c[0] == best]
    else:
        cand_pool = [c for c in cands if c[0] >= best - 0.05 and c[0] > 0]
    cand_pool.sort(key=lambda c: (usage[slot][c[1]], -c[0], c[1]))
    i = cand_pool[0][1]
    usage[slot][i] += 1
    return i


def pick_rot(slot, rot_list, usage):
    lst = sorted(rot_list, key=lambda i: (usage[slot][i], rot_list.index(i)))
    i = lst[0]
    usage[slot][i] += 1
    return i


# ── 아웃핏 역할 분류 ───────────────────────────────────────────────────────────
OUTER_KW = ['자켓', '코트', '블레이저', '가디건', '카디건', '푸퍼', '패딩', '시어링', '베스트', '점퍼', '무스탕', '트렌치', '퀼팅']
SHOES_KW = ['부츠', '펌프스', '로퍼', '메리제인', '힐']
BAG_KW = ['백', '토트', '크로스바디', '숄더']
ACC_KW = ['스카프', '머플러', '귀걸이', '비니', '헤어핀', '베레모']


def split_roles(outfit_summary):
    parts = [p.strip() for p in outfit_summary.split('·') if p.strip()]
    roles = {'bottom': [parts[0]]}
    for p in parts[1:]:
        if '타이즈' in p:
            r = 'tights'
        elif any(k in p for k in ACC_KW):
            r = 'accessory'
        elif any(k in p for k in SHOES_KW):
            r = 'shoes'
        elif any(k in p for k in BAG_KW):
            r = 'bag'
        elif any(k in p for k in OUTER_KW):
            r = 'outer'
        else:
            r = 'top'
        roles.setdefault(r, []).append(p)
    return roles


# ── note 문구 (이미지와 실제 상품의 차이를 솔직히) ─────────────────────────────
def review_snippet(old_note):
    note = old_note or ''
    parts = []
    m = re.search(r'후기\s*[0-9,]+\s*개(?:·평점\s*[0-9.]+)?', note)
    if m:
        parts.append(m.group(0))
    m2 = re.search(r'[0-9]+%\s*[0-9,]+원', note)
    if m2:
        parts.append(m2.group(0))
    return ', '.join(parts)


def _toks_text(toks, order):
    return '·'.join([t for t in order if t in toks])


ORDER_SIL = ['머메이드', 'H라인', 'A라인', '펜슬', '플리츠', '랩', '바이어스컷', '플레어', '스트레이트', '테이퍼드', '슬림', '와이드', '터틀넥', '크루넥', '라운드넥', '스퀘어넥', '하이웨스트']
ORDER_MAT = ['데님', '트위드', '코듀로이', '레더', '새틴', '니트', '케이블', '리브', '캐시미어', '울', '시어', '튤', '벨벳', '스웨이드', '나일론', '퀼팅', '시어링', '푸퍼', '패딩', '실크', '블라우스', '셔츠', '플리스', '골지', '가디건', '블레이저', '자켓', '코트', '트렌치', '베스트', '원피스', '스웨트셔츠', '후드', '폴로', '슬립', '앙고라', '체크', '스트라이프', '더블페이스', '테일러드', '무스탕', '봄버', '보머', '옥스포드']
ORDER_LEN = ['미니', '미디', '롱', '맥시', '숏', '하프', '크롭', '앵클', '니하이', '미들']
ORDER_STYPE = ['부츠', '첼시', '펌프스', '스틸레토', '로퍼', '메리제인', '더비', '옥스포드', '스니커즈', '슬립온', '어그', '레인']
ORDER_BTYPE = ['토트', '숄더', '크로스', '호보', '미니', '백팩', '바게트', '브리프']
ORDER_ATYPE = ['귀걸이', '목걸이', '팔찌', '스카프', '머플러', '비니', '헤어핀', '베레모', '시계']


def diff_msgs(slot, desc, attr):
    msgs = []
    dcol, pcol = desc & COLORS, attr & COLORS
    if dcol and pcol and not (dcol & pcol):
        fam_ok = any(COLOR_FAMILY.get(a) == COLOR_FAMILY.get(b) for a in dcol for b in pcol)
        if not fam_ok:
            msgs.append('색상은 %s(이미지 %s)' % (_toks_text(pcol, [c for c, _ in COLOR_LEX]), _toks_text(dcol, [c for c, _ in COLOR_LEX])))
    dm, pm = desc & MAT, attr & MAT
    if dm and pm and not (dm & pm):
        msgs.append('소재는 %s(이미지 %s)' % (_toks_text(pm, ORDER_MAT), _toks_text(dm, ORDER_MAT)))
    if slot in ('bottom', 'outer', 'top'):
        dl, pl = desc & LEN, attr & LEN
        if dl and pl and not (dl & pl):
            msgs.append('기장은 %s(이미지 %s)' % (_toks_text(pl, ORDER_LEN), _toks_text(dl, ORDER_LEN)))
        ds, ps = desc & SIL, attr & SIL
        if ds and ps and not (ds & ps):
            msgs.append('실루엣은 %s(이미지 %s)' % (_toks_text(ps, ORDER_SIL), _toks_text(ds, ORDER_SIL)))
    if slot == 'shoes':
        dt, pt = desc & SHOES_TYPE, attr & SHOES_TYPE
        if dt and pt and not (dt & pt):
            msgs.append('종류는 %s(이미지 %s)' % (_toks_text(pt, ORDER_STYPE), _toks_text(dt, ORDER_STYPE)))
    if slot == 'bag':
        dt, pt = desc & BAG_TYPE, attr & BAG_TYPE
        if dt and pt and not (dt & pt):
            msgs.append('종류는 %s(이미지 %s)' % (_toks_text(pt, ORDER_BTYPE), _toks_text(dt, ORDER_BTYPE)))
    if slot == 'accessory':
        dt, pt = desc & ACC_TYPE, attr & ACC_TYPE
        if dt and pt and not (dt & pt):
            msgs.append('종류는 %s(이미지 %s)' % (_toks_text(pt, ORDER_ATYPE), _toks_text(dt, ORDER_ATYPE)))
    return msgs


def make_item_note(slot, desc_text, prod, attr_toks, default_kind=None, tok_text=None):
    rv = review_snippet(prod.get('note'))
    tail = (' · ' + rv) if rv else ''
    if default_kind == 'bag':
        return '이미지에 가방 미노출 — 추가 옵션 · 실제 상품은 %s %s (%s)%s' % (prod['brand'], prod['model_name'], prod['color'], tail)
    if default_kind == 'accessory':
        return '이미지에 악세서리 미노출 — 추가 옵션 · 실제 상품은 %s %s (%s)%s' % (prod['brand'], prod['model_name'], prod['color'], tail)
    desc = tokens_of(tok_text or desc_text)
    msgs = diff_msgs(slot, desc, attr_toks)
    if msgs:
        diff = '근접 매칭(' + '; '.join(msgs) + ')'
    else:
        diff = '색상·소재·실루엣 근접 매칭'
    return '이미지는 %s — 실제 상품은 %s %s (%s) · %s%s' % (desc_text, prod['brand'], prod['model_name'], prod['color'], diff, tail)


# ── 컬러 팔레트 · 태그 · 모델 스펙 · 핏 노트 ────────────────────────────────────
def clean_parentheses(s):
    return re.sub(r'\s*\(.*?\)\s*', ' ', s).strip()


def strip_color_prefix(text):
    s = str(text or '').strip()
    for p in ['다크 브라운 ', '다크 올리브 ', '스카이 블루 ', '스카이블루 ', '딥 인디고 ', '오프 화이트 ', '오프화이트 ',
              '미드 그레이 ', '미드그레이 ', '딥 그레이 ', '다크 그레이 ', '세이지 그린 ', '라이트 그레이 ', '다크브라운 ',
              '블랙 ', '화이트 ', '아이보리 ', '크림 ', '오트밀 ', '베이지 ', '카멜 ', '브라운 ', '탄 ', '토프 ', '버건디 ',
              '레드 ', '핑크 ', '라벤더 ', '네이비 ', '올리브 ', '차콜 ', '그레이 ', '딥그린 ', '버터 ', '골드 ', '펄 ', '실버 ']:
        if s.startswith(p) and len(s) > len(p):
            return s[len(p):].strip()
    return s


def make_palette(cut, role_texts):
    seq = []
    seq += ordered_colors(cut['skirt_type'])
    for t in role_texts:
        seq += ordered_colors(t)
    picked, fams = [], set()
    for c in seq:
        fam = COLOR_FAMILY.get(c, c)
        if fam in fams:
            continue
        fams.add(fam)
        picked.append(c)
        if len(picked) == 3:
            break
    for c in ['차콜', '아이보리', '블랙']:
        if len(picked) < 3 and c not in picked:
            picked.append(c)
    return [[COLOR_HEX[c], c] for c in picked[:3]]


def make_tags(cut, roles, concept):
    skirt = cut['skirt_type']
    tags = []
    for kw in ['머메이드', 'H라인', 'A라인', '펜슬', '플리츠', '랩', '바이어스컷', '플레어', '스트레이트', '테이퍼드', '슬림', '와이드', '슬릿']:
        if kw.lower() in skirt.lower() and kw not in tags:
            tags.append(kw)
    for kw in ['트위드', '레더', '새틴', '코듀로이', '데님', '니트', '울', '시어', '튤']:
        if kw in skirt and kw not in tags:
            tags.append(kw)
    if '미니스커트' in skirt:
        tags.append('미니스커트')
    elif '미디스커트' in skirt:
        tags.append('미디스커트')
    elif '맥시' in skirt and '스커트' in skirt:
        tags.append('맥시스커트')
    elif '롱스커트' in skirt or ('롱' in skirt and '스커트' in skirt):
        tags.append('롱스커트')
    elif '슬랙스' in skirt:
        tags.append('슬랙스')
    elif '데님' in skirt:
        tags.append('데님 팬츠')
    for slot in ('top', 'outer', 'shoes'):
        if roles.get(slot):
            t = strip_color_prefix(roles[slot][0])
            if t and t not in tags:
                tags.append(t)
    if roles.get('bag'):
        t = strip_color_prefix(roles['bag'][0]) or roles['bag'][0]
        if t not in tags:
            tags.append(t)
    if roles.get('accessory'):
        t = roles['accessory'][0]
        if t not in tags:
            tags.append(t)
    loc = cut['location']
    if loc not in tags:
        tags.append(loc)
    return tags


SIL_EFFECT = {
    'H라인': '허리에서 골반까지 감싸고 일자로 떨어져 다리 라인이 길어 보입니다',
    'A라인': '허리를 잘록하게 잡고 골반 아래로 자연스럽게 퍼져 다리 라인을 길어 보이게 합니다',
    '펜슬': '허리·골반 라인을 따라 슬림하게 떨어져 세련된 인상을 줍니다',
    '플리츠': '허리에서 잔주름이 흐르며 움직임에 따라 볼륨이 살아납니다',
    '머메이드': '허리에서 골반·허벅지를 따라 곡선을 살리고 무릎 아래로 부드럽게 퍼집니다',
    '랩': '허리를 감싸 묶는 방식으로 잘록한 허리선과 비대칭 라인을 만듭니다',
    '플레어': '허리에서 깊은 주름으로 퍼져 허리가 잘록해 보입니다',
    '테이퍼드': '허벅지에서 밑단으로 좁아지는 핏이 다리 라인을 슬림하게 보여 줍니다',
    '와이드': '와이드 실루엣이 편안하면서도 세련된 라인을 만듭니다',
    '스트레이트': '일자로 떨어지는 핏이 다리 라인을 깔끔하게 정리합니다',
    '슬림': '슬림하게 떨어지는 핏이 다리 라인을 매끈하게 정리합니다',
}
LEN_CON = {
    '미니스커트': '미니 기장은 한겨울에 추울 수 있어 기모 타이즈·니하이부츠로 보온을 보강하세요.',
    '미디스커트': '미디 기장은 걸음이 편하지만 슬림하면 활동 폭이 좁을 수 있어 트임·안감을 확인하세요.',
    '롱스커트': '롱 기장은 계단·에스컬레이터에서 밟힐 수 있어 기장을 실측으로 확인하세요.',
    '맥시스커트': '맥시 기장은 계단·에스컬레이터에서 밟힐 수 있어 기장을 실측으로 확인하세요.',
    '슬랙스': '슬랙스는 허리 밴딩과 기장(앵클·10부)을 실측으로 확인하세요.',
    '데님 팬츠': '데님 팬츠는 신축성과 기장을 실측으로 확인하세요.',
}
MAT_CON = {
    '니트': '니트 소재는 늘어남·보풀에 주의해 접어서 보관하세요.',
    '코듀로이': '코듀로이는 골이 눌리면 자국이 남으니 옷걸이보다 접어서 보관하세요.',
    '새틴': '새틴 소재는 주름·수분에 약해 세탁 후 스팀을 권장합니다.',
    '레더': '레더는 기온이 낮으면 뻣뻣하게 느껴질 수 있어 안감·기모 옵션을 확인하세요.',
    '트위드': '트위드는 보풀·올뜯김에 주의하고 마찰을 줄여 주세요.',
    '데님': '데님은 물빠짐이 있을 수 있어 첫 세탁은 단독으로 하세요.',
    '울': '울 소재는 오염·보풀에 주의하고 드라이클리닝을 권장합니다.',
    '스웨이드': '스웨이드는 눈·비에 젖지 않게 관리하세요.',
    '시어': '시어·튤 소재는 올이 나기 쉬워 장식·악세서리와의 마찰에 주의하세요.',
    '튤': '시어·튤 소재는 올이 나기 쉬워 장식·악세서리와의 마찰에 주의하세요.',
    '플리츠': '플리츠 주름은 열·습기에 펴질 수 있어 스팀을 피하세요.',
}


def skirt_kind(skirt):
    if '미니스커트' in skirt:
        return '미니스커트'
    if '미디스커트' in skirt:
        return '미디스커트'
    if '맥시' in skirt and '스커트' in skirt:
        return '맥시스커트'
    if '롱스커트' in skirt or ('롱' in skirt and '스커트' in skirt):
        return '롱스커트'
    if '슬랙스' in skirt:
        return '슬랙스'
    if '데님' in skirt:
        return '데님 팬츠'
    return '미디스커트'


def make_fit_notes(cut, roles, concept):
    skirt = cut['skirt_type']
    sil = '스트레이트'
    for k in ['머메이드', 'H라인', 'A라인', '펜슬', '플리츠', '랩', '플레어', '테이퍼드', '와이드', '스트레이트', '슬림']:
        if k.lower() in skirt.lower():
            sil = k
            break
    kk = skirt_kind(skirt)
    outer = roles['outer'][0]
    shoes = roles['shoes'][0]
    pros = ('%s %s. %s 안에서 허리선을 정리해 주고 %s 균형을 맞춰 %s 룩의 완성도를 높입니다.'
            % (josa(skirt, '이', '가'), SIL_EFFECT[sil], outer, josa(shoes, '으로', '로'), CONCEPT_LABEL[concept]))
    cons = LEN_CON.get(kk, '')
    for mk in ['니트', '코듀로이', '새틴', '레더', '트위드', '데님', '울', '스웨이드', '시어', '튤', '플리츠']:
        if mk in skirt:
            cons = (cons + ' ' + MAT_CON[mk]).strip()
            break
    if any(k in shoes for k in ('니하이', '롱부츠')):
        cons = (cons + ' 롱부츠는 종아리 라인을 압박할 수 있어 굽과 핏을 확인하세요.').strip()
    elif any(k in shoes for k in ('힐', '펌프스')):
        cons = (cons + ' 힐이 높으면 장시간 착용에 발이 피로할 수 있어 쿠션을 권장합니다.').strip()
    elif '로퍼' in shoes:
        cons = (cons + ' 로퍼는 발볼이 좁게 나올 수 있어 사이즈를 확인하세요.').strip()
    return {'pros': pros, 'cons': cons}


def make_model_spec(cut):
    h, w, top, bottom = AGE_MODEL[cut['age']]
    hh = int(hashlib.md5(cut['id'].encode()).hexdigest(), 16)
    h += (hh % 3) - 1
    w += (hh // 3) % 2
    return '모델 기준 %dcm · %dkg · 상의 %s / 하의 %d' % (h, w, top, bottom)


def make_style_note(cut, roles, concept):
    skirt = cut['skirt_type']
    top = roles['top'][0]
    outer = roles['outer'][0]
    shoes = roles['shoes'][0]
    bag = roles['bag'][0] if roles.get('bag') else None
    acc = roles['accessory'][0] if roles.get('accessory') else None
    pieces = [skirt, shoes]
    if bag:
        pieces.append(bag)
    if acc:
        pieces.append(acc)
    head = '·'.join(pieces[:-1]) + ('·' if len(pieces) > 1 else '') + josa(pieces[-1], '으로', '로')
    s = '%s 여성. %s에서 %s 안에 %s 입고, %s %s 룩을 완성했습니다.' % (
        cut['age'], cut['location'], outer, josa(top, '을', '를'), head, CONCEPT_LABEL[concept])
    return s


P8_NOTES = ('Phase 8 (v8 100컷 · 2030 여성 5컨셉 · 2026-12-27) 룩 — 예상가는 기존 검증 상품(2026-12-26~27 확인) 기준 정가, '
            '링크는 검증 결과를 함께 표기. 후기는 원사이트 상품 페이지 후기 탭에서 확인.')


def main():
    d = json.load(open(CAT, encoding='utf-8'))
    looks_new = [l for l in d['looks'] if not l['id'].startswith('v8_')]
    old_looks = looks_new
    assert len(old_looks) == 140, len(old_looks)
    old_sha = hashlib.sha256(json.dumps(old_looks, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    assert old_sha == OLD140_SHA256, (old_sha, OLD140_SHA256)
    assert not any(l['id'].startswith('v8_') for l in old_looks)

    man = json.load(open(MAN_PATH, encoding='utf-8'))
    cuts = man['cuts']
    assert len(cuts) == 100
    # idx 기준 라운드로빈 교차 순서 검증
    want_order = ['%s_%02d' % (c, i) for i in range(1, 21) for c in CONCEPTS]
    assert [c['id'] for c in cuts] == want_order, 'manifest order is not round-robin'

    pool = build_pool(old_looks)
    assert [len(pool[k]) for k in CORE + OPT5] == [54, 30, 56, 30, 23, 10, 21, 14, 5], [len(pool[k]) for k in CORE + OPT5]
    assert len(BOTTOM_ATTR) == 56 and len(OUTER_ATTR) == 54 and len(TOP_ATTR) == 30 and len(SHOES_ATTR) == 30 and len(BAG_ATTR) == 21
    for _i, _ent in enumerate(BOTTOM_ATTR):
        if _ent is None:
            continue
        _nm = pool['bottom'][_i]['model_name']
        _nml = _nm.lower()
        if '스커트' in _nm or 'skirt' in _nml:
            _ent[0].add('스커트')
        elif '슬랙스' in _nm:
            _ent[0].add('슬랙스')
        elif '팬츠' in _nm:
            _ent[0].add('팬츠')

    # 이미지 복사 (무손실 단순 복사)
    if not DRY:
        for c in cuts:
            src = os.path.join(IMG_SRC, c['id'] + '.jpg')
            dst = os.path.join(LB, 'v8_' + c['id'] + '.jpg')
            assert os.path.exists(src), src
            shutil.copyfile(src, dst)

    usage = {k: collections.Counter() for k in ['bottom', 'outer', 'top', 'shoes', 'bag', 'accessory']}
    new_looks = []
    preview = []
    for c in cuts:
        cid = 'v8_' + c['id']
        concept = c['concept']
        roles = split_roles(c['outfit_summary'])
        assert len(roles['bottom']) == 1 and len(roles['top']) == 1 and len(roles['outer']) == 1 and len(roles['shoes']) == 1, (c['id'], roles)
        assert len(roles.get('bag', [])) <= 1 and len(roles.get('accessory', [])) <= 1, (c['id'], roles)

        bottom_desc = c['skirt_type'] if roles['bottom'][0] == c['skirt_type'] else c['skirt_type'] + ' ' + roles['bottom'][0]
        bidx = pick('bottom', bottom_desc, BOTTOM_ATTR, usage, cid)
        tidx = pick('top', roles['top'][0], TOP_ATTR, usage, cid)
        oidx = pick('outer', roles['outer'][0], OUTER_ATTR, usage, cid)
        sidx = pick('shoes', roles['shoes'][0], SHOES_ATTR, usage, cid)

        # 가방: 이미지에 있으면 매칭, 없으면 '미노출 — 추가 옵션' 로테이션
        if roles.get('bag'):
            bgidx = pick('bag', roles['bag'][0], BAG_ATTR, usage, cid)
            bg_default = None
        else:
            bgidx = pick_rot('bag', BAG_DEFAULT_ROT, usage)
            bg_default = 'bag'

        # 악세서리: 이미지에 있으면 매칭, 없으면 컨셉 로테이션
        if roles.get('accessory'):
            acc_desc = roles['accessory'][0]
            acc_cands = []
            for ai, atoks in ACC_ATTR.items():
                acc_cands.append((match_score('accessory', tokens_of(acc_desc), atoks), ai))
            best = max(x[0] for x in acc_cands)
            pool_acc = [x for x in acc_cands if x[0] == best]
            pool_acc.sort(key=lambda x: (usage['accessory'][x[1]], x[1]))
            aidx = pool_acc[0][1]
            usage['accessory'][aidx] += 1
            acc_default = None
        else:
            aidx = pick_rot('accessory', ACC_DEFAULT[concept], usage)
            acc_default = 'accessory'

        # 선글라스·향수·벨트 로테이션
        sg_rot = SUNGLASSES_ROT[concept]
        sgidx = sorted(sg_rot, key=lambda i: usage.setdefault('sunglasses', collections.Counter())[i])[0]
        usage['sunglasses'][sgidx] += 1
        pf_rot = PERFUME_ROT[concept]
        pfidx = sorted(pf_rot, key=lambda i: usage.setdefault('perfume', collections.Counter())[i])[0]
        usage['perfume'][pfidx] += 1
        bldx = sorted(BELT_ROT, key=lambda i: usage.setdefault('belt', collections.Counter())[i])[0]
        usage['belt'][bldx] += 1

        items = {}
        # bottom
        pb = pool['bottom'][bidx]
        items['bottom'] = copy.deepcopy(pb)
        items['bottom']['note'] = make_item_note('bottom', c['skirt_type'], pb, BOTTOM_ATTR[bidx][0], tok_text=bottom_desc)
        pt = pool['top'][tidx]
        items['top'] = copy.deepcopy(pt)
        items['top']['note'] = make_item_note('top', roles['top'][0], pt, TOP_ATTR[tidx][0])
        po = pool['outer'][oidx]
        items['outer'] = copy.deepcopy(po)
        items['outer']['note'] = make_item_note('outer', roles['outer'][0], po, OUTER_ATTR[oidx][0])
        ps = pool['shoes'][sidx]
        items['shoes'] = copy.deepcopy(ps)
        items['shoes']['note'] = make_item_note('shoes', roles['shoes'][0], ps, SHOES_ATTR[sidx][0])
        pbg = pool['bag'][bgidx]
        items['bag'] = copy.deepcopy(pbg)
        items['bag']['note'] = make_item_note('bag', roles['bag'][0] if roles.get('bag') else '', pbg, BAG_ATTR[bgidx][0], default_kind=bg_default)
        pacc = pool['accessory'][aidx]
        items['accessory'] = copy.deepcopy(pacc)
        items['accessory']['note'] = make_item_note('accessory', roles['accessory'][0] if roles.get('accessory') else '', pacc, ACC_ATTR[aidx], default_kind=acc_default)
        items['sunglasses'] = copy.deepcopy(pool['sunglasses'][sgidx])
        items['perfume'] = copy.deepcopy(pool['perfume'][pfidx])
        pbelt = pool['belt'][bldx]
        items['belt'] = copy.deepcopy(pbelt)
        if any('벨티드' in x for x in [c['skirt_type']] + list(roles.get('outer', [])) + list(roles.get('bottom', []))):
            items['belt']['note'] = '이미지의 벨트는 의상 자체 벨트 — 별도 벨트는 추가 옵션 · 실제 상품은 %s %s (%s)' % (pbelt['brand'], pbelt['model_name'], pbelt['color'])

        items_ordered = {k: items[k] for k in CORE + OPT5}
        role_texts = [roles['top'][0], roles['outer'][0], roles['shoes'][0]] + (roles.get('bag') or []) + (roles.get('accessory') or [])
        palette = make_palette(c, role_texts)
        subtitle = ' · '.join(p[1] for p in palette)
        place = c['location'].split()[0]
        title = '%s 여 · %s %s %s' % (c['age'], place, clean_parentheses(c['skirt_type']), CONCEPT_LABEL[concept])
        tags = make_tags(c, roles, concept)
        verified_count = sum(1 for v in items_ordered.values() if v and v.get('link_verified'))
        look = {
            'id': cid,
            'title': title,
            'subtitle': subtitle,
            'age_group': AGE_GROUP[c['age']],
            'age': c['age'],
            'gender': 'f',
            'concept': concept,
            'season': 'fw',
            'image': '/assets/lookbook/%s.jpg' % cid,
            'location': c['location'],
            'skirt_type': c['skirt_type'],
            'outfit_summary': c['outfit_summary'],
            'palette': palette,
            'tags': tags,
            'model_spec': make_model_spec(c),
            'fit_notes': make_fit_notes(c, roles, concept),
            'style_note': make_style_note(c, roles, concept),
            'items': items_ordered,
            'item_count': sum(1 for x in items_ordered.values() if x),
            'verified_count': verified_count,
            'notes': P8_NOTES,
        }
        assert look['item_count'] == 9 and all(items_ordered[k] for k in CORE + OPT5), cid
        # 컨셉 파생 검증 (app.js deriveConcepts 와 동일 규칙)
        hay = cid + ' ' + title
        cs = []
        if re.search(r'daily|데일리|casual', hay, re.I): cs.append('daily')
        if re.search(r'minimal|미니멀', hay, re.I): cs.append('minimal')
        if re.search(r'business|비즈니스', hay, re.I): cs.append('business')
        if re.search(r'classic|클래식', hay, re.I): cs.append('classic')
        if re.search(r'gf[_\-]|여친룩', hay, re.I): cs.append('gf')
        if re.search(r'bf[_\-]|남친룩', hay, re.I): cs.append('bf')
        assert cs == [concept], (cid, title, cs)
        new_looks.append(look)
        preview.append((c['id'], title, bidx, tidx, oidx, sidx, bgidx, aidx, sgidx, pfidx, bldx))

    if DRY:
        for cid, title, bi, ti, oi, si, bgi, ai, sgi, pfi, bli in preview:
            print('%s | %s' % (cid, title))
            for slot, idx, arr in [('bottom', bi, pool['bottom']), ('top', ti, pool['top']), ('outer', oi, pool['outer']), ('shoes', si, pool['shoes']), ('bag', bgi, pool['bag']), ('accessory', ai, pool['accessory']), ('sunglasses', sgi, pool['sunglasses']), ('perfume', pfi, pool['perfume']), ('belt', bli, pool['belt'])]:
                print('   %-10s [%2d] %s | %s (%s) %d원 · %s' % (slot, idx, arr[idx]['brand'], arr[idx]['model_name'], arr[idx]['color'], arr[idx]['est_price_krw'], new_looks[preview.index((cid, title, bi, ti, oi, si, bgi, ai, sgi, pfi, bli))]['items'][slot]['note']))
        print('\nTOTALS', {k: len(v) for k, v in usage.items()})
        return

    # ── 정렬: 신규 v8 100컷을 맨 앞(0~99번), 기존 140룩은 원래 순서 그대로 뒤(100~239번) ──
    assert len(new_looks) == 100 and [l['id'] for l in new_looks] == ['v8_' + x for x in want_order]
    order_ids = [l['id'] for l in new_looks] + [l['id'] for l in old_looks]
    assert len(order_ids) == 240 and len(set(order_ids)) == 240
    d['looks'] = new_looks + old_looks
    d['meta'] = update_meta(d, old_looks, new_looks)

    # 기존 140룩은 한 글자도 바뀌지 않았는지 다시 확인
    after_old = d['looks'][100:]
    assert hashlib.sha256(json.dumps(after_old, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest() == OLD140_SHA256
    assert after_old == old_looks

    with open(CAT, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    st = d['meta']['stats']
    print('WROTE', CAT)
    print('looks', len(d['looks']), 'women', sum(1 for l in d['looks'] if l['gender'] == 'f'), 'men', sum(1 for l in d['looks'] if l['gender'] == 'm'))
    print('items', st)
    print('usage', {k: len(v) for k, v in usage.items()})


def update_meta(d, old_looks, new_looks):
    items = [v for l in d['looks'] for v in l['items'].values() if v]
    m = d['meta']
    m['version'] = 'v5.0-phase8'
    m['updated_at'] = '2026-12-27'
    m['total_looks'] = len(d['looks'])
    m['stats'] = {
        'items_total': len(items),
        'items_with_url': sum(1 for v in items if v.get('product_url')),
        'links_verified_http200_or_content': sum(1 for v in items if v.get('link_verified')),
        'links_pdp_but_botblocked': sum(1 for v in items if v.get('product_url') and not v.get('link_verified')),
        'links_no_deeplink': sum(1 for v in items if not v.get('product_url')),
        'unique_products': len(set((v['brand'], v['model_name'], v.get('color')) for v in items)),
    }
    base = re.sub(r'\s*=\s*\d+ cuts\s*$', '', m['lookbook_style'])
    m['lookbook_style'] = base + (' + Phase 8 v8 100 cuts (2030 여성 5컨셉×20: daily·minimal·business·classic·gf · '
                                  '서울 50여 지명 · 2026-12-27) = 240 cuts')

    def concepts_of(l):
        hay = l['id'] + ' ' + l['title']
        out = []
        if re.search(r'daily|데일리|casual', hay, re.I): out.append('daily')
        if re.search(r'minimal|미니멀', hay, re.I): out.append('minimal')
        if re.search(r'business|비즈니스', hay, re.I): out.append('business')
        if re.search(r'classic|클래식', hay, re.I): out.append('classic')
        if re.search(r'gf[_\-]|여친룩', hay, re.I): out.append('gf')
        if re.search(r'bf[_\-]|남친룩', hay, re.I): out.append('bf')
        return out

    for l in new_looks:
        cs = concepts_of(l)
        assert cs == [l['concept']], (l['id'], cs)
    m['phase8'] = {
        'new_looks': [l['id'] for l in new_looks],
        'new_looks_count': 100,
        'added_at': '2026-12-27',
        'mode': 'append (기존 140룩 보존 · 신규 v8 100컷을 카탈로그 맨 앞 0~99번에 idx 기준 라운드로빈 교차 배치: daily_01, minimal_01, business_01, classic_01, gf_01, daily_02, ...)',
        'women_looks': sum(1 for l in d['looks'] if l['gender'] == 'f'),
        'men_looks': sum(1 for l in d['looks'] if l['gender'] == 'm'),
        'concept_matrix': {
            'f': {c: sum(1 for l in d['looks'] if l['gender'] == 'f' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'gf')},
            'm': {c: sum(1 for l in d['looks'] if l['gender'] == 'm' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'bf')},
        },
        'age_matrix': {g: {a: sum(1 for l in d['looks'] if l['gender'] == g and l['age_group'] == a) for a in ('키즈', '10대', '20대', '30대', '40대+')} for g in ('f', 'm')},
        'new_looks_breakdown': {
            'women': {c: sum(1 for l in new_looks if l['concept'] == c) for c in CONCEPTS},
            'men': {},
            'age': {a: sum(1 for l in new_looks if l['age_group'] == a) for a in ('20대', '30대')},
            'only_20s_30s_women': True,
        },
        'search_keywords': ['머메이드', '트위드', '랩', '레더', '새틴', '코듀로이', '펜슬', '플리츠', '슬릿', '미니스커트',
                            '미디스커트', '롱스커트', '맥시스커트', 'H라인', 'A라인', '데님', '슬랙스', '니트', '시어링', '푸퍼', '패딩'],
        'location_keywords': sorted(set(l['location'].split()[0] for l in new_looks)),
        'source_images': 'downloads/lookbook_v8/jpg/{concept}_{idx:02d}.jpg (AI 생성 · manifest downloads/lookbook_v8/manifest.json · contact sheet downloads/yozmlook_v8_round3_100.png)',
        'image_spec': '800×1000 progressive JPEG · EXIF 0 · 168~185KB(≤190KB) · 무손실 단순 복사(copyfile)',
        'product_pool': '기존 검증 243종 풀(catalog_v3.json 기존 140룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건. skirt_type·컬러·계절·컨셉·소재 스마트 매칭, 이미지와 다른 부분은 각 상품 note에 솔직히 기재.',
        'freeze_note': '기존 140룩(이미지·제목·상품·엔트리)은 데이터 변경 0건 — 순서만 신규 100룩 뒤(100~239번)로 이동 · 기존 이미지 140장 무변경 · old140 sha256 38f2dcab4cd8e6722edb671dd51bbeea03e27e22e2b84b26bcb536a98c6d713a.',
    }
    return m


if __name__ == '__main__':
    main()
