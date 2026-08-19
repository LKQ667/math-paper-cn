#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Load and validate project-specific competition rules."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


PROFILE_NAME = "competition_profile.json"
OUTPUT_MODES = {"docx_pdf", "latex_pdf", "dual"}
CANONICAL_SOURCES = {"docx", "latex", "structured"}


def profile_path(project: Path) -> Path:
    return project / PROFILE_NAME


def load_profile(project: Path) -> tuple[dict[str, Any], list[str]]:
    path = profile_path(project)
    if not path.exists():
        return {}, [f"缺少比赛配置: {PROFILE_NAME}"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {}, [f"{PROFILE_NAME} 解析失败: {exc}"]
    if not isinstance(data, dict):
        return {}, [f"{PROFILE_NAME} 顶层必须是对象"]
    return data, validate_profile(data)


def validate_profile(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if data.get("schema_version") != 1:
        errors.append("competition_profile.json schema_version 必须为 1")
    for section in ("competition", "problem", "output", "paper", "ai_policy"):
        if not isinstance(data.get(section), dict):
            errors.append(f"competition_profile.json 缺少对象字段: {section}")
    if errors:
        return errors

    problem = data["problem"]
    count = problem.get("question_count")
    if not isinstance(count, int) or isinstance(count, bool) or count < 1:
        errors.append("problem.question_count 必须为正整数")
    if not isinstance(problem.get("input_files"), list):
        errors.append("problem.input_files 必须是列表")

    output = data["output"]
    mode = output.get("mode")
    canonical = output.get("canonical_source")
    if mode not in OUTPUT_MODES:
        errors.append("output.mode 必须为 docx_pdf、latex_pdf 或 dual")
    if canonical not in CANONICAL_SOURCES:
        errors.append("output.canonical_source 必须为 docx、latex 或 structured")
    if mode == "docx_pdf" and canonical != "docx":
        errors.append("docx_pdf 模式必须使用 canonical_source=docx")
    if mode == "latex_pdf" and canonical != "latex":
        errors.append("latex_pdf 模式必须使用 canonical_source=latex")
    required = output.get("required_files")
    if not isinstance(required, list) or not all(isinstance(item, str) for item in required):
        errors.append("output.required_files 必须是字符串列表")
    elif mode == "docx_pdf" and not {"docx", "pdf"}.issubset(set(required)):
        errors.append("docx_pdf 模式的 required_files 必须包含 docx 和 pdf")
    required_paths = {"pdf_path"}
    if mode in {"docx_pdf", "dual"}:
        required_paths.add("docx_path")
    if mode in {"latex_pdf", "dual"}:
        required_paths.add("tex_path")
    for key in required_paths:
        value = output.get(key)
        if not isinstance(value, str) or not value or Path(value).is_absolute() or ".." in Path(value).parts:
            errors.append(f"output.{key} 必须是项目内相对路径")

    paper = data["paper"]
    for key in ("page_min", "page_max", "abstract_min_chars", "abstract_max_chars", "figure_min", "figure_max"):
        value = paper.get(key)
        if value is not None and (not isinstance(value, int) or isinstance(value, bool) or value < 0):
            errors.append(f"paper.{key} 必须为非负整数或 null")
    for low, high in (("page_min", "page_max"), ("abstract_min_chars", "abstract_max_chars"), ("figure_min", "figure_max")):
        if paper.get(low) is not None and paper.get(high) is not None and paper[low] > paper[high]:
            errors.append(f"paper.{low} 不能大于 paper.{high}")
    for key in ("required_sections", "forbidden_sections"):
        if not isinstance(paper.get(key), list):
            errors.append(f"paper.{key} 必须是列表")
    ai_policy = data["ai_policy"]
    for key in ("allowed", "disclosure_required"):
        if ai_policy.get(key) not in {True, False, None}:
            errors.append(f"ai_policy.{key} 必须为 true、false 或 null")
    if not isinstance(ai_policy.get("prohibited_uses"), list):
        errors.append("ai_policy.prohibited_uses 必须是列表")
    if ai_policy.get("disclosure_required") is True:
        for key in ("disclosure_output", "use_log"):
            if not isinstance(ai_policy.get(key), str) or not ai_policy[key]:
                errors.append(f"要求 AI 披露时 ai_policy.{key} 必须为非空相对路径")
    return errors


def output_mode(project: Path) -> str | None:
    profile, errors = load_profile(project)
    return None if errors else profile["output"]["mode"]
