# 专业审核契约

四类审核必须相互独立，先提出意见，再由主流程修复。审核报告使用相同结构：

```json
{
  "review_type": "statistical",
  "reviewer_role": "independent",
  "reviewer_kind": "ai_structured",
  "reviewer_label": "独立统计审核轮次 1",
  "reviewed_at": "2026-08-19T12:00:00+08:00",
  "scope": ["Q1"],
  "reviewed_artifacts": [{"path": "Q1/model_card.json", "sha256": "填入当前文件哈希"}],
  "checklist": [{"item": "时间切分无泄漏", "evidence": ["Q1/main.py:120", "Q1/result.md"], "verdict": "pass"}],
  "issues": [{"id": "STAT-001", "severity": "blocker", "claim": "存在时间泄漏", "evidence": ["Q1/model_card.json", "Q1/main.py"], "impact": "测试指标被高估", "recommendation": "按时间重新切分", "status": "open", "resolution": null, "verified_by": null}],
  "verdict": "reject"
}
```

严重级别只允许 `blocker`、`major`、`minor`。状态只允许 `open`、`resolved`、`accepted_risk`；`blocker` 不得标记为 `accepted_risk`。

- 统计审核：检查样本独立性、切分、泄漏、缺失机制、指标、基线、过拟合、校准、置信区间、敏感度、多重比较和因果边界。
- 领域审核：检查术语、量纲、机理、参数范围、现实约束、伦理边界和结论可用范围。无法获得真实专家时写明“AI 结构化领域审核”。
- 竞赛评委审核：检查题意覆盖、模型合理性、创新必要性、结果解释、图表、摘要、论文主线、规则合规和可读性。
- 复现审核：在干净环境运行关键脚本，核对输入哈希、依赖、随机种子、结果 ID、图表和最终论文。

审核对象必须记录当前文件哈希，防止论文或代码修改后沿用过期结论；每份审核还必须有非空证据清单，不能用空 `issues` 冒充已检查。最终四份报告的 `verdict` 均为 `accept`，且不得存在 `status=open` 的 `blocker`，并生成 `reviews/review_summary.json` 汇总关闭状态。
