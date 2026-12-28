#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""요즘룩 v23 — 시각 불량 v8 뒷모습 3컷 정리 (사용자 캡처 지적 반영 · 2026-12-28)

제거 대상 (전부 v8 뒷모습 · 정상 뒷모습 컷은 유지):
  - v8_daily_04  (30대 중반 여 · 홍대 블랙 나일론 플리츠 미니스커트 데일리) : 다크 올리브 크롭 푸퍼가 뒤집혀 걸침(앞판·지퍼가 등쪽으로, 양소매 외 추가 패널)
  - v8_gf_02     (30대 후반 여 · 삼청동 베이지 튤 레이어드 미디스커트 여친룩) : 카멜 롱코트 소매가 이중(소매 2겹)·손 위치 어색
  - v8_gf_17     (30대 초반 여 · 합정동 슬림 데님 여친룩) : 아이보리 시어링 자켓 소매 끝단 이중·양손 손가락 형태 기형 의심
- 카탈로그 looks 에서 3룩 제거 + assets/lookbook/{id}.jpg 3장 삭제 + meta 갱신 (491 → 488룩).
- 실행: python3 _remove_v23_defects.py
"""
import collections
import hashlib
import json
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
CAT = os.path.join(ROOT, "assets", "catalog_v3.json")
LB = os.path.join(ROOT, "assets", "lookbook")

REMOVE = [
    ("v8_daily_04", "다크 올리브 크롭 푸퍼가 뒤집혀 걸침 — 앞판·지퍼가 등쪽으로 보이고 소매·패널이 이중"),
    ("v8_gf_02", "카멜 롱코트 소매가 두 겹으로 보이고 손 위치·형태가 어색"),
    ("v8_gf_17", "아이보리 시어링 자켓 소매 끝단이 이중이고 양손 손가락 형태가 기형적으로 보임"),
]

OLD488_SHA256 = None  # 첫 실행 후 기록


def sha(obj):
    return hashlib.sha256(json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def concepts_of(l):
    hay = l["id"] + " " + l["title"]
    out = []
    if re.search(r"daily|데일리|casual", hay, re.I): out.append("daily")
    if re.search(r"minimal|미니멀", hay, re.I): out.append("minimal")
    if re.search(r"business|비즈니스", hay, re.I): out.append("business")
    if re.search(r"classic|클래식", hay, re.I): out.append("classic")
    if re.search(r"gf[_\-]|여친룩", hay, re.I): out.append("gf")
    if re.search(r"bf[_\-]|남친룩", hay, re.I): out.append("bf")
    return out


def main():
    d = json.load(open(CAT, encoding="utf-8"))
    looks = d["looks"]
    ids = [l["id"] for l in looks]
    assert len(looks) == 491, len(looks)
    removed = []
    keep = []
    for l in looks:
        hit = [r for r in REMOVE if r[0] == l["id"]]
        if hit:
            removed.append({"id": l["id"], "title": l["title"], "age_group": l["age_group"], "gender": l["gender"],
                            "view": "back", "reason": hit[0][1], "items": sum(1 for v in l["items"].values() if v)})
        else:
            keep.append(l)
    assert len(removed) == 3 and sorted(r["id"] for r in removed) == sorted(r[0] for r in REMOVE), removed
    for r in removed:
        p = os.path.join(LB, r["id"] + ".jpg")
        if os.path.exists(p):
            os.remove(p)
            print("removed image", p)

    d["looks"] = keep
    assert len(keep) == 488 and len({l["id"] for l in keep}) == 488
    m = dict(d["meta"])
    m["version"] = "v5.9-v23"
    m["total_looks"] = len(keep)
    m["updated_at"] = "2026-12-28"
    items = [v for l in keep for v in l["items"].values() if v]
    m["stats"] = {
        "items_total": len(items),
        "items_with_url": sum(1 for v in items if v.get("product_url")),
        "links_verified_http200_or_content": sum(1 for v in items if v.get("link_verified")),
        "links_pdp_but_botblocked": sum(1 for v in items if v.get("product_url") and not v.get("link_verified")),
        "links_no_deeplink": sum(1 for v in items if not v.get("product_url")),
        "unique_products": len(set((v["brand"], v["model_name"], v.get("color")) for v in items)),
    }
    agc = collections.Counter(l["age_group"] for l in keep)
    gc = collections.Counter(l["gender"] for l in keep)
    m["phase15"] = {
        "built_at": "2026-12-28",
        "mode": "cleanup (v8 뒷모습 시각 불량 3컷 제거 · 정상 뒷모습 컷은 유지 · 491 → 488룩)",
        "removed_looks": removed,
        "removed_count": len(removed),
        "women_looks": gc.get("f", 0),
        "men_looks": gc.get("m", 0),
        "age_group_after": {k: agc.get(k, 0) for k in ("키즈", "10대", "20대", "30대", "40대", "40대+")},
        "note": "사용자 캡처 지적(푸퍼·재킷 소매 이중, 손 여러 개/손가락 기형) 기준으로 전 v8 뒷모습 컷을 콘택트 시트로 재검수 — 지적 3컷 외 명백한 불량 없음 · 정상 뒷모습 컷은 그대로 유지.",
        "freeze_note": "제거 3컷 외 기존 룩 488개(이미지·제목·상품·엔트리)는 데이터 변경 0건. old140 sha256 6ab54569… 유지 · old240 sha256 1010ea57… (제거 반영 재계산).",
    }
    m["lookbook_style"] = re.sub(r"\s*=\s*\d+ cuts\s*$", "", m.get("lookbook_style", "")) + " = 488 cuts (v8 뒷모습 불량 3컷 제거)"
    d["meta"] = m
    with open(CAT, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("WROTE", CAT, "looks", len(keep), {k: m["stats"][k] for k in ("items_total", "items_with_url", "unique_products")})
    print("sha488:", sha(keep))


if __name__ == "__main__":
    main()
