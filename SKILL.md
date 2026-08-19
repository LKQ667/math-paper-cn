---
name: math-modeling-cn-personal
description: Use for end-to-end Chinese mathematical modeling competitions when Codex must read PDF problem statements and Excel attachments, route the problem to suitable model families, produce reproducible analysis and figures, run statistical/domain/competition/reproducibility reviews, and deliver an editable Word DOCX with a same-source PDF or a competition-configured LaTeX/PDF alternative.
---

# math-modeling-cn-personal

## 核心目标

把赛题原件、数据、模型、代码、证据、论文和最终格式连成可复核链路。优先保证题意无遗漏、模型与数据匹配、结果可复现、结论不过界；格式美化不能替代专业正确性。

## 不可违反的原则

- 不编造数据、文献、运行结果、专家意见或比赛规则。
- 保留原始附件；记录文件哈希、来源、单位、工作表和派生关系。
- 区分题面事实、外部证据、建模假设、自建推导和经验判断。
- 对关键歧义先完成安全的只读审计；若不同解释会改变模型或结论，再向用户确认。
- 不以关键词数量、公式数量、页数或图量替代模型质量判断。
- 不承诺查重率或 AI 检测率。通过作者样本、主张—证据映射、真实过程记录和人工确认提高作者性。
- AI 提示词、内部路径和中间审计只进入支撑材料或 AI 使用报告，除非比赛规则要求，不写入匿名论文正文。

## 项目配置

在建模前创建并验证 `competition_profile.json`。按 `references/competition-profile.md` 记录比赛规则、问题数、输入文件、模板、输出模式、页数、摘要、章节、图表、附录和 AI 披露要求。

不得使用 Skill 内置偏好覆盖官方规则。规则未给出时把对应字段设为 `null`，采用建议而非硬门禁。

支持三种输出模式：

- `docx_pdf`：默认。生成可编辑 DOCX，再从同一 DOCX 导出 PDF。
- `latex_pdf`：使用比赛指定或项目 LaTeX 模板生成 PDF。
- `dual`：同时保留 DOCX、PDF 和 LaTeX；指定唯一内容源并检查跨格式一致性。

## 阶段流程

### step0：规则与项目初始化

1. 盘点题目、附件、模板、截止时间和 AI 使用规定。
2. 创建 `competition_profile.json`、`项目状态.json`、来源目录和唯一结果源。
3. 只探测需要的运行环境；任何安装和外部写操作遵守当前权限边界。
4. 运行 step0 门禁，未通过不进入输入解释。

### step1：输入审计

按 `references/input-audit.md` 执行：

- PDF：调用 `pdf:pdf` 或等价能力提取文本并渲染逐页复核，覆盖公式、表格、脚注、图示和约束。
- Excel/CSV：调用 `spreadsheets:Spreadsheets` 或等价能力盘点全部工作表、字段、公式、单位、缺失、重复、异常、合并区域和隐藏内容。
- Word 模板：调用 `documents:documents` 或等价能力保留原件，蒸馏页面、样式、页眉页脚、题注、字段和可编辑槽位。

产出 `input_audit/problem_spec.json`、`input_audit/file_manifest.json`、`input_audit/data_dictionary.json` 和 `input_audit/data_quality.md`。任何未解析附件或关键歧义都阻断后续建模。

### step2：题型路由与模型设计

按 `references/model-routing.md` 识别预测、优化、评价、机理、仿真、网络、空间、时序、因果或混合任务。逐问创建 `Qn/model_card.json`，至少记录：

- 任务目标、输入输出、问题依赖和评价指标；
- 假设及依据、量纲、变量、参数、目标函数和约束；
- 朴素基线、候选方法、选择理由和淘汰理由；
- 数据切分、泄漏风险、识别性、求解可行性和验证设计；
- 不确定性、敏感度、失效边界和预期证据。

候选方法数量由问题复杂度决定，不机械要求每问固定比较数量。

### step3：实现、验证与证据固化

1. 用可复现代码实现基线和主模型。
2. 将最终结果写入 `results/final_results.json`；每个结果包含稳定 ID、值、单位、精度、来源脚本和证据文件。
3. 通过结果 ID 将摘要、正文、表格和结论绑定唯一结果源，不用全局数字搜索证明一致性。
4. 根据阅读任务选择图型。三维图、柱状图和复杂多面板均需有数据语义依据，不设形式偏好。
5. 保留原始可复现代码和必要注释。附录范围由比赛规则决定，不为降低所谓 AI 痕迹清除有价值说明。

### step4：论文写作与独立专业审核

先形成主张—证据表，再写正文。章节、摘要长度、页数和图量服从 `competition_profile.json`。

按 `references/professional-review.md` 完成四份独立报告：

- `reviews/statistical_review.json`
- `reviews/domain_review.json`
- `reviews/competition_review.json`
- `reviews/reproducibility_review.json`

每条意见包含严重级别、证据位置、影响、建议、处理状态和复核结论。存在未关闭的 `blocker` 时不得进入最终交付。

语言审计检查重复定义、空泛承接、句式同构、结论越界和证据缺口。常用连接词和括号密度只作为提示，不作为机械硬禁。只有取得用户真实写作样本后才建立作者文风档案。

### step5：双格式渲染与交付

按 `references/dual-output.md` 执行。

`docx_pdf` 模式下：

1. 复制比赛模板并在可编辑槽位写入内容；没有模板时使用受控 DOCX 样式系统。
2. 保持正文、标题、表格、题注、参考文献和数学公式可编辑；数学公式使用 Word 原生 OMML，不用截图。
3. 更新 Word 字段，从最终 DOCX 导出 PDF。
4. 渲染 PDF 全部页面并逐页检查字体、公式、表格、图题、页码、留白、裁切和重叠。
5. 检查 DOCX 与 PDF 的章节、关键结果 ID、表图、参考文献和页数一致。

`latex_pdf` 模式继续使用 LaTeX 编译与 PDF QA。`dual` 模式额外检查两个渲染器没有产生内容分叉。

## 门禁与交付

创建项目后运行：

```text
python <技能目录>/scripts/checks/run_stage_gate.py --project <项目根目录> --init
```

每阶段只通过项目内固定入口运行 `--stage stepN`。修复失败项后重跑当前阶段；不得伪造报告或跳过阻断项。

最终交付至少包含：比赛要求的论文成品、可复现代码、唯一结果源、输入审计、四类专业审核、AI 使用报告和门禁凭证。AI 披露启用时，按配置输出披露成品与结构化使用日志；不得遗漏、虚构或用模糊描述掩盖实际用途。`docx_pdf` 模式必须同时存在可编辑 DOCX 与由该 DOCX 导出的 PDF。

## 按需读取

- 比赛规则配置：`references/competition-profile.md`
- PDF、Excel、Word 输入审计：`references/input-audit.md`
- 题型与模型路由：`references/model-routing.md`
- 专业审稿：`references/professional-review.md`
- DOCX/PDF 同源输出：`references/dual-output.md`
- 文献来源：`references/literature.md`
- 数据图与导出：`references/py-chart-selection.md`、`references/py-palette-export.md`
- Draw.io/AI 非数据图：`references/drawing-pipeline.md`
- LaTeX 回退：`references/latex-bootstrap.md`
