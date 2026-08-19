#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Create a deterministic first-pass inventory for PDF, spreadsheet and Word inputs."""

from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def audit_pdf(path: Path) -> tuple[dict, str]:
    try:
        from pypdf import PdfReader
    except ImportError:
        return {"parser": "unavailable"}, "partial"
    reader = PdfReader(str(path))
    pages = []
    for index, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        pages.append({"page": index, "extracted_chars": len(text)})
    return {"parser": "pypdf", "encrypted": bool(reader.is_encrypted), "page_count": len(reader.pages), "pages": pages}, "partial"


def audit_excel(path: Path) -> tuple[dict, list[dict], str]:
    try:
        import openpyxl
    except ImportError:
        return {"parser": "unavailable"}, [], "partial"
    workbook = openpyxl.load_workbook(path, read_only=False, data_only=False)
    sheets = []
    fields: list[dict] = []
    for ws in workbook.worksheets:
        formulas = 0
        errors = 0
        for row in ws.iter_rows():
            for cell in row:
                if cell.data_type == "f":
                    formulas += 1
                if cell.data_type == "e":
                    errors += 1
        headers = [ws.cell(1, col).value for col in range(1, min(ws.max_column, 100) + 1)] if ws.max_row else []
        sheets.append({
            "name": ws.title,
            "state": ws.sheet_state,
            "max_row": ws.max_row,
            "max_column": ws.max_column,
            "formula_cells": formulas,
            "error_cells": errors,
            "merged_ranges": [str(value) for value in ws.merged_cells.ranges],
            "hidden_rows": sum(1 for item in ws.row_dimensions.values() if item.hidden),
            "hidden_columns": sum(1 for item in ws.column_dimensions.values() if item.hidden),
            "headers": headers,
        })
        for col, header in enumerate(headers, 1):
            fields.append({"workbook": path.name, "sheet": ws.title, "column": col, "name": header, "type": None, "unit": None, "missing_rate": None, "role": None, "issues": []})
    defined_names = list(workbook.defined_names)
    workbook.close()
    return {"parser": "openpyxl", "sheets": sheets, "defined_names": defined_names}, fields, "partial"


def audit_docx(path: Path) -> tuple[dict, str]:
    if not zipfile.is_zipfile(path):
        return {"ooxml": False}, "partial"
    with zipfile.ZipFile(path) as archive:
        names = set(archive.namelist())
    return {"ooxml": True, "has_styles": "word/styles.xml" in names, "has_numbering": "word/numbering.xml" in names, "parts": len(names)}, "partial"


def main() -> int:
    parser = argparse.ArgumentParser(description="盘点比赛 PDF、Excel 和 Word 输入")
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    project = Path(args.project).resolve()
    profile = json.loads((project / "competition_profile.json").read_text(encoding="utf-8"))
    output = project / "input_audit"
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"files": []}
    dictionaries: list[dict] = []
    for declared in profile["problem"]["input_files"]:
        rel = declared.get("path") if isinstance(declared, dict) else declared
        path = (project / rel).resolve()
        if not path.is_file():
            manifest["files"].append({"path": rel, "type": None, "sha256": None, "status": "unread", "evidence": {"error": "missing"}})
            continue
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            evidence, status = audit_pdf(path)
            kind = "pdf"
        elif suffix in {".xlsx", ".xlsm"}:
            evidence, fields, status = audit_excel(path)
            dictionaries.extend(fields)
            kind = "spreadsheet"
        elif suffix == ".docx":
            evidence, status = audit_docx(path)
            kind = "word-template"
        elif suffix == ".doc":
            evidence, status, kind = {"requires_conversion": True}, "partial", "legacy-word-template"
        else:
            evidence, status, kind = {"size": path.stat().st_size}, "partial", "other"
        manifest["files"].append({"path": rel.replace("\\", "/"), "type": kind, "size": path.stat().st_size, "sha256": sha256(path), "status": status, "evidence": evidence})
    (output / "file_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (output / "data_dictionary.json").write_text(json.dumps({"fields": dictionaries}, ensure_ascii=False, indent=2), encoding="utf-8")
    spec = {"status": "draft", "questions": [], "critical_ambiguities": [], "instruction": "根据逐页题面复核补全后把 status 改为 complete。"}
    spec_path = output / "problem_spec.json"
    if not spec_path.exists():
        spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    for name, text in {
        "data_quality.md": "# 数据质量\n\n## 结论\n\n待基于完整工作表审计填写。\n\n## 证据\n\n见 file_manifest.json 和 data_dictionary.json。\n",
        "rule_sources.md": "# 规则来源\n\n待逐条记录官方题面、模板或用户要求的位置。\n",
    }.items():
        path = output / name
        if not path.exists():
            path.write_text(text, encoding="utf-8")
    print(json.dumps({"ok": True, "files": len(manifest["files"]), "output": str(output)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
