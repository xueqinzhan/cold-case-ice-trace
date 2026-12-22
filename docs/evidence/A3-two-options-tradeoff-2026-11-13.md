# A3 · 两套方案探索与分支取舍（2026-11-13）

> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；数据源：会话 `d5031123-d02f-4434-8437-0bb7439c9282` 与 `git log main`（重跑可复现）。
> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，
> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。

- 对应作业：A3（第4周，8分）
- 5 阶段：2 方案设计 AI Plan / 3 人类审查 Human Review
- 关联 Issue：#7
- 关联提交：`3a8d723`、`4b7100c`
- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub
- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51
- 摘录理由：AI 给出多方案选项、人类做出取舍，取舍结果落到真实提交与任务清单。
- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名

## 1. AI 提出的多方案选项（会话中的 AskUserQuestion 原文）

### 第 43 行 · 2026-10-20 07:58 · 游戏类型

**问题**：想做哪类游戏的产品介绍站？

- **科幻机甲射击 (推荐)**：深空科幻风，暗色系 + 霓虹光效，适合展示战斗特色、机体与世界观
- **奇幻开放世界 RPG**：史诗奇幻风，暖金与青绿，适合展示地图、种族、剧情
- **休闲治愈模拟**：明亮柔和的轻松风格，适合展示玩法循环与温馨截图
- **已有游戏，我提供资料**：如果你有具体游戏名称和卖点，告诉我，我按真实内容来做

### 第 672 行 · 2026-10-20 08:15 · 仓库可见性

**问题**：GitHub 仓库设为公开还是私有？

- **公开仓库 (推荐)**：任何人都能查看源码，适合作品展示与分享
- **私有仓库**：仅你可见，适合暂不对外展示源码

### 第 672 行 · 2026-10-20 08:15 · GitHub Pages

**问题**：是否同时用 GitHub Pages 部署站点？

- **同时开启 Pages (推荐)**：从 web/ 目录部署，生成 username.github.io 的访问地址
- **仅推送代码**：只把代码推到仓库，不额外生成访问地址

### 第 1692 行 · 2026-11-13 19:32 · 试玩托管

**问题**：试玩版我该怎么给你发出去？

- **发到 GitHub Pages（推荐）**：把 game 放进现有的 cold-case-ice-trace 仓库，走已经配好的 Pages 工作流，得到 https://xueqinzhan.github.io/cold-case-ice-trace/play/ 。链接永久有效、不会像 WorkBuddy 那样过期。代价：约 15MB 游戏文件进入公开仓库，任何人都能访问。
- **你自己在客户端点发布**：你在 WorkBuddy 客户端点「再发布应用」，把新链接发我，我替换官网入口并重新发布站点。仓库保持只有介绍页。
- **两个都要**：GitHub Pages 放游戏本体作为稳定的公开试玩入口，同时等你重发 WorkBuddy 链接作为备用。

### 第 1692 行 · 2026-11-13 19:32 · 反馈入口

**问题**：原来的 /feedback 反馈页是 Python 后端提供的，纯静态里没有。走 GitHub 这条路时反馈怎么办？

- **把 server.py 一起恢复**：我从 WorkBuddy 的 file-history 快照里找回后端，让反馈页和 /api/chat 在线模式一起恢复，反馈数据存本地文件。
- **换成外部问卷链接**：反馈走你常用的表单工具（腾讯问卷/金数据等），你在客户端里填个链接给我，我挂到官网上。数据由表单平台统计。
- **暂时只要试玩，反馈先不做**：先只把试玩发出去跑起来，反馈入口留着以后再加。

### 第 5102 行 · 2026-11-13 22:03 · 世界范围

**问题**：这 6 个未开放世界怎么处理？

- **6 个世界全补案件（推荐）**：为霓虹街区、旧城巷弄、远洋邮轮、废土边境、冷案档案室、记忆回廊各写 1 桩案（含物证、证词、倒计时、命题与结局），8 个世界全部可选。工作量最大，但试玩版信息量最足。
- **只补 3 个世界**：先做霓虹街区、冷案档案室、记忆回廊这 3 个最有辨识度的，其余 3 个保持锁定。规模与观感折中。
- **保持锁定，只改观感**：内容量不动。把锁定卡片做成明确的「正式版开放」预告位（灰化、序号、正式版上线说明），避免玩家以为卡住了。

## 2. 实际取舍（可核查的任务与提交）

- 任务 16 `新增一个可玩世界（霓虹街区）案件内容`：按用户新范围缩到 3 个世界：只把 world_cases_a.py 里的霓虹街区案 cy_neon_01 注入 cyber 池；旧城巷弄 / 远洋邮轮 / 废土边境案留在临时脚本里不启用，不写第三份内容文件。
- 任务 17 `开放 3 个世界并同步文案`：PLAYTEST_OPEN 改为 fantasy/mystery/cyber 三个世界；同步 index.html 帮助文案（3 个世界 6 桩案件）与官网 web/index.html 的对应数字。
- 任务 20 `可玩世界改由案件数据决定并修正文案`：boot 预跑 loadCases 存 S.caseWorlds；initCreate 的 open 判定改走数据、白名单兜底；离线横幅与帮助页文案改为按实际收录数量现算，去掉「8 世界 16 案」的错误承诺。
- 提交 `3a8d723` · 2026-11-13 22:48 · Make locked worlds read as locked and stop promising unshipped cases
  - 提交信息正文：The banner claimed 8 worlds / 16 cases while only 3 worlds have files, so clicking any other card looked like a broken game. Derive playability from the case data instead of a hard-coded list, compute the banner numbers from that data, gate the start button on a non-empty pool, give the empty-pool scene a real way out, and bump asset versions so a stale cache cannot mix new scripts with old case d
- 提交 `4b7100c` · 2026-11-13 22:23 · Add the neon-district case and open a third playable world
  - 提交信息正文：Players kept asking why six of the eight worlds were locked, so instead of authoring all six we ship one complete showcase case and unlock just that world. Also strips the lake-ice wording out of the shared ending defaults, which was leaking into the manor and fog cases.

> **诚实说明**：当前仓库的真实分支为 `main` 与 `feat/gz-006-deliverables`，
> **没有** `feat/plan-a` / `feat/plan-b` 两条方案分支。因此本文件记录的是
> 「会话中的多方案选项 → 人类取舍 → 单一落地方案」这条真实链，不伪造分支与分支差异。
> 若课程要求双分支证据，需在后续真实开发中创建两分支并保留 `git log --graph` 与取舍记录。

## 3. 待本人归档（不得虚构）

- 共同基线与两方案评判标准：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 取舍理由（本人视角）：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 4. 核查命令

```bash
git branch -a
git log --graph --oneline --decorate
git diff main..feat/gz-006-deliverables --stat
```
