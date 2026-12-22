# 5 阶段证据链 · 真实材料映射总表

> 由 `scripts/build_evidence_pack.py` 生成。课程标准要求「不可伪造的 5 阶段人机协同证据链」，
> 本表把每一阶段指向仓库内可核查的真实文件与命令，不指向虚构记录。

| 阶段 | 真实证据载体 | 核查方式 |
| --- | --- | --- |
| 1 意图声明 Intent | `PRD.md`、`A1-run-and-contract-2026-10-20.md` 的会话原文、21 个任务清单、GitHub Issue | `git log --oneline`、Issue 页面 |
| 2 方案设计 AI Plan | `A3-two-options-tradeoff-2026-11-13.md`（AskUserQuestion 原文）、`A4` 的 ExitPlanMode 范围声明、TaskCreate 记录 | 会话行号 + `docs/evidence/ai-sessions/session-*-index.md` |
| 3 人类审查 Human Review | `A5` 的人类纠偏 / 打断 / 缺陷复现指令原文、`AGENTS.md` 控制面准则 | 会话行号、`git log -p` |
| 4 代码差异与测试 Git Diff & Test | `A2` 的 diff/status 命令、`tests/test_project.py`、`docs/CONTRACT.md`、会话中的 node/python 校验命令 | `python -m unittest discover -s tests -v` |
| 5 决策归档 Final Verdict | 带多行理由的原子提交、`A7` 客观复盘数据、版本标签、`A8` 封包核查 | `git show <hash>`、`git tag -l` |

## 证据文件清单

- A1—A8 各一份（本目录）
- `ai-sessions/README.md`：归档规范；`ai-sessions/session-*-index.md` 与 `*-transcript.md`：定位材料（非证据正文）
- `DEPENDENCY-LICENSE-AUDIT.md`：第三方依赖与许可兼容排查
- `PLATFORM-CHECKLIST.md`：Issue / Milestone / PR / 标签的真实平台记录
- `FIVE-STAGE-MAP.md`：本文件

## 边界声明

自动生成的索引与时间线**不是证据正文**；课程明确摒弃按对话长度评分。
凡标注 `[待本人填写]` 的栏目必须由真实过程产生，禁止用事后叙述替换。
