#!/usr/bin/env bash
# 知识科普系统 · 直接启动（前台）。改 Python 代码后先按 SKILL.md §6 坑4 清旧进程再起。
cd "$(dirname "$0")" || exit 1
PORT="${PORT:-8099}"
python3 -m uvicorn app:app --host 0.0.0.0 --port "$PORT" >> server.log 2>&1
