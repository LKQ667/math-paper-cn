# DOCX 与 PDF 同源交付

以最终 DOCX 为可编辑主稿，通过 Microsoft Word 导出 PDF。不要分别手工维护 Word 与 PDF 内容。

1. 保留比赛模板原件，复制到项目工作区。
2. 将 Markdown/结构化内容渲染进模板；公式转换为 Word 原生 OMML。
3. 保留原生表格、样式、题注、书签、交叉引用、页眉页脚和页码字段。
4. 更新字段并保存最终 DOCX。
5. 用 Word 从该 DOCX 导出 PDF。
6. 用 Poppler 将 PDF 全页渲染为 PNG，逐页视觉检查。
7. 提取 DOCX 与 PDF 文本，核对标题、章节、结果 ID、图表数、参考文献和关键结论。

使用 `scripts/documents/docx_pipeline.py`：

```text
python docx_pipeline.py probe
python docx_pipeline.py convert-template --input template.doc --output template.docx
python docx_pipeline.py build --source paper.md --docx paper.docx --pdf paper.pdf [--reference-doc template.docx]
python docx_pipeline.py render --pdf paper.pdf --output-dir rendered-pages
python docx_pipeline.py verify --docx paper.docx --pdf paper.pdf --visual-qa visual_qa.json --output report.json
```

`build` 需要 Pandoc；若 Pandoc 不在 `PATH`，用环境变量 `MATH_MODELING_PANDOC` 指向可执行文件。PDF 导出优先使用 Windows Microsoft Word。不能启动 Word 时只生成 DOCX，并把 PDF 导出标记为阻断，不得伪造同源 PDF。

DOCX 必须是有效 OOXML 包；正文包含可编辑段落；表格使用 `w:tbl`；数学公式存在时使用 `m:oMath` 或 `m:oMathPara`，不得把整页或公式截图冒充可编辑内容。

最终报告记录 DOCX/PDF SHA-256、文件大小、PDF 页数、文本相似度、图片数、表格数、公式节点数和生成链。任何人工修改最终 DOCX 后必须重新导出 PDF并重跑验证。
