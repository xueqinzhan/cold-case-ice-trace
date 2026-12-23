# A8 · 终期工程封包（2026-12-22）

> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；数据源：会话 `d5031123-d02f-4434-8437-0bb7439c9282` 与 `git log main`（重跑可复现）。
> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，
> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。

- 对应作业：A8（第13周，6分）
- 5 阶段：5 决策归档 Final Verdict
- 关联 Issue：#5
- 关联提交：（无，见下方待补做项）
- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub
- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51
- 摘录理由：仓库整洁、测试全绿、版本标签与关键工程决策说明的封包核查。
- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名

## 1. 仓库整洁（现仓库事实）

- `.gitignore` 覆盖 OS/编辑器垃圾文件与 `__pycache__/`、`*.pyc` 等 Python 缓存；
  `tests/test_project.py` 有守护用例确保规则不被删改。
- 目录划分：`web/` 站点、`web/play/` 试玩版、`schema/` 契约、`tests/` 回归、
  `docs/` 文档与证据、`scripts/` 归档工具、`marketing/` 与 `vibe_images/` 素材。

## 2. 完整测试全绿

```
python -m unittest discover -s tests -v
→ OK（全绿，用例数随守护用例递增）
```

## 3. 版本标签与工程归档包

- 真实标签见 `PLATFORM-CHECKLIST.md` 与 `git tag -l`；归档包生成命令：

```bash
git archive --format=zip --output=cold-case-ice-trace-v1.0.0.zip v1.0.0
```

## 4. 关键工程决策说明（有据可查）

- 5 阶段证据链与 A1—A8 对照：`docs/EVIDENCE.md`
- 客观复盘数据：`A7-retrospective-objective-data.md`；主观取舍与反思：`A7-retrospective-subjective.md`
- 带理由的原子提交：见 A7 第 4 节（提交信息原文）

## 5. 待本人完成

- 生成并归档最终工程包（上方命令）：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 确认 `v1.0.0` 打在合入 `main` 后的提交上：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 6. 核查命令

```bash
git status --short
git tag -l -n
python -m unittest discover -s tests -v
```
