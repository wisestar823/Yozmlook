#!/usr/bin/env python3
"""요즘룩 Phase 3 카탈로그 빌더 (v4.4 · 2026-12-26)
- 키즈 2룩 복원 (v4.1 스튜디오 컷 · data/archive_kids_looks.json 기반, model_spec/fit_notes/tags 보강, belt·sunglasses null 유지)
- 신규 20룩 추가 (10대 여 2 · 20대 여 5 · 30대 여 4 · 40대+ 여 4 · 20대 남 1 · 30대 남 2 · 40대+ 남 2) → 총 48룩 (여 33 · 남 15)
- 여성 우선 정렬: 키즈 → 연령 오름차순, 같은 연령 안에서 여성 먼저
"""
import json, copy, collections

SRC = 'assets/catalog_v3.json'
DST = 'assets/catalog_v3.json'
KIDS_ARCHIVE = 'data/archive_kids_looks.json'

d = json.load(open(SRC, encoding='utf-8'))
looks = {l['id']: l for l in d['looks']}
assert len(looks) == 26, len(looks)

MSW = 'MUSINSA STANDARD WOMAN'
MS = 'MUSINSA STANDARD'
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
    assert it is not None, (look_id, slot)
    if note is not None:
        it['note'] = note
    return it


def add_look(look):
    looks[look['id']] = look
    return look


# ── 1) 키즈 2룩 복원 (v4.1 스튜디오 컷) ────────────────────────────────
kids_archive = json.load(open(KIDS_ARCHIVE, encoding='utf-8'))['looks']
kids_meta = {
    'm_kids_daily_fw': {
        'title': '키즈 남 · 클래식 데일리',
        'age_group': '키즈',
        'tags': ['코듀로이', '와이드팬츠'],
        'model_spec': '모델 기준 132cm · 29kg · 상의 130 / 하의 130',
        'fit_notes': {
            'pros': '네이비 퀼팅 코트 + 크림 케이블 니트 + 코듀로이 와이드 팬츠 조합이라 따뜻하면서 단정하고, 키즈 스니커즈·백팩으로 뛰어놀기 편해요.',
            'cons': '사진의 네이비 퀼팅은 해당 모델이 블랙/베이지/카키 3색 전개라 네이비는 다른 브랜드 퀼팅 코트로 대체가 필요하고, 와이드 팬츠는 길이가 길면 발목에 걸릴 수 있어 사이즈 확인이 필요해요.',
        },
        'notes': '키즈(10대 이하) 룩 — 선글라스·벨트는 착용하지 않아 각각 null(해당 없음), 신발은 키즈 스니커즈만. 향수는 어린이 안전을 위해 저자극 키즈 헤어 퍼퓸 미스트로 대체.',
    },
    'f_kids_daily_fw': {
        'title': '키즈 여 · 포근한 데일리',
        'age_group': '키즈',
        'tags': ['와이드 데님'],
        'model_spec': '모델 기준 128cm · 27kg · 상의 120 / 하의 120',
        'fit_notes': {
            'pros': '오트밀 체크 울 코트 + 아이보리 케이블 니트 + 데님 와이드 팬츠로 포근하고 단정한 주말 나들이 룩이고, 베베드피노 × 푸마 키즈 스니커즈로 발이 편해요.',
            'cons': '코트 판매 사이즈가 85~100(베이비)이라 8세(130)는 상위 사이즈나 동일 라인 키즈 코트 확인이 필요하고, 미니 크로스백은 키즈 사이즈라 소지품이 많으면 작을 수 있어요.',
        },
        'notes': '키즈(10대 이하) 룩 — 선글라스·벨트는 착용하지 않아 각각 null(해당 없음), 신발은 베베드피노 × 푸마 키즈 스니커즈(BP41AS702). 향수는 저자극 키즈 헤어 퍼퓸 미스트로 대체.',
    },
}
for kl in kids_archive:
    kid = copy.deepcopy(kl)
    meta = kids_meta[kid['id']]
    kid.update(meta)
    kid['image'] = '/assets/lookbook/%s.jpg' % kid['id']
    kid['item_count'] = sum(1 for v in kid['items'].values() if v)
    kid['verified_count'] = sum(1 for v in kid['items'].values() if v and v.get('link_verified'))
    looks[kid['id']] = kid

# ── 2) 신규 20룩 ───────────────────────────────────────────────────────

# 2-1. f_10_denim_skirt_fw
add_look({
    'id': 'f_10_denim_skirt_fw',
    'title': '10대 여 · 데님 미디 스커트 니트',
    'subtitle': '데님 · 아이보리 · 브라운',
    'age_group': '10대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_10_denim_skirt_fw.jpg',
    'palette': [['#7f9cbd', '데님'], ['#f0ead9', '아이보리'], ['#5a3a28', '브라운']],
    'tags': ['데님 스커트', '미디스커트'],
    'model_spec': '모델 기준 162cm · 47kg · 상의 S / 하의 25',
    'fit_notes': {
        'pros': '네이비 가디건 + 아이보리 케이블 니트 위에 라이트 인디고 데님 미디 스커트를 매치해 단정하고 산뜻한 등굣길 룩이고, 브라운 로퍼와 화이트 삭스로 가을 감성까지 살립니다.',
        'cons': '데님 미디 스커트는 앞트임이 있어 계단·앉을 때를 대비해 이너 반바지를 함께 입는 게 안전하고, 상품은 라이트 인디고 외 딥 인디고·워시드 블랙 색상도 있어 색을 확인하세요.',
    },
    'style_note': '10대(15세~) 여성. 네이비 램스울 가디건을 아이보리 크루넥 니트 위에 오픈으로 걸치고, 라이트 인디고 데님 미디 스커트와 브라운 셔링 페니 로퍼(화이트 삭스)·크림 미니 숄더백으로 단정하고 산뜻한 등굣길 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 램스울 가디건 [네이비]', '네이비', 'regular', 49900,
                    'https://www.musinsa.com/products/4135910',
                    '무신사 스탠다드 우먼즈 램스울 가디건 네이비',
                    '이미지는 크롭 기장 — 실제 상품은 스탠다드 기장 램스울 가디건(후기 67개, 40% 29,890원)'),
        'top': ms(MSW, '우먼즈 미니멀 크루 넥 니트 [베이지]', '베이지', 'regular', 56900,
                  'https://www.musinsa.com/products/1635339',
                  '무신사 스탠다드 우먼즈 미니멀 크루 넥 니트 베이지',
                  '이미지는 아이보리 케이블 니트 — 실제 상품은 베이지 미니멀 크루 넥 니트(후기 64개)'),
        'bottom': ms(MSW, '우먼즈 데님 미디 스커트 [라이트 인디고]', '라이트 인디고', 'regular', 45900,
                     'https://www.musinsa.com/products/1645760',
                     '무신사 스탠다드 우먼즈 데님 미디 스커트 라이트 인디고',
                     '이미지와 같은 라이트 워시 데님 미디 스커트 — 후기 1,093개·평점 4.8, 45% 25,190원'),
        'shoes': reuse('f_10_pleated_fw', 'shoes', '이미지는 브라운 페니 로퍼 + 화이트 삭스 — 우먼즈 스웨이드 셔링 페니 로퍼 [브라운]'),
        'accessory': reuse('f_10_pleated_fw', 'accessory', '실버 메탈 손목시계 — 10대 손목에 맞게 시계줄 조정'),
        'sunglasses': reuse('f_10_daily_fw', 'sunglasses', None),
        'bag': reuse('f_10_midi_skirt_fw', 'bag', '이미지는 크림 미니 숄더백 — 스탠드오일 포스트백 / 크림'),
        'perfume': reuse('f_10_pleated_fw', 'perfume', None),
        'belt': reuse('f_10_daily_fw', 'belt', None),
    },
})

# 2-2. f_10_cargo_fw
add_look({
    'id': 'f_10_cargo_fw',
    'title': '10대 여 · 와이드 카고 팬츠 데일리',
    'subtitle': '카키 · 크림 · 블랙',
    'age_group': '10대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_10_cargo_fw.jpg',
    'palette': [['#8b8a5f', '카키'], ['#f2ead9', '크림'], ['#1d1d1f', '블랙']],
    'tags': ['와이드팬츠', '카고팬츠'],
    'model_spec': '모델 기준 161cm · 46kg · 상의 S / 하의 24',
    'fit_notes': {
        'pros': '크림 크롭 가디건 + 화이트 티셔츠에 와이드 카고 팬츠를 매치해 편하면서 단정하고, 화이트 스니커즈·블랙 크로스백으로 가볍게 완성됩니다.',
        'cons': '와이드 카고 팬츠는 기장이 길면 끌릴 수 있어 실측 기장과 사이즈를 확인하고, 세이지 컬러는 사진의 카키·올리브와 톤이 조금 달라요(베이지·다크 그레이 옵션 있음).',
    },
    'style_note': '10대(15세~) 여성. 오트밀 램스울 가디건을 화이트 베이식 티셔츠 위에 오픈으로 걸치고, 세이지 와이드 카고 팬츠와 화이트 캔버스 스니커즈·블랙 크로스백으로 편하면서 단정한 주말 캐주얼을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 램스울 가디건 [오트밀]', '오트밀', 'regular', 49900,
                    'https://www.musinsa.com/products/4135914',
                    '무신사 스탠다드 우먼즈 램스울 가디건 오트밀',
                    '이미지는 크림 크롭 가디건 — 실제 상품은 오트밀 램스울 가디건(후기 16개, 45% 27,390원)'),
        'top': reuse('f_10_midi_skirt_fw', 'top', '이미지는 화이트 티셔츠 — 우먼즈 베이식 크루 넥 티셔츠 [화이트]'),
        'bottom': ms(MSW, '우먼즈 와이드 카고 팬츠 [세이지]', '세이지', 'wide', 55900,
                     'https://www.musinsa.com/products/3757220',
                     '무신사 스탠다드 우먼즈 와이드 카고 팬츠 세이지',
                     '이미지는 카키·올리브 톤 — 실제 상품은 세이지 컬러(베이지 2818152·다크 그레이 3285424 옵션, 후기 555개·평점 4.9, 36% 35,690원)'),
        'shoes': reuse('f_10_daily_fw', 'shoes', '이미지는 화이트 캔버스 스니커즈 — 컨버스 척 70 클래식 화이트'),
        'accessory': reuse('f_10_midi_skirt_fw', 'accessory', '실버 코인 브레이슬릿 — 손목 포인트'),
        'sunglasses': reuse('f_10_midi_skirt_fw', 'sunglasses', None),
        'bag': reuse('f_10_daily_fw', 'bag', '이미지는 블랙 캔버스 크로스백 — 실제 상품은 EASTPAK (이스트팩) 애슬래저크로스바디 Athleisure Black (블랙) · 색상·소재·실루엣 근접 매칭'),
        'perfume': reuse('f_10_pleated_fw', 'perfume', None),
        'belt': reuse('f_10_midi_skirt_fw', 'belt', None),
    },
})

# 2-3. f_20_gf_knit_dress_fw
add_look({
    'id': 'f_20_gf_knit_dress_fw',
    'title': '20대 여 · 여친룩 니트 원피스',
    'subtitle': '오트밀 · 카멜 · 다크 브라운',
    'age_group': '20대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_20_gf_knit_dress_fw.jpg',
    'palette': [['#cfc0a4', '오트밀'], ['#b98d5a', '카멜'], ['#4a3022', '다크 브라운']],
    'tags': ['여친룩', '니트 원피스', '롱부츠'],
    'model_spec': '모델 기준 168cm · 49kg · 상의 S / 하의 26',
    'fit_notes': {
        'pros': '골지 니트 원피스가 허리 벨트로 라인이 잡히고, 숏 맥 코트를 오픈으로 걸치면 다리 비율이 길어 보여요. 다크 브라운 롱부츠와 오트밀 톤이 부드럽게 어울립니다.',
        'cons': '원피스는 리뷰 기준 168cm에서 발목 약간 위 기장이라 키가 작으면 수선이 필요할 수 있고, 골지 니트 특성상 보풀이 생길 수 있어 세탁 시 주의가 필요해요.',
    },
    'style_note': '20대 초반 여성. 오트밀 골지 라운드 니트 원피스에 다크 브라운 레더 벨트로 허리선을 잡고, 오트밀 숏 맥 코트·다크 브라운 스트랩 슬라우치 롱부츠·블랙 미니 숄더백으로 부드러운 겨울 여친룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_20_gf_midi_slit_fw', 'outer', '이미지는 카멜 숏 코트 — 실제 상품은 오트밀 캐시미어 블렌드 핸드메이드 쇼트 맥 코트'),
        'top': ms('웬위윌(WHEN WE WILL)', '투골지 라운드 니트 원피스 (3컬러)', 'CASH BEIGE(오트밀) / BLACK', 'fitted', 125000,
                  'https://www.29cm.co.kr/products/2295789',
                  '웬위윌 투골지 라운드 니트 원피스',
                  '원피스 단품 — 상의·하의 대신 하나로 착용(상의 슬롯 표기). 29CM 리뷰 16개, 168cm 기준 발목 약간 위 기장, 14% 107,500원',
                  status=200, verified=True,
                  link_note='HTTP 200 · 페이지 제목 확인: 웬위윌(WHEN WE WILL) 투골지 라운드 니트 원피스 (3컬러) - 모든 취향 곁에, 29CM'),
        'bottom': ms(MSW, '[힛탠다드] 우먼즈 타이즈 [블랙]', '블랙', 'fitted', 15900,
                     'https://www.musinsa.com/products/6761551',
                     '무신사 스탠다드 우먼즈 타이즈 블랙',
                     '원피스 안에 받쳐 입는 겨울 타이즈 — 하의 슬롯 표기(후기 888개·평점 4.8, 6% 14,900원)'),
        'shoes': reuse('f_30_gf_long_skirt_fw', 'shoes', '이미지는 니하이 롱부츠 — 실제 상품은 스트랩 슬라우치 부츠 [다크 브라운](미들 높이)'),
        'accessory': reuse('f_20_gf_mini_fw', 'accessory', None),
        'sunglasses': reuse('f_20_gf_mini_fw', 'sunglasses', None),
        'bag': reuse('f_20_minimal_fw', 'bag', '이미지는 블랙 미니 숄더백 — 오소이 토니 미니 [BLACK]'),
        'perfume': reuse('f_20_gf_mini_fw', 'perfume', None),
        'belt': reuse('f_20_gf_mini_fw', 'belt', '원피스 허리선을 잡아 주는 23mm 레더 벨트 — 이미지와 같은 포인트'),
    },
})

# 2-4. f_20_gf_leather_mini_fw
add_look({
    'id': 'f_20_gf_leather_mini_fw',
    'title': '20대 여 · 여친룩 레더 미니스커트',
    'subtitle': '초콜릿 브라운 · 크림 · 블랙',
    'age_group': '20대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_20_gf_leather_mini_fw.jpg',
    'palette': [['#5a3a2a', '초콜릿 브라운'], ['#f1ead9', '크림'], ['#1b1b1d', '블랙']],
    'tags': ['여친룩', '미니스커트', '레더'],
    'model_spec': '모델 기준 167cm · 48kg · 상의 S / 하의 25',
    'fit_notes': {
        'pros': '크림 스퀘어넥 니트 + 블랙 크롭 자켓 + 레더 미니스커트 조합이 허리선을 살려 주고, 포인티드 앵클부츠로 다리가 길어 보이는 시크한 데이트 룩입니다.',
        'cons': '미니 스커트는 앉을 때를 대비해 이너를 함께 입고, 레더 소재 특성상 주름·마찰 자국이 생길 수 있어요. 실제 상품은 블랙(브라운 톤은 스웨이드 미니 스커트로 대체).',
    },
    'style_note': '20대 초반 여성. 크림 리브드 슬림 스퀘어 넥 니트에 블랙 크롭 블레이저를 오픈으로 걸치고, 레더 미니 스커트·블랙 포인티드 힐 앵클부츠·블랙 미니 숄더백으로 시크한 저녁 데이트 여친룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_20_gf_mini_fw', 'outer', None),
        'top': reuse('f_20_gf_mini_fw', 'top', '이미지는 크림 — 실제 상품은 블랙(아이보리 옵션 확인)'),
        'bottom': ms(MSW, '우먼즈 신세틱 레더 미니 스커트 [블랙]', '블랙', 'regular', 39900,
                     'https://www.musinsa.com/products/2111542',
                     '무신사 스탠다드 우먼즈 신세틱 레더 미니 스커트 블랙',
                     '이미지는 초콜릿 브라운 레더 — 실제 상품은 블랙(후기 774개·평점 4.7, 40% 23,890원). 브라운 톤은 우먼즈 신세틱 스웨이드 미니 스커트 [브라운] 5290316으로 대체 가능'),
        'shoes': reuse('f_20_gf_midi_slit_fw', 'shoes', '이미지는 블랙 포인티드 앵클부츠 — 찰스앤키스 인조 스웨이드 포인티드 힐 앵클 부츠'),
        'accessory': reuse('f_20_gf_mini_fw', 'accessory', None),
        'sunglasses': reuse('f_20_gf_mini_fw', 'sunglasses', None),
        'bag': reuse('f_20_minimal_fw', 'bag', '이미지는 블랙 미니 숄더백 — 오소이 토니 미니 [BLACK]'),
        'perfume': reuse('f_20_gf_midi_slit_fw', 'perfume', None),
        'belt': reuse('f_20_gf_mini_fw', 'belt', None),
    },
})

# 2-5. f_20_minimal_slacks_fw
add_look({
    'id': 'f_20_minimal_slacks_fw',
    'title': '20대 여 · 미니멀 핀턱 슬랙스',
    'subtitle': '차콜 · 아이보리 · 블랙',
    'age_group': '20대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_20_minimal_slacks_fw.jpg',
    'palette': [['#3b3d40', '차콜'], ['#f1ece0', '아이보리'], ['#151516', '블랙']],
    'tags': ['핀턱 슬랙스', '와이드팬츠'],
    'model_spec': '모델 기준 169cm · 50kg · 상의 S / 하의 26',
    'fit_notes': {
        'pros': '아이보리 터틀넥 + 차콜 핀턱 슬랙스 + 크롭 블레이저의 단색 조합이라 깔끔하고, 핀턱 라인 덕분에 다리가 길어 보이는 미니멀 오피스 룩입니다.',
        'cons': '핀턱 슬랙스는 히든 밴딩이라 허리 실측을 확인해야 하고, 상의는 터틀넥이라 목이 답답하면 크루넥으로 바꿔도 좋아요.',
    },
    'style_note': '20대 초반 여성. 아이보리 캐시미어 터틀넥 니트를 그레이 핀턱 스트레이트 슬랙스에 넣고, 블랙 크롭 블레이저·블랙 셔링 페니 로퍼·블랙 레더 토트로 깔끔한 미니멀 오피스 룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_20_gf_mini_fw', 'outer', '이미지는 차콜 크롭 자켓 — 실제 상품은 블랙 크롭 블레이저'),
        'top': reuse('f_30_gf_long_skirt_fw', 'top', '이미지는 아이보리 터틀넥 — 캐시미어 100 터틀 넥 니트 [아이보리]'),
        'bottom': ms(MSW, '우먼즈 핀 턱 스트레이트 히든 밴딩 슬랙스 [그레이]', '그레이', 'regular', 39900,
                     'https://www.musinsa.com/products/2551370',
                     '무신사 스탠다드 우먼즈 핀 턱 스트레이트 히든 밴딩 슬랙스 그레이',
                     '이미지는 차콜 — 실제 상품은 그레이(블랙 2551369 옵션, 후기 170개·평점 4.8, 30% 27,930원)'),
        'shoes': ms(MSW, '우먼즈 셔링 페니 로퍼 [블랙]', '블랙', 'regular', 69900,
                    'https://www.musinsa.com/products/6996185',
                    '무신사 스탠다드 우먼즈 셔링 페니 로퍼 블랙',
                    '이미지와 같은 블랙 로퍼 — 후기 93개·평점 4.9, 10% 62,890원'),
        'accessory': reuse('f_30_business_fw', 'accessory', '골드 메탈 시계 — 로즈필드 더 박시 XS'),
        'sunglasses': reuse('f_30_minimal_fw', 'sunglasses', None),
        'bag': reuse('f_30_business_fw', 'bag', '이미지는 블랙 구조적 토트 — 오소이 토트 브로클 [스톤 블랙]'),
        'perfume': reuse('f_30_minimal_fw', 'perfume', None),
        'belt': reuse('f_20_gf_mini_fw', 'belt', None),
    },
})

# 2-6. f_20_daily_pleats_fw
add_look({
    'id': 'f_20_daily_pleats_fw',
    'title': '20대 여 · 데일리 플리츠 롱 스커트',
    'subtitle': '그레이 · 아이보리 · 블랙',
    'age_group': '20대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_20_daily_pleats_fw.jpg',
    'palette': [['#9a9a9c', '그레이'], ['#f2ecdf', '아이보리'], ['#1c1c1e', '블랙']],
    'tags': ['롱스커트', '플리츠'],
    'model_spec': '모델 기준 166cm · 49kg · 상의 S / 하의 26',
    'fit_notes': {
        'pros': '아이보리 후디에 블랙 퀼팅 베스트를 겹치고 그레이 플리츠 롱 스커트를 매치해 편하면서도 볼륨감이 살아 있고, 화이트 스니커즈로 가볍게 걸을 수 있어요.',
        'cons': '시어 나일론 플리츠 스커트는 얇아서 겨울엔 기모 타이즈를 함께 입는 게 좋고, 플리츠 주름은 세탁 후 반드시 눕혀 말려야 유지됩니다.',
    },
    'style_note': '20대 초반 여성. 아이보리 오버사이즈 후디드 스웨트셔츠 위에 블랙 라이트 다운 베스트를 오픈으로 걸치고, 그레이 시어 나일론 플리츠 롱 스커트·화이트 캔버스 스니커즈·크림 캔버스 토트로 포근한 데일리 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 트랜스폼 라운드 넥 라이트 다운 베스트 [블랙]', '블랙', 'regular', 59900,
                    'https://www.musinsa.com/products/1114855',
                    '무신사 스탠다드 우먼즈 트랜스폼 라운드 넥 라이트 다운 베스트 블랙',
                    '이미지와 같은 블랙 퀼팅 베스트 — 후기 3,348개·평점 4.8, 50% 29,890원'),
        'top': ms(MSW, '우먼즈 오버사이즈 폴라 플리스 후디드 스웨트셔츠 [아이보리]', '아이보리', 'over', 39900,
                  'https://www.musinsa.com/products/2724652',
                  '무신사 스탠다드 우먼즈 오버사이즈 폴라 플리스 후디드 스웨트셔츠 아이보리',
                  '이미지와 같은 아이보리 후디 — 후기 317개·평점 4.8, 40% 23,890원'),
        'bottom': ms(MSW, '우먼즈 시어 나일론 플리츠 롱 스커트 [그레이]', '그레이', 'regular', 59900,
                     'https://www.musinsa.com/products/5661624',
                     '무신사 스탠다드 우먼즈 시어 나일론 플리츠 롱 스커트 그레이',
                     '이미지와 같은 그레이 플리츠 롱 스커트 — 후기 86개·평점 4.8, 35% 38,890원 (라이트 그레이 5661623 옵션)'),
        'shoes': reuse('f_10_daily_fw', 'shoes', '이미지는 화이트 캔버스 스니커즈 — 컨버스 척 70 클래식 화이트'),
        'accessory': reuse('f_10_midi_skirt_fw', 'accessory', '실버 코인 브레이슬릿 — 캐주얼 포인트'),
        'sunglasses': reuse('f_20_daily_fw', 'sunglasses', None),
        'bag': reuse('f_20_bootcut_fw', 'bag', '이미지는 크림 캔버스 토트 — 스탠드오일 포스트백 / 크림'),
        'perfume': reuse('f_20_daily_fw', 'perfume', None),
        'belt': reuse('f_20_daily_fw', 'belt', None),
    },
})

# 2-7. f_20_classic_tweed_fw
add_look({
    'id': 'f_20_classic_tweed_fw',
    'title': '20대 여 · 클래식 트위드 셋업',
    'subtitle': '크림 트위드 · 블랙 · 버건디',
    'age_group': '20대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_20_classic_tweed_fw.jpg',
    'palette': [['#e8e0cc', '크림 트위드'], ['#1a1a1c', '블랙'], ['#6e2431', '버건디']],
    'tags': ['트위드', '미니스커트', 'A라인'],
    'model_spec': '모델 기준 165cm · 48kg · 상의 S / 하의 25',
    'fit_notes': {
        'pros': '크림 트위드 자켓 + 블랙 A라인 미니 스커트 조합이 클래식하면서 발랄하고, 메리제인 플랫과 펄 이어링으로 단정하게 마무리됩니다.',
        'cons': '미니 스커트는 계단·좌석에서 짧아질 수 있어 이너 반바지를 권장하고, 트위드 자켓은 안쪽에 니트를 입으면 소매가 다소 끼일 수 있어요.',
    },
    'style_note': '20대 초반 여성. 크림 라운드 넥 트위드 재킷을 아이보리 캐시미어 크루넥 니트 위에 버튼으로 닫아 입고, 블랙 베이식 A라인 미니 스커트·블랙 메리제인 플랫·버건디 레더 숄더백으로 단정한 트위드 룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_10_daily_fw', 'outer', '이미지는 크림·블랙 트림 — 우먼즈 라운드 넥 트위드 재킷 [크림]'),
        'top': reuse('f_20_daily_fw', 'top', '이미지는 아이보리 이너 — 캐시미어 100 크루 넥 니트 [아이보리]'),
        'bottom': ms(MSW, '우먼즈 베이식 미니 스커트 [블랙]', '블랙', 'regular', 35900,
                     'https://www.musinsa.com/products/2117249',
                     '무신사 스탠다드 우먼즈 베이식 미니 스커트 블랙',
                     '이미지와 같은 블랙 A라인 미니 스커트 — 후기 1,513개·평점 4.8, 10% 32,290원'),
        'shoes': reuse('f_10_midi_skirt_fw', 'shoes', '이미지는 블랙 메리제인 플랫 — 우먼즈 베어풋 메리 제인 [블랙]'),
        'accessory': reuse('f_40_classic_fw', 'accessory', '펄 이어링·골드 오벌 포인트 — 클래식 룩에 어울려요'),
        'sunglasses': reuse('f_20_daily_fw', 'sunglasses', None),
        'bag': reuse('f_20_gf_mini_fw', 'bag', '이미지는 버건디 숄더백 — 아떼 바네사브루노 레아 레더 플랩 숄더백 [버건디]'),
        'perfume': reuse('f_20_gf_mini_fw', 'perfume', None),
        'belt': reuse('f_20_gf_mini_fw', 'belt', None),
    },
})

# 2-8. f_30_gf_offshoulder_fw
add_look({
    'id': 'f_30_gf_offshoulder_fw',
    'title': '30대 여 · 여친룩 오프숄더 니트',
    'subtitle': '아이보리 · 블랙 · 와인',
    'age_group': '30대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_30_gf_offshoulder_fw.jpg',
    'palette': [['#f1ead9', '아이보리'], ['#161617', '블랙'], ['#5e1f2c', '와인']],
    'tags': ['여친룩', '오프숄더', 'H라인', '미디스커트'],
    'model_spec': '모델 기준 168cm · 50kg · 상의 S / 하의 27',
    'fit_notes': {
        'pros': '아이보리 오프숄더 리브 니트가 쇄골 라인을 강조하고, 블랙 H라인 미디 스커트 + 스틸레토 펌프스로 허리~발끝 라인이 길게 이어지는 우아한 여친룩입니다.',
        'cons': '오프숄더 니트는 팔을 올리면 올라갈 수 있어 안쪽에 실리콘 밴드·끈이 있는지 확인하고, 부슬거리는 스커트는 정전기 방지 스프레이를 뿌리면 깔끔해요.',
    },
    'style_note': '30대 초반 여성. 아이보리 와이드 리브드 슬림 오프 숄더 니트를 블랙 벨베틴 H라인 미디 스커트에 넣고, 블랙 테일러드 블레이저를 어깨에 걸친 뒤 블랙 포인티드 펌프스·블랙 탑핸들 백으로 세련된 저녁 여친룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_30_wide_pants_fw', 'outer', '이미지는 블랙 블레이저를 어깨에 걸친 스타일 — 실제 상품은 우먼즈 오버사이즈 블레이저 [네이비]'),
        'top': ms(MSW, '우먼즈 와이드 리브드 슬림 오프 숄더 니트 [아이보리]', '아이보리', 'fitted', 35900,
                  'https://www.musinsa.com/products/5661394',
                  '무신사 스탠다드 우먼즈 와이드 리브드 슬림 오프 숄더 니트 아이보리',
                  '이미지와 같은 아이보리 오프숄더 리브 니트 — 후기 57개·평점 4.8, 18% 29,390원 (블랙 5661393 옵션)'),
        'bottom': reuse('f_30_hline_skirt_fw', 'bottom', '이미지는 블랙 H라인 미디 스커트 — 우먼즈 벨베틴 미디 스커트 [블랙]'),
        'shoes': reuse('f_30_hline_skirt_fw', 'shoes', '이미지는 블랙 포인티드 스틸레토 펌프스 — 세스띠 데일리 미들 펌프스 (BLACK)'),
        'accessory': reuse('f_40_classic_fw', 'accessory', '펄 드롭 이어링 포인트'),
        'sunglasses': reuse('f_20_gf_mini_fw', 'sunglasses', None),
        'bag': reuse('f_20_minimal_fw', 'bag', '이미지는 블랙 탑핸들 백 — 오소이 토니 미니 [BLACK]'),
        'perfume': reuse('f_20_gf_mini_fw', 'perfume', None),
        'belt': reuse('f_20_gf_mini_fw', 'belt', None),
    },
})

# 2-9. f_30_business_suit_fw
add_look({
    'id': 'f_30_business_suit_fw',
    'title': '30대 여 · 비즈니스 테일러드 수트',
    'subtitle': '그레이 · 아이보리 · 블랙',
    'age_group': '30대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_30_business_suit_fw.jpg',
    'palette': [['#8b8d90', '그레이'], ['#f2eee4', '아이보리'], ['#161617', '블랙']],
    'tags': ['슈트', '스트레이트 슬랙스'],
    'model_spec': '모델 기준 167cm · 51kg · 상의 S / 하의 27',
    'fit_notes': {
        'pros': '그레이 테일러드 재킷 + 스트레이트 슬랙스에 아이보리 실크 블라우스를 넣어 격식이 살고, 블랙 스틸레토 펌프스·블랙 토트로 회의·출근에 완벽한 비즈니스 룩입니다.',
        'cons': '재킷과 슬랙스는 세트 상품이 아니라 같은 톤으로 매칭한 구성이라 컬러 차이가 조금 있을 수 있고, 스틸레토는 굽이 높아 오래 걷는 날엔 미들 펌프스로 바꾸는 게 좋아요.',
    },
    'style_note': '30대 초반 여성. 미디엄 그레이 베이식 싱글 블레이저를 아이보리 셔링 타이 블라우스 위에 닫아 입고, 그레이 핀턱 스트레이트 슬랙스·블랙 스틸레토 펌프스·블랙 구조적 토트로 격식 있는 비즈니스 수트 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 베이식 블레이저 [미디엄 그레이]', '미디엄 그레이', 'regular', 99900,
                    'https://www.musinsa.com/products/2285132',
                    '무신사 스탠다드 우먼즈 베이식 블레이저 미디엄 그레이',
                    '이미지와 같은 그레이 싱글 테일러드 재킷 — 후기 567개·평점 4.9, 20% 79,890원'),
        'top': reuse('f_30_wide_pants_fw', 'top', '이미지는 아이보리 실크 블라우스 — 우먼즈 볼륨 셔링 타이 블라우스 [아이보리]'),
        'bottom': ms(MSW, '우먼즈 핀 턱 스트레이트 히든 밴딩 슬랙스 [그레이]', '그레이', 'regular', 39900,
                     'https://www.musinsa.com/products/2551370',
                     '무신사 스탠다드 우먼즈 핀 턱 스트레이트 히든 밴딩 슬랙스 그레이',
                     '이미지는 그레이 수트 슬랙스 — 실제 상품은 그레이 핀턱 스트레이트 슬랙스(재킷과 같은 톤 매치, 세트 아님 · 후기 170개, 30% 27,930원)'),
        'shoes': ms('세스띠(CESTI)', '스틸레토 펌프스 힐 (BLACK)', 'BLACK', 'regular', 103000,
                    'https://www.wconcept.co.kr/Product/301869623',
                    '세스띠 스틸레토 펌프스 힐 BLACK',
                    '이미지와 같은 블랙 포인티드 스틸레토 펌프스 — W컨셉 47% 54,384원',
                    status=200, verified=True,
                    link_note='HTTP 200 · W컨셉 상품 페이지(상품코드 301869623) 응답 확인 — web_search에서 세스띠 스틸레토 펌프스 힐 (BLACK) 103,000원 확인'),
        'accessory': reuse('f_30_business_fw', 'accessory', '골드 메탈 시계 — 로즈필드 더 박시 XS'),
        'sunglasses': reuse('f_30_business_fw', 'sunglasses', None),
        'bag': reuse('f_30_business_fw', 'bag', '이미지는 블랙 구조적 토트 — 오소이 토트 브로클 [스톤 블랙]'),
        'perfume': reuse('f_30_business_fw', 'perfume', None),
        'belt': reuse('f_30_business_fw', 'belt', None),
    },
})

# 2-10. f_30_daily_denim_fw
add_look({
    'id': 'f_30_daily_denim_fw',
    'title': '30대 여 · 데일리 인디고 데님',
    'subtitle': '딥 인디고 · 아이보리 · 카멜',
    'age_group': '30대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_30_daily_denim_fw.jpg',
    'palette': [['#2c4468', '딥 인디고'], ['#f1ead9', '아이보리'], ['#b98d5a', '카멜']],
    'tags': ['스트레이트 데님'],
    'model_spec': '모델 기준 167cm · 50kg · 상의 S / 하의 26',
    'fit_notes': {
        'pros': '아이보리 캐시미어 니트 + 딥 인디고 스트레이트 데님 + 카멜 숏 코트 조합이 단정하면서 부드럽고, 앵클부츠로 다리선이 깔끔하게 떨어집니다.',
        'cons': '스트레이트 데님은 신축성이 거의 없어 허리·엉덩이 실측을 확인하는 게 좋고, 숏 맥 코트는 오트밀 컬러라 사진의 카멜과 톤이 다를 수 있어요.',
    },
    'style_note': '30대 초반 여성. 아이보리 캐시미어 100 크루넥 니트를 딥 인디고 스트레이트 데님에 넣고, 오트밀 숏 맥 코트·다크 브라운 스웨이드 앵클부츠·크림 숄더백으로 단정한 가을 데일리 룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_20_gf_midi_slit_fw', 'outer', '이미지는 카멜 울 코트 — 실제 상품은 오트밀 캐시미어 블렌드 핸드메이드 쇼트 맥 코트'),
        'top': reuse('f_20_daily_fw', 'top', '이미지는 아이보리 캐시미어 니트 — 캐시미어 100 크루 넥 니트 [아이보리]'),
        'bottom': reuse('f_10_daily_fw', 'bottom', '이미지는 딥 인디고 스트레이트 데님 — 우먼즈 스트레이트 데님 팬츠 [딥 인디고]'),
        'shoes': reuse('f_20_bootcut_fw', 'shoes', '이미지는 다크 브라운 스웨이드 앵클부츠 — 앤버터럼 스웨이드 앵클부츠'),
        'accessory': reuse('f_30_business_fw', 'accessory', '골드 메탈 시계'),
        'sunglasses': reuse('f_30_business_fw', 'sunglasses', None),
        'bag': reuse('f_20_bootcut_fw', 'bag', '이미지는 크림 숄더백 — 스탠드오일 포스트백 / 크림'),
        'perfume': reuse('f_20_bootcut_fw', 'perfume', None),
        'belt': reuse('f_20_gf_mini_fw', 'belt', None),
    },
})

# 2-11. f_30_minimal_coat_fw
add_look({
    'id': 'f_30_minimal_coat_fw',
    'title': '30대 여 · 미니멀 벨티드 맥시 코트',
    'subtitle': '카멜 · 크림 · 다크 브라운',
    'age_group': '30대', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_30_minimal_coat_fw.jpg',
    'palette': [['#b98d5a', '카멜'], ['#f3ecdc', '크림'], ['#4a3022', '다크 브라운']],
    'tags': ['맥시 코트', '와이드팬츠'],
    'model_spec': '모델 기준 168cm · 51kg · 상의 S / 하의 27',
    'fit_notes': {
        'pros': '카멜 타이디 맥시 코트를 벨트로 묶어 허리선이 잡히고, 크림 터틀넥·크림 와이드 팬츠의 톤온톤 안에 다크 브라운 힐부츠로 포인트를 줘 우아합니다.',
        'cons': '맥시 코트는 키 168cm 기준 발목 가까이 오는 기장이라 키가 작으면 수선이 필요할 수 있고, 크림 와이드 팬츠는 흰색 계열이라 오염에 주의하세요.',
    },
    'style_note': '30대 초반 여성. 카멜 타이디 벨트 맥시 코트를 오픈으로 묶어 입고, 아이보리 캐시미어 100 터틀넥 니트를 크림 와이드 슬랙스에 넣어, 다크 브라운 스트랩 슬라우치 부츠·블랙 미니백으로 절제된 미니멀 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 캐시미어 블렌드 타이디 맥시 코트 [버터]', '버터(카멜 계열)', 'regular', 229900,
                    'https://www.musinsa.com/products/4209421',
                    '무신사 스탠다드 우먼즈 캐시미어 블렌드 타이디 맥시 코트 버터',
                    '이미지는 카멜 벨티드 맥시 코트 — 실제 상품은 타이디(벨트형) 맥시 코트 [버터/차콜 그레이 4209420/미디엄 그레이 4209419/블랙 4209418], 후기 34개·51% 112,590원'),
        'top': reuse('f_30_gf_long_skirt_fw', 'top', '이미지는 크림 터틀넥 — 캐시미어 100 터틀 넥 니트 [아이보리]'),
        'bottom': reuse('f_30_minimal_fw', 'bottom', '이미지는 크림 와이드 팬츠 — 우먼즈 와이드 히든 밴딩 슬랙스 [크림]'),
        'shoes': reuse('f_30_gf_long_skirt_fw', 'shoes', '이미지는 다크 브라운 힐부츠 — 스트랩 슬라우치 부츠 [다크 브라운]'),
        'accessory': reuse('f_30_hline_skirt_fw', 'accessory', None),
        'sunglasses': reuse('f_30_hline_skirt_fw', 'sunglasses', None),
        'bag': reuse('f_20_minimal_fw', 'bag', None),
        'perfume': reuse('f_30_gf_long_skirt_fw', 'perfume', None),
        'belt': reuse('f_30_gf_long_skirt_fw', 'belt', '코트 자체 벨트와 겹치지 않게 생략해도 좋아요 — 니트 위 허리선용'),
    },
})

# 2-12. f_40_gf_wrap_dress_fw
add_look({
    'id': 'f_40_gf_wrap_dress_fw',
    'title': '40대+ 여 · 여친룩 랩 원피스',
    'subtitle': '버건디 · 카멜 · 블랙',
    'age_group': '40대+', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_40_gf_wrap_dress_fw.jpg',
    'palette': [['#6e2434', '버건디'], ['#b98d5a', '카멜'], ['#161617', '블랙']],
    'tags': ['여친룩', '랩 원피스', '미디스커트'],
    'model_spec': '모델 기준 165cm · 52kg · 상의 M / 하의 27',
    'fit_notes': {
        'pros': '랩 스타일 원피스 하나로 허리선과 V 라인이 자연스럽게 잡히고, 카멜 울 코트를 오픈으로 걸치면 우아한 분위기가 살아나요. 펌프스와 펄 이어링으로 격식도 더해집니다.',
        'cons': '실제 상품은 베이지 랩스타일 슬리브리스 원피스라 사진(버건디 긴팔)과 다르므로 가을겨울엔 터틀넥·블라우스를 레이어드해야 하고, 슬리브리스 특성상 팔 라인이 신경 쓰이면 이너가 필요해요.',
    },
    'style_note': '40대 중반 여성. 랩 스타일 미디 원피스에 베이지 울 체스터 롱 코트를 오픈으로 걸치고, 블랙 미들 펌프스·버건디 레더 숄더백·펄 이어링으로 우아한 겨울 여친룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_40_daily_fw', 'outer', '이미지는 카멜 트렌치 — 실제 상품은 베이지 캐시미어 블렌드 체스터 롱 코트'),
        'top': ms('씨씨콜렉트(CC collect.)', '[CC-Edit] 랩스타일 슬리브리스 원피스 BE_C262MSE703', 'Beige', 'regular', 189000,
                  'https://www.29cm.co.kr/products/4084706',
                  '씨씨콜렉트 CC-Edit 랩스타일 슬리브리스 원피스 BE_C262MSE703',
                  '원피스 단품 — 상의 슬롯 표기. 이미지는 버건디 긴팔 랩 원피스 — 실제 상품은 베이지 랩스타일 미디 원피스(가을겨울 터틀넥·블라우스 레이어드), 29CM 35% 122,300원',
                  status=200, verified=True,
                  link_note='HTTP 200 · 페이지 제목 확인: 씨씨콜렉트(CC collect.) [CC-Edit] 랩스타일 슬리브리스 원피스 BE_C262MSE703 - 모든 취향 곁에, 29CM'),
        'bottom': ms(MSW, '[힛탠다드] 우먼즈 타이즈 [블랙]', '블랙', 'fitted', 15900,
                     'https://www.musinsa.com/products/6761551',
                     '무신사 스탠다드 우먼즈 타이즈 블랙',
                     '원피스 안에 받쳐 입는 겨울 타이즈 — 하의 슬롯 표기(후기 888개·평점 4.8, 6% 14,900원)'),
        'shoes': reuse('f_40_classic_fw', 'shoes', '이미지는 토프 펌프스 — 실제 상품은 세스띠 데일리 미들 펌프스 (BLACK)'),
        'accessory': reuse('f_30_hline_skirt_fw', 'accessory', None),
        'sunglasses': reuse('f_30_hline_skirt_fw', 'sunglasses', None),
        'bag': reuse('f_20_gf_mini_fw', 'bag', '이미지는 블랙 탑핸들 백 — 아떼 바네사브루노 레아 레더 플랩 숄더백 [버건디]'),
        'perfume': reuse('f_40_long_skirt_fw', 'perfume', None),
        'belt': reuse('f_30_hline_skirt_fw', 'belt', '랩 원피스 허리 tie 위에 포인트로 — 생략 가능'),
    },
})

# 2-13. f_40_business_tweed_fw
add_look({
    'id': 'f_40_business_tweed_fw',
    'title': '40대+ 여 · 비즈니스 다크 트위드 셋업',
    'subtitle': '다크 네이비 트위드 · 블랙 · 골드',
    'age_group': '40대+', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_40_business_tweed_fw.jpg',
    'palette': [['#232a3c', '다크 네이비 트위드'], ['#161617', '블랙'], ['#b99a5b', '골드']],
    'tags': ['트위드', '미디스커트', 'H라인'],
    'model_spec': '모델 기준 166cm · 53kg · 상의 M / 하의 28',
    'fit_notes': {
        'pros': '다크 부클 트위드 재킷 + 블랙 미디 스커트 조합이 격식과 볼륨을 함께 주고, 골드 버튼·펄 시계·골드 이어링이 차분한 세트업에 우아함을 더합니다.',
        'cons': '재킷과 스커트는 세트가 아니라 같은 톤으로 매칭한 구성이라 색감 차이를 확인하는 게 좋고, 로퍼힐은 사진처럼 굽이 높지 않은 플랫 로퍼 기준이라 굽있는 힐을 원하면 세스띠 미들 펌프스로 대체하세요.',
    },
    'style_note': '40대 중반 여성. 블랙 테리 부클 트위드 재킷을 크루넥 니트 위에 버튼으로 닫아 입고, 블랙 벨베틴 H라인 미디 스커트·블랙 로퍼·다크 브라운 레더 토트로 격식 있는 겨울 비즈니스 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 울 블렌드 테리 부클 트위드 재킷 [블랙]', '블랙', 'regular', 99900,
                    'https://www.musinsa.com/products/5766798',
                    '무신사 스탠다드 우먼즈 울 블렌드 테리 부클 트위드 재킷 블랙',
                    '이미지는 다크 네이비 트위드 — 실제 상품은 블랙 테리 부클 트위드 재킷(골드 버튼), 후기 70개·30% 69,890원'),
        'top': reuse('f_30_hline_skirt_fw', 'top', '이미지는 블랙 이너 니트 — 실제 상품은 아이보리 캐시미어 100 크루 넥 니트(블랙 옵션 확인)'),
        'bottom': reuse('f_30_hline_skirt_fw', 'bottom', '이미지는 트위드 미디 스커트 — 실제 상품은 블랙 벨베틴 미디 스커트(같은 톤 매치, 세트 아님)'),
        'shoes': reuse('f_20_minimal_slacks_fw', 'shoes', '이미지는 블랙 로퍼힐 — 실제 상품은 플랫 셔링 페니 로퍼(굽 있는 로퍼힐은 세스띠 미들 펌프스로 대체)'),
        'accessory': reuse('f_40_classic_fw', 'accessory', '골드 오벌 펄 시계 — 트위드 골드 버튼과 매치'),
        'sunglasses': reuse('f_30_business_fw', 'sunglasses', None),
        'bag': reuse('f_40_long_skirt_fw', 'bag', '이미지는 다크 브라운 핸드백 — 오소이 토트 브로클 [스테인 브라운]'),
        'perfume': reuse('f_30_business_fw', 'perfume', None),
        'belt': reuse('f_30_hline_skirt_fw', 'belt', None),
    },
})

# 2-14. f_40_minimal_wide_fw
add_look({
    'id': 'f_40_minimal_wide_fw',
    'title': '40대+ 여 · 미니멀 차콜 와이드 팬츠',
    'subtitle': '차콜 · 블랙 · 오트밀',
    'age_group': '40대+', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_40_minimal_wide_fw.jpg',
    'palette': [['#3d3f42', '차콜'], ['#161617', '블랙'], ['#cfc6b3', '오트밀']],
    'tags': ['와이드팬츠'],
    'model_spec': '모델 기준 165cm · 53kg · 상의 M / 하의 28',
    'fit_notes': {
        'pros': '블랙 캐시미어 터틀넥 + 차콜 와이드 울 팬츠 + 오트밀 롱 코트의 무채색 조합이라 차분하고, 세로 라인이 살아 체형이 길어 보이는 미니멀 룩입니다.',
        'cons': '와이드 팬츠는 구두 굽에 따라 기장이 달라 보여 신발을 먼저 정하고 수선하는 게 좋고, 차콜·블랙 톤은 먼지·털이 잘 보여 브러시를 챙기세요.',
    },
    'style_note': '40대 중반 여성. 블랙 캐시미어 100 터틀넥 니트를 차콜 속기모 와이드 슬랙스에 넣고, 오트밀 더블 체스터 롱 코트·블랙 앵클부츠·블랙 토트로 절제된 겨울 미니멀 룩을 완성했습니다.',
    'items': {
        'outer': reuse('f_40_long_skirt_fw', 'outer', '이미지는 오트밀 롱 코트 — 우먼즈 캐시미어 블렌드 더블 체스터 롱 코트 [오트밀]'),
        'top': reuse('f_30_minimal_fw', 'top', '이미지는 블랙 터틀넥 — 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ms(MSW, '우먼즈 헤비웨이트 속기모 와이드 히든 밴딩 슬랙스 [차콜 그레이]', '차콜 그레이', 'wide', 59900,
                     'https://www.musinsa.com/products/2117274',
                     '무신사 스탠다드 우먼즈 헤비웨이트 속기모 와이드 히든 밴딩 슬랙스 차콜 그레이',
                     '이미지와 같은 차콜 와이드 울 팬츠 — 후기 369개·평점 4.8, 50% 29,950원'),
        'shoes': reuse('f_30_minimal_fw', 'shoes', '이미지는 블랙 앵클부츠 — 라운드 스퀘어 앵클 부츠 [블랙]'),
        'accessory': reuse('f_40_daily_fw', 'accessory', '로즈골드/실버 시계 포인트 — 로즈필드 더 옥타곤'),
        'sunglasses': reuse('f_30_business_fw', 'sunglasses', None),
        'bag': reuse('f_30_business_fw', 'bag', '이미지는 블랙 토트 — 오소이 토트 브로클 [스톤 블랙]'),
        'perfume': reuse('f_40_long_skirt_fw', 'perfume', None),
        'belt': reuse('f_40_long_skirt_fw', 'belt', None),
    },
})

# 2-15. f_40_daily_cardigan_fw
add_look({
    'id': 'f_40_daily_cardigan_fw',
    'title': '40대+ 여 · 데일리 캐시미어 가디건',
    'subtitle': '오트밀 · 브라운 · 아이보리',
    'age_group': '40대+', 'gender': 'f', 'season': 'fw',
    'image': '/assets/lookbook/f_40_daily_cardigan_fw.jpg',
    'palette': [['#c7b79c', '오트밀'], ['#6e4a31', '브라운'], ['#f3ecdc', '아이보리']],
    'tags': ['미디스커트', 'A라인'],
    'model_spec': '모델 기준 164cm · 52kg · 상의 M / 하의 27',
    'fit_notes': {
        'pros': '오트밀 가디건 + 아이보리 니트 + 브라운 A라인 미디 스커트 조합이 따뜻하고 단정하며, 스웨이드 앵클부츠로 발이 편해서 하루 종일 걸어도 좋아요.',
        'cons': '가디건은 사진의 롱 기장이 아니라 스탠다드 기장이라 롱 카디건을 원하면 다른 상품을 확인해야 하고, 브라운 코듀로이 스커트는 계절감이 있어 초봄까지 입기 좋아요.',
    },
    'style_note': '40대 중반 여성. 오트밀 램스울 가디건을 아이보리 캐시미어 크루넥 니트 위에 오픈으로 걸치고, 카키 브라운 코듀로이 A라인 미디 스커트·브라운 스웨이드 앵클부츠·크림 숄더백으로 따뜻한 데일리 룩을 완성했습니다.',
    'items': {
        'outer': ms(MSW, '우먼즈 램스울 가디건 [오트밀]', '오트밀', 'regular', 49900,
                    'https://www.musinsa.com/products/4135914',
                    '무신사 스탠다드 우먼즈 램스울 가디건 오트밀',
                    '이미지는 롱 기장 가디건 — 실제 상품은 스탠다드 기장 램스울 가디건(오트밀), 후기 16개·45% 27,390원'),
        'top': reuse('f_20_daily_fw', 'top', '이미지는 아이보리 크루넥 니트 — 캐시미어 100 크루 넥 니트 [아이보리]'),
        'bottom': ms(MSW, '우먼즈 코듀로이 미디 스커트 [카키 브라운]', '카키 브라운', 'regular', 38900,
                     'https://www.musinsa.com/products/2051415',
                     '무신사 스탠다드 우먼즈 코듀로이 미디 스커트 카키 브라운',
                     '이미지는 브라운 A라인 미디 스커트 — 실제 상품은 카키 브라운 코듀로이 A라인 미디(후기 593개·평점 4.8, 20% 31,090원)'),
        'shoes': reuse('f_20_bootcut_fw', 'shoes', '이미지는 브라운 스웨이드 앵클부츠 — 앤버터럼 스웨이드 앵클부츠'),
        'accessory': reuse('f_30_business_fw', 'accessory', None),
        'sunglasses': reuse('f_30_business_fw', 'sunglasses', None),
        'bag': reuse('f_10_midi_skirt_fw', 'bag', '이미지는 코냑 숄더백 — 스탠드오일 포스트백 / 크림'),
        'perfume': reuse('f_40_daily_fw', 'perfume', None),
        'belt': reuse('f_40_daily_fw', 'belt', None),
    },
})

# 2-16. m_20_bf_knit_fw
add_look({
    'id': 'm_20_bf_knit_fw',
    'title': '20대 남 · 남친룩 크림 케이블 니트',
    'subtitle': '크림 · 차콜 · 블랙',
    'age_group': '20대', 'gender': 'm', 'season': 'fw',
    'image': '/assets/lookbook/m_20_bf_knit_fw.jpg',
    'palette': [['#efe6d2', '크림'], ['#3f4145', '차콜'], ['#161617', '블랙']],
    'tags': ['남친룩', '슬랙스'],
    'model_spec': '모델 기준 183cm · 71kg · 상의 L / 하의 31',
    'fit_notes': {
        'pros': '크림 케이블 니트 + 차콜 슬랙스 + 롱 싱글 코트 조합이 부드럽고 단정해서 데이트에 딱 좋고, 블랙 더비 슈즈로 깔끔하게 마무리됩니다.',
        'cons': '케이블 니트는 도톰해서 코트 안에 입으면 소매가 끼일 수 있어 코트 한 사이즈 여유 있게 고르고, 크림 니트는 때가 잘 타서 세탁에 신경 쓰세요.',
    },
    'style_note': '20대 초반 남성. 크림 케이블 크루넥 니트를 차콜 스트레이트 울 슬랙스에 넣고, 블랙 캐시미어 블렌드 싱글 코트·블랙 플레인 더비 슈즈·실버 메탈 시계로 따뜻한 남친룩을 완성했습니다.',
    'items': {
        'outer': reuse('m_20_bf_date_fw', 'outer', '이미지는 차콜 — 실제 상품은 캐시미어 블렌드 오버사이즈 싱글 코트 [블랙]'),
        'top': ms(MS, '케이블 크루 넥 니트 [크림]', '크림', 'regular', 79900,
                  'https://www.musinsa.com/products/2815343',
                  '무신사 스탠다드 케이블 크루 넥 니트 크림',
                  '이미지와 같은 크림 케이블 니트 — 후기 466개·평점 4.9, 38% 49,490원'),
        'bottom': reuse('m_10_date_fw', 'bottom', '이미지는 차콜 슬랙스 — [플러스] 스트레이트 울 슬랙스 [차콜 그레이]'),
        'shoes': ms(MS, '플레인 더비 슈즈 [블랙]', '블랙', 'regular', 99900,
                    'https://www.musinsa.com/products/2101924',
                    '무신사 스탠다드 플레인 더비 슈즈 블랙',
                    '이미지와 같은 블랙 3홀 더비 — 후기 5,530개·평점 4.8, 10% 89,990원'),
        'accessory': reuse('m_20_minimal_fw', 'accessory', None),
        'sunglasses': reuse('m_20_bf_date_fw', 'sunglasses', None),
        'bag': reuse('m_20_bf_date_fw', 'bag', None),
        'perfume': reuse('m_20_bf_date_fw', 'perfume', None),
        'belt': reuse('m_20_bf_date_fw', 'belt', None),
    },
})

# 2-17. m_30_bf_leather_fw
add_look({
    'id': 'm_30_bf_leather_fw',
    'title': '30대 남 · 남친룩 레더 블루종',
    'subtitle': '블랙 · 그레이 · 화이트',
    'age_group': '30대', 'gender': 'm', 'season': 'fw',
    'image': '/assets/lookbook/m_30_bf_leather_fw.jpg',
    'palette': [['#171718', '블랙'], ['#6d6f72', '그레이'], ['#f3f1ec', '화이트']],
    'tags': ['남친룩', '레더', '슬랙스'],
    'model_spec': '모델 기준 181cm · 72kg · 상의 L / 하의 32',
    'fit_notes': {
        'pros': '블랙 레더 블루종 + 블랙 터틀넥 + 그레이 슬랙스 조합이 시크하고 성숙한 데이트 룩이고, 첼시부츠로 다리선이 깔끔하게 떨어집니다.',
        'cons': '신세틱 레더 블루종은 오버사이즈 핏이라 정핏을 원하면 한 사이즈 작게 보고, 레더 특성상 통풍이 덜 돼 안에 얇은 터틀넥을 입는 게 좋아요.',
    },
    'style_note': '30대 초반 남성. 블랙 신세틱 레더 오버사이즈 블루종을 블랙 캐시미어 터틀넥 위에 오픈으로 걸치고, 미디엄 그레이 울 테이퍼드 슬랙스·블랙 첼시부츠·실버 메탈 시계로 시크한 남친룩을 완성했습니다.',
    'items': {
        'outer': ms(MS, '신세틱 레더 오버사이즈 블루종 재킷 [블랙]', '블랙', 'over', 129900,
                    'https://www.musinsa.com/products/4356848',
                    '무신사 스탠다드 신세틱 레더 오버사이즈 블루종 재킷 블랙',
                    '이미지와 같은 블랙 레더 블루종 — 후기 407개·평점 4.9, 5% 123,390원 (램스킨 블루종 1619423 대체 가능)'),
        'top': reuse('m_20_bf_date_fw', 'top', '이미지는 블랙 터틀넥 — 캐시미어 블렌드 터틀 넥 니트 [블랙]'),
        'bottom': reuse('m_30_business_fw', 'bottom', '이미지는 미디엄 그레이 슬랙스 — 울 블렌드 테이퍼드 히든 밴딩 10부 슬랙스 [미디엄 그레이]'),
        'shoes': reuse('m_30_minimal_fw', 'shoes', '이미지는 블랙 첼시부츠 — 닥터마틴 2976 YS 첼시 부츠 블랙 스무스'),
        'accessory': reuse('m_20_minimal_fw', 'accessory', None),
        'sunglasses': reuse('m_20_bf_date_fw', 'sunglasses', None),
        'bag': reuse('m_20_bf_date_fw', 'bag', None),
        'perfume': reuse('m_30_minimal_fw', 'perfume', None),
        'belt': reuse('m_20_minimal_fw', 'belt', None),
    },
})

# 2-18. m_30_daily_hoodie_fw
add_look({
    'id': 'm_30_daily_hoodie_fw',
    'title': '30대 남 · 데일리 코트 & 후디',
    'subtitle': '차콜 · 라이트 데님 · 그레이',
    'age_group': '30대', 'gender': 'm', 'season': 'fw',
    'image': '/assets/lookbook/m_30_daily_hoodie_fw.jpg',
    'palette': [['#33353a', '차콜'], ['#7d99ba', '라이트 데님'], ['#9a9a9c', '그레이']],
    'tags': ['와이드 데님'],
    'model_spec': '모델 기준 181cm · 71kg · 상의 L / 하의 32',
    'fit_notes': {
        'pros': '울 싱글 코트 안에 그레이 후디를 넣고 와이드 라이트 인디고 데님·스니커즈로 마무리해 격식과 캐주얼의 균형이 좋은 꾸안꾸 룩입니다.',
        'cons': '후디가 도톰하면 코트 어깨가 뻣뻣해 보일 수 있어 얇은 기모 후디를 추천하고, 실제 코트는 네이비 컬러라 사진의 차콜과 다를 수 있어요.',
    },
    'style_note': '30대 초반 남성. 데일리 싱글 코트를 멜란지 그레이 후디드 스웨트셔츠 위에 오픈으로 걸치고, 라이트 인디고 와이드 데님·그레이 2002R 스니커즈·블랙 크로스백으로 편하지만 정돈된 겨울 데일리 룩을 완성했습니다.',
    'items': {
        'outer': reuse('m_30_business_fw', 'outer', '이미지는 차콜 싱글 코트 — 실제 상품은 데일리 싱글 코트 [네이비]'),
        'top': reuse('m_20_daily_fw', 'top', '이미지는 그레이 후디 — 헤비웨이트 오버사이즈 후디드 스웨트셔츠 [멜란지 라이트 그레이]'),
        'bottom': ms(MS, '와이드 데님 팬츠 [라이트 인디고]', '라이트 인디고', 'wide', 49900,
                     'https://www.musinsa.com/products/1666442',
                     '무신사 스탠다드 와이드 데님 팬츠 라이트 인디고',
                     '이미지와 같은 와이드 라이트 인디고 데님 — 후기 18,300개·평점 4.9, 5% 47,390원'),
        'shoes': reuse('m_20_daily_fw', 'shoes', '이미지는 화이트·그레이 스니커즈 — 뉴발란스 2002R (GRAY)'),
        'accessory': reuse('m_20_minimal_fw', 'accessory', None),
        'sunglasses': reuse('m_20_bf_date_fw', 'sunglasses', None),
        'bag': reuse('m_20_bf_date_fw', 'bag', None),
        'perfume': reuse('m_20_bf_date_fw', 'perfume', None),
        'belt': reuse('m_20_bf_date_fw', 'belt', None),
    },
})

# 2-19. m_40_business_coat_fw
add_look({
    'id': 'm_40_business_coat_fw',
    'title': '40대+ 남 · 비즈니스 체스터 코트',
    'subtitle': '차콜 · 그레이 · 화이트',
    'age_group': '40대+', 'gender': 'm', 'season': 'fw',
    'image': '/assets/lookbook/m_40_business_coat_fw.jpg',
    'palette': [['#33363b', '차콜'], ['#8b8d90', '그레이'], ['#ffffff', '화이트']],
    'tags': ['체스터 코트', '슬랙스', '수트'],
    'model_spec': '모델 기준 178cm · 74kg · 상의 L / 하의 32',
    'fit_notes': {
        'pros': '차콜 체스터필드 롱 코트 + 그레이 수트 슬랙스 + 화이트 셔츠 + 블랙 옥스포드 구두 조합으로 격식과 신뢰감을 주는 정통 비즈니스 룩입니다.',
        'cons': '코트 안에 그레이 수트 재킷을 레이어드하는 구성이라 정장 재킷은 별도 구매가 필요하고, 체스터 코트는 어깨가 넓게 나와 실측 어깨·가슴 단면을 확인하세요.',
    },
    'style_note': '40대 중반 남성. 차콜 캐시미어 블렌드 머스큘린 체스터필드 롱 코트 안에 화이트 베이식 드레스 셔츠와 미디엄 그레이 울 테이퍼드 슬랙스·블랙 옥스포드 구두·가죽시계·브리프로 격식 있는 출근 룩을 완성했습니다.',
    'items': {
        'outer': ms(MS, '캐시미어 블렌드 머스큘린 체스터필드 롱 코트 [차콜 그레이]', '차콜 그레이', 'regular', 199900,
                    'https://www.musinsa.com/products/5205701',
                    '무신사 스탠다드 캐시미어 블렌드 머스큘린 체스터필드 롱 코트 차콜 그레이',
                    '이미지와 같은 차콜 체스터필드 코트 — 후기 16개·평점 4.9, 30% 139,890원'),
        'top': ms(MS, '베이식 드레스 셔츠 [화이트]', '화이트', 'regular', 39900,
                  'https://www.musinsa.com/products/983339',
                  '무신사 스탠다드 베이식 드레스 셔츠 화이트',
                  '이미지와 같은 화이트 드레스 셔츠 — 후기 19,430개·평점 4.8, 15% 33,890원 (코트 안 그레이 수트 재킷과 레이어드)'),
        'bottom': reuse('m_30_business_fw', 'bottom', '이미지는 그레이 수트 슬랙스 — 울 블렌드 테이퍼드 히든 밴딩 10부 슬랙스 [미디엄 그레이]'),
        'shoes': ms('피렌체 아뜨리에(FIRENZE ATELIER)', '클래식라인 스탠다드 옥스포드 슈즈 4006 [BLACK BOX]', '블랙', 'regular', 146160,
                    'https://www.musinsa.com/products/1406835',
                    '피렌체 아뜨리에 클래식라인 스탠다드 옥스포드 슈즈 4006 BLACK BOX',
                    '이미지와 같은 블랙 옥스포드 구두 — 후기 41개, 28% 146,160원'),
        'accessory': reuse('m_30_business_fw', 'accessory', None),
        'sunglasses': reuse('m_30_business_fw', 'sunglasses', None),
        'bag': reuse('m_30_business_fw', 'bag', None),
        'perfume': reuse('m_30_business_fw', 'perfume', None),
        'belt': reuse('m_30_business_fw', 'belt', None),
    },
})

# 2-20. m_40_minimal_turtleneck_fw
add_look({
    'id': 'm_40_minimal_turtleneck_fw',
    'title': '40대+ 남 · 미니멀 터틀넥 & 베이지 팬츠',
    'subtitle': '차콜 · 베이지 · 다크 브라운',
    'age_group': '40대+', 'gender': 'm', 'season': 'fw',
    'image': '/assets/lookbook/m_40_minimal_turtleneck_fw.jpg',
    'palette': [['#3b3d40', '차콜'], ['#cbb896', '베이지'], ['#4a3524', '다크 브라운']],
    'tags': ['터틀넥', '슬랙스'],
    'model_spec': '모델 기준 177cm · 73kg · 상의 L / 하의 32',
    'fit_notes': {
        'pros': '다크 그레이 캐시미어 터틀넥 + 베이지 울 슬랙스 + 차콜 코트 조합이 절제되고 차분하며, 다크 브라운 스웨이드 로퍼로 부드러운 마무리를 줍니다.',
        'cons': '베이지 슬랙스는 흙먼지·때가 잘 보여 관리가 필요하고, 터틀넥은 캐시미어 100이라 세탁 시 반드시 드라이클리닝을 권장합니다.',
    },
    'style_note': '40대 중반 남성. 다크 그레이 캐시미어 100 터틀넥 니트를 라이트 베이지 테이퍼드 슬랙스에 넣고, 블랙 싱글 코트·다크 브라운 스웨이드 페니 로퍼·실버 드레스 시계로 절제된 겨울 미니멀 룩을 완성했습니다.',
    'items': {
        'outer': reuse('m_20_bf_date_fw', 'outer', '이미지는 차콜 — 실제 상품은 캐시미어 블렌드 오버사이즈 싱글 코트 [블랙]'),
        'top': ms(MS, '[프리미엄] 캐시미어 100 터틀 넥 니트 [다크 그레이]', '다크 그레이', 'regular', 139900,
                  'https://www.musinsa.com/products/3435623',
                  '무신사 스탠다드 캐시미어 100 터틀 넥 니트 다크 그레이',
                  '이미지는 차콜 터틀넥 — 실제 상품은 다크 그레이 프리미엄 캐시미어 100 터틀넥, 후기 74개·평점 4.9, 23% 107,690원'),
        'bottom': ms(MS, '테이퍼드 히든 밴딩 10부 슬랙스 [라이트 베이지]', '라이트 베이지', 'regular', 49900,
                     'https://www.musinsa.com/products/1669792',
                     '무신사 스탠다드 테이퍼드 히든 밴딩 10부 슬랙스 라이트 베이지',
                     '이미지는 베이지 와이드 울 팬츠 — 실제 상품은 라이트 베이지 테이퍼드 10부 슬랙스, 후기 1,187개·평점 4.9, 60% 19,890원'),
        'shoes': reuse('m_40_classic_fw', 'shoes', '이미지는 다크 브라운 스웨이드 로퍼 — 스웨이드 클래식 페니 로퍼 [다크 브라운]'),
        'accessory': reuse('m_20_minimal_fw', 'accessory', None),
        'sunglasses': reuse('m_20_bf_date_fw', 'sunglasses', None),
        'bag': reuse('m_20_bf_date_fw', 'bag', None),
        'perfume': reuse('m_40_casual_fw', 'perfume', None),
        'belt': reuse('m_40_classic_fw', 'belt', None),
    },
})

# ── 3) 신규 룩 item_count / verified_count / notes ──────────────────
NEW_IDS = [
    'f_10_denim_skirt_fw', 'f_10_cargo_fw',
    'f_20_gf_knit_dress_fw', 'f_20_gf_leather_mini_fw', 'f_20_minimal_slacks_fw', 'f_20_daily_pleats_fw', 'f_20_classic_tweed_fw',
    'f_30_gf_offshoulder_fw', 'f_30_business_suit_fw', 'f_30_daily_denim_fw', 'f_30_minimal_coat_fw',
    'f_40_gf_wrap_dress_fw', 'f_40_business_tweed_fw', 'f_40_minimal_wide_fw', 'f_40_daily_cardigan_fw',
    'm_20_bf_knit_fw', 'm_30_bf_leather_fw', 'm_30_daily_hoodie_fw', 'm_40_business_coat_fw', 'm_40_minimal_turtleneck_fw',
]
for lid in NEW_IDS:
    l = looks[lid]
    assert set(l['items'].keys()) == {'outer', 'top', 'bottom', 'shoes', 'accessory', 'sunglasses', 'bag', 'perfume', 'belt'}, lid
    assert all(v is not None for v in l['items'].values()), lid
    l['item_count'] = sum(1 for v in l['items'].values() if v)
    l['verified_count'] = sum(1 for v in l['items'].values() if v and v.get('link_verified'))
    l.setdefault('notes', 'Phase 3 신규 룩 — 예상가는 2026-12-26 확인일 기준, 링크는 검증 결과를 함께 표기. 후기는 원사이트 상품 페이지 후기 탭에서 확인.')

# ── 4) 정렬 (키즈 → 10대 → 20대 → 30대 → 40대+, 같은 연령 안 여성 먼저) ──
order = [
    'f_kids_daily_fw', 'm_kids_daily_fw',
    'f_10_daily_fw', 'f_10_pleated_fw', 'f_10_midi_skirt_fw', 'f_10_denim_skirt_fw', 'f_10_cargo_fw', 'm_10_daily_fw', 'm_10_date_fw',
    'f_20_daily_fw', 'f_20_minimal_fw', 'f_20_gf_mini_fw', 'f_20_gf_midi_slit_fw', 'f_20_bootcut_fw',
    'f_20_gf_knit_dress_fw', 'f_20_gf_leather_mini_fw', 'f_20_minimal_slacks_fw', 'f_20_daily_pleats_fw', 'f_20_classic_tweed_fw',
    'm_20_daily_fw', 'm_20_minimal_fw', 'm_20_bf_date_fw', 'm_20_bf_knit_fw',
    'f_30_business_fw', 'f_30_minimal_fw', 'f_30_gf_long_skirt_fw', 'f_30_wide_pants_fw', 'f_30_hline_skirt_fw',
    'f_30_gf_offshoulder_fw', 'f_30_business_suit_fw', 'f_30_daily_denim_fw', 'f_30_minimal_coat_fw',
    'm_30_business_fw', 'm_30_minimal_fw', 'm_30_bf_leather_fw', 'm_30_daily_hoodie_fw',
    'f_40_classic_fw', 'f_40_daily_fw', 'f_40_long_skirt_fw', 'f_40_straight_pants_fw',
    'f_40_gf_wrap_dress_fw', 'f_40_business_tweed_fw', 'f_40_minimal_wide_fw', 'f_40_daily_cardigan_fw',
    'm_40_classic_fw', 'm_40_casual_fw', 'm_40_business_coat_fw', 'm_40_minimal_turtleneck_fw',
]
assert set(order) == set(looks.keys()), (set(looks.keys()) ^ set(order))
assert len(order) == 48, len(order)
d['looks'] = [looks[i] for i in order]

for l in d['looks']:
    l['item_count'] = sum(1 for v in l['items'].values() if v)
    l['verified_count'] = sum(1 for v in l['items'].values() if v and v.get('link_verified'))

# ── 5) meta 갱신 ───────────────────────────────────────────────────────
items = [v for l in d['looks'] for v in l['items'].values() if v]
m = d['meta']
m['version'] = 'v4.4-phase3'
m['updated_at'] = '2026-12-26'
m['total_looks'] = len(d['looks'])
m['age_groups'] = ['키즈', '10대', '20대', '30대', '40대+']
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
m['lookbook_style'] = 'v4.1 editorial studio all 48 cuts (키즈 2 복원 + Phase2 12 + Phase3 20 · 2026-12-26)'
m['phase2'] = {
    'kids_removed': ['m_kids_daily_fw', 'f_kids_daily_fw'],
    'women_looks': sum(1 for l in d['looks'] if l['gender'] == 'f'),
    'men_looks': sum(1 for l in d['looks'] if l['gender'] == 'm'),
    'teen_note': '10대는 15세~ 기준, 단정·비성적 스타일링. 선택 5종 모두 성인과 동일하게 활성화.',
    'model_spec_note': '모델 기준 값은 AI 룩북 피규어의 참고 비율(가상)이며 실제 판매 상품의 착용 모델 사이즈가 아닙니다.',
}
m['phase3'] = {
    'kids_restored': ['f_kids_daily_fw', 'm_kids_daily_fw'],
    'kids_note': '키즈 2룩은 v4.1 스튜디오 컷 복원 — 선글라스·벨트 null(해당 없음), 신발은 키즈 스니커즈만.',
    'new_looks': NEW_IDS,
    'new_looks_count': len(NEW_IDS),
    'women_looks': sum(1 for l in d['looks'] if l['gender'] == 'f'),
    'men_looks': sum(1 for l in d['looks'] if l['gender'] == 'm'),
    'dress_slot_note': '원피스 룩(f_20_gf_knit_dress_fw · f_40_gf_wrap_dress_fw)은 원피스를 상의 슬롯에, 겨울용 기모 타이즈를 하의 슬롯에 표기했습니다.',
}

json.dump(d, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('looks', len(d['looks']), 'women', m['phase3']['women_looks'], 'men', m['phase3']['men_looks'])
print('items', m['stats'])
print(collections.Counter(l['gender'] for l in d['looks']))
print(collections.Counter(l['age_group'] for l in d['looks']))
nulls = [(l['id'], k) for l in d['looks'] for k, v in l['items'].items() if not v]
print('null items:', nulls)
nospec = [l['id'] for l in d['looks'] if not l.get('model_spec') or not l.get('fit_notes') or not l.get('tags')]
print('missing meta:', nospec)
