# A5 · 范围控制、缺陷复现与回归测试（2026-11-13）

> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；数据源：会话 `d5031123-d02f-4434-8437-0bb7439c9282` 与 `git log main`（重跑可复现）。
> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，
> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。

- 对应作业：A5（第10周，8分）
- 5 阶段：3 人类审查 Human Review / 4 代码差异与测试 Git Diff & Test
- 关联 Issue：#3
- 关联提交：`3a8d723`、`cd57f05`、`4b7100c`、`ccd7e30`
- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub
- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51
- 摘录理由：人类纠偏、范围裁剪、缺陷复现与回归修复的真实会话与提交记录。
- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名

## 1. 人类审查与纠偏（会话原文，审查权证据）

- 第 117 行 · 2026-10-20 08:01：
> [Request interrupted by user for tool use]
- 第 1346 行 · 2026-10-20 10:25：
> 看着没变化啊
- 第 1373 行 · 2026-10-20 10:29：
> 我是让你改桌面的游戏内容，你只改了表面画质
- 第 1384 行 · 2026-10-20 10:30：
> 你不能写代码吗
- 第 1546 行 · 2026-11-13 19:26：
> This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.  Summary: 1. Primary Request and Intent:    - (Carried over) Publish the 《冷案冰痕》 project to a **public GitHub repository** with **GitHub Pages** enabled — completed this session.    - Add the playtest and feedback URLs to the site: `试玩👉https://coldprint-playtest.app.workbuddy.host/` and `反馈👉https://coldprint-playtest.app.workbuddy.host/feedback` — completed.    - Answer whether driving the user's UI consumes credits (no).    - "将冷案冰痕这个游戏在角色，视觉呈现 …[截断]
- 第 2188 行 · 2026-11-13 20:10：
> This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.  Summary: 1. Primary Request and Intent:    - (Carried over, completed) Publish 《冷案冰痕》 to a public GitHub repo with GitHub Pages; add playtest + feedback URLs to the site.    - (Completed this session) "试玩网页好像打不开" — diagnose and restore playtest access.    - (Completed this session) "我已经下线应用了，你来发布应用把" — I could NOT publish the WorkBuddy app (no CLI exists); user then chose **发到 GitHub Pages（推荐）** for hosting and **暂时只要试玩，反馈先不做** for feedback. P …[截断]
- 第 2513 行 · 2026-11-13 20:28：
> This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.  Summary: 1. Primary Request and Intent:    - (Earlier, completed) Publish 《冷案冰痕》 to a public GitHub repo + GitHub Pages; add playtest/feedback links; recover the dead playtest URL; host the playtest on GitHub Pages (`https://xueqinzhan.github.io/cold-case-ice-trace/play/`) and sync the marketing site to Qoder Sites.    - **Current intent (plan approved, mid-implementation):** "玩法在原来的基础上加上官网的四张卡片，尽量做得好玩一点" — turn the four marketing 玩法 cards (`w …[截断]
- 第 2934 行 · 2026-11-13 20:43：
> This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.  Summary: 1. Primary Request and Intent:    - (Earlier, completed) Publish 《冷案冰痕》 to a public GitHub repo + GitHub Pages, add playtest/feedback links, recover the dead playtest URL, host the playtest at `https://xueqinzhan.github.io/cold-case-ice-trace/play/`, and sync the marketing site to Qoder Sites.    - **Current intent (plan approved, mid-implementation):** "玩法在原来的基础上加上官网的四张卡片，尽量做得好玩一点" — turn the four marketing 玩法 cards in `web/index.htm …[截断]
- 第 3440 行 · 2026-11-13 21:07：
> This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.  Summary: 1. Primary Request and Intent:    - (Earlier, completed) Publish 《冷案冰痕》 to a public GitHub repo + GitHub Pages, add playtest/feedback links, recover the dead playtest URL, host the playtest at `https://xueqinzhan.github.io/cold-case-ice-trace/play/`, and sync the marketing site to Qoder Sites.    - **Current intent (plan approved, mid-implementation):** "玩法在原来的基础上加上官网的四张卡片，尽量做得好玩一点" — turn the four marketing 玩法 cards in `web/index.htm …[截断]
- 第 4540 行 · 2026-11-13 21:48：
> 把职业删掉吧不然和角色形象冲突了
- 第 4544 行 · 2026-11-13 21:50：
> This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.  Summary: 1. Primary Request and Intent:    - **Just completed (this session):** finish and ship the approved plan at `C:\Users\<user>\.qoder-cn\plans\jagged-glen-colt.md` — turn the four marketing 玩法 cards (冰融倒计时 / 证据链拼合 / 信任博弈 / 多线结局) into genuinely fun, real mechanics in the **playable build `web/play/`**, under the binding user constraint **"保留原来的选项和物证鉴定，其他玩法按照官网"** (keep the numbered-choice system incl. 自由行动, and keep `identifyEvidence`'s  …[截断]
- 第 5074 行 · 2026-11-13 22:01：
> 为什么世界点不开，其他世界无法选择
- 第 5188 行 · 2026-11-13 22:16：
> This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.  Summary: 1. Primary Request and Intent:    - **Completed this session:** "把职业删掉吧不然和角色形象冲突了" — delete the profession/class picker from the playable build `web/play/` because a separate class choice contradicts the fixed character art/identity. Implemented by binding starting stats + opening skills to each `PORTRAITS` entry, deleting `CLASSES`, and updating HUD / character card / status modal / create screen / help text / both theme stylesheets. …[截断]
- 第 5805 行 · 2026-11-13 22:36：
> 世界打不开
- 第 6057 行 · 2026-11-13 22:43：
> This session is being continued from a previous conversation that ran out of context. The summary below covers the earlier portion of the conversation.  Summary: 1. Primary Request and Intent:    - **Completed earlier in this session:** the user cut scope from six new worlds to three — "不需要这么多世界吧太费时间了，三个就好". I shipped exactly one new case (霓虹街区 `cy_neon_01`《最后一帧》), unlocked `cyber` in `PLAYTEST_OPEN`, left the other 5 worlds locked, did NOT write the planned third content file, and did not delete the unused temp generators. This was committed (`4b7100c`), pushed, and published to both GitHub P …[截断]

## 2. 三不原则执行（范围裁剪的真实结果）

- AI 曾给出「6 个世界全补案件 / 只补 3 个世界 / 保持锁定只改观感」三选项（见 A3 文件第 5102 行）。
- 人类把范围收缩到 3 个世界：任务 16「按用户新范围缩到 3 个世界」、任务 17「PLAYTEST_OPEN 改为 fantasy/mystery/cyber」。
- 对应提交：`3a8d723`、`cd57f05`、`4b7100c`、`ccd7e30`

## 3. 缺陷复现 → 修复提交（真实链）

### `3a8d723` · 2026-11-13 22:48 · Make locked worlds read as locked and stop promising unshipped cases

- 变更规模：+80 / -19 行
- 提交信息正文（真实决策理由）：The banner claimed 8 worlds / 16 cases while only 3 worlds have files, so clicking any other card looked like a broken game. Derive playability from the case data instead of a hard-coded list, compute the banner numbers from that data, gate the start button on a non-empty pool, give the empty-pool scene a real way out, and bump asset versions so a stale cache cannot mix new scripts with old case data.

### `cd57f05` · 2026-11-13 22:28 · Re-trigger Pages deploy: previous run hit a transient artifact lookup failure

- 变更规模：+0 / -0 行

### `4b7100c` · 2026-11-13 22:23 · Add the neon-district case and open a third playable world

- 变更规模：+10 / -10 行
- 提交信息正文（真实决策理由）：Players kept asking why six of the eight worlds were locked, so instead of authoring all six we ship one complete showcase case and unlock just that world. Also strips the lake-ice wording out of the shared ending defaults, which was leaking into the manor and fog cases.

### `ccd7e30` · 2026-11-13 21:57 · Drop the class picker and bind starting stats to each portrait

- 变更规模：+60 / -75 行
- 提交信息正文（真实决策理由）：A separate profession choice contradicted the fixed character art: the roster already carries an identity (调查员 / 法医 / 线人 ...). Portraits now own the starting HP/attack/defense/gold/luck and the two opening skills, and the create screen names the build under the portrait row.

## 4. 回归与测试守护

- 现仓库 `tests/test_project.py`：11 个标准库 unittest 用例，含正常 / 异常 / 边界输入；一条命令跑全量。
- 会话中可核查的验证命令：`node --check`、Python 数据一致性校验、`python -m http.server`、`curl` 200 校验、
  `git diff --stat`、`git status --short`（共 299 次 `Bash` 调用）。

## 5. 待本人归档（不得虚构）

- GitHub Issue 中的「技术拒绝函」/ 推迟理由：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- MR / PR 代码评审 ≥2 处实质意见及回复：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 回归修复（`--fixup` / `revert`）的语义说明：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 6. 核查命令

```bash
git log -p -- web/play/game.js
python -m unittest discover -s tests -v
```
