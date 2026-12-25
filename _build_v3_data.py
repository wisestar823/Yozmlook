# -*- coding: utf-8 -*-
"""요즘룩 v3 데이터 빌드 도구 (1회성).
work/yozmlook_v3/catalog_v3.json + lookbook/*.jpg 를 사이트 자산으로 복사합니다.
- catalog_v3.json: image 경로를 work/yozmlook_v3/lookbook/x.jpg → /assets/lookbook/x.jpg 로 정규화
- lookbook JPG 16컷: 800×1000(4:5) 검증 후 assets/lookbook/ 에 복사, 구 v2 8컷은 삭제
"""
import json
import os
import shutil

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
WS = os.path.dirname(os.path.dirname(ROOT))
SRC = os.path.join(WS, "work", "yozmlook_v3")
DST_LB = os.path.join(ROOT, "assets", "lookbook")
DST_JSON = os.path.join(ROOT, "assets", "catalog_v3.json")

with open(os.path.join(SRC, "catalog_v3.json"), encoding="utf-8") as f:
    cat = json.load(f)

kept = set()
for look in cat["looks"]:
    lid = look["id"]
    fn = lid + ".jpg"
    kept.add(fn)
    src_img = os.path.join(SRC, "lookbook", fn)
    im = Image.open(src_img)
    assert im.size == (800, 1000), (fn, im.size)
    shutil.copyfile(src_img, os.path.join(DST_LB, fn))
    look["image"] = "/assets/lookbook/" + fn

for fn in os.listdir(DST_LB):
    if fn.lower().endswith(".jpg") and fn not in kept:
        os.remove(os.path.join(DST_LB, fn))
        print("removed old", fn)

with open(DST_JSON, "w", encoding="utf-8") as f:
    json.dump(cat, f, ensure_ascii=False, indent=1)

items = [v for l in cat["looks"] for v in l["items"].values() if v]
print("looks", len(cat["looks"]), "items", len(items), "with_url", sum(1 for v in items if v.get("product_url")))
print("lookbook files", len(os.listdir(DST_LB)))
