# A6 · 阶段交付、微里程碑与开放协作（2026-11-14）

> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；数据源：会话 `d5031123-d02f-4434-8437-0bb7439c9282` 与 `git log main`（重跑可复现）。
> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，
> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。

- 对应作业：A6（第12周，8分）
- 5 阶段：5 决策归档 Final Verdict
- 关联 Issue：#4
- 关联提交：（无，见下方待补做项）
- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub
- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51
- 摘录理由：21 个可验证微里程碑、无损交接文档与开源许可合规记录。
- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名

## 1. 可验证微里程碑（会话 tasks/*.json 全量，共 21 项）

| # | 任务 | 状态 | 说明（验收口径） |
| --- | --- | --- | --- |
| 1 | 搭建《冷案冰痕》产品介绍页 | completed | 在 web/ 目录下用静态 HTML/CSS/JS 实现单页游戏介绍站：主视觉、案件故事、玩法特色、人物、影像画廊、发售信息与页脚。 |
| 2 | 本地预览并验证页面 | completed | 启动本地静态服务器，确认页面、资源、交互脚本正常加载。 |
| 3 | 准备并发布站点 | completed | 通过 prepare_site 生成草稿并发布，随后打开发布预览。 |
| 4 | 把试玩版搬进仓库 web/play 并改为相对路径 | completed | 将 C:\Users\<user>\Desktop\coldprint\coldprint_web 的 215 个文件复制到仓库 web/play/，排除文件名乱码的 README txt；把 game.js 里 fetch("/api/chat") 改为相对路径以适配子目录部署。 |
| 5 | 官网试玩入口指向 Pages，移除失效反馈链接 | completed | 官网的试玩按钮改为 GitHub Pages 的 /play/ 地址；旧的 WorkBuddy 链接已下线失效，反馈入口按用户决定先不做，移除指向失效域名的反馈按钮。 |
| 6 | 推送、等 Pages 部署并验证线上试玩 | completed | 提交并推送到 main，等 Pages 工作流跑完，用 curl 验证 /play/ 与 game.js、cases_data.js、voice mp3 返回 200，再用浏览器实测进入案件。 |
| 7 | 状态层：时间引擎与物证融解 | completed | newState/migrateState 加 day/day_max/beat/phase/appraise_left/save_v，新增 startCase() 与 applyMelt()，物证扩字段 day/melt_day/melt_note/source/key/chain_tag 与 state held/recorded/lost |
| 8 | 推进层：天数闸门、逐件发放、真凶单一来源 | completed | advance() 按 node.day_cost 计天并加 verdict 闸门；删除 bakedChat 自动串案；删除 showScene 开场物证倾倒，改为 node.evidence 逐件发放；去掉 node.accusation.culprit 覆盖 |
| 9 | 物证：鉴定额度与上板过滤 | completed | 鉴定保留原判定逻辑，加每天 1 次额度门；上推理板仅限 recorded && solid；修正"通常需要 3 件以上"假提示为真实门槛 |
| 10 | 嫌疑人：信任/耐心/封存三键 | completed | mergeSuspect 保护 trust/patience/sealed；openSuspects 换成施压/共情/沉默三键；修 combat-close 不清 S.combatSuspectId |
| 11 | 推理板 screen 与连线闭合 | completed | 新增 #screen-board：st.facts（evidence/testimony/timeline）、点两下连线 st.links、svg 覆盖层实测坐标、contradicts 断链、theses must 集合与 closedThesis()；side-actions 加入口；两套主题各写一遍 CSS |
| 12 | 案作用域六档结局 | completed | 新增 CASE_ENDINGS 六档（perfect/thin/framed/silence/melted/alone），resolveEnding 加 scope，三处重复结局展示合并为 showEnding() |
| 13 | 新案 my_ice_01 冰痕内容与数据修正 | completed | 新增 my_ice_01 冰痕（1997北方湖区 CA-1997-114，林晚/周叙，7天8节点6物证10事实卡2矛盾3命题六结局），cases.json 与 cases_data.js 双写，修正 fy_manor_01 culprit，收缩 PLAYTEST_OPEN |
| 14 | 本地验证与双平台发布 | completed | python 校验两份案件数据一致、本地 http.server 4175（勿管道进 head）浏览器走完整7天与各结局档、两套主题回归、控制台零报错；commit push main 触发 Pages，Qoder Sites 新 actionId prepare→publish 并校验 published:true |
| 15 | 移除职业选择，属性改挂角色形象 | completed | 删除 CLASSES 表与创建页职业选择，把初始属性/技能绑定到 PORTRAITS 形象上，更新 HUD、角色卡、状态面板、帮助文案与两套主题 CSS，验证后提交并同步 GitHub Pages 与 Qoder Sites。 |
| 16 | 新增一个可玩世界（霓虹街区）案件内容 | completed | 按用户新范围缩到 3 个世界：只把 world_cases_a.py 里的霓虹街区案 cy_neon_01 注入 cyber 池；旧城巷弄 / 远洋邮轮 / 废土边境案留在临时脚本里不启用，不写第三份内容文件。 |
| 17 | 开放 3 个世界并同步文案 | completed | PLAYTEST_OPEN 改为 fantasy/mystery/cyber 三个世界；同步 index.html 帮助文案（3 个世界 6 桩案件）与官网 web/index.html 的对应数字。 |
| 18 | 数据校验、逐案实测与双平台发布 | completed | 跑生成器自检（引用无悬挂、culprit 合法、day_cost 预算、melt_day 合理、json 与 data.js 镜像一致），浏览器逐个世界开案推进到结案并确认零控制台报错，最后提交推送 Pages 并重新发布站点。 |
| 19 | 让锁住的世界在视觉上明显锁住 | completed | 两套主题各写一遍 .world-card.locked（灰化、无 hover、not-allowed），并在卡片里加常驻 🔒 角标元素（::before 已被各世界装饰占用）。 |
| 20 | 可玩世界改由案件数据决定并修正文案 | completed | boot 预跑 loadCases 存 S.caseWorlds；initCreate 的 open 判定改走数据、白名单兜底；离线横幅与帮助页文案改为按实际收录数量现算，去掉「8 世界 16 案」的错误承诺。 |
| 21 | 堵住空池死循环、加载空屏与缓存混版 | completed | 空池兜底写明世界名并给「返回选择世界」出口，不再原地循环；cases.json 改 no-store 拉取；进游戏首帧给「调卷中」占位；index.html 六处 ?v=pt1 升为 pt2。 |

> 任务状态均来自真实 `tasks/*.json` 文件；`TaskCreate` 调用 21 次、`TaskUpdate` 调用 35 次。

## 2. 无损交接与协作资产

- `README.md`：背景、快速起步、使用示例、配置契约、贡献指南、三不原则、已知限制
- `CONTRIBUTING.md`：语义化分支、原子提交、MR 评审、逐行 diff 审查、脱敏红线
- `LICENSE`（MIT）：见 `DEPENDENCY-LICENSE-AUDIT.md` 的兼容排查结论
- `AGENTS.md` / `PRD.md`：上下文控制面与验收契约

## 3. 平台协作记录

- 真实 Issue / Milestone / PR 清单与编号见 `PLATFORM-CHECKLIST.md`。

## 4. 待本人归档（不得虚构）

- 同伴盲测复现报告（仅依据 README 在干净环境跑通、指出一处文档疏漏）：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 处理同伴 Issue / 文档改进 PR 的记录：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 5. 核查命令

```bash
git tag -l
git log --oneline --decorate --all
python -m unittest discover -s tests -v
```
