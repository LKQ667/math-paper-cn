#!/usr/bin/env python
# -*- coding: utf-8 -*-

from pathlib import Path

from common import project_arg, write_report
from competition import load_profile


def main() -> int:
    parser = project_arg("检查比赛配置是否完整、无自相矛盾的硬规则")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    profile, errors = load_profile(project)
    details = {"mode": profile.get("output", {}).get("mode"), "question_count": profile.get("problem", {}).get("question_count")}
    return write_report(not errors, "check_competition_profile", errors, args.output, details)


if __name__ == "__main__":
    raise SystemExit(main())
