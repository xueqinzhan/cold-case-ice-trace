# A2 · 版本差异审查、原子提交与受控恢复（2026-10-20）

> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；数据源：会话 `d5031123-d02f-4434-8437-0bb7439c9282` 与 `git log main`（重跑可复现）。
> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，
> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。

- 对应作业：A2（第2周，8分）
- 5 阶段：4 代码差异与测试 Git Diff & Test / 5 决策归档 Final Verdict
- 关联 Issue：#2
- 关联提交：`2856a88`、`2217f29`
- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub
- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51
- 摘录理由：会话中可核查的 git status / git diff --stat / git log 调用与规范原子提交。
- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名

## 1. 差异审查与状态核查（会话中的真实命令）

- 第 743 行 · 2026-10-20 08:16：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git add . && git status --short | head -40 && echo "--- count ---" && git status --short | wc -l`
- 第 748 行 · 2026-10-20 08:16：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git status --ignored --short | grep qoder.site; git commit -q -m "$(cat <<'EOF' Add Cold Case / Ice Trace product site  Static single-page site for the game, plus marketi`
- 第 1053 行 · 2026-10-20 08:21：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git add web README.md && git status --short && git commit -q -m "Point calls to action at the playtest build and feedback form" && GCM_INTERACTIVE=never git -c http.schan`
- 第 1306 行 · 2026-10-20 10:05：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git add web README.md && git status --short && git commit -q -m "Upgrade game design: add evidence board, countdown, character motives" && GCM_INTERACTIVE=never git -c ht`
- 第 1908 行 · 2026-11-13 19:36：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git status --short | head -20; echo "=== untracked count ==="; git status --porcelain | wc -l`
- 第 1913 行 · 2026-11-13 19:36：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git add web/play README.md web/index.html && git status --short | awk '{print $1}' | sort | uniq -c`
- 第 1925 行 · 2026-11-13 19:37：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git commit -q -m "$(cat <<'EOF' Ship the playtest build under /play and point the site at it  The WorkBuddy share link was unpublished, so the marketing site's calls to a`
- 第 4362 行 · 2026-11-13 21:28：`cd C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123 && git status --short && echo "=== diffstat ===" && git diff --stat`
- 第 4369 行 · 2026-11-13 21:28：`cd C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123 && git log --oneline -3 && git add web/index.html web/play/cases.json web/play/cases_data.js web/play/game.js web/play/index.html web/play/style.css web/play/style-neon.css &&`
- 第 4374 行 · 2026-11-13 21:29：`cd C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123 && git commit -m "$(cat <<'EOF' Turn the four marketing gameplay cards into real mechanics  The playtest only advertised the countdown, the evidence board, the trust game and `
- 第 4947 行 · 2026-11-13 21:57：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git status --short && echo "---" && git diff --stat && echo "---" && git log --oneline -3`
- 第 4954 行 · 2026-11-13 21:57：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git add web/play/game.js web/play/index.html web/play/style.css web/play/style-neon.css && git commit -m "$(cat <<'EOF' Drop the class picker and bind starting stats to e`
- 第 5612 行 · 2026-11-13 22:23：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git status --short && echo "---" && git diff --stat`
- 第 5621 行 · 2026-11-13 22:23：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && git diff -- web/play/game.js web/play/index.html && git log --oneline -3`

## 2. 原子提交树（真实 Git 历史，按时间正序）

| 提交 | 日期 | 信息 | 规模 |
| --- | --- | --- | --- |
| `21e47a2` | 2026-11-13 23:39 | 游戏本体标题更正：冷案印痕→冷案冰痕 COLD CASE·ICE TRACE | +8/-8 |
| `d2436da` | 2026-11-14 00:57 | 视觉重做：冷冽蓝冰·克苏鲁卷宗基调 + 冰面侦探主视觉海报 | +299/-231 |
| `e6dd30d` | 2026-11-14 01:03 | 冰痕案内容扩充：8物证/5证词/6时间线/11节点/4命题，补误导支线与物证获取路径 | +2/-2 |
| `0361b78` | 2026-11-14 01:21 | 选择→可观察后果：结案真相复盘 + 施压前预警 | +107/-2 |
| `42e5776` | 2026-11-14 10:06 | 剧情加长 + 自由调查期：剧情内分发证词，走完剧情留2天自由收集 | +18/-7 |
| `0a430e6` | 2026-11-14 11:32 | 北境湖主故事：正典重写+全语音+新封面+启动修复 | +364/-55 |

## 3. 快照与恢复手段

- 会话含 `file-history-snapshot` 记录 47 条，可与 `git diff` 交叉核对。
- 会话记录中出现 `299` 次 `Bash`、`211` 次 `Edit`、`158` 次 `Read`，可用于追溯逐行差异审查过程。

> **诚实说明**：在该会话的真实命令中未检出 `git restore --worktree` 调用，
> 因此「受控安全恢复」不在此处假装已完成，需按下方命令真实补做后归档。

## 4. 待本人归档（不得虚构）

- 快照状态理解说明：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 逐行 `git diff` 阅读与验证记录：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- `git restore --worktree <file>` 受控恢复的前后一致性证据：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 5. 核查 / 补做命令

```bash
git log --graph --oneline --decorate
git log -p -- web/play/game.js
git diff <a>..<b> --stat
git restore --worktree <file>   # 真实补做后记录前后差异
```
