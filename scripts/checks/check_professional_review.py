#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Validate independent statistical, domain, competition and reproducibility reviews."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from common import load_json, project_arg, write_report


REVIEW_TYPES = ("statistical", "domain", "competition", "reproducibility")
SEVERITIES = {"blocker", "major", "minor"}
STATUSES = {"open", "resolved", "accepted_risk"}
VERDICTS = {"accept", "revise", "reject"}
REVIEWER_KINDS = {"ai_structured", "human_expert", "team_member"}
CHECK_VERDICTS = {"pass", "fail", "not_applicable"}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    parser = project_arg("检查四类独立专业审核及阻断项关闭状态")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    errors: list[str] = []
    details: dict[str, int] = {"issues": 0, "open_blockers": 0}
    reviews = project / "reviews"
    for review_type in REVIEW_TYPES:
        path = reviews / f"{review_type}_review.json"
        if not path.exists():
            errors.append(f"缺少专业审核: reviews/{path.name}")
            continue
        try:
            report = load_json(path)
        except Exception as exc:
            errors.append(f"{path.name} 解析失败: {exc}")
            continue
        if not isinstance(report, dict) or report.get("review_type") != review_type:
            errors.append(f"{path.name} review_type 不匹配")
            continue
        if report.get("reviewer_role") != "independent":
            errors.append(f"{path.name} 必须标记 reviewer_role=independent")
        if report.get("reviewer_kind") not in REVIEWER_KINDS:
            errors.append(f"{path.name} reviewer_kind 无效")
        for field in ("reviewer_label", "reviewed_at"):
            if not report.get(field):
                errors.append(f"{path.name} 缺少审核溯源字段: {field}")
        scope = report.get("scope")
        if not isinstance(scope, list) or not scope:
            errors.append(f"{path.name} scope 必须是非空列表")
        verdict = report.get("verdict")
        if verdict not in VERDICTS:
            errors.append(f"{path.name} verdict 无效")
        elif verdict != "accept":
            errors.append(f"{path.name} 最终 verdict 必须为 accept")
        artifacts = report.get("reviewed_artifacts")
        if not isinstance(artifacts, list) or not artifacts:
            errors.append(f"{path.name} reviewed_artifacts 必须是非空列表")
        else:
            for artifact in artifacts:
                if not isinstance(artifact, dict) or not isinstance(artifact.get("path"), str):
                    errors.append(f"{path.name} 存在无效 reviewed_artifacts 条目")
                    continue
                source = (project / artifact["path"]).resolve()
                try:
                    source.relative_to(project)
                except ValueError:
                    errors.append(f"{path.name} 审核产物路径越界: {artifact['path']}")
                    continue
                digest = artifact.get("sha256")
                if not source.is_file():
                    errors.append(f"{path.name} 审核产物不存在: {artifact['path']}")
                elif not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest) or digest != sha256(source):
                    errors.append(f"{path.name} 审核产物哈希不一致: {artifact['path']}")
        checklist = report.get("checklist")
        if not isinstance(checklist, list) or not checklist:
            errors.append(f"{path.name} checklist 必须是非空列表")
        else:
            for item in checklist:
                if not isinstance(item, dict) or not item.get("item") or not item.get("evidence"):
                    errors.append(f"{path.name} checklist 存在无证据条目")
                elif item.get("verdict") not in CHECK_VERDICTS:
                    errors.append(f"{path.name} checklist verdict 无效")
        issues = report.get("issues")
        if not isinstance(issues, list):
            errors.append(f"{path.name} issues 必须是列表")
            continue
        for item in issues:
            details["issues"] += 1
            if not isinstance(item, dict):
                errors.append(f"{path.name} 存在非对象意见")
                continue
            for field in ("id", "severity", "claim", "evidence", "impact", "recommendation", "status"):
                if item.get(field) in (None, "", []):
                    errors.append(f"{path.name} 的意见缺少字段: {field}")
            severity = item.get("severity")
            status = item.get("status")
            if severity not in SEVERITIES:
                errors.append(f"{path.name} 意见严重级别无效: {severity}")
            if status not in STATUSES:
                errors.append(f"{path.name} 意见状态无效: {status}")
            if severity == "blocker" and status != "resolved":
                details["open_blockers"] += 1
                errors.append(f"未关闭的阻断意见: {item.get('id')}")
            if status == "resolved" and not item.get("resolution"):
                errors.append(f"已解决意见缺少 resolution: {item.get('id')}")
            if status == "resolved" and not item.get("verified_by"):
                errors.append(f"已解决意见缺少 verified_by: {item.get('id')}")

    summary = reviews / "review_summary.json"
    if not summary.exists():
        errors.append("缺少 reviews/review_summary.json")
    else:
        try:
            data = load_json(summary)
            if not isinstance(data, dict) or data.get("open_blockers") != 0:
                errors.append("review_summary.json 必须明确 open_blockers=0")
        except Exception as exc:
            errors.append(f"review_summary.json 解析失败: {exc}")
    return write_report(not errors, "check_professional_review", errors, args.output, details)


if __name__ == "__main__":
    raise SystemExit(main())
