# A7 · AI 协同工程复盘（客观数据部分）

> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；数据源：会话 `d5031123-d02f-4434-8437-0bb7439c9282` 与 `git log main`（重跑可复现）。
> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，
> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。

- 对应作业：A7（第13周，6分）
- 5 阶段：1—5 全链复盘
- 关联 Issue：#5
- 关联提交：（无，见下方待补做项）
- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub
- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51
- 摘录理由：用提交日志、diff 规模、工具调用与测试修复率做客观归因，拒绝主观编造。
- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名

## 1. 仓库客观数据（全部来自 `git log` / `git show --numstat`）

| 指标 | 数值 |
| --- | --- |
| 提交总数（`main`） | 20 |
| 时间跨度 | 2026-10-20 08:16 → 2026-11-14 11:32 |
| 累计变更规模 | +13754 / -1121 行 |
| 带多行决策理由的提交 | 12 |
| 分支（`git branch -a` 真实结果） | 见 `PLATFORM-CHECKLIST.md` |
| 版本标签 | 见 `PLATFORM-CHECKLIST.md` |

## 2. 会话客观数据（全部来自真实 `.jsonl`）

| 指标 | 数值 |
| --- | --- |
| 会话记录行数 | 6452 |
| user / assistant 消息 | 1229 / 2368 |
| 可读 user 指令文本 | 45 |
| file-history-snapshot | 47 |
| 工具调用总数 | 1184 |

工具调用分布（AI 侧动作）：

| 工具 | 次数 |
| --- | --- |
| `mcp_call` | 343 |
| `Bash` | 299 |
| `Edit` | 211 |
| `Read` | 158 |
| `Grep` | 51 |
| `TaskUpdate` | 35 |
| `mcp_get` | 27 |
| `TaskCreate` | 21 |
| `Write` | 13 |
| `Agent` | 5 |
| `Skill` | 4 |
| `AskUserQuestion` | 4 |
| `ImageGen` | 4 |
| `load_workspace_dependencies` | 2 |

## 3. 人机分工证据

- **AI 侧**：`Bash` 299、`Edit` 211、`Read` 158、`Write` 13、`TaskCreate` 21、`TaskUpdate` 35。
- **人类侧**：`AskUserQuestion` 4 次（AI 提出方案、人类做选择）、`ExitPlanMode` 2 次（AI 提交计划、人类放行）；
  会话中含 1 次 `[Request interrupted by user for tool use]`（人类打断工具调用）与多条纠偏 / 缺陷复现指令，
  逐条原文与行号见 `A5-scope-control-and-regression-2026-11-13.md`。

## 4. 关键工程决策（提交信息原文，可 `git show` 核对）

### `0a430e6` · 2026-11-14 11:32 · 北境湖主故事：正典重写+全语音+新封面+启动修复

> - 修复启动崩溃：renderDayChip 残留未定义变量 max - 去除七天限制，天数无上限（HUD 显示 ∞） - 北境湖案件独立成世界并置顶（正典：方远12年前遇害，警徽0713栽赃） - 沈夜改名沈砺；14节点注入配音分段，edge-tts 烘焙 347 段 MP3 - voice_cast 补齐 16 角色，修复旧世界 17 条语音缺漏 - 主菜单封面更换为用户立绘（带框海报式，46vw） - 新增 bake_voices.py / add_segments.py / cache_server.py 构建工具

### `21e47a2` · 2026-11-13 23:39 · 游戏本体标题更正：冷案印痕→冷案冰痕 COLD CASE·ICE TRACE

> 标题页/HUD 世界名仍显示旧品牌名「冷案印痕 COLD PRINT」，导致玩家误以为试玩版未更新。 统一为「冷案冰痕 · COLD CASE / ICE TRACE」，标语同步为「冰层之下，真相从未冷却」。 localStorage 键 coldprint.theme 保留不动（避免老玩家主题设置丢失）。

### `287c4f4` · 2026-11-13 23:25 · 冰痕案背景重绘：冰面完整→开裂→破碎的三段递进

> - 把神秘世界(冰痕案)背景从'城市夜景+色调差异'重绘为真正的'北境湖冰面' - 三张变体同构图：完整平滑冰面(暖黄灯)→树枝状裂缝(冷蓝灯)→碎冰漂浮+冰下水(紫灯) - 拉开明暗层次、提亮整体，让冰融的不可逆用冰面本身的变化可见

### `7fa7cd3` · 2026-11-13 23:18 · 体验深化：推理板主动钉证据 + 冰融背景图递进

> - 主动钉证据：鉴定铁证不再自动上板，改为「鉴定→亲手钉上」两步，物证面板加📌按钮+待钉提示，找回'这是我拼的证据'的掌控感 - 冰融背景图：背景从随机轮换改为按冰融阶段确定性递进（完整/开裂/全化→三张变体），色调随天数变冷 - 旧存档兼容：migrateState 按 facts 是否已有对应卡回填 pinned，老铁证视为已钉，不破坏证据链

### `74a72c6` · 2026-11-13 23:15 · 体验闭环：结局收集墙 + 信任博弈预警 + 冰融视觉反馈

> - 结局收集墙：结案页展示本案 6 种收场的格子墙，已解锁亮起、未解锁留作重玩钩子 - 信任博弈可视化：嫌疑人耐心见底时红色预警 + 施压按钮转危险色，把封口风险前置给玩家 - 冰融视觉反馈：背景层随天数呈现冰裂/全化纹理，让「不可逆」看得见 - 双主题（档案卷宗/霓虹夜色）样式同步

### `06de67e` · 2026-11-13 23:13 · 机制修复：推理板闭环强制 + 时间稀缺 + 开场引导

> - 指认新增硬拦截：铁证够但推理板未拼出指向嫌疑人的不断链时，指控当场驳回、不终结案件（修复 st.accused 提前置位导致指认按钮永久消失的 bug） - 时间稀缺：剧情推进改为「调查幕烧天、揭示/结局幕 free_day 免费」，堵住 day_cost=0 免费节点导致的无限磨 - 首案开场：陆沉语音旁白交代冰融/封口/推理板/指认四条规则

### `3a8d723` · 2026-11-13 22:48 · Make locked worlds read as locked and stop promising unshipped cases

> The banner claimed 8 worlds / 16 cases while only 3 worlds have files, so clicking any other card looked like a broken game. Derive playability from the case data instead of a hard-coded list, compute the banner numbers from that data, gate the start button on a non-empty pool, give the empty-pool scene a real way out, and bump asset versions so a stale cache cannot mix new scripts with old case data.

### `4b7100c` · 2026-11-13 22:23 · Add the neon-district case and open a third playable world

> Players kept asking why six of the eight worlds were locked, so instead of authoring all six we ship one complete showcase case and unlock just that world. Also strips the lake-ice wording out of the shared ending defaults, which was leaking into the manor and fog cases.

### `ccd7e30` · 2026-11-13 21:57 · Drop the class picker and bind starting stats to each portrait

> A separate profession choice contradicted the fixed character art: the roster already carries an identity (调查员 / 法医 / 线人 ...). Portraits now own the starting HP/attack/defense/gold/luck and the two opening skills, and the create screen names the build under the portrait row.

### `4e77d22` · 2026-11-13 21:29 · Turn the four marketing gameplay cards into real mechanics

> The playtest only advertised the countdown, the evidence board, the trust game and branching endings; none of them existed in the build. Days are now the only scarce resource: advancing and interrogating burn them, appraisal is quota-limited, and evidence past its deadline is gone for good, so what you keep decides which conclusions you are allowed to reach.  Choices and evidence appraisal keep their original shape, and the new case "冰痕" carries the marketing site's own setting so the showcase case is the first one a playtester lands on.

### `78dac3a` · 2026-11-13 19:37 · Ship the playtest build under /play and point the site at it

> The WorkBuddy share link was unpublished, so the marketing site's calls to action had no working target. Hosting the build in this repo keeps the demo alive on the same deploy as the site itself.  The game loads its assets relative to the page, so it only needed the /api/chat probe made relative to sit correctly under a subpath; it falls through to the offline case library either way.

### `52a0dce` · 2026-10-20 08:16 · Add Cold Case / Ice Trace product site

> Static single-page site for the game, plus marketing images, QR assets and a GitHub Pages workflow that deploys the web directory.

## 5. 测试与修复率

- 现仓库回归套件 11 个用例全绿；首版契约错误由回归测试判红后按实测修正（未放宽断言）。
- 真实故障与修复提交：`Re-trigger Pages deploy: previous run hit a transient artifact lookup failure`。
- 精确「测试修复率」需用 `git log -S` / CI 记录统计，此处不估算、不编造。

## 6. 主观复盘（本人撰写，独立文件，本生成器不覆盖）

- 关键工程决策的主观取舍、失败尝试、人机分工反思与后续改进：见 `A7-retrospective-subjective.md`
- 本人确认与补充：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 7. 核查命令

```bash
git log --graph --oneline --decorate
git log --numstat --format='%h %s' main | head -80
git log -S '<keyword>' --oneline
python -m unittest discover -s tests -v
```
