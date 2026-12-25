#!/usr/bin/env python3
"""요즘룩 Phase 2 카탈로그 빌더 (2026-12-26)
- 키즈 2룩 제거 (m_kids_daily_fw / f_kids_daily_fw)
- 10대 기존 2룩: 선글라스(안경) 채움 → 선택 5종 전부 활성화
- 신규 12룩 추가 (10대 여 2 · 10대 남 1 · 성인 여 8 · 성인 남 1) → 총 26룩 (여 17 · 남 9)
- 모든 26룩: tags(하의 종류) · model_spec(모델 기준 사이즈) · fit_notes(에디터 핏·체형 노트 장점/주의점)
- 여성 우선 정렬: 연령 오름차순 → 같은 연령 안에서 여성 먼저
"""
import json, copy, collections

SRC = 'assets/catalog_v3.json'
DST = 'assets/catalog_v3.json'

d = json.load(open(SRC, encoding='utf-8'))
looks = {l['id']: l for l in d['looks']}

# ── 1) 키즈 제거 ─────────────────────────────────────────────
for kid in ('m_kids_daily_fw', 'f_kids_daily_fw'):
    looks.pop(kid, None)

# ── 2) 기존 10대 룩: 안경/선글라스 채워 선택 5종 전부 활성 ────────
MS = 'MUSINSA STANDARD'
MSW = 'MUSINSA STANDARD WOMAN'
MS_NOTE = 'curl 403 (Cloudflare 봇차단) — web_search 색인 제목·가격 일치 확인'


def ms(brand, model, color, fit, price, url, query, note='', status=403, verified=False, link_note=None):
    return {
        'brand': brand, 'model_name': model, 'color': color, 'fit': fit,
        'est_price_krw': price, 'product_url': url, 'exact_search_query': query,
        'note': note, 'http_status': status, 'link_verified': verified,
        'link_note': link_note or MS_NOTE,
    }


def reuse(look_id, slot, note=None):
    it = copy.deepcopy(looks[look_id]['items'][slot])
    if note is not None:
        it['note'] = note
    return it


looks['m_10_daily_fw']['items']['sunglasses'] = ms(
    'BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black', '블랙', 'regular', 49900,
    'https://www.musinsa.com/products/6065164',
    '블루엘리펀트 CLAUDE black', '얇은 블랙 스퀘어 프레임 — 10대도 부담 없는 미니멀 안경/선글라스')
looks['f_10_daily_fw']['items']['sunglasses'] = ms(
    'BLUE ELEPHANT (블루엘리펀트)', 'ASTER black', '블랙', 'regular', 69900,
    'https://www.29cm.co.kr/products/4438918',
    '블루엘리펀트 ASTER black', '동글한 블랙 프레임 — 10대도 부담 없는 미니멀 안경/선글라스',
    status=200, verified=True,
    link_note='HTTP 200 · 페이지 제목 확인: BLUE ELEPHANT ASTER black - 모든 취향 곁에, 29CM')
for lid in ('m_10_daily_fw', 'f_10_daily_fw'):
    looks[lid]['notes'] = '10대(15세~) 룩도 성인과 동일하게 기본 4종 + 선택 5종(악세서리·안경/선글라스·가방·향수·벨트) 모두 활성화. 안경/선글라스는 블루엘리펀트 미니멀 프레임 1종을 실제 링크로 연결.'

# ── 3) 신규 12룩 ─────────────────────────────────────────────
new_looks = []

# 3-1. f_10_pleated_fw
new_looks.append({
    'id': 'f_10_pleated_fw',
    'title': '10대 여 · 플리츠 스커트 데일리',
    'subtitle': '네이비 · 크림 · 버건디',
    'age_group': '10대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_10_pleated_fw.jpg',
    'palette': [['#26304a', '네이비'], ['#efe7d3', '크림'], ['#7a2433', '버건디']],
    'tags': ['플리츠', '미니스커트'],
    'model_spec': '모델 기준 163cm · 48kg · 상의 S / 하의 25',
    'fit_notes': {
        'pros': '네이비 프레피 블레이저 + 아이보리 니트 베스트 + 플리츠 미니의 정석 조합이라 단정하고 발랄하며, 로퍼로 마무리해 학원·데이트 모두 무난합니다.',
        'cons': '무릎 위 미니 기장은 계단·앉을 때 짧아질 수 있어 이너 반바지 착용을 권장하고, 셔츠가 두꺼우면 베스트 핏이 답답할 수 있어요.',
    },
    'style_note': '10대(15세~) 여성. 네이비 울 블렌드 프레피 블레이저에 아이보리 램스울 니트 베스트·화이트 셔츠를 레이어드하고, 네이비 플리츠 미니 스커트와 브라운 페니 로퍼, 버건디 크로스백으로 단정한 프레피 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 울 블렌드 프레피 블레이저 [네이비]', '네이비', 'regular', 129900,
                    'https://www.musinsa.com/products/4209460',
                    '무신사 스탠다드 우먼즈 울 블렌드 프레피 블레이저 네이비',
                    '이미지의 네이비 학교 블레이저와 같은 프레피 블레이저 — 흰 셔츠·니트 베스트 위에 오픈 착용'),
        'top': ms(MSW, '우먼즈 램스울 니트 베스트 [아이보리]', '아이보리', 'regular', 49900,
                  'https://www.musinsa.com/products/2602267',
                  '무신사 스탠다드 우먼즈 램스울 니트 베스트 아이보리',
                  '이미지의 크림 크루 넥 니트 베스트 — 크리스프한 흰 셔츠 위에 레이어드'),
        'bottom': ms(MSW, '우먼즈 플리츠 미니 스커트 [네이비]', '네이비', 'regular', 39900,
                     'https://www.musinsa.com/products/2551408',
                     '무신사 스탠다드 우먼즈 플리츠 미니 스커트 네이비',
                     '이미지의 네이비 플리츠 미니 스커트와 동일 — 무릎 위 기장, 이너 반바지 매칭 권장'),
        'shoes': reuse('f_30_business_fw', 'shoes',
                       '이미지는 매끈한 브라운 레더 로퍼 — 실제 상품은 스웨이드 셔링 페니 로퍼 [브라운] (흰 양말과 매칭)'),
        'accessory': ms('CASIO (카시오)', 'MTP-1303D-7A 남성시계 메탈밴드 아날로그시계', '실버', 'regular', 48900,
                        'https://www.musinsa.com/products/723522',
                        '카시오 MTP-1303D-7A 메탈밴드 손목시계',
                        '화이트 메탈 실버 톤 — 손목이 가는 10대는 시계줄 한 칸 조정 권장'),
        'sunglasses': ms('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black', '블랙', 'regular', 69900,
                         'https://www.29cm.co.kr/products/4438918',
                         '블루엘리펀트 ASTER black',
                         '선택 시 — 동글한 블랙 프레임 미니멀 안경/선글라스',
                         status=200, verified=True,
                         link_note='HTTP 200 · 페이지 제목 확인: BLUE ELEPHANT ASTER black - 모든 취향 곁에, 29CM'),
        'bag': ms('프리그(FRIGG)', '소가죽 숄더 & 크로스백 Margalette_burgundy', '버건디', 'regular', 158000,
                  'https://www.29cm.co.kr/products/3419157',
                  '프리그 소가죽 숄더 크로스백 Margalette burgundy',
                  '이미지의 버건디+크림 포인트 크로스백과 같은 버건디 소가죽 백',
                  status=200, verified=True,
                  link_note='HTTP 200 · 페이지 제목 확인: 프리그(FRIGG) 소가죽 숄더 & 크로스백 Margalette_burgundy - 모든 취향 곁에, 29CM'),
        'perfume': reuse('m_10_daily_fw', 'perfume', '은은한 비누·솜 향 — 10대 데일리 향으로 가볍게 뿌리기 좋아요'),
        'belt': reuse('f_10_daily_fw', 'belt', '스커트·슬랙스 허리선을 정리하는 23mm 레더 벨트'),
    },
})

# 3-2. f_10_midi_skirt_fw
new_looks.append({
    'id': 'f_10_midi_skirt_fw',
    'title': '10대 여 · A라인 미디 스커트 클래식',
    'subtitle': '오트밀 · 스카이 블루 · 블랙',
    'age_group': '10대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_10_midi_skirt_fw.jpg',
    'palette': [['#d8c9ae', '오트밀'], ['#a9c4df', '스카이 블루'], ['#1f1f22', '블랙']],
    'tags': ['미디스커트', 'A라인'],
    'model_spec': '모델 기준 161cm · 46kg · 상의 S / 하의 24',
    'fit_notes': {
        'pros': '스카이 블루 크롭 가디건 + 오트밀 A라인 미디 스커트로 허리선이 살고, 메리제인 + 흰 양말로 발랄하게 마무리됩니다.',
        'cons': '미디 기장이 정강이를 덮어 160cm 이하면 다리가 짧아 보일 수 있으니 크롭 가디건으로 허리선을 꼭 살리고, 밝은 크림 스커트는 오염에 주의하세요.',
    },
    'style_note': '10대(15세~) 여성. 스카이 블루 램스울 크롭 가디건에 화이트 티셔츠를 받쳐 입고, 오트밀 A라인 미디 스커트와 블랙 메리제인 플랫, 크림 숄더백으로 단정하고 사랑스러운 가을 등굣길 룩을 구성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 램스울 라운드 넥 크롭 가디건 [스카이 블루]', '스카이 블루', 'regular', 49900,
                    'https://www.musinsa.com/products/4445985',
                    '무신사 스탠다드 우먼즈 램스울 라운드 넥 크롭 가디건 스카이 블루',
                    '이미지의 스카이 블루 크롭 가디건과 동일 상품'),
        'top': ms(MSW, '우먼즈 베이식 크루 넥 티셔츠 [화이트]', '화이트', 'regular', 15900,
                  'https://www.musinsa.com/products/1417691',
                  '무신사 스탠다드 우먼즈 베이식 크루 넥 티셔츠 화이트',
                  '가디건 안에 받쳐 입는 화이트 코튼 티셔츠'),
        'bottom': ms(MSW, '우먼즈 코듀로이 미디 스커트 [크림]', '크림', 'regular', 38900,
                     'https://www.musinsa.com/products/1581259',
                     '무신사 스탠다드 우먼즈 코듀로이 미디 스커트 크림',
                     '이미지는 매끈한 울 A라인 미디 — 실제 상품은 골지 코듀로이 [크림] 미디 스커트'),
        'shoes': ms(MSW, '우먼즈 베어풋 메리 제인 [블랙]', '블랙', 'regular', 79900,
                    'https://www.musinsa.com/products/6996184',
                    '무신사 스탠다드 우먼즈 베어풋 메리 제인 블랙',
                    '이미지의 블랙 메리제인 플랫과 동일 — 발볼이 넓은 편이면 한 사이즈 여유 추천'),
        'accessory': ms('ROSEFIELD (로즈필드)', 'Multi coins Bracelet', '실버/골드', 'regular', 73500,
                        'https://www.29cm.co.kr/products/1961666',
                        '로즈필드 Multi coins Bracelet',
                        '이미지의 가는 체인 팔찌 무드 — 실버·골드 혼합 코인 체인',
                        status=200, verified=True,
                        link_note='HTTP 200 · 페이지 제목 확인: 로즈필드(ROSEFIELD) Multi coins Bracelet - 모든 취향 곁에, 29CM'),
        'sunglasses': reuse('m_30_business_fw', 'sunglasses', '차분한 블랙 스퀘어 프레임 미니멀 안경/선글라스'),
        'bag': reuse('f_20_daily_fw', 'bag', '이미지의 크림 숄더/토트백과 같은 아이보리-크림 톤'),
        'perfume': reuse('m_10_daily_fw', 'perfume', '은은한 비누·솜 향 — 10대 데일리 향으로 가볍게 뿌리기 좋아요'),
        'belt': reuse('f_20_minimal_fw', 'belt', '원형 버클 22mm 레더 벨트 — A라인 스커트 허리선 정리용'),
    },
})

# 3-3. m_10_date_fw
new_looks.append({
    'id': 'm_10_date_fw',
    'title': '10대 남 · 셔츠 레이어드 데일리',
    'subtitle': '차콜 · 아이보리 · 다크 브라운',
    'age_group': '10대', 'gender': 'm', 'season': 'fw',
    'image': '/assets/lookbook/m_10_date_fw.jpg',
    'palette': [['#3b3d42', '차콜'], ['#eee6d4', '아이보리'], ['#4a3324', '다크 브라운']],
    'tags': ['슬랙스', '스트레이트'],
    'model_spec': '모델 기준 174cm · 61kg · 상의 M / 하의 29',
    'fit_notes': {
        'pros': '차콜 울 블루종 + 크림 니티드 폴로 셔츠 + 차콜 슬랙스로 10대 데이트·등교에 모두 어울리는 단정한 캐주얼이고, 브라운 로퍼로 성숙해 보입니다.',
        'cons': '울 블루종은 어깨가 좁으면 오버핏처럼 커 보일 수 있어 정사이즈를 권장하고, 밝은 크림 셔츠는 관리에 신경 쓰세요.',
    },
    'style_note': '10대(15세~) 남성. 차콜 울 블렌드 미니멀 블루종에 아이보리 케이블 니티드 폴로 셔츠를 레이어드하고, 차콜 스트레이트 슬랙스·다크 브라운 페니 로퍼·브라운 크로스백으로 깔끔한 데이트 캐주얼을 완성했습니다.',
    'items': {
        'outer': ms(MS, '울 블렌드 미니멀 블루종 재킷 [차콜 그레이]', '차콜 그레이', 'regular', 129900,
                    'https://www.musinsa.com/products/3405555',
                    '무신사 스탠다드 울 블렌드 미니멀 블루종 재킷 차콜 그레이',
                    '이미지의 차콜 울 블루종과 동일 톤'),
        'top': ms(MS, '케이블 니티드 폴로 셔츠 [아이보리]', '아이보리', 'regular', 49900,
                  'https://www.musinsa.com/products/3879189',
                  '무신사 스탠다드 케이블 니티드 폴로 셔츠 아이보리',
                  '이미지의 크림 칼라 니트 셔츠와 동일 계열 — 안에 흰 티를 받쳐 입어도 좋아요'),
        'bottom': reuse('m_20_minimal_fw', 'bottom', '차콜 그레이 스트레이트 울 슬랙스 — 허리선을 올려 입으면 다리가 길어 보여요'),
        'shoes': reuse('m_30_business_fw', 'shoes', '다크 브라운 페니 로퍼 — 10대 구두 입문으로 무난한 클래식'),
        'accessory': ms('CASIO (카시오)', 'MTP-1374D-1A 남성 메탈밴드 손목시계', '실버', 'regular', 76000,
                        'https://www.musinsa.com/products/846818',
                        '카시오 MTP-1374D-1A 메탈밴드 손목시계',
                        '이미지의 실버 메탈 손목시계와 동일 무드 — 데이트·입시 면접 모두 무난'),
        'sunglasses': reuse('m_30_business_fw', 'sunglasses', '얇은 블랙 스퀘어 프레임 미니멀 안경/선글라스'),
        'bag': ms('STAND OIL (스탠드오일)', 'Oblong bag 오블롱백 / 마론', '마론', 'regular', 119000,
                  'https://www.29cm.co.kr/products/2422337',
                  '스탠드오일 Oblong bag 오블롱백 마론',
                  '이미지의 다크 브라운 크로스백과 유사한 와인빛 브라운',
                  status=200, verified=True,
                  link_note='HTTP 200 · 페이지 제목 확인: 스탠드오일(Stand Oil) Oblong bag 오블롱백 / 마론 - 모든 취향 곁에, 29CM'),
        'perfume': reuse('m_10_daily_fw', 'perfume', '은은한 비누·솜 향 — 10대 데일리 향으로 가볍게 뿌리기 좋아요'),
        'belt': reuse('m_20_daily_fw', 'belt', '30mm 레더 벨트 — 슬랙스 허리선을 깔끔하게'),
    },
})

# 3-4. f_20_gf_mini_fw
new_looks.append({
    'id': 'f_20_gf_mini_fw',
    'title': '20대 여 · 여친룩 미니 스커트',
    'subtitle': '블랙 · 아이보리 · 버건디',
    'age_group': '20대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_20_gf_mini_fw.jpg',
    'palette': [['#17171a', '블랙'], ['#f0eadc', '아이보리'], ['#6e2233', '버건디']],
    'tags': ['여친룩', '미니스커트'],
    'model_spec': '모델 기준 167cm · 48kg · 상의 S / 하의 25',
    'fit_notes': {
        'pros': '블랙 스퀘어 넥 슬림 니트 + 미니 스커트 + 니하이 롱부츠로 허리와 다리 선이 길게 살아나는 대표 여친룩이고, 크롭 블레이저로 허리선까지 잡아 줍니다.',
        'cons': '미니 기장은 움직임이 많을 때 짧아질 수 있어 이너를 챙기고, 롱부츠는 종아리가 여유 있는 핏이라 사이즈표의 종아리 둘레를 꼭 확인하세요.',
    },
    'style_note': '20대 초반 여성. 블랙 리브드 슬림 스퀘어 넥 니트에 블랙 크롭 블레이저를 오픈으로 걸치고, 블랙 플리츠 미니 스커트·블랙 스트랩 슬라우치 롱부츠·버건디 레더 숄더백으로 시크한 여친룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_20_minimal_fw', 'outer', '이미지의 크롭 블랙 자켓과 같은 짧은 기장의 블랙 블레이저 — 오픈 착용으로 허리선을 강조'),
        'top': ms(MSW, '우먼즈 리브드 슬림 스퀘어 넥 니트 [블랙]', '블랙', 'slim', 35900,
                  'https://www.musinsa.com/products/4225526',
                  '무신사 스탠다드 우먼즈 리브드 슬림 스퀘어 넥 니트 블랙',
                  '이미지의 블랙 스퀘어 넥 슬림 니트와 동일 상품'),
        'bottom': ms(MSW, '우먼즈 플리츠 미니 스커트 [블랙]', '블랙', 'regular', 39900,
                     'https://www.musinsa.com/products/2551406',
                     '무신사 스탠다드 우먼즈 플리츠 미니 스커트 블랙',
                     '이미지의 블랙 미니 스커트와 동일 계열(플리츠 주름)'),
        'shoes': ms(MSW, '우먼즈 스트랩 슬라우치 부츠 [블랙]', '블랙', 'regular', 119900,
                    'https://www.musinsa.com/products/6996189',
                    '무신사 스탠다드 우먼즈 스트랩 슬라우치 부츠 블랙',
                    '이미지의 블랙 니하이 롱부츠와 동일 — 굽 4.2~4.8cm, 종아리 여유 핏'),
        'accessory': reuse('f_30_minimal_fw', 'accessory', '골드 청키 오벌 이어링 — 블랙 니트에 포인트'),
        'sunglasses': reuse('m_20_daily_fw', 'sunglasses', '제틀몬스터 뉴 허 01 — 여친룩에 시크한 포인트'),
        'bag': reuse('f_40_classic_fw', 'bag', '이미지의 버건디 숄더백과 동일 색 — 레더 플랩 숄더백 M'),
        'perfume': reuse('f_40_classic_fw', 'perfume', '저녁 데이트에 어울리는 달콤한 플로럴 머스크'),
        'belt': reuse('f_10_daily_fw', 'belt', '23mm 레더 벨트 — 스커트·니트 허리선 정리용'),
    },
})

# 3-5. f_20_gf_midi_slit_fw
new_looks.append({
    'id': 'f_20_gf_midi_slit_fw',
    'title': '20대 여 · 여친룩 슬릿 미디 스커트',
    'subtitle': '버건디 · 크림 · 블랙',
    'age_group': '20대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_20_gf_midi_slit_fw.jpg',
    'palette': [['#7a2a34', '버건디'], ['#efe4d2', '크림'], ['#1c1c1e', '블랙']],
    'tags': ['여친룩', '미디스커트', '슬릿'],
    'model_spec': '모델 기준 168cm · 49kg · 상의 S / 하의 26',
    'fit_notes': {
        'pros': '크롭 랩 니트 + 슬릿 미디 스커트로 허리선이 드러나고, 걸을 때 슬릿으로 다리가 길어 보이는 여친룩입니다. 크림 숏 코트로 밝기를 더했습니다.',
        'cons': '슬릿이 있어 앉을 때 안이 보이지 않게 이너를 챙겨야 하고, 포인티드 힐 앵클부츠는 장시간 착용 시 발이 아플 수 있어요.',
    },
    'style_note': '20대 초반 여성. 아이보리 크로스 랩 크롭 상의에 버건디 슬릿 미디 스커트를 매치하고, 크림 숏 맥 코트·블랙 포인티드 힐 앵클부츠·블랙 숄더백으로 우아한 데이트 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 캐시미어 블렌드 핸드메이드 쇼트 맥 코트 [오트밀]', '오트밀', 'regular', 179900,
                    'https://www.musinsa.com/products/4213377',
                    '무신사 스탠다드 우먼즈 캐시미어 블렌드 핸드메이드 쇼트 맥 코트 오트밀',
                    '이미지의 크림 숏 코트와 동일 톤 — 핸드메이드 캐시미어 블렌드'),
        'top': ms('더엘로(THEELO)', '크로스 랩 블라우스 (Ivory)', '아이보리', 'slim', 99000,
                  'https://www.musinsa.com/products/6098586',
                  '더엘로 크로스 랩 블라우스 Ivory',
                  '이미지는 크롭 랩 니트 — 실제 상품은 같은 크로스 랩 무드의 아이보리 블라우스'),
        'bottom': ms('르반르꼬르', 'Satin slit skirt - MOCHA', '모카', 'slim', 159000,
                     'https://www.wconcept.co.kr/Product/307316631',
                     '르반르꼬르 Satin slit skirt MOCHA',
                     '총장 86.5cm 슬릿 랩 새틴 스커트 — 이미지의 버건디는 모카로 대체(IVORY·BLACK도 전개)',
                     status=200, verified=True,
                     link_note='HTTP 200 (W컨셉) · web_search 색인에서 상품명·가격(르반르꼬르 Satin slit skirt - MOCHA 159,000원) 일치 확인'),
        'shoes': ms('CHARLES & KEITH (찰스앤키스)', '인조 스웨이드 포인티드 힐 앵클 부츠 CK1-90920184', '블랙', 'regular', 90900,
                    'https://www.musinsa.com/products/8024375',
                    '찰스앤키스 인조 스웨이드 포인티드 힐 앵클 부츠 CK1-90920184',
                    '이미지의 블랙 포인티드 힐 앵클부츠와 동일 계열(2colors)'),
        'accessory': reuse('f_30_minimal_fw', 'accessory', '골드 청키 오벌 이어링 — 랩 니트 V라인에 어울려요'),
        'sunglasses': reuse('f_20_minimal_fw', 'sunglasses', '제틀몬스터 뉴 허 01 리사이클드 — 데이트 포인트'),
        'bag': reuse('f_30_minimal_fw', 'bag', '이미지의 블랙 숄더백과 같은 작은 블랙 백'),
        'perfume': reuse('f_20_daily_fw', 'perfume', '상큼한 시트러스 플로럴 — 데이트에 산뜻하게'),
        'belt': reuse('f_20_minimal_fw', 'belt', '22mm 서클 레더 벨트 — 랩 스타일 허리선 정리용'),
    },
})

# 3-6. f_20_bootcut_fw
new_looks.append({
    'id': 'f_20_bootcut_fw',
    'title': '20대 여 · 부츠컷 데님 데일리',
    'subtitle': '다크 인디고 · 아이보리 · 다크 브라운',
    'age_group': '20대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_20_bootcut_fw.jpg',
    'palette': [['#24324a', '다크 인디고'], ['#f1eadb', '아이보리'], ['#4b3225', '다크 브라운']],
    'tags': ['부츠컷'],
    'model_spec': '모델 기준 166cm · 49kg · 상의 S / 하의 26',
    'fit_notes': {
        'pros': '아이보리 피팅 가디건 + 다크 인디고 부츠컷 데님으로 허리·힙 라인이 살고, 밑단 플레어가 다리를 길게 보여 줍니다. 카멜 숏 코트로 균형을 잡았습니다.',
        'cons': '부츠컷은 기장이 길어 앵클부츠 굽 높이에 맞춰 수선이 필요할 수 있고, 밝은 가디건은 비침에 주의하세요.',
    },
    'style_note': '20대 초반 여성. 아이보리 리브드 슬림 가디건에 다크 인디고 부츠컷 데님을 매치하고, 라이트 카키 숏 맥 코트·브라운 앵클부츠·크림 숄더백으로 부드러운 가을 데일리 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 캐시미어 블렌드 핸드메이드 쇼트 맥 코트 [라이트 카키]', '라이트 카키', 'regular', 179900,
                    'https://www.musinsa.com/products/4213378',
                    '무신사 스탠다드 우먼즈 캐시미어 블렌드 핸드메이드 쇼트 맥 코트 라이트 카키',
                    '이미지의 카멜 숏 코트와 유사한 라이트 카키 톤'),
        'top': ms(MSW, '우먼즈 리브드 슬림 가디건 [아이보리]', '아이보리', 'slim', 45900,
                  'https://www.musinsa.com/products/3101622',
                  '무신사 스탠다드 우먼즈 리브드 슬림 가디건 아이보리',
                  '이미지의 아이보리 골지 가디건과 동일 상품'),
        'bottom': ms(MSW, '우먼즈 부츠 컷 데님 팬츠 [다크 블루]', '다크 블루', 'regular', 49900,
                     'https://www.musinsa.com/products/4117024',
                     '무신사 스탠다드 우먼즈 부츠 컷 데님 팬츠 다크 블루',
                     '이미지의 딥 인디고 부츠컷 데님과 동일 계열 — 밑단이 앵클부츠 위로 자연스럽게 떨어집니다'),
        'shoes': reuse('f_40_daily_fw', 'shoes',
                       '이미지는 매끈한 다크 브라운 앵클부츠 — 실제 상품은 스웨이드 폴드 버클 미들부츠 (베이지·브라운)'),
        'accessory': reuse('f_20_daily_fw', 'accessory', '골드 메쉬 손목시계 — 목걸이·이어링 대신 손목 포인트로 충분해요'),
        'sunglasses': ms('BLUE ELEPHANT (블루엘리펀트)', 'JENNER black', '블랙', 'regular', 69900,
                         'https://www.29cm.co.kr/products/3685046',
                         '블루엘리펀트 JENNER black',
                         '캣아이 라인의 블랙 프레임 — 데일리 데님에 포인트',
                         status=200, verified=True,
                         link_note='HTTP 200 · 페이지 제목 확인: BLUE ELEPHANT JENNER black - 모든 취향 곁에, 29CM'),
        'bag': reuse('f_20_daily_fw', 'bag', '이미지의 아이보리 숄더백과 같은 크림 톤 포스트백'),
        'perfume': reuse('f_30_minimal_fw', 'perfume', '차분한 우디 향 — 캐시미어 코트·니트에 잘 어울려요'),
        'belt': reuse('f_10_daily_fw', 'belt', '23mm 레더 벨트 — 가디건·데님 허리선 정리용'),
    },
})

# 3-7. f_30_gf_long_skirt_fw
new_looks.append({
    'id': 'f_30_gf_long_skirt_fw',
    'title': '30대 여 · 여친룩 롱 스커트',
    'subtitle': '초콜릿 브라운 · 아이보리 · 블랙',
    'age_group': '30대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_30_gf_long_skirt_fw.jpg',
    'palette': [['#5e3a26', '초콜릿 브라운'], ['#f0e8d8', '아이보리'], ['#1b1b1d', '블랙']],
    'tags': ['여친룩', '롱스커트'],
    'model_spec': '모델 기준 168cm · 50kg · 상의 S / 하의 26',
    'fit_notes': {
        'pros': '아이보리 피팅 터틀넥 + 초콜릿 브라운 롱 스커트 + 벨트로 허리선이 또렷하게 잡혀 우아하고, 카멜 롱 코트로 세련미를 더했습니다.',
        'cons': '롱 스커트가 발목까지 덮어 160cm 이하면 부츠 굽으로 비율을 맞춰야 하고, 터틀넥은 목이 짧은 편이면 여유 핏을 추천해요.',
    },
    'style_note': '30대 초반 여성. 아이보리 캐시미어 100 터틀넥 니트를 초콜릿 브라운 맥시 스커트에 넣고 블랙 벨트로 허리선을 강조, 카멜 발마칸 롱 코트·다크 브라운 니하이 부츠·블랙 미니백으로 완성한 저녁 데이트 여친룩입니다.',
    'items': {
        'outer': reuse('f_30_minimal_fw', 'outer', '이미지의 카멜 롱 코트와 동일 — 발마칸 로브 코트 [카멜]'),
        'top': ms(MSW, '우먼즈 캐시미어 100 터틀 넥 니트 [아이보리]', '아이보리', 'slim', 89900,
                  'https://www.musinsa.com/products/1595876',
                  '무신사 스탠다드 우먼즈 캐시미어 100 터틀 넥 니트 아이보리',
                  '이미지의 아이보리 피팅 터틀넥과 동일 상품'),
        'bottom': ms(MSW, '우먼즈 맥시 스커트 [다크 브라운]', '다크 브라운', 'regular', 49900,
                     'https://www.musinsa.com/products/5151511',
                     '무신사 스탠다드 우먼즈 맥시 스커트 다크 브라운',
                     '이미지의 초콜릿 브라운 롱 스커트와 동일 톤(매끈한 새틴이 아닌 스트레이트 맥시)'),
        'shoes': ms(MSW, '우먼즈 스트랩 슬라우치 부츠 [다크 브라운]', '다크 브라운', 'regular', 119900,
                    'https://www.musinsa.com/products/6996191',
                    '무신사 스탠다드 우먼즈 스트랩 슬라우치 부츠 다크 브라운',
                    '이미지의 다크 브라운 니하이 부츠와 동일 상품'),
        'accessory': reuse('f_30_minimal_fw', 'accessory', '골드 청키 오벌 이어링 — 로우번 머리에 또렷한 포인트'),
        'sunglasses': ms('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black', '블랙', 'regular', 69900,
                         'https://www.29cm.co.kr/products/4438918',
                         '블루엘리펀트 ASTER black', '동글한 블랙 프레임 — 데이트 선글라스로 가볍게',
                         status=200, verified=True,
                         link_note='HTTP 200 · 페이지 제목 확인: BLUE ELEPHANT ASTER black - 모든 취향 곁에, 29CM'),
        'bag': reuse('f_20_minimal_fw', 'bag', '이미지의 블랙 탑핸들 미니백과 같은 작은 블랙 가방'),
        'perfume': reuse('f_10_daily_fw', 'perfume', '깊고 따뜻한 우디 앰버 — 겨울 저녁 데이트용'),
        'belt': reuse('f_20_minimal_fw', 'belt', '22mm 서클 레더 벨트 — 터틀넥-스커트 경계를 깔끔하게'),
    },
})

# 3-8. f_30_wide_pants_fw
new_looks.append({
    'id': 'f_30_wide_pants_fw',
    'title': '30대 여 · 와이드 슬랙스 비즈니스',
    'subtitle': '네이비 · 아이보리 · 카멜',
    'age_group': '30대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_30_wide_pants_fw.jpg',
    'palette': [['#1f2a44', '네이비'], ['#f3ecdd', '아이보리'], ['#b07b4e', '카멜']],
    'tags': ['와이드팬츠'],
    'model_spec': '모델 기준 167cm · 51kg · 상의 S / 하의 27',
    'fit_notes': {
        'pros': '네이비 테일러드 블레이저 + 아이보리 드레이프 블라우스 + 하이웨이스트 와이드 슬랙스로 출근·모임 모두 어울리는 시크한 실루엣이고, 카멜 토트백으로 포인트를 줍니다.',
        'cons': '와이드 슬랙스가 길어 힐을 신지 않으면 바닥이 끌릴 수 있어 굽 5cm 이상 펌프스나 수선을 권장해요.',
    },
    'style_note': '30대 초반 여성. 네이비 오버사이즈 블레이저에 아이보리 셔링 타이 블라우스를 넣고, 하이웨이스트 네이비 와이드 슬랙스·블랙 미들힐 펌프스·카멜 토트백으로 도시적인 오피스 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 오버사이즈 블레이저 [네이비]', '네이비', 'over', 99900,
                    'https://www.musinsa.com/products/1618311',
                    '무신사 스탠다드 우먼즈 오버사이즈 블레이저 네이비',
                    '이미지의 네이비 테일러드 자켓과 같은 네이비 블레이저(오버사이즈 실루엣)'),
        'top': ms(MSW, '우먼즈 볼륨 셔링 타이 블라우스 [아이보리]', '아이보리', 'regular', 49900,
                  'https://www.musinsa.com/products/4622183',
                  '무신사 스탠다드 우먼즈 볼륨 셔링 타이 블라우스 아이보리',
                  '이미지는 카울 드레이프 블라우스 — 실제 상품은 셔링 타이 아이보리 블라우스'),
        'bottom': ms(MSW, '우먼즈 하이 웨이스트 와이드 히든 밴딩 슬랙스 [네이비]', '네이비', 'wide', 49900,
                     'https://www.musinsa.com/products/2551393',
                     '무신사 스탠다드 우먼즈 하이 웨이스트 와이드 히든 밴딩 슬랙스 네이비',
                     '이미지의 하이웨이스트 네이비 와이드 슬랙스와 동일 — 밴딩이라 허리 편안'),
        'shoes': reuse('f_40_classic_fw', 'shoes', '이미지의 블랙 슬링백 펌프스 — 실제 상품은 미들힐 펌프스 (블랙)'),
        'accessory': reuse('f_20_daily_fw', 'accessory', '이미지의 골드 메탈 손목시계와 동일 무드'),
        'sunglasses': ms('BLUE ELEPHANT (블루엘리펀트)', 'JENNER black', '블랙', 'regular', 69900,
                         'https://www.29cm.co.kr/products/3685046',
                         '블루엘리펀트 JENNER black', '출근길 선글라스로 세련된 포인트',
                         status=200, verified=True,
                         link_note='HTTP 200 · 페이지 제목 확인: BLUE ELEPHANT JENNER black - 모든 취향 곁에, 29CM'),
        'bag': reuse('f_40_daily_fw', 'bag', '이미지의 카멜 구조적 토트백과 유사한 스테인 브라운 토트백'),
        'perfume': reuse('f_30_minimal_fw', 'perfume', '우디 보타닉 향 — 오피스 데이에 부담 없는 잔향'),
        'belt': reuse('f_10_daily_fw', 'belt', '23mm 레더 벨트 — 블레이저 오픈 착용 시 허리선 정리용'),
    },
})

# 3-9. f_30_hline_skirt_fw
new_looks.append({
    'id': 'f_30_hline_skirt_fw',
    'title': '30대 여 · H라인 미디 스커트 클래식',
    'subtitle': '트위드 크림 · 블랙 · 버건디',
    'age_group': '30대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_30_hline_skirt_fw.jpg',
    'palette': [['#d9cfb8', '트위드 크림'], ['#1c1c1e', '블랙'], ['#6e2433', '버건디']],
    'tags': ['미디스커트', 'H라인'],
    'model_spec': '모델 기준 166cm · 51kg · 상의 S / 하의 27',
    'fit_notes': {
        'pros': '트위드 자켓 + H라인 미디 스커트 + 미들힐 펌프스로 허리선이 잡혀 단정하고 세련된 클래식 오피스 룩입니다. 버건디 플랩백이 포인트를 줍니다.',
        'cons': 'H라인 미디는 허벅지에 붙으면 보행이 불편할 수 있어 한 사이즈 여유를 권장하고, 트위드 자켓이 크롭 기장이라 허리 둘레를 확인하세요.',
    },
    'style_note': '30대 초반 여성. 부클 트위드 자켓에 아이보리 크루넥 니트를 받쳐 입고, 블랙 벨베틴 H라인 미디 스커트·블랙 미들힐 펌프스·버건디 레더 숄더백으로 격식 있는 미팅·모임 룩을 구성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 울 블렌드 부클 트위드 재킷 [라이트 카키]', '라이트 카키', 'regular', 129900,
                    'https://www.musinsa.com/products/5151492',
                    '무신사 스탠다드 우먼즈 울 블렌드 부클 트위드 재킷 라이트 카키',
                    '이미지는 하운드투스 벨티드 트위드 자켓 — 실제 상품은 부클 트위드 [라이트 카키](허리 벨트는 별도 벨트로 연출)'),
        'top': reuse('f_20_daily_fw', 'top', '이미지의 베이지 니트 인너와 같은 밝은 캐시미어 크루넥 [아이보리]'),
        'bottom': ms(MSW, '우먼즈 벨베틴 미디 스커트 [블랙]', '블랙', 'slim', 59900,
                     'https://www.musinsa.com/products/6501169',
                     '무신사 스탠다드 우먼즈 벨베틴 미디 스커트 블랙',
                     '이미지의 블랙 H라인 미디 스커트와 같은 스트레이트 미디 기장'),
        'shoes': reuse('f_40_classic_fw', 'shoes', '이미지의 블랙 펌프스와 동일 — 데일리 미들힐 펌프스 (블랙)'),
        'accessory': reuse('f_40_classic_fw', 'accessory', '이미지의 펄 포인트 — 펄 귀걸이는 별도 매칭 추천'),
        'sunglasses': ms('BLUE ELEPHANT (블루엘리펀트)', 'MIA leopard', '레오파드', 'regular', 49900,
                         'https://www.29cm.co.kr/products/2900576',
                         '블루엘리펀트 MIA leopard',
                         '레오파드 패턴 프레임 — 트위드 자켓과 잘 어울리는 포인트',
                         status=200, verified=True,
                         link_note='HTTP 200 · 페이지 제목 확인: BLUE ELEPHANT MIA leopard - 모든 취향 곁에, 29CM'),
        'bag': reuse('f_40_classic_fw', 'bag', '이미지의 버건디 플랩 숄더백과 동일 상품'),
        'perfume': reuse('f_30_minimal_fw', 'perfume', '차분한 우디·머스크 — 트위드 룩에 어울리는 잔향'),
        'belt': reuse('f_20_minimal_fw', 'belt', '22mm 서클 레더 벨트 — 트위드 자켓 위 허리선 강조용'),
    },
})

# 3-10. f_40_long_skirt_fw
new_looks.append({
    'id': 'f_40_long_skirt_fw',
    'title': '40대+ 여 · 플리츠 롱 스커트 클래식',
    'subtitle': '버건디 · 차콜 · 아이보리',
    'age_group': '40대+', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_40_long_skirt_fw.jpg',
    'palette': [['#6b2531', '버건디'], ['#3c3d41', '차콜'], ['#ece4d2', '아이보리']],
    'tags': ['롱스커트', '플리츠'],
    'model_spec': '모델 기준 164cm · 52kg · 상의 M / 하의 27',
    'fit_notes': {
        'pros': '차콜 캐시미어 터틀넥 + 플리츠 롱 스커트 + 아이보리 롱 코트로 허리선이 잡혀 우아한 40대 클래식이 완성됩니다. 벨트로 상하체 비율도 좋아 보여요.',
        'cons': '플리츠 롱 스커트는 정강이에서 주름이 퍼져 하체가 커 보일 수 있어 상의는 슬림하게, 코트는 오픈으로 입으세요.',
    },
    'style_note': '40대 중반 여성. 차콜 캐시미어 터틀넥을 버건디 플리츠 롱 스커트에 넣고 벨트로 허리를 정리한 뒤, 아이보리 체스터 롱 코트·블랙 롱부츠·블랙 숄더백으로 우아한 겨울 클래식 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 캐시미어 블렌드 더블 체스터 롱 코트 [오트밀]', '오트밀', 'regular', 229900,
                    'https://www.musinsa.com/products/2518474',
                    '무신사 스탠다드 우먼즈 캐시미어 블렌드 더블 체스터 롱 코트 오트밀',
                    '이미지의 아이보리 롱 코트와 동일 톤 — 더블 체스터 핸드메이드 코트'),
        'top': reuse('f_30_minimal_fw', 'top', '이미지는 차콜 그레이 — 실제 상품은 [프리미엄] 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ms(MSW, '우먼즈 플리츠 롱 스커트 [블랙]', '블랙', 'regular', 29900,
                     'https://www.musinsa.com/products/2392485',
                     '무신사 스탠다드 우먼즈 플리츠 롱 스커트 블랙',
                     '이미지의 버건디 울 플리츠 롱 스커트 — 실제 상품은 블랙 아울렛 플리츠 롱 스커트'),
        'shoes': ms(MSW, '우먼즈 스트랩 슬라우치 부츠 [블랙]', '블랙', 'regular', 119900,
                    'https://www.musinsa.com/products/6996189',
                    '무신사 스탠다드 우먼즈 스트랩 슬라우치 부츠 블랙',
                    '이미지의 블랙 니하이 롱부츠와 동일 — 종아리 여유 핏'),
        'accessory': reuse('f_30_minimal_fw', 'accessory', '골드 청키 오벌 이어링 — 볼륨 보브에 균형을 주는 포인트'),
        'sunglasses': ms('BLUE ELEPHANT (블루엘리펀트)', 'BOND taupe crystal', '토프 크리스탈', 'regular', 69900,
                         'https://www.29cm.co.kr/products/4438920',
                         '블루엘리펀트 BOND taupe crystal', '토프 컬러 프레임 — 부드러운 겨울 코트와 잘 어울려요',
                         status=200, verified=True,
                         link_note='HTTP 200 · 페이지 제목 확인: BLUE ELEPHANT BOND taupe crystal - 모든 취향 곁에, 29CM'),
        'bag': reuse('f_40_daily_fw', 'bag', '이미지의 블랙 숄더백과 같은 오소이 토니 호보 [블랙]'),
        'perfume': reuse('m_40_casual_fw', 'perfume', '스파이시 우디 — 겨울 롱코트에 어울리는 깊은 잔향'),
        'belt': reuse('f_20_minimal_fw', 'belt', '22mm 서클 레더 벨트 — 터틀넥-스커트 허리선 정리용'),
    },
})

# 3-11. f_40_straight_pants_fw
new_looks.append({
    'id': 'f_40_straight_pants_fw',
    'title': '40대+ 여 · 스트레이트 팬츠 비즈니스',
    'subtitle': '카멜 · 아이보리 · 블랙',
    'age_group': '40대+', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_40_straight_pants_fw.jpg',
    'palette': [['#b8895c', '카멜'], ['#f2ebdc', '아이보리'], ['#1c1c1e', '블랙']],
    'tags': ['스트레이트'],
    'model_spec': '모델 기준 165cm · 52kg · 상의 M / 하의 27',
    'fit_notes': {
        'pros': '카멜 롱 코트 + 아이보리 실크 블라우스 + 크림 스트레이트 팬츠로 세련된 오피스 클래식이 완성되고, 블랙 펌프스·토트백으로 무게감을 잡았습니다.',
        'cons': '크림 팬츠는 속옷 비침·주름에 주의해야 하고, 카멜 코트와 밝은 이너가 겹치면 전체가 밝아 보일 수 있어 블랙 소품으로 포인트를 주세요.',
    },
    'style_note': '40대 중반 여성. 카멜 캐시미어 블렌드 발마칸 롱 코트를 오픈으로 걸치고 아이보리 스카프 타이 블라우스를 크림 스트레이트 슬랙스에 넣어, 블랙 미들힐 펌프스·블랙 레더 토트백으로 격식 있는 출근 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 캐시미어 블렌드 핸드메이드 발마칸 로브 코트 [카멜]', '카멜', 'regular', 249900,
                    'https://www.musinsa.com/products/4224137',
                    '무신사 스탠다드 우먼즈 캐시미어 블렌드 핸드메이드 발마칸 로브 코트 카멜',
                    '이미지의 카멜 테일러드 롱 코트와 같은 카멜 롱 코트'),
        'top': ms(MSW, '우먼즈 스카프 타이 블라우스 [아이보리]', '아이보리', 'regular', 49900,
                  'https://www.musinsa.com/products/5661615',
                  '무신사 스탠다드 우먼즈 스카프 타이 블라우스 아이보리',
                  '이미지의 아이보리 실크 블라우스 — 실제 상품은 스카프 타이 블라우스'),
        'bottom': ms(MSW, '우먼즈 슬림 스트레이트 히든 밴딩 슬랙스 [크림]', '크림', 'slim', 49900,
                     'https://www.musinsa.com/products/1882188',
                     '무신사 스탠다드 우먼즈 슬림 스트레이트 히든 밴딩 슬랙스 크림',
                     '이미지의 오프화이트 스트레이트 팬츠와 동일 톤 — 밴딩이라 허리 편안'),
        'shoes': reuse('f_40_classic_fw', 'shoes', '이미지의 블랙 펌프스와 동일 — 데일리 미들힐 펌프스 (블랙)'),
        'accessory': reuse('f_40_classic_fw', 'accessory', '이미지의 펄·골드 포인트 — 오벌 펄 골드 톤 시계'),
        'sunglasses': ms('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black', '블랙', 'regular', 69900,
                         'https://www.29cm.co.kr/products/4438918',
                         '블루엘리펀트 ASTER black', '동글한 블랙 프레임 — 출근길 선글라스로 무난',
                         status=200, verified=True,
                         link_note='HTTP 200 · 페이지 제목 확인: BLUE ELEPHANT ASTER black - 모든 취향 곁에, 29CM'),
        'bag': reuse('f_20_minimal_fw', 'bag', '이미지의 블랙 구조적 토트백과 같은 오소이 토트 브로클 [블랙]'),
        'perfume': reuse('m_40_classic_fw', 'perfume', '차분한 우디 플로럴 — 격식 있는 자리에 어울리는 잔향'),
        'belt': reuse('f_10_daily_fw', 'belt', '23mm 레더 벨트 — 블라우스 인-팬츠 허리선 정리용'),
    },
})

# 3-12. m_20_bf_date_fw
new_looks.append({
    'id': 'm_20_bf_date_fw',
    'title': '20대 남 · 남친룩 테일러드 코트',
    'subtitle': '블랙 · 차콜 · 화이트',
    'age_group': '20대', 'gender': 'm', 'season': 'fw',
    'image': '/assets/lookbook/m_20_bf_date_fw.jpg',
    'palette': [['#141416', '블랙'], ['#3c3d41', '차콜'], ['#f4f2ee', '화이트']],
    'tags': ['남친룩', '슬랙스'],
    'model_spec': '모델 기준 184cm · 72kg · 상의 L / 하의 31',
    'fit_notes': {
        'pros': '블랙 피팅 터틀넥 + 테일러드 코트 + 하이웨이스트 슬랙스로 목선과 다리가 길어 보이는 대표 남친룩이고, 블랙 더비로 발끝까지 단정합니다.',
        'cons': '블랙 터틀넥·블랙 팬츠·블랙 더비가 겹쳐 어둡게 보일 수 있어 코트를 차콜·그레이로 살짝 밝히거나 밝은 시계로 포인트를 주세요.',
    },
    'style_note': '20대 초반 남성. 블랙 캐시미어 블렌드 터틀넥을 하이웨이스트 블랙 슬랙스에 넣고 벨트로 허리를 정리한 뒤, 블랙 오버사이즈 싱글 코트·블랙 3홀 더비·실버 메탈 시계로 분위기 있는 남친룩을 완성했습니다.',
    'items': {
        'outer': ms(MS, '캐시미어 블렌드 오버사이즈 싱글 코트 [블랙]', '블랙', 'over', 199900,
                    'https://www.musinsa.com/products/865862',
                    '무신사 스탠다드 캐시미어 블렌드 오버사이즈 싱글 코트 블랙',
                    '이미지의 차콜 테일러드 롱 코트 — 실제 상품은 블랙 오버사이즈 싱글 코트'),
        'top': ms(MS, '캐시미어 블렌드 터틀 넥 니트 [블랙]', '블랙', 'slim', 51900,
                  'https://www.musinsa.com/products/1131993',
                  '무신사 스탠다드 캐시미어 블렌드 터틀 넥 니트 블랙',
                  '이미지의 블랙 피팅 터틀넥과 동일 상품'),
        'bottom': reuse('m_30_minimal_fw', 'bottom', '이미지의 하이웨이스트 블랙 슬랙스와 동일 계열 — 스트레이트 히든 밴딩'),
        'shoes': reuse('m_20_minimal_fw', 'shoes', '이미지의 블랙 3홀 더비와 동일 계열 — 닥터마틴 1461 블랙'),
        'accessory': reuse('m_20_minimal_fw', 'accessory', '이미지의 실버 메탈 드레스 워치 — 티쏘 PRX 40mm 쿼츠'),
        'sunglasses': reuse('m_20_daily_fw', 'sunglasses', '제틀몬스터 뉴 허 01 — 데이트에 시크한 포인트'),
        'bag': reuse('m_30_minimal_fw', 'bag', '이미지에 가방이 없는 룩 — 블랙 미니멀 오블롱백 추가 옵션'),
        'perfume': reuse('m_20_minimal_fw', 'perfume', '우디 머스크 — 저녁 데이트에 어울리는 잔향'),
        'belt': reuse('m_20_daily_fw', 'belt', '30mm 레더 벨트 — 터틀넥 인-팬츠 허리선 정리용'),
    },
})

# ── 4) 기존 14룩 메타 보강 (tags · model_spec · fit_notes) ─────
existing_meta = {
    'f_10_daily_fw': (['스트레이트 데님'], '모델 기준 162cm · 47kg · 상의 S / 하의 25',
        '크림 트위드 재킷 + 네이비 스트라이프 니트 조합이 화사하고, 스트레이트 데님으로 10대답게 가볍습니다.',
        '크롭 트위드가 짧아 상의가 두꺼우면 허리 라인이 부해 보일 수 있어요.'),
    'm_10_daily_fw': (['스트레이트 데님'], '모델 기준 176cm · 63kg · 상의 M / 하의 30',
        '차콜 패딩 + 멜란지 후드의 무난한 데일리로, 스트레이트 데님 핏이 깔끔합니다.',
        '오버사이즈 후드가 패딩 안에 겹치면 목·어깨가 답답할 수 있어요.'),
    'f_20_daily_fw': (['스트레이트 데님'], '모델 기준 168cm · 49kg · 상의 S / 하의 26',
        '아이보리 크롭 패딩 + 화이트 니트로 얼굴이 밝아지고, 라이트 데님이 다리를 길게 보여 줍니다.',
        '화이트 니트는 밀착 시 비침·주름이 보이기 쉬워 이너를 신경 써야 해요.'),
    'f_20_minimal_fw': (['미디스커트', '플리츠'], '모델 기준 169cm · 50kg · 상의 S / 하의 26',
        '블랙 크롭 블레이저 + 플리츠 미디 스커트로 허리선이 살고, 첼시 부츠로 발목이 슬림해 보입니다.',
        '미디 플리츠 기장이 정강이 중간이라 키가 크면 짧게 느껴질 수 있어요.'),
    'm_20_daily_fw': (['스트레이트 데님'], '모델 기준 182cm · 70kg · 상의 L / 하의 31',
        '블랙 퍼퍼 + 멜란지 후드의 정석 꾸안꾸로, 라이트 데님으로 하체가 가볍습니다.',
        '후드와 퍼퍼를 같이 입으면 목선이 묻혀 어깨가 넓어 보일 수 있어요.'),
    'm_20_minimal_fw': (['스트레이트 슬랙스'], '모델 기준 181cm · 71kg · 상의 L / 하의 31',
        '네이비 블루종 + 아이보리 크루넥의 60-30-10 배색이 깔끔하고, 스트레이트 울 슬랙스가 다리를 길게 합니다.',
        '울 슬랙스는 정기 케어가 필요하고, 상의를 넣어 입으면 슬림 핏이 부담스러울 수 있어요.'),
    'f_30_business_fw': (['스트레이트 슬랙스'], '모델 기준 167cm · 51kg · 상의 S / 하의 27',
        '오트밀 롱 코트 + 화이트 니트의 밝은 배색이 얼굴을 밝히고, 카키브라운 슬랙스로 다리가 길어 보입니다.',
        '롱 코트는 키 160cm 이하면 발목까지 덮여 답답할 수 있어요.'),
    'f_30_minimal_fw': (['와이드팬츠'], '모델 기준 168cm · 51kg · 상의 S / 하의 27',
        '카멜 로브 코트 + 블랙 터틀넥 대비가 세련되고, 크림 와이드 슬랙스로 허리선이 강조됩니다.',
        '크림 와이드 슬랙스는 구김이 잘 생겨 다리미가 필요해요.'),
    'm_30_business_fw': (['테이퍼드 슬랙스'], '모델 기준 180cm · 72kg · 상의 L / 하의 32',
        '네이비 싱글 코트 + 카멜 하프집업으로 출근·미팅 모두 어울리고, 테이퍼드 슬랙스가 단정합니다.',
        '네이비 코트 안에 카멜 니트를 겹치면 무게감이 있어 170cm 이하면 코트 기장을 확인하세요.'),
    'm_30_minimal_fw': (['스트레이트 슬랙스'], '모델 기준 181cm · 72kg · 상의 L / 하의 32',
        '차콜 발마칸 + 아이보리 터틀넥이 목선을 살리고, 블랙 첼시 부츠로 발끝까지 깔끔합니다.',
        '발마칸 오버사이즈는 어깨가 좁으면 부해 보일 수 있어요.'),
    'm_40_classic_fw': (['테이퍼드 슬랙스'], '모델 기준 178cm · 74kg · 상의 L / 하의 32',
        '바로크 브라운 발마칸 + 아이보리 크루넥의 클래식 배색에 네이비 슬랙스로 안정감을 줍니다.',
        '브라운·네이비 조합은 조명에 따라 탁해 보일 수 있어 밝은 셔츠로 보완하세요.'),
    'm_40_casual_fw': (['스트레이트 슬랙스'], '모델 기준 177cm · 73kg · 상의 L / 하의 32',
        '올리브 필드 자켓 + 더스티 베이지 니트가 부담 없이 세련되고, 차콜 슬랙스로 정돈됩니다.',
        '퀼팅 자켓이 두꺼워 니트와 겹치면 상체가 커 보일 수 있어요.'),
    'f_40_classic_fw': (['스트레이트 슬랙스'], '모델 기준 165cm · 53kg · 상의 M / 하의 28',
        '네이비 트위드 재킷 + 아이보리 니트로 단정하고, 스트레이트 슬랙스·펌프스로 다리선이 깔끔합니다.',
        '트위드 크롭 기장이 짧아 허리 둘레가 신경 쓰이면 한 사이즈 업을 추천해요.'),
    'f_40_daily_fw': (['스트레이트 슬랙스'], '모델 기준 166cm · 53kg · 상의 M / 하의 28',
        '베이지 체스터 코트 + 버터 크림 니트의 부드러운 배색이 얼굴을 화사하게 합니다.',
        '라이트 브라운 슬랙스는 붉은 기가 있어 상의 색과 겹치면 탁해 보일 수 있어요.'),
}
for lid, (tags, spec, pros, cons) in existing_meta.items():
    l = looks[lid]
    l['tags'] = tags
    l['model_spec'] = spec
    l['fit_notes'] = {'pros': pros, 'cons': cons}

# ── 5) 신규 룩 item_count/verified_count 계산 후 dict에 등록 ──────
for l in new_looks:
    l['item_count'] = sum(1 for v in l['items'].values() if v)
    l['verified_count'] = sum(1 for v in l['items'].values() if v and v.get('link_verified'))
    looks[l['id']] = l

# ── 6) 여성 우선 정렬 ─────────────────────────────────────────
order = [
    'f_10_daily_fw', 'f_10_pleated_fw', 'f_10_midi_skirt_fw', 'm_10_daily_fw', 'm_10_date_fw',
    'f_20_daily_fw', 'f_20_minimal_fw', 'f_20_gf_mini_fw', 'f_20_gf_midi_slit_fw', 'f_20_bootcut_fw',
    'm_20_daily_fw', 'm_20_minimal_fw', 'm_20_bf_date_fw',
    'f_30_business_fw', 'f_30_minimal_fw', 'f_30_gf_long_skirt_fw', 'f_30_wide_pants_fw', 'f_30_hline_skirt_fw',
    'm_30_business_fw', 'm_30_minimal_fw',
    'f_40_classic_fw', 'f_40_daily_fw', 'f_40_long_skirt_fw', 'f_40_straight_pants_fw',
    'm_40_classic_fw', 'm_40_casual_fw',
]
assert set(order) == set(looks.keys()), set(looks.keys()) ^ set(order)
assert len(order) == 26
d['looks'] = [looks[i] for i in order]

# item_count / verified_count 재계산 (기존 룩 포함)
for l in d['looks']:
    l['item_count'] = sum(1 for v in l['items'].values() if v)
    l['verified_count'] = sum(1 for v in l['items'].values() if v and v.get('link_verified'))

# ── 7) meta 갱신 ──────────────────────────────────────────────
items = [v for l in d['looks'] for v in l['items'].values() if v]
m = d['meta']
m['version'] = 'v4.3-phase2'
m['updated_at'] = '2026-12-26'
m['total_looks'] = len(d['looks'])
m['age_groups'] = ['10대', '20대', '30대', '40대+']
m['concepts'] = {'daily': '데일리', 'minimal': '미니멀', 'business': '비즈니스', 'classic': '클래식', 'gf': '여친룩', 'bf': '남친룩'}
m['notice'] = ('모든 사진은 AI 스타일 참고 이미지이며 실제 판매 상품과 색상·디테일이 다를 수 있습니다. '
               '가격은 2026-12-26 확인일 기준 예상가(정가·할인가 변동)이며 링크는 검증 결과를 함께 표기했습니다. '
               '후기는 원사이트(상품 페이지 후기 탭)에서 확인할 수 있습니다.')
m['verification_legend'] = {
    'link_verified': 'true = HTTP 200 확인 또는 검색/페이지에서 동일 상품명·가격 확인, false = curl 봇차단(403)으로 검색 색인·페이지 제목으로 상품명 일치 확인',
    'http_status': '2026-12-26 curl 기준 응답 코드 (403 = Cloudflare 등 봇차단)',
}
m['stats'] = {
    'items_total': len(items),
    'items_with_url': sum(1 for v in items if v.get('product_url')),
    'links_verified_http200_or_content': sum(1 for v in items if v.get('link_verified')),
    'links_pdp_but_botblocked': sum(1 for v in items if v.get('product_url') and not v.get('link_verified')),
    'links_no_deeplink': sum(1 for v in items if not v.get('product_url')),
}
m['lookbook_style'] = 'v4.1 editorial studio + Phase2 12 new cuts (2026-12-26)'
m['phase2'] = {
    'kids_removed': ['m_kids_daily_fw', 'f_kids_daily_fw'],
    'women_looks': sum(1 for l in d['looks'] if l['gender'] == 'f'),
    'men_looks': sum(1 for l in d['looks'] if l['gender'] == 'm'),
    'teen_note': '10대는 15세~ 기준, 단정·비성적 스타일링. 선택 5종 모두 성인과 동일하게 활성화.',
    'model_spec_note': '모델 기준 값은 AI 룩북 피규어의 참고 비율(가상)이며 실제 판매 상품의 착용 모델 사이즈가 아닙니다.',
}

json.dump(d, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('looks', len(d['looks']), 'women', m['phase2']['women_looks'], 'men', m['phase2']['men_looks'])
print('items', m['stats'])
from collections import Counter
print(Counter(l['gender'] for l in d['looks']))
print(Counter(l['age_group'] for l in d['looks']))
nulls = [(l['id'], k) for l in d['looks'] for k, v in l['items'].items() if not v]
print('null items:', nulls)
nospec = [l['id'] for l in d['looks'] if not l.get('model_spec') or not l.get('fit_notes') or not l.get('tags')]
print('missing meta:', nospec)
