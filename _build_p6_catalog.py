#!/usr/bin/env python3
"""요즘룩 Phase 6 카탈로그 빌더 (v4.8 · 130룩 · v6 10컷 · 2026-12-27)
- 기존 120룩(이미지·제목·상품·엔트리)은 그대로 보존하고, 그 앞(0~9번)에 v6 10컷을 새로 추가한다.
  · 여성 6 (스커트 6종: 미니 3 · 미디 2 · 롱 슬릿 1) : 20대 4 · 30대 2
  · 남성 4 : 20대 2 · 30대 1 · 40대+ 1
  · 전체 130룩 (여 68 · 남 62) — 신규 룩 id 는 모두 `v6_` prefix (기존 id 와 겹치지 않음)
- 이미지: downloads/lookbook_src/v6_raw/01.jpg~10.jpg → assets/lookbook/v6_*.jpg (800×1000 progressive · EXIF 0 · ≤190KB)
- 상품: 기존 검증 상품 재사용 + 신규 18종은 2026-12-27 무신사 검색 SSR에서 상품명·정가·판매가·후기 수 확인
  (curl 403 봇차단 → link_verified false, link_note 에 근거 기재). 가짜 URL·가짜 후기 0건.
"""
import json, copy, collections, re

SRC = 'assets/catalog_v3.json'
DST = 'assets/catalog_v3.json'

d = json.load(open(SRC, encoding='utf-8'))
looks = {l['id']: l for l in d['looks']}
assert len(looks) == 120, len(looks)
assert not any(k.startswith('v6_') for k in looks)
BASE_ORDER = [l['id'] for l in d['looks']]

OPT5 = ['accessory', 'sunglasses', 'bag', 'perfume', 'belt']
CORE = ['outer', 'top', 'bottom', 'shoes']

MUSINSA_NOTE = 'curl 403 (Cloudflare 봇차단) — 무신사 검색 SSR(2026-12-27)에서 상품명·정가·판매가·후기수 일치 확인'
P6_NOTES = ('Phase 6 (v6 10컷 · 2026-12-27) 룩 — 예상가는 2026-12-27 무신사 검색 기준 정가, '
            '링크는 검증 결과를 함께 표기. 후기는 원사이트 상품 페이지 후기 탭에서 확인.')


def score(rs):
    return '%.1f' % (rs / 20.0)


def rv(rc, rs, rate, price):
    s = '후기 {:,}개·평점 {}'.format(rc, score(rs))
    if rate:
        s += ', {}% {:,}원'.format(rate, price)
    else:
        s += ', {:,}원'.format(price)
    return s


# ── 2026-12-27 무신사 검색 SSR 확인 신규 상품 18종 ─────────────────────────────
def NP(brand, model, color, fit, normal, price, rate, rc, rs, url, sq=None):
    return {
        'brand': brand, 'model_name': model, 'color': color, 'fit': fit,
        'est_price_krw': normal, 'product_url': url,
        'exact_search_query': sq or (brand + ' ' + model).replace('[', '').replace(']', ''),
        'review_text': rv(rc, rs, rate, price),
    }


NEW_PRODUCTS = {
    # 01 롱부츠
    'salt_longboot': NP('솔트앤초콜릿', '스퀘어 토 베이직 롱부츠 412248004 (3cm/2color)', '블랙(2color)', 'regular',
                        119000, 77350, 35, 1339, 96, 'https://www.musinsa.com/products/2785379'),
    # 02 스웨이드 미니 스커트
    'mswn_suede_mini': NP('무신사 스탠다드 우먼', '[한소희 PICK] 우먼즈 신세틱 스웨이드 미니 스커트 [브라운]', '브라운', 'regular',
                          39900, 29890, 25, 130, 98, 'https://www.musinsa.com/products/5290316'),
    # 02 탄 미니 바게트백
    'mong_sac_baguette': NP('몽삭', '모니카 미니 바게트백 탄 AP15-2174-TN', '탄', 'regular',
                            158000, 40000, 75, 5, 84, 'https://www.musinsa.com/products/2209716'),
    # 03 크롭 울자켓
    'misso_double_short': NP('미쏘', '울블렌디드 더블 숏자켓_MIWJKGV02B', '블랙(모델코드 B)', 'regular',
                             99900, 69900, 30, 13, 98, 'https://www.musinsa.com/products/7391565'),
    # 03 트위드 H라인 미디스커트
    'sr_tweed_hline': NP('320쇼룸', 'Tweed H-Line Back Slit Skirt Black', '블랙', 'regular',
                         115000, 46000, 60, 0, 0, 'https://www.musinsa.com/products/4383886'),
    # 03 버건디 머플러
    'hallen_burgundy': NP('할렌', 'wool color muffler (M007_burgundy)', '버건디', 'regular',
                          105000, 39600, 62, 10, 92, 'https://www.musinsa.com/products/2936616'),
    # 04 챠콜 플리츠 미디스커트
    'someplace_pleats': NP('썸플레이스', '[구효민 PICK] 플리츠 레이어드 볼륨 실루엣 하이웨스트 포켓 버튼 베이직 미디 스커트 [챠콜]', '챠콜', 'regular',
                           56000, 44800, 20, 2, 90, 'https://www.musinsa.com/products/7491441'),
    # 04 체크 머플러
    'muscent_check': NP('무센트', '시그니처 체크 머플러 (37컬러)', '체크(37컬러)', 'regular',
                        59900, 30400, 49, 2058, 90, 'https://www.musinsa.com/products/4529877'),
    # 05 차콜 더블 하프코트
    'mswn_double_half': NP('무신사 스탠다드 우먼', '[오헤시오 컬래버] 캐시미어 블렌드 더블 하프 코트 [차콜 그레이]', '차콜 그레이', 'over',
                           229900, 160890, 30, 354, 98, 'https://www.musinsa.com/products/6853729'),
    # 05 롱 슬릿 데님 스커트
    'penfield_slit_denim': NP('펜필드', 'VINTAGE WASHED SLIT DENIM SKIRT INDIGO_FQ3WS11F', '인디고', 'regular',
                              149000, 52150, 65, 1, 100, 'https://www.musinsa.com/products/4404767'),
    # 05 캔버스 토트
    'thisisnever_canvas': NP('디스이즈네버댓', 'Washed Canvas Tote Bag Natural', '내추럴', 'regular',
                             129000, 51600, 60, 1, 100, 'https://www.musinsa.com/products/4403426'),
    # 06 그레이 체크 미니스커트
    'delicent_check_mini': NP('델리센트', '셰퍼드 체크 미니 스커트 [GRAY]', '그레이', 'regular',
                              67000, 26800, 60, 1, 100, 'https://www.musinsa.com/products/3584007'),
    # 07 워시드 배럴 데님
    'trilion_barrel': NP('트릴리온', '워시드 배럴 다트 데님 팬츠_4color', '4color(그레이 워시)', 'wide',
                         50000, 34900, 30, 14, 94, 'https://www.musinsa.com/products/7281460'),
    # 08 셀비지 생지 데님
    'ms_selvedge_denim': NP('무신사 스탠다드', '셀비지 스트레이트 데님 팬츠 [딥 인디고]', '딥 인디고', 'regular',
                            89900, 62890, 30, 274, 94, 'https://www.musinsa.com/products/3779117'),
    # 08 데저트 스웨이드 슬립온
    'bq_desert_slipon': NP('비에스큐티바이클래시', 'GO88 치켄 4CM 데저트 스웨이드 미니멀 슬립온', '데저트(탠)', 'regular',
                            99800, 69310, 31, 12, 96, 'https://www.musinsa.com/products/5298136'),
    # 09 빈티지 브라운 레더 자켓
    'ousa_vintage_leather': NP('오우사', '빈티지 핀턱 레더 자켓 - 브라운', '브라운', 'regular',
                               130000, 130000, 0, 6, 94, 'https://www.musinsa.com/products/7189091'),
    # 09 블랙 페니 로퍼
    'miami_penny_loafer': NP('마이애미프로젝트', '0891 코즈웨이 베이직 페니 로퍼 밴타블랙', '밴타블랙', 'regular',
                             100000, 90000, 10, 5858, 96, 'https://www.musinsa.com/products/1021359'),
    # 10 차콜그레이 울 슬랙스
    'ms_wool_slacks': NP('무신사 스탠다드', '[이도현 PICK] 울 블렌드 트래디셔널 원 턱 테이퍼드 슬랙스 [차콜 그레이]', '차콜 그레이', 'regular',
                         79900, 64990, 19, 128, 96, 'https://www.musinsa.com/products/5205803'),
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
    """기존 120룩의 검증 상품 재사용 — brand 정확 + model 부분 일치(+color 부분 일치)."""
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


# ══════════════════ Phase 6 · v6 10컷 — 여성 6 (스커트 6종) ══════════════════
add((
    'v6_f_01_daily', '20대 여 · 성수 블랙 미니스커트 데일리', '블랙 · 시어 타이즈 · 초콜릿', '20대', 'f',
    [['#171717', '블랙'], ['#5a3a28', '초콜릿'], ['#9a9a9a', '그레이 체크']],
    ['미니스커트', '글로시 패딩', '니하이부츠', '시어 타이즈'], '모델 기준 168cm · 49kg · 상의 S / 하의 26',
    '글로시 블랙 초크롭 푸퍼에 블랙 울 미니스커트·시어 타이즈·니하이부츠를 매치해 허리선은 높고 다리 라인은 길어 보입니다. 그레이 체크 머플러와 초콜릿 숄더백이 올블랙에 부드러운 포인트를 줍니다.',
    '미니스커트와 시어 타이즈는 기온에 따라 춥게 느껴질 수 있어 기모 타이즈·니하이부츠로 보온을 보강하고, 글로시 패딩은 스크래치·오염에 주의하세요.',
    '20대 여성. 성수 콘크리트 골목에서 블랙 글로시 크롭 푸퍼 안에 크림 크루넥 니트를 살짝 보이고, 블랙 울 미니스커트·시어 블랙 타이즈·블랙 니하이부츠·그레이 체크 머플러·초콜릿 숄더백으로 겨울 스트릿 무드를 완성했습니다.',
    {
        'outer': ('R', ('오드스튜디오', '글로시 푸퍼 숏패딩 - BLACK'), '이미지는 블랙 글로시 크롭 푸퍼 — 실제 상품은 오드스튜디오 글로시 푸퍼 숏패딩 - BLACK · ' + rv(465, 96, 33, 99000)),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '[플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리]'), '이미지의 크림 니트 밑단과 유사 — 실제 상품은 [플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리]'),
        'bottom': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 미니 스커트 [블랙]'), '이미지는 블랙 울 미니스커트 + 시어 블랙 타이즈 — 실제 상품은 우먼즈 베이식 미니 스커트 [블랙] · 시어 타이즈는 [힛탠다드] 우먼즈 타이즈 [블랙](15,900원) 별매'),
        'shoes': ('N', 'salt_longboot', '이미지는 블랙 레더 니하이부츠 — 실제 상품은 솔트앤초콜릿 스퀘어 토 베이직 롱부츠 412248004 (3cm/2color) · ' + rv(1339, 96, 35, 77350)),
        'accessory': ('R', ('오드스튜디오', '베이직 니트 체크 머플러 - 32COLOR'), '이미지는 그레이 체크 머플러 — 실제 상품은 오드스튜디오 베이직 니트 체크 머플러 - 32COLOR (체크 컬러 선택) · ' + rv(29700, 96, 27, 28500)),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 스트릿 무드 추가 옵션'),
        'bag': ('R', ('알리스', '슬롯 벨티드 스웨이드 호보 크로스백 [브라운]'), '이미지는 초콜릿 레더 숄더백 — 실제 상품은 알리스 슬롯 벨티드 스웨이드 호보 크로스백 [브라운] · ' + rv(765, 96, 30, 53900)),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 라레 50mL'), '이미지에 향수 미노출 — 데일리 우디 잔향 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P6_NOTES,
))

add((
    'v6_f_02_minimal', '20대 여 · 한남 스웨이드 미니스커트 미니멀', '초콜릿 스웨이드 · 차콜 · 탠', '20대', 'f',
    [['#4f3222', '초콜릿 스웨이드'], ['#34353a', '차콜'], ['#c69a6b', '탠']],
    ['미니스커트', '스웨이드 스커트', '하프코트', '앵클부츠'], '모델 기준 167cm · 48kg · 상의 S / 하의 26',
    '오버핏 차콜 울 하프코트가 몸을 감싸 따뜻하고, 초콜릿 스웨이드 미니스커트와 탠 앵클부츠가 비율을 살려 줍니다. 탠 숄더백으로 브라운 톤에 통일감을 주었습니다.',
    '오버핏 하프코트는 어깨가 넓어 보일 수 있어 이너는 슬림 터틀넥으로 맞추고, 스웨이드 스커트·앵클부츠는 눈·비에 젖지 않게 관리하세요.',
    '20대 여성. 한남동 오르막길에서 오버핏 차콜 울 하프코트 안에 블랙 터틀넥을 입고, 초콜릿 스웨이드 미니스커트·탠 스웨이드 앵클부츠·탠 미니 바게트백으로 차분한 미니멀 겨울 코디를 완성했습니다.',
    {
        'outer': ('R', ('로제프란츠', 'Belted Funnel-Neck Wool Half Coat [Charcoal]'), '이미지는 오버핏 차콜 하프코트 — 실제 상품은 로제프란츠 Belted Funnel-Neck Wool Half Coat [Charcoal] · ' + rv(6, 96, 25, 249000) + ' (벨트는 묶지 않고 연출)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '[프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'), '이미지의 블랙 터틀넥 이너 — 실제 상품은 [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ('N', 'mswn_suede_mini', '이미지와 같은 초콜릿 스웨이드 미니스커트 — 무신사 스탠다드 우먼 [한소희 PICK] 우먼즈 신세틱 스웨이드 미니 스커트 [브라운] · ' + rv(130, 98, 25, 29890)),
        'shoes': ('R', ('ANDBUTTERUM (앤버터럼)', '스웨이드 앵클부츠 폴드 버클 미들부츠_Beige, Brown'), '이미지는 탠 스웨이드 앵클부츠 — 실제 상품은 앤버터럼 스웨이드 앵클부츠 폴드 버클 미들부츠 (브라운)'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Dual Hoops Earings'), '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('N', 'mong_sac_baguette', '이미지는 탠 숄더백 — 실제 상품은 몽삭 모니카 미니 바게트백 탄 AP15-2174-TN · ' + rv(5, 84, 75, 40000)),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 카모 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P6_NOTES,
))

add((
    'v6_f_03_business', '30대 여 · 서촌 트위드 H라인 미디스커트 비즈니스', '차콜 트위드 · 버건디 · 블랙', '30대', 'f',
    [['#45454a', '차콜 트위드'], ['#5a1d29', '버건디'], ['#111111', '블랙']],
    ['H라인', '트위드 스커트', '미디스커트', '크롭 자켓', '버건디 머플러'], '모델 기준 168cm · 50kg · 상의 S / 하의 27',
    '숏 크롭 블랙 울자켓과 차콜 트위드 H라인 미디스커트가 허리선을 높여 단정한 라인을 만들고, 버건디 머플러가 어두운 톤에 고급스러운 포인트를 더합니다.',
    'H라인 미디스커트는 무릎 아래로 내려와 걸음이 답답할 수 있어 뒷트임이 있는 제품을 고르고, 크롭 자켓은 팔을 들면 짧아 보일 수 있습니다.',
    '30대 여성. 서촌 돌담길에서 블랙 크롭 울자켓 안에 블랙 터틀넥을 입고, 차콜 트위드 H라인 미디스커트·시어 타이즈·블랙 로퍼·버건디 머플러·블랙 숄더백으로 격식 있는 겨울 오피스 룩을 완성했습니다.',
    {
        'outer': ('N', 'misso_double_short', '이미지는 블랙 크롭 울자켓 — 실제 상품은 미쏘 울블렌디드 더블 숏자켓_MIWJKGV02B · ' + rv(13, 98, 30, 69900) + ' (컬러 코드 B · 옵션 확인 권장)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '[프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'), '이미지는 블랙 터틀넥 — 실제 상품은 [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ('N', 'sr_tweed_hline', '이미지는 차콜 트위드 H라인 미디스커트 — 실제 상품은 320쇼룸 Tweed H-Line Back Slit Skirt Black (총장 81cm 무릎 아래 미디 · H라인·뒷트임 · 폴리에스터 100%)'),
        'shoes': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 셔링 페니 로퍼 [블랙]'), '이미지는 블랙 레더 로퍼 — 실제 상품은 우먼즈 셔링 페니 로퍼 [블랙]'),
        'accessory': ('N', 'hallen_burgundy', '이미지는 버건디 니트 머플러 — 실제 상품은 할렌 wool color muffler (M007_burgundy) · ' + rv(10, 92, 62, 39600)),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('STAND OIL (스탠드오일)', 'Square Low Bag 스퀘어 로우백 / 블랙'), '이미지는 블랙 숄더백 — 실제 상품은 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 보타리 50mL'), '이미지에 향수 미노출 — 출근용 잔향 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P6_NOTES,
))

add((
    'v6_f_04_classic', '20대 여 · 을지로 플리츠 A라인 미디스커트 클래식', '다크그레이 플리츠 · 크림 체크 · 블랙', '20대', 'f',
    [['#4b4c51', '다크그레이'], ['#e9e1cf', '크림 체크'], ['#111111', '블랙']],
    ['A라인', '플리츠', '미디스커트', '크롭 자켓', '체크 머플러'], '모델 기준 169cm · 50kg · 상의 S / 하의 26',
    '다크그레이 A라인 플리츠 미디스커트가 걸을 때 자연스럽게 퍼져 우아한 실루엣을 만들고, 크롭 울자켓이 허리선을 올려 비율을 살립니다. 크림 체크 머플러가 클래식한 포인트입니다.',
    '플리츠 미디스커트는 바람에 날리기 쉬워 안감이 있는 제품을 고르고, 밝은 크림 체크 머플러는 오염에 주의하세요.',
    '20대 여성. 을지로 횡단보도에서 다크그레이 크롭 울자켓 안에 아이보리 터틀넥을 입고, 다크그레이 A라인 플리츠 미디스커트·블랙 앵클부츠·크림 체크 롱 머플러·블랙 레더 토트백으로 클래식한 겨울 출근 룩을 완성했습니다.',
    {
        'outer': ('R', ('미쏘', '울블렌디드 반더블 스탠카라 숏코트_MIWJHGV32B'), '이미지는 다크그레이 크롭 울자켓 — 실제 상품은 미쏘 울블렌디드 반더블 스탠카라 숏코트_MIWJHGV32B [그레이(차콜 계열)] · ' + rv(126, 96, 38, 79900)),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 캐시미어 100 터틀 넥 니트 [아이보리]'), '이미지의 아이보리 터틀넥 밑단 — 실제 상품은 우먼즈 캐시미어 100 터틀 넥 니트 [아이보리]'),
        'bottom': ('N', 'someplace_pleats', '이미지는 다크그레이 A라인 플리츠 미디스커트 — 실제 상품은 썸플레이스 플리츠 레이어드 볼륨 실루엣 하이웨스트 포켓 버튼 베이직 미디 스커트 [챠콜] · ' + rv(2, 90, 20, 44800)),
        'shoes': ('R', ('CHARLES & KEITH (찰스앤키스)', '인조 스웨이드 포인티드 힐 앵클 부츠 CK1-90920184'), '이미지는 블랙 앵클부츠 — 실제 상품은 찰스앤키스 인조 스웨이드 포인티드 힐 앵클 부츠 (블랙)'),
        'accessory': ('N', 'muscent_check', '이미지는 크림 체크 롱 머플러 — 실제 상품은 무센트 시그니처 체크 머플러 (37컬러) · ' + rv(2058, 90, 49, 30400)),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('OSOI (오소이)', 'TOTE BROCLE [STONE BLACK]'), '이미지는 블랙 레더 토트백 — 실제 상품은 오소이 TOTE BROCLE [STONE BLACK]'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 이브닝글로우 50mL'), '이미지에 향수 미노출 — 저녁 외출용 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P6_NOTES,
))

add((
    'v6_f_05_daily', '30대 여 · 연남동 슬릿 데님 스커트 데일리', '딥 인디고 · 차콜 · 캔버스', '30대', 'f',
    [['#2c3a52', '딥 인디고'], ['#3b3d41', '차콜'], ['#e7dcc5', '캔버스']],
    ['슬릿', '데님 스커트', '롱 스커트', '더블 하프 코트', '캔버스 토트'], '모델 기준 167cm · 50kg · 상의 S / 하의 27',
    '차콜 캐시미어 블렌드 더블 하프코트가 단정하면서도 여유 있는 실루엣을 만들고, 롱 슬릿 데님 스커트가 무거워 보이지 않게 다리 라인을 살려 줍니다. 캔버스 토트가 카페·산책에 잘 어울립니다.',
    '롱 데님 스커트는 기장이 길어 계단·의자에서 슬릿이 벌어질 수 있고, 캔버스 토트는 비·오염에 약하니 주의하세요.',
    '30대 여성. 연남동 카페 테라스에서 차콜 더블 하프코트 안에 아이보리 크루넥 니트를 입고, 딥 인디고 롱 슬릿 데님 스커트·블랙 앵클부츠·캔버스 토트백으로 편안한 겨울 데일리 룩을 완성했습니다.',
    {
        'outer': ('N', 'mswn_double_half', '이미지는 차콜 더블 하프코트 — 실제 상품은 무신사 스탠다드 우먼 [오헤시오 컬래버] 캐시미어 블렌드 더블 하프 코트 [차콜 그레이] · ' + rv(354, 98, 30, 160890)),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '[플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리]'), '이미지의 아이보리 니트 소매 — 실제 상품은 [플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리]'),
        'bottom': ('N', 'penfield_slit_denim', '이미지는 딥 인디고 롱 슬릿 데님 스커트 — 실제 상품은 펜필드 VINTAGE WASHED SLIT DENIM SKIRT INDIGO_FQ3WS11F · ' + rv(1, 100, 65, 52150)),
        'shoes': ('R', ('MUSINSA STANDARD', '라운드 스퀘어 앵클 부츠 [블랙]'), '이미지는 블랙 앵클부츠 — 실제 상품은 무신사 스탠다드 라운드 스퀘어 앵클 부츠 [블랙]'),
        'accessory': ('R', ('ROSEFIELD (로즈필드)', 'Dual Hoops Earings'), '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('N', 'thisisnever_canvas', '이미지는 캔버스 토트백 — 실제 상품은 디스이즈네버댓 Washed Canvas Tote Bag Natural · ' + rv(1, 100, 60, 51600)),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 카모 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P6_NOTES,
))

add((
    'v6_f_06_gf', '20대 여 · 종로 체크 미니스커트 여친룩', '그레이 체크 · 크림 · 블랙', '20대', 'f',
    [['#8e8d8c', '그레이 체크'], ['#f1ead9', '크림'], ['#1a1a1a', '블랙']],
    ['미니스커트', '체크 스커트', '롱 머플러', '비니', '여친룩'], '모델 기준 166cm · 48kg · 상의 S / 하의 25',
    '크림 가디건에 그레이 체크 미니스커트·시어 타이즈를 매치해 귀엽고 단정한 겨울 여친룩을 만들었습니다. 롱 머플러와 블랙 비니가 목·머리를 따뜻하게 감싸 줍니다.',
    '흰 크림 가디건은 때가 타기 쉬워 관리가 필요하고, 미니스커트는 시어 타이즈 대신 기모 타이즈로 보온을 보강하세요.',
    '20대 여성. 종로 지하철 출구 계단에서 크림 램스울 가디건 안에 아이보리 니트를 입고, 그레이 체크 미니스커트·시어 타이즈·블랙 앵클부츠·그레이 롱 머플러·블랙 비니·블랙 숄더백으로 사랑스러운 겨울 여친룩을 완성했습니다.',
    {
        'outer': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 램스울 가디건 [오트밀]'), '이미지는 크림 캐시미어 가디건 — 실제 상품은 우먼즈 램스울 가디건 [오트밀] (후기 16개, 45% 27,390원)'),
        'top': ('R', ('MUSINSA STANDARD WOMAN', '[플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리]'), '이미지의 크림 이너 — 실제 상품은 [플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리]'),
        'bottom': ('N', 'delicent_check_mini', '이미지는 그레이 체크 울 미니스커트 + 시어 블랙 타이즈 — 실제 상품은 델리센트 셰퍼드 체크 미니 스커트 [GRAY] · ' + rv(1, 100, 60, 26800) + ' · 타이즈는 [힛탠다드] 우먼즈 타이즈 [블랙](15,900원) 별매'),
        'shoes': ('R', ('MUSINSA STANDARD', '라운드 스퀘어 앵클 부츠 [블랙]'), '이미지는 블랙 앵클부츠 — 실제 상품은 무신사 스탠다드 라운드 스퀘어 앵클 부츠 [블랙]'),
        'accessory': ('R', ('수아레', '캐시미어 100 데일리 머플러 - 6 COLOR'), '이미지는 그레이 롱 머플러 + 블랙 비니 — 악세서리 슬롯은 수아레 캐시미어 100 데일리 머플러 [라이트 그레이] · 비니는 무신사 스탠다드 스포츠 웜 골지 비니 (3color, 22,900원) 별매'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('STAND OIL (스탠드오일)', 'Square Low Bag 스퀘어 로우백 / 블랙'), '이미지는 블랙 숄더백 — 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙'),
        'perfume': ('R', ('TAMBURINS (탬버린즈)', '퍼퓸 선샤인 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD WOMAN', '우먼즈 베이식 이탈리안 레더 벨트_23mm'), '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P6_NOTES,
))

# ══════════════════ Phase 6 · v6 10컷 — 남성 4 ══════════════════
add((
    'v6_m_07_minimal', '20대 남 · 망원 차콜 울 하프코트 미니멀', '차콜 · 워시드 그레이 · 블랙', '20대', 'm',
    [['#34363b', '차콜'], ['#75777b', '워시드 그레이'], ['#111111', '블랙']],
    ['하프코트', '배럴 데님', '캐시미어 머플러', '더비'], '모델 기준 182cm · 71kg · 상의 L / 하의 31',
    '오버핏 차콜 울 하프코트가 어깨를 편안하게 감싸고, 워시드 그레이 배럴 데님과 블랙 더비 슈즈로 깔끔한 미니멀 실루엣을 만듭니다. 라이트 그레이 캐시미어 머플러가 포인트입니다.',
    '오버핏 하프코트는 안에 두꺼운 니트를 입으면 더 커 보일 수 있어 슬림한 터틀넥을 추천하고, 배럴 데님은 허벅지 여유를 확인하세요.',
    '20대 남성. 망원동 벽돌 골목에서 오버핏 차콜 캐시미어 발마칸 하프코트 안에 다크그레이 터틀넥을 입고, 워시드 그레이 배럴 다트 데님·블랙 더비 슈즈·라이트 그레이 캐시미어 머플러·블랙 숄더백으로 차분한 미니멀 겨울 코디를 완성했습니다.',
    {
        'outer': ('R', ('마인드브릿지', '[ON]캐시미어 발마칸 오버핏 하프 코트 - 2color'), '이미지는 오버핏 차콜 울 하프코트 — 실제 상품은 마인드브릿지 [ON]캐시미어 발마칸 오버핏 하프 코트 - 2color · ' + rv(165, 96, 31, 179000)),
        'top': ('R', ('MUSINSA STANDARD', '[프리미엄] 캐시미어 100 터틀 넥 니트 [다크 그레이]'), '이미지는 차콜 터틀넥 — 실제 상품은 [프리미엄] 캐시미어 100 터틀 넥 니트 [다크 그레이]'),
        'bottom': ('N', 'trilion_barrel', '이미지는 워시드 그레이 배럴 데님 — 실제 상품은 트릴리온 워시드 배럴 다트 데님 팬츠_4color · ' + rv(14, 94, 30, 34900)),
        'shoes': ('R', ('MUSINSA STANDARD', '플레인 더비 슈즈 [블랙]'), '이미지는 블랙 더비 — 무신사 스탠다드 플레인 더비 슈즈 [블랙]'),
        'accessory': ('R', ('수아레', '캐시미어 100 데일리 머플러 - 6 COLOR'), '이미지는 그레이 캐시미어 머플러 — 실제 상품은 수아레 캐시미어 100 데일리 머플러 - 6 COLOR [라이트 그레이] · ' + rv(222, 94, 16, 59900)),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('STAND OIL (스탠드오일)', 'Square Low Bag 스퀘어 로우백 / 블랙'), '이미지는 블랙 숄더백 — 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙'),
        'perfume': ('R', ('LE LABO (르 라보)', '어나더 13 오 드 퍼퓸 50mL'), '이미지에 향수 미노출 — 겨울 스트릿 잔향 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD', '베이식 이탈리안 레더 벨트_30mm', '블랙'), '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P6_NOTES,
))

add((
    'v6_m_08_daily', '30대 남 · 서울숲 시어링 자켓 데일리', '초콜릿 스웨이드 · 생지 데님 · 탠', '30대', 'm',
    [['#5b3a25', '초콜릿 스웨이드'], ['#2b3a56', '생지 데님'], ['#c8a277', '탠']],
    ['시어링 자켓', '생지 데님', '슬립온', '비니'], '모델 기준 180cm · 72kg · 상의 L / 하의 32',
    '초콜릿 스웨이드 시어링 자켓이 목까지 따뜻하게 감싸고, 셀비지 생지 데님·탠 스웨이드 슬립온으로 캐주얼하면서도 정돈된 인상을 줍니다. 블랙 비니가 겨울 산책에 잘 어울립니다.',
    '스웨이드·시어링 소재는 눈·비에 젖으면 손상될 수 있어 방수 스프레이를 챙기고, 생지 데님은 첫 물빠짐에 주의하세요.',
    '30대 남성. 서울숲 산책로에서 초콜릿 스웨이드 시어링 자켓 안에 크림 케이블 니트를 입고, 딥 인디고 셀비지 생지 데님·탠 스웨이드 슬립온·블랙 골지 비니·블랙 크로스백으로 편안한 겨울 데일리 룩을 완성했습니다.',
    {
        'outer': ('R', ('배드블러드', '바이퍼21 시어링 무스탕 봄버 자켓 - 워시드브라운'), '이미지는 크림 시어링 카라 초콜릿 스웨이드 자켓 — 실제 상품은 배드블러드 바이퍼21 시어링 무스탕 봄버 자켓 - 워시드브라운 · ' + rv(8, 92, 20, 236800)),
        'top': ('R', ('MUSINSA STANDARD', '케이블 크루 넥 니트 [크림]'), '이미지의 크림 니트 — 무신사 스탠다드 케이블 크루 넥 니트 [크림]'),
        'bottom': ('N', 'ms_selvedge_denim', '이미지는 생지 데님 — 실제 상품은 무신사 스탠다드 셀비지 스트레이트 데님 팬츠 [딥 인디고] · ' + rv(274, 94, 30, 62890)),
        'shoes': ('N', 'bq_desert_slipon', '이미지는 탠 스웨이드 슬립온 — 실제 상품은 비에스큐티바이클래시 GO88 치켄 4CM 데저트 스웨이드 미니멀 슬립온 · ' + rv(12, 96, 31, 69310)),
        'accessory': ('R', ('무신사 스탠다드 스포츠', '웜 골지 비니 (3color)'), '이미지와 같은 블랙 골지 비니 — 무신사 스탠다드 스포츠 웜 골지 비니 (3color) · ' + rv(11, 100, 0, 22900)),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'ASTER black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('OSOI (오소이)', 'TONI MINI [BLACK]'), '이미지는 블랙 크로스백 — 실제 상품은 오소이 TONI MINI [BLACK]'),
        'perfume': ('R', ('LE LABO (르 라보)', '상탈 33 오 드 퍼퓸 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD', '베이식 이탈리안 레더 벨트_30mm', '블랙'), '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P6_NOTES,
))

add((
    'v6_m_09_bf', '20대 남 · 이태원 레더 자켓 남친룩', '브라운 레더 · 그레이 후드 · 워시드 블랙', '20대', 'm',
    [['#6c3b22', '브라운 레더'], ['#8d8f93', '그레이 후드'], ['#232427', '워시드 블랙']],
    ['레더 자켓', '후드', '워시드 데님', '로퍼', '남친룩'], '모델 기준 181cm · 70kg · 상의 L / 하의 31',
    '빈티지 브라운 레더 자켓 안에 그레이 후드를 레이어드해 거칠면서도 부드러운 남친룩을 만들었습니다. 워시드 블랙 데님·블랙 페니 로퍼가 다리를 길어 보이게 정리해 줍니다.',
    '레더 자켓은 얇은 이너와 레이어드해야 어깨가 답답하지 않고, 빈티지 워싱 데님은 물빠짐·이염에 주의하세요.',
    '20대 남성. 이태원 골목 블루아워에 빈티지 브라운 레더 자켓 안에 그레이 오버사이즈 후드를 입고, 워시드 블랙 와이드 데님·블랙 페니 로퍼·차콜 니트 머플러로 빈티지한 겨울 남친룩을 완성했습니다.',
    {
        'outer': ('N', 'ousa_vintage_leather', '이미지와 같은 빈티지 브라운 레더 자켓 — 오우사 빈티지 핀턱 레더 자켓 - 브라운 · ' + rv(6, 94, 0, 130000)),
        'top': ('R', ('MUSINSA STANDARD', '헤비웨이트 오버사이즈 후디드 스웨트셔츠 [멜란지 라이트 그레이]'), '이미지는 그레이 후드 — 실제 상품은 헤비웨이트 오버사이즈 후디드 스웨트셔츠 [멜란지 라이트 그레이]'),
        'bottom': ('R', ('세터', '브루클린 뉴트로 와이드 워시드 데님 팬츠 뉴트로 블랙'), '이미지는 워시드 블랙 데님 — 실제 상품은 세터 브루클린 뉴트로 와이드 워시드 데님 팬츠 뉴트로 블랙 · ' + rv(1217, 98, 69, 49000)),
        'shoes': ('N', 'miami_penny_loafer', '이미지는 블랙 페니 로퍼 — 실제 상품은 마이애미프로젝트 0891 코즈웨이 베이직 페니 로퍼 밴타블랙 · ' + rv(5858, 96, 10, 90000)),
        'accessory': ('R', ('수아레', '캐시미어 100 데일리 머플러 - 6 COLOR'), '이미지는 차콜 니트 머플러 — 실제 상품은 수아레 캐시미어 100 데일리 머플러 - 6 COLOR [라이트 그레이]'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('STAND OIL (스탠드오일)', 'Oblong bag 오블롱백 / 블랙'), '이미지에 가방 미노출 — 스탠드오일 Oblong bag 오블롱백 / 블랙 추가 옵션'),
        'perfume': ('R', ('LE LABO (르 라보)', '상탈 33 오 드 퍼퓸 50mL'), '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD', '베이식 이탈리안 레더 벨트_30mm', '블랙'), '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P6_NOTES,
))

add((
    'v6_m_10_business', '40대 남 · 여의도 카멜 하프코트 비즈니스', '카멜 · 블랙 터틀넥 · 다크 브라운', '40대+', 'm',
    [['#b08a5e', '카멜'], ['#161616', '블랙'], ['#4a3628', '다크 브라운']],
    ['하프코트', '터틀넥', '울 슬랙스', '숄더백'], '모델 기준 178cm · 74kg · 상의 L / 하의 32',
    '카멜 오버핏 울 하프코트가 차분한 인상을 주고, 블랙 터틀넥·차콜 울 슬랙스로 단정하게 정리됩니다. 다크 브라운 숄더백이 가을·겨울 출근과 산책 모두에 어울립니다.',
    '카멜 코트는 때가 타기 쉬워 드라이클리닝으로 관리하고, 오버핏 하프코트는 팔 길이·기장을 반드시 실측으로 확인하세요.',
    '40대 남성. 여의도 한강공원 산책로에서 카멜 오버핏 울 하프코트 안에 블랙 터틀넥을 입고, 차콜 그레이 울 테이퍼드 슬랙스·블랙 더비 슈즈·다크 브라운 숄더백·가죽시계로 차분한 겨울 비즈니스 룩을 완성했습니다.',
    {
        'outer': ('R', ('210에디트', '남성 발마칸 롱코트_ZD4CT010_CAM'), '이미지는 카멜 오버핏 울 하프코트 — 실제 상품은 210에디트 남성 발마칸 롱코트_ZD4CT010_CAM [카멜] · ' + rv(21, 100, 58, 169000)),
        'top': ('R', ('MUSINSA STANDARD', '캐시미어 블렌드 터틀 넥 니트 [블랙]'), '이미지는 블랙 터틀넥 — 캐시미어 블렌드 터틀 넥 니트 [블랙]'),
        'bottom': ('N', 'ms_wool_slacks', '이미지는 차콜 그레이 울 슬랙스 — 실제 상품은 무신사 스탠다드 [이도현 PICK] 울 블렌드 트래디셔널 원 턱 테이퍼드 슬랙스 [차콜 그레이] · ' + rv(128, 96, 19, 64990)),
        'shoes': ('R', ('MUSINSA STANDARD', '플레인 더비 슈즈 [블랙]'), '이미지는 블랙 레더 더비 — 무신사 스탠다드 플레인 더비 슈즈 [블랙]'),
        'accessory': ('R', ('TISSOT (티쏘)', '르로끌 파워매틱 80 남성 가죽시계 T006.407.16.033.00'), '이미지에 시계 미노출 — 40대 비즈니스용 가죽시계 추가 옵션'),
        'sunglasses': ('R', ('BLUE ELEPHANT (블루엘리펀트)', 'CLAUDE black'), '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', ('STAND OIL (스탠드오일)', 'Oblong bag 오블롱백 / 마론'), '이미지는 다크 브라운 숄더백 — 실제 상품은 스탠드오일 Oblong bag 오블롱백 / 마론'),
        'perfume': ('R', ('AESOP (이솝)', '마라케시 인텐스 오 드 퍼퓸 50mL'), '이미지에 향수 미노출 — 우디 잔향 추가 옵션'),
        'belt': ('R', ('MUSINSA STANDARD', '베이식 이탈리안 레더 벨트_30mm', '블랙'), '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P6_NOTES,
))

# ── 정렬: 신규 v6 10컷을 맨 앞(0~9번)에, 기존 120룩은 원래 순서 그대로 뒤에 ──
V6_ORDER = [
    'v6_f_01_daily', 'v6_f_02_minimal', 'v6_f_03_business', 'v6_f_04_classic', 'v6_f_05_daily', 'v6_f_06_gf',
    'v6_m_07_minimal', 'v6_m_08_daily', 'v6_m_09_bf', 'v6_m_10_business',
]
assert len(V6_ORDER) == 10
assert set(V6_ORDER) == set(looks) - set(BASE_ORDER)
order = V6_ORDER + BASE_ORDER
assert len(order) == 130

# 기존 120룩은 한 글자도 바뀌지 않았는지 확인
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

assert cell[('f', 'daily')] == 14 and cell[('f', 'minimal')] == 14 and cell[('f', 'business')] == 13 and cell[('f', 'classic')] == 13 and cell[('f', 'gf')] == 14, dict(cell)
assert cell[('m', 'daily')] == 13 and cell[('m', 'minimal')] == 13 and cell[('m', 'business')] == 12 and cell[('m', 'classic')] == 11 and cell[('m', 'bf')] == 13, dict(cell)
assert sum(1 for l in d['looks'] if l['gender'] == 'f') == 68
assert sum(1 for l in d['looks'] if l['gender'] == 'm') == 62
assert dict(age) == {('f', '키즈'): 10, ('f', '10대'): 10, ('f', '20대'): 18, ('f', '30대'): 16, ('f', '40대+'): 14,
                     ('m', '키즈'): 10, ('m', '10대'): 10, ('m', '20대'): 15, ('m', '30대'): 14, ('m', '40대+'): 13}, dict(age)
for l in d['looks']:
    if ('gf' in concepts_of(l) or 'bf' in concepts_of(l)):
        assert l['age_group'] in ('20대', '30대', '40대+'), l['id']
for lid in V6_ORDER:
    l = looks[lid]
    assert l['age_group'] in ('20대', '30대', '40대+')
    assert l['item_count'] == 9 and all(l['items'][k] for k in CORE + OPT5), lid
    assert l['image'] == '/assets/lookbook/%s.jpg' % lid

# 스커트 검색 키워드(미니스커트·H라인·A라인·플리츠·슬릿)가 신규 룩 title/tags 에 있는지 확인
def hay(l):
    return (l['title'] + ' ' + ' '.join(l['tags'])).lower()
for kw in ('미니스커트', 'h라인', 'a라인', '플리츠', '슬릿'):
    hits = [l['id'] for l in d['looks'] if kw in hay(l)]
    assert any(h.startswith('v6_') for h in hits), (kw, hits)
    print('keyword', kw, '->', hits)

# ── meta 갱신 (기존 phase2~5 기록은 그대로 두고 phase6 추가) ──
items = [v for l in d['looks'] for v in l['items'].values() if v]
m = d['meta']
m['version'] = 'v4.8-phase6'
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
m['lookbook_style'] = ('v4.1 editorial studio 100 cuts (키즈 20 + Phase2 12 + Phase3 20 + Phase4 52) '
                       '+ Phase 5 2026 F/W trend 20 cuts (성수·한남 스트릿/카페 35mm 필름 감도 · 2026-12-26) '
                       '+ Phase 6 v6 10 cuts (성수·한남·서촌·을지로·연남·종로·망원·서울숲·이태원·여의도 · 2026-12-27) = 130 cuts')
m['phase6'] = {
    'new_looks': V6_ORDER,
    'new_looks_count': 10,
    'added_at': '2026-12-27',
    'mode': 'append (기존 120룩 보존 · 신규 v6 10컷을 카탈로그 맨 앞 0~9번에 배치)',
    'women_looks': sum(1 for l in d['looks'] if l['gender'] == 'f'),
    'men_looks': sum(1 for l in d['looks'] if l['gender'] == 'm'),
    'concept_matrix': {
        'f': {c: sum(1 for l in d['looks'] if l['gender'] == 'f' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'gf')},
        'm': {c: sum(1 for l in d['looks'] if l['gender'] == 'm' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'bf')},
    },
    'age_matrix': {g: {a: sum(1 for l in d['looks'] if l['gender'] == g and l['age_group'] == a) for a in ('키즈', '10대', '20대', '30대', '40대+')} for g in ('f', 'm')},
    'new_looks_breakdown': {
        'women': {'daily': 2, 'minimal': 1, 'business': 1, 'classic': 1, 'gf': 1},
        'men': {'daily': 1, 'minimal': 1, 'business': 1, 'bf': 1},
    },
    'skirt_keywords': ['미니스커트', 'H라인', 'A라인', '플리츠', '슬릿'],
    'source_images': 'downloads/lookbook_src/v6_raw/01.jpg~10.jpg · contact sheet downloads/yozmlook_v6_10_sheet_1227.png',
    'image_spec': '800×1000 progressive JPEG · EXIF 0 · ≤190KB · AI 실사(자연광 로케이션)',
    'new_products_count': len(NEW_PRODUCTS),
    'new_products_note': '신규 18종은 2026-12-27 무신사 검색 SSR에서 상품명·정가·판매가·후기 수를 확인해 추가(curl 403 봇차단 → link_verified false, link_note 근거 기재). 가짜 URL·가짜 후기 0건. 이미지와 실제 상품의 색·실루엣 차이는 각 상품 note에 정직 기재.',
    'freeze_note': '기존 120룩(이미지·제목·상품·엔트리)은 데이터 변경 0건 — 순서만 신규 10룩 뒤로 이동.',
}

json.dump(d, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('looks', len(d['looks']), 'women', m['phase6']['women_looks'], 'men', m['phase6']['men_looks'])
print('items', m['stats'])
print('concept cell', dict(cell))
print('age', dict(age))
