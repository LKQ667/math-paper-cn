#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Create a conservative competition_profile.json without inventing rules."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def default_profile(question_count: int, mode: str) -> dict:
    canonical = {"docx_pdf": "docx", "latex_pdf": "latex", "dual": "structured"}[mode]
    required = {"docx_pdf": ["docx", "pdf"], "latex_pdf": ["tex", "pdf"], "dual": ["docx", "tex", "pdf"]}[mode]
    return {
        "schema_version": 1,
        "competition": {"name": None, "year": None, "problem_id": None, "language": "zh-CN", "deadline": None},
        "problem": {"question_count": question_count, "input_files": [], "external_data_allowed": None},
        "output": {
            "mode": mode,
            "canonical_source": canonical,
            "template": None,
            "required_files": required,
            "docx_path": "论文/论文.docx" if mode in {"docx_pdf", "dual"} else None,
            "pdf_path": "论文/论文.pdf",
            "tex_path": "论文/main.tex" if mode in {"latex_pdf", "dual"} else None,
            "editable_equations": mode != "latex_pdf",
            "editable_tables": mode != "latex_pdf",
        },
        "paper": {
            "page_min": None,
            "page_max": None,
            "abstract_one_page": None,
            "abstract_min_chars": None,
            "abstract_max_chars": None,
            "required_sections": [],
            "forbidden_sections": [],
            "figure_min": None,
            "figure_max": None,
            "appendix_code": "per_rules",
        },
        "ai_policy": {
            "allowed": None,
            "disclosure_required": None,
            "report_template": None,
            "disclosure_output": "论文/AI工具使用说明.pdf",
            "use_log": "检查结果/ai_use_log.json",
            "prohibited_uses": [],
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="初始化比赛配置")
    parser.add_argument("--project", required=True)
    parser.add_argument("--questions", type=int, default=1)
    parser.add_argument("--mode", choices=("docx_pdf", "latex_pdf", "dual"), default="docx_pdf")
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    path = project / "competition_profile.json"
    if path.exists() and not args.force:
        raise SystemExit(f"配置已存在，未覆盖: {path}")
    if args.questions < 1:
        raise SystemExit("--questions 必须为正整数")
    path.write_text(json.dumps(default_profile(args.questions, args.mode), ensure_ascii=False, indent=2), encoding="utf-8")
    print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
