#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Validate competition-configured AI disclosure and use-log evidence."""

from __future__ import annotations

from pathlib import Path

from common import load_json, project_arg, write_report
from competition import load_profile


def safe_file(project: Path, relative: object) -> Path | None:
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        return None
    path = (project / relative).resolve()
    try:
        path.relative_to(project)
    except ValueError:
        return None
    return path


def main() -> int:
    parser = project_arg("检查比赛要求的 AI 使用日志与披露文件")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    profile, errors = load_profile(project)
    policy = profile.get("ai_policy", {})
    if policy.get("allowed") is False:
        errors.append("比赛配置明确禁止 AI 使用，当前 AI 辅助工作流不得用于该项目")
    if policy.get("disclosure_required") is True:
        report = safe_file(project, policy.get("disclosure_output"))
        use_log = safe_file(project, policy.get("use_log"))
        if report is None or not report.is_file() or report.stat().st_size == 0:
            errors.append("缺少配置要求的 AI 使用披露成品")
        if use_log is None or not use_log.is_file():
            errors.append("缺少配置要求的 AI 使用结构化日志")
        else:
            data = load_json(use_log)
            entries = data.get("entries") if isinstance(data, dict) else None
            if not isinstance(entries, list) or not entries:
                errors.append("AI 使用日志 entries 必须是非空列表")
            else:
                prohibited = set(policy.get("prohibited_uses", []))
                for index, item in enumerate(entries, 1):
                    if not isinstance(item, dict):
                        errors.append(f"AI 使用日志第 {index} 条不是对象")
                        continue
                    for field in ("timestamp", "tool", "task", "purpose", "output_used", "human_review"):
                        if item.get(field) in (None, "", []):
                            errors.append(f"AI 使用日志第 {index} 条缺少字段: {field}")
                    if item.get("category") in prohibited:
                        errors.append(f"AI 使用日志包含比赛禁止用途: {item.get('category')}")
    return write_report(not errors, "check_ai_compliance", errors, args.output, {"disclosure_required": policy.get("disclosure_required")})


if __name__ == "__main__":
    raise SystemExit(main())
