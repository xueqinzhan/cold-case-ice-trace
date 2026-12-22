# CONTRIBUTING.md · 协作与贡献指南

> 对应课程要求：特性分支工作流、原子提交、合并请求与同伴代码评审、语义化分支名、提交关联 Issue。

## 1. 基本流程

1. 先有 Issue / 意图说明，再动代码；明确输入输出契约与验收条件。
2. 从 `main` 建语义化特性分支：`feat/issue-12-filter`、`fix/issue-15-voice-path`；探索性方案可用 `feat/plan-a-*`、`feat/plan-b-*` 双分支对比后择优合并。
3. 小步原子提交：一个提交只做一件可独立运行、可独立回退的事；提交信息中关联 Issue 号。
4. 发起 MR/PR 前先在本地逐行 `git diff`，并跑全量回归：`python -m unittest discover -s tests -v`。
5. 至少一位同伴做代码评审，关注逻辑陷阱、未捕获异常与契约破坏；评审意见须有实质回复后才合入。
6. 合入后删除已废弃分支；`main` 保持随时绿色可运行。

## 2. 提交信息约定

```
<type>: <一句话说明>（关联 #<Issue号>）

type: feat | fix | docs | test | refactor | chore
```

示例：`docs: 补齐 README 无损交接信息（关联 #12）`

## 3. AI 参与约定

- 新会话先载入 `AGENTS.md` 作为系统上下文。
- 单工作区串行写入，避免多个 AI 会话并发修改同一文件。
- AI 输出必须逐行审查差异，禁止盲目全量接受；测试断言不得为迎合实现而放宽。
- 密钥、个人敏感数据、未授权素材禁止入库。

## 4. 资源与契约变更

- `web/play/cases.json` 与 `web/play/cases_data.js` 必须同步更新，并用 `tests` 中的一致性用例验证。
- 新增语音须同步更新 `web/play/voice_manifest.js` 并放入对应 MP3，避免悬空引用。
- 新增本地引用（`src` / `href`）须确保文件真实存在；文档中的命令须实测后写入。

## 5. 许可证

本项目采用 MIT License（见 `LICENSE`）。第三方素材与 AI 生成配图的使用限制见 `README.md`「已知限制」。
