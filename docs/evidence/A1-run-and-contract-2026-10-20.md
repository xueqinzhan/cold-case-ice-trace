# A1 · 运行、完成标准与首次交接（2026-10-20）

> 由 `scripts/build_evidence_pack.py` 从真实会话与真实 Git 历史生成；数据源：会话 `d5031123-d02f-4434-8437-0bb7439c9282` 与 `git log main`（重跑可复现）。
> **本文件只承载可核查的事实**。凡涉及主观判断、同伴参与、平台评审的内容均标注 `[待本人填写]`，
> 课程标准明确禁止虚构记录代替实操，请勿用事后补写的叙述替换真实过程产物。

- 对应作业：A1（第1周，8分）
- 5 阶段：1 意图声明 Intent / 4 代码差异与测试 Git Diff & Test
- 关联 Issue：#1
- 关联提交：`52a0dce`
- 工具与模型：Qoder CN（会话 `d5031123`）；仓库协作用 Git / GitHub
- 会话时间范围：2026-10-20 07:56 → 2026-11-13 22:51
- 摘录理由：首个意图声明、首次本地运行与首次原子提交，构成验收契约的起点。
- 脱敏：邮箱、密钥、手机号、JWT 已替换为 `[REDACTED_*]`；本机绝对路径已去除用户名

## 1. 真实意图声明（会话原文）

- 会话第 4 行 · 2026-10-20 07:56：「新建站点」
- 会话第 30 行 · 2026-10-20 07:58：「游戏产品介绍」
- 会话第 54 行 · 2026-10-20 07:59：「冷案冰痕」

## 2. AI 任务拆解（会话中的 TaskCreate）

- 任务 1 `搭建《冷案冰痕》产品介绍页`：在 web/ 目录下用静态 HTML/CSS/JS 实现单页游戏介绍站：主视觉、案件故事、玩法特色、人物、影像画廊、发售信息与页脚。
- 任务 2 `本地预览并验证页面`：启动本地静态服务器，确认页面、资源、交互脚本正常加载。
- 任务 3 `准备并发布站点`：通过 prepare_site 生成草稿并发布，随后打开发布预览。

## 3. 首次运行与验证证据（会话中的真实工具调用，节选 8 条）

- 第 143 行 · 2026-10-20 08:03 · `Bash`：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && python -m http.server 4173 --bind 127.0.0.1 --directory web`
- 第 144 行 · 2026-10-20 08:03 · `Bash`：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && node --check web/app.js && echo "JS OK" && python -c " from html.parser import HTMLParser class P(HTMLParser):     def __init__(self):         super().__init__(`
- 第 154 行 · 2026-10-20 08:03 · `Bash`：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && python -c " from html.parser import HTMLParser class P(HTMLParser):     def __init__(self):         super().__init__(); self.stack=[]     def handle_starttag(se`
- 第 161 行 · 2026-10-20 08:03 · `Bash`：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && ELECTRON_RUN_AS_NODE=1 "C:/Users/<user>/AppData/Local/Programs/Qoder CN/Qoder CN.exe" --check web/app.js && echo "JS OK"`
- 第 193 行 · 2026-10-20 08:04 · `Bash`：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && ELECTRON_RUN_AS_NODE=1 "C:/Users/<user>/AppData/Local/Programs/Qoder CN/Qoder CN.exe" --check web/app.js && echo "JS OK" && curl -s -o /dev/null -w "index %{htt`
- 第 1013 行 · 2026-10-20 08:21 · `Bash`：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && ELECTRON_RUN_AS_NODE=1 "C:/Users/<user>/AppData/Local/Programs/Qoder CN/Qoder CN.exe" --check web/app.js && echo "JS OK" && grep -c 'coldprint-playtest' web/ind`
- 第 1275 行 · 2026-10-20 10:04 · `Bash`：`cd "C:/Users/<user>/Documents/Qoder/2026-10-20/d5031123" && ELECTRON_RUN_AS_NODE=1 "C:/Users/<user>/AppData/Local/Programs/Qoder CN/Qoder CN.exe" --check web/app.js && echo "JS OK" && python -c "from html.parser import H`
- 第 2770 行 · 2026-11-13 20:33 · `Bash`：`cd "C:\Users\<user>\Documents\Qoder\2026-10-20\d5031123\web\play" && node --check game.js && echo SYNTAX_OK`

## 4. 首次原子提交（Git 事实）

- `52a0dce` · 2026-10-20 08:16 · Add Cold Case / Ice Trace product site
- 提交信息正文：Static single-page site for the game, plus marketing images, QR assets and a GitHub Pages workflow that deploys the web directory.
- 变更规模：+2049 / -0 行

## 5. 验收契约与运行指令（现仓库）

- `PRD.md`：意图、IPO、6 条可观察验收条件、范围冻结、已知限制
- `README.md`：环境准备、运行指令、测试用例、三不原则、已知限制（命令均实测）
- 一条命令回归：`python -m unittest discover -s tests -v`

## 6. 待本人归档（不得虚构）

- 个人改动与解释：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 同伴试用反馈：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]
- 干净环境运行截图 / 终端输出：[待本人填写：此栏需真实过程产物，课程标准禁止虚构记录代替实操]

## 7. 核查命令

```bash
git log --oneline --reverse | head -3
git show --stat 52a0dce
python -m unittest discover -s tests -v
```
