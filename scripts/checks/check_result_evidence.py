#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Require stable result IDs with units and reproducible evidence."""

from pathlib import Path

from common import final_results_path, load_json, project_arg, write_report


def main() -> int:
    parser = project_arg("检查唯一结果源的稳定 ID、单位和证据链")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    errors: list[str] = []
    path = final_results_path(project)
    if not path.exists():
        return write_report(False, "check_result_evidence", ["缺少 results/final_results.json"], args.output)
    try:
        data = load_json(path)
    except Exception as exc:
        return write_report(False, "check_result_evidence", [f"final_results.json 解析失败: {exc}"], args.output)
    results = data.get("results") if isinstance(data, dict) else None
    if not isinstance(results, list) or not results:
        errors.append("final_results.json results 必须是非空列表")
        results = []
    seen: set[str] = set()
    for item in results:
        if not isinstance(item, dict):
            errors.append("results 存在非对象条目")
            continue
        for field in ("id", "value", "unit", "precision", "source", "evidence"):
            if field not in item or item[field] in (None, "", []):
                errors.append(f"结果条目缺少有效字段: {field}")
        result_id = item.get("id")
        if isinstance(result_id, str):
            if result_id in seen:
                errors.append(f"结果 ID 重复: {result_id}")
            seen.add(result_id)
        source = item.get("source")
        if isinstance(source, str) and not (project / source).is_file():
            errors.append(f"结果来源脚本不存在: {source}")
        evidence = item.get("evidence")
        if isinstance(evidence, list):
            for rel in evidence:
                if not isinstance(rel, str) or not (project / rel).exists():
                    errors.append(f"结果证据不存在: {rel}")
    return write_report(not errors, "check_result_evidence", errors, args.output, {"result_ids": sorted(seen)})


if __name__ == "__main__":
    raise SystemExit(main())
