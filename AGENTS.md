# AGENTS.md · 项目上下文与协同控制面

> 用途：任何新开启的 AI 会话或新接手的同伴，先读本文件，再动手改代码。
> 对应课程：《人机协同编程与工作流基础》（GZ-006，2026.09.20-r1）第7周「巴别塔与上下文工程」要求。

## 1. 项目意图

《冷案冰痕 · COLD CASE / ICE TRACE》游戏产品介绍页 + 同仓库 `web/play/` 试玩版。
**纯静态、无构建步骤、无第三方依赖**：直接用浏览器打开 `web/index.html`，或用本地静态服务器预览。
推送到 `main` 后由 `.github/workflows/pages.yml` 自动把 `web/` 部署到 GitHub Pages。

## 2. 三不原则（Out-of-Scope Rule）

本项目当前绝不做的三件事：

1. **不扩写占位剧情、角色设定、玩法与发售信息。** 页面内容目前是确认版式与视觉方向的占位草稿，拿到官方设定、美术、截图与发行信息后应整体替换，而不是继续加长。
2. **不引入框架、打包器、云端服务或需要复杂配置的依赖。** 保持语义化 HTML + CSS 自定义属性 + 原生 JS，`file://` 直开可用，`web/play/` 离线案件库模式不被破坏。
3. **不把 AI 生成配图当作游戏实际画面，不新增需联网才能运行的功能。** 配图由 AI 生成，仅用于版式验证；新增资源须可随仓库离线分发。

范围变更先写 Issue 说明取舍理由，再由人类决定是否放行；不得由 AI 自行扩大需求。

## 3. 接口 / 数据契约

本项目无服务端 API，契约体现为静态数据文件与资源引用，详见 `docs/CONTRACT.md` 与 `schema/cases.schema.json`：

- `web/play/cases.json`：案件库唯一数据源，结构为 `{"cases": {<world_id>: [<case>...]}}`；每个 case 必含 `id`、`title`、`world_id`、`culprit`、`clock`、`nodes`、`suspects`、`evidence`、`testimony`、`timeline`、`board`，`endings` 可选。
- `web/play/cases_data.js`：`window.CASES_DATA`，为 `file://` 直开时的内联副本，必须与 `cases.json` 一致。
- `web/play/voice_manifest.js`：`window.VOICE_MANIFEST`，键为 `语音角色|参数|文本`，值为 `voice/<hash>.mp3` 相对路径；**每个被引用的 MP3 必须在仓库中存在**（构建期生成，勿手改）。
- `web/play/index.html`：所有 `src` / `href` 本地引用必须指向真实文件。

向 AI 提出修改请求时必须附带上述契约约束，严禁由 AI 自行捏造字段名或数据格式。

## 4. 关键文件说明

| 路径 | 作用 |
| --- | --- |
| `web/index.html` / `styles.css` / `app.js` | 产品介绍页（语义化 HTML、响应式、灯箱、飘雪 Canvas） |
| `web/play/index.html` + `game.js` | 试玩版游戏本体与入口 |
| `web/play/cases.json` / `cases_data.js` | 案件库数据源与离线内联副本 |
| `web/play/voice_manifest.js` / `voice/*.mp3` | 预烘焙语音清单与音频资源 |
| `bake_voices.py` / `add_segments.py` / `cache_server.py` | 根目录维护脚本（语音烘焙、分段、本地缓存服务） |
| `.github/workflows/pages.yml` | main 分支推送后部署 `web/` |
| `tests/test_project.py` | 回归测试套件（标准库 unittest，无第三方依赖） |
| `PRD.md` / `docs/EVIDENCE.md` / `CONTRIBUTING.md` | 意图与验收、证据链与作业清单、协作约定 |

## 5. 运行与测试指令（须实测后再写入文档）

```bash
# 本地预览介绍页
python -m http.server 4173 --bind 127.0.0.1 --directory web
# 打开 http://127.0.0.1:4173/

# 试玩版：直接打开 web/play/index.html，或改用 --directory web/play

# 全量回归测试（一条命令）
python -m unittest discover -s tests -v
```

## 6. AI 协同控制面准则（人机协同编程课程要求）

1. **意图先于代码**：没有明确需求描述与输入输出契约，不得直接让 AI 写代码。
2. **人类行使审查**：AI 生成的每行代码均须逐行 `git diff` 阅读，禁止盲目全量接受。
3. **单工作区串行写入**：避免多个 AI 会话并发写同一工作区，单次修改范围原则上不超过 2 个相关函数/文件。
4. **安全与脱敏红线**：真实 API 密钥、个人敏感数据、未授权资源不得入库或上传公网。
5. **测试预期先于实现**：正常、异常、边界用例先确立，禁止为迎合 AI 实现而篡改断言。
6. **故障如实记录**：网络或 AI 服务异常时切换离线方案，真实协同环节记为待补做项，严禁用虚构记录代替实操。
