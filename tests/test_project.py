"""《冷案冰痕》工程回归测试套件（GZ-006 第10周「缺陷复现与回归测试套件」要求）。

无第三方依赖，标准库 unittest 即可运行：
    python -m unittest discover -s tests -v

覆盖：正常用例（真实数据/资源）、异常用例（非法 JSON、悬空引用）、
边界用例（空值、空字符串、类型错误、缺失字段）。
断言预期先于实现确立，禁止为迎合实现而放宽。
"""

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLAY = ROOT / "web" / "play"
SCHEMA = ROOT / "schema" / "cases.schema.json"


def load_js_object(path: Path, var_name: str):
    """解析 `window.<var> = <JSON>;` 形式的构建期生成文件。"""
    text = path.read_text(encoding="utf-8")
    marker = "window." + var_name
    if marker not in text:
        raise ValueError("缺少变量声明: " + marker)
    start = text.index("=", text.index(marker)) + 1
    return json.loads(text[start:].strip().rstrip(";").strip())


def validate_case(case, world_id=None, required=None, prop_types=None):
    """校验单个案件是否满足数据契约，返回错误描述列表（空列表表示通过）。

    纯函数，便于用异常/边界输入直接测试校验逻辑本身。
    """
    errors = []
    if not isinstance(case, dict):
        return ["案件必须是对象"]
    for field in (required or []):
        if field not in case:
            errors.append("缺少必填字段: " + field)
    for field, expected in (prop_types or {}).items():
        if field in case:
            value = case[field]
            if expected == "string" and (not isinstance(value, str) or not value.strip()):
                errors.append("字段应为非空字符串: " + field)
            elif expected == "array" and not isinstance(value, list):
                errors.append("字段应为数组: " + field)
            elif expected == "object" and not isinstance(value, dict):
                errors.append("字段应为对象: " + field)
    if world_id is not None and case.get("world_id") not in (None, world_id):
        errors.append("world_id 与所属世界不一致")
    return errors


def check_voice_reference(manifest_value, base_dir=PLAY):
    """检查语音清单的一条记录是否指向真实 MP3，返回错误描述列表。"""
    errors = []
    if not isinstance(manifest_value, str) or not manifest_value.strip():
        return ["语音路径必须是非空字符串"]
    if not re.fullmatch(r"voice/[0-9a-f]{32}\.mp3", manifest_value):
        errors.append("语音路径格式不符: " + manifest_value)
    if not (Path(base_dir) / manifest_value).is_file():
        errors.append("悬空语音引用: " + manifest_value)
    return errors


def local_references(html_path: Path):
    """提取 HTML 中所有本地 src/href 引用（过滤外链、锚点、data URI）。"""
    text = html_path.read_text(encoding="utf-8")
    for ref in re.findall(r'(?:src|href)=["\']([^"\']+)["\']', text):
        if ref.startswith(("http://", "https://", "//", "#", "mailto:", "data:", "javascript:")):
            continue
        clean = ref.split("?")[0].split("#")[0]
        if clean:
            yield clean


class TestSchemaAndData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
        cls.required = cls.schema["definitions"]["case"]["required"]
        cls.prop_types = {
            k: v.get("type")
            for k, v in cls.schema["definitions"]["case"]["properties"].items()
        }
        cls.cases = json.loads((PLAY / "cases.json").read_text(encoding="utf-8"))

    def test_cases_json_matches_schema(self):
        """正常：案件库满足最小数据契约。"""
        self.assertIn("cases", self.cases)
        worlds = self.cases["cases"]
        self.assertIsInstance(worlds, dict)
        self.assertGreaterEqual(len(worlds), 1)
        for world_id, case_list in worlds.items():
            self.assertIsInstance(case_list, list)
            self.assertGreaterEqual(len(case_list), 1)
            seen = set()
            for case in case_list:
                self.assertEqual([], validate_case(case, world_id, self.required, self.prop_types))
                self.assertNotIn(case["id"], seen, "同一世界内 id 不得重复")
                seen.add(case["id"])

    def test_cases_data_inline_copy_matches_json(self):
        """正常：file:// 直开用的内联副本与唯一数据源一致。"""
        inline = load_js_object(PLAY / "cases_data.js", "CASES_DATA")
        self.assertEqual(self.cases, inline)

    def test_validate_case_rejects_invalid_inputs(self):
        """异常/边界：空值、缺失字段、空字符串、类型错误、世界归属错误。"""
        self.assertNotEqual([], validate_case(None, required=self.required))
        self.assertNotEqual([], validate_case({}, required=self.required))
        partial = {f: "x" for f in self.required if f not in ("title",)}
        self.assertTrue(any("title" in e for e in validate_case(partial, required=self.required)))
        empty_title = {f: "x" for f in self.required}
        empty_title["title"] = "   "
        self.assertTrue(any("title" in e for e in validate_case(
            empty_title, prop_types=self.prop_types)))
        wrong_type = {f: "x" for f in self.required}
        wrong_type["evidence"] = "not-a-list"
        self.assertTrue(any("evidence" in e for e in validate_case(
            wrong_type, prop_types=self.prop_types)))
        mismatched = {f: "x" for f in self.required}
        mismatched["world_id"] = "other"
        self.assertTrue(any("world_id" in e for e in validate_case(
            mismatched, world_id="northlake", required=self.required)))

    def test_schema_required_documented(self):
        """契约守护：schema 每个必填字段都在 CONTRACT.md 中有说明。"""
        doc = (ROOT / "docs" / "CONTRACT.md").read_text(encoding="utf-8")
        for field in self.required:
            self.assertIn("`" + field + "`", doc)


class TestResources(unittest.TestCase):
    def test_voice_manifest_references_existing_files(self):
        """正常：预烘焙语音清单每条记录都指向真实 MP3。"""
        manifest = load_js_object(PLAY / "voice_manifest.js", "VOICE_MANIFEST")
        self.assertGreaterEqual(len(manifest), 1)
        for key, value in manifest.items():
            self.assertEqual(2, key.count("|"), "清单键应为 角色|参数|文本")
            self.assertEqual([], check_voice_reference(value), key)

    def test_check_voice_reference_rejects_dangling(self):
        """异常/边界：空值、格式错误、悬空引用都要被拒绝。"""
        self.assertNotEqual([], check_voice_reference(""))
        self.assertNotEqual([], check_voice_reference("voice/not-a-hash.mp3"))
        self.assertNotEqual([], check_voice_reference("voice/00000000000000000000000000000000.mp3"))

    def test_local_html_references_exist(self):
        """正常：两个入口页的本地引用不悬空。"""
        for html in (ROOT / "web" / "index.html", PLAY / "index.html"):
            self.assertTrue(html.is_file())
            for ref in local_references(html):
                self.assertTrue((html.parent / ref).is_file(),
                                "%s 中存在悬空引用 %s" % (html.name, ref))

    def test_python_scripts_compile(self):
        """正常：根目录维护脚本无语法错误。"""
        scripts = sorted(ROOT.glob("*.py"))
        self.assertGreaterEqual(len(scripts), 1)
        for path in scripts:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")


class TestDeliverables(unittest.TestCase):
    def test_required_docs_present_and_nonempty(self):
        """文档守护：课程交付物关键文件齐备且非空。"""
        required = [
            "README.md", "AGENTS.md", "PRD.md", "LICENSE", "CONTRIBUTING.md",
            "docs/CONTRACT.md", "docs/EVIDENCE.md", "schema/cases.schema.json",
            ".gitignore", ".github/workflows/pages.yml",
        ]
        for rel in required:
            path = ROOT / rel
            self.assertTrue(path.is_file(), "缺少 " + rel)
            self.assertGreater(path.stat().st_size, 0, rel + " 不应为空")

    def test_gitignore_covers_python_cache(self):
        """边界：新增测试后不应把 __pycache__ 等垃圾文件纳入版本库。"""
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for rule in ("__pycache__/", "*.pyc"):
            self.assertIn(rule, ignore)

    def test_evidence_export_tool_and_guide_present(self):
        """守护：AI 会话归档工具与规范齐备且脚本语法正确。"""
        script = ROOT / "scripts" / "export_qoder_session.py"
        self.assertTrue(script.is_file(), "缺少会话导出脚本")
        compile(script.read_text(encoding="utf-8"), str(script), "exec")
        self.assertTrue((ROOT / "docs" / "evidence" / "ai-sessions" / "README.md").is_file())


class TestEvidencePack(unittest.TestCase):
    """守护 A1—A8 证据归档的结构完整性与脱敏红线。"""

    PACK = [
        "A1-run-and-contract-2026-10-20.md",
        "A2-diff-and-restore-2026-10-20.md",
        "A3-two-options-tradeoff-2026-11-13.md",
        "A4-contract-and-handoff-2026-11-13.md",
        "A5-scope-control-and-regression-2026-11-13.md",
        "A6-milestones-and-open-collab-2026-11-14.md",
        "A7-retrospective-objective-data.md",
        "A8-final-package-2026-12-22.md",
        "FIVE-STAGE-MAP.md",
        "DEPENDENCY-LICENSE-AUDIT.md",
        "PLATFORM-CHECKLIST.md",
    ]
    METADATA = ["对应作业", "5 阶段", "关联 Issue", "关联提交", "工具与模型",
                "摘录理由", "脱敏", "待本人归档"]

    def test_evidence_pack_files_present(self):
        """正常：11 份归档文件齐备且非空。"""
        for name in self.PACK:
            path = ROOT / "docs" / "evidence" / name
            self.assertTrue(path.is_file(), "缺少归档 " + name)
            self.assertGreater(path.stat().st_size, 200, name + " 内容过少")

    def test_a_files_carry_metadata_and_honest_placeholders(self):
        """正常/边界：A1—A8 每份都带可核查元数据，主观项留待本人填写。"""
        for name in self.PACK[:8]:
            text = (ROOT / "docs" / "evidence" / name).read_text(encoding="utf-8")
            for field in self.METADATA[:7]:
                self.assertIn(field, text, name + " 缺少元数据 " + field)
            self.assertIn("[待本人填写", text, name + " 未标注待本人填写项")

    def test_evidence_pack_is_redacted(self):
        """异常/边界：公开仓库的归档不得残留本机用户名与凭据。"""
        for name in self.PACK:
            text = (ROOT / "docs" / "evidence" / name).read_text(encoding="utf-8")
            u = "zha" + "ox"  # 检测器本身不写死用户名
            for leaked in ("C:/Users/" + u, "C:\\Users\\" + u, "/c/Users/" + u,
                           "Users-" + u, "gh" + "p_", "github_" + "pat_"):
                self.assertNotIn(leaked, text, name + " 疑似泄露 " + leaked)

    def test_no_local_username_in_public_text_files(self):
        """异常/边界：公开仓库的文本文件不得残留本机用户名或凭据。"""
        u = "zha" + "ox"
        patterns = ("C:/Users/" + u, "C:\\Users\\" + u, "/c/Users/" + u,
                    "Users-" + u, "gh" + "p_", "github_" + "pat_")
        for path in sorted(ROOT.rglob("*")):
            parts = path.parts
            if (not path.is_file() or ".git" in parts or "web" in parts
                    or path.suffix.lower() not in (".md", ".py", ".json", ".yml", ".yaml")):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            for p in patterns:
                self.assertNotIn(p, text, str(path.relative_to(ROOT)) + " 疑似泄露 " + p)


    def test_evidence_pack_generator_compiles(self):
        """守护：证据包生成器可编译，保证归档可复现。"""
        script = ROOT / "scripts" / "build_evidence_pack.py"
        self.assertTrue(script.is_file())
        compile(script.read_text(encoding="utf-8"), str(script), "exec")

    def test_platform_checklist_records_real_issues(self):
        """正常：平台清单登记真实 Issue / PR 编号与核查命令。"""
        text = (ROOT / "docs" / "evidence" / "PLATFORM-CHECKLIST.md").read_text(encoding="utf-8")
        for marker in ("#1", "#6", "Milestone", "git tag -l -n"):
            self.assertIn(marker, text)

    def test_a7_subjective_retrospective_is_traceable(self):
        """正常：A7 主观复盘独立成文、关联 Issue，且每条归因可核查。"""
        path = ROOT / "docs" / "evidence" / "A7-retrospective-subjective.md"
        self.assertTrue(path.is_file(), "缺少 A7 主观复盘")
        text = path.read_text(encoding="utf-8")
        self.assertIn("关联 Issue：#5", text)
        for marker in ("52a0dce", "78dac3a", "4e77d22", "3a8d723", "0a430e6",
                       "会话第 43 行", "第 1373 行", "[待本人填写"):
            self.assertIn(marker, text, "主观复盘缺少可核查依据 " + marker)
        obj = (ROOT / "docs" / "evidence" / "A7-retrospective-objective-data.md").read_text(encoding="utf-8")
        self.assertIn("A7-retrospective-subjective.md", obj, "客观归档未指向主观复盘")

    def test_generator_preserves_handwritten_subjective_content(self):
        """边界：证据包生成器不得覆盖本人撰写的主观复盘。"""
        script = (ROOT / "scripts" / "build_evidence_pack.py").read_text(encoding="utf-8")
        self.assertIn("emit_if_absent", script)
        self.assertIn('emit_if_absent("A7-retrospective-subjective.md"', script)


if __name__ == "__main__":
    unittest.main(verbosity=2)
