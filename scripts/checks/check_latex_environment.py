#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""确保 LaTeX 环境可用并通过指定字体烟雾编译。"""

from __future__ import annotations

import sys
from pathlib import Path

from common import project_arg, write_report


LATEX_DIR = Path(__file__).resolve().parents[1] / "latex"
sys.path.insert(0, str(LATEX_DIR))

from latex_runtime import bootstrap, discover, sanitized, smoke_test  # noqa: E402


def main() -> int:
    parser = project_arg("检查并自动准备 Windows LaTeX 环境")
    args = parser.parse_args()
    project = Path(args.project).resolve()
    errors: list[str] = []
    details: dict = {}
    try:
        toolchain = discover(project) or bootstrap(project)
        smoke = smoke_test(toolchain)
        details = sanitized(toolchain, smoke)
        if not smoke.get("ok"):
            errors.append("LaTeX 模板烟雾编译失败，指定字体、宏包或 PDF 工具链不可用")
    except Exception as exc:
        errors.append(f"LaTeX 环境自举失败: {exc}")
    if details:
        errors.extend(
            f"诊断: {attempt.get('tail', '')[-500:]}"
            for attempt in details.get("smoke_test", {}).get("attempts", [])
            if attempt.get("returncode") != 0
        )
    public_details = {
        "source": details.get("source"),
        "version": details.get("version"),
        "managed": details.get("managed"),
        "fonts": details.get("fonts", []),
        "smoke_test": {
            key: details.get("smoke_test", {}).get(key)
            for key in ("ok", "pdf_created", "log_created", "aux_created", "template")
        },
    } if details else {}
    return write_report(
        not errors,
        "check_latex_environment",
        errors,
        args.output,
        details=public_details,
    )


if __name__ == "__main__":
    raise SystemExit(main())
