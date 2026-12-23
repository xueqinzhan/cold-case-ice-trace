# 平台协作记录清单（Issue / Milestone / PR / 标签）

> 由 `scripts/build_evidence_pack.py` 生成；平台数据读取自 GitHub 公开 API（只读、无需凭据）。
> 平台侧记录必须真实产生；本文件只登记可核查的编号与命令，不代写同伴评审意见。

## 1. 分支

```
* feat/gz-006-deliverables
  main
  remotes/origin/HEAD -> origin/main
  remotes/origin/feat/gz-006-deliverables
  remotes/origin/main
```

## 2. 版本标签（生成时快照，最终以 `git tag -l -n` 为准）

```
v1.0.0          Release v1.0.0
v1.0.0-rc1      v1.0.0-rc1: 候选交付（GZ-006 第12周）
```

## 3. Milestone（公开 API 真实记录）

| # | 名称 | 状态 | Issue 数 |
| --- | --- | --- | --- |
| 1 | v1.0.0 终期封包（GZ-006） | open | 7 开 / 0 闭 |

## 4. Issue / PR 看板（公开 API 真实记录）

| # | 类型 | 状态 | 标题 | 对应作业 |
| --- | --- | --- | --- | --- |
| #1 | Issue | open | A1 运行证据与验收契约归档 | A1 |
| #2 | Issue | open | A2 差异审查与受控恢复实操 | A2 |
| #3 | Issue | open | A5 范围裁剪决策与技术拒绝函 | A5 |
| #4 | Issue | open | A6 同伴盲测复现与文档改进 PR | A6 |
| #5 | Issue | open | A7 复盘报告主观部分与 A8 终期封包 | A7 |
| #6 | PR | open | docs: 补齐 GZ-006 工程交付物与 5 阶段证据归档 | — |
| #7 | Issue | open | A3 双方案探索与取舍记录 | A3 |
| #8 | Issue | open | A4 系统契约、上下文与无损交接 | A4 |

## 5. 提交信息关联 Issue

后续提交按 `feat/issue-<N>-<slug>` 语义化分支，提交信息以「（关联 #N）」结尾；
已有提交不重写历史，其关联性在本目录 A 编号文件的「关联 Issue / 关联提交」字段中建立。

## 6. 待本人在平台真实完成

- ≥2 处实质评审意见及回复：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 同伴盲测复现报告与文档改进 PR：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 冻结下一稳定版功能清单（Milestone 已建立，内容待本人确认）：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 7. 核查命令

```bash
git branch -a
git tag -l -n
git log --graph --oneline --decorate --all
```
