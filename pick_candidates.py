# -*- coding: utf-8 -*-
"""为指定物种抓取多张候选 CC 照片并拼图，便于人工挑选主体清晰的照片。"""
import json
import os
import sys
import urllib.parse
import urllib.request
from PIL import Image, ImageDraw

BASE = os.path.dirname(os.path.abspath(__file__))
CAND = os.path.join(BASE, "static", "candidates")
os.makedirs(CAND, exist_ok=True)


def get(url, timeout=25):
    return urllib.request.urlopen(
        urllib.request.Request(url, headers={"User-Agent": "AnimalAtlasEdu/1.0"}),
        timeout=timeout).read()


def candidates(idx, taxon, grade="research", lic="cc0,cc-by,cc-by-sa", n=8):
    params = urllib.parse.urlencode({
        "taxon_name": taxon, "photos": "true", "quality_grade": grade,
        "photo_license": lic, "per_page": 40, "order_by": "votes", "order": "desc",
    })
    data = json.loads(get("https://api.inaturalist.org/v1/observations?" + params))
    out = []
    for o in data.get("results", []):
        for p in o.get("photos", []):
            if (p.get("license_code") or "").lower() not in set(lic.split(",")):
                continue
            u = p.get("url", "").replace("square", "medium")
            if not u:
                continue
            try:
                raw = get(u, timeout=25)
                fp = os.path.join(CAND, f"{idx}_{len(out)}.jpg")
                open(fp, "wb").write(raw)
                im = Image.open(fp).convert("RGB")
                if min(im.size) < 300:
                    continue
                out.append({"file": fp, "url": u.replace("medium", "large"),
                            "attr": p.get("attribution", ""),
                            "lic": p.get("license_code", ""),
                            "obs": o["id"]})
                if len(out) >= n:
                    return out
            except Exception:
                continue
    return out


if __name__ == "__main__":
    idx = int(sys.argv[1])
    taxon = sys.argv[2]
    grade = sys.argv[3] if len(sys.argv) > 3 else "research"
    lic = sys.argv[4] if len(sys.argv) > 4 else "cc0,cc-by,cc-by-sa"
    arr = candidates(idx, taxon, grade, lic)
    cols = 4
    rows = (len(arr) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 240, max(1, rows) * 240), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for j, a in enumerate(arr):
        im = Image.open(a["file"]).convert("RGB")
        side = min(im.size)
        im = im.crop(((im.width - side)//2, (im.height - side)//2,
                      (im.width - side)//2 + side, (im.height - side)//2 + side)).resize((240, 240))
        sheet.paste(im, ((j % cols) * 240, (j // cols) * 240))
        d.rectangle([(j % cols)*240, (j // cols)*240, (j % cols)*240+36, (j // cols)*240+28], fill=(200, 0, 0))
        d.text(((j % cols)*240+8, (j // cols)*240+6), str(j), fill=(255, 255, 255))
    sheet.save(os.path.join(CAND, f"sheet_{idx}.png"))
    json.dump(arr, open(os.path.join(CAND, f"meta_{idx}.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(idx, taxon, "候选数:", len(arr))
