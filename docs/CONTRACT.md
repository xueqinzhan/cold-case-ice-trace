# CONTRACT.md · 接口与数据契约

> 对应课程第5周「概念完整性与 Schema 契约」、第9周「文本合并成功不等于行为正确」。
> 本项目为纯静态站点，无服务端 API；契约体现为**静态数据文件结构与资源引用的一致性**。机器可读版本见 `schema/cases.schema.json`。

## 1. 案件库契约（唯一数据源）

`web/play/cases.json`：`{"cases": {"<world_id>": [<case>, ...]}}`

每个 case 的必填字段（见 `schema/cases.schema.json` 的 `definitions.case.required`）：

`id`、`title`、`world_id`、`culprit`、`clock`、`nodes`、`suspects`、`evidence`、`testimony`、`timeline`、`board`；`endings` 为可选对象。

约定：

- `world_id` 必须与所在 `cases` 的键一致；`id` 在同一世界内不重复。
- 字段命名统一使用现有 snake_case（如 `world_id`），禁止出现 `worldId` 之类的混用，避免类似 `userId` / `user_id` 的静默不一致。
- 数组类字段（`suspects`、`evidence`、`testimony`、`timeline`、`nodes`）保持数组类型；`clock`、`board`、`endings` 保持对象类型（`board` 为推理板配置对象，不是数组）。

## 2. 离线副本契约

`web/play/cases_data.js` 以 `window.CASES_DATA = <JSON>;` 形式内联同一份案件库，供 `file://` 直开（浏览器禁用 fetch）时使用。

**必须与 `cases.json` 逐字节语义一致**：任何数据变更须同步两处，否则视为契约破坏。由 `tests/test_project.py` 的一致性用例守护。

## 3. 语音清单契约

`web/play/voice_manifest.js` 以 `window.VOICE_MANIFEST = <JSON>;` 形式给出：

- 键格式：`语音角色|参数|文本`（例：`zh-CN-YunyangNeural|+6%+4Hz+0%|...`）
- 值格式：`voice/<hash>.mp3`，相对 `web/play/` 目录

约定：每个被引用的 MP3 必须真实存在于 `web/play/voice/`，且不应存在大量未被清单引用的孤儿资源。该文件为构建期由 `bake_voices.py` 生成，**勿手改**。

## 4. 页面资源引用契约

`web/index.html` 与 `web/play/index.html` 中所有本地 `src` / `href` 必须指向真实文件（忽略 `?v=` 之类的缓存参数与 `#` 锚点、外部 http(s) 链接）。新增资源引用后须跑回归测试，缺失即判红。

## 5. 契约测试与变更流程

```bash
python -m unittest discover -s tests -v
```

- 正常用例：现有完整案件库与语音清单应全部通过。
- 异常/边界用例：非法 JSON、缺失必填字段、空字符串标题、悬空 MP3 引用都应被校验函数拒绝。

变更流程：先改数据源 → 同步离线副本/清单 → 更新 `schema/cases.schema.json` 与本文档 → 跑全量回归 → 发起 MR 由同伴评审。严禁由 AI 自行捏造字段名或跳过一致性检查。
