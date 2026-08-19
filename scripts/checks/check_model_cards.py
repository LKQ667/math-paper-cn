#!/usr/bin/env python
# -*- coding: utf-8 -*-

from pathlib import Path

from common import load_json, project_arg, write_report
from competition import load_profile


REQUIRED = (
    "task",
    "inputs",
    "outputs",
    "assumptions",
    "variables",
    "baseline",
    "candidate_models",
    "selected_model",
    "validation",
    "uncertainty",
    "failure_boundaries",
    "evidence",
)


def main() -> int:
    parser = project_arg("检查逐问结构化模型卡")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    profile, errors = load_profile(project)
    count = profile.get("problem", {}).get("question_count", 0)
    for index in range(1, count + 1):
        path = project / f"Q{index}" / "model_card.json"
        if not path.exists():
            errors.append(f"Q{index} 缺少 model_card.json")
            continue
        try:
            card = load_json(path)
        except Exception as exc:
            errors.append(f"Q{index}/model_card.json 解析失败: {exc}")
            continue
        if not isinstance(card, dict):
            errors.append(f"Q{index}/model_card.json 顶层必须是对象")
            continue
        for field in REQUIRED:
            value = card.get(field)
            if value is None or value == "" or value == [] or value == {}:
                errors.append(f"Q{index}/model_card.json 缺少有效字段: {field}")
        baseline = card.get("baseline")
        if isinstance(baseline, dict) and baseline.get("status") not in {"planned", "run", "not_applicable"}:
            errors.append(f"Q{index} baseline.status 无效")
        if isinstance(baseline, dict) and baseline.get("status") == "not_applicable" and not baseline.get("reason"):
            errors.append(f"Q{index} 基线标记不适用时必须说明理由")
    return write_report(not errors, "check_model_cards", errors, args.output, {"question_count": count})


if __name__ == "__main__":
    raise SystemExit(main())
