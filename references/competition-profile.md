# 比赛配置契约

在 `step0` 创建项目根目录下的 `competition_profile.json`。只把官方规则或用户明确要求写成硬约束；未知字段使用 `null`。

```json
{
  "schema_version": 1,
  "competition": {"name": null, "year": null, "problem_id": null, "language": "zh-CN", "deadline": null},
  "problem": {"question_count": 1, "input_files": [], "external_data_allowed": null},
  "output": {"mode": "docx_pdf", "canonical_source": "docx", "template": null, "required_files": ["docx", "pdf"], "docx_path": "论文/论文.docx", "pdf_path": "论文/论文.pdf", "tex_path": null, "editable_equations": true, "editable_tables": true},
  "paper": {"page_min": null, "page_max": null, "abstract_one_page": null, "abstract_min_chars": null, "abstract_max_chars": null, "required_sections": [], "forbidden_sections": [], "figure_min": null, "figure_max": null, "appendix_code": "per_rules"},
  "ai_policy": {"allowed": null, "disclosure_required": null, "report_template": null, "disclosure_output": "论文/AI工具使用说明.pdf", "use_log": "检查结果/ai_use_log.json", "prohibited_uses": []}
}
```

按官方赛题规则、官方模板、用户明确要求、通用建议的顺序处理冲突。在 `input_audit/rule_sources.md` 记录每个非空硬约束的来源位置。

`docx_pdf` 模式要求 `canonical_source=docx`；`latex_pdf` 要求 `canonical_source=latex`；`dual` 可使用 `structured`、`docx` 或 `latex`，但必须声明唯一内容源。
