#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Enforce only the paper constraints declared by the current competition."""

from __future__ import annotations

import re
import zipfile
from pathlib import Path

from common import load_json, project_arg, read_text, write_report
from competition import load_profile


def markdown_abstract(text: str) -> str | None:
    match = re.search(r"(?ms)^#{1,6}\s*摘要\s*$\n(.*?)(?=^#{1,6}\s+|\Z)", text)
    return match.group(1).strip() if match else None


def markdown_sections(text: str) -> list[str]:
    return [item.strip() for item in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*$", text)]


def docx_media_count(path: Path) -> int:
    if not zipfile.is_zipfile(path):
        return 0
    with zipfile.ZipFile(path) as archive:
        return sum(1 for name in archive.namelist() if name.startswith("word/media/") and not name.endswith("/"))


def pdf_pages(path: Path) -> int | None:
    try:
        from pypdf import PdfReader

        return len(PdfReader(str(path)).pages)
    except Exception:
        return None


def main() -> int:
    parser = project_arg("按 competition_profile.json 检查论文页数、摘要、章节和图量")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    profile, errors = load_profile(project)
    rules = profile.get("paper", {})
    output = profile.get("output", {})
    paper_dir = project / "论文"
    markdown = paper_dir / "paper.md"
    text = read_text(markdown) if markdown.is_file() else ""
    sections = markdown_sections(text)

    pdf_path = (project / output["pdf_path"]).resolve() if isinstance(output.get("pdf_path"), str) else None
    pages = pdf_pages(pdf_path) if pdf_path and pdf_path.is_file() else None
    if rules.get("page_min") is not None and (pages is None or pages < rules["page_min"]):
        errors.append(f"论文页数 {pages} 小于配置下限 {rules['page_min']}")
    if rules.get("page_max") is not None and (pages is None or pages > rules["page_max"]):
        errors.append(f"论文页数 {pages} 大于配置上限 {rules['page_max']}")

    abstract = markdown_abstract(text) if text else None
    abstract_chars = len(re.sub(r"\s+", "", abstract)) if abstract is not None else None
    for key, relation in (("abstract_min_chars", "min"), ("abstract_max_chars", "max")):
        limit = rules.get(key)
        if limit is None:
            continue
        if abstract_chars is None:
            errors.append("配置了摘要字数限制，但无法从 论文/paper.md 定位摘要")
        elif relation == "min" and abstract_chars < limit:
            errors.append(f"摘要字符数 {abstract_chars} 小于配置下限 {limit}")
        elif relation == "max" and abstract_chars > limit:
            errors.append(f"摘要字符数 {abstract_chars} 大于配置上限 {limit}")

    if rules.get("abstract_one_page") is True:
        layout = project / "检查结果" / "abstract_layout.json"
        if not layout.is_file():
            errors.append("比赛要求摘要独占一页，但缺少 abstract_layout.json 视觉证据")
        else:
            evidence = load_json(layout)
            if evidence.get("one_page") is not True or evidence.get("reviewed") is not True:
                errors.append("摘要一页视觉证据未通过")

    for required in rules.get("required_sections", []):
        if required not in sections:
            errors.append(f"缺少比赛要求章节: {required}")
    for forbidden in rules.get("forbidden_sections", []):
        if forbidden in sections:
            errors.append(f"出现比赛禁止章节: {forbidden}")

    markdown_figures = len(re.findall(r"!\[[^\]]*\]\([^)]+\)", text)) if text else 0
    docx_path = (project / output["docx_path"]).resolve() if isinstance(output.get("docx_path"), str) else None
    figure_count = markdown_figures if text else (docx_media_count(docx_path) if docx_path and docx_path.is_file() else 0)
    if rules.get("figure_min") is not None and figure_count < rules["figure_min"]:
        errors.append(f"图数量 {figure_count} 小于配置下限 {rules['figure_min']}")
    if rules.get("figure_max") is not None and figure_count > rules["figure_max"]:
        errors.append(f"图数量 {figure_count} 大于配置上限 {rules['figure_max']}")

    details = {"page_count": pages, "abstract_chars": abstract_chars, "sections": sections, "figure_count": figure_count}
    return write_report(not errors, "check_paper_profile", errors, args.output, details)


if __name__ == "__main__":
    raise SystemExit(main())
