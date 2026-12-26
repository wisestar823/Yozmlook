#!/usr/bin/env python3
"""요즘룩 Phase 5 카탈로그 빌더 (v4.6 · 120룩 · 2026-12-26)
- 기존 100룩(이미지·제목·상품·엔트리)은 그대로 보존하고, 그 앞에 2026 F/W 트렌드 20룩을 새로 추가한다.
  · 여성 12 (샘플 2 + 신규 10) : daily 2 · minimal 3 · business 2 · classic 2 · gf 3
  · 남성 8  (샘플 2 + 신규 6)  : daily 2 · minimal 2 · business 1 · classic 1 · bf 2
  · 전체 120룩 (여 62 · 남 58) — 신규 룩 id 는 모두 `t26_` prefix (기존 id 와 겹치지 않음)
- 신규 20룩 이미지: downloads/lookbook_p5/final → assets/lookbook/t26_*.jpg
  (승인 샘플 4컷: downloads/lookbook_trend_sample/final/trend_*.jpg 재사용)
- 상품: 기존 검증 풀(184종) 재사용 + 2026 대표 상품 31종은 2026-12-26 무신사 검색 SSR에서
  상품명·정가·판매가·후기 수를 실제 확인해 추가(`link_verified: false`, curl 403 봇차단, link_note에 근거 기재).
  가짜 URL·가짜 후기 0건.
"""
import json, copy, collections, re

SRC = 'assets/catalog_v3.json'
DST = 'assets/catalog_v3.json'

d = json.load(open(SRC, encoding='utf-8'))
looks = {l['id']: l for l in d['looks']}
assert len(looks) == 100, len(looks)
assert not any(k.startswith('t26_') for k in looks)
BASE_ORDER = [l['id'] for l in d['looks']]

OPT5 = ['accessory', 'sunglasses', 'bag', 'perfume', 'belt']
CORE = ['outer', 'top', 'bottom', 'shoes']

MUSINSA_NOTE = 'curl 403 (Cloudflare 봇차단) — 무신사 검색 SSR(2026-12-26)에서 상품명·정가·판매가·후기수 일치 확인'
P5_NOTES = 'Phase 5 (2026 F/W 트렌드) 룩 — 예상가는 2026-12-26 무신사 검색 기준 정가, 링크는 검증 결과를 함께 표기. 후기는 원사이트 상품 페이지 후기 탭에서 확인.'


def score(rs):
    return '%.1f' % (rs / 20.0)


def rv(rc, rs, rate, price):
    s = '후기 {:,}개·평점 {}'.format(rc, score(rs))
    if rate:
        s += ', {}% {:,}원'.format(rate, price)
    else:
        s += ', {:,}원'.format(price)
    return s


# ── 2026 대표 신규 상품 (무신사 검색 SSR 확인, 2026-12-26) ──────────────────
def NP(brand, model, color, fit, normal, price, rate, rc, rs, url, sq=None):
    return {
        'brand': brand, 'model_name': model, 'color': color, 'fit': fit,
        'est_price_krw': normal, 'product_url': url,
        'exact_search_query': sq or (brand + ' ' + model).replace('[', '').replace(']', ''),
        'review_text': rv(rc, rs, rate, price),
    }


NEW_PRODUCTS = {
    # women outer
    'mp_wine_puffer': NP('미니멀프로젝트', '미니멀 글로시 크롭 푸퍼 숏패딩 MPJ109 [WINE]', '와인(버건디)', 'regular',
                         199000, 138000, 31, 3, 100, 'https://www.musinsa.com/products/4498990'),
    'mswn_shearling': NP('무신사 스탠다드 우먼', '[한소희 PICK] 우먼즈 리버서블 신세틱 스웨이드 시어링 하프 코트 [라이트 브라운]', '라이트 브라운', 'over',
                         199900, 165890, 17, 77, 98, 'https://www.musinsa.com/products/7096824'),
    'odd_khaki': NP('오드스튜디오', '글로시 푸퍼 숏패딩 - KHAKI', '카키(올리브)', 'regular',
                    148000, 99000, 33, 46, 96, 'https://www.musinsa.com/products/3542761'),
    'odd_black': NP('오드스튜디오', '글로시 푸퍼 숏패딩 - BLACK', '블랙', 'regular',
                    148000, 99000, 33, 465, 96, 'https://www.musinsa.com/products/3542762'),
    'misso_short': NP('미쏘', '울블렌디드 반더블 스탠카라 숏코트_MIWJHGV32B', '그레이(차콜 계열)', 'regular',
                      129000, 79900, 38, 126, 96, 'https://www.musinsa.com/products/7391476'),
    'mireco_tulip': NP('미레코', 'TULIP DOUBLE HALF WOOL COAT BROWN', '브라운', 'over',
                       198000, 168300, 15, 15, 98, 'https://www.musinsa.com/products/7310999'),
    'rhode_belted': NP('로제프란츠', 'Belted Funnel-Neck Wool Half Coat [Charcoal]', '차콜', 'regular',
                       332000, 249000, 25, 6, 96, 'https://www.musinsa.com/products/7443400'),
    'mbw_nonquilt': NP('마인드브릿지 우먼', '[ON][W]두굿_논퀼팅 벨티드 하프 하이넥 덕다운 점퍼 - 2color', '크림(2color)', 'regular',
                       299000, 219000, 27, 6, 90, 'https://www.musinsa.com/products/7352858'),
    'dickies_shearling': NP('디키즈', '시어링 페인터 재킷 Burgundy', '버건디', 'regular',
                            179000, 170050, 5, 36, 100, 'https://www.musinsa.com/products/6967981'),
    'maremonte_coat': NP('마레몬떼', '벨티드 하프코트_M24OMCT16S0', '와인(컬러 옵션 확인 필요)', 'regular',
                         570000, 102000, 82, 0, 0, 'https://www.musinsa.com/products/7475095'),
    # men outer
    'badblood_bomber': NP('배드블러드', '바이퍼21 시어링 무스탕 봄버 자켓 - 워시드브라운', '워시드 브라운', 'over',
                          296000, 236800, 20, 8, 92, 'https://www.musinsa.com/products/5662223'),
    'misseki_hoodie_coat': NP('미세키서울', 'Hoodie double button coat CHARCOAL', '차콜', 'over',
                              278000, 236300, 15, 551, 94, 'https://www.musinsa.com/products/5515190'),
    'mood_glossy': NP('무드인사이드', '미니멀 경량 후디드 패딩 자켓 _Glossy Black', 'Glossy Black', 'regular',
                      99900, 49900, 50, 63, 94, 'https://www.musinsa.com/products/5658711'),
    'trilion_suede': NP('트릴리온', '투 포켓 버튼 스웨이드 봄버 자켓_브라운', '브라운', 'regular',
                        90000, 53990, 40, 7, 94, 'https://www.musinsa.com/products/5276059'),
    'havehead_navy': NP('해브해드', '시티 울 하프 코트 (네이비)', '네이비', 'over',
                        264000, 211200, 20, 15, 90, 'https://www.musinsa.com/products/5618647'),
    'mb_balmacaan': NP('마인드브릿지', '[ON]캐시미어 발마칸 오버핏 하프 코트 - 2color', '차콜(2color)', 'over',
                       259000, 179000, 31, 165, 96, 'https://www.musinsa.com/products/4482786'),
    'edit_camel': NP('210에디트', '남성 발마칸 롱코트_ZD4CT010_CAM', '카멜', 'regular',
                     399000, 169000, 58, 21, 100, 'https://www.musinsa.com/products/3651739'),
    # bottoms
    'setter_denim': NP('세터', '브루클린 뉴트로 와이드 워시드 데님 팬츠 뉴트로 블랙', '뉴트로 블랙', 'wide',
                       159000, 49000, 69, 1217, 98, 'https://www.musinsa.com/products/2683542'),
    'fabrega_slacks': NP('파브레가', '리치 울 블렌드 와이드 슬랙스 (차콜)', '차콜', 'wide',
                         97000, 87300, 10, 8, 98, 'https://www.musinsa.com/products/6830694'),
    'cinder_skirt': NP('카인더베이비', 'Black Satin Slit Long Skirt', '블랙', 'regular',
                       89000, 57850, 35, 13, 96, 'https://www.musinsa.com/products/2615669'),
    # shoes
    'ugg_w_mini': NP('어그', '[WOMEN] 클래식 울트라 미니 - 체스넛 / 1116109-CHE', '체스넛', 'regular',
                     258000, 258000, 0, 585, 98, 'https://www.musinsa.com/products/5437433'),
    'ugg_m_mini': NP('어그', '[MEN] 클래식 울트라 미니 - 체스넛 / 1137391-CHE', '체스넛', 'regular',
                     258000, 258000, 0, 84, 100, 'https://www.musinsa.com/products/5437442'),
    'komorebi_boots': NP('코모레비뮤지엄', 'KM095 핸드메이드 버클 클래식 카우 스웨이드 롱부츠 I 2Colors', '2Colors(블랙/브라운)', 'regular',
                         204000, 164000, 20, 57, 96, 'https://www.musinsa.com/products/3653052'),
    'spener_chelsea': NP('슈페너', '칸테2 스웨이드 밴딩 첼시 부츠 블랙', '블랙', 'regular',
                         149000, 74500, 50, 3, 100, 'https://www.musinsa.com/products/4702722'),
    # bags
    'sand_hobo': NP('샌드뮤지엄', 'CACTUS HOBO BAG [Suede Mocha]', '스웨이드 모카', 'regular',
                    155000, 139500, 10, 92, 98, 'https://www.musinsa.com/products/5327768'),
    'alice_hobo': NP('알리스', '슬롯 벨티드 스웨이드 호보 크로스백 [브라운]', '브라운', 'regular',
                     77000, 53900, 30, 765, 96, 'https://www.musinsa.com/products/5288154'),
    # accessories / scarves / beanie
    'wp_scarf': NP('화이트프로젝트', '[기프트박스]_램스울 100 머플러_버터 옐로우_남녀공용', '버터 옐로우', 'regular',
                   55000, 31000, 44, 1, 100, 'https://www.musinsa.com/products/4517027'),
    'odd_check_scarf': NP('오드스튜디오', '베이직 니트 체크 머플러 - 32COLOR', '체크(32컬러)', 'regular',
                          39000, 28500, 27, 29700, 96, 'https://www.musinsa.com/products/1688909'),
    'suare_scarf': NP('수아레', '캐시미어 100 데일리 머플러 - 6 COLOR', '라이트 그레이', 'regular',
                      71000, 59900, 16, 222, 94, 'https://www.musinsa.com/products/5666648'),
    'mb_check_scarf': NP('마인드브릿지', '100%울 체크 데일리 머플러 -2color', '2color(체크)', 'regular',
                         49900, 39900, 20, 2, 100, 'https://www.musinsa.com/products/7352093'),
    'ms_beanie': NP('무신사 스탠다드 스포츠', '웜 골지 비니 (3color)', '블랙', 'regular',
                    22900, 22900, 0, 11, 100, 'https://www.musinsa.com/products/6277399'),
}


def R(ref, note=None):
    """기존 100룩의 검증 상품 재사용 — ref = 'look_id:slot'."""
    lid, slot = ref.split(':')
    assert lid in looks and lid in BASE_ORDER, ref
    it = looks[lid]['items'][slot]
    assert it is not None, ref
    it = copy.deepcopy(it)
    if note is not None:
        it['note'] = note
    return it


def N(key, note=None):
    """2026 신규 검증 상품."""
    p = NEW_PRODUCTS[key]
    it = {
        'brand': p['brand'], 'model_name': p['model_name'], 'color': p['color'], 'fit': p['fit'],
        'est_price_krw': p['est_price_krw'], 'product_url': p['product_url'],
        'exact_search_query': p['exact_search_query'], 'note': note or '',
        'http_status': 403, 'link_verified': False, 'link_note': MUSINSA_NOTE,
    }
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
            full[k] = R(key, note) if kind == 'R' else N(key, note)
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


# ══════════════════ 2026 F/W TREND — WOMEN 12 ══════════════════
add((
    't26_f_01_street', '20대 여 · 성수 글로시 크롭 푸퍼 데일리', '버건디 · 다크 워시 데님 · 체스넛', '20대', 'f',
    [['#7a2230', '버건디'], ['#3d4350', '다크 워시 데님'], ['#c8964f', '체스넛']],
    ['배럴 데님', '글로시 패딩'], '모델 기준 168cm · 50kg · 상의 S / 하의 26',
    '글로시 버건디 초크롭 푸퍼가 허리선을 올려 다리가 길어 보이고, 헤더그레이 크롭 후디 레이어링으로 캐주얼한 볼륨을 살렸습니다.',
    '초크롭 패딩은 팔을 들면 허리가 드러나 보일 수 있어 크롭 길이의 이너를 추천하고, 글로시 소재는 스크래치·오염에 주의하세요.',
    '20대 여성. 성수 붉은 벽돌 골목에서 버건디 글로시 초크롭 푸퍼 안에 헤더그레이 크롭 후디를 레이어드하고, 다크 워시 배럴 데님·체스넛 스웨이드 어그 미니·블랙 니트 비니·초콜릿 스웨이드 슬라우치 호보백으로 2026 겨울 스트릿 무드를 완성했습니다.',
    {
        'outer': ('N', 'mp_wine_puffer', '이미지는 버건디 글로시 초크롭 푸퍼 — 실제 상품은 미니멀프로젝트 미니멀 글로시 크롭 푸퍼 숏패딩 MPJ109 [WINE] · ' + rv(3, 100, 31, 138000)),
        'top': ('R', 'm_20_daily_fw:top', '이미지는 헤더그레이 크롭 후디 — 실제 상품은 헤비웨이트 오버사이즈 후디드 스웨트셔츠 [멜란지 라이트 그레이]'),
        'bottom': ('R', 'f_10_daily_fw:bottom', '이미지는 다크 워시 배럴 데님 — 실제 상품은 우먼즈 스트레이트 데님 팬츠 [딥 인디고]'),
        'shoes': ('N', 'ugg_w_mini', '이미지는 체스넛 스웨이드 타즈먼 스타일 슬립온 — 실제 상품은 어그 [WOMEN] 클래식 울트라 미니 - 체스넛 · ' + rv(585, 98, 0, 258000)),
        'accessory': ('N', 'ms_beanie', '이미지와 같은 블랙 골지 비니 — 무신사 스탠다드 스포츠 웜 골지 비니 (3color) · ' + rv(11, 100, 0, 22900)),
        'sunglasses': ('R', 'f_10_daily_fw:sunglasses', '이미지에 선글라스 미착용 — 스트릿 무드 추가 옵션'),
        'bag': ('N', 'sand_hobo', '이미지는 초콜릿 스웨이드 슬라우치 호보백 — 실제 상품은 샌드뮤지엄 CACTUS HOBO BAG [Suede Mocha] · ' + rv(92, 98, 10, 139500)),
        'perfume': ('R', 'f_40_daily_fw:perfume', '이미지에 향수 미노출 — 겨울 스트릿용 추가 옵션'),
        'belt': ('R', 'f_10_daily_fw:belt', '이미지에 벨트 미노출 — 허리선 정리용 추가 옵션'),
    },
    P5_NOTES + ' 승인 샘플 컷(trend_f_01_street) 재사용.',
))

add((
    't26_f_02_cafe', '30대 여 · 한남 시어링 무스탕 미니멀', '초콜릿 브라운 · 크림 · 버건디', '30대', 'f',
    [['#4b2f21', '초콜릿 브라운'], ['#efe6d2', '크림'], ['#6e1f2a', '버건디']],
    ['와이드 슬랙스', '시어링 무스탕'], '모델 기준 167cm · 50kg · 상의 S / 하의 26',
    '초콜릿 스웨이드 크롭 시어링 무스탕과 크림 터틀넥의 대비가 부드럽고, 차콜 와이드 울 슬랙스로 2026 포엣 코어 실루엣을 살렸습니다.',
    '시어링 무스탕은 도톰해 팔이 낄 수 있으니 이너는 슬림 터틀넥을 추천하고, 스웨이드 소재는 눈·비에 젖지 않게 관리하세요.',
    '30대 여성. 한남 우드 카페 앞에서 초콜릿 브라운 스웨이드 크롭 시어링 무스탕 안에 크림 터틀넥 니트를 입고, 차콜 와이드 울 슬랙스·초콜릿 스웨이드 앵클부츠·버건디 슬라우치 레더 숄더백으로 절제된 미니멀 무드를 완성했습니다.',
    {
        'outer': ('N', 'mswn_shearling', '이미지는 초콜릿 브라운 크롭 시어링 무스탕 — 실제 상품은 무신사 스탠다드 우먼 [한소희 PICK] 우먼즈 리버서블 신세틱 스웨이드 시어링 하프 코트 [라이트 브라운] · ' + rv(77, 98, 17, 165890)),
        'top': ('R', 'f_30_minimal_coat_fw:top', '이미지는 크림 터틀넥 — 실제 상품은 우먼즈 캐시미어 100 터틀 넥 니트 [아이보리]'),
        'bottom': ('R', 'f_40_minimal_wide_fw:bottom', '이미지는 차콜 와이드 울 슬랙스 — 실제 상품은 우먼즈 헤비웨이트 속기모 와이드 히든 밴딩 슬랙스 [차콜 그레이]'),
        'shoes': ('R', 'f_30_minimal_coat_fw:shoes', '이미지는 초콜릿 스웨이드 슬라우치 앵클부츠 — 우먼즈 스트랩 슬라우치 부츠 [다크 브라운]'),
        'accessory': ('R', 'f_10_daily_fw:accessory', '이미지의 작은 골드 이어링 — 로즈필드 Dual Hoops Earings'),
        'sunglasses': ('R', 'f_20_bootcut_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'f_10_pleated_fw:bag', '이미지와 같은 버건디 슬라우치 레더 숄더백 — 프리그 소가죽 숄더 & 크로스백 Margalette_burgundy'),
        'perfume': ('R', 'f_10_daily_fw:perfume', '이미지에 향수 미노출 — 데일리 우디 잔향 추가 옵션'),
        'belt': ('R', 'f_10_cargo_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES + ' 승인 샘플 컷(trend_f_02_cafe) 재사용.',
))

add((
    't26_f_03_minimal', '20대 여 · 을지로 올리브 글로시 패딩 미니멀', '올리브 · 블랙 · 차콜', '20대', 'f',
    [['#6b6b3a', '올리브'], ['#161617', '블랙'], ['#3f4145', '차콜']],
    ['와이드 슬랙스', '글로시 패딩'], '모델 기준 169cm · 51kg · 상의 S / 하의 27',
    '올리브 글로시 크롭 패딩이 블랙 터틀넥·차콜 와이드 슬랙스의 무채색 베이스에 2026 포인트 컬러를 얹어 세련됩니다.',
    '글로시 카키는 얼굴빛이 칙칙해 보이지 않게 립·블러셔 컬러를 챙기고, 크롭 기장에는 하이웨이스트 슬랙스를 매치하세요.',
    '20대 여성. 을지로 노출 콘크리트 골목에서 올리브 글로시 크롭 패딩 안에 블랙 크롭 터틀넥을 입고, 차콜 와이드 울 슬랙스·블랙 레더 더비·블랙 슬라우치 호보백으로 담담한 미니멀 룩을 완성했습니다.',
    {
        'outer': ('N', 'odd_khaki', '이미지는 올리브 글로시 크롭 패딩 — 실제 상품은 오드스튜디오 글로시 푸퍼 숏패딩 - KHAKI · ' + rv(46, 96, 33, 99000)),
        'top': ('R', 'f_30_minimal_fw:top', '이미지는 블랙 크롭 터틀넥 — 실제 상품은 [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ('R', 'f_40_minimal_wide_fw:bottom', '이미지는 차콜 와이드 울 슬랙스 — 실제 상품은 우먼즈 헤비웨이트 속기모 와이드 히든 밴딩 슬랙스 [차콜 그레이]'),
        'shoes': ('R', 'm_10_minimal_slacks_fw:shoes', '이미지와 같은 블랙 레더 더비 — 무신사 스탠다드 플레인 더비 슈즈 [블랙]'),
        'accessory': ('R', 'f_20_gf_mini_fw:accessory', '이미지의 작은 이어링 — 로즈필드 Chunky oval Earings'),
        'sunglasses': ('R', 'f_10_cargo_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'f_20_gf_midi_slit_fw:bag', '이미지와 같은 블랙 슬라우치 호보백 — 오소이 TONI HOBO [BLACK]'),
        'perfume': ('R', 'f_20_minimal_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'f_10_daily_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_f_04_classic', '20대 여 · 북촌 하프 코트 클래식', '차콜 · 크림 · 버터 옐로', '20대', 'f',
    [['#3f4145', '차콜'], ['#efe6d2', '크림'], ['#ecd98a', '버터 옐로']],
    ['미디스커트', '하프 코트'], '모델 기준 165cm · 47kg · 상의 S / 하의 25',
    '차콜 크롭 더블 하프 코트에 버터 옐로 머플러를 얹어 어두운 겨울 옷에 화사한 2026 포인트를 줬고, 스커트 위에 팬츠를 겹친 레이어드 실루엣이 돋보입니다.',
    '스커트 안에 팬츠를 겹쳐 입는 레이어드는 하의가 부해 보일 수 있어 스커트를 슬림하게 고르고, 버터 옐로 머플러는 때가 잘 타 세탁에 주의하세요.',
    '20대 여성. 북촌 돌담길에서 차콜 크롭 더블 하프 코트 안에 크림 케이블 터틀넥을 입고, 블랙 미디 스커트를 블랙 팬츠 위에 레이어드한 뒤 버터 옐로 니트 머플러·블랙 스웨이드 롱부츠·버건디 숄더백으로 클래식 룩을 완성했습니다.',
    {
        'outer': ('N', 'misso_short', '이미지는 차콜 크롭 더블 하프 코트 — 실제 상품은 미쏘 울블렌디드 반더블 스탠카라 숏코트_MIWJHGV32B · ' + rv(126, 96, 38, 79900)),
        'top': ('R', 'f_30_minimal_coat_fw:top', '이미지는 크림 케이블 터틀넥 — 실제 상품은 우먼즈 캐시미어 100 터틀 넥 니트 [아이보리]'),
        'bottom': ('R', 'f_30_hline_skirt_fw:bottom', '이미지는 블랙 미디 스커트를 블랙 팬츠 위에 레이어드 — 실제 상품은 우먼즈 벨베틴 미디 스커트 [블랙] (안에 받쳐 입은 팬츠는 별도 구성)'),
        'shoes': ('N', 'komorebi_boots', '이미지는 블랙 스웨이드 롱부츠 — 실제 상품은 코모레비뮤지엄 KM095 핸드메이드 버클 클래식 카우 스웨이드 롱부츠 I 2Colors · ' + rv(57, 96, 20, 164000)),
        'accessory': ('N', 'wp_scarf', '이미지와 같은 버터 옐로 머플러 — 화이트프로젝트 [기프트박스] 램스울 100 머플러_버터 옐로우_남녀공용 · ' + rv(1, 100, 44, 31000)),
        'sunglasses': ('R', 'f_20_daily_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'f_10_pleated_fw:bag', '이미지와 같은 버건디 숄더백 — 프리그 소가죽 숄더 & 크로스백 Margalette_burgundy'),
        'perfume': ('R', 'f_20_gf_mini_fw:perfume', '이미지에 향수 미노출 — 저녁 외출용 추가 옵션'),
        'belt': ('R', 'f_10_daily_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_f_05_business', '30대 여 · 도산 크롭 블레이저 비즈니스', '차콜 · 블랙 · 라이트 그레이', '30대', 'f',
    [['#3f4145', '차콜'], ['#161617', '블랙'], ['#c9c9c9', '라이트 그레이']],
    ['와이드 슬랙스', '블레이저'], '모델 기준 167cm · 52kg · 상의 M / 하의 27',
    '차콜 크롭 울 블레이저와 와이드 슬랙스의 톤온톤 셋업이 단정하면서도 허리선이 살아 있고, 라이트 그레이 체크 머플러로 출근룩에 포인트를 줬습니다.',
    '크롭 블레이저는 팔을 올리면 소매가 짧아 보일 수 있어 한 사이즈 여유 있게 고르고, 와이드 슬랙스는 신발에 따라 끌릴 수 있어 굽을 확인하세요.',
    '30대 여성. 도산 유리 커튼월 빌딩 앞에서 차콜 크롭 울 블레이저 안에 블랙 터틀넥을 입고, 차콜 와이드 울 슬랙스·블랙 레더 더비·라이트 그레이 체크 머플러·블랙 토트백으로 모던 비즈니스 룩을 완성했습니다.',
    {
        'outer': ('R', 'f_30_business_suit_fw:outer', '이미지는 차콜 크롭 블레이저 — 실제 상품은 우먼즈 베이식 블레이저 [미디엄 그레이]'),
        'top': ('R', 'f_30_minimal_fw:top', '이미지는 블랙 터틀넥 — [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ('R', 'f_40_minimal_wide_fw:bottom', '이미지는 차콜 와이드 울 슬랙스 — 우먼즈 헤비웨이트 속기모 와이드 히든 밴딩 슬랙스 [차콜 그레이]'),
        'shoes': ('R', 'm_10_minimal_slacks_fw:shoes', '이미지와 같은 블랙 레더 더비 — 무신사 스탠다드 플레인 더비 슈즈 [블랙]'),
        'accessory': ('N', 'odd_check_scarf', '이미지와 같은 라이트 그레이 체크 머플러 — 오드스튜디오 베이직 니트 체크 머플러 - 32COLOR · ' + rv(29700, 96, 27, 28500)),
        'sunglasses': ('R', 'f_30_daily_denim_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'f_20_minimal_slacks_fw:bag', '이미지는 블랙 토트백 — 실제 상품은 오소이 TOTE BROCLE [STONE BLACK]'),
        'perfume': ('R', 'f_30_business_fw:perfume', '이미지에 향수 미노출 — 출근용 잔향 추가 옵션'),
        'belt': ('R', 'f_10_cargo_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_f_06_classic', '30대 여 · 서촌 더블 하프 코트 클래식', '초콜릿 브라운 · 크림 · 버건디', '30대', 'f',
    [['#4b2f21', '초콜릿 브라운'], ['#efe6d2', '크림'], ['#6e1f2a', '버건디']],
    ['와이드 슬랙스', '더블 하프 코트'], '모델 기준 166cm · 50kg · 상의 S / 하의 26',
    '초콜릿 브라운 더블 하프 코트와 크림 터틀넥의 클래식한 조합에 버건디 호보백·블랙 메리제인으로 2026 포엣 코어 무드를 살렸습니다.',
    '더블 하프 코트는 어깨가 도톰해 보일 수 있어 핏이 과하지 않은 사이즈를 고르고, 크림 터틀넥은 목이 짧아 보이지 않게 헤어를 올려 연출하세요.',
    '30대 여성. 서촌 갤러리 쇼윈도 앞에서 초콜릿 브라운 더블 하프 코트 안에 크림 터틀넥을 입고, 차콜 와이드 울 슬랙스·블랙 메리제인·버건디 슬라우치 호보백으로 차분한 클래식 룩을 완성했습니다.',
    {
        'outer': ('N', 'mireco_tulip', '이미지는 초콜릿 브라운 더블 하프 코트 — 실제 상품은 미레코 TULIP DOUBLE HALF WOOL COAT BROWN · ' + rv(15, 98, 15, 168300)),
        'top': ('R', 'f_30_minimal_coat_fw:top', '이미지는 크림 터틀넥 — 우먼즈 캐시미어 100 터틀 넥 니트 [아이보리]'),
        'bottom': ('R', 'f_40_minimal_wide_fw:bottom', '이미지는 차콜 와이드 울 슬랙스 — 우먼즈 헤비웨이트 속기모 와이드 히든 밴딩 슬랙스 [차콜 그레이]'),
        'shoes': ('R', 'f_10_business_shirt_fw:shoes', '이미지와 같은 블랙 메리제인 — 우먼즈 베어풋 메리 제인 [블랙]'),
        'accessory': ('R', 'f_10_daily_fw:accessory', '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings'),
        'sunglasses': ('R', 'f_20_gf_mini_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'f_20_gf_mini_fw:bag', '이미지는 버건디 슬라우치 호보백 — 실제 상품은 아떼 바네사브루노 [레아] 레더 플랩 숄더백 M - 버건디'),
        'perfume': ('R', 'f_40_minimal_wide_fw:perfume', '이미지에 향수 미노출 — 우디 잔향 추가 옵션'),
        'belt': ('R', 'f_10_daily_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_f_07_business', '40대+ 여 · 차콜 벨티드 코트 비즈니스', '차콜 · 블랙 · 라이트 그레이', '40대+', 'f',
    [['#3f4145', '차콜'], ['#161617', '블랙'], ['#c9c9c9', '라이트 그레이']],
    ['벨티드 코트', '와이드 슬랙스'], '모델 기준 163cm · 54kg · 상의 M / 하의 28',
    '차콜 벨티드 울 하프 코트가 허리선을 잡아 주고, 블랙 터틀넥·차콜 와이드 팬츠·스웨이드 앵클부츠로 톤온톤을 맞춰 정돈된 40대 비즈니스 룩이 됩니다.',
    '벨티드 코트는 묶는 위치에 따라 다리가 짧아 보일 수 있어 허리선보다 살짝 위에 묶고, 스웨이드 앵클부츠는 눈·비에 젖지 않게 관리하세요.',
    '40대+ 여성. 오피스 빌딩 석재 입구에서 차콜 논퀼팅 벨티드 하프 코트를 묶어 입고, 블랙 터틀넥·차콜 와이드 슬랙스·블랙 스웨이드 앵클부츠·라이트 그레이 머플러·블랙 토트백으로 단정한 비즈니스 룩을 완성했습니다.',
    {
        'outer': ('N', 'rhode_belted', '이미지는 차콜 벨티드 하프 코트 — 실제 상품은 로제프란츠 Belted Funnel-Neck Wool Half Coat [Charcoal] · ' + rv(6, 96, 25, 249000)),
        'top': ('R', 'f_30_minimal_fw:top', '이미지는 블랙 터틀넥 — [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ('R', 'f_40_minimal_wide_fw:bottom', '이미지는 차콜 와이드 슬랙스 — 우먼즈 헤비웨이트 속기모 와이드 히든 밴딩 슬랙스 [차콜 그레이]'),
        'shoes': ('R', 'f_20_gf_mini_fw:shoes', '이미지는 블랙 스웨이드 앵클부츠 — 우먼즈 스트랩 슬라우치 부츠 [블랙]'),
        'accessory': ('N', 'suare_scarf', '이미지는 라이트 그레이 머플러 — 실제 상품은 수아레 캐시미어 100 데일리 머플러 - 6 COLOR · ' + rv(222, 94, 16, 59900)),
        'sunglasses': ('R', 'f_30_minimal_coat_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'f_20_minimal_slacks_fw:bag', '이미지는 블랙 레더 토트백 — 실제 상품은 오소이 TOTE BROCLE [STONE BLACK]'),
        'perfume': ('R', 'f_20_daily_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'f_10_cargo_fw:belt', '코트 자체 벨트와 겹치지 않게 생략해도 좋아요 — 니트 위 허리선용'),
    },
    P5_NOTES,
))

add((
    't26_f_08_minimal', '40대+ 여 · 크림 벨티드 패딩 미니멀', '크림 · 다크 브라운 · 블랙', '40대+', 'f',
    [['#efe6d2', '크림'], ['#3a2a20', '다크 브라운'], ['#161617', '블랙']],
    ['와이드팬츠', '벨티드 패딩'], '모델 기준 165cm · 52kg · 상의 S / 하의 27',
    '크림 논퀼팅 벨티드 하프 패딩이 부하게 보이지 않으면서 허리선을 잡아 주고, 다크 브라운 와이드 팬츠·스웨이드 앵클부츠로 차분하게 마무리됩니다.',
    '크림 패딩은 오염에 민감해 보관·세탁에 주의하고, 밝은 패딩 안에 톤이 다른 이너를 매치하면 더 또렷해 보입니다.',
    '40대+ 여성. 한남 미술관 콘크리트 계단 앞에서 크림 벨티드 논퀼팅 패딩 안에 크림 터틀넥을 입고, 다크 브라운 와이드 울 팬츠·초콜릿 스웨이드 앵클부츠·블랙 숄더백으로 조용한 미니멀 룩을 완성했습니다.',
    {
        'outer': ('N', 'mbw_nonquilt', '이미지는 크림 벨티드 논퀼팅 크롭 패딩 — 실제 상품은 마인드브릿지 우먼 [ON][W]두굿_논퀼팅 벨티드 하프 하이넥 덕다운 점퍼 - 2color · ' + rv(6, 90, 27, 219000)),
        'top': ('R', 'f_30_minimal_coat_fw:top', '이미지는 크림 터틀넥 — 우먼즈 캐시미어 100 터틀 넥 니트 [아이보리]'),
        'bottom': ('R', 'f_30_business_fw:bottom', '이미지는 다크 브라운 와이드 팬츠 — 실제 상품은 우먼즈 스트레이트 히든 밴딩 슬랙스 [카키 브라운]'),
        'shoes': ('R', 'f_20_bootcut_fw:shoes', '이미지는 초콜릿 스웨이드 앵클부츠 — 앤버터럼 스웨이드 앵클부츠 폴드 버클 미들부츠 (브라운)'),
        'accessory': ('R', 'f_20_gf_mini_fw:accessory', '이미지의 작은 이어링 — 로즈필드 Chunky oval Earings'),
        'sunglasses': ('R', 'f_20_bootcut_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'f_20_minimal_fw:bag', '이미지는 블랙 숄더백 — 실제 상품은 오소이 TONI MINI [BLACK]'),
        'perfume': ('R', 'f_10_daily_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'f_10_daily_fw:belt', '패딩 자체 벨트와 겹치지 않게 생략해도 좋아요 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_f_09_daily', '40대+ 여 · 스웨이드 봄버 데일리', '초콜릿 브라운 · 아이보리 · 미디엄 데님', '40대+', 'f',
    [['#4b2f21', '초콜릿 브라운'], ['#efe8da', '아이보리'], ['#4a6383', '데님']],
    ['와이드 데님', '스웨이드 봄버'], '모델 기준 164cm · 53kg · 상의 M / 하의 28',
    '초콜릿 스웨이드 봄버에 아이보리 크루넥 니트·미디엄 블루 와이드 데님을 매치해 부드럽고 활동적인 40대 데일리 룩이 됩니다.',
    '스웨이드 봄버는 비 오는 날 색이 번질 수 있어 방수 스프레이를 뿌려 두고, 와이드 데님은 신발에 따라 기장이 남을 수 있어 수선을 고려하세요.',
    '40대+ 여성. 연남동 카페 골목을 걷는 동안 초콜릿 스웨이드 봄버 안에 아이보리 크루넥 니트를 입고, 미디엄 블루 와이드 데님·체스넛 스웨이드 어그 미니·블랙 크로스백으로 편안한 데일리 룩을 완성했습니다.',
    {
        'outer': ('N', 'trilion_suede', '이미지는 초콜릿 스웨이드 봄버 — 실제 상품은 트릴리온 투 포켓 버튼 스웨이드 봄버 자켓_브라운 · ' + rv(7, 94, 40, 53990)),
        'top': ('R', 'f_20_daily_fw:top', '이미지는 아이보리 크루넥 니트 — [플러스] 우먼즈 캐시미어 100 크루 넥 니트 [아이보리]'),
        'bottom': ('R', 'f_20_daily_fw:bottom', '이미지는 미디엄 블루 와이드 데님 — 실제 상품은 우먼즈 스트레이트 데님 팬츠 [라이트 인디고]'),
        'shoes': ('N', 'ugg_w_mini', '이미지는 타즈먼 스타일 슬립온 — 실제 상품은 어그 [WOMEN] 클래식 울트라 미니 - 체스넛 · ' + rv(585, 98, 0, 258000)),
        'accessory': ('R', 'f_10_daily_fw:accessory', '이미지에 액세서리 미착용 — 로즈필드 Dual Hoops Earings 추가 옵션'),
        'sunglasses': ('R', 'f_10_daily_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'm_20_minimal_knit_fw:bag', '이미지는 블랙 미니 크로스백 — 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙'),
        'perfume': ('R', 'f_40_daily_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'f_10_daily_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_f_10_gf', '20대 여 · 버건디 무스탕 여친룩', '버건디 · 블랙 · 브라운 스웨이드', '20대', 'f',
    [['#7a2230', '버건디'], ['#161617', '블랙'], ['#6b4a33', '브라운 스웨이드']],
    ['미니스커트', '여친룩'], '모델 기준 168cm · 48kg · 상의 S / 하의 25',
    '버건디 크롭 무스탕에 크림 퍼 트리밍이 포인트가 되고, 블랙 미니스커트·기모 타이즈·스웨이드 롱부츠로 다리선이 길어 보입니다.',
    '미니스커트는 바람이 부는 날을 대비해 기모 타이즈를 꼭 챙기고, 버건디 무스탕은 물에 약해 눈·비 오는 날 착용을 피하세요.',
    '20대 여성. 도산 카페 거리에서 뒤돌아보는 순간을 잡은 룩. 버건디 크롭 무스탕 안에 블랙 슬림 터틀넥을 입고, 블랙 미니스커트·기모 타이즈·블랙 스웨이드 롱부츠·브라운 스웨이드 호보백으로 사랑스러운 겨울 여친룩을 완성했습니다.',
    {
        'outer': ('N', 'dickies_shearling', '이미지는 버건디 크롭 무스탕 — 실제 상품은 디키즈 시어링 페인터 재킷 Burgundy (공용) · ' + rv(36, 100, 5, 170050)),
        'top': ('R', 'f_30_minimal_fw:top', '이미지는 블랙 슬림 터틀넥 — [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ('R', 'f_20_classic_tweed_fw:bottom', '이미지는 블랙 미니스커트 — 우먼즈 베이식 미니 스커트 [블랙] (기모 타이즈는 [힛탠다드] 우먼즈 타이즈 [블랙]을 함께 매치)'),
        'shoes': ('N', 'komorebi_boots', '이미지는 블랙 스웨이드 롱부츠 — 코모레비뮤지엄 KM095 핸드메이드 버클 클래식 카우 스웨이드 롱부츠 I 2Colors · ' + rv(57, 96, 20, 164000)),
        'accessory': ('R', 'f_20_gf_mini_fw:accessory', '이미지의 작은 이어링 — 로즈필드 Chunky oval Earings'),
        'sunglasses': ('R', 'f_20_gf_mini_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('N', 'sand_hobo', '이미지는 브라운 스웨이드 호보백 — 샌드뮤지엄 CACTUS HOBO BAG [Suede Mocha] · ' + rv(92, 98, 10, 139500)),
        'perfume': ('R', 'f_20_gf_mini_fw:perfume', '이미지에 향수 미노출 — 저녁 데이트용 잔향'),
        'belt': ('R', 'f_10_cargo_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_f_11_gf', '30대 여 · 블랙 글로시 푸퍼 여친룩', '블랙 · 버건디 · 브라운', '30대', 'f',
    [['#161617', '블랙'], ['#6e1f2a', '버건디'], ['#6b4a33', '브라운']],
    ['니트 원피스', '여친룩'], '모델 기준 168cm · 50kg · 상의 S / 하의 26',
    '블랙 글로시 크롭 푸퍼 안에 버건디 니트 원피스를 입어 어두운 겨울 저녁에도 따뜻한 컬러 포인트가 살아나고, 스웨이드 호보백이 캐주얼하게 마무리합니다.',
    '니트 원피스는 정전기가 잘 생겨 타이즈를 함께 신고, 글로시 푸퍼는 광택이 있는 만큼 보풀·스크래치를 피해 주세요.',
    '30대 여성. 한남 와인바 골목 블루아워에 글로시 블랙 크롭 푸퍼 안에 버건디 니트 원피스를 입고, 블랙 스웨이드 슬라우치 부츠·브라운 스웨이드 호보백으로 분위기 있는 저녁 여친룩을 완성했습니다.',
    {
        'outer': ('N', 'odd_black', '이미지는 블랙 글로시 크롭 푸퍼 — 실제 상품은 오드스튜디오 글로시 푸퍼 숏패딩 - BLACK · ' + rv(465, 96, 33, 99000)),
        'top': ('R', 'f_20_gf_knit_dress_fw:top', '이미지는 버건디 니트 원피스 — 실제 상품은 웬위윌 투골지 라운드 니트 원피스 (CASH BEIGE / BLACK, 버건디 컬러 미운영)'),
        'bottom': ('R', 'f_20_gf_knit_dress_fw:bottom', '원피스 룩 — 겨울용 타이즈 슬롯 ([힛탠다드] 우먼즈 타이즈 [블랙])'),
        'shoes': ('R', 'f_20_gf_mini_fw:shoes', '이미지는 블랙 스웨이드 슬라우치 앵클부츠 — 우먼즈 스트랩 슬라우치 부츠 [블랙]'),
        'accessory': ('R', 'f_10_daily_fw:accessory', '이미지의 작은 이어링 — 로즈필드 Dual Hoops Earings'),
        'sunglasses': ('R', 'f_10_cargo_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('N', 'sand_hobo', '이미지는 브라운 스웨이드 호보백 — 샌드뮤지엄 CACTUS HOBO BAG [Suede Mocha] · ' + rv(92, 98, 10, 139500)),
        'perfume': ('R', 'f_20_gf_mini_fw:perfume', '이미지에 향수 미노출 — 저녁 데이트용 잔향'),
        'belt': ('R', 'f_10_daily_fw:belt', '원피스 위에 생략해도 좋아요 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_f_12_gf', '40대+ 여 · 와인 벨티드 코트 여친룩', '와인 · 블랙 · 버건디', '40대+', 'f',
    [['#6b1f2c', '와인'], ['#161617', '블랙'], ['#6e1f2a', '버건디']],
    ['슬릿 스커트', '여친룩'], '모델 기준 164cm · 51kg · 상의 S / 하의 27',
    '와인 벨티드 하프 코트와 블랙 새틴 슬릿 스커트의 조합이 우아하고, 스웨이드 앵클부츠·버건디 숄더백으로 저녁 자리에도 어울립니다.',
    '새틴 스커트는 주름이 잘 생겨 보관 시 걸어 두고, 롱 스커트 기장은 스웨이드 앵클부츠 굽에 맞춰 수선을 확인하세요.',
    '40대+ 여성. 호텔 라운지 입구에서 와인 벨티드 하프 코트를 묶어 입고, 블랙 터틀넥·블랙 새틴 슬릿 미디 스커트·블랙 스웨이드 앵클부츠·버건디 레더 숄더백으로 우아한 저녁 여친룩을 완성했습니다.',
    {
        'outer': ('N', 'maremonte_coat', '이미지는 와인 벨티드 하프 코트 — 실제 상품은 마레몬떼 벨티드 하프코트_M24OMCT16S0 (컬러 옵션 확인 필요) · ' + rv(0, 0, 82, 102000)),
        'top': ('R', 'f_30_minimal_fw:top', '이미지는 블랙 터틀넥 — [프리미엄] 우먼즈 캐시미어 100 터틀 넥 니트 [블랙]'),
        'bottom': ('N', 'cinder_skirt', '이미지와 같은 블랙 새틴 슬릿 스커트 — 카인더베이비 Black Satin Slit Long Skirt · ' + rv(13, 96, 35, 57850)),
        'shoes': ('R', 'f_20_gf_mini_fw:shoes', '이미지는 블랙 스웨이드 앵클부츠 — 우먼즈 스트랩 슬라우치 부츠 [블랙]'),
        'accessory': ('R', 'f_20_classic_tweed_fw:accessory', '이미지의 작은 이어링 — 로즈필드 [기프트] The Oval Pearl Gold Taupe'),
        'sunglasses': ('R', 'f_30_daily_denim_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'f_20_gf_mini_fw:bag', '이미지는 버건디 레더 숄더백 — 아떼 바네사브루노 [레아] 레더 플랩 숄더백 M - 버건디'),
        'perfume': ('R', 'f_40_minimal_wide_fw:perfume', '이미지에 향수 미노출 — 저녁 자리용 잔향'),
        'belt': ('R', 'f_10_cargo_fw:belt', '코트 자체 벨트와 겹치지 않게 생략해도 좋아요 — 추가 옵션'),
    },
    P5_NOTES,
))

# ══════════════════ 2026 F/W TREND — MEN 8 ══════════════════
add((
    't26_m_01_street', '20대 남 · 성수 시어링 봄버 데일리', '초콜릿 브라운 · 차콜 · 체스넛', '20대', 'm',
    [['#4b2f21', '초콜릿 브라운'], ['#3f4145', '차콜'], ['#c8964f', '체스넛']],
    ['와이드 데님', '시어링 봄버'], '모델 기준 181cm · 70kg · 상의 L / 하의 31',
    '초콜릿 스웨이드 시어링 하이넥 봄버와 헤더그레이 후디의 레이어링이 따뜻해 보이고, 워시드 블랙 와이드 데님·어그 타즈먼 스타일로 스트릿 무드를 살렸습니다.',
    '시어링 봄버는 도톰해서 후디를 넣으면 어깨가 빡빡할 수 있어 한 사이즈 여유 있게 고르고, 스웨이드 소재는 비 오는 날 피하세요.',
    '20대 남성. 성수 도심 보행로에서 초콜릿 브라운 스웨이드 시어링 하이넥 봄버 안에 헤더그레이 후디를 레이어드하고, 워시드 블랙 배럴 데님·체스넛 어그 타즈먼 스타일·블랙 비니·블랙 슬링백으로 2026 겨울 스트릿 룩을 완성했습니다.',
    {
        'outer': ('N', 'badblood_bomber', '이미지는 초콜릿 브라운 시어링 하이넥 봄버 — 실제 상품은 배드블러드 바이퍼21 시어링 무스탕 봄버 자켓 - 워시드브라운 · ' + rv(8, 92, 20, 236800)),
        'top': ('R', 'm_20_daily_fw:top', '이미지는 헤더그레이 후디 — 헤비웨이트 오버사이즈 후디드 스웨트셔츠 [멜란지 라이트 그레이]'),
        'bottom': ('N', 'setter_denim', '이미지는 워시드 블랙 배럴 데님 — 실제 상품은 세터 브루클린 뉴트로 와이드 워시드 데님 팬츠 뉴트로 블랙 · ' + rv(1217, 98, 69, 49000)),
        'shoes': ('N', 'ugg_m_mini', '이미지는 체스넛 스웨이드 타즈먼 스타일 — 실제 상품은 어그 [MEN] 클래식 울트라 미니 - 체스넛 · ' + rv(84, 100, 0, 258000)),
        'accessory': ('N', 'ms_beanie', '이미지와 같은 블랙 골지 비니 — 무신사 스탠다드 스포츠 웜 골지 비니 (3color) · ' + rv(11, 100, 0, 22900)),
        'sunglasses': ('R', 'f_10_daily_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'm_20_daily_fw:bag', '이미지는 블랙 슬링백 — 실제 상품은 포터 Tanker Shoulder Bag (L) 622-66686 (블랙)'),
        'perfume': ('R', 'm_20_minimal_fw:perfume', '이미지에 향수 미노출 — 겨울 스트릿 잔향 추가 옵션'),
        'belt': ('R', 'm_10_daily_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES + ' 승인 샘플 컷(trend_m_01_street) 재사용.',
))

add((
    't26_m_02_minimal', '30대 남 · 한남 후드 더블 하프 코트 미니멀', '차콜 · 블랙 · 라이트 그레이', '30대', 'm',
    [['#3f4145', '차콜'], ['#161617', '블랙'], ['#c9c9c9', '라이트 그레이']],
    ['와이드 슬랙스', '후드 하프 코트'], '모델 기준 183cm · 74kg · 상의 L / 하의 32',
    '차콜 후드 더블 버튼 하프 코트와 블랙 터틀넥·차콜 와이드 슬랙스의 다크 톤온톤이 세련되고, 라이트 그레이 머플러와 블랙 레더 장갑이 포인트입니다.',
    '후드가 달린 코트는 목이 답답해 보일 수 있어 터틀넥 대신 크루넥을 택해도 좋고, 롱 머플러는 코트 안으로 넣지 말고 밖으로 자연스럽게 늘어뜨리세요.',
    '30대 남성. 한남 모던 석재·유리 건물 앞에서 차콜 후드 더블 버튼 하프 코트 안에 블랙 터틀넥을 입고, 차콜 와이드 울 슬랙스·블랙 레더 더비·라이트 그레이 울 머플러·블랙 레더 장갑으로 단정한 미니멀 룩을 완성했습니다.',
    {
        'outer': ('N', 'misseki_hoodie_coat', '이미지와 같은 차콜 후드 더블 버튼 하프 코트 — 미세키서울 Hoodie double button coat CHARCOAL · ' + rv(551, 94, 15, 236300) + ' · 무신사 여성 카테고리 등록(공용 핏) 상품으로 남성 착용 시 실측 사이즈 확인 필요'),
        'top': ('R', 'm_10_minimal_puffer_fw:top', '이미지는 블랙 터틀넥 — 캐시미어 블렌드 터틀 넥 니트 [블랙]'),
        'bottom': ('N', 'fabrega_slacks', '이미지는 차콜 와이드 울 슬랙스 — 실제 상품은 파브레가 리치 울 블렌드 와이드 슬랙스 (차콜) · ' + rv(8, 98, 10, 87300)),
        'shoes': ('R', 'm_10_minimal_slacks_fw:shoes', '이미지와 같은 블랙 레더 더비 — 무신사 스탠다드 플레인 더비 슈즈 [블랙]'),
        'accessory': ('N', 'suare_scarf', '이미지는 라이트 그레이 울 머플러 — 실제 상품은 수아레 캐시미어 100 데일리 머플러 - 6 COLOR · ' + rv(222, 94, 16, 59900)),
        'sunglasses': ('R', 'm_30_minimal_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'm_20_minimal_knit_fw:bag', '이미지에 가방 미착용 — 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙 추가 옵션'),
        'perfume': ('R', 'm_30_business_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'm_20_minimal_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES + ' 승인 샘플 컷(trend_m_02_minimal) 재사용.',
))

add((
    't26_m_03_daily', '20대 남 · 블랙 글로시 크롭 패딩 데일리', '블랙 · 멜란지 그레이 · 뉴트로 블랙', '20대', 'm',
    [['#161617', '블랙'], ['#8a8d90', '멜란지 그레이'], ['#2a2c30', '뉴트로 블랙']],
    ['와이드 데님', '글로시 패딩'], '모델 기준 179cm · 68kg · 상의 L / 하의 30',
    '블랙 글로시 크롭 패딩과 멜란지 그레이 후디 조합이 가볍고, 워시드 블랙 와이드 데님·어그·블랙 비니로 2026 스트릿 무드를 한 번에 담았습니다.',
    '글로시 패딩은 스크래치에 약하니 가방 끈이 쓸리지 않도록 주의하고, 크롭 기장은 허리선이 드러날 수 있어 기장 있는 후디와 함께 입으세요.',
    '20대 남성. 성수 횡단보도를 걷는 순간을 담은 룩. 블랙 글로시 크롭 패딩 안에 멜란지 그레이 후디를 입고, 워시드 블랙 와이드 데님·체스넛 어그·블랙 비니·블랙 크로스백으로 캐주얼한 데일리 룩을 완성했습니다.',
    {
        'outer': ('N', 'mood_glossy', '이미지는 블랙 글로시 크롭 패딩 — 실제 상품은 무드인사이드 미니멀 경량 후디드 패딩 자켓 _Glossy Black · ' + rv(63, 94, 50, 49900)),
        'top': ('R', 'm_20_daily_fw:top', '이미지는 멜란지 그레이 후디 — 헤비웨이트 오버사이즈 후디드 스웨트셔츠 [멜란지 라이트 그레이]'),
        'bottom': ('N', 'setter_denim', '이미지는 워시드 블랙 와이드 데님 — 세터 브루클린 뉴트로 와이드 워시드 데님 팬츠 뉴트로 블랙 · ' + rv(1217, 98, 69, 49000)),
        'shoes': ('N', 'ugg_m_mini', '이미지는 체스넛 스웨이드 타즈먼 스타일 — 어그 [MEN] 클래식 울트라 미니 - 체스넛 · ' + rv(84, 100, 0, 258000)),
        'accessory': ('N', 'ms_beanie', '이미지와 같은 블랙 골지 비니 — 무신사 스탠다드 스포츠 웜 골지 비니 (3color) · ' + rv(11, 100, 0, 22900)),
        'sunglasses': ('R', 'f_10_cargo_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'm_20_daily_fw:bag', '이미지는 블랙 크로스백 — 포터 Tanker Shoulder Bag (L) 622-66686 (블랙)'),
        'perfume': ('R', 'f_20_daily_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'm_10_daily_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_m_04_classic', '20대 남 · 서촌 스웨이드 봄버 클래식', '브라운 · 크림 · 차콜', '20대', 'm',
    [['#6b4a33', '브라운'], ['#efe6d2', '크림'], ['#3f4145', '차콜']],
    ['와이드 슬랙스', '스웨이드 봄버'], '모델 기준 178cm · 69kg · 상의 L / 하의 30',
    '브라운 스웨이드 봄버에 크림 케이블 니트·차콜 와이드 슬랙스를 매치해 클래식하면서도 부드러운 2026 포엣 무드가 살아나고, 버터 옐로 체크 머플러가 포인트입니다.',
    '스웨이드 봄버는 물에 약해 날씨를 확인하고, 와이드 슬랙스는 기장이 길면 신발에 끌릴 수 있어 수선을 고려하세요.',
    '20대 남성. 서촌 벽돌 골목에서 브라운 스웨이드 봄버 안에 크림 케이블 니트를 입고, 차콜 와이드 울 슬랙스·블랙 레더 더비·버터 옐로 체크 머플러로 차분한 클래식 룩을 완성했습니다.',
    {
        'outer': ('N', 'trilion_suede', '이미지는 브라운 스웨이드 봄버 — 실제 상품은 트릴리온 투 포켓 버튼 스웨이드 봄버 자켓_브라운 · ' + rv(7, 94, 40, 53990)),
        'top': ('R', 'm_10_classic_coat_fw:top', '이미지는 크림 케이블 니트 — 케이블 크루 넥 니트 [크림]'),
        'bottom': ('R', 'm_10_date_fw:bottom', '이미지는 차콜 와이드 슬랙스 — [플러스] 스트레이트 울 슬랙스 [차콜 그레이]'),
        'shoes': ('R', 'm_10_minimal_slacks_fw:shoes', '이미지와 같은 블랙 레더 더비 — 무신사 스탠다드 플레인 더비 슈즈 [블랙]'),
        'accessory': ('N', 'odd_check_scarf', '이미지는 버터 옐로 체크 머플러 — 실제 상품은 오드스튜디오 베이직 니트 체크 머플러 - 32COLOR (버터 옐로 컬러 선택) · ' + rv(29700, 96, 27, 28500)),
        'sunglasses': ('R', 'm_40_casual_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'm_20_minimal_knit_fw:bag', '이미지에 가방 미착용 — 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙 추가 옵션'),
        'perfume': ('R', 'm_30_classic_camel_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'm_10_daily_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_m_05_minimal', '30대 남 · 을지로 네이비 하프 코트 미니멀', '네이비 · 차콜 · 블랙', '30대', 'm',
    [['#1f2a44', '네이비'], ['#3f4145', '차콜'], ['#161617', '블랙']],
    ['와이드 슬랙스', '하프 코트'], '모델 기준 182cm · 72kg · 상의 L / 하의 31',
    '네이비 싱글 하프 코트와 차콜 터틀넥·와이드 슬랙스의 차분한 조합이 콘크리트 갤러리 배경과 잘 어울리고, 블랙 첼시 부츠로 깔끔하게 마무리됩니다.',
    '네이비 하프 코트는 빛에 따라 검정처럼 보일 수 있어 차콜·블랙 팬츠와 매치 시 톤 차이를 확인하고, 첼시 부츠는 발볼이 좁다면 한 사이즈 업을 고려하세요.',
    '30대 남성. 을지로 노출 콘크리트 갤러리 입구에서 네이비 싱글 하프 코트 안에 차콜 터틀넥을 입고, 차콜 와이드 울 슬랙스·블랙 첼시 부츠·블랙 숄더백으로 조용한 미니멀 룩을 완성했습니다.',
    {
        'outer': ('N', 'havehead_navy', '이미지는 네이비 싱글 하프 코트 — 실제 상품은 해브해드 시티 울 하프 코트 (네이비) · ' + rv(15, 90, 20, 211200)),
        'top': ('R', 'm_40_minimal_turtleneck_fw:top', '이미지는 차콜 터틀넥 — [프리미엄] 캐시미어 100 터틀 넥 니트 [다크 그레이]'),
        'bottom': ('N', 'fabrega_slacks', '이미지는 차콜 와이드 슬랙스 — 파브레가 리치 울 블렌드 와이드 슬랙스 (차콜) · ' + rv(8, 98, 10, 87300)),
        'shoes': ('R', 'm_30_minimal_fw:shoes', '이미지는 블랙 첼시 부츠 — 닥터마틴 2976 YS 첼시 부츠 블랙 스무스'),
        'accessory': ('R', 'f_10_pleated_fw:accessory', '이미지에 손목시계 미노출 — 카시오 MTP-1303D-7A 실버 메탈 시계 추가 옵션'),
        'sunglasses': ('R', 'f_20_gf_mini_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'm_20_minimal_knit_fw:bag', '이미지는 블랙 숄더백 — 스탠드오일 Square Low Bag 스퀘어 로우백 / 블랙'),
        'perfume': ('R', 'f_30_business_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'm_30_business_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_m_06_business', '40대+ 남 · 여의도 발마칸 코트 비즈니스', '차콜 · 화이트 · 차콜 그레이', '40대+', 'm',
    [['#3f4145', '차콜'], ['#ffffff', '화이트'], ['#4a4d52', '차콜 그레이']],
    ['와이드 슬랙스', '발마칸 코트'], '모델 기준 176cm · 74kg · 상의 L / 하의 33',
    '차콜 캐시미어 발마칸 하프 코트와 화이트 셔츠의 조합이 깔끔하고, 차콜 와이드 슬랙스·블랙 더비·블랙 브리프백으로 40대 비즈니스 룩이 단정합니다.',
    '발마칸 코트는 어깨가 넓게 떨어지는 핏이라 셔츠 소매가 코트 밖으로 나오지 않게 정리하고, 브리프백은 무게를 줄여 어깨 부담을 덜어 주세요.',
    '40대+ 남성. 여의도 유리 오피스 광장을 걷는 룩. 차콜 발마칸 하프 코트 안에 화이트 드레스 셔츠를 입고, 차콜 울 슬랙스·블랙 레더 더비·블랙 브리프백으로 정돈된 비즈니스 룩을 완성했습니다.',
    {
        'outer': ('N', 'mb_balmacaan', '이미지는 차콜 발마칸 하프 코트 — 실제 상품은 마인드브릿지 [ON]캐시미어 발마칸 오버핏 하프 코트 - 2color · ' + rv(165, 96, 31, 179000)),
        'top': ('R', 'm_10_business_shirt_fw:top', '이미지와 같은 화이트 드레스 셔츠 — 무신사 스탠다드 베이식 드레스 셔츠 [화이트]'),
        'bottom': ('N', 'fabrega_slacks', '이미지는 차콜 슬랙스 — 파브레가 리치 울 블렌드 와이드 슬랙스 (차콜) · ' + rv(8, 98, 10, 87300)),
        'shoes': ('R', 'm_10_minimal_slacks_fw:shoes', '이미지와 같은 블랙 레더 더비 — 무신사 스탠다드 플레인 더비 슈즈 [블랙]'),
        'accessory': ('R', 'm_20_minimal_fw:accessory', '이미지에 손목시계 미노출 — 티쏘 PRX 40mm 쿼츠 추가 옵션'),
        'sunglasses': ('R', 'f_10_daily_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'm_20_business_suit_fw:bag', '이미지와 같은 블랙 브리프백 — 투미 Alpha Bravo 칼훈 브리프 서류가방'),
        'perfume': ('R', 'm_20_minimal_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'm_10_daily_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_m_07_bf', '30대 남 · 한남 레더 블루종 남친룩', '블랙 · 크림 · 차콜 체크', '30대', 'm',
    [['#161617', '블랙'], ['#efe6d2', '크림'], ['#3f4145', '차콜 체크']],
    ['와이드 데님', '남친룩'], '모델 기준 180cm · 70kg · 상의 L / 하의 31',
    '블랙 레더 블루종에 크림 터틀넥·다크 체크 머플러를 매치해 저녁 데이트에 어울리는 시크한 남친룩이 되고, 스웨이드 첼시 부츠로 겨울 감성을 살렸습니다.',
    '레더 블루종은 안에 도톰한 니트를 넣으면 팔이 뻣뻣할 수 있어 슬림 터틀넥을 추천하고, 스웨이드 첼시 부츠는 눈·비 오는 날 물자국을 주의하세요.',
    '30대 남성. 한남 카페 골목에서 벽에 기대어 선 룩. 블랙 레더 블루종 안에 크림 터틀넥을 입고, 워시드 블랙 데님·블랙 스웨이드 첼시 부츠·다크 체크 머플러로 분위기 있는 저녁 남친룩을 완성했습니다.',
    {
        'outer': ('R', 'm_30_bf_leather_fw:outer', '이미지와 같은 블랙 레더 블루종 — 무신사 스탠다드 신세틱 레더 오버사이즈 블루종 재킷 [블랙]'),
        'top': ('R', 'm_10_business_coat_fw:top', '이미지는 크림 터틀넥 — 캐시미어 블렌드 터틀 넥 니트 [아이보리]'),
        'bottom': ('N', 'setter_denim', '이미지는 워시드 블랙 데님 — 세터 브루클린 뉴트로 와이드 워시드 데님 팬츠 뉴트로 블랙 · ' + rv(1217, 98, 69, 49000)),
        'shoes': ('N', 'spener_chelsea', '이미지는 블랙 스웨이드 첼시 부츠 — 실제 상품은 슈페너 칸테2 스웨이드 밴딩 첼시 부츠 블랙 · ' + rv(3, 100, 50, 74500)),
        'accessory': ('N', 'mb_check_scarf', '이미지는 다크 체크 머플러 — 실제 상품은 마인드브릿지 100%울 체크 데일리 머플러 -2color · ' + rv(2, 100, 20, 39900)),
        'sunglasses': ('R', 'm_30_classic_camel_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('R', 'm_30_classic_camel_fw:bag', '이미지에 가방 미착용 — 스탠드오일 Oblong bag 오블롱백 / 블랙 추가 옵션'),
        'perfume': ('R', 'm_20_business_suit_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'm_20_minimal_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

add((
    't26_m_08_bf', '40대+ 남 · 청담 카멜 발마칸 남친룩', '카멜 · 블랙 · 차콜', '40대+', 'm',
    [['#b98d5a', '카멜'], ['#161617', '블랙'], ['#3f4145', '차콜']],
    ['와이드 슬랙스', '남친룩'], '모델 기준 177cm · 73kg · 상의 L / 하의 32',
    '카멜 캐시미어 발마칸 코트에 블랙 터틀넥·차콜 와이드 슬랙스를 매치해 따뜻하면서도 세련된 40대 저녁 남친룩이 됩니다.',
    '카멜 코트는 때가 잘 타 보일 수 있어 드라이클리닝을 주기적으로 하고, 오버핏 발마칸은 키 177cm 기준 발목 가까이 오므로 기장을 확인하세요.',
    '40대+ 남성. 청담 레스토랑 거리 저녁 조명 아래서 카멜 캐시미어 발마칸 코트 안에 블랙 터틀넥을 입고, 차콜 와이드 울 슬랙스·블랙 레더 더비·브라운 스웨이드 호보 크로스백으로 분위기 있는 남친룩을 완성했습니다.',
    {
        'outer': ('N', 'edit_camel', '이미지는 카멜 캐시미어 발마칸 코트 — 실제 상품은 210에디트 남성 발마칸 롱코트_ZD4CT010_CAM · ' + rv(21, 100, 58, 169000)),
        'top': ('R', 'm_10_minimal_puffer_fw:top', '이미지는 블랙 터틀넥 — 캐시미어 블렌드 터틀 넥 니트 [블랙]'),
        'bottom': ('N', 'fabrega_slacks', '이미지는 차콜 와이드 슬랙스 — 파브레가 리치 울 블렌드 와이드 슬랙스 (차콜) · ' + rv(8, 98, 10, 87300)),
        'shoes': ('R', 'm_10_minimal_slacks_fw:shoes', '이미지와 같은 블랙 레더 더비 — 무신사 스탠다드 플레인 더비 슈즈 [블랙]'),
        'accessory': ('R', 'm_20_daily_fw:accessory', '이미지에 손목시계 미노출 — 세이코 5 Sports SRPD55K1 스틸 시계 추가 옵션'),
        'sunglasses': ('R', 'f_20_daily_fw:sunglasses', '이미지에 선글라스 미착용 — 추가 옵션'),
        'bag': ('N', 'alice_hobo', '이미지는 브라운 스웨이드 숄더백 — 실제 상품은 알리스 슬롯 벨티드 스웨이드 호보 크로스백 [브라운] · ' + rv(765, 96, 30, 53900)),
        'perfume': ('R', 'm_30_classic_camel_fw:perfume', '이미지에 향수 미노출 — 추가 옵션'),
        'belt': ('R', 'm_30_business_fw:belt', '이미지에 벨트 미노출 — 추가 옵션'),
    },
    P5_NOTES,
))

# ── 정렬: 신규 2026 트렌드 20룩을 맨 앞에, 기존 100룩은 원래 순서 그대로 뒤에 ──
P5_ORDER = [
    't26_f_01_street', 't26_f_02_cafe', 't26_f_03_minimal', 't26_f_04_classic',
    't26_f_05_business', 't26_f_06_classic', 't26_f_07_business', 't26_f_08_minimal',
    't26_f_09_daily', 't26_f_10_gf', 't26_f_11_gf', 't26_f_12_gf',
    't26_m_01_street', 't26_m_02_minimal', 't26_m_03_daily', 't26_m_04_classic',
    't26_m_05_minimal', 't26_m_06_business', 't26_m_07_bf', 't26_m_08_bf',
]
assert len(P5_ORDER) == 20
assert set(P5_ORDER) == set(looks) - set(BASE_ORDER)
order = P5_ORDER + BASE_ORDER
assert len(order) == 120

# 기존 100룩은 한 글자도 바꾸지 않았는지 확인 (원본 로드 시점과 동일 객체 비교)
orig = json.load(open(SRC, encoding='utf-8'))
orig_map = {l['id']: l for l in orig['looks']}
for lid in BASE_ORDER:
    assert looks[lid] == orig_map[lid], 'existing look changed: ' + lid

d['looks'] = [looks[i] for i in order]

# ── 검증: 컨셉 1개 매칭 · 연령 · 슬롯 ──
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
    if l['id'].startswith('t26_'):
        assert len(l['id']) and l['image'] == '/assets/lookbook/%s.jpg' % l['id']

assert cell[('f', 'daily')] == 12 and cell[('f', 'minimal')] == 13 and cell[('f', 'business')] == 12 and cell[('f', 'classic')] == 12 and cell[('f', 'gf')] == 13, dict(cell)
assert cell[('m', 'daily')] == 12 and cell[('m', 'minimal')] == 12 and cell[('m', 'business')] == 11 and cell[('m', 'classic')] == 11 and cell[('m', 'bf')] == 12, dict(cell)
assert sum(1 for l in d['looks'] if l['gender'] == 'f') == 62
assert sum(1 for l in d['looks'] if l['gender'] == 'm') == 58
assert dict(age) == {('f', '키즈'): 10, ('f', '10대'): 10, ('f', '20대'): 14, ('f', '30대'): 14, ('f', '40대+'): 14,
                     ('m', '키즈'): 10, ('m', '10대'): 10, ('m', '20대'): 13, ('m', '30대'): 13, ('m', '40대+'): 12}, dict(age)
# 여친룩·남친룩 성인 전용
for l in d['looks']:
    if ('gf' in concepts_of(l) or 'bf' in concepts_of(l)):
        assert l['age_group'] in ('20대', '30대', '40대+'), l['id']
# 신규 20룩은 모두 성인 · 9종 상품
for lid in P5_ORDER:
    l = looks[lid]
    assert l['age_group'] in ('20대', '30대', '40대+')
    assert l['item_count'] == 9 and all(l['items'][k] for k in CORE + OPT5), lid

# ── meta 갱신 (기존 phase2/3/4 기록은 그대로 두고 phase5 추가) ──
items = [v for l in d['looks'] for v in l['items'].values() if v]
m = d['meta']
m['version'] = 'v4.6-phase5'
m['updated_at'] = '2026-12-26'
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
                       '+ Phase 5 2026 F/W trend 20 cuts (성수·한남 스트릿/카페 35mm 필름 감도 · 2026-12-26) = 120 cuts')
m['phase5'] = {
    'new_looks': P5_ORDER,
    'new_looks_count': 20,
    'added_at': '2026-12-26',
    'mode': 'append (기존 100룩 보존 · 신규 20룩을 카탈로그 맨 앞에 배치)',
    'women_looks': sum(1 for l in d['looks'] if l['gender'] == 'f'),
    'men_looks': sum(1 for l in d['looks'] if l['gender'] == 'm'),
    'concept_matrix': {
        'f': {c: sum(1 for l in d['looks'] if l['gender'] == 'f' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'gf')},
        'm': {c: sum(1 for l in d['looks'] if l['gender'] == 'm' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'bf')},
    },
    'age_matrix': {g: {a: sum(1 for l in d['looks'] if l['gender'] == g and l['age_group'] == a) for a in ('키즈', '10대', '20대', '30대', '40대+')} for g in ('f', 'm')},
    'new_looks_breakdown': {
        'women': {'daily': 2, 'minimal': 3, 'business': 2, 'classic': 2, 'gf': 3},
        'men': {'daily': 2, 'minimal': 2, 'business': 1, 'classic': 1, 'bf': 2},
    },
    'trend_brief': 'work/yozmlook_2026_trend/TREND_BRIEF_1226.md',
    'sample_reused': ['t26_f_01_street', 't26_f_02_cafe', 't26_m_01_street', 't26_m_02_minimal'],
    'image_spec': '800×1000 progressive JPEG · EXIF 0 · ≤190KB · 로고/텍스트/워터마크 0 · 35mm 필름 감도(성수·한남 스트릿/카페)',
    'new_products_note': '2026 대표 신규 상품은 2026-12-26 무신사 검색 SSR에서 상품명·정가·판매가·후기 수를 확인해 추가(curl 403 봇차단 → link_verified false, link_note 근거 기재). 가짜 URL·가짜 후기 0건. 이미지와 실제 상품의 색·실루엣 차이는 각 상품 note에 정직 기재.',
    'freeze_note': '기존 100룩(이미지·제목·상품·엔트리)은 데이터 변경 0건 — 순서만 신규 20룩 뒤로 이동.',
}

json.dump(d, open(DST, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('looks', len(d['looks']), 'women', m['phase5']['women_looks'], 'men', m['phase5']['men_looks'])
print('items', m['stats'])
print('concept cell', dict(cell))
print('age', dict(age))
