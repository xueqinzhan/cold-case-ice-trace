# AI 会话记录的证据化归档规范

> 面向《人机协同编程与工作流基础》（GZ-006）「不可伪造的 5 阶段人机协同证据链」与 A1—A8 过程性作业。
> **课程不按对话长度评分**，也不接受期末突击补写的报告。对话记录的作用是证明「人机分工」与「决策过程」，必须与 `git diff`、测试输出、提交 hash 串成可核查的链。

## 1. 本项目的对话数据在哪

开发《冷案冰痕》时用的会话保存在 **Qoder CN** 的本地数据目录（通义灵码 VSCode 插件的 `.lingma` 目录里只有 `qwen-api-demo` 项目的 2 个无关会话，且消息字段加密，不是本项目证据来源）：

`<用户目录>` 指本机用户主目录（公开仓库不写死绝对路径），下列路径中的 `d5031123` 为会话标识。

| 数据 | 路径 | 内容 |
| --- | --- | --- |
| 主会话 | `<用户目录>\.qoder-cn\projects\C--Users-<用户名>-Documents-Qoder-2026-10-20-d5031123\d5031123-d02f-4434-8437-0bb7439c9282.jsonl` | 12.7MB / 6452 行，2026-10-20 → 2026-11-13；1229 条 user、2368 条 assistant、47 个文件快照 |
| 任务清单 | `<用户目录>\.qoder-cn\tasks\d5031123-d02f-4434-8437-0bb7439c9282\*.json` | 21 个任务，含 subject / description / status，天然对应「意图声明」与「可验收微里程碑」 |
| 子代理会话 | 同 `projects/.../d5031123.../subagents/*.jsonl` | Explore / Plan 子任务记录 |
| 文件快照 | `<用户目录>\.qoder-cn\file-history\d5031123-d02f-4434-8437-0bb7439c9282\*@vN` | 每次变更的文件版本，可与 `git diff` 交叉核对 |

另有 `session-7572839c...jsonl`（7.5MB）等同项目相关会话，可用同一脚本分别导出。

## 2. 先生成索引，不要直接提交原始文件

```bash
python scripts/export_qoder_session.py \
  --session "$(ls "$HOME"/.qoder-cn/projects/*/d5031123-*.jsonl | head -1)" \
  --tasks "$HOME/.qoder-cn/tasks/d5031123-d02f-4434-8437-0bb7439c9282" \
  --out docs/evidence/ai-sessions --max 120 --clip 400

# 按关键词挑关键决策片段（推荐用于 A5 / A7）
python scripts/export_qoder_session.py --session <同上> --out docs/evidence/ai-sessions \
  --keyword "分支" --from 2026-11-01 --to 2026-11-14 --max 60
```

脚本只读源文件、自动脱敏，产出 `session-*-index.md`（会话概览 + 任务清单）与 `session-*-transcript.md`（精简时间线）。**这两份是定位材料，不是证据正文**，不要当成作业交上去就完事。

## 3. 5 阶段证据链怎么落

| 阶段 | 从对话里取什么 | 必须关联什么 |
| --- | --- | --- |
| 1 意图声明 Intent | 首个 user 输入「新建站点」、`tasks/1.json` 的 subject/description | `PRD.md`、对应 Issue |
| 2 方案设计 AI Plan | assistant 的 `text` / `thinking` 中关于拆解与影响文件范围的片段 | 对应任务编号、计划文件名 |
| 3 人类审查 Human Review | user 的追问、否决、纠偏；明确「不做什么」的对话 | 三不原则、`AGENTS.md` 控制面准则 |
| 4 代码差异与测试 Git Diff & Test | 工具调用/文件快照片段 | `git log -p <hash>`、`git diff`、测试输出、回归套件 |
| 5 决策归档 Final Verdict | 采纳/放弃方案的结论性对话 | 原子提交 hash、提交信息、`git tag` |

## 4. 归档文件规范

放在 `docs/evidence/`，命名 `<A编号>-<主题>-<日期>.md`，截图同名 `.png`。**事实部分已由 `scripts/build_evidence_pack.py` 从真实会话与 Git 历史自动生成**（见 `docs/EVIDENCE.md` 第 6 节）；人工只需在标注 `[待本人填写]` 的栏目补真实过程产物，不要改写自动生成的摘录。每份文件开头写清元数据：

```markdown
# A5 · 范围控制与差异审查记录（2026-11-13）

- 对应作业：A5（第10周，8分）
- 5 阶段：3 人类审查 / 4 代码差异与测试
- 关联 Issue：#12
- 关联提交：34c5b0d、619d09d（可用 git log -p 核对）
- 工具与模型：Qoder CN / 会话 d5031123（2026-10-20 → 11-13）
- 摘录理由：该段对话解释了为何按实测修正 board 契约而非放宽断言
- 脱敏：邮箱、密钥、手机号已替换为 [REDACTED_*]

## 对话摘录（原文关键片段）
> ...

## 与 diff / 测试的对应
...
```

## 5. 提交步骤

```bash
git switch -c feat/issue-3-evidence-a5
# 在 docs/evidence/A5-...md 的 [待本人填写] 栏目补真实记录，必要时附同名 .png
git add docs/evidence/A5-scope-control-and-regression-2026-11-13.md
git commit -m "docs: 补齐 A5 范围控制与评审记录（关联 #3）"
git push -u origin feat/issue-3-evidence-a5
# 在 GitHub 开 PR，描述里引用证据文件与对应 commit hash，请同伴评审后合入
```

要求：一个证据文件 = 一次原子提交；提交信息关联 Issue（真实编号见 `PLATFORM-CHECKLIST.md`）与 A 编号；PR 描述把「对话 → diff → 测试输出 → 提交」串起来。

**A7 主观复盘的专属落点**：`docs/evidence/A7-retrospective-subjective.md` 由生成器用 `emit_if_absent` 保护，重跑不会覆盖，可反复修改。改完用一次原子提交上传，PR `#6` 会自动带上：

```bash
git add docs/evidence/A7-retrospective-subjective.md
git commit -m "docs: 补写 A7 主观复盘与本人确认（关联 #5）"
git push origin feat/gz-006-deliverables
```

不用命令行也可以：在 GitHub 打开该文件 → 点铅笔图标编辑 → 页面底部填提交信息「docs: 补写 A7 主观复盘与本人确认（关联 #5）」→ Commit changes 到 `feat/gz-006-deliverables` 分支。

## 6. 脱敏与「不要交什么」

自动脱敏覆盖邮箱、密钥/token、手机号、JWT；人工再检查一遍账号名、绝对路径中的用户名、未公开设定。GitHub 是公开仓库，公开前逐份确认。

**不要**：
- 不要把 12.7MB 原始 `.jsonl` 整包入库（课程明确摒弃按对话长度评价，且含大量无关工具输出）；
- 不要提交加密密文或无上下文的截图；
- 不要把 `.lingma` 里 `qwen-api-demo` 的会话当成本项目证据；
- 不要事后补写「AI 当时是这样建议的」——课程标准禁止虚构记录代替实操；
- 不要只交对话记录而不交 `git diff` / 测试输出 / 提交 hash，A7 要求「用提交日志、diff 规模、测试修复率说话」。

## 7. 与 A1—A8 的对应

- **A4**（第7周）：会话中的上下文约束与 `AGENTS.md` 落地过程。
- **A5**（第10周）：三不原则执行、MR 评审、回归测试与修复的对话片段。
- **A6**（第12周）：21 个任务清单正好是「可验证微里程碑」证据。
- **A7**（第13周）：基于 `git log`、diff 规模、测试修复率的客观归因 + 会话中的人机分工片段。
- **A8**（第13周）：只把与关键工程决策相关的少量摘录纳入终期封包，其余保留在本地。
