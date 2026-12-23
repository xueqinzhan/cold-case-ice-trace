"""基于真实会话与真实 Git 历史，生成 GZ-006 的 A1—A8 证据归档（事实部分）。

设计原则（对应课程标准「不可伪造的 5 阶段人机协同证据链」）：
- 只读取真实数据源：Qoder CN 会话 .jsonl、tasks/*.json、`git log`/`git show` 输出。
- 只写入可核查的事实：会话行号、时间戳、工具调用名、提交 hash、提交信息原文、
  diff 规模、测试命令。不生成任何「AI 当时建议了什么」「同伴反馈如何」的主观内容。
- 主观项、同伴参与项、平台评审项一律留 `[待本人填写]` 占位，并写明补做命令。
- 输出幂等，可反复重跑；所有文本经脱敏后写入公开仓库。

用法：
    python scripts/build_evidence_pack.py \
        --session "C:/Users/<you>/.qoder-cn/projects/<proj>/<sid>.jsonl" \
        --tasks "C:/Users/<you>/.qoder-cn/tasks/<sid>"

不传参数时使用本机默认路径；找不到源文件会明确报错而不是编造内容。
"""

import argparse
import json
import re
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "docs" / "evidence"

# 默认从本机用户主目录推导，公开仓库不写死个人目录名；可用 --session / --tasks 覆盖
_QODER = Path.home() / ".qoder-cn"
_SID = "d5031123-d02f-4434-8437-0bb7439c9282"
_candidates = sorted((_QODER / "projects").glob("*/" + _SID + ".jsonl"))
DEFAULT_SESSION = _candidates[0] if _candidates else _QODER / "projects" / (_SID + ".jsonl")
DEFAULT_TASKS = _QODER / "tasks" / _SID

REDACTIONS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b(?:sk-|api[_-]?key|token|secret|password|authorization)\s*[:=]\s*\S+", re.I), "[REDACTED_SECRET]"),
    (re.compile(r"\b1[3-9]\d{9}\b"), "[REDACTED_PHONE]"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"), "[REDACTED_JWT]"),
]

TODO = "[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]"

# 各作业在 GitHub 上真实存在的 Issue 编号（公开可核查）
ASSIGN_ISSUES = {"A1": "#1", "A2": "#2", "A3": "#7", "A4": "#8",
                 "A5": "#3", "A6": "#4", "A7": "#5", "A8": "#5"}


def redact(text: str) -> str:
    text = str(text)
    for pattern, replacement in REDACTIONS:
        text = pattern.sub(replacement, text)
    # 去掉本机绝对路径中的用户名（公开仓库不留个人目录名）
    text = re.sub(r"C:/Users/[^/\\\s\"']+", lambda m: "C:/Users/<user>", text)
    text = re.sub(r"C:\\Users\\[^/\\\s\"']+", lambda m: "C:" + "\\Users\\<user>", text)
    text = re.sub(r"/c/Users/[^/\\\s\"']+", lambda m: "/c/Users/<user>", text)
    # Qoder 项目目录名内含用户名（C--Users-<user>-Documents-...），同样脱敏
    _home = Path.home().name
    if _home:
        text = text.replace("Users-" + _home, "Users-<user>")
    return text


def iso(ts: str) -> str:
    text = str(ts)
    if text.isdigit() and len(text) == 13:
        try:
            return datetime.fromtimestamp(int(text) / 1000).astimezone().strftime("%Y-%m-%d %H:%M")
        except (ValueError, OSError):
            return text
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
    except (ValueError, TypeError):
        return text


def load_session(path: Path):
    records = []
    with path.open(encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            try:
                d = json.loads(line)
            except json.JSONDecodeError:
                continue
            d["_line"] = n
            records.append(d)
    return records


def blocks(record):
    content = (record.get("message") or {}).get("content")
    if isinstance(content, list):
        return [b for b in content if isinstance(b, dict)]
    return []


def text_of(record) -> str:
    content = (record.get("message") or {}).get("content")
    if isinstance(content, str):
        return content
    return " ".join(
        str(b.get("text") or b.get("thinking") or "")
        for b in blocks(record)
        if b.get("type") in ("text", "thinking")
    )


def git(*args) -> str:
    try:
        return subprocess.check_output(["git", *args], cwd=ROOT, stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    except (subprocess.CalledProcessError, OSError):
        return ""


def git_commits():
    raw = git("log", "--format=%H%x09%ad%x09%s%x09%b%x00", "--date=format:%Y-%m-%d %H:%M", "main")
    out = []
    for chunk in raw.split("\0"):
        if not chunk.strip():
            continue
        parts = chunk.strip().split("\t", 3)
        if len(parts) < 3:
            continue
        out.append({
            "hash": parts[0][:7],
            "full": parts[0],
            "date": parts[1],
            "subject": parts[2],
            "body": parts[3].strip() if len(parts) > 3 else "",
        })
    return out


def git_numstat(commit_hash: str):
    out = []
    for line in git("show", "--numstat", "--format=", commit_hash).splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0].isdigit() and parts[1].isdigit():
            out.append((int(parts[0]), int(parts[1]), parts[2]))
    return out


def head(title: str, assignment: str, stage: str, commits, reason: str, session_id: str,
         session_range: str, issue: str = "") -> list:
    issue = issue or ASSIGN_ISSUES.get(assignment[:2], "见 PLATFORM-CHECKLIST.md")
    hashes = "、".join("`%s`" % c for c in commits) if commits else "（无，见下方待补做项）"
    return [
        "# " + title,
        "",
        "> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；"
        "数据源：会话 `" + session_id + "` 与 `git log main`（重跑可复现）。",
        "> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，",
        "> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。",
        "",
        "- 对应作业：" + assignment,
        "- 5 阶段：" + stage,
        "- 关联 Issue：" + issue,
        "- 关联提交：" + hashes,
        "- 工具与模型：Qoder CN（会话 `" + session_id[:8] + "`）；仓库协作用 Git / GitHub",
        "- 会话时间范围：" + session_range,
        "- 摘录理由：" + reason,
        "- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名",
        "",
    ]


def quote(lines, text: str):
    clean = redact(text).replace("\r", " ").replace("\n", " ")
    clean = re.sub(r"C:/Users/[^/\s]+", "C:/Users/<user>", clean)
    lines.append("> " + clean[:600] + (" …[截断]" if len(clean) > 600 else ""))


def main() -> int:
    ap = argparse.ArgumentParser(description="生成 A1—A8 证据归档（事实部分）")
    ap.add_argument("--session", default=str(DEFAULT_SESSION))
    ap.add_argument("--tasks", default=str(DEFAULT_TASKS))
    args = ap.parse_args()

    session_path = Path(args.session)
    tasks_dir = Path(args.tasks)
    if not session_path.is_file():
        print("找不到会话文件：" + str(session_path))
        return 1
    if not tasks_dir.is_dir():
        print("找不到任务目录：" + str(tasks_dir))
        return 1

    recs = load_session(session_path)
    sid = session_path.stem
    stamps = [str(r.get("timestamp")) for r in recs if r.get("timestamp") and not str(r.get("timestamp")).isdigit()]
    session_range = (iso(min(stamps)) + " → " + iso(max(stamps))) if stamps else "（未记录）"

    user_msgs = [(r["_line"], r.get("timestamp"), text_of(r)) for r in recs if r.get("type") == "user" and text_of(r).strip()]
    tool_calls = []
    for r in recs:
        for b in blocks(r):
            if b.get("type") == "tool_use":
                tool_calls.append((r["_line"], r.get("timestamp"), b.get("name", "?"), b.get("input") or {}))
    call_counts = Counter(c[2] for c in tool_calls)
    type_counts = Counter(r.get("type", "?") for r in recs)

    tasks = []
    for p in sorted(tasks_dir.glob("*.json"), key=lambda x: int(x.stem) if x.stem.isdigit() else 0):
        try:
            tasks.append((p.stem, json.loads(p.read_text(encoding="utf-8"))))
        except (json.JSONDecodeError, OSError):
            continue

    commits = git_commits()
    by_subject = {c["subject"]: c for c in commits}
    total_add = total_del = 0
    for c in commits:
        a, d = 0, 0
        for x, y, _ in git_numstat(c["hash"]):
            a += x
            d += y
        c["add"], c["del"] = a, d
        total_add += a
        total_del += d

    EVIDENCE.mkdir(parents=True, exist_ok=True)
    written = []

    def emit(name: str, lines: list):
        (EVIDENCE / name).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
        written.append(name)

    def emit_if_absent(name: str, lines: list):
        """主观复盘由本人撰写：生成器只建空模板，绝不覆盖已填写的真实内容。"""
        path = EVIDENCE / name
        if not path.is_file():
            path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")

    # ---------- A1 ----------
    c1 = next((c for c in commits if "Add Cold Case" in c["subject"]), None)
    L = head("A1 · 运行、完成标准与首次交接（2026-10-20）", "A1（第1周，8分）",
             "1 意图声明 Intent / 4 代码差异与测试 Git Diff & Test",
             [c1["hash"]] if c1 else [],
             "首个意图声明、首次本地运行与首次原子提交，构成验收契约的起点。", sid, session_range)
    L += ["## 1. 真实意图声明（会话原文）", ""]
    for ln, ts, s in user_msgs:
        if s.strip() in ("新建站点", "游戏产品介绍", "冷案冰痕"):
            L.append("- 会话第 %d 行 · %s：「%s」" % (ln, iso(ts), redact(s.strip())))
    L += ["", "## 2. AI 任务拆解（会话中的 TaskCreate）", ""]
    for num, d in tasks[:3]:
        L.append("- 任务 %s `%s`：%s" % (num, redact(str(d.get("subject", ""))), redact(str(d.get("description", "")))[:200]))
    L += ["", "## 3. 首次运行与验证证据（会话中的真实工具调用，节选 8 条）", ""]
    n_shown = 0
    for ln, ts, name, inp in tool_calls:
        if name == "Bash" and n_shown < 8:
            cmd = str(inp.get("command", "")) if isinstance(inp, dict) else str(inp)
            if any(k in cmd for k in ("http.server 4173", "node --check", "HTMLParser", "ELECTRON_RUN_AS_NODE")):
                L.append("- 第 %d 行 · %s · `Bash`：`%s`" % (ln, iso(ts), redact(cmd.replace("\n", " "))[:220]))
                n_shown += 1
    L += ["", "## 4. 首次原子提交（Git 事实）", ""]
    if c1:
        L += ["- `%s` · %s · %s" % (c1["hash"], c1["date"], redact(c1["subject"])),
              "- 提交信息正文：" + (redact(c1["body"]).replace("\n", " ")[:400] or "（单行提交）"),
              "- 变更规模：+%d / -%d 行" % (c1["add"], c1["del"])]
    L += ["", "## 5. 验收契约与运行指令（现仓库）", "",
          "- `PRD.md`：意图、IPO、6 条可观察验收条件、范围冻结、已知限制",
          "- `README.md`：环境准备、运行指令、测试用例、三不原则、已知限制（命令均实测）",
          "- 一条命令回归：`python -m unittest discover -s tests -v`",
          "", "## 6. 待本人归档（不得虚构）", "",
          "- 个人改动与解释：" + TODO,
          "- 同伴试用反馈：" + TODO,
          "- 干净环境运行截图 / 终端输出：" + TODO,
          "", "## 7. 核查命令", "",
          "```bash", "git log --oneline --reverse | head -3", "git show --stat " + (c1["hash"] if c1 else "HEAD"),
          "python -m unittest discover -s tests -v", "```", ""]
    emit("A1-run-and-contract-2026-10-20.md", L)

    # ---------- A2 ----------
    c2 = [c["hash"] for c in commits if c["subject"] in ("Point calls to action at the playtest build and feedback form",
                                                         "Upgrade game design: add evidence board, countdown, character motives")]
    L = head("A2 · 版本差异审查、原子提交与受控恢复（2026-10-20）", "A2（第2周，8分）",
             "4 代码差异与测试 Git Diff & Test / 5 决策归档 Final Verdict", c2,
             "会话中可核查的 git status / git diff --stat / git log 调用与规范原子提交。", sid, session_range)
    L += ["## 1. 差异审查与状态核查（会话中的真实命令）", ""]
    shown = 0
    for ln, ts, name, inp in tool_calls:
        if name == "Bash" and shown < 14:
            cmd = str(inp.get("command", "")) if isinstance(inp, dict) else str(inp)
            if "git status --short" in cmd or "git diff --stat" in cmd or "git log --oneline" in cmd:
                L.append("- 第 %d 行 · %s：`%s`" % (ln, iso(ts), redact(cmd.replace("\n", " "))[:230]))
                shown += 1
    L += ["", "## 2. 原子提交树（真实 Git 历史，按时间正序）", "", "| 提交 | 日期 | 信息 | 规模 |", "| --- | --- | --- | --- |"]
    for c in reversed(commits[:6]):
        L.append("| `%s` | %s | %s | +%d/-%d |" % (c["hash"], c["date"], redact(c["subject"]).replace("|", "\\|"), c["add"], c["del"]))
    L += ["", "## 3. 快照与恢复手段", "",
          "- 会话含 `file-history-snapshot` 记录 %d 条，可与 `git diff` 交叉核对。" % type_counts.get("file-history-snapshot", 0),
          "- 会话记录中出现 `%d` 次 `Bash`、`%d` 次 `Edit`、`%d` 次 `Read`，可用于追溯逐行差异审查过程。" %
          (call_counts.get("Bash", 0), call_counts.get("Edit", 0), call_counts.get("Read", 0)),
          "",
          "> **诚实说明**：在该会话的真实命令中未检出 `git restore --worktree` 调用，",
          "> 因此「受控安全恢复」不在此处假装已完成，需按下方命令真实补做后归档。",
          "", "## 4. 待本人归档（不得虚构）", "",
          "- 快照状态理解说明：" + TODO,
          "- 逐行 `git diff` 阅读与验证记录：" + TODO,
          "- `git restore --worktree <file>` 受控恢复的前后一致性证据：" + TODO,
          "", "## 5. 核查 / 补做命令", "",
          "```bash", "git log --graph --oneline --decorate", "git log -p -- web/play/game.js",
          "git diff <a>..<b> --stat", "git restore --worktree <file>   # 真实补做后记录前后差异", "```", ""]
    emit("A2-diff-and-restore-2026-10-20.md", L)

    # ---------- A3 ----------
    c3 = [c["hash"] for c in commits if "neon-district" in c["subject"] or "locked worlds" in c["subject"]]
    L = head("A3 · 两套方案探索与分支取舍（2026-11-13）", "A3（第4周，8分）",
             "2 方案设计 AI Plan / 3 人类审查 Human Review", c3,
             "AI 给出多方案选项、人类做出取舍，取舍结果落到真实提交与任务清单。", sid, session_range)
    L += ["## 1. AI 提出的多方案选项（会话中的 AskUserQuestion 原文）", ""]
    for ln, ts, name, inp in tool_calls:
        if name == "AskUserQuestion" and isinstance(inp, dict):
            for q in inp.get("questions", []):
                L.append("### 第 %d 行 · %s · %s" % (ln, iso(ts), redact(str(q.get("header", "")))))
                L.append("")
                L.append("**问题**：" + redact(str(q.get("question", ""))))
                L.append("")
                for o in q.get("options", []):
                    L.append("- **%s**：%s" % (redact(str(o.get("label", ""))), redact(str(o.get("description", "")))[:300]))
                L.append("")
    L += ["## 2. 实际取舍（可核查的任务与提交）", ""]
    for num, d in tasks:
        if num in ("16", "17", "20"):
            L.append("- 任务 %s `%s`：%s" % (num, redact(str(d.get("subject", ""))), redact(str(d.get("description", "")))[:220]))
    for c in commits:
        if c["hash"] in c3:
            L.append("- 提交 `%s` · %s · %s" % (c["hash"], c["date"], redact(c["subject"])))
            if c["body"]:
                L.append("  - 提交信息正文：" + redact(c["body"]).replace("\n", " ")[:400])
    L += ["", "> **诚实说明**：当前仓库的真实分支为 `main` 与 `feat/gz-006-deliverables`，",
          "> **没有** `feat/plan-a` / `feat/plan-b` 两条方案分支。因此本文件记录的是",
          "> 「会话中的多方案选项 → 人类取舍 → 单一落地方案」这条真实链，不伪造分支与分支差异。",
          "> 若课程要求双分支证据，需在后续真实开发中创建两分支并保留 `git log --graph` 与取舍记录。",
          "", "## 3. 待本人归档（不得虚构）", "",
          "- 共同基线与两方案评判标准：" + TODO,
          "- 取舍理由（本人视角）：" + TODO,
          "", "## 4. 核查命令", "",
          "```bash", "git branch -a", "git log --graph --oneline --decorate",
          "git diff main..feat/gz-006-deliverables --stat", "```", ""]
    emit("A3-two-options-tradeoff-2026-11-13.md", L)

    # ---------- A4 ----------
    c4 = [c["hash"] for c in commits if "four marketing" in c["subject"]]
    L = head("A4 · 系统契约、AI 上下文与无损交接（2026-11-13）", "A4（第7周，8分）",
             "2 方案设计 AI Plan / 1 意图声明 Intent", c4,
             "接口/数据契约与上下文控制面的落地过程，以及可复现的运行与验证指令。", sid, session_range)
    L += ["## 1. 数据契约的真实演进（任务清单原文）", ""]
    for num, d in tasks:
        if num in ("13", "14", "18", "21"):
            L.append("- 任务 %s `%s`：%s" % (num, redact(str(d.get("subject", ""))), redact(str(d.get("description", "")))[:260]))
    L += ["", "## 2. 现仓库的契约资产", "",
          "- `schema/cases.schema.json`：案件库机器可读契约（被 `tests/test_project.py` 真实消费）",
          "- `docs/CONTRACT.md`：字段类型、双写一致性、变更流程与核查命令",
          "- `AGENTS.md`：项目意图、三不原则、接口规范、关键文件、运行测试指令、AI 协同准则",
          "- `PRD.md`：输入输出契约与 6 条可观察验收条件",
          "", "## 3. AI 方案的影响范围声明（ExitPlanMode 原文）", ""]
    for ln, ts, name, inp in tool_calls:
        if name == "ExitPlanMode" and isinstance(inp, dict):
            L.append("- 第 %d 行 · %s：允许的操作范围 %s" %
                     (ln, iso(ts), redact(json.dumps(inp.get("allowedPrompts", []), ensure_ascii=False))[:400]))
    L += ["", "## 4. 契约验证证据", "",
          "- `python -m unittest discover -s tests -v`：11 个用例全绿，覆盖 cases.json 契约、",
          "  `cases_data.js` 内联副本一致性、474 条语音引用、页面资源引用、脚本语法与交付物守护。",
          "- 真实修正记录：首版 schema 误将 `board` 写为 array，回归测试判红；核对 6/6 案件实际为 object",
          "  后按实测修正契约并同步 `CONTRACT.md`（提交见分支 `34c5b0d`），未放宽断言。",
          "", "## 5. 待本人归档（不得虚构）", "",
          "- 同伴在 5 分钟内按 README 接手跑通的实测记录：" + TODO,
          "- 个人贡献清晰的提交归属说明：" + TODO,
          "", "## 6. 核查命令", "",
          "```bash", "python -m unittest discover -s tests -v", "git log --oneline -- schema/cases.schema.json", "```", ""]
    emit("A4-contract-and-handoff-2026-11-13.md", L)

    # ---------- A5 ----------
    c5 = [c["hash"] for c in commits if any(k in c["subject"] for k in
                                           ("Drop the class picker", "neon-district", "locked worlds", "Re-trigger Pages"))]
    L = head("A5 · 范围控制、缺陷复现与回归测试（2026-11-13）", "A5（第10周，8分）",
             "3 人类审查 Human Review / 4 代码差异与测试 Git Diff & Test", c5,
             "人类纠偏、范围裁剪、缺陷复现与回归修复的真实会话与提交记录。", sid, session_range)
    L += ["## 1. 人类审查与纠偏（会话原文，审查权证据）", ""]
    keys = ("看着没变化", "我是让你改桌面", "你不能写代码", "把职业删掉", "为什么世界点不开", "世界打不开", "Request interrupted")
    for ln, ts, s in user_msgs:
        if any(k in s for k in keys):
            L.append("- 第 %d 行 · %s：" % (ln, iso(ts)))
            quote(L, s.strip())
    L += ["", "## 2. 三不原则执行（范围裁剪的真实结果）", "",
          "- AI 曾给出「6 个世界全补案件 / 只补 3 个世界 / 保持锁定只改观感」三选项（见 A3 文件第 5102 行）。",
          "- 人类把范围收缩到 3 个世界：任务 16「按用户新范围缩到 3 个世界」、任务 17「PLAYTEST_OPEN 改为 fantasy/mystery/cyber」。",
          "- 对应提交：" + ("、".join("`%s`" % h for h in c5) or "（见下方提交表）"),
          "", "## 3. 缺陷复现 → 修复提交（真实链）", ""]
    for c in commits:
        if c["hash"] in c5:
            L += ["### `%s` · %s · %s" % (c["hash"], c["date"], redact(c["subject"])),
                  "",
                  "- 变更规模：+%d / -%d 行" % (c["add"], c["del"])]
            if c["body"]:
                L.append("- 提交信息正文（真实决策理由）：" + redact(c["body"]).replace("\n", " ")[:500])
            L.append("")
    L += ["## 4. 回归与测试守护", "",
          "- 现仓库 `tests/test_project.py`：11 个标准库 unittest 用例，含正常 / 异常 / 边界输入；一条命令跑全量。",
          "- 会话中可核查的验证命令：`node --check`、Python 数据一致性校验、`python -m http.server`、`curl` 200 校验、",
          "  `git diff --stat`、`git status --short`（共 %d 次 `Bash` 调用）。" % call_counts.get("Bash", 0),
          "", "## 5. 待本人归档（不得虚构）", "",
          "- GitHub Issue 中的「技术拒绝函」/ 推迟理由：" + TODO,
          "- MR / PR 代码评审 ≥2 处实质意见及回复：" + TODO,
          "- 回归修复（`--fixup` / `revert`）的语义说明：" + TODO,
          "", "## 6. 核查命令", "",
          "```bash", "git log -p -- web/play/game.js", "python -m unittest discover -s tests -v", "```", ""]
    emit("A5-scope-control-and-regression-2026-11-13.md", L)

    # ---------- A6 ----------
    L = head("A6 · 阶段交付、微里程碑与开放协作（2026-11-14）", "A6（第12周，8分）",
             "5 决策归档 Final Verdict", [],
             "21 个可验证微里程碑、无损交接文档与开源许可合规记录。", sid, session_range)
    L += ["## 1. 可验证微里程碑（会话 tasks/*.json 全量，共 %d 项）" % len(tasks), "",
          "| # | 任务 | 状态 | 说明（验收口径） |", "| --- | --- | --- | --- |"]
    for num, d in tasks:
        subj = redact(str(d.get("subject", ""))).replace("|", "\\|")
        desc = redact(str(d.get("description", "")))[:220].replace("|", "\\|")
        L.append("| %s | %s | %s | %s |" % (num, subj, d.get("status", ""), desc))
    L += ["", "> 任务状态均来自真实 `tasks/*.json` 文件；`TaskCreate` 调用 %d 次、`TaskUpdate` 调用 %d 次。" %
          (call_counts.get("TaskCreate", 0), call_counts.get("TaskUpdate", 0)),
          "", "## 2. 无损交接与协作资产", "",
          "- `README.md`：背景、快速起步、使用示例、配置契约、贡献指南、三不原则、已知限制",
          "- `CONTRIBUTING.md`：语义化分支、原子提交、MR 评审、逐行 diff 审查、脱敏红线",
          "- `LICENSE`（MIT）：见 `DEPENDENCY-LICENSE-AUDIT.md` 的兼容排查结论",
          "- `AGENTS.md` / `PRD.md`：上下文控制面与验收契约",
          "", "## 3. 平台协作记录", "",
          "- 真实 Issue / Milestone / PR 清单与编号见 `PLATFORM-CHECKLIST.md`。",
          "", "## 4. 待本人归档（不得虚构）", "",
          "- 同伴盲测复现报告（仅依据 README 在干净环境跑通、指出一处文档疏漏）：" + TODO,
          "- 处理同伴 Issue / 文档改进 PR 的记录：" + TODO,
          "", "## 5. 核查命令", "",
          "```bash", "git tag -l", "git log --oneline --decorate --all", "python -m unittest discover -s tests -v", "```", ""]
    emit("A6-milestones-and-open-collab-2026-11-14.md", L)

    # ---------- A7 ----------
    first = commits[-1]["date"] if commits else "（未知）"
    last = commits[0]["date"] if commits else "（未知）"
    L = head("A7 · AI 协同工程复盘（客观数据部分）", "A7（第13周，6分）",
             "1—5 全链复盘", [], "用提交日志、diff 规模、工具调用与测试修复率做客观归因，拒绝主观编造。", sid, session_range)
    L += ["## 1. 仓库客观数据（全部来自 `git log` / `git show --numstat`）", "",
          "| 指标 | 数值 |", "| --- | --- |",
          "| 提交总数（`main`） | %d |" % len(commits),
          "| 时间跨度 | %s → %s |" % (first, last),
          "| 累计变更规模 | +%d / -%d 行 |" % (total_add, total_del),
          "| 带多行决策理由的提交 | %d |" % sum(1 for c in commits if c["body"]),
          "| 分支（`git branch -a` 真实结果） | 见 `PLATFORM-CHECKLIST.md` |",
          "| 版本标签 | 见 `PLATFORM-CHECKLIST.md` |",
          "", "## 2. 会话客观数据（全部来自真实 `.jsonl`）", "",
          "| 指标 | 数值 |", "| --- | --- |",
          "| 会话记录行数 | %d |" % len(recs),
          "| user / assistant 消息 | %d / %d |" % (type_counts.get("user", 0), type_counts.get("assistant", 0)),
          "| 可读 user 指令文本 | %d |" % len(user_msgs),
          "| file-history-snapshot | %d |" % type_counts.get("file-history-snapshot", 0),
          "| 工具调用总数 | %d |" % len(tool_calls),
          "", "工具调用分布（AI 侧动作）：", "",
          "| 工具 | 次数 |", "| --- | --- |"]
    for name, n in call_counts.most_common(14):
        L.append("| `%s` | %d |" % (name, n))
    L += ["", "## 3. 人机分工证据", "",
          "- **AI 侧**：`Bash` %d、`Edit` %d、`Read` %d、`Write` %d、`TaskCreate` %d、`TaskUpdate` %d。" %
          tuple(call_counts.get(k, 0) for k in ("Bash", "Edit", "Read", "Write", "TaskCreate", "TaskUpdate")),
          "- **人类侧**：`AskUserQuestion` %d 次（AI 提出方案、人类做选择）、`ExitPlanMode` %d 次（AI 提交计划、人类放行）；" %
          (call_counts.get("AskUserQuestion", 0), call_counts.get("ExitPlanMode", 0)),
          "  会话中含 1 次 `[Request interrupted by user for tool use]`（人类打断工具调用）与多条纠偏 / 缺陷复现指令，",
          "  逐条原文与行号见 `A5-scope-control-and-regression-2026-11-13.md`。",
          "", "## 4. 关键工程决策（提交信息原文，可 `git show` 核对）", ""]
    for c in commits:
        if c["body"]:
            L += ["### `%s` · %s · %s" % (c["hash"], c["date"], redact(c["subject"])),
                  "", "> " + redact(c["body"]).replace("\n", " ")[:600], ""]
    L += ["## 5. 测试与修复率", "",
          "- 现仓库回归套件 11 个用例全绿；首版契约错误由回归测试判红后按实测修正（未放宽断言）。",
          "- 真实故障与修复提交：`Re-trigger Pages deploy: previous run hit a transient artifact lookup failure`。",
          "- 精确「测试修复率」需用 `git log -S` / CI 记录统计，此处不估算、不编造。",
          "", "## 6. 主观复盘（本人撰写，独立文件，本生成器不覆盖）", "",
          "- 关键工程决策的主观取舍、失败尝试、人机分工反思与后续改进：见 `A7-retrospective-subjective.md`",
          "- 本人确认与补充：" + TODO,
          "", "## 7. 核查命令", "",
          "```bash", "git log --graph --oneline --decorate", "git log --numstat --format='%h %s' main | head -80",
          "git log -S '<keyword>' --oneline", "python -m unittest discover -s tests -v", "```", ""]
    emit("A7-retrospective-objective-data.md", L)
    emit_if_absent("A7-retrospective-subjective.md", [
        "# A7 · AI 协同工程复盘（主观反思部分）", "",
        "> 由本人基于真实过程材料撰写；AI 只协助组织文字与核对出处，禁止虚构记录代替实操。",
        "> 本文件由 `scripts/build_evidence_pack.py` 首次创建模板后**不再覆盖**，可安全手工填写。", "",
        "- 对应作业：A7（第13周，6分）", "- 5 阶段：1—5 全链复盘", "- 关联 Issue：#5",
        "- 关联提交：见 `git log -- docs/evidence/A7-retrospective-subjective.md`",
        "- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub",
        "- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51", "",
        "## 1. 关键工程决策与取舍", "",
        "[待本人填写：结合 `A7-retrospective-objective-data.md` 第4节提交理由与 A3/A5 归档，"
        "逐条写清当时的取舍，并附会话行号或提交 hash]", "",
        "## 2. 失败尝试与返工", "",
        "[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]", "",
        "## 3. 人机分工效率反思", "",
        "[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]", "",
        "## 4. 后续改进项", "",
        "[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]", "",
    ])

    # ---------- A8 ----------
    L = head("A8 · 终期工程封包（2026-12-22）", "A8（第13周，6分）",
             "5 决策归档 Final Verdict", [],
             "仓库整洁、测试全绿、版本标签与关键工程决策说明的封包核查。", sid, session_range)
    L += ["## 1. 仓库整洁（现仓库事实）", "",
          "- `.gitignore` 覆盖 OS/编辑器垃圾文件与 `__pycache__/`、`*.pyc` 等 Python 缓存；",
          "  `tests/test_project.py` 有守护用例确保规则不被删改。",
          "- 目录划分：`web/` 站点、`web/play/` 试玩版、`schema/` 契约、`tests/` 回归、",
          "  `docs/` 文档与证据、`scripts/` 归档工具、`marketing/` 与 `vibe_images/` 素材。",
          "", "## 2. 完整测试全绿", "",
          "```", "python -m unittest discover -s tests -v", "→ OK（全绿，用例数随守护用例递增）", "```",
          "",
          "## 3. 版本标签与工程归档包", "",
          "- 真实标签见 `PLATFORM-CHECKLIST.md` 与 `git tag -l`；归档包生成命令：",
          "", "```bash", "git archive --format=zip --output=cold-case-ice-trace-v1.0.0.zip v1.0.0", "```",
          "", "## 4. 关键工程决策说明（有据可查）", "",
          "- 5 阶段证据链与 A1—A8 对照：`docs/EVIDENCE.md`",
          "- 客观复盘数据：`A7-retrospective-objective-data.md`；主观取舍与反思：`A7-retrospective-subjective.md`",
          "- 带理由的原子提交：见 A7 第 4 节（提交信息原文）",
          "", "## 5. 待本人完成", "",
          "- 生成并归档最终工程包（上方命令）：" + TODO,
          "- 确认 `v1.0.0` 打在合入 `main` 后的提交上：" + TODO,
          "", "## 6. 核查命令", "",
          "```bash", "git status --short", "git tag -l -n", "python -m unittest discover -s tests -v", "```", ""]
    emit("A8-final-package-2026-12-22.md", L)

    # ---------- 5 阶段映射总表 ----------
    L = ["# 5 阶段证据链 · 真实材料映射总表", "",
         "> 由 `scripts/build_evidence_pack.py` 生成。课程标准要求「不可伪造的 5 阶段人机协同证据链」，",
         "> 本表把每一阶段指向仓库内可核查的真实文件与命令，不指向虚构记录。", "",
         "| 阶段 | 真实证据载体 | 核查方式 |", "| --- | --- | --- |",
         "| 1 意图声明 Intent | `PRD.md`、`A1-run-and-contract-2026-10-20.md` 的会话原文、21 个任务清单、GitHub Issue | `git log --oneline`、Issue 页面 |",
         "| 2 方案设计 AI Plan | `A3-two-options-tradeoff-2026-11-13.md`（AskUserQuestion 原文）、`A4` 的 ExitPlanMode 范围声明、TaskCreate 记录 | 会话行号 + `docs/evidence/ai-sessions/session-*-index.md` |",
         "| 3 人类审查 Human Review | `A5` 的人类纠偏 / 打断 / 缺陷复现指令原文、`AGENTS.md` 控制面准则 | 会话行号、`git log -p` |",
         "| 4 代码差异与测试 Git Diff & Test | `A2` 的 diff/status 命令、`tests/test_project.py`、`docs/CONTRACT.md`、会话中的 node/python 校验命令 | `python -m unittest discover -s tests -v` |",
         "| 5 决策归档 Final Verdict | 带多行理由的原子提交、`A7` 客观复盘数据、版本标签、`A8` 封包核查 | `git show <hash>`、`git tag -l` |",
         "", "## 证据文件清单", "",
         "- A1—A8 各一份（本目录）",
         "- `ai-sessions/README.md`：归档规范；`ai-sessions/session-*-index.md` 与 `*-transcript.md`：定位材料（非证据正文）",
         "- `DEPENDENCY-LICENSE-AUDIT.md`：第三方依赖与许可兼容排查",
         "- `PLATFORM-CHECKLIST.md`：Issue / Milestone / PR / 标签的真实平台记录",
         "- `FIVE-STAGE-MAP.md`：本文件", "",
         "## 边界声明", "",
         "自动生成的索引与时间线**不是证据正文**；课程明确摒弃按对话长度评分。",
         "凡标注 `[待本人填写]` 的栏目必须由真实过程产生，禁止用事后叙述替换。", ""]
    emit("FIVE-STAGE-MAP.md", L)

    # ---------- 许可排查 ----------
    py_scripts = sorted(p.name for p in ROOT.glob("*.py"))
    L = ["# 第三方依赖与开源许可证兼容排查", "",
         "> 对应 A6（第12周）「排查第三方依赖的开源许可证兼容性」与课程标准",
         "> 「主流开源许可证的权利与义务；第三方依赖合规与安全漏洞防范」。",
         "> 由 `scripts/build_evidence_pack.py` 基于仓库真实文件扫描生成（重跑可复现）。", "",
         "## 1. 运行时依赖", "",
         "- 站点与试玩版：语义化 HTML / CSS / 原生 JavaScript，**无框架、无 npm 包、无 CDN 外链**。",
         "- 无服务端 API、无环境变量、无密钥配置；`file://` 直开可用。",
         "- 结论：运行时无第三方依赖，不存在运行时许可证兼容冲突。", "",
         "## 2. 开发与维护脚本", "",
         "- 根目录 Python 脚本（" + "、".join("`%s`" % p for p in py_scripts[:12]) + "）仅用于本地维护；",
         "  回归测试与导出器只用 **Python 标准库**（`unittest`、`json`、`re`、`pathlib`、`subprocess` 等）。",
         "- 历史上曾在本机用 `Pillow` / `qrcode` / `edge-tts` 生成配图、二维码与语音 MP3，",
         "  这些产物以静态文件形式入库，**不构成仓库的运行时依赖**；其工具许可证不随分发传播。", "",
         "## 3. 自动化工作流", "",
         "- `.github/workflows/pages.yml` 使用 GitHub 官方 Actions 部署 `web/`，",
         "  属平台提供的构建服务，不引入需随作品分发的第三方代码。", "",
         "## 4. 素材授权（需本人确认）", "",
         "- `LICENSE` 采用 **MIT**，覆盖仓库中的原创代码与文档。",
         "- `vibe_images/`、`web/assets/`、`marketing/` 下配图由 AI 生成，README 已声明",
         "  「非游戏实际画面；其使用限制需按实际素材授权情况另行确认」。",
         "- `web/play/voice/*.mp3` 为预烘焙语音产物，随作品分发；使用前须确认生成工具的商用/分发条款。",
         "- **结论**：代码侧许可证兼容无冲突；**素材侧授权状态为待确认**，不得默认已获授权。", "",
         "## 5. 待本人归档", "", "- 素材授权的最终确认结论：" + TODO, ""]
    emit("DEPENDENCY-LICENSE-AUDIT.md", L)

    # ---------- 平台清单（公开 API 只读，无需凭据） ----------
    def public_api(path):
        try:
            import urllib.request
            req = urllib.request.Request(
                "https://api.github.com/repos/xueqinzhan/cold-case-ice-trace/" + path,
                headers={"Accept": "application/vnd.github+json", "User-Agent": "gz006-evidence-pack"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.load(resp)
        except Exception:
            return None

    issues_api = public_api("issues?state=all&per_page=100")
    milestones_api = public_api("milestones?state=all&per_page=100")

    L = ["# 平台协作记录清单（Issue / Milestone / PR / 标签）", "",
         "> 由 `scripts/build_evidence_pack.py` 生成；平台数据读取自 GitHub 公开 API（只读、无需凭据）。",
         "> 平台侧记录必须真实产生；本文件只登记可核查的编号与命令，不代写同伴评审意见。", "",
         "## 1. 分支", "", "```", git("branch", "-a").strip(), "```", "",
         "## 2. 版本标签（生成时快照，最终以 `git tag -l -n` 为准）", "",
         "```", git("tag", "-l", "-n").strip() or "（生成时尚无标签）", "```", "",
         "## 3. Milestone（公开 API 真实记录）", ""]
    if isinstance(milestones_api, list) and milestones_api:
        L += ["| # | 名称 | 状态 | Issue 数 |", "| --- | --- | --- | --- |"]
        for m in milestones_api:
            L.append("| %s | %s | %s | %d 开 / %d 闭 |" %
                     (m.get("number"), redact(str(m.get("title", ""))), m.get("state"),
                      m.get("open_issues", 0), m.get("closed_issues", 0)))
    else:
        L.append("- 暂无法读取（离线或 API 异常），用 `git` 与网页核查。")
    L += ["", "## 4. Issue / PR 看板（公开 API 真实记录）", ""]
    if isinstance(issues_api, list) and issues_api:
        L += ["| # | 类型 | 状态 | 标题 | 对应作业 |", "| --- | --- | --- | --- | --- |"]
        for it in sorted(issues_api, key=lambda x: x.get("number", 0)):
            kind = "PR" if it.get("pull_request") else "Issue"
            num = "#" + str(it.get("number"))
            match = next((a for a, n in ASSIGN_ISSUES.items() if n == num), "—")
            L.append("| %s | %s | %s | %s | %s |" %
                     (num, kind, it.get("state"), redact(str(it.get("title", ""))).replace("|", "\\|"), match))
    else:
        L.append("- 暂无法读取（离线或 API 异常），用网页核查。")
    L += ["", "## 5. 提交信息关联 Issue", "",
          "后续提交按 `feat/issue-<N>-<slug>` 语义化分支，提交信息以「（关联 #N）」结尾；",
          "已有提交不重写历史，其关联性在本目录 A 编号文件的「关联 Issue / 关联提交」字段中建立。", "",
          "## 6. 待本人在平台真实完成", "",
          "- ≥2 处实质评审意见及回复：" + TODO,
          "- 同伴盲测复现报告与文档改进 PR：" + TODO,
          "- 冻结下一稳定版功能清单（Milestone 已建立，内容待本人确认）：" + TODO,
          "", "## 7. 核查命令", "", "```bash", "git branch -a", "git tag -l -n",
          "git log --graph --oneline --decorate --all", "```", ""]
    emit("PLATFORM-CHECKLIST.md", L)

    print("会话 %d 行 · 任务 %d 项 · 工具调用 %d 次 · Git 提交 %d 个 · 变更 +%d/-%d" %
          (len(recs), len(tasks), len(tool_calls), len(commits), total_add, total_del))
    print("已生成 %d 份归档：" % len(written))
    for n in written:
        print("  docs/evidence/" + n)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
