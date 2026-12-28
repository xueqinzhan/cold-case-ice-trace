# -*- coding: utf-8 -*-
"""国家一级保护动物科普图鉴 — 服务端。

设计原则（沿用知识科普学习系统）：
  · 只读为主，仅自测进度（quiz_progress）可写
  · 派生数据（对比差异、学习进度、mastered）在 API 层计算，不入库
  · 不生成任何推算/估算型种群数值；口径化的文字说明随数据一起返回
"""
import json
import os
import sqlite3
from datetime import datetime

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse

try:
    from db import DB_PATH, LEVELS, get_conn
    from seed_content import DATA_DISCLAIMER
except ImportError:  # pragma: no cover
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from db import DB_PATH, LEVELS, get_conn
    from seed_content import DATA_DISCLAIMER

BASE = os.path.dirname(os.path.abspath(__file__))
app = FastAPI(title="国家一级保护动物科普图鉴")


def _load_credits():
    p = os.path.join(BASE, "photo_credits.json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return {c["id"]: c for c in json.load(f)}
    return {}


PHOTO_CREDITS = _load_credits()


def query_all(sql, args=()):
    conn = get_conn()
    try:
        return [dict(r) for r in conn.execute(sql, args).fetchall()]
    finally:
        conn.close()


def query_one(sql, args=()):
    conn = get_conn()
    try:
        row = conn.execute(sql, args).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def write_sql(sql, args=()):
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.execute(sql, args)
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def ensure_db():
    if not os.path.exists(DB_PATH):
        from db import init_db
        init_db(reset=False)
        return
    if query_one("SELECT COUNT(*) c FROM concepts")["c"] == 0:
        from db import init_db
        init_db(reset=False)


@app.on_event("startup")
def on_startup():
    ensure_db()


# ── 物种图鉴字段定义（对比页逐字段展示，不做「越大越好」优劣判定） ──
SPECIES_FIELDS = [
    ("group_name", "类群"), ("latin", "学名"), ("iucn", "IUCN 等级"),
    ("list_year", "名录级别"), ("size", "体型"), ("distribution", "主要分布"),
    ("habitat", "栖息环境"), ("diet", "食性"), ("reproduction", "繁殖特点"),
    ("population", "野外种群（含口径）"), ("threat", "主要威胁"),
    ("protection", "保护措施"), ("feature", "辨识特征"),
    ("spec_confidence", "数据等级"), ("notes", "来源与说明"),
]
MASTER_N = 2


def _species_decoded(row):
    r = dict(row)
    try:
        r["cards"] = json.loads(r.get("cards") or "[]")
    except Exception:
        r["cards"] = []
    cr = PHOTO_CREDITS.get(r["id"])
    r["photo_credit"] = cr
    return r


# ═══════════════════════════════════════════════════════════════
# 元信息 / 概览
# ═══════════════════════════════════════════════════════════════
@app.get("/api/levels")
def api_levels():
    lv = query_all("SELECT level, COUNT(*) n FROM concepts GROUP BY level")
    lmap = {r["level"]: r["n"] for r in lv}
    return {"levels": [
        {"level": c, "title": t, "goal": g, "color": col, "concept_count": lmap.get(c, 0)}
        for (c, t, g, col) in LEVELS
    ]}


@app.get("/api/overview")
def api_overview():
    def c(t):
        return query_one(f"SELECT COUNT(*) c FROM {t}")["c"]
    lv = query_all("SELECT level, COUNT(*) n FROM concepts GROUP BY level")
    return {
        "counts": {"concepts": c("concepts"), "terms": c("terms"), "species": c("species"),
                   "myths": c("myths"), "paths": c("paths"), "quiz": c("quiz")},
        "levels": [{"level": l, "title": t, "goal": g, "color": col,
                    "concept_count": next((r["n"] for r in lv if r["level"] == l), 0)}
                   for (l, t, g, col) in LEVELS],
        "groups": [r["group_name"] for r in query_all(
            "SELECT group_name, COUNT(*) n FROM species GROUP BY group_name ORDER BY n DESC")],
        "disclaimer": DATA_DISCLAIMER,
    }


# ═══════════════════════════════════════════════════════════════
# 概念
# ═══════════════════════════════════════════════════════════════
@app.get("/api/concepts")
def api_concepts(level: str = None, q: str = None):
    sql = ("SELECT id, level, order_no, title, summary, detail, analogy, pitfall, tags, related "
           "FROM concepts")
    cond, args = [], []
    if level:
        cond.append("level = ?"); args.append(level)
    if q:
        cond.append("(title LIKE ? OR summary LIKE ? OR detail LIKE ? OR tags LIKE ?)")
        args += [f"%{q}%"] * 4
    if cond:
        sql += " WHERE " + " AND ".join(cond)
    sql += " ORDER BY level, order_no"
    rows = query_all(sql, args)
    for r in rows:
        r["tags"] = [x for x in (r.get("tags") or "").split(",") if x]
        r["related"] = [int(x) for x in (r.get("related") or "").split(",") if x]
    return {"items": rows}


@app.get("/api/concepts/{cid}")
def api_concept(cid: int):
    row = query_one("SELECT * FROM concepts WHERE id = ?", (cid,))
    if not row:
        raise HTTPException(404, "概念不存在")
    row["tags"] = [x for x in (row.get("tags") or "").split(",") if x]
    row["related"] = [int(x) for x in (row.get("related") or "").split(",") if x]
    return row


# ═══════════════════════════════════════════════════════════════
# 术语
# ═══════════════════════════════════════════════════════════════
@app.get("/api/terms")
def api_terms(category: str = None, q: str = None):
    sql = "SELECT * FROM terms"
    cond, args = [], []
    if category:
        cond.append("category = ?"); args.append(category)
    if q:
        cond.append("(term_en LIKE ? OR term_cn LIKE ? OR abbr LIKE ? OR definition LIKE ?)")
        args += [f"%{q}%"] * 4
    if cond:
        sql += " WHERE " + " AND ".join(cond)
    sql += " ORDER BY id"
    return {"items": query_all(sql, args),
            "categories": [r["category"] for r in query_all(
                "SELECT category, COUNT(*) n FROM terms GROUP BY category ORDER BY n DESC")]}


# ═══════════════════════════════════════════════════════════════
# 物种图鉴 + 横向对比（差异在 API 层算，不入库；不做优劣判定）
# ═══════════════════════════════════════════════════════════════
@app.get("/api/species")
def api_species(group: str = None, q: str = None):
    sql = "SELECT * FROM species"
    cond, args = [], []
    if group:
        cond.append("group_name = ?"); args.append(group)
    if q:
        cond.append("(name LIKE ? OR latin LIKE ? OR distribution LIKE ? OR feature LIKE ? OR notes LIKE ?)")
        args += [f"%{q}%"] * 5
    if cond:
        sql += " WHERE " + " AND ".join(cond)
    sql += " ORDER BY id"
    return {"items": [_species_decoded(r) for r in query_all(sql, args)],
            "groups": [r["group_name"] for r in query_all(
                "SELECT group_name, COUNT(*) n FROM species GROUP BY group_name ORDER BY n DESC")],
            "fields": SPECIES_FIELDS,
            "disclaimer": DATA_DISCLAIMER}


@app.get("/api/species/compare")
def api_compare(ids: str = ""):
    """对比最多 3 个物种，逐字段展示差异。物种之间不做「优劣」判定。"""
    id_list = [int(x) for x in ids.split(",") if x.strip().isdigit()][:3]
    if len(id_list) < 2:
        raise HTTPException(400, "至少选择 2 个物种进行对比")
    ph = ",".join("?" * len(id_list))
    items = [_species_decoded(r) for r in query_all(f"SELECT * FROM species WHERE id IN ({ph})", id_list)]
    if len(items) != len(id_list):
        raise HTTPException(404, "部分物种不存在")
    rows = []
    for key, label in SPECIES_FIELDS:
        vals = [it.get(key) for it in items]
        diff = len(set(vals)) > 1
        rows.append({"key": key, "label": label, "values": vals, "diff": diff})
    return {"items": items, "rows": rows, "disclaimer": DATA_DISCLAIMER,
            "tip": "物种之间不存在「优劣」或「越大越好」，本表只呈现逐字段差异；种群数字务必连同口径一起读。"}


@app.get("/api/species/{sid}")
def api_species_one(sid: int):
    row = query_one("SELECT * FROM species WHERE id = ?", (sid,))
    if not row:
        raise HTTPException(404, "物种不存在")
    return _species_decoded(row)


# ═══════════════════════════════════════════════════════════════
# 误区 / 学习路径（进度在 API 层算）
# ═══════════════════════════════════════════════════════════════
@app.get("/api/myths")
def api_myths(category: str = None):
    sql = "SELECT * FROM myths"
    args = []
    if category:
        sql += " WHERE category = ?"; args.append(category)
    sql += " ORDER BY id"
    return {"items": query_all(sql, args),
            "categories": [r["category"] for r in query_all(
                "SELECT category, COUNT(*) n FROM myths GROUP BY category ORDER BY n DESC")]}


@app.get("/api/paths")
def api_paths():
    rows = query_all("SELECT * FROM paths ORDER BY id")
    done = {r["qid"] for r in query_all(
        f"SELECT qid FROM quiz_progress WHERE correct_cnt >= {MASTER_N}")}
    quiz = query_all("SELECT id, level FROM quiz")
    for r in rows:
        ids = [int(x) for x in (r.get("concept_ids") or "").split(",") if x]
        r["concept_ids"] = ids
        r["concept_count"] = len(ids)
        ends = [x.strip() for x in r["level"].split("-")]
        try:
            lo, hi = int(ends[0][1:]), int(ends[-1][1:])
            lv_prefixes = [f"L{i}" for i in range(lo, hi + 1)]
        except (ValueError, IndexError):
            lv_prefixes = ends
        qs = [q for q in quiz if any(q["level"] == p for p in lv_prefixes)]
        r["quiz_total"] = len(qs)
        r["quiz_done"] = len([q for q in qs if q["id"] in done])
        r["progress"] = round(r["quiz_done"] / r["quiz_total"] * 100) if r["quiz_total"] else 0
    return {"items": rows}


# ═══════════════════════════════════════════════════════════════
# 自测（唯一可写：quiz_progress）
# ═══════════════════════════════════════════════════════════════
@app.get("/api/quiz")
def api_quiz(level: str = None):
    sql = "SELECT id, level, question, options, answer_idx, explanation, tags FROM quiz"
    args = []
    if level:
        sql += " WHERE level = ?"; args.append(level)
    sql += " ORDER BY id"
    rows = query_all(sql, args)
    prog = {r["qid"]: r for r in query_all(
        "SELECT qid, correct_cnt, wrong_cnt FROM quiz_progress")}
    for r in rows:
        r["options"] = json.loads(r["options"])
        p = prog.get(r["id"])
        r["correct_cnt"] = p["correct_cnt"] if p else 0
        r["wrong_cnt"] = p["wrong_cnt"] if p else 0
        r["mastered"] = (p["correct_cnt"] >= MASTER_N) if p else False
    return {"items": rows,
            "levels": [r["level"] for r in query_all(
                "SELECT level, COUNT(*) n FROM quiz GROUP BY level ORDER BY level")],
            "mastered_total": len([r for r in rows if r["mastered"]])}


@app.post("/api/quiz/answer")
async def api_quiz_answer(request: Request):
    body = await request.json()
    qid = int(body.get("qid", 0))
    pick = body.get("pick")
    row = query_one("SELECT answer_idx FROM quiz WHERE id = ?", (qid,))
    if not row:
        raise HTTPException(404, "题目不存在")
    ok = (pick == row["answer_idx"])
    now = datetime.now().isoformat(timespec="seconds")
    conn = sqlite3.connect(DB_PATH)
    try:
        p = conn.execute("SELECT correct_cnt, wrong_cnt FROM quiz_progress WHERE qid = ?",
                         (qid,)).fetchone()
        if p:
            cc, wc = p[0] + (1 if ok else 0), p[1] + (0 if ok else 1)
            conn.execute("UPDATE quiz_progress SET correct_cnt=?, wrong_cnt=?, last_at=? WHERE qid=?",
                         (cc, wc, now, qid))
        else:
            cc, wc = (1, 0) if ok else (0, 1)
            conn.execute("INSERT INTO quiz_progress (qid, correct_cnt, wrong_cnt, last_at) "
                         "VALUES (?,?,?,?)", (qid, cc, wc, now))
        conn.commit()
    finally:
        conn.close()
    return {"correct": ok, "correct_cnt": cc, "wrong_cnt": wc,
            "mastered": cc >= MASTER_N, "answer_idx": row["answer_idx"]}


@app.post("/api/quiz/reset")
async def api_quiz_reset():
    write_sql("DELETE FROM quiz_progress")
    return {"ok": True}


# ═══════════════════════════════════════════════════════════════
# 全站搜索
# ═══════════════════════════════════════════════════════════════
@app.get("/api/search")
def api_search(q: str = ""):
    try:
        from search_engine import search
        return search(q)
    except Exception:  # pragma: no cover
        q = (q or "").strip()
        if not q:
            return {"groups": [], "total": 0}
        like = f"%{q}%"
        items = query_all(
            "SELECT id, title, summary FROM concepts "
            "WHERE title LIKE ? OR summary LIKE ? OR detail LIKE ?", (like, like, like))
        return {"groups": [{"key": "concepts", "label": "概念", "tab": "concepts",
                            "items": [{"title": i["title"], "sub": i["summary"],
                                       "act": f"openConcept({i['id']})"} for i in items],
                            "count": len(items)}] if items else [],
                "total": len(items)}


# ═══════════════════════════════════════════════════════════════
# 静态资源 + 单页入口
# ═══════════════════════════════════════════════════════════════
@app.get("/static/alpine3.min.js", include_in_schema=False)
def alpine3_js():
    return FileResponse(os.path.join(BASE, "alpine3.min.js"),
                        media_type="application/javascript")


@app.get("/static/{fpath:path}", include_in_schema=False)
def static_file(fpath: str):
    root = os.path.normpath(os.path.join(BASE, "static"))
    path = os.path.normpath(os.path.join(root, fpath))
    if not path.startswith(root + os.sep) or not os.path.isfile(path):
        raise HTTPException(404, "文件不存在")
    return FileResponse(path)


@app.get("/api/credits")
def api_credits():
    return {"items": sorted(PHOTO_CREDITS.values(), key=lambda c: c["id"])}


@app.get("/", response_class=HTMLResponse)
def index():
    with open(os.path.join(BASE, "index.html"), encoding="utf-8") as f:
        return f.read()
