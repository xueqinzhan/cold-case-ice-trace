# -*- coding: utf-8 -*-
"""国家一级保护动物科普图鉴 — 数据库层（schema + 幂等播种）。

基于「知识科普学习系统」模板改造：
  · LEVELS 改为保护认知阶梯 L0→L6
  · models 表改为 species 物种图鉴表（字段对齐「绘本图文科普册」小档案规范）
  · init_db 用 INSERT OR REPLACE 按显式 id 播种，纯加内容不丢自测进度
"""
import os
import sqlite3
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)

from seed_content import (CONCEPTS, TERMS, SPECIES, MYTHS, PATHS, QUIZ,
                          DATA_DISCLAIMER)  # noqa: E402

DB_PATH = os.path.join(BASE, "knowledge.db")

SCHEMA = """
CREATE TABLE IF NOT EXISTS concepts (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  level      TEXT NOT NULL,
  order_no   INTEGER NOT NULL,
  title      TEXT NOT NULL,
  summary    TEXT,
  detail     TEXT,
  analogy    TEXT,
  pitfall    TEXT,
  tags       TEXT,
  related    TEXT
);

CREATE TABLE IF NOT EXISTS terms (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  term_en    TEXT NOT NULL,
  term_cn    TEXT NOT NULL,
  abbr       TEXT,
  category   TEXT,
  definition TEXT,
  detail     TEXT,
  level      TEXT
);

CREATE TABLE IF NOT EXISTS species (
  id               INTEGER PRIMARY KEY AUTOINCREMENT,
  group_name       TEXT NOT NULL,   -- 类群：哺乳纲/鸟纲/爬行纲/鱼纲
  latin            TEXT,            -- 学名
  name             TEXT NOT NULL,   -- 中文名
  iucn             TEXT,            -- IUCN 等级
  list_year        TEXT,            -- 名录定级/调整年份
  size             TEXT,            -- 体型（体长/体重，带约数）
  distribution     TEXT,            -- 主要分布（口径化表述）
  habitat          TEXT,            -- 栖息环境
  diet             TEXT,            -- 食性
  reproduction     TEXT,            -- 繁殖特点
  population       TEXT,            -- 野外种群 + 来源/年份/口径
  threat           TEXT,            -- 主要威胁
  protection       TEXT,            -- 保护措施
  feature          TEXT,            -- 辨识特征（记忆句）
  cards            TEXT,            -- 看图认一认 4 格 JSON
  spec_confidence  TEXT,            -- reference / indicative
  notes            TEXT             -- 来源与说明
);

CREATE TABLE IF NOT EXISTS myths (
  id        INTEGER PRIMARY KEY AUTOINCREMENT,
  category  TEXT,
  title     TEXT NOT NULL,
  wrong     TEXT,
  right     TEXT,
  detail    TEXT
);

CREATE TABLE IF NOT EXISTS paths (
  id           INTEGER PRIMARY KEY AUTOINCREMENT,
  level        TEXT NOT NULL,
  name         TEXT NOT NULL,
  goal         TEXT,
  hours        REAL,
  concept_ids  TEXT,
  description  TEXT
);

CREATE TABLE IF NOT EXISTS quiz (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  level       TEXT,
  question    TEXT NOT NULL,
  options     TEXT NOT NULL,
  answer_idx  INTEGER NOT NULL,
  explanation TEXT,
  tags        TEXT
);

CREATE TABLE IF NOT EXISTS quiz_progress (
  id          INTEGER PRIMARY KEY AUTOINCREMENT,
  qid         INTEGER NOT NULL UNIQUE,
  correct_cnt INTEGER DEFAULT 0,
  wrong_cnt   INTEGER DEFAULT 0,
  last_at     TEXT
);

CREATE INDEX IF NOT EXISTS idx_concepts_level ON concepts(level);
CREATE INDEX IF NOT EXISTS idx_terms_cat ON terms(category);
CREATE INDEX IF NOT EXISTS idx_species_group ON species(group_name);
CREATE INDEX IF NOT EXISTS idx_quiz_level ON quiz(level);
"""

# 保护认知阶梯 L0→L6：(code, title, goal, color)
LEVELS = [
    ("L0", "认识名录", "搞懂「国家一级保护动物」是什么、名录怎么来", "#2E7D5B"),
    ("L1", "识别特征", "看得懂分类、形态与辨识要点", "#3B9A73"),
    ("L2", "栖息生态", "讲明白它们住哪、吃什么、如何繁殖", "#1F8A70"),
    ("L3", "濒危成因", "知道为什么濒危：栖息地、盗猎、气候", "#C87A2B"),
    ("L4", "读懂分级", "会读名录、IUCN、CITES 与数字口径", "#2B6E9E"),
    ("L5", "保护措施", "了解就地/迁地保护、法律与工程手段", "#5B6FC4"),
    ("L6", "公众参与", "能判断如何科学参与、不越界、不添乱", "#1F5E46"),
]


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(reset: bool = False):
    if reset and os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.executescript(SCHEMA)
    cur = conn.cursor()
    cur.executemany(
        "INSERT OR REPLACE INTO concepts "
        "(id, level, order_no, title, summary, detail, analogy, pitfall, tags, related) "
        "VALUES (?,?,?,?,?,?,?,?,?,?)", CONCEPTS)
    cur.executemany(
        "INSERT OR REPLACE INTO terms "
        "(id, term_en, term_cn, abbr, category, definition, detail, level) "
        "VALUES (?,?,?,?,?,?,?,?)", TERMS)
    cur.executemany(
        "INSERT OR REPLACE INTO species "
        "(id, group_name, latin, name, iucn, list_year, size, distribution, habitat, "
        " diet, reproduction, population, threat, protection, feature, cards, "
        " spec_confidence, notes) "
        "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", SPECIES)
    cur.executemany(
        "INSERT OR REPLACE INTO myths (id, category, title, wrong, right, detail) "
        "VALUES (?,?,?,?,?,?)", MYTHS)
    cur.executemany(
        "INSERT OR REPLACE INTO paths (id, level, name, goal, hours, concept_ids, description) "
        "VALUES (?,?,?,?,?,?,?)", PATHS)
    cur.executemany(
        "INSERT OR REPLACE INTO quiz (id, level, question, options, answer_idx, explanation, tags) "
        "VALUES (?,?,?,?,?,?,?)", QUIZ)
    conn.commit()
    counts = {t: cur.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
              for t in ("concepts", "terms", "species", "myths", "paths", "quiz")}
    conn.close()
    return counts


if __name__ == "__main__":
    import json
    print(json.dumps(init_db(reset="--reset" in sys.argv), ensure_ascii=False))
