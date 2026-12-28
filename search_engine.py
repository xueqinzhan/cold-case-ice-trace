# -*- coding: utf-8 -*-
"""全站增量全文搜索引擎（主题无关）。

每次搜索实时扫描全部数据源（SQLite 6 张表）—— 天然增量：seed 更新后
重播种即进入搜索范围，无需建索引、无需迁移。
规则：多关键词 AND；英文词按词边界匹配；中文子串匹配；标题命中权重 > 正文命中。
"""
import json
import os
import re
import sqlite3

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "knowledge.db")

GROUPS = [
    ("species", "物种图鉴", "species"),
    ("concepts", "保护概念", "concepts"),
    ("terms", "术语", "terms"),
    ("myths", "常见误区", "myths"),
    ("paths", "学习路径", "paths"),
    ("quiz", "自测题", "quiz"),
]
GROUP_LABEL = {g[0]: g[1] for g in GROUPS}
GROUP_TAB = {g[0]: g[2] for g in GROUPS}


def _conn():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def build_units():
    units = []

    def add(group, kind, title, sub, text, act=""):
        units.append({"group": group, "kind": kind, "title": title or "",
                      "sub": sub or "", "text": text or "", "act": act})

    conn = _conn()
    try:
        for r in conn.execute("SELECT * FROM species"):
            txt = " ".join(str(r[k] or "") for k in
                           ("group_name", "latin", "name", "iucn", "list_year", "size",
                            "distribution", "habitat", "diet", "reproduction", "population",
                            "threat", "protection", "feature", "cards", "notes"))
            add("species", "物种", r["name"], f"{r['latin']} · {r['group_name']}", txt,
                f"openSpecies({r['id']})")
        for r in conn.execute("SELECT * FROM concepts"):
            add("concepts", "概念", r["title"], r["summary"],
                " ".join(str(r[k] or "") for k in ("summary", "detail", "analogy", "pitfall", "tags")),
                f"openConcept({r['id']})")
        for r in conn.execute("SELECT * FROM terms"):
            add("terms", "术语", f"{r['term_cn']} {r['term_en']} {r['abbr'] or ''}".strip(),
                r["definition"], " ".join(str(r[k] or "") for k in ("definition", "detail")),
                f"go('terms')")
        for r in conn.execute("SELECT * FROM myths"):
            add("myths", "误区", r["title"], r["right"],
                " ".join(str(r[k] or "") for k in ("wrong", "right", "detail")),
                f"go('myths')")
        for r in conn.execute("SELECT * FROM paths"):
            add("paths", "路径", r["name"], r["goal"],
                " ".join(str(r[k] or "") for k in ("goal", "description")),
                f"go('paths')")
        for r in conn.execute("SELECT * FROM quiz"):
            add("quiz", "题目", r["question"], r["explanation"],
                f"{r['question']} {r['explanation'] or ''} {r['tags'] or ''}",
                f"go('quiz')")
    finally:
        conn.close()
    return units


def _match(text, terms):
    low = text.lower()
    for t in terms:
        tl = t.lower()
        if re.fullmatch(r"[a-z0-9_./+-]+", tl):
            if not re.search(r"(?<![a-z0-9])" + re.escape(tl) + r"(?![a-z0-9])", low):
                return False
        else:
            if tl not in low:
                return False
    return True


def search(q, limit_per_group=30):
    q = (q or "").strip()
    if not q:
        return {"groups": [], "total": 0, "query": q}
    terms = q.split()
    units = build_units()
    buckets = {}
    for u in units:
        title_hit = _match(u["title"], terms)
        all_hit = title_hit or _match(u["sub"] + " " + u["text"], terms)
        if not all_hit:
            continue
        score = 2 if title_hit else 1
        buckets.setdefault(u["group"], []).append((score, u))

    groups, total = [], 0
    for key, label, tab in GROUPS:
        arr = buckets.get(key, [])
        if not arr:
            continue
        arr.sort(key=lambda x: -x[0])
        items = [{"title": u["title"], "sub": u["sub"], "kind": u["kind"], "act": u["act"]}
                 for _, u in arr[:limit_per_group]]
        groups.append({"key": key, "label": label, "tab": tab,
                       "items": items, "count": len(arr)})
        total += len(arr)
    return {"groups": groups, "total": total, "query": q}


if __name__ == "__main__":
    import sys
    print(json.dumps(search(" ".join(sys.argv[1:]) or "大熊猫"), ensure_ascii=False, indent=2)[:2000])
