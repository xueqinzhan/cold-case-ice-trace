# 冷案冰痕 · COLD CASE / ICE TRACE

《冷案冰痕》游戏产品介绍页。纯静态单页站点，无构建步骤：直接用浏览器打开 `web/index.html` 即可。

- 线上站点（Qoder Sites）：https://cold-case-ice-trace-3vc7kxkr9l0.qoder.zone
- GitHub Pages：https://xueqinzhan.github.io/cold-case-ice-trace/
- 试玩版（同仓库 `web/play/`）：https://xueqinzhan.github.io/cold-case-ice-trace/play/
- 推送到 `main` 后由 `.github/workflows/pages.yml` 自动部署 `web/`

## 内容说明

页面中的剧情、角色（沈砺 / 林晚 / 周叙）、玩法、平台与发售信息目前**均为占位草稿**，用于确认版式与视觉方向。拿到官方设定、美术、截图与发行信息后，应整体替换而非继续扩写。配图由 AI 生成，非游戏实际画面。

## 环境准备

- 现代浏览器（Chrome / Edge / Firefox 等），无需 Node.js、无需安装任何依赖、无需构建。
- Python 3.x：仅用于本地静态服务器预览与运行回归测试（标准库 `unittest`、`http.server`，无第三方包）。
- Git：用于克隆、分支与提交历史核查。

```bash
git clone https://github.com/xueqinzhan/cold-case-ice-trace.git
cd cold-case-ice-trace
```

## 本地预览 / 运行指令

```bash
# 介绍页
python -m http.server 4173 --bind 127.0.0.1 --directory web
# 打开 http://127.0.0.1:4173/

# 试玩版（也可直接用浏览器打开 web/play/index.html，file:// 直开可用）
python -m http.server 4173 --bind 127.0.0.1 --directory web/play
# 打开 http://127.0.0.1:4173/
```

以上命令均已在真实环境实测；若端口 4173 被占用，换成其他端口即可。

## 测试与回归

```bash
python -m unittest discover -s tests -v
```

一条命令跑全量回归（当前 16 个用例，全部通过），覆盖：

- `web/play/cases.json` 是否满足 `schema/cases.schema.json` 数据契约；
- `web/play/cases_data.js` 内联副本与唯一数据源是否一致；
- `web/play/voice_manifest.js` 的每条语音引用是否指向真实 MP3；
- 两个入口页的本地 `src` / `href` 引用是否悬空；
- 根目录 Python 维护脚本、会话导出器与证据包生成器是否可编译；
- 关键交付文档、A1—A8 证据归档结构与脱敏红线是否齐备；
- 异常与边界输入（空值、缺失字段、非法 JSON 结构、悬空引用）是否被校验函数拒绝。

详细契约见 `docs/CONTRACT.md`，5 阶段协同证据链与作业对照见 `docs/EVIDENCE.md`，
A1—A8 归档与复盘数据见 `docs/evidence/`（总表 `FIVE-STAGE-MAP.md`）。

## 三不原则（范围边界声明）

1. 不扩写占位剧情、角色设定、玩法与发售信息——官方素材到位后整体替换。
2. 不引入框架、打包器、云端服务或复杂配置依赖——保持纯静态与离线可用。
3. 不把 AI 生成配图当作游戏实际画面，不新增需联网才能运行的功能。

完整意图、输入输出契约与验收条件见 `PRD.md`；新增需求先经 Issue 评估，由人类决定是否放行。

## 目录

```
web/                      站点源码（index.html / styles.css / app.js / assets）
web/play/                 试玩版游戏本体（Python 项目的纯前端构建，离线案件库模式）
marketing/xiaohongshu/    小红书发布配图（1080×1440）
marketing/qrcode/         站点二维码与品牌卡片，编码至 Qoder Sites 地址
vibe_images/              配图原始生成稿
.github/workflows/        GitHub Pages 部署工作流
schema/cases.schema.json  案件库机器可读数据契约
tests/                    标准库 unittest 回归测试套件
docs/CONTRACT.md          接口与数据契约说明
docs/EVIDENCE.md          5阶段证据链与 A1—A8 作业对照
docs/evidence/             A1—A8 证据归档、5阶段映射、许可排查、平台清单
docs/evidence/ai-sessions/ AI 会话归档规范、会话索引与精简时间线
scripts/export_qoder_session.py  Qoder CN 会话只读导出器
scripts/build_evidence_pack.py   基于真实会话与 Git 历史生成证据归档
AGENTS.md / PRD.md        上下文控制面 / 意图与验收契约
CONTRIBUTING.md           协作与贡献指南
bake_voices.py 等         根目录维护脚本（语音烘焙、分段、本地缓存服务）
```

## 实现要点

- 语义化 HTML + CSS 自定义属性，无框架、无第三方依赖
- 响应式布局（1024 / 900 / 860 / 760 / 560 断点），移动端抽屉导航
- IntersectionObserver 实现滚动显现与当前章节高亮
- 证据图灯箱：Esc / 方向键 / Tab 焦点陷阱
- Canvas 飘雪背景，遵循 `prefers-reduced-motion`

## 配置与数据契约

无服务端 API、无环境变量、无密钥配置。需要同步维护的内部契约：

- `web/play/cases.json` ↔ `web/play/cases_data.js`（`file://` 直开时的内联副本）
- `web/play/voice_manifest.js` ↔ `web/play/voice/*.mp3`（预烘焙语音清单，勿手改）
- 页面本地资源引用 ↔ 实际文件

变更流程与字段约定见 `docs/CONTRACT.md`；变更前后请跑全量回归。

## 已知限制

- 剧情、角色、玩法、平台与发售信息为占位草稿，非官方设定。
- 配图由 AI 生成，非游戏实际画面；其使用限制需按实际素材授权情况另行确认。
- `web/play/voice_manifest.js` 与 `cases_data.js` 为构建期生成文件，勿手工编辑。
- 试玩版依赖浏览器本地能力；`file://` 模式下不走 fetch，由 `cases_data.js` 提供案件库。

## 协作与贡献

新接手者或新 AI 会话请先读 `AGENTS.md`；提交与评审流程见 `CONTRIBUTING.md`（语义化特性分支、原子提交、MR 代码评审、逐行 diff 审查、测试全绿后合入）。

## 许可证

MIT License，见 `LICENSE`。
