#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요즘룩 Phase 9 카탈로그 빌더 (v5.1 · 243룩 · v10 7등신·롱다리 3컷 · 2026-12-28)
- 기존 240룩(이미지·제목·상품·엔트리)은 한 글자도 수정·삭제하지 않고, 맨 앞(0~2번)에 v10 3컷을 새로 추가한다.
  · v10_f_01_fresh_mini (22세 · 연남동 카페 앞 · 여친룩/gf)
  · v10_f_02_chic_mermaid (23세 · 한남동 골목 · 데이트→여친룩(gf) 필터)
  · v10_f_03_denim_street (24세 · 성수동 편집숍 앞 · 데일리/daily)
  · 전체 243룩 (여 181 · 남 62)
- 이미지: downloads/lookbook_v10_7head/jpg/{id}.jpg → assets/lookbook/{id}.jpg (800×1000 progressive · EXIF 0 · 무손실 단순 복사)
- 상품: 기존 검증 243종 풀(catalog_v3.json 기존 240룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건.
  p8 빌더의 스마트 매칭(pick/pick_rot/make_item_note …)을 그대로 재사용하고, 자동 매칭이 엉뚱한 상품을 고른
  슬롯만 OVERRIDE 로 고정한다(사유는 각 OVERRIDE 주석). 이미지와 다른 부분은 각 상품 note에 솔직히 기재.
"""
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
SRC = os.path.join(WS, 'downloads', 'lookbook_v10_7head')
IMG_SRC = os.path.join(SRC, 'jpg')
CAT = os.path.join(ROOT, 'assets', 'catalog_v3.json')
LB = os.path.join(ROOT, 'assets', 'lookbook')

DRY = '--dry' in sys.argv
OLD240_SHA256 = '28edfb59357b4a136495a4089b5e5319192f057b7b2c899038a68775889c92f5'
OLD240_IMGS_SHA256 = '53c9b02e80288925573087201458fb912ac9123dfe92c8a402fe2b1fb9d59cfd'

spec = importlib.util.spec_from_file_location('p8', os.path.join(ROOT, '_build_p8_catalog.py'))
p8 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p8)

CORE, OPT5 = p8.CORE, p8.OPT5
CONCEPT_LABEL = p8.CONCEPT_LABEL

P9_NOTES = ('Phase 9 (v10 7등신·롱다리 3컷 · 2026-12-28) 룩 — 예상가는 기존 검증 상품(2026-12-26~27 확인) 기준 정가, '
            '링크는 검증 결과를 함께 표기. 후기는 원사이트 상품 페이지 후기 탭에서 확인.')

CUTS = [
    {
        'id': 'v10_f_01_fresh_mini',
        'no': '01',
        'age': '20대 초반',
        'age_kr': '22세',
        'concept': 'gf',
        'concept_kr': '여친룩',
        'location': '연남동 카페 앞',
        'skirt_type': '블랙 울 트위드 하이웨스트 A라인 미니스커트',
        'top': '아이보리 골지 스퀘어넥 크롭 니트',
        'shoes': '슬림 블랙 앵클부츠',
        'shoes_tok': '슬림 블랙 레더 앵클부츠',
        'bag': '미니 블랙 숄더백',
        'tights': '시스루 블랙 타이츠',
        'outer_opt': (17, '오트밀 램스울 가디건'),   # 아우터 미착용 → 레이어드용 추가 옵션
        'outfit_summary': '블랙 울 트위드 하이웨스트 A라인 미니스커트 · 아이보리 골지 스퀘어넥 크롭 니트 · 시스루 블랙 타이츠 · 슬림 블랙 앵클부츠 · 미니 블랙 숄더백',
        'title': '20대 초반 여 · 연남동 블랙 트위드 A라인 미니스커트 여친룩',
        'tags': ['7등신', '롱다리', '하이웨스트', 'A라인', '미니스커트', '트위드', '울', '스퀘어넥', '골지 니트', '크롭 니트',
                 '시스루 타이츠', '앵클부츠', '숄더백', '여친룩', '연남동 카페 앞'],
        'fit_pros': '하이웨스트 블랙 트위드 A라인 미니스커트가 허리를 높게 잡고 골반 아래로 살짝 퍼져 7등신 비율과 긴 다리 라인을 강조합니다. '
                    '아이보리 골지 스퀘어넥 크롭 니트가 허리선을 드러내 잘록한 허리와 또렷하게 맞물리고, 시스루 블랙 타이츠·슬림 블랙 앵클부츠가 발끝까지 이어져 다리가 더 길어 보입니다.',
        'fit_cons': '미니 기장은 한겨울에 추울 수 있어 기모 타이즈·니하이부츠로 보온을 보강하세요. 시스루 타이츠는 올이 나기 쉬워 손·가방 장식과의 마찰에 주의하세요. '
                    '트위드 소재는 보풀·올뜯김에 주의하고 드라이클리닝을 권장합니다.',
        'style_note': '20대 초반(22세) 여성. 연남동 카페 앞에서 아이보리 골지 스퀘어넥 크롭 니트에 블랙 울 트위드 하이웨스트 A라인 미니스커트, '
                      '시스루 블랙 타이츠·슬림 블랙 앵클부츠·미니 블랙 숄더백을 더해 7등신·롱다리 여친룩을 완성했습니다.',
        'belt_note': None,
    },
    {
        'id': 'v10_f_02_chic_mermaid',
        'no': '02',
        'age': '20대 초반',
        'age_kr': '23세',
        'concept': 'gf',
        'concept_kr': '데이트',
        'location': '한남동 골목',
        'skirt_type': '버건디 하이웨스트 핏티드 머메이드 미디스커트',
        'top': '차콜 파인 골지 긴팔 니트',
        'shoes': '슬림 블랙 힐 앵클부츠',
        'shoes_tok': '슬림 블랙 레더 힐 앵클부츠',
        'bag': '블랙 크로스백',
        'tights': None,
        'outer_opt': (31, '블랙 크롭 블레이저'),
        'outfit_summary': '버건디 하이웨스트 핏티드 머메이드 미디스커트 · 차콜 파인 골지 긴팔 니트 · 슬림 블랙 힐 앵클부츠 · 블랙 크로스백',
        'title': '20대 초반 여 · 한남동 버건디 하이웨스트 핏티드 머메이드 미디스커트 데이트 여친룩',
        'tags': ['7등신', '롱다리', '하이웨스트', '머메이드', '미디스커트', '버건디', '골지 니트', '차콜', '힐 앵클부츠', '크로스백',
                 '데이트', '여친룩', '한남동 골목'],
        'fit_pros': '버건디 하이웨스트 머메이드 미디스커트가 허리에서 골반·허벅지 곡선을 따라 붙고 무릎 아래로 부드럽게 퍼져 잘록한 허리와 골반 볼륨이 또렷해 보입니다. '
                    '차콜 골지 니트를 넣어 입어 상·하체 비율이 7등신에 가깝게 길어 보이고, 슬림 블랙 힐 앵클부츠가 다리 라인을 매끈하게 마무리합니다.',
        'fit_cons': '머메이드 미디스커트는 걸음 폭이 좁을 수 있어 트임·안감을 확인하세요. 미디 기장은 겨울에 발목이 시릴 수 있어 기모 타이츠나 니하이부츠를 함께 신으면 좋습니다. '
                    '니트 소재는 늘어남·보풀에 주의해 접어서 보관하세요.',
        'style_note': '20대 초반(23세) 여성. 한남동 골목에서 차콜 파인 골지 긴팔 니트에 버건디 하이웨스트 핏티드 머메이드 미디스커트, '
                      '슬림 블랙 힐 앵클부츠·블랙 크로스백을 더해 7등신·롱다리 데이트 여친룩을 완성했습니다.',
        'belt_note': None,
    },
    {
        'id': 'v10_f_03_denim_street',
        'no': '03',
        'age': '20대 초반',
        'age_kr': '24세',
        'concept': 'daily',
        'concept_kr': '데일리',
        'location': '성수동 편집숍 앞',
        'skirt_type': '다크 인디고 하이웨스트 슬림 부츠컷 데님',
        'top': '화이트 랩 가디건',
        'shoes': '블랙 힐 앵클부츠',
        'shoes_tok': '블랙 레더 힐 앵클부츠',
        'bag': '브라운 스웨이드 호보백',
        'tights': None,
        'outer_opt': (30, '오트밀 숏 맥 코트'),
        'outfit_summary': '다크 인디고 하이웨스트 슬림 부츠컷 데님 · 화이트 랩 가디건 · 얇은 블랙 벨트 · 블랙 힐 앵클부츠 · 브라운 스웨이드 호보백',
        'title': '20대 초반 여 · 성수동 다크 인디고 하이웨스트 슬림 부츠컷 데님 데일리',
        'tags': ['7등신', '롱다리', '하이웨스트', '부츠컷', '데님', '인디고', '랩 가디건', '화이트', '블랙 벨트', '힐 앵클부츠',
                 '호보백', '스웨이드', '데일리', '성수동 편집숍 앞'],
        'fit_pros': '다크 인디고 하이웨스트 슬림 부츠컷 데님이 허리·골반을 감싸고 발등까지 떨어져 다리 라인을 길게 만들어 줍니다. '
                    '화이트 랩 가디건을 허리에 묶어 매듭으로 잘록한 허리선을 강조했고, 얇은 블랙 벨트와 블랙 힐 앵클부츠가 7등신 비율을 더 또렷하게 살립니다.',
        'fit_cons': '부츠컷 데님은 기장이 길면 신발에 끌릴 수 있어 신는 힐 높이에 맞춰 기장을 확인하세요. 데님은 물빠짐이 있을 수 있어 첫 세탁은 단독으로 하세요. '
                    '밝은 가디건은 오염에 주의해 가볍게 손세탁하세요.',
        'style_note': '20대 초반(24세) 여성. 성수동 편집숍 앞에서 화이트 랩 가디건을 허리에 묶고 다크 인디고 하이웨스트 슬림 부츠컷 데님, '
                      '얇은 블랙 벨트·블랙 힐 앵클부츠·브라운 스웨이드 호보백으로 7등신·롱다리 데일리 룩을 완성했습니다.',
        'belt_note': True,   # 이미지에 얇은 블랙 벨트 착용
    },
]

# 자동 매칭(pick)으로는 이미지와 다른 상품이 골라진 슬롯만 고정 (기존 검증 243종 풀 안에서)
OVERRIDE = {
    # cut2 bottom: 자동은 트위드 H라인(0)을 골랐으나 이미지는 머메이드 스커트 → 머메이드 풀 상품 52(쿨시스 머메이드)로 고정
    ('v10_f_02_chic_mermaid', 'bottom'): 52,
    # cut2 top: 자동은 터틀넥(12)을 골랐으나 이미지는 라운드넥 골지 니트 → 리브드 슬림 니트 16으로 고정
    ('v10_f_02_chic_mermaid', 'top'): 16,
    # cut2 bag: 자동은 라이트 컬러 EASTPAK(3)을 골랐으나 이미지는 블랙 크로스백 → 스탠드오일 스퀘어 로우백 블랙 13으로 고정
    ('v10_f_02_chic_mermaid', 'bag'): 13,
}


def _sha(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def _dir_sha(d):
    h = hashlib.sha256()
    for fn in sorted(os.listdir(d)):
        h.update(fn.encode())
        h.update(open(os.path.join(d, fn), 'rb').read())
    return h.hexdigest()


def note_outer(prod):
    rv = p8.review_snippet(prod.get('note'))
    tail = (' · ' + rv) if rv else ''
    return '이미지에는 아우터 미착용 — 레이어드용 추가 옵션 · 실제 상품은 %s %s (%s)%s' % (
        prod['brand'], prod['model_name'], prod['color'], tail)


def main():
    d = json.load(open(CAT, encoding='utf-8'))
    old_looks = list(d['looks'])
    assert len(old_looks) == 240, len(old_looks)
    assert not any(l['id'].startswith('v10_') for l in old_looks)
    assert _sha(old_looks) == OLD240_SHA256, ('old240 sha mismatch', _sha(old_looks))
    assert _dir_sha(LB) == OLD240_IMGS_SHA256, 'old 240 lookbook images changed'

    # 매칭 전제: 기존 풀 + p8 속성표가 그대로 맞는지 확인
    pool_tmp = p8.build_pool(old_looks)
    assert [len(pool_tmp[k]) for k in CORE + OPT5] == [54, 30, 56, 30, 23, 10, 21, 14, 5]
    for i, ent in enumerate(p8.BOTTOM_ATTR):
        if ent is None:
            continue
        nm = pool_tmp['bottom'][i]['model_name']
        nml = nm.lower()
        if '스커트' in nm or 'skirt' in nml:
            ent[0].add('스커트')
        elif '슬랙스' in nm:
            ent[0].add('슬랙스')
        elif '팬츠' in nm:
            ent[0].add('팬츠')
    pool = pool_tmp

    for k, v in OVERRIDE.items():
        p8.OVERRIDE[k] = v

    # 이미지 복사 (무손실 단순 복사)
    if not DRY:
        for c in CUTS:
            src = os.path.join(IMG_SRC, c['id'] + '.jpg')
            dst = os.path.join(LB, c['id'] + '.jpg')
            assert os.path.exists(src), src
            shutil.copyfile(src, dst)

    import collections
    usage = {k: collections.Counter() for k in ['bottom', 'outer', 'top', 'shoes', 'bag', 'accessory']}
    new_looks = []
    for c in CUTS:
        cid = c['id']
        concept = c['concept']

        bidx = p8.pick('bottom', c['skirt_type'], p8.BOTTOM_ATTR, usage, cid)
        tidx = p8.pick('top', c['top'], p8.TOP_ATTR, usage, cid)
        sidx = p8.pick('shoes', c['shoes'], p8.SHOES_ATTR, usage, cid)
        bgidx = p8.pick('bag', c['bag'], p8.BAG_ATTR, usage, cid)

        oidx = c['outer_opt'][0]
        usage['outer'][oidx] += 1

        # 악세서리: 이미지 미노출 → 컨셉 기본 로테이션
        aidx = p8.pick_rot('accessory', p8.ACC_DEFAULT[concept], usage)

        sgidx = sorted(p8.SUNGLASSES_ROT[concept], key=lambda i: usage.setdefault('sunglasses', collections.Counter())[i])[0]
        usage['sunglasses'][sgidx] += 1
        pfidx = sorted(p8.PERFUME_ROT[concept], key=lambda i: usage.setdefault('perfume', collections.Counter())[i])[0]
        usage['perfume'][pfidx] += 1
        if c.get('belt_note'):
            bldx = 3   # 우먼즈 베이식 이탈리안 레더 벨트_23mm (얇은 블랙 벨트)
        else:
            bldx = sorted(p8.BELT_ROT, key=lambda i: usage.setdefault('belt', collections.Counter())[i])[0]
        usage['belt'][bldx] += 1

        items = {}
        pb = pool['bottom'][bidx]
        items['bottom'] = copy.deepcopy(pb)
        items['bottom']['note'] = p8.make_item_note('bottom', c['skirt_type'], pb, p8.BOTTOM_ATTR[bidx][0])
        pt = pool['top'][tidx]
        items['top'] = copy.deepcopy(pt)
        if cid == 'v10_f_03_denim_street':
            # 자동 문구는 랩·매듭 차이를 못 잡아 솔직하게 직접 기재
            rv = p8.review_snippet(pt.get('note'))
            items['top']['note'] = ('이미지는 화이트 랩 가디건(허리 매듭) — 실제 상품은 %s %s (%s) · 근접 매칭'
                                    '(실루엣은 리브드 슬림 가디건(이미지 랩·매듭), 색상은 아이보리(이미지 화이트))%s'
                                    % (pt['brand'], pt['model_name'], pt['color'], (' · ' + rv) if rv else ''))
        else:
            items['top']['note'] = p8.make_item_note('top', c['top'], pt, p8.TOP_ATTR[tidx][0])
        po = pool['outer'][oidx]
        items['outer'] = copy.deepcopy(po)
        items['outer']['note'] = note_outer(po)
        ps = pool['shoes'][sidx]
        items['shoes'] = copy.deepcopy(ps)
        items['shoes']['note'] = p8.make_item_note('shoes', c['shoes'], ps, p8.SHOES_ATTR[sidx][0], tok_text=c['shoes_tok'])
        pbg = pool['bag'][bgidx]
        items['bag'] = copy.deepcopy(pbg)
        items['bag']['note'] = p8.make_item_note('bag', c['bag'], pbg, p8.BAG_ATTR[bgidx][0])
        pacc = pool['accessory'][aidx]
        items['accessory'] = copy.deepcopy(pacc)
        items['accessory']['note'] = p8.make_item_note('accessory', '', pacc, p8.ACC_ATTR.get(aidx, set()), default_kind='accessory')
        items['sunglasses'] = copy.deepcopy(pool['sunglasses'][sgidx])
        items['perfume'] = copy.deepcopy(pool['perfume'][pfidx])
        pbelt = pool['belt'][bldx]
        items['belt'] = copy.deepcopy(pbelt)
        if c.get('belt_note'):
            rv = p8.review_snippet(pbelt.get('note'))
            items['belt']['note'] = ('이미지는 얇은 블랙 벨트 — 실제 상품은 %s %s (%s) · 색상·폭(23mm) 근접 매칭%s'
                                     % (pbelt['brand'], pbelt['model_name'], pbelt['color'], (' · ' + rv) if rv else ''))
        items_ordered = {k: items[k] for k in CORE + OPT5}

        role_texts = [c['top'], c['shoes'], c['bag']] + ([c['tights']] if c.get('tights') else [])
        palette = p8.make_palette({'skirt_type': c['skirt_type']}, role_texts)
        subtitle = ' · '.join(p[1] for p in palette)
        tags = list(c['tags'])
        verified_count = sum(1 for v in items_ordered.values() if v and v.get('link_verified'))
        look = {
            'id': cid,
            'title': c['title'],
            'subtitle': subtitle,
            'age_group': '20대',
            'age': c['age'],
            'gender': 'f',
            'concept': c['concept'],
            'season': 'fw',
            'image': '/assets/lookbook/%s.jpg' % cid,
            'location': c['location'],
            'skirt_type': c['skirt_type'],
            'outfit_summary': c['outfit_summary'],
            'palette': palette,
            'tags': tags,
            'model_spec': p8.make_model_spec({'id': cid, 'age': c['age']}),
            'fit_notes': {'pros': c['fit_pros'], 'cons': c['fit_cons']},
            'style_note': c['style_note'],
            'items': items_ordered,
            'item_count': sum(1 for x in items_ordered.values() if x),
            'verified_count': verified_count,
            'notes': P9_NOTES,
        }
        assert look['item_count'] == 9 and all(items_ordered[k] for k in CORE + OPT5), cid
        cs = []
        hay = cid + ' ' + c['title']
        if re.search(r'daily|데일리|casual', hay, re.I): cs.append('daily')
        if re.search(r'minimal|미니멀', hay, re.I): cs.append('minimal')
        if re.search(r'business|비즈니스', hay, re.I): cs.append('business')
        if re.search(r'classic|클래식', hay, re.I): cs.append('classic')
        if re.search(r'gf[_\-]|여친룩', hay, re.I): cs.append('gf')
        if re.search(r'bf[_\-]|남친룩', hay, re.I): cs.append('bf')
        assert cs == [concept], (cid, c['title'], cs)
        new_looks.append(look)

        print('[%s] %s' % (cid, c['title']))
        print('   subtitle:', subtitle, '| palette:', palette)
        for slot, idx, arr in [('bottom', bidx, pool['bottom']), ('top', tidx, pool['top']), ('outer', oidx, pool['outer']),
                               ('shoes', sidx, pool['shoes']), ('bag', bgidx, pool['bag']), ('accessory', aidx, pool['accessory']),
                               ('sunglasses', sgidx, pool['sunglasses']), ('perfume', pfidx, pool['perfume']), ('belt', bldx, pool['belt'])]:
            it = items_ordered[slot]
            print('   %-10s [%2d] %s | %s (%s) %d원 | %s' % (slot, idx, arr[idx]['brand'], arr[idx]['model_name'], arr[idx]['color'], arr[idx]['est_price_krw'], it['note']))
        print('   tags:', tags)
        print()

    if DRY:
        print('DRY RUN — catalog not written')
        return

    assert len(new_looks) == 3
    order_ids = [l['id'] for l in new_looks] + [l['id'] for l in old_looks]
    assert len(order_ids) == 243 and len(set(order_ids)) == 243
    d['looks'] = new_looks + old_looks
    d['meta'] = update_meta(d, old_looks, new_looks)

    after_old = d['looks'][3:]
    assert _sha(after_old) == OLD240_SHA256 and after_old == old_looks
    # 기존 240 이미지 파일 무변경 재확인 (새 3장 제외)
    old_imgs = {fn: open(os.path.join(LB, fn), 'rb').read() for fn in sorted(os.listdir(LB)) if not fn.startswith('v10_')}
    assert len(old_imgs) == 240
    h = hashlib.sha256()
    for fn in sorted(old_imgs):
        h.update(fn.encode()); h.update(old_imgs[fn])
    assert h.hexdigest() == OLD240_IMGS_SHA256

    with open(CAT, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    st = d['meta']['stats']
    print('WROTE', CAT)
    print('looks', len(d['looks']), 'women', sum(1 for l in d['looks'] if l['gender'] == 'f'), 'men', sum(1 for l in d['looks'] if l['gender'] == 'm'))
    print('items', st)


def update_meta(d, old_looks, new_looks):
    items = [v for l in d['looks'] for v in l['items'].values() if v]
    m = d['meta']
    m['version'] = 'v5.1-phase9'
    m['updated_at'] = '2026-12-28'
    m['total_looks'] = len(d['looks'])
    m['stats'] = {
        'items_total': len(items),
        'items_with_url': sum(1 for v in items if v.get('product_url')),
        'links_verified_http200_or_content': sum(1 for v in items if v.get('link_verified')),
        'links_pdp_but_botblocked': sum(1 for v in items if v.get('product_url') and not v.get('link_verified')),
        'links_no_deeplink': sum(1 for v in items if not v.get('product_url')),
        'unique_products': len(set((v['brand'], v['model_name'], v.get('color')) for v in items)),
    }
    # lookbook_style: 기존 문구(중복된 Phase 8 조각은 1회로 정리) + Phase 9
    base = re.sub(r'\s*=\s*\d+ cuts\s*$', '', m['lookbook_style'])
    dup = ' + Phase 8 v8 100 cuts (2030 여성 5컨셉×20: daily·minimal·business·classic·gf · 서울 50여 지명 · 2026-12-27)'
    while base.count(dup) > 1:
        base = base.replace(dup, '', 1)
    m['lookbook_style'] = base + (' + Phase 9 v10 7등신·롱다리 3 cuts (20대 초반 여 22·23·24세 · '
                                  '연남동·한남동·성수동 · 2026-12-28) = 243 cuts')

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
        assert concepts_of(l) == [l['concept']], (l['id'], concepts_of(l))
    m['phase9'] = {
        'new_looks': [l['id'] for l in new_looks],
        'new_looks_count': 3,
        'added_at': '2026-12-28',
        'mode': 'prepend (기존 240룩 보존 · 신규 v10 3컷을 카탈로그 맨 앞 0~2번에 추가)',
        'concepts': {'v10_f_01_fresh_mini': 'gf (여친룩)', 'v10_f_02_chic_mermaid': 'gf (데이트 → 여친룩 필터)', 'v10_f_03_denim_street': 'daily'},
        'women_looks': sum(1 for l in d['looks'] if l['gender'] == 'f'),
        'men_looks': sum(1 for l in d['looks'] if l['gender'] == 'm'),
        'concept_matrix': {
            'f': {c: sum(1 for l in d['looks'] if l['gender'] == 'f' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'gf')},
            'm': {c: sum(1 for l in d['looks'] if l['gender'] == 'm' and c in concepts_of(l)) for c in ('daily', 'minimal', 'business', 'classic', 'bf')},
        },
        'age_matrix': {g: {a: sum(1 for l in d['looks'] if l['gender'] == g and l['age_group'] == a) for a in ('키즈', '10대', '20대', '30대', '40대+')} for g in ('f', 'm')},
        'search_keywords': ['7등신', '롱다리', '하이웨스트', '미니스커트', 'A라인', '트위드', '스퀘어넥', '골지 니트', '크롭 니트', '시스루 타이츠',
                            '머메이드', '미디스커트', '버건디', '힐 앵클부츠', '크로스백', '부츠컷', '데님', '랩 가디건', '블랙 벨트', '호보백', '스웨이드'],
        'location_keywords': ['연남동', '한남동', '성수동'],
        'source_images': 'downloads/lookbook_v10_7head/jpg/v10_f_01_fresh_mini.jpg · v10_f_02_chic_mermaid.jpg · v10_f_03_denim_street.jpg '
                         '(AI 생성 · manifest downloads/lookbook_v10_7head/manifest.json · comparison sheet downloads/yozmlook_v10_7head_sheet.png)',
        'image_spec': '800×1000 progressive JPEG · EXIF 0 · 178~188KB(≤190KB) · 무손실 단순 복사(copyfile) · 기본 7등신·롱다리(살짝 로우 3/4)',
        'product_pool': '기존 검증 243종 풀(catalog_v3.json 기존 240룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건. '
                        'p8 스마트 매칭(pick) 재사용, 자동 매칭이 다른 상품을 고른 3개 슬롯(v10_f_02 bottom·top·bag)만 OVERRIDE 고정. '
                        '아우터는 3컷 모두 미착용이라 레이어드용 추가 옵션으로 표기(기존 v7 방식). 이미지와 다른 점은 각 note에 솔직히 기재.',
        'freeze_note': '기존 240룩(이미지·제목·상품·엔트리)은 데이터 변경 0건 — 순서만 신규 3룩 뒤(3~242번)로 이동 · 기존 이미지 240장 무변경 · '
                       'old240 sha256 28edfb59357b4a136495a4089b5e5319192f057b7b2c899038a68775889c92f5 · old240 images sha256 53c9b02e80288925573087201458fb912ac9123dfe92c8a402fe2b1fb9d59cfd.',
    }
    return m


if __name__ == '__main__':
    main()
