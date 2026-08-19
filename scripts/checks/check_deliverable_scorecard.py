#!/usr/bin/env python
# -*- coding: utf-8 -*-
from pathlib import Path
from common import final_results_path, manifest_path, project_arg, write_report
from competition import load_profile


REQUIRED_DIRS = ["赛题", "论文", "文献", "results", "reviews", "input_audit", "检查结果"]


def main() -> int:
    parser = project_arg("检查最终交付评分卡所需关键产物")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    profile, errors = load_profile(project)
    for dirname in REQUIRED_DIRS:
        if not (project / dirname).exists():
            errors.append(f"缺少目录: {dirname}")
    for path in [final_results_path(project), manifest_path(project), project / "README.md", project / "AGENT.md"]:
        if not path.exists():
            errors.append(f"缺少关键文件: {path.relative_to(project)}")
    output = profile.get("output", {})
    required = ["pdf_path"]
    if output.get("mode") in {"docx_pdf", "dual"}:
        required.append("docx_path")
    if output.get("mode") in {"latex_pdf", "dual"}:
        required.append("tex_path")
    for key in required:
        value = output.get(key)
        if not isinstance(value, str) or not (project / value).is_file():
            errors.append(f"缺少配置输出: {key}")
    for relative in (
        "input_audit/problem_spec.json",
        "reviews/review_summary.json",
    ):
        if not (project / relative).is_file():
            errors.append(f"缺少关键文件: {relative}")
    return write_report(not errors, "check_deliverable_scorecard", errors, args.output)


if __name__ == "__main__":
    raise SystemExit(main())
