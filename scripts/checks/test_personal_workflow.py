#!/usr/bin/env python
# -*- coding: utf-8 -*-

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from competition import validate_profile


CHECK_DIR = Path(__file__).resolve().parent


def profile(question_count: int = 1) -> dict:
    return {
        "schema_version": 1,
        "competition": {},
        "problem": {"question_count": question_count, "input_files": []},
        "output": {
            "mode": "docx_pdf",
            "canonical_source": "docx",
            "required_files": ["docx", "pdf"],
            "docx_path": "论文/论文.docx",
            "pdf_path": "论文/论文.pdf",
            "tex_path": None,
        },
        "paper": {
            "page_min": None,
            "page_max": None,
            "abstract_min_chars": None,
            "abstract_max_chars": None,
            "figure_min": None,
            "figure_max": None,
            "required_sections": [],
            "forbidden_sections": [],
        },
        "ai_policy": {"allowed": None, "disclosure_required": None, "prohibited_uses": []},
    }


def run_check(name: str, project: Path) -> dict:
    output = project / f"{name}.json"
    subprocess.run(
        [sys.executable, str(CHECK_DIR / f"{name}.py"), "--project", str(project), "--output", str(output)],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    return json.loads(output.read_text(encoding="utf-8"))


class PersonalWorkflowTests(unittest.TestCase):
    def test_profile_rejects_conflicting_canonical_source(self) -> None:
        data = profile()
        data["output"]["canonical_source"] = "latex"
        self.assertTrue(any("canonical_source=docx" in item for item in validate_profile(data)))

    def test_model_card_requires_failure_boundaries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            (project / "competition_profile.json").write_text(json.dumps(profile(), ensure_ascii=False), encoding="utf-8")
            card = project / "Q1" / "model_card.json"
            card.parent.mkdir()
            card.write_text(json.dumps({"task": "预测"}, ensure_ascii=False), encoding="utf-8")
            report = run_check("check_model_cards", project)
            self.assertFalse(report["ok"])
            self.assertTrue(any("failure_boundaries" in item for item in report["errors"]))

    def test_professional_review_blocks_unresolved_blocker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            reviews = project / "reviews"
            reviews.mkdir()
            blocker = {
                "review_type": "statistical",
                "reviewer_role": "independent",
                "verdict": "revise",
                "issues": [{
                    "id": "S-1",
                    "severity": "blocker",
                    "claim": "结论稳健",
                    "evidence": "未做样本外检验",
                    "impact": "结论可能失效",
                    "recommendation": "增加验证",
                    "status": "open",
                }],
            }
            for kind in ("statistical", "domain", "competition", "reproducibility"):
                data = blocker if kind == "statistical" else {
                    "review_type": kind,
                    "reviewer_role": "independent",
                    "verdict": "accept",
                    "issues": [],
                }
                (reviews / f"{kind}_review.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            (reviews / "review_summary.json").write_text('{"open_blockers": 1}', encoding="utf-8")
            report = run_check("check_professional_review", project)
            self.assertFalse(report["ok"])
            self.assertTrue(any("未关闭的阻断意见" in item for item in report["errors"]))

    def test_paper_profile_enforces_configured_page_limit(self) -> None:
        from pypdf import PdfWriter

        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            data = profile()
            data["paper"]["page_max"] = 1
            (project / "competition_profile.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            paper = project / "论文"
            paper.mkdir()
            (paper / "paper.md").write_text("# 摘要\n\n测试。\n\n# 结论\n\n完成。", encoding="utf-8")
            writer = PdfWriter()
            writer.add_blank_page(width=595, height=842)
            writer.add_blank_page(width=595, height=842)
            with (paper / "论文.pdf").open("wb") as handle:
                writer.write(handle)
            report = run_check("check_paper_profile", project)
            self.assertFalse(report["ok"])
            self.assertTrue(any("大于配置上限" in item for item in report["errors"]))

    def test_ai_disclosure_is_required_only_when_configured(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp)
            data = profile()
            data["ai_policy"].update({
                "allowed": True,
                "disclosure_required": True,
                "disclosure_output": "论文/AI说明.pdf",
                "use_log": "检查结果/ai_use_log.json",
            })
            (project / "competition_profile.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            report = run_check("check_ai_compliance", project)
            self.assertFalse(report["ok"])
            self.assertTrue(any("AI 使用披露" in item for item in report["errors"]))

    def test_ooxml_document_has_editable_text(self) -> None:
        scripts = CHECK_DIR.parent / "documents"
        sys.path.insert(0, str(scripts))
        try:
            from docx_pipeline import docx_stats
        finally:
            sys.path.pop(0)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "paper.docx"
            xml = (
                '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
                '<w:body><w:p><w:r><w:t>可编辑正文</w:t></w:r></w:p></w:body></w:document>'
            )
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", xml)
            stats, text = docx_stats(path)
            self.assertGreaterEqual(stats["editable_paragraphs"], 1)
            self.assertEqual(text, "可编辑正文")


if __name__ == "__main__":
    unittest.main()
