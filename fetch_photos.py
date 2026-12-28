# -*- coding: utf-8 -*-
"""从 iNaturalist 抓取 12 个物种的 CC 授权真实野外照片 + 署名清单。

只取 research 级鉴定 + 明确 CC 许可（CC0 / CC BY / CC BY-SA）的照片，
逐张记录摄影者、许可、观测记录链接，供网站「图片来源与许可」展示。
"""
import json
import os
import re
import urllib.parse
import urllib.request
from PIL import Image

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "static", "species")
RAW = os.path.join(BASE, "static", "raw")
os.makedirs(OUT, exist_ok=True)
os.makedirs(RAW, exist_ok=True)

TAXA = {
    1: "Ailuropoda melanoleuca",
    2: "Panthera uncia",
    3: "Panthera tigris altaica",
    4: "Rhinopithecus roxellana",
    5: "Pantholops hodgsonii",
    6: "Elephas maximus",
    7: "Manis pentadactyla",
    8: "Nipponia nippon",
    9: "Grus japonensis",
    10: "Pavo muticus",
    11: "Alligator sinensis",
    12: "Acipenser sinensis",
}
ALLOWED = {"cc0", "cc-by", "cc-by-sa"}


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "AnimalAtlasEdu/1.0"})
    return urllib.request.urlopen(req, timeout=timeout).read()


def clean_attribution(s):
    s = re.sub(r"<[^>]+>", "", s or "")
    return s.strip()


def fetch_for(idx, taxon):
    params = urllib.parse.urlencode({
        "taxon_name": taxon, "photos": "true", "quality_grade": "research",
        "photo_license": "cc0,cc-by,cc-by-sa", "per_page": 15,
        "order_by": "votes", "order": "desc",
    })
    url = "https://api.inaturalist.org/v1/observations?" + params
    try:
        data = json.loads(get(url))
    except Exception as e:
        return None, f"API 失败: {e}"
    for o in data.get("results", []):
        for p in o.get("photos", []):
            lic = (p.get("license_code") or "").lower()
            if lic not in ALLOWED:
                continue
            img_url = p.get("url", "").replace("square", "large")
            if not img_url:
                continue
            try:
                raw = get(img_url, timeout=30)
                tmp = os.path.join(RAW, f"_tmp_{idx}.jpg")
                with open(tmp, "wb") as f:
                    f.write(raw)
                im = Image.open(tmp).convert("RGB")
                w, h = im.size
                if w < 400 or h < 300:
                    continue
                # 网站卡：居中裁成正方形偏横（4:3）以适配卡片与详情
                side = min(w, h)
                left = (w - side) // 2
                top = (h - side) // 2
                crop = im.crop((left, top, left + side, top + side))
                crop.resize((900, 900), Image.LANCZOS).save(
                    os.path.join(OUT, f"{idx}.png"), optimize=True)
                im.save(os.path.join(RAW, f"{idx}.jpg"), quality=92)
                os.remove(tmp)
                return {
                    "id": idx, "taxon": taxon,
                    "attribution": clean_attribution(p.get("attribution")),
                    "license": lic.upper(),
                    "observation_url": f"https://www.inaturalist.org/observations/{o['id']}",
                    "photo_url": img_url,
                }, None
            except Exception as e:
                continue
    return None, "未找到符合条件的 CC 照片"


if __name__ == "__main__":
    credits = []
    for idx in range(1, 13):
        rec, err = fetch_for(idx, TAXA[idx])
        if rec:
            credits.append(rec)
            print(f"OK   {idx:02d} {TAXA[idx]:30s} {rec['license']:10s} {rec['attribution'][:40]}")
        else:
            print(f"MISS {idx:02d} {TAXA[idx]:30s} {err}")
    with open(os.path.join(BASE, "photo_credits.json"), "w", encoding="utf-8") as f:
        json.dump(credits, f, ensure_ascii=False, indent=2)
    print("已保存署名清单:", len(credits), "张")
