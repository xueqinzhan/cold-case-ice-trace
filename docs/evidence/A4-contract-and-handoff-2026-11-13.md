# A4 · 系统契约、AI 上下文与无损交接（2026-11-13）

> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；数据源：会话 `d5031123-d02f-4434-8437-0bb7439c9282` 与 `git log main`（重跑可复现）。
> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，
> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。

- 对应作业：A4（第7周，8分）
- 5 阶段：2 方案设计 AI Plan / 1 意图声明 Intent
- 关联 Issue：#8
- 关联提交：`4e77d22`
- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub
- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51
- 摘录理由：接口/数据契约与上下文控制面的落地过程，以及可复现的运行与验证指令。
- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名

## 1. 数据契约的真实演进（任务清单原文）

- 任务 13 `新案 my_ice_01 冰痕内容与数据修正`：新增 my_ice_01 冰痕（1997北方湖区 CA-1997-114，林晚/周叙，7天8节点6物证10事实卡2矛盾3命题六结局），cases.json 与 cases_data.js 双写，修正 fy_manor_01 culprit，收缩 PLAYTEST_OPEN
- 任务 14 `本地验证与双平台发布`：python 校验两份案件数据一致、本地 http.server 4175（勿管道进 head）浏览器走完整7天与各结局档、两套主题回归、控制台零报错；commit push main 触发 Pages，Qoder Sites 新 actionId prepare→publish 并校验 published:true
- 任务 18 `数据校验、逐案实测与双平台发布`：跑生成器自检（引用无悬挂、culprit 合法、day_cost 预算、melt_day 合理、json 与 data.js 镜像一致），浏览器逐个世界开案推进到结案并确认零控制台报错，最后提交推送 Pages 并重新发布站点。
- 任务 21 `堵住空池死循环、加载空屏与缓存混版`：空池兜底写明世界名并给「返回选择世界」出口，不再原地循环；cases.json 改 no-store 拉取；进游戏首帧给「调卷中」占位；index.html 六处 ?v=pt1 升为 pt2。

## 2. 现仓库的契约资产

- `schema/cases.schema.json`：案件库机器可读契约（被 `tests/test_project.py` 真实消费）
- `docs/CONTRACT.md`：字段类型、双写一致性、变更流程与核查命令
- `AGENTS.md`：项目意图、三不原则、接口规范、关键文件、运行测试指令、AI 协同准则
- `PRD.md`：输入输出契约与 6 条可观察验收条件

## 3. AI 方案的影响范围声明（ExitPlanMode 原文）

- 第 2226 行 · 2026-11-13 20:12：允许的操作范围 [{"prompt": "run a local static file server with python -m http.server for testing", "tool": "Bash"}, {"prompt": "validate cases.json and cases_data.js with python", "tool": "Bash"}, {"prompt": "git add, commit and push to main", "tool": "Bash"}]
- 第 5904 行 · 2026-11-13 22:39：允许的操作范围 [{"prompt": "run the local static preview server and curl deployed asset URLs", "tool": "Bash"}, {"prompt": "syntax-check JS with the bundled Electron node", "tool": "Bash"}, {"prompt": "git add, commit and push to main", "tool": "Bash"}]

## 4. 契约验证证据

- `python -m unittest discover -s tests -v`：11 个用例全绿，覆盖 cases.json 契约、
  `cases_data.js` 内联副本一致性、474 条语音引用、页面资源引用、脚本语法与交付物守护。
- 真实修正记录：首版 schema 误将 `board` 写为 array，回归测试判红；核对 6/6 案件实际为 object
  后按实测修正契约并同步 `CONTRACT.md`（提交见分支 `34c5b0d`），未放宽断言。

## 5. 待本人归档（不得虚构）

- 同伴在 5 分钟内按 README 接手跑通的实测记录：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 个人贡献清晰的提交归属说明：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 6. 核查命令

```bash
python -m unittest discover -s tests -v
git log --oneline -- schema/cases.schema.json
```
