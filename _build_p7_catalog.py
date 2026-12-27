#!/usr/bin/env python3
"""요즘룩 Phase 7 카탈로그 빌더 (v4.9 · 140룩 · v7 스커트 10종 10컷 · 2026-12-27)
- 기존 130룩(이미지·제목·상품·엔트리)은 그대로 보존하고, 그 앞(0~9번)에 v7 10컷을 새로 추가한다.
  · 여성 10 (전원 20·30대): 20대 6 · 30대 4
  · 전체 140룩 (여 78 · 남 62) — 신규 룩 id 는 모두 `v7_` prefix (기존 id 와 겹치지 않음)
- 이미지: downloads/lookbook_src/v7_raw/v7_f_*.png → assets/lookbook/v7_f_*.jpg (800×1000 progressive · EXIF 0 · ≤190KB)
- 상품: 기존 검증 상품 재사용 + 신규 10종(스커트 9종 + 시어링 크롭 재킷 1종)은 2026-12-27 무신사 검색 SSR·상품 페이지에서
  상품명·정가·판매가·후기 수 확인 (curl 403 봇차단 → link_verified false, link_note 에 근거 기재). 가짜 URL·가짜 후기 0건.
"""
import json, copy, collections, re

SRC = 'assets/catalog_v3.json'
DST = 'assets/catalog_v3.json'

d = json.load(open(SRC, encoding='utf-8'))
looks = {l['id']: l for l in d['looks']}
assert len(looks) == 130, len(looks)
assert not any(k.startswith('v7_') for k in looks)
BASE_ORDER = [l['id'] for l in d['looks']]

OPT5 = ['accessory', 'sunglasses', 'bag', 'perfume', 'belt']
CORE = ['outer', 'top', 'bottom', 'shoes']

MUSINSA_NOTE = 'curl 403 (Cloudflare 봇차단) — 무신사 검색 SSR(2026-12-27)에서 상품명·정가·판매가·후기수 일치 확인'
P7_NOTES = ('Phase 7 (v7 스커트 10종 · 2026-12-27) 룩 — 예상가는 2026-12-27 무신사 검색 기준 정가, '
            '링크는 검증 결과를 함께 표기. 후기는 원사이트 상품 페이지 후기 탭에서 확인.')


def score(rs):
    return '%.1f' % (rs / 20.0)


def rv(rc, rs, rate, price):
    """후기 0개면 평점 생략."""
    if not rc:
        return '후기 0개, {}% {:,}원'.format(rate, price) if rate else '후기 0개, {:,}원'.format(price)
    s = '후기 {:,}개·평점 {}'.format(rc, score(rs))
    if rate:
        s += ', {}% {:,}원'.format(rate, price)
    else:
        s += ', {:,}원'.format(price)
    return s


# ── 2026-12-27 무신사 검색 SSR·상품 페이지 확인 신규 상품 10종 ───────────────────────
def NP(brand, model, color, fit, normal, price, rate, rc, rs, url, sq=None):
    return {
        'brand': brand, 'model_name': model, 'color': color, 'fit': fit,
        'est_price_krw': normal, 'product_url': url,
        'exact_search_query': sq or (brand + ' ' + model).replace('[', '').replace(']', ''),
        'review_text': rv(rc, rs, rate, price),
    }


NEW_PRODUCTS = {
    # 01 머메이드 니트 롱스커트
    'cools_mermaid_long': NP('쿨시스', 'CS SNUG MERMAID LONG SKIRT-082 (BLACK)', '블랙', 'regular',
                             79000, 71100, 10, 2, 100, 'https://www.musinsa.com/products/7589116'),
    # 02 트위드 A라인 미니스커트
    'avandress_chess_tweed': NP('어반드레스', 'Chess Tweed Mini Skirt BLACK', '블랙', 'regular',
                                58000, 40600, 30, 27, 92, 'https://www.musinsa.com/products/3599495'),
    # 03 레더 H라인 미디스커트 (브라운·백 슬릿)
    'nonandnon_leather_slit': NP('논앤논', '비건 레더 절개 슬릿 스커트_NFSK6546 (브라운)', '브라운', 'regular',
                                 120000, 114000, 5, 0, 0, 'https://www.musinsa.com/products/7046733'),
    # 04 울 랩 미디스커트 (카멜·벨티드)
    'noirer_belted_midi': NP('노이어 포 우먼', '스웨이드 벨티드 미디 스커트 (카멜)', '카멜', 'regular',
                             138000, 113160, 18, 0, 0, 'https://www.musinsa.com/products/5106109'),
    # 05 새틴 슬립 롱스커트 (아이보리·샴페인)
    'mswn_satin_long': NP('무신사 스탠다드 우먼', '우먼즈 새틴 롱 스커트 [아이보리]', '아이보리', 'regular',
                          39900, 21890, 45, 60, 92, 'https://www.musinsa.com/products/4650705'),
    # 06 코듀로이 미니스커트 (버건디)
    'mswn_corduroy_mini_burg': NP('무신사 스탠다드 우먼', '우먼즈 코듀로이 미니 스커트 [버건디]', '버건디', 'regular',
                                  35900, 19690, 45, 13, 96, 'https://www.musinsa.com/products/5166560'),
    # 08 샤 레이어드 미디스커트 (블랙)
    'adaul_sheer_midi': NP('어다울', 'Wrinkle see through layered midi skirt - black', '블랙', 'regular',
                           110000, 104500, 5, 1, 100, 'https://www.musinsa.com/products/4236352'),
    # 09 울 맥시 스커트 (멜란지 그레이)
    'majournee_maxi_wool': NP('마조네', 'MAXI WOOL SKIRT_MELANGE GREY', '멜란지 그레이', 'regular',
                              174000, 104400, 40, 2, 100, 'https://www.musinsa.com/products/5459009'),
    # 10 워시드 데님 미니스커트
    'mswn_denim_mini_washed': NP('무신사 스탠다드 우먼', '우먼즈 데님 미니 스커트 [워시드 블랙]', '워시드 블랙', 'regular',
                                 39900, 23890, 40, 2251, 96, 'https://www.musinsa.com/products/1944554'),
    # 10 시어링 크롭 재킷 (카멜)
    'mswn_shearling_crop': NP('무신사 스탠다드 우먼', '우먼즈 신세틱 스웨이드 시어링 크롭 재킷 [카멜]', '카멜', 'regular',
                              179900, 104290, 42, 60, 100, 'https://www.musinsa.com/products/3435482'),
}


def N(key, note=None):
    """2026-12-27 신규 검증 상품."""
    p = NEW_PRODUCTS[key]
    return {
        'brand': p['brand'], 'model_name': p['model_name'], 'color': p['color'], 'fit': p['fit'],
        'est_price_krw': p['est_price_krw'], 'product_url': p['product_url'],
        'exact_search_query': p['exact_search_query'], 'note': note or '',
        'http_status': 403, 'link_verified': False, 'link_note': MUSINSA_NOTE,
    }


def R(brand, model_sub, color_sub=None, note=None):
    """기존 130룩의 검증 상품 재사용 — brand 정확 + model 부분 일치(+color 부분 일치)."""
    hits = []
    for lid in BASE_ORDER:
        for slot, it in looks[lid]['items'].items():
            if it and it['brand'] == brand and model_sub in it['model_name'] \
                    and (color_sub is None or color_sub in (it.get('color') or '')):
                hits.append(it)
    assert hits, (brand, model_sub, color_sub)
    urls = {h.get('product_url') for h in hits}
    prices = {h.get('est_price_krw') for h in hits}
    assert len(urls) == 1 and len(prices) == 1, (brand, model_sub, urls, prices)
    pick = hits[0]
    if color_sub:
        exact = [h for h in hits if (h.get('color') or '') == color_sub]
        if exact:
            pick = exact[0]
    it = copy.deepcopy(pick)
    if note is not None:
        it['note'] = note
    return it


def add(spec):
    lid, title, subtitle, age, gender, palette, tags, model_spec, pros, cons, style_note, items, notes = spec
    assert lid not in looks, lid
    full = {}
    for k in CORE + OPT5:
        v = items.get(k)
        if v is None:
            full[k] = None
        else:
            kind, key, note = v
            full[k] = N(key, note) if kind == 'N' else R(*key, note=note)
    look = {
        'id': lid, 'title': title, 'subtitle': subtitle, 'age_group': age, 'gender': gender, 'season': 'fw',
        'image': '/assets/lookbook/%s.jpg' % lid, 'palette': palette, 'tags': tags, 'model_spec': model_spec,
        'fit_notes': {'pros': pros, 'cons': cons}, 'style_note': style_note, 'items': full,
        'item_count': sum(1 for x in full.values() if x),
        'verified_count': sum(1 for x in full.values() if x and x.get('link_verified')),
        'notes': notes,
    }
    looks[lid] = look
    return look


# ══════════════════ Phase 7 · v7 스커트 10종 10컷 — 전원 20·30대 여성 ══════════════════
add((
    'v7_f_01_mermaid', '20대 여 · 성수 머메이드 니트 롱스커트 클래식', '차콜 · 오트밀 · 블랙', '20대', 'f',
    [['#4a4b50', '차콜'], ['#d6c7ad', '오트밀'], ['#141414', '블랙']],
    ['머메이드 스커트', '니트 롱스커트', '롱스커트', '핏 터틀넥', '크롭 울자켓', '앵클부츠'], '모델 기준 168cm · 48kg · 상의 S / 하의 26',
    '하이웨스트 머메이드 니트 롱스커트가 허리에서 골반·허벅지 라인을 따라 곡선을 살리고 무릎 아래로 부드럽게 퍼져 잘록한 허리와 긴 다리 라인을 강조합니다. 크롭 울자켓이 허리선을 정확히 끊어 줍니다.',
    '머메이드 니트는 골반·허벅지 라인이 자연스러운 체형에서 실루엣이 가장 예쁘고, 니트 특성상 늘어남·보풀에 주의해 접어서 보관하세요. 앵클부츠는 굽이 낮아 활동성은 좋지만 키가 작으면 5cm 이상 굽을 추천합니다.',
    '20대 여성. 성수 콘크리트 골목에서 차콜 크롭 울자켓 안에 오트밀 핏 터틀넥을 넣고, 차콜 머메이드 니트 롱스커트·블랙 스웨드 앵클부츠·브라운 스웨이드 숄더백으로 겨울 클래식 룩을 완성했습니다.',
    {
        'outer': ('R', ('미쏘', '울블렌디드 더블 숏자켓', '블랙'), '이미지는 차콜 크롭 울자켓 — 실제 상품은 미쏘 울블렌디드 더블 숏자켓_MIWJKGV02B (블랙) · ' + rv(13, 98, 30, 69900) + ' (컬러 코드 B · 옵션 확인 권장)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 캐시미어 100 터틀 넥 니트', '아이보리'), '이미지는 오트밀 핏 터틀넥(자켓 안쪽) — 실제 상품은 우먼즈 캐시미어 100 터틀 넥 니트 [아이보리] · 89,900원'),
        'bottom': ('N', 'cools_mermaid_long', '이미지는 차콜 머메이드 니트 롱스커트 — 실제 상품은 쿨시스 CS SNUG MERMAID LONG SKIRT-082 (BLACK) · ' + rv(2, 100, 10, 71100) + ' (무신사단독)'),
        'shoes': ('R', ('CHARLES & KEITH (찰스앤키스)', '인조 스웨이드 포인티드 힐 앵클 부츠', '블랙'), '이미지는 블랙 스웨드 힐 앵클부츠 — 실제 상품은 찰스앤키스 인조 스웨이드 포인티드 힐 앵클 부츠 CK1-90920184 (블랙) · 90,900원'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Dual Hoops Earings'), '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings (29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('알리스', '슬롯 벨티드 스웨이드 호보 크로스백', '브라운'), '이미지는 다크 브라운 스몰 숄더백 — 실제 상품은 알리스 슬롯 벨티드 스웨이드 호보 크로스백 [브라운] · ' + rv(765, 96, 30, 53900)),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 라레 50mL'), '이미지에 향수 미노출 — 데일리 우디 잔향 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P7_NOTES,
))

add((
    'v7_f_02_tweed_a', '20대 여 · 한남 트위드 A라인 미니스커트 여친룩', '블랙·화이트 트위드 · 금장 숏자켓 · 블랙', '20대', 'f',
    [['#1b1b1c', '블랙 트위드'], ['#ece7dc', '화이트 트위드'], ['#7a6a3c', '골드 버튼']],
    ['트위드 스커트', 'A라인', '미니스커트', '금장 숏자켓', '시어 타이즈', '니하이부츠'], '모델 기준 167cm · 47kg · 상의 S / 하의 25',
    '하이웨스트 A라인 트위드 미니스커트가 허리를 잘록하게 잡고 골반 아래로 퍼지는 A라인으로 다리 라인을 길어 보이게 합니다. 금장 버튼 숏자켓으로 상체는 짧게, 시어 타이즈·니하이부츠로 아래는 길게 정리했습니다.',
    '미니스커트·시어 타이즈 조합은 한겨울에 춥기 때문에 기모 타이즈·니하이부츠로 보온을 보강하고, 트위드 소재는 보풀·올뜯김에 주의하세요.',
    '20대 여성. 한남동 오르막길에서 블랙 금장 크롭 트위드 자켓을 오픈으로 걸치고, 블랙·화이트 체크 트위드 A라인 미니스커트·시어 블랙 타이즈·블랙 레더 니하이부츠·블랙 숄더백으로 겨울 여친룩을 완성했습니다.',
    {
        'outer': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 울 블렌드 테리 부클 트위드 재킷', '블랙'), '이미지는 금장 버튼 블랙 크롭 트위드 자켓 — 실제 상품은 우먼즈 울 블렌드 테리 부클 트위드 재킷 [블랙] (골드 버튼) · 후기 70개·30% 69,890원'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 리브드 슬림 스퀘어 넥 니트', '블랙'), '이미지는 블랙 슬림 이너 — 실제 상품은 우먼즈 리브드 슬림 스퀘어 넥 니트 [블랙] · 35,900원'),
        'bottom': ('N', 'avandress_chess_tweed', '이미지는 블랙·화이트 체크 트위드 A라인 미니스커트 — 실제 상품은 어반드레스 Chess Tweed Mini Skirt BLACK · ' + rv(27, 92, 30, 40600) + ' (울 혼방이 아닌 트위드 룩 폴리 100%)'),
        'shoes': ('R', ('솔트앤초콜릿', '스퀘어 토 베이직 롱부츠'), '이미지는 블랙 레더 니하이부츠(굽 있음) — 실제 상품은 솔트앤초콜릿 스퀘어 토 베이직 롱부츠 412248004 (3cm/2color) · ' + rv(1339, 96, 35, 77350) + ' (굽 높이는 이미지와 다를 수 있음)'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Chunky oval Earings', '로즈골드'), '이미지의 작은 골드 이어링 — 로즈필드 Chunky oval Earings (로즈골드 · 29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('STAND OIL (스탠드오일)', 'Square Low Bag', '블랙'), '이미지는 블랙 숄더백 — 실제 상품은 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙 (29CM 검증)'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 이브닝글로우 50mL'), '이미지에 향수 미노출 — 저녁 외출용 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P7_NOTES,
))

add((
    'v7_f_03_leather_h', '30대 여 · 서촌 레더 H라인 미디스커트 데일리', '에스프레소 브라운 · 차콜 · 블랙', '30대', 'f',
    [['#4a2c21', '에스프레소 브라운'], ['#34353a', '차콜'], ['#131313', '블랙']],
    ['레더 스커트', 'H라인', '미디스커트', '슬릿', '하프코트', '부츠'], '모델 기준 167cm · 49kg · 상의 S / 하의 26',
    '하이웨스트 레더 H라인 미디스커트가 허리에서 골반까지 감싸고 일자로 떨어져 다리가 길어 보입니다. 뒷트임으로 걸음이 편하고, 오픈한 차콜 하프코트가 블랙 터틀넥·슬림 라인을 강조합니다.',
    '레더 스커트는 기온이 낮으면 뻣뻣하게 느껴질 수 있어 안감·기모 옵션을 확인하고, 보관 시 다른 색 원단과 붙지 않게 하세요. H라인은 골반이 넓으면 한 사이즈 여유를 권장합니다.',
    '30대 여성. 서촌 한옥 돌담길에서 차콜 더블 하프코트를 오픈으로 입고, 블랙 슬림 터틀넥을 레더 H라인 미디스커트(에스프레소 브라운·뒷트임)에 넣어 다크 브라운 앵클부츠로 매치했습니다.',
    {
        'outer': ('R', ('무신사 스탠다드 우먼', '캐시미어 블렌드 더블 하프 코트', '차콜 그레이'), '이미지는 차콜 울 하프코트 — 실제 상품은 무신사 스탠다드 우먼 [오헤시오 컬래버] 캐시미어 블렌드 더블 하프 코트 [차콜 그레이] · ' + rv(354, 98, 30, 160890)),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'), '이미지는 블랙 슬림 터틀넥 — 실제 상품은 [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙] · 89,900원'),
        'bottom': ('N', 'nonandnon_leather_slit', '이미지는 에스프레소 브라운 레더 H라인 미디스커트(뒷트임) — 실제 상품은 논앤논 비건 레더 절개 슬릿 스커트_NFSK6546 (브라운, 미니멀 H라인·백 슬릿) · 무신사 후기 0개(29CM 리뷰 5개) · 5% 114,000원 · 기장은 상세 실측 확인 권장'),
        'shoes': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 스트랩 슬라우치 부츠', '다크 브라운'), '이미지는 다크 브라운 레더 앵클부츠 — 실제 상품은 우먼즈 스트랩 슬라우치 부츠 [다크 브라운] · 119,900원'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Dual Hoops Earings'), '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings (29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('STAND OIL (스탠드오일)', 'Square Low Bag', '블랙'), '이미지에 가방 미노출(양손 주머니) — 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙 추가 옵션 (29CM 검증)'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 카모 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P7_NOTES,
))

add((
    'v7_f_04_wrap', '30대 여 · 광화문 울 랩 미디스커트 비즈니스', '카멜 · 블랙 터틀넥 · 블랙', '30대', 'f',
    [['#c49a6c', '카멜'], ['#141414', '블랙'], ['#2b2b2b', '차콜']],
    ['랩 스커트', '울 스커트', '미디스커트', '허리 벨트', '블랙 터틀넥', '앵클부츠'], '모델 기준 168cm · 50kg · 상의 S / 하의 27',
    '하이웨스트 카멜 랩 미디스커트를 허리 벨트로 묶어 잘록한 허리와 긴 다리 라인을 만듭니다. 블랙 슬림 터틀넥을 넣어 입어 상·하체 비율이 깔끔하고, 블랙 앵클부츠가 라인을 정리합니다.',
    '랩 스커트는 바람이나 걸음에 따라 겹침이 벌어질 수 있어 속바지·안감을 확인하고, 밝은 카멜 울은 오염·보풀에 주의하세요.',
    '30대 여성. 광화문 광장의 오피스 타워 앞에서 블랙 슬림 터틀넥을 카멜 울 랩 미디스커트(허리 벨트)에 넣고, 블랙 레더 앵클부츠·블랙 레더 토트백으로 단정한 출근 비즈니스 룩을 완성했습니다.',
    {
        'outer': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 캐시미어 블렌드 핸드메이드 발마칸 로브 코트', '카멜'), '이미지에는 코트 미착용(터틀넥+랩 스커트) — 카멜 코트 레이어드용 추가 옵션 · 우먼즈 캐시미어 블렌드 핸드메이드 발마칸 로브 코트 [카멜] (249,900원)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'), '이미지와 같은 블랙 슬림 터틀넥 — [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙] · 89,900원'),
        'bottom': ('N', 'noirer_belted_midi', '이미지는 카멜 울 랩 미디스커트 + 허리 벨트 — 실제 상품은 노이어 포 우먼 스웨이드 벨티드 미디 스커트 (카멜, 스웨이드 촉감·벨티드 A라인 미디) · 무신사 후기 0개(29CM 리뷰 5개) · ' + rv(0, 0, 18, 113160)),
        'shoes': ('R', ('MUSINSA STANDARD', '라운드 스퀘어 앵클 부츠', '블랙'), '이미지는 블랙 레더 로퍼형 앵클부츠 — 실제 상품은 무신사 스탠다드 라운드 스퀘어 앵클 부츠 [블랙] · 159,900원'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Chunky oval Earings', '로즈골드'), '이미지의 작은 골드 이어링 — 로즈필드 Chunky oval Earings (로즈골드 · 29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('OSOI (오소이)', 'TOTE BROCLE [STONE BLACK]'), '이미지는 블랙 레더 토트백 — 실제 상품은 오소이 TOTE BROCLE [STONE BLACK] (29CM 검증)'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 보타리 50mL'), '이미지에 향수 미노출 — 출근용 잔향 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지는 스커트 자체 허리 벨트 — 별도 벨트는 추가 옵션'),
    },
    P7_NOTES,
))

add((
    'v7_f_05_satin', '20대 여 · 도산 새틴 슬립 롱스커트 클래식', '샴페인 새틴 · 차콜 · 블랙', '20대', 'f',
    [['#e7d9bf', '샴페인'], ['#3b3c40', '차콜'], ['#131313', '블랙']],
    ['새틴 스커트', '슬립 롱스커트', '롱스커트', '크롭 하프코트', '핏 니트', '앵클부츠'], '모델 기준 168cm · 48kg · 상의 S / 하의 26',
    '광택이 흐르는 하이웨스트 새틴 롱스커트가 허리에서 골반·허벅지 라인을 부드럽게 감싸고, 크롭 하프코트로 허리선을 짧게 끊어 다리 라인을 길게 보여 줍니다. 도톰한 핏 니트를 넣어 입어 상체는 슬림하게 정리됩니다.',
    '새틴 소재는 주름·수분에 약해 세탁 후 스팀을 권장하고, 밝은 샴페인 컬러는 속옷 라인이 비치지 않는 안감·슬립을 확인하세요.',
    '20대 여성. 도산 글래스 스토어 거리에서 차콜 크롭 하프코트를 오픈으로 입고, 차콜 핏 니트를 샴페인 새틴 슬립 롱스커트에 넣어 블랙 스웨드 앵클부츠로 마무리한 겨울 클래식 룩입니다.',
    {
        'outer': ('R', ('미쏘', '울블렌디드 반더블 스탠카라 숏코트', '그레이'), '이미지는 차콜 크롭 하프코트 — 실제 상품은 미쏘 울블렌디드 반더블 스탠카라 숏코트_MIWJHGV32B [그레이(차콜 계열)] · ' + rv(126, 96, 38, 79900)),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 믹스드 얀 크루 넥 니트', '멜란지 그레이'), '이미지는 차콜 도톰 핏 니트 — 실제 상품은 우먼즈 믹스드 얀 크루 넥 니트 [멜란지 그레이] · 69,900원'),
        'bottom': ('N', 'mswn_satin_long', '이미지는 샴페인 새틴 슬립 롱스커트 — 실제 상품은 무신사 스탠다드 우먼 우먼즈 새틴 롱 스커트 [아이보리] · ' + rv(60, 92, 45, 21890) + ' (아이보리·샴페인 계열)'),
        'shoes': ('R', ('CHARLES & KEITH (찰스앤키스)', '인조 스웨이드 포인티드 힐 앵클 부츠', '블랙'), '이미지는 블랙 스웨드 슬림힐 앵클부츠 — 실제 상품은 찰스앤키스 인조 스웨이드 포인티드 힐 앵클 부츠 CK1-90920184 (블랙) · 90,900원'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Dual Hoops Earings'), '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings (29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('STAND OIL (스탠드오일)', 'Square Low Bag', '블랙'), '이미지에 가방 미노출(핸드폰을 든 자세) — 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙 추가 옵션 (29CM 검증)'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 선샤인 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 서클 이탈리안 레더 벨트_22mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P7_NOTES,
))

add((
    'v7_f_06_corduroy', '20대 여 · 연남 코듀로이 미니스커트 데일리', '버건디 코듀로이 · 크림 · 초콜릿', '20대', 'f',
    [['#6d1f2b', '버건디'], ['#efe6d5', '크림'], ['#4b3224', '초콜릿']],
    ['코듀로이 스커트', '미니스커트', '버건디', '슬림 니트', '타이즈', '로퍼'], '모델 기준 165cm · 47kg · 상의 S / 하의 25',
    '하이웨스트 코듀로이 미니스커트가 허리를 높게 잡고 허벅지 라인을 슬림하게 정리합니다. 크림 슬림 니트를 넣어 입어 잘록한 허리선이 강조되고, 블랙 타이즈·브라운 로퍼로 다리 라인이 길어 보입니다.',
    '코듀로이 미니스커트는 보온성이 낮아 기모 타이즈를 추천하고, 골이 눌리면 자국이 남으니 옷걸이보다 접어서 보관하세요.',
    '20대 여성. 연남동 카페 골목에서 크림 슬림 니트를 버건디 코듀로이 미니스커트(얇은 허리 벨트)에 넣고, 블랙 타이즈·브라운 페니 로퍼·초콜릿 스웨이드 숄더백으로 따뜻한 겨울 데일리 룩을 완성했습니다.',
    {
        'outer': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 램스울 가디건', '오트밀'), '이미지에는 아우터 미착용 — 레이어드용 카디건 추가 옵션 · 우먼즈 램스울 가디건 [오트밀] (후기 16개, 45% 27,390원)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '[플러스] 우먼즈 캐시미어 100 크루 넥 니트', '아이보리'), '이미지는 크림 슬림 니트 — 실제 상품은 [플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리] · 109,900원'),
        'bottom': ('N', 'mswn_corduroy_mini_burg', '이미지는 버건디 코듀로이 미니스커트 — 실제 상품은 무신사 스탠다드 우먼 우먼즈 코듀로이 미니 스커트 [버건디] · ' + rv(13, 96, 45, 19690)),
        'shoes': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 스웨이드 셔링 페니 로퍼', '브라운'), '이미지는 브라운 레더 페니 로퍼 — 실제 상품은 우먼즈 스웨이드 셔링 페니 로퍼 [브라운] · 69,900원'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Dual Hoops Earings'), '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings (29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('알리스', '슬롯 벨티드 스웨이드 호보 크로스백', '브라운'), '이미지는 초콜릿 스웨이드 숄더백 — 실제 상품은 알리스 슬롯 벨티드 스웨이드 호보 크로스백 [브라운] · ' + rv(765, 96, 30, 53900)),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 썸머테일스 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지는 브라운 얇은 벨트 — 실제 상품은 블랙 · 29,900원'),
    },
    P7_NOTES,
))

add((
    'v7_f_07_pencil', '30대 여 · 합정 하운드투스 펜슬 미니스커트 비즈니스', '블랙·그레이 하운드투스 · 블랙 자켓 · 버건디 백', '30대', 'f',
    [['#3f4044', '하운드투스'], ['#111111', '블랙'], ['#6a1c2a', '버건디']],
    ['하운드투스', '체크 스커트', '펜슬 스커트', '미니스커트', '핏 자켓', '버건디 백', '부츠'], '모델 기준 168cm · 50kg · 상의 S / 하의 27',
    '하이웨스트 체크 펜슬 미니스커트가 허리·골반 라인을 따라 슬림하게 떨어지고, 허리를 잘록하게 잡아 준 블랙 핏 자켓이 모래시계 라인을 만듭니다. 버건디 백이 어두운 톤의 포인트입니다.',
    '펜슬 미니스커트는 걸음 폭이 좁아질 수 있어 뒤트임 유무를 확인하고, 체크 패턴이 부해 보이지 않도록 상의는 단색으로 맞추세요.',
    '30대 여성. 합정 벽돌 모퉁이에서 블랙 핏 자켓 안에 블랙 터틀넥을 입고, 블랙·그레이 하운드투스 펜슬 미니스커트·시어 블랙 타이즈·블랙 앵클부츠·버건디 레더 숄더백으로 세련된 출근 비즈니스 룩을 완성했습니다.',
    {
        'outer': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 크롭 블레이저', '블랙'), '이미지는 힙 기장 블랙 핏 자켓 — 실제 상품은 우먼즈 크롭 블레이저 [블랙] · 79,900원 (기장이 크롭)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'), '이미지는 블랙 터틀넥 — 실제 상품은 [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙] · 89,900원'),
        'bottom': ('R', ('델리센트', '셰퍼드 체크 미니 스커트', '그레이'), '이미지는 블랙·그레이 하운드투스 체크 펜슬 미니 — 실제 상품은 델리센트 셰퍼드 체크 미니 스커트 [GRAY] · ' + rv(1, 100, 60, 26800) + ' (타이즈는 [힛탠다드] 우먼즈 타이즈 [블랙] 별매)'),
        'shoes': ('R', ('MUSINSA STANDARD', '라운드 스퀘어 앵클 부츠', '블랙'), '이미지는 블랙 레더 앵클부츠 — 실제 상품은 무신사 스탠다드 라운드 스퀘어 앵클 부츠 [블랙] · 159,900원'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Chunky oval Earings', '로즈골드'), '이미지의 작은 골드 이어링 — 로즈필드 Chunky oval Earings (로즈골드 · 29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('프리그(FRIGG)', '소가죽 숄더 & 크로스백 Margalette_burgundy'), '이미지의 버건디 레더 숄더백 — 프리그 소가죽 숄더 & 크로스백 Margalette_burgundy (29CM 검증)'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 이브닝글로우 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 서클 이탈리안 레더 벨트_22mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P7_NOTES,
))

add((
    'v7_f_08_tulle', '20대 여 · 이태원 샤 레이어드 미디스커트 여친룩', '블랙 티러드 샤 · 차콜 크롭 자켓 · 블랙', '20대', 'f',
    [['#171717', '블랙'], ['#3c3d41', '차콜'], ['#5b4a3a', '브라운']],
    ['샤 스커트', '시스루', '레이어드', '미디스커트', '크롭 울자켓', '앵클부츠'], '모델 기준 166cm · 48kg · 상의 S / 하의 25',
    '하이웨스트에서 흐르는 블랙 레이어드 샤 미디스커트가 다리 라인을 은은하게 비추며 볼륨을 주고, 오버핏 크롭 울자켓이 허리선을 짧게 잡아 비율을 살립니다. 블랙 앵클부츠로 전체 톤을 통일했습니다.',
    '샤·튤 소재는 걸리면 올이 나기 쉬워 가방 장식·악세서리와의 마찰에 주의하고, 바람이 있는 날에는 치마가 날릴 수 있어 무게감 있는 안감을 확인하세요.',
    '20대 여성. 이태원 골목의 초저녁 불빛 아래에서 차콜 크롭 울자켓 안에 블랙 니트를 입고, 블랙 레이어드 샤 미디스커트·블랙 앵클부츠·브라운 스웨이드 숄더백으로 분위기 있는 겨울 여친룩을 완성했습니다.',
    {
        'outer': ('R', ('미쏘', '울블렌디드 더블 숏자켓', '블랙'), '이미지는 차콜 크롭 울자켓 — 실제 상품은 미쏘 울블렌디드 더블 숏자켓_MIWJKGV02B (블랙) · ' + rv(13, 98, 30, 69900)),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 리브드 슬림 스퀘어 넥 니트', '블랙'), '이미지는 블랙 라운드 니트 — 실제 상품은 우먼즈 리브드 슬림 스퀘어 넥 니트 [블랙] · 35,900원'),
        'bottom': ('N', 'adaul_sheer_midi', '이미지는 블랙 티러드 레이어드 샤 미디스커트 — 실제 상품은 어다울 Wrinkle see through layered midi skirt - black · ' + rv(1, 100, 5, 104500)),
        'shoes': ('R', ('CHARLES & KEITH (찰스앤키스)', '인조 스웨이드 포인티드 힐 앵클 부츠', '블랙'), '이미지는 블랙 힐 앵클부츠 — 실제 상품은 찰스앤키스 인조 스웨이드 포인티드 힐 앵클 부츠 CK1-90920184 (블랙) · 90,900원'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Dual Hoops Earings'), '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings (29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('알리스', '슬롯 벨티드 스웨이드 호보 크로스백', '브라운'), '이미지는 다크 브라운 스몰 숄더백 — 실제 상품은 알리스 슬롯 벨티드 스웨이드 호보 크로스백 [브라운] · ' + rv(765, 96, 30, 53900)),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 베이더인더레이크 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P7_NOTES,
))

add((
    'v7_f_09_flare_maxi', '30대 여 · 압구정 울 맥시 플레어 스커트 클래식', '네이비 맥시 플레어 · 다크그레이 벨티드 자켓 · 블랙', '30대', 'f',
    [['#1f2a44', '네이비'], ['#4a4b4f', '다크그레이'], ['#111111', '블랙']],
    ['울 스커트', '맥시 스커트', '플레어 스커트', '벨티드 크롭 자켓', '힐 부츠'], '모델 기준 169cm · 50kg · 상의 S / 하의 27',
    '하이웨스트에서 깊은 주름으로 퍼지는 울 맥시 플레어 스커트가 허리를 잘록하게 보이게 하고, 벨티드 크롭 자켓이 허리선을 높여 다리 라인을 길게 만듭니다. 힐 부츠로 맥시 기장에서도 균형이 잡힙니다.',
    '맥시 플레어는 계단·에스컬레이터에서 밟힐 수 있어 기장을 실측으로 확인하고, 밝은 바닥 오염에 주의하세요.',
    '30대 여성. 압구정 갤러리 거리에서 다크그레이 벨티드 크롭 울자켓 안에 블랙 터틀넥을 입고, 네이비 울 맥시 플레어 스커트·블랙 앵클 힐부츠·블랙 숄더백으로 우아한 겨울 클래식 룩을 완성했습니다.',
    {
        'outer': ('R', ('미쏘', '울블렌디드 반더블 스탠카라 숏코트', '그레이'), '이미지는 다크그레이 벨티드 크롭 울자켓 — 실제 상품은 미쏘 울블렌디드 반더블 스탠카라 숏코트_MIWJHGV32B [그레이(차콜 계열)] · ' + rv(126, 96, 38, 79900) + ' (벨트 디테일은 옵션 확인)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'), '이미지는 블랙 터틀넥 — 실제 상품은 [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙] · 89,900원'),
        'bottom': ('N', 'majournee_maxi_wool', '이미지는 네이비 울 맥시 플레어 스커트 — 실제 상품은 마조네 MAXI WOOL SKIRT_MELANGE GREY · ' + rv(2, 100, 40, 104400) + ' (울 60% · 멜란지 그레이)'),
        'shoes': ('R', ('MUSINSA STANDARD', '라운드 스퀘어 앵클 부츠', '블랙'), '이미지는 블랙 힐 부츠 — 실제 상품은 무신사 스탠다드 라운드 스퀘어 앵클 부츠 [블랙] · 159,900원'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Chunky oval Earings', '로즈골드'), '이미지의 작은 골드 이어링 — 로즈필드 Chunky oval Earings (로즈골드 · 29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('OSOI (오소이)', 'TONI MINI [BLACK]'), '이미지는 블랙 스몰 숄더백 — 실제 상품은 오소이 TONI MINI [BLACK] · 299,000원'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 라레 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 서클 이탈리안 레더 벨트_22mm'), '이미지는 자켓 자체 벨트 — 별도 벨트는 추가 옵션'),
    },
    P7_NOTES,
))

add((
    'v7_f_10_denim_mini', '20대 여 · 삼청 워시드 데님 미니스커트 미니멀', '차콜 워시드 데님 · 브라운 시어링 · 블랙', '20대', 'f',
    [['#393a3d', '차콜 데님'], ['#7a4a2a', '브라운 시어링'], ['#141414', '블랙']],
    ['데님 스커트', '미니스커트', '워시드', '시어링 자켓', '롱부츠'], '모델 기준 167cm · 47kg · 상의 S / 하의 25',
    '하이웨스트 차콜 워시드 데님 미니스커트가 허리를 높게 잡고 허벅지 라인을 슬림하게 정리합니다. 크롭 시어링 자켓이 허리선을 짧게 잘라 다리 라인을 길게 보여 주고, 블랙 롱부츠가 비율을 마무리합니다.',
    '데님 미니스커트·롱부츠 조합은 한겨울에 다리가 시릴 수 있어 기모 타이즈를 함께 입고, 시어링 소재는 눈·비에 젖지 않게 관리하세요.',
    '20대 여성. 삼청동 한옥·갤러리 골목에서 브라운 크롭 시어링 자켓 안에 블랙 니트를 입고, 차콜 워시드 데님 미니스커트·블랙 타이즈·블랙 롱부츠·다크 브라운 숄더백으로 캐주얼한 겨울 미니멀 룩을 완성했습니다.',
    {
        'outer': ('N', 'mswn_shearling_crop', '이미지는 초콜릿 브라운 크롭 시어링 자켓 — 실제 상품은 무신사 스탠다드 우먼 우먼즈 신세틱 스웨이드 시어링 크롭 재킷 [카멜] · ' + rv(60, 100, 42, 104290) + ' (컬러는 카멜)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'), '이미지는 블랙 니트 — 실제 상품은 [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙] · 89,900원'),
        'bottom': ('N', 'mswn_denim_mini_washed', '이미지는 차콜 워시드 데님 미니스커트 — 실제 상품은 무신사 스탠다드 우먼 우먼즈 데님 미니 스커트 [워시드 블랙] · ' + rv(2251, 96, 40, 23890)),
        'shoes': ('R', ('솔트앤초콜릿', '스퀘어 토 베이직 롱부츠'), '이미지는 블랙 레더 롱부츠 — 실제 상품은 솔트앤초콜릿 스퀘어 토 베이직 롱부츠 412248004 (3cm/2color) · ' + rv(1339, 96, 35, 77350)),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Dual Hoops Earings'), '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings (29CM 검증)'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('샌드뮤지엄', 'CACTUS HOBO BAG'), '이미지는 다크 브라운 스몰 크로스백 — 실제 상품은 샌드뮤지엄 CACTUS HOBO BAG [Suede Mocha] · ' + rv(92, 98, 10, 139500)),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 카모 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P7_NOTES,
))

# ── 정렬: 신규 v7 10컷을 맨 앞(0~9번)에, 기존 130룩은 원래 순서 그대로 뒤에 ──
V7_ORDER = [
    'v7_f_01_mermaid', 'v7_f_02_tweed_a', 'v7_f_03_leather_h', 'v7_f_04_wrap', 'v7_f_05_satin',
    'v7_f_06_corduroy', 'v7_f_07_pencil', 'v7_f_08_tulle', 'v7_f_09_flare_maxi', 'v7_f_10_denim_mini',
]
assert len(V7_ORDER) == 10
assert set(V7_ORDER) == set(looks) - set(BASE_ORDER)
order = V7_ORDER + BASE_ORDER
assert len(order) == 140

# 기존 130룩은 한 글자도 바뀌지 않았는지 확인
orig = json.load(open(SRC, encoding='utf-8'))
orig_map = {l['id']: l for l in orig['looks']}
for lid in BASE_ORDER:
    assert looks[lid] == orig_map[lid], 'existing look changed: ' + lid

d['looks'] = [looks[i] for i in order]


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


cell = collections.Counter()
age = collections.Counter()
for l in d['looks']:
    cs = concepts_of(l)
    assert len(cs) == 1, (l['id'], l['title'], cs)
    cell[(l['gender'], cs[0])] += 1
    age[(l['gender'], l['age_group'])] += 1
    if 'kids' in l['id'].lower():
        assert l['items']['sunglasses'] is None and l['items']['belt'] is None, l['id']
    else:
        assert all(l['items'][k] for k in OPT5), (l['id'], [k for k in OPT5 if not l['items'][k]])
    assert all(l['items'][k] for k in CORE), l['id']
    assert l.get('model_spec') and l.get('fit_notes', {}).get('pros') and l.get('fit_notes', {}).get('cons') and l.get('tags')
    assert l.get('palette') and len(l['palette']) == 3, l['id']

assert cell[('f', 'daily')] == 16 and cell[('f', 'minimal')] == 15 and cell[('f', 'business')] == 15 and cell[('f', 'classic')] == 16 and cell[('f', 'gf')] == 16, dict(cell)
assert cell[('m', 'daily')] == 13 and cell[('m', 'minimal')] == 13 and cell[('m', 'business')] == 12 and cell[('m', 'classic')] == 11 and cell[('m', 'bf')] == 13, dict(cell)
assert sum(1 for l in d['looks'] if l['gender'] == 'f') == 78
assert sum(1 for l in d['looks'] if l['gender'] == 'm') == 62
assert dict(age) == {('f', '키즈'): 10, ('f', '10대'): 10, ('f', '20대'): 24, ('f', '30대'): 20, ('f', '40대+'): 14,
                     ('m', '키즈'): 10, ('m', '10대'): 10, ('m', '20대'): 15, ('m', '30대'): 14, ('m', '40대+'): 13}, dict(age)
for l in d['looks']:
    if ('gf' in concepts_of(l) or 'bf' in concepts_of(l)):
        assert l['age_group'] in ('20대', '30대', '40대+'), l['id']
for lid in V7_ORDER:
    l = looks[lid]
    # 스티어링: v7 10컷은 전원 20대·30대 여성만
    assert l['gender'] == 'f' and l['age_group'] in ('20대', '30대'), lid
    assert l['item_count'] == 9 and all(l['items'][k] for k in CORE + OPT5), lid
    assert l['image'] == '/assets/lookbook/%s.jpg' % lid
assert sum(1 for x in V7_ORDER if looks[x]['age_group'] == '20대') == 6
assert sum(1 for x in V7_ORDER if looks[x]['age_group'] == '30대') == 4

# 스커트 검색 키워드(머메이드·랩·새틴·코듀로이·펜슬 등)가 신규 룩 title/tags 에 있는지 확인
def hay(l):
    return (l['title'] + ' ' + ' '.join(l['tags'])).lower()


for kw in ('머메이드', '랩', '새틴', '코듀로이', '펜슬', '하운드투스', '샤 스커트', '플레어', '데님 스커트', 'A라인', 'H라인', '미니스커트', '미디스커트', '롱스커트', '슬릿'):
    hits = [l['id'] for l in d['looks'] if kw.lower() in hay(l)]
    assert any(h.startswith('v7_') for h in hits), (kw, hits)
    print('keyword', kw, '-> v7:', [h for h in hits if h.startswith('v7_')])

# ── meta 갱신 (기존 phase2~6 기록은 그대로 두고 phase7 추가) ──
items = [v for l in d['looks'] for v in l['items'].values() if v]
m = d['meta']
m['version'] = 'v4.9-phase7'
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
m['lookbook_style'] = (m['lookbook_style'].replace(' = 130 cuts', '')
                       + ' + Phase 7 v7 10 cuts (스커트 10종: 머메이드 니트·트위드 A라인·레더 H라인·울 랩·새틴 슬립·코듀로이·하운드투스 펜슬·샤 레이어드·울 맥시 플레어·워시드 데님 · 성수·한남·서촌·광화문·도산·연남·합정·이태원·압구정·삼청 · 2026-12-27) = 140 cuts')
m['phase7'] = {
    'new_looks': V7_ORDER,
    'new_looks_count': 10,
    'added_at': '2026-12-27',
    'mode': 'append (기존 130룩 보존 · 신규 v7 10컷을 카탈로그 맨 앞 0~9번에 배치)',
    'women_looks': sum(1 for l in d['looks'] if l['gender'] == 'f'),
    'men_looks': sum(1 for l in d['looks'] if l['gender'] == 'm'),
    'concept_matrix': {
        'f': {c: sum(1 for l in d['looks'] if l['gender'] == 'f' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'gf')},
        'm': {c: sum(1 for l in d['looks'] if l['gender'] == 'm' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'bf')},
    },
    'age_matrix': {g: {a: sum(1 for l in d['looks'] if l['gender'] == g and l['age_group'] == a) for a in ('키즈', '10대', '20대', '30대', '40대+')} for g in ('f', 'm')},
    'new_looks_breakdown': {
        'women': {'daily': 2, 'minimal': 1, 'business': 2, 'classic': 3, 'gf': 2},
        'men': {},
        'age': {'20대': 6, '30대': 4},
        'only_20s_30s_women': True,
    },
    'skirt_keywords': ['머메이드', '랩', '새틴', '코듀로이', '펜슬', '하운드투스', '샤 스커트', '플레어', '데님 스커트', 'A라인', 'H라인', '미니스커트', '미디스커트', '롱스커트'],
    'source_images': 'downloads/lookbook_src/v7_raw/v7_f_*.png (AI 생성) · contact sheet downloads/yozmlook_v7_skirts_sheet_1227.png',
    'image_spec': '800×1000 progressive JPEG · EXIF 0 · ≤190KB · AI 실사(흐린 날 확산광 · 서울 스트릿 10곳 · 35mm 필름 그레인)',
    'new_products_count': len(NEW_PRODUCTS),
    'new_products_note': '신규 10종(스커트 9종 + 시어링 크롭 재킷 1종)은 2026-12-27 무신사 검색 SSR·상품 페이지에서 상품명·정가·판매가·후기 수를 확인해 추가(curl 403 봇차단 → link_verified false, link_note 근거 기재). 가짜 URL·가짜 후기 0건. 이미지와 실제 상품의 색·실루엣 차이는 각 상품 note에 정직 기재.',
    'freeze_note': '기존 130룩(이미지·제목·상품·엔트리)은 데이터 변경 0건 — 순서만 신규 10룩 뒤로 이동(기존 이미지 130장 무변경).',
}

json.dump(d, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('looks', len(d['looks']), 'women', m['phase7']['women_looks'], 'men', m['phase7']['men_looks'])
print('items', m['stats'])
print('concept cell', dict(cell))
print('age', dict(age))
