#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요즘룩 Phase 14(v23 · 491룩) 카탈로그 빌더 — v12 20·30대 다양한 스타일 100컷 추가 (2026-12-28)

- 기존 391룩(이미지·제목·상품·엔트리)은 한 글자도 수정·삭제하지 않고 보존한다(순서 그대로 뒤로 밀림).
- downloads/lookbook_v12_2030/jpg/{cut_id}.jpg 100컷(20대 여 25 · 30대 여 25 · 20대 남 25 · 30대 남 25,
  5컨셉×5컷)을 v12_ prefix 룩으로 추가 → 카탈로그 맨 앞 0~99번(균형 라운드로빈 idx 1..5 × concept × group).
- v22 기준 유지: 상품 행은 AI 코디 이미지 기준 아이템명(search_desc) + 검색어(search_query) + 3종 검색 버튼용 데이터만.
  구 브랜드/모델명/가격은 데이터에만 남기고 화면에는 표시하지 않는다(v22 UI 그대로).
- 상품 풀: 기존 검증 풀(391룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건. 키즈·베이비 전용 상품 제외.
- 실행: python3 _build_p14_catalog.py [--dry] [--review]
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
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(ROOT))
MAN_PATH = os.path.join(WS, "downloads", "lookbook_v12_2030", "manifest.json")
IMG_SRC = os.path.join(WS, "downloads", "lookbook_v12_2030", "jpg")
CAT = os.path.join(ROOT, "assets", "catalog_v3.json")
LB = os.path.join(ROOT, "assets", "lookbook")

DRY = "--dry" in sys.argv
REVIEW = "--review" in sys.argv

OLD391_SHA256 = "4497a76d5016d2133e2db864f0cb171175ab183f44fc99326186386f375d9499"
OLD391_IMGS_SHA256 = "d164ad4bb8a42b1e86c6fb321a63fb37d16e819d1c9b68a4aacf533eafb92715"


def _load(name, fn):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, fn))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


p13 = _load("p13", "_build_p13_catalog.py")
p8 = p13.p8
v21 = _load("v21", "_build_v21_search.py")

CORE = ["outer", "top", "bottom", "shoes"]
OPT5 = ["accessory", "sunglasses", "bag", "perfume", "belt"]
ALL9 = CORE + OPT5

P14_NOTES = ("Phase 14 (v23 · v12 20·30대 다양한 스타일 100컷 · 2026-12-28) 룩 — AI 코디 이미지 기준 아이템명·검색어이며, "
             "상품 링크는 기존 검증 상품 풀을 재사용한 참고 데이터입니다. 실제 구매는 검색 결과에서 직접 고릅니다.")

CONCEPT_KR = p13.CONCEPT_KR
GENDER_FULL = p13.GENDER_FULL
GENDER_KR = p13.GENDER_KR
AGE_MODEL = p13.AGE_MODEL


def site_concept(manifest_concept, gender):
    if manifest_concept == "gf" and gender == "m":
        return "bf"
    return manifest_concept


def site_id(cut):
    return "v12_%s_%s_%02d" % (cut["group"], site_concept(cut["concept"], cut["gender"]), cut["idx"])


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


def nfc(s):
    return unicodedata.normalize("NFC", s)


# ── v12 설명 문자열 분류 (v11 p13 확장) ───────────────────────────────────────
SHOES_KW = p13.SHOES_KW + ("러닝화", "워크부츠", "트레킹")
OPT_WORD = re.compile(r"옥스퍼드")
BAG_KW = p13.BAG_KW + ("새첼", "브리프", "슬링백", "나일론 백")
ACC_KW = p13.ACC_KW + ("이어링", "타이", "넥타이")
OUTER_KW = p13.OUTER_KW + ("플리스", "쉘", "후디드")


def split_roles(desc):
    parts = [p.strip() for p in str(desc).split("·") if p.strip()]
    roles = {k: [] for k in ("outer", "top", "bottom", "shoes", "bag", "accessory", "eyewear", "belt", "tights")}
    for raw in parts:
        p = raw
        m = re.search(r"\(([^)]*안경[^)]*)\)", p)
        if m:
            roles["eyewear"].append(m.group(1).strip())
            p = re.sub(r"\s*\([^)]*안경[^)]*\)", "", p).strip()
        cleaned = p8.clean_parentheses(p)
        p_no_cut = cleaned.replace("부츠컷", "").replace("부츠 컷", "")
        if any(k in cleaned for k in ("타이츠", "스타킹")):
            roles["tights"].append(cleaned)
        elif any(k in p_no_cut for k in SHOES_KW) or ("옥스퍼드" in cleaned and "셔츠" not in cleaned):
            roles["shoes"].append(cleaned)
        elif "백" in cleaned or any(k in cleaned for k in BAG_KW):
            roles["bag"].append(cleaned)
        elif any(k in cleaned for k in ACC_KW):
            roles["accessory"].append(cleaned)
        elif "벨트" in cleaned:
            roles["belt"].append(cleaned)
        elif any(k in cleaned for k in ("스커트", "슬랙스", "팬츠", "치노", "바지")) or ("데님" in cleaned and not any(k in cleaned for k in ("자켓", "재킷", "코트", "셔츠", "트러커"))):
            roles["bottom"].append(cleaned)
        elif any(k in cleaned for k in OUTER_KW):
            roles["outer"].append(cleaned)
        else:
            roles["top"].append(cleaned)
    return roles


def make_cons(desc, gender):
    bits = []
    for kw, msg in p13.CON_CARE:
        if kw in desc and msg not in bits:
            bits.append(msg)
    if not bits:
        bits.append("실제 판매가·재고·배송 조건은 판매처에서 확인하세요.")
    if gender == "f":
        bits.append("니트·스커트는 정면·옷걸이 상태로 보관하면 실루엣이 오래 유지됩니다.")
    else:
        bits.append("셔츠·니트는 단독 세탁하고 옷걸이에 말려 형태를 잡아 주세요.")
    return " ".join(bits[:3])


TAG_EXTRA = ("하이웨스트", "크롭", "오버사이즈", "벨티드", "더블브레스티드", "터틀넥", "크루넥", "라운드넥", "케이블", "골지",
             "하프집", "후드집업", "집업", "트렌치", "맥코트", "오버코트", "싱글코트", "더블코트", "롱코트", "롱자켓",
             "블레이저", "가디건", "베스트", "원피스", "치노", "카고", "조거", "부츠컷", "스트레이트", "와이드", "테이퍼드",
             "슬림", "핀스트라이프", "스트라이프", "바시티", "트러커", "셔트", "필드", "트랙", "바람막이",
             "앵클부츠", "첼시부츠", "워크부츠", "컴뱃부츠", "로퍼", "더비", "스니커즈", "러닝화", "메리제인", "옥스퍼드",
             "크로스백", "숄더백", "토트백", "백팩", "브리프", "새첼", "슬링백", "메신저백", "미니백", "토트",
             "머플러", "이어링", "비니", "헤어핀", "스카프", "퀼팅", "패딩", "시어링", "무스탕", "플리스", "레더", "데님",
             "트위드", "코듀로이", "벨벳", "새틴", "스웨이드", "스웻셔츠", "블라우스", "셔츠", "니트", "가디건", "조끼")


def make_tags(cut, roles, concept_kr, place):
    desc = cut["description"]
    tags = []
    for kw in p13.TAG_SIL:
        if kw in desc and kw not in tags:
            tags.append(kw)
    for kw in p13.TAG_MAT:
        if kw in desc and kw not in tags:
            tags.append(kw)
    for kw in TAG_EXTRA:
        if kw in desc and kw not in tags:
            tags.append(kw)
    for slot in ("outer", "top", "bottom", "shoes", "bag", "accessory"):
        if roles.get(slot):
            t = p8.strip_color_prefix(roles[slot][0])
            t = re.sub(r"\s*\([^)]*\)", "", t).strip()
            if t and t not in tags and len(t) <= 18:
                tags.append(t)
    st = cut.get("style_tag")
    if st and st not in tags:
        tags.insert(0, st)
    if concept_kr not in tags:
        tags.append(concept_kr)
    if place not in tags:
        tags.append(place)
    out = []
    for t in tags:
        if t not in out:
            out.append(t)
    return out[:16]


def addon_desc(slot, prod):
    key = (slot, prod["model_name"], prod["color"])
    if key in v21.MANUAL_ADDON:
        return v21.MANUAL_ADDON[key]
    raise SystemExit("NO ADDON DESC: %s %s %s" % (slot, prod["brand"], prod["model_name"]))


def has_addon(slot, prod):
    return (slot, prod["model_name"], prod["color"]) in v21.MANUAL_ADDON


def pick_rot_filtered(slot, rot_list, usage, pool):
    lst = [i for i in rot_list if has_addon(slot, pool[slot][i])]
    if not lst:
        raise SystemExit("NO ADDON ROT for " + slot)
    lst_sorted = sorted(lst, key=lambda i: (usage[slot][i], rot_list.index(i)))
    i = lst_sorted[0]
    usage[slot][i] += 1
    return i


def build_look(cut, pool, attrs, usage, tights_idx):
    cid = site_id(cut)
    gender = cut["gender"]
    concept = site_concept(cut["concept"], gender)
    concept_kr = CONCEPT_KR[concept]
    desc = nfc(cut["description"])
    roles = split_roles(desc)
    if not roles["top"] and roles["outer"]:
        # 상의 없이 아우터(가디건·조끼·플리스 등)만 보인 컷 → 가장 안쪽(마지막) 아우터를 상의로, 바깥 아우터는 그대로
        roles["top"].append(roles["outer"].pop(1) if len(roles["outer"]) > 1 else roles["outer"].pop(0))
    assert len(roles["shoes"]) == 1, (cut["id"], roles)
    assert len(roles["bag"]) <= 1 and len(roles["accessory"]) <= 1 and len(roles["eyewear"]) <= 1, (cut["id"], roles)
    assert 1 <= len(roles["top"]) <= 2, (cut["id"], roles)
    assert 0 <= len(roles["outer"]) <= 2, (cut["id"], roles)
    dress = "원피스" in roles["top"][0]
    assert len(roles["bottom"]) == 1 or (len(roles["bottom"]) == 0 and dress), (cut["id"], roles)

    tops = roles["top"]
    if len(tops) == 2:
        mains = [t for t in tops if "레이어드" not in t]
        top_desc = mains[0] if mains else tops[0]
    else:
        top_desc = tops[0]
    outer_desc = roles["outer"][0] if roles["outer"] else None
    bottom_desc = roles["bottom"][0] if roles["bottom"] else None
    shoes_desc = roles["shoes"][0]
    bag_desc = roles["bag"][0] if roles["bag"] else None
    acc_desc = roles["accessory"][0] if roles["accessory"] else None
    eye_desc = roles["eyewear"][0] if roles["eyewear"] else None
    belt_desc = roles["belt"][0] if roles["belt"] else None

    items = {}
    qdescs = {}

    # ── 핵심 4종 ──
    if outer_desc:
        oidx = p13.pick("outer", outer_desc, attrs, usage, cid, gender)
        o = copy.deepcopy(pool["outer"][oidx])
        items["outer"] = (o, outer_desc, "image")
    else:
        oidx = pick_rot_filtered("outer", p13.OUTER_LAYER_ROT[gender][concept], usage, pool)
        o = copy.deepcopy(pool["outer"][oidx])
        items["outer"] = (o, addon_desc("outer", o), "addon")

    tidx = p13.pick("top", top_desc, attrs, usage, cid, gender)
    items["top"] = (copy.deepcopy(pool["top"][tidx]), top_desc, "image")

    if bottom_desc:
        bidx = p13.pick("bottom", bottom_desc, attrs, usage, cid, gender)
        b = copy.deepcopy(pool["bottom"][bidx])
        items["bottom"] = (b, bottom_desc, "image")
    else:
        b = copy.deepcopy(pool["bottom"][tights_idx])
        usage["bottom"][tights_idx] += 1
        items["bottom"] = (b, addon_desc("bottom", b), "addon")

    sidx = p13.pick("shoes", shoes_desc, attrs, usage, cid, gender)
    items["shoes"] = (copy.deepcopy(pool["shoes"][sidx]), shoes_desc, "image")

    # ── 선택 5종 ──
    if bag_desc:
        bgi = p13.pick("bag", bag_desc, attrs, usage, cid, gender)
        bg = copy.deepcopy(pool["bag"][bgi])
        items["bag"] = (bg, bag_desc, "image")
    else:
        bgi = pick_rot_filtered("bag", p13.ROT["bag"][gender][concept], usage, pool)
        bg = copy.deepcopy(pool["bag"][bgi])
        items["bag"] = (bg, addon_desc("bag", bg), "addon")

    if acc_desc:
        ai = p13.pick_acc(acc_desc, gender, usage, cid)
        ac = copy.deepcopy(pool["accessory"][ai])
        items["accessory"] = (ac, acc_desc, "image")
    else:
        ai = pick_rot_filtered("accessory", p13.ROT["accessory"][gender][concept], usage, pool)
        ac = copy.deepcopy(pool["accessory"][ai])
        items["accessory"] = (ac, addon_desc("accessory", ac), "addon")

    if eye_desc:
        sgi = pick_rot_filtered("sunglasses", p13.ROT["sunglasses"][gender][concept], usage, pool)
        items["sunglasses"] = (copy.deepcopy(pool["sunglasses"][sgi]), eye_desc, "image")
    else:
        sgi = pick_rot_filtered("sunglasses", p13.ROT["sunglasses"][gender][concept], usage, pool)
        sg = copy.deepcopy(pool["sunglasses"][sgi])
        items["sunglasses"] = (sg, addon_desc("sunglasses", sg), "addon")

    pfi = pick_rot_filtered("perfume", p13.ROT["perfume"][gender][concept], usage, pool)
    pf = copy.deepcopy(pool["perfume"][pfi])
    items["perfume"] = (pf, addon_desc("perfume", pf), "addon")

    if belt_desc:
        bli = pick_rot_filtered("belt", p13.ROT["belt"][gender], usage, pool)
        bl = copy.deepcopy(pool["belt"][bli])
        items["belt"] = (bl, belt_desc, "image")
    else:
        bli = pick_rot_filtered("belt", p13.ROT["belt"][gender], usage, pool)
        bl = copy.deepcopy(pool["belt"][bli])
        items["belt"] = (bl, addon_desc("belt", bl), "addon")

    gp = "여성" if gender == "f" else "남성"
    out_items = {}
    for k in ALL9:
        prod, d, stype = items[k]
        assert prod and d, (cid, k)
        prod["search_desc"] = d
        prod["search_query"] = gp + " " + d
        prod["search_type"] = stype
        prod["note"] = ("AI 이미지 기준 검색어: " if stype == "image" else "AI 이미지 미노출 추가 옵션 · 검색어: ") + d
        assert 5 <= len(prod["search_query"]) <= 40, (cid, k, prod["search_query"])
        assert prod["search_query"] not in qdescs, (cid, k, "dupe q", prod["search_query"])
        qdescs[prod["search_query"]] = k
        out_items[k] = prod

    age = int(cut["age"])
    age_group = cut["age_group"]
    place = cut["location"].split()[0]
    title = "%s %s · %s %s %s" % (age_group, GENDER_FULL[gender], place, p8.clean_parentheses(cut["title"]), concept_kr)
    palette = p13.make_palette(desc)
    subtitle = " · ".join(p[1] for p in palette)
    tags = make_tags(cut, roles, concept_kr, place)
    h, w, top, bottom = AGE_MODEL[(gender, 20 if age_group == "20대" else 30)]
    hh = int(hashlib.md5(cid.encode()).hexdigest(), 16)
    h2 = h + (hh % 3) - 1
    w2 = w + ((hh // 3) % 2)
    model_spec = "모델 기준 %dcm · %dkg · 상의 %s / 하의 %d" % (h2, w2, top, bottom)
    age_txt = "%d세" % age
    pros = ("%s 구성으로 %s에서 입기 좋은 %s %s의 %s 룩입니다. %s"
            % (cut["title"], cut["location"], age_txt, GENDER_KR[gender], concept_kr, p13.CONCEPT_SENTENCE[concept]))
    cons = make_cons(desc, gender)
    style_note = ("%s %s. %s에서 %s 차림의 %s 룩입니다."
                  % (age_txt, GENDER_KR[gender], cut["location"], desc, concept_kr))
    verified_count = sum(1 for v in out_items.values() if v and v.get("link_verified"))
    look = {
        "id": cid,
        "title": title,
        "subtitle": subtitle,
        "age_group": age_group,
        "age": age_txt,
        "gender": gender,
        "concept": concept,
        "season": "fw",
        "image": "/assets/lookbook/%s.jpg" % cid,
        "location": cut["location"],
        "outfit_summary": desc,
        "style_tag": cut.get("style_tag"),
        "palette": palette,
        "tags": tags,
        "model_spec": model_spec,
        "fit_notes": {"pros": pros, "cons": cons},
        "style_note": style_note,
        "items": out_items,
        "item_count": sum(1 for x in out_items.values() if x),
        "verified_count": verified_count,
        "notes": P14_NOTES,
    }
    hay = cid + " " + title
    cs = []
    if re.search(r"daily|데일리|casual", hay, re.I): cs.append("daily")
    if re.search(r"minimal|미니멀", hay, re.I): cs.append("minimal")
    if re.search(r"business|비즈니스", hay, re.I): cs.append("business")
    if re.search(r"classic|클래식", hay, re.I): cs.append("classic")
    if re.search(r"gf[_\-]|여친룩", hay, re.I): cs.append("gf")
    if re.search(r"bf[_\-]|남친룩", hay, re.I): cs.append("bf")
    assert cs == [concept], (cid, title, cs, concept)
    return look


def update_meta(m, all_looks, new_looks):
    items = [v for l in all_looks for v in l["items"].values() if v]
    m = dict(m)
    m["version"] = "v5.8-v23"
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
    m["lookbook_style"] = base + (" + Phase 14 v23 v12 20·30대 다양한 스타일 100 cuts (20대 여 25·30대 여 25·20대 남 25·30대 남 25 · "
                                  "5컨셉×5컷 · 스트릿·고프코어·프레피·올드머니·레더·시어링·무스탕·트렌치·맥코트·바시티·퀼팅·다운·데님온데님·카고·조거·플리츠·머메이드·새틴원피스 · 2026-12-28) = 491 cuts")
    agc = collections.Counter(l["age_group"] for l in all_looks)
    gc = collections.Counter(l["gender"] for l in all_looks)
    m["phase14"] = {
        "built_at": "2026-12-28",
        "mode": "prepend (기존 391룩 보존 — 순서 그대로 100~490번 · 신규 v12 20·30대 다양한 스타일 100컷을 맨 앞 0~99번에 배치)",
        "new_looks_count": len(new_looks),
        "women_looks": gc.get("f", 0),
        "men_looks": gc.get("m", 0),
        "age_group_after": {k: agc.get(k, 0) for k in ("키즈", "10대", "20대", "30대", "40대", "40대+")},
        "filter_20": agc.get("20대", 0),
        "filter_30": agc.get("30대", 0),
        "source_images": "downloads/lookbook_v12_2030/jpg/{cut_id}.jpg (100장 · 800×1000 progressive JPEG · EXIF 0 · 무손실 단순 복사)",
        "product_pool": "기존 검증 풀(391룩의 검증 상품)만 재사용 — 신규 URL·가짜 후기 0건. 키즈·베이비 전용 상품 제외. 원피스 단독 룩의 하의 슬롯은 추가 옵션(블랙 타이츠)으로 처리.",
        "freeze_note": "기존 391룩(이미지·제목·상품·엔트리)은 데이터 변경 0건 — old391 sha256 %s · old391 images sha256 %s." % (OLD391_SHA256, OLD391_IMGS_SHA256),
    }
    return m


def main():
    cat = json.load(open(CAT, encoding="utf-8"))
    old_looks = list(cat["looks"])
    assert len(old_looks) == 391, len(old_looks)
    assert not any(l["id"].startswith("v12_") for l in old_looks)
    assert _sha(old_looks) == OLD391_SHA256, ("old391 sha mismatch", _sha(old_looks))
    assert _dir_sha(LB) == OLD391_IMGS_SHA256, "old 391 lookbook images changed"

    pool = p13.build_pool(old_looks)
    attrs = p13.build_attr(pool)
    for s in ("outer", "top", "bottom", "shoes", "bag"):
        assert len(attrs[s]) == len(pool[s]), (s, len(attrs[s]), len(pool[s]))
    tights_idx = None
    for i, pr in enumerate(pool["bottom"]):
        if "타이즈" in pr["model_name"] and has_addon("bottom", pr):
            tights_idx = i
            break
    assert tights_idx is not None, "tights product not found in pool"

    man = json.load(open(MAN_PATH, encoding="utf-8"))
    cuts = man["cuts"]
    assert len(cuts) == 100 and len({c["id"] for c in cuts}) == 100
    by_key = {(c["group"], c["concept"], c["idx"]): c for c in cuts}
    ordered_cuts = []
    for idx in range(1, 6):
        for concept in ("daily", "minimal", "business", "classic", "gf"):
            for group in ("f20", "f30", "m20", "m30"):
                mc = ("bf" if (concept == "gf" and group.startswith("m")) else concept)
                ordered_cuts.append(by_key[(group, mc, idx)])
    assert len(ordered_cuts) == 100 and len({site_id(c) for c in ordered_cuts}) == 100

    usage = {k: collections.Counter() for k in ALL9}
    new_looks = []
    for c in ordered_cuts:
        look = build_look(c, pool, attrs, usage, tights_idx)
        new_looks.append(look)
        if REVIEW:
            print("[%s] %s" % (look["id"], look["title"]))
            print("   outfit:", look["outfit_summary"])
            for slot in ALL9:
                it = look["items"][slot]
                print("   %-10s %-34s | %s | %s (%s)" % (slot, it["search_desc"], it["search_type"], it["brand"][:22], it["model_name"][:44]))
            print("   tags:", look["tags"])

    if DRY:
        print("DRY RUN — catalog not written")
        print("usage:", {k: sum(v.values()) for k, v in usage.items()})
        return

    for c, look in zip(ordered_cuts, new_looks):
        src = os.path.join(IMG_SRC, c["id"] + ".jpg")
        dst = os.path.join(LB, look["id"] + ".jpg")
        assert os.path.exists(src), src
        shutil.copyfile(src, dst)

    d = dict(cat)
    d["looks"] = new_looks + old_looks
    assert len(d["looks"]) == 491 and len({l["id"] for l in d["looks"]}) == 491
    assert d["looks"][100:] == old_looks
    assert _dir_sha(LB, skip_prefix="v12_") == OLD391_IMGS_SHA256, "old 391 images changed"

    d["meta"] = update_meta(cat["meta"], d["looks"], new_looks)
    with open(CAT, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)

    st = d["meta"]["stats"]
    print("WROTE", CAT)
    print("looks", len(d["looks"]), "women", sum(1 for l in d["looks"] if l["gender"] == "f"), "men", sum(1 for l in d["looks"] if l["gender"] == "m"))
    print("items", st)
    print("order head:", [l["id"] for l in d["looks"][:10]])
    print("order 98..104:", [l["id"] for l in d["looks"][98:104]])


if __name__ == "__main__":
    main()
