#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""个人数模工作流的主动门禁注册表。

未列入本表的旧检查仍保留为兼容工具，但不会把某一届比赛的页数、章节、
绘图数量或写作偏好强加给所有项目。
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


STAGES = ("step0", "step1", "step2", "step3", "step4", "step5")


@dataclass(frozen=True)
class GateSpec:
    script: str
    first_stage: int
    stage_argument: bool = False
    repeat: bool = True


GATES = (
    GateSpec("check_competition_profile.py", 0),
    GateSpec("check_stage_contract.py", 0, stage_argument=True),
    GateSpec("check_data_sources.py", 0),
    GateSpec("check_no_absolute_paths.py", 0),
    GateSpec("check_no_env_or_cache.py", 0),
    GateSpec("check_input_audit.py", 1),
    GateSpec("check_model_cards.py", 2),
    GateSpec("check_result_evidence.py", 3),
    GateSpec("check_code_distribution.py", 3),
    GateSpec("check_figures_manifest.py", 3),
    GateSpec("check_python_figure_contract.py", 3),
    GateSpec("check_python_figure_quality.py", 3),
    GateSpec("check_question_assets.py", 3),
    GateSpec("check_bibliography_sources.py", 4),
    GateSpec("check_professional_review.py", 4),
    GateSpec("check_paper_profile.py", 5),
    GateSpec("check_ai_compliance.py", 5),
    GateSpec("check_dual_output.py", 5),
    GateSpec("check_deliverable_scorecard.py", 5),
)


def gates_for(stage: str) -> tuple[GateSpec, ...]:
    index = STAGES.index(stage)
    if stage == "step5":
        return GATES
    return tuple(
        gate
        for gate in GATES
        if gate.first_stage == index or (gate.repeat and gate.first_stage < index)
    )


def all_check_names() -> list[str]:
    return [gate.script for gate in GATES]


def validate_registry(base: Path | None = None) -> list[str]:
    base = base or Path(__file__).resolve().parent
    errors: list[str] = []
    registered = all_check_names()
    if len(registered) != len(set(registered)):
        errors.append("门禁注册表存在重复脚本")
    actual = sorted(path.name for path in base.glob("check_*.py"))
    unknown = sorted(set(registered) - set(actual))
    if unknown:
        errors.append("注册了不存在的检查: " + "、".join(unknown))
    for gate in GATES:
        if not 0 <= gate.first_stage < len(STAGES):
            errors.append(f"{gate.script} 的阶段编号无效")
    return errors
