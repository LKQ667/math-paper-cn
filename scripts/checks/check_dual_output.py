#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Validate configured paper outputs and same-source DOCX/PDF evidence."""

from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

from common import load_json, project_arg, write_report
from competition import load_profile


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def configured_file(project: Path, value: object) -> Path | None:
    return (project / value).resolve() if isinstance(value, str) and value else None


def main() -> int:
    parser = project_arg("检查可编辑 DOCX 与同源 PDF 交付")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    profile, errors = load_profile(project)
    mode = profile.get("output", {}).get("mode")
    output = profile.get("output", {})
    docx = configured_file(project, output.get("docx_path"))
    pdf = configured_file(project, output.get("pdf_path"))
    tex = configured_file(project, output.get("tex_path"))
    if mode in {"docx_pdf", "dual"}:
        if docx is None or not docx.is_file():
            errors.append("输出模式要求可编辑 DOCX，但配置路径不存在")
        elif not zipfile.is_zipfile(docx):
            errors.append("DOCX 不是有效 OOXML 压缩包")
    if mode in {"docx_pdf", "latex_pdf", "dual"} and (pdf is None or not pdf.is_file()):
        errors.append("输出模式要求 PDF，但配置路径不存在")
    if mode in {"latex_pdf", "dual"} and (tex is None or not tex.is_file()):
        errors.append("输出模式要求 LaTeX 源，但配置路径不存在")

    report_path = project / "检查结果" / "dual_output_report.json"
    if mode in {"docx_pdf", "dual"}:
        if not report_path.exists():
            errors.append("缺少 检查结果/dual_output_report.json")
        else:
            try:
                report = load_json(report_path)
            except Exception as exc:
                errors.append(f"dual_output_report.json 解析失败: {exc}")
                report = {}
            if report.get("ok") is not True:
                errors.append("双格式验证报告未通过")
            if report.get("same_source") is not True:
                errors.append("PDF 未证明由当前最终 DOCX 同源导出")
            if report.get("visual_qa", {}).get("all_pages_reviewed") is not True:
                errors.append("PDF 尚未完成全页视觉检查")
            if report.get("visual_qa", {}).get("defects"):
                errors.append("PDF 全页视觉检查仍有未修复缺陷")
            if docx is not None and docx.is_file() and report.get("docx", {}).get("sha256") != sha256(docx):
                errors.append("双格式报告中的 DOCX 哈希与最终文件不一致")
            if pdf is not None and pdf.is_file() and report.get("pdf", {}).get("sha256") != sha256(pdf):
                errors.append("双格式报告中的 PDF 哈希与最终文件不一致")
            if report.get("docx", {}).get("editable_paragraphs", 0) < 1:
                errors.append("DOCX 未检测到可编辑正文段落")
    return write_report(not errors, "check_dual_output", errors, args.output, {"mode": mode})


if __name__ == "__main__":
    raise SystemExit(main())
