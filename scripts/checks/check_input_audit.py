#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Validate evidence that every declared attachment was audited."""

from __future__ import annotations

import hashlib
from pathlib import Path

from common import load_json, project_arg, read_text, write_report
from competition import load_profile


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = project_arg("检查 PDF、Excel 和模板输入审计")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    profile, errors = load_profile(project)
    audit = project / "input_audit"
    required = {
        "file_manifest.json",
        "problem_spec.json",
        "data_dictionary.json",
        "data_quality.md",
        "rule_sources.md",
    }
    for name in sorted(required):
        path = audit / name
        if not path.exists() or not path.read_text(encoding="utf-8", errors="replace").strip():
            errors.append(f"缺少或为空的输入审计产物: input_audit/{name}")
    if errors:
        return write_report(False, "check_input_audit", errors, args.output)

    manifest = load_json(audit / "file_manifest.json")
    items = manifest.get("files") if isinstance(manifest, dict) else None
    if not isinstance(items, list):
        errors.append("file_manifest.json 必须包含 files 列表")
        items = []
    by_path: dict[str, dict] = {}
    for item in items:
        if not isinstance(item, dict):
            errors.append("file_manifest.json 存在非对象条目")
            continue
        rel = item.get("path")
        if not isinstance(rel, str) or not rel:
            errors.append("文件清单条目缺少 path")
            continue
        by_path[rel.replace("\\", "/")] = item
        if item.get("status") != "complete":
            errors.append(f"输入文件未完成审计: {rel}")
        if not item.get("evidence"):
            errors.append(f"输入文件缺少审计证据: {rel}")
        source = (project / rel).resolve()
        try:
            source.relative_to(project)
        except ValueError:
            errors.append(f"输入路径越界: {rel}")
            continue
        if not source.is_file():
            errors.append(f"输入文件不存在: {rel}")
        elif item.get("sha256") != sha256(source):
            errors.append(f"输入文件 SHA-256 不一致: {rel}")

    declared = profile["problem"].get("input_files", [])
    for value in declared:
        rel = value.get("path") if isinstance(value, dict) else value
        if not isinstance(rel, str) or rel.replace("\\", "/") not in by_path:
            errors.append(f"比赛配置中的输入未登记或未审计: {rel}")

    spec = load_json(audit / "problem_spec.json")
    questions = spec.get("questions") if isinstance(spec, dict) else None
    expected = profile["problem"]["question_count"]
    if not isinstance(questions, list) or len(questions) != expected:
        errors.append(f"problem_spec.json 应包含 {expected} 个结构化问题")
    if isinstance(spec, dict) and spec.get("status") != "complete":
        errors.append("problem_spec.json status 必须为 complete")
    if isinstance(spec, dict) and spec.get("critical_ambiguities"):
        errors.append("problem_spec.json 仍存在未解决的关键歧义")

    quality = read_text(audit / "data_quality.md")
    if "结论" not in quality or "证据" not in quality:
        errors.append("data_quality.md 必须包含“结论”和“证据”")
    return write_report(not errors, "check_input_audit", errors, args.output, {"audited_files": len(items)})


if __name__ == "__main__":
    raise SystemExit(main())
