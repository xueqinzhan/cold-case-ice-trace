"""Qoder CN / 通义灵码体系会话记录归档导出器（课程证据辅助）。

把本地 `.jsonl` 会话与 `tasks/*.json` 任务清单，转成可归档、可核查的
Markdown 材料，用于把 AI 对话映射到 GZ-006 的 5 阶段证据链与 A1—A8。

重要原则：
- 只读源文件，不修改任何 IDE 数据。
- 课程明确「摒弃按对话长度评价」「所有作业证据由平时 Git 过程自然产生」，
  因此脚本产出的是**索引与精简时间线**，不是可直接充当证据的全量转储；
  证据正文需人工摘录关键决策片段，与 git diff / 测试输出 / 提交 hash 关联。
- 导出时自动脱敏（邮箱、密钥、手机号、JWT）。GitHub 公开仓库尤其注意。

用法：
    python scripts/export_qoder_session.py \
        --session "C:/Users/<you>/.qoder-cn/projects/<project>/<session-id>.jsonl" \
        --tasks "C:/Users/<you>/.qoder-cn/tasks/<session-id>" \
        --out docs/evidence/ai-sessions

常用筛选：
    --keyword "分支" --from 2026-11-01 --to 2026-11-14 --max 200
    --include-tools        # 同时输出工具调用摘要（默认省略，避免体积膨胀）
"""

import argparse
import json
import re
from datetime import datetime
from pathlib import Path

REDACTIONS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b(?:sk-|api[_-]?key|token|secret|password|authorization)\s*[:=]\s*\S+", re.I), "[REDACTED_SECRET]"),
    (re.compile(r"\b1[3-9]\d{9}\b"), "[REDACTED_PHONE]"),
    (re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"), "[REDACTED_JWT]"),
]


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
    if text.isdigit() and len(text) == 13:  # runtime-config 等记录使用毫秒 epoch
        return epoch_ms(text)
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
    except (ValueError, TypeError):
        return text


def epoch_ms(v) -> str:
    try:
        return datetime.fromtimestamp(int(v) / 1000).astimezone().strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError, OSError):
        return str(v)


def text_blocks(message: dict, include_tools: bool):
    """从 message.content 中抽取可读文本块。"""
    content = (message or {}).get("content")
    if isinstance(content, str):
        return [("text", content)]
    blocks = []
    for item in content or []:
        if not isinstance(item, dict):
            continue
        kind = item.get("type")
        if kind == "text":
            blocks.append(("text", item.get("text", "")))
        elif kind == "thinking":
            blocks.append(("thinking", item.get("thinking", "")))
        elif include_tools and kind == "tool_use":
            blocks.append(("tool_use", str(item.get("name", "")) + " " + str(item.get("input", ""))[:200]))
        elif include_tools and kind == "tool_result":
            blocks.append(("tool_result", str(item.get("content", ""))[:200]))
    return blocks


def clip(text: str, limit: int) -> str:
    text = redact(str(text)).replace("\r", " ").replace("\n", " ")
    return (text[:limit] + " …[截断]") if len(text) > limit else text


def load_tasks(tasks_dir: Path):
    if not tasks_dir.is_dir():
        return []
    out = []
    for p in sorted(tasks_dir.glob("*.json"), key=lambda x: int(x.stem) if x.stem.isdigit() else 0):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
            out.append((p.stem, d))
        except (json.JSONDecodeError, OSError):
            continue
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="导出 Qoder CN 会话索引与精简时间线")
    ap.add_argument("--session", required=True, help="会话 .jsonl 路径")
    ap.add_argument("--tasks", default="", help="tasks/<session-id> 目录（可选）")
    ap.add_argument("--out", default="docs/evidence/ai-sessions", help="输出目录")
    ap.add_argument("--keyword", default="", help="仅保留含该关键词的消息")
    ap.add_argument("--from", dest="date_from", default="", help="起始日期 YYYY-MM-DD")
    ap.add_argument("--to", dest="date_to", default="", help="结束日期 YYYY-MM-DD")
    ap.add_argument("--max", dest="max_messages", type=int, default=200, help="最多输出消息条数")
    ap.add_argument("--clip", type=int, default=500, help="单条文本截断字符数")
    ap.add_argument("--include-tools", action="store_true", help="包含工具调用摘要")
    args = ap.parse_args()

    src = Path(args.session)
    if not src.is_file():
        print("找不到会话文件：" + str(src))
        return 1
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    sid = src.stem

    records = []
    with src.open(encoding="utf-8") as f:
        for line in f:
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    counts = {}
    for r in records:
        t = r.get("type", "?")
        counts[t] = counts.get(t, 0) + 1

    messages = [r for r in records if r.get("type") in ("user", "assistant")]
    messages.sort(key=lambda r: str(r.get("timestamp", "")))
    if args.date_from:
        messages = [r for r in messages if str(r.get("timestamp", ""))[:10] >= args.date_from]
    if args.date_to:
        messages = [r for r in messages if str(r.get("timestamp", ""))[:10] <= args.date_to]
    if args.keyword:
        messages = [r for r in messages if args.keyword in json.dumps(r.get("message", {}), ensure_ascii=False)]
    total_matched = len(messages)
    messages = messages[: args.max_messages]

    branches = sorted({str(r.get("gitBranch")) for r in records if r.get("gitBranch")})
    first_ts = min((str(r.get("timestamp")) for r in records if r.get("timestamp")), default="")
    last_ts = max((str(r.get("timestamp")) for r in records if r.get("timestamp")), default="")

    tasks = load_tasks(Path(args.tasks)) if args.tasks else []
    index_lines = [
        "# 会话索引 · " + sid,
        "",
        "> 由 `scripts/export_qoder_session.py` 只读导出，生成时间：" + datetime.now().astimezone().isoformat(timespec="seconds"),
        "> 源文件：`" + redact(str(src)) + "`",
        "> **本文件不是作业证据正文**：课程不按对话长度评分。证据正文须人工摘录关键决策片段，",
        "> 与 `git diff`、测试输出、提交 hash 关联后按 `docs/evidence/ai-sessions/README.md` 归档。",
        "",
        "- 时间范围：" + iso(first_ts) + " → " + iso(last_ts),
        "- 源文件体量：" + str(src.stat().st_size) + " 字节 · " + str(len(records)) + " 行",
        "- user / assistant 消息：" + str(counts.get("user", 0)) + " / " + str(counts.get("assistant", 0)),
        "- 文件历史快照：" + str(counts.get("file-history-snapshot", 0)),
        "- 关联分支：" + (", ".join("`" + b + "`" for b in branches) or "（未记录）"),
        "- 任务数：" + str(len(tasks)),
        "",
        "## 任务清单（意图声明 / 可验收微里程碑）",
        "",
        "| # | 任务 | 状态 | 说明 |",
        "| --- | --- | --- | --- |",
    ]
    for num, d in tasks:
        subj = clip(d.get("subject", ""), 120).replace("|", "\\|")
        desc = clip(d.get("description", ""), 200).replace("|", "\\|")
        index_lines.append("| %s | %s | %s | %s |" % (num, subj, d.get("status", ""), desc))
    if not tasks:
        index_lines.append("| — | （未提供 --tasks） | — | — |")
    index_lines += [
        "",
        "## 时间线文件",
        "",
        "`session-" + sid[:8] + "-transcript.md`：精简消息时间线（可用 `--keyword` / `--from` / `--to` 筛选）。",
        "",
    ]
    (out_dir / ("session-" + sid[:8] + "-index.md")).write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    tl = [
        "# 会话精简时间线 · " + sid,
        "",
        "> 自动生成，仅供归档定位与证据摘录；不是证据正文。已脱敏，文本按 `--clip` 截断。",
        "> 筛选条件：" + (args.keyword or "无关键词") + " · " + (args.date_from or "不限") + " → " + (args.date_to or "不限"),
        "> 命中 " + str(total_matched) + " 条，本次输出 " + str(len(messages)) + " 条（上限 " + str(args.max_messages) + "）。",
        "",
    ]
    for r in messages:
        role = r.get("type")
        ts = iso(r.get("timestamp"))
        branch = str(r.get("gitBranch") or "")
        pieces = [clip(v, args.clip) for k, v in text_blocks(r.get("message", {}), args.include_tools) if v.strip()]
        if not pieces:
            continue
        tl += ["### " + ts + " · " + role + (" · `" + branch + "`" if branch else ""), ""]
        for kind, piece in zip([k for k, v in text_blocks(r.get("message", {}), args.include_tools) if v.strip()], pieces):
            tl.append(("**%s** " % kind if kind != "text" else "") + "> " + piece.replace("\n", " "))
            tl.append(">")
        tl.append("")
    (out_dir / ("session-" + sid[:8] + "-transcript.md")).write_text("\n".join(tl) + "\n", encoding="utf-8")

    print("已生成：")
    print("  " + str(out_dir / ("session-" + sid[:8] + "-index.md")))
    print("  " + str(out_dir / ("session-" + sid[:8] + "-transcript.md")))
    print("会话行数 %d，命中消息 %d，输出 %d，任务 %d" % (len(records), total_matched, len(messages), len(tasks)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
