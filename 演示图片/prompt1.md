# 顶刊 Top 1 Python 科研绘图提示词合集

> 基于 GitHub 高质量 Python 科研绘图与可视化仓库整理  
> 共 20 组：中文绘图提示词 10 组，英文绘图提示词 10 组  
> 适用于生成 Cell、Nature、Science、NEJM、Lancet、Nature Medicine、Nature Neuroscience、Nature Materials 等顶刊级科研主图

---

## 目录

### 中文绘图提示词
1. 单细胞转录组——治疗响应与免疫微环境全景图
2. 临床队列——生存、预后模型与临床获益综合图
3. EEG/MEG——事件相关电位、时频与脑网络图
4. 功能磁共振——脑激活、连接组与解码性能图
5. 气候与地球系统——极端事件、空间趋势及归因图
6. 材料科学——三元成分、微结构与性能优化图
7. 复杂系统——动态网络、群落结构与鲁棒性图
8. 贝叶斯层级模型——后验、诊断与预测检验图
9. 多组学交集——UpSet、富集与效应方向一致性图
10. 纵向队列——轨迹、状态转移和变化点综合图

### 英文绘图提示词
11. Spatial transcriptomics tissue architecture figure
12. Multi-omics genomic Circos and regulatory integration figure
13. Geospatial health disparity and accessibility figure
14. CFD/FEA three-dimensional simulation validation figure
15. Ecological composition, environmental gradient and community assembly figure
16. Energy/material-flow Sankey and efficiency-loss figure
17. High-dimensional omics complex heatmap figure
18. Hypergraph-based molecular interaction figure
19. Source-resolved electrophysiology and connectivity figure
20. Machine-learning performance, calibration and uncertainty figure

---

## GitHub 工具链索引

### 出版规范与绘图基础
- Matplotlib
- SciencePlots
- tueplots
- cnsplots
- Seaborn
- plotnine

### 统计建模与模型诊断
- ArviZ
- lifelines
- scikit-survival
- Statsmodels
- scikit-learn

### 生物医学与神经科学
- Scanpy
- Squidpy
- MNE-Python
- Nilearn
- PyComplexHeatmap

### 地学、空间与三维科学计算
- Xarray
- Dask
- Cartopy
- GeoPandas
- PyVista

### 网络、环形与集合可视化
- NetworkX
- HyperNetX
- pyCirclize
- UpSetPlot
- JoyPy
- mpltern
- Matplotlib Sankey

---

# 一、中文科研绘图提示词

## 01｜单细胞转录组——治疗响应与免疫微环境全景图

**推荐组合：** Scanpy、Squidpy、PyComplexHeatmap、Seaborn、pyCirclize、SciencePlots

```markdown
你是一名计算生物学、单细胞组学和顶刊科研可视化专家。请使用 Python 生成一张达到 Cell/Nature/Science 主图水平的“单细胞免疫微环境与治疗响应”多面板科研图，所有标题、坐标轴、图例、注释均使用简体中文。

【输入数据】
1. AnnData 文件：[adata.h5ad]
2. 细胞元数据至少包含：
   - sample_id：样本编号
   - patient_id：患者编号
   - condition：治疗前/治疗后
   - response：应答者/非应答者
   - batch：测序批次
   - cell_type：细胞类型
   - leiden：细胞亚群
3. 原始计数位于 adata.layers["counts"]，标准化表达位于 adata.X。
4. 患者而非单个细胞是统计学独立重复单位，禁止将所有细胞直接作为独立样本进行显著性检验。

【分析要求】
- 检查并报告细胞数、样本数、患者数、缺失值及各组样本量。
- 使用已有的整合表示或在必要时执行批次校正，但不得过度校正掉 condition/response 的真实生物差异。
- 细胞比例比较以 patient_id 为单位，优先使用患者级比例、bootstrap 置信区间或适合组成数据的方法。
- 差异表达采用患者级 pseudobulk：按 patient_id × cell_type 聚合原始计数，再执行组间比较。
- 多基因、多通路比较使用 Benjamini–Hochberg FDR 校正。
- 清楚区分效应量、原始 P 值和校正后 q 值，不得只展示星号。

【主图布局】
采用 3 行 × 2 列六面板布局，面板标记为 A–F，最终宽度 180 mm，高度约 160 mm。

A. 细胞图谱 UMAP
- 每个点代表一个细胞，按 cell_type 着色。
- 使用栅格化散点以降低 PDF/SVG 文件体积。
- 在主要细胞群中心直接标注中文名称，使用 adjustText 避免重叠。
- 图例按照谱系而非字母排序。
- 左下角附极简信息框：细胞总数、患者数和样本数。

B. 治疗响应分组 UMAP
- 与 A 使用完全一致的坐标范围和点大小。
- 分面展示“应答者”和“非应答者”，或用边缘密度/等高线显示局部富集。
- 不允许仅凭视觉密度宣称显著差异。

C. 患者级细胞组成变化
- 横轴为主要细胞类型，纵轴为患者级细胞比例。
- 使用配对点线图或雨云图展示治疗前后变化。
- 每位患者使用细线连接，叠加组均值和 95% bootstrap CI。
- 标注样本量、配对检验效应量和 FDR。
- 对比例进行适当变换或使用稳健检验，避免边界值造成错误推断。

D. 标记基因气泡图
- 行为精选标记基因，列为细胞类型。
- 点大小表示表达细胞比例，颜色表示标准化平均表达。
- 基因按功能模块分组：谱系标记、激活、耗竭、细胞毒性、增殖。
- 增加模块分隔线和中文模块标签。
- 色条必须明确注明“标准化平均表达”，点大小图例注明“表达细胞比例”。

E. 患者级 pseudobulk 差异表达火山图
- 横轴 log2 Fold Change，纵轴 −log10(FDR)。
- 仅标注预定义的关键基因和同时满足效应阈值、FDR 阈值的头部基因。
- 使用 adjustText 和引导线避免文字碰撞。
- 在图中写明 DE 模型、患者数、阈值和检验单位。
- 不使用纯红绿配色，采用色盲友好方案。

F. 细胞通讯与功能通路综合图
- 左侧使用 pyCirclize 绘制细胞类型间配体–受体通讯弦图，连线宽度表示显著互作数量或综合得分。
- 右侧嵌入通路活性热图，展示 IFN、TNF、细胞毒性、耗竭、缺氧等通路。
- 只显示通过置换检验或 FDR 阈值的互作。
- 图例解释节点、连线宽度、颜色及统计阈值。

【视觉规范】
- 白色背景，不使用大面积渐变、3D 柱状图或装饰阴影。
- 使用 Okabe–Ito、viridis 或其他色盲友好颜色。
- 中文字体优先使用思源黑体/Noto Sans CJK SC；若环境缺失，应自动回退并发出明确警告。
- 最终印刷字号：面板字母 10–11 pt，正文 7–8 pt，刻度 6.5–7 pt。
- 去除上、右边框；网格线仅在必要面板中保留，透明度低于 0.2。
- 所有比例坐标统一为百分比，所有表达量、效应量和统计量写明单位。

【代码要求】
- 输出一份完整、可直接运行的 Python 脚本，不得只给伪代码。
- 使用函数拆分：load_data、validate_metadata、run_pseudobulk、compute_statistics、plot_panel_A 至 plot_panel_F、export_figure。
- 设置随机种子，记录 Python 和主要依赖版本。
- 对缺失列、空分组、样本量不足、全零基因、无显著结果提供错误处理。
- 不要伪造数据；若真实文件不存在，仅创建结构明确的 demo 数据生成函数，并默认关闭。
- 同时导出：
  1. SVG，保留文字和矢量元素；
  2. PDF，嵌入字体；
  3. TIFF，600 dpi、LZW 压缩；
  4. PNG，300 dpi 预览。
- 另存 figure_statistics.csv，记录每个比较的样本量、效应量、置信区间、P 值和 FDR。
```

---

## 02｜临床队列——生存、预后模型与临床获益综合图

**推荐组合：** lifelines、scikit-survival、Seaborn、Matplotlib、SciencePlots

```markdown
你是一名临床流行病学、生物统计学和医学顶刊科研绘图专家。请使用 Python 绘制一张中文标注的“临床队列生存分析与预后模型验证”六面板主图，目标风格为 NEJM、Lancet Oncology、JAMA Oncology 或 Nature Medicine。

【输入数据】
CSV 文件：[clinical_survival.csv]

至少包含：
- patient_id：患者编号
- time：随访时间
- event：结局事件，1=发生，0=删失
- group：主要分组
- age、sex、stage、treatment、biomarker 等候选协变量
- split：training/validation，若不存在则按 patient_id 分层划分并固定随机种子

【统计原则】
- 明确随访时间单位。
- 检查 time≤0、重复患者、结局编码错误和缺失值。
- 缺失值处理必须在训练集内拟合，并应用于验证集，禁止数据泄漏。
- 连续变量不得为了获得显著性随意二分；若必须分层，应使用临床预定义阈值并在图注中写明。
- Cox 模型报告 HR、95% CI 和 P 值，同时检验比例风险假设。
- 预测性能必须在独立验证集或 bootstrap 内部验证中评估。
- 所有模型评价给出置信区间，不只展示单点估计。

【六面板布局】
A. 患者纳入流程图
- 从原始病例、排除标准、最终训练队列和验证队列逐级展示。
- 每个框写明 n 和排除原因。
- 使用纯 Matplotlib patches 绘制，保持矢量输出。
- 流程方向自上而下，避免复杂装饰。

B. Kaplan–Meier 生存曲线
- 按 group 分层。
- 显示 95% CI、删失标记、中位生存时间及 log-rank P 值。
- 下方必须绘制 number-at-risk 风险表。
- 横轴范围不得超过实际可靠随访区间。
- 图中标明各组样本量和事件数。
- 若曲线交叉，提示 log-rank 检验局限，并可补充 RMST 差异。

C. 多变量 Cox 森林图
- 展示临床变量、HR、95% CI、P 值。
- 左侧为变量名称和参考组，中间为对数尺度森林图，右侧为数值列。
- HR=1 使用细虚线。
- 对比例风险假设不满足的变量进行时间交互、分层处理或明确标记。
- 连续变量注明 HR 对应的单位变化。

D. 时间依赖判别性能
- 绘制训练集和验证集在多个预定义时间点的 time-dependent AUC。
- 使用 bootstrap 95% CI 阴影。
- 同时给出 C-index 及其置信区间。
- 不得在测试集上选择最佳超参数或最佳时间点。

E. 校准与临床获益
- 上半部分绘制 1 年、3 年或领域合理时间点的校准曲线。
- 对角线表示理想校准。
- 展示 bootstrap 校正后的预测概率与观察概率。
- 下半部分绘制 Decision Curve Analysis，包含模型、全治疗、全不治疗。
- 阈值概率范围应符合真实临床决策区间。

F. 个体风险分布与模型稳定性
- 左侧展示训练集和验证集预测风险的雨云图。
- 右侧展示 bootstrap 中各变量系数分布或特征选择频率。
- 标明模型是否存在明显过拟合、系数不稳定或极端预测。

【视觉与排版】
- 所有文字使用简体中文，医学缩写首次出现时写中文全称。
- 采用低饱和蓝、橙、紫等色盲友好颜色。
- 不用红绿直接表示好坏。
- 生存曲线线宽 1.3–1.6 pt，置信区间透明度 0.12–0.18。
- 最终画布宽 180 mm，高 165 mm。
- 面板字母 A–F 左上对齐。
- 表格数值小数位统一：HR 和 CI 两位，P 值三位，P<0.001 时统一显示。

【程序要求】
- 使用 lifelines 完成 KM、Cox 和比例风险检查；使用 scikit-survival 完成时间依赖 AUC、C-index 或相关验证。
- 生成完整 Python 脚本，封装数据验证、模型拟合、bootstrap、绘图和导出函数。
- 使用 sklearn Pipeline 防止数据泄漏。
- 所有随机过程固定 seed。
- 输出模型摘要、比例风险诊断、性能指标和绘图数据 CSV。
- 导出 SVG、PDF、600 dpi TIFF 和 300 dpi PNG。
- 在代码末尾自动生成一段中文图注，说明队列、统计方法、删失处理、置信区间和缩写。
```

---

## 03｜EEG/MEG——事件相关电位、时频与脑网络图

**推荐组合：** MNE-Python、NetworkX、Matplotlib、SciencePlots

```markdown
你是一名认知神经科学、EEG/MEG 信号处理和顶刊科研可视化专家。请使用 Python 与 MNE-Python 生成一张中文标注的“任务态 EEG 神经动力学”六面板科研主图。

【输入】
- 预处理后的 Epochs 文件：[task-epo.fif]
- 被试信息：[participants.csv]
- 条件列：[condition]
- 被试编号：[subject_id]
- 可选行为变量：[reaction_time、accuracy、clinical_score]
- montage 必须真实存在，禁止随意生成电极位置。

【预处理核查】
- 输出被试数、试次数、条件试次数、电极数、采样率及时间范围。
- 检查坏道、参考方式、基线区间、滤波范围和伪迹剔除信息。
- 禁止在绘图阶段偷偷重新筛除不符合预期的被试。
- 所有组水平统计以被试为独立单位。
- 多时间点、多电极比较必须采用 cluster-based permutation 或其他合理的多重比较控制。

【布局】
A. 全脑 ERP butterfly 与全局场功率
- 灰色细线展示各电极平均 ERP。
- 叠加 ROI 电极平均波形和 95% 被试级 bootstrap CI。
- 下方或右侧附 GFP 曲线。
- 标记刺激起始 0 ms、基线区间和预定义分析窗。
- 不允许根据当前数据峰值临时选择分析窗后再检验。

B. 条件差异 ERP
- 绘制两条件的被试级 grand average。
- 下方用窄条显示 cluster permutation 显著时间段。
- 同时给出预定义窗口的均值差、标准化效应量和 95% CI。
- 若使用多 ROI，执行 FDR 校正。

C. 头皮地形图序列
- 在三个预定义时间窗绘制条件差异 topomap。
- 所有 topomap 使用相同的对称色标范围。
- 标记显著电极簇，但不能遮挡电位分布。
- 使用真实 montage 和鼻尖/耳廓轮廓。
- 色条注明单位，例如 μV。

D. 时频功率图
- 展示指定 ROI 的基线校正后功率变化。
- 频率轴使用线性或对数尺度，但需符合研究问题。
- 采用发散色图，0 为中心。
- 叠加通过 cluster permutation 的显著轮廓。
- 标记 θ、α、β 等频段边界，但不要使用厚重色块。

E. 功能连接网络
- 计算预定义时间–频率窗内的连接指标，例如 wPLI、coherence 或 imaginary coherence。
- 避免直接使用易受体积传导影响的指标而不做解释。
- 只展示经置换检验/FDR 后显著的边。
- 节点位置基于真实电极坐标。
- 节点大小表示节点强度或中心性，边宽表示效应量。
- 使用 NetworkX 完成网络统计与绘制。

F. 神经指标—行为关系
- 横轴为预定义神经指标，纵轴为行为或临床变量。
- 绘制散点、稳健回归线和 95% CI。
- 标注相关系数、置信区间、P 值及样本量。
- 若存在协变量，使用偏相关或回归残差，并明确说明。
- 标记高影响点，但不得随意删除。

【视觉规范】
- 全图宽 180 mm，高 155–165 mm。
- 中文字体使用思源黑体或 Noto Sans CJK SC。
- 波形遵循领域习惯，并在图中明确注明“负向朝上”或“正向朝上”。
- 同一条件在所有面板使用一致颜色。
- 色图使用 perceptually uniform 方案，避免 jet。
- 统计显著性优先使用簇轮廓、置信区间和效应量，减少星号堆叠。

【代码交付】
- 输出可运行脚本，包含：
  load_and_validate_epochs()
  compute_subject_evokeds()
  run_cluster_statistics()
  compute_tfr()
  compute_connectivity()
  make_figure()
  export_results()
- 运行时打印每一步的数据维度和被试数量。
- 保存中间统计结果为 NPZ/CSV。
- 导出 SVG、PDF、600 dpi TIFF 和 PNG。
- 生成中文图注，准确说明基线校正、统计检验、置换次数、连接指标和置信区间。
```

---

## 04｜功能磁共振——脑激活、连接组与解码性能图

**推荐组合：** Nilearn、NetworkX、Seaborn、Matplotlib

```markdown
你是一名功能磁共振、神经影像统计和 Nature Neuroscience 级科研绘图专家。请使用 Python、Nilearn、Nibabel、NetworkX 和 Matplotlib 制作一张中文标注的“脑激活—连接—行为预测”六面板主图。

【输入文件】
- 二级统计图：[group_zmap.nii.gz]
- 解剖模板：[t1_template.nii.gz]，若为空使用 Nilearn 官方模板
- ROI atlas：[atlas.nii.gz]
- ROI 标签：[atlas_labels.csv]
- 被试级 ROI 指标：[subject_roi_metrics.csv]
- 功能连接矩阵：[connectivity.npy]
- 解码结果或交叉验证预测：[decoding_predictions.csv]

【统计要求】
- 明确统计图是 z、t、beta 还是效应量。
- 阈值方法必须写入图中：FWE、FDR、cluster-wise correction 或预注册阈值。
- 不得将未校正阈值伪装为确认性结果。
- 连接矩阵统计以被试为单位，边级多重检验采用 FDR 或网络统计方法。
- 解码必须使用嵌套交叉验证，预处理、特征选择和标准化仅在训练折中拟合。
- ROC、AUC 和准确率应给出被试级或重复交叉验证置信区间。

【六面板】
A. 全脑 glass brain
- 使用四视角或 orthogonal glass brain 显示阈值化统计图。
- 正负效应使用以 0 为中心的发散色图。
- 图中注明统计量类型、阈值、校正方式和体素尺寸。
- 不显示未经阈值处理的背景噪声。

B. 皮层表面映射
- 将统计图投影到左右半球表面。
- 展示 lateral 和 medial 视角。
- 与 A 使用相同色标范围。
- 使用浅灰皮层背景、适度 sulcal depth 阴影。
- 避免强光照造成数值误读。

C. 关键 ROI 效应森林图
- 展示预定义 ROI 的被试级效应均值、95% CI 和效应量。
- 以 0 为参考线。
- ROI 名称采用中文，后附标准 atlas 缩写。
- 同时显示每个 ROI 的样本量和 FDR。
- 不用柱状图替代个体分布。

D. 功能连接矩阵
- 按脑网络或解剖模块排序。
- 使用层次聚类仅作为可视化辅助，不得改变统计假设。
- 增加网络边界线和模块标签。
- 色标以 0 为中心。
- 对角线可掩膜。
- 若展示组间差异，只显示通过校正的连接，其他位置置为浅灰。

E. 脑网络 connectome
- 节点位于 atlas ROI 质心。
- 节点颜色表示网络归属，大小表示中心性或效应量。
- 仅显示显著或前预定义百分位的边，并明确阈值。
- 正负连接采用不同线型或色相。
- 避免“毛线球”式过度连边。

F. 解码与行为预测
- 左侧绘制 ROC 和 PR 曲线，显示交叉验证均值与置信带。
- 右侧绘制观察值与交叉验证预测值散点。
- 标注 AUC、balanced accuracy、相关系数、MAE 或领域适用指标。
- 增加 identity line 和校准趋势。
- 不展示训练集拟合性能作为主要结果。

【版式要求】
- 画布 180 mm × 160 mm，A–F 面板。
- 白色背景，中文文字统一。
- 颜色对色觉缺陷友好。
- 脑图色条、连接矩阵色条不得共用错误单位。
- 所有图像插值方式明确，禁止为“更漂亮”而过度平滑。
- 注释不遮挡关键脑区。

【程序要求】
- 完整可运行脚本，不得只给函数片段。
- 自动验证 NIfTI affine、空间维度和 atlas 对齐。
- 对 atlas 标签缺失、矩阵维度不匹配、NaN 和无显著体素做错误处理。
- 保存阈值化 NIfTI、ROI 统计表、显著连接边表和模型指标。
- 输出 SVG/PDF；脑表面渲染若只能栅格化，应以至少 600 dpi 嵌入。
- 同时生成一段中文图注，准确列出 atlas、阈值、校正方法、交叉验证方案及缩写。
```

---

## 05｜气候与地球系统——极端事件、空间趋势及归因图

**推荐组合：** Xarray、Cartopy、GeoPandas、JoyPy、Matplotlib

```markdown
你是一名气候动力学、极端事件归因、地球系统科学和顶刊制图专家。请使用 Python、Xarray、Dask、Cartopy、GeoPandas、SciPy、Statsmodels 和 Matplotlib 制作一张中文标注的“区域极端高温变化及归因”六面板主图。

【数据】
- 观测数据：[observation.nc]
- 历史全强迫集合：[historical_all_forcing/*.nc]
- 自然强迫集合：[historical_natural/*.nc]
- 未来情景集合：[scenario/*.nc]
- 区域边界：[study_region.geojson]
- 变量：[tasmax]
- 时间范围：[1981–2025]
- 所有数据需检查单位、日历类型、经度范围、缺测和空间网格。

【预处理】
- 使用 Xarray 保持维度、坐标和属性。
- 单位统一为 °C。
- 若数据使用 0–360° 经度，转换并正确排序。
- 计算极端指标前处理 leap day 和不同日历。
- 模型与观测比较时明确重网格方法；对守恒变量优先采用守恒重网格。
- 空间趋势不得把每个格点当作完全独立样本。
- 时间趋势考虑自相关，可采用 prewhitening、HAC 或 block bootstrap。
- 空间显著性使用 FDR 或 field significance，而不是满图散布未经校正的点。

【六面板】
A. 基准期极端高温气候态地图
- 使用合适的等面积或区域投影。
- 填色表示基准期 TXx 或研究定义的极端指标。
- 叠加海岸线、国界和研究区域边界。
- 色条标明单位。
- 添加比例尺、经纬网和关键地名，但避免行政边界过度抢眼。

B. 线性趋势与显著性
- 填色表示每十年变化率。
- 以 0 为中心使用发散色图。
- 通过场显著性/FDR 的格点使用稀疏黑点或斜线表示。
- 图中注明趋势估计方法、时间段和校正方法。
- 避免密集 stippling 遮盖底图。

C. 区域平均时间序列
- 绘制观测、全强迫集合均值、自然强迫集合均值。
- 模型集合使用 5–95% 或 95% CI 阴影。
- 添加长期趋势线和重要事件年份。
- 使用面积权重 cos(latitude) 计算区域平均。
- 不得仅绘制模型均值而隐藏集合离散度。

D. 极端指数分布演化
- 使用 JoyPy 或自定义 ridgeline 图展示不同年代的年最大高温分布。
- 所有年代使用一致的核密度带宽策略。
- 叠加各年代中位数和 95% bootstrap CI。
- 不允许因归一化方式导致不同年代样本量被错误解读。

E. 观测—模型一致性与归因
- 横轴为模型模拟趋势，纵轴为观测趋势或区域子区趋势。
- 点代表模型或集合成员。
- 添加 identity line、误差条和稳健回归。
- 用不同形状区分全强迫和自然强迫。
- 标注可检测性/归因统计量及置信区间，但不得凭视觉重叠直接下结论。

F. 未来风险变化
- 绘制不同情景下重现期或超阈值概率变化。
- 中心线为集合中位数，带状区域为集合不确定性。
- 添加基准期参考线。
- 若计算风险比，使用对数纵轴并展示有限样本置信区间。
- 清楚区分气候模型不确定性、内部变率和情景不确定性。

【制图要求】
- 最终画布 180 mm × 155 mm。
- 地图投影和数据 transform 必须正确区分。
- 不使用 jet/rainbow。
- 海洋、无数据区和非显著区采用不同视觉编码。
- 中文字体和负号正常显示。
- 图中所有数值精度、单位和时间段一致。
- 面板之间地图范围、海岸线分辨率和色标逻辑统一。

【代码要求】
- 使用惰性加载与 Dask，避免一次性读取全部集合数据。
- 模块化实现数据标准化、极端指数、趋势、自相关校正、空间 FDR、集合统计和绘图。
- 对坐标不单调、维度命名不同、calendar 不同、单位缺失等情况进行处理。
- 输出每个面板使用的整理后 NetCDF/CSV。
- 保存 SVG、PDF、600 dpi TIFF 和 PNG。
- 生成中文图注和一段方法说明，列明指标定义、基准期、面积权重、重网格和不确定性估计。
```

---

## 06｜材料科学——三元成分、微结构与性能优化图

**推荐组合：** mpltern、PyVista、Seaborn、Matplotlib、SciencePlots

```markdown
你是一名材料信息学、合金设计、显微结构分析和顶刊科研绘图专家。请使用 Python 绘制一张中文标注的“成分—微结构—性能—机制”六面板材料科学主图，目标风格为 Nature Materials、Advanced Materials 或 Acta Materialia。

【输入数据】
1. 成分性能表：[composition_property.csv]
   - sample_id
   - element_A、element_B、element_C，三者和应为 1 或 100%
   - strength、ductility、conductivity、stability
   - phase_label
   - temperature
2. 三维微结构：[microstructure.vti/vtk]
3. 实验与模型预测：[model_predictions.csv]
4. 可选相边界或热力学计算结果：[phase_boundary.csv]

【数据检查】
- 自动检查三元成分之和，容差不超过 1e-6；超出容差时报告并禁止静默归一化。
- 单位必须从列名或配置字典读取。
- 重复样本、离群值和缺失值分别报告。
- 模型训练和测试按 sample_id 或实验批次划分，避免同批样本泄漏。
- 所有效应分析同时展示不确定性。

【六面板】
A. 三元成分空间与相区
- 使用 mpltern 绘制三元散点。
- 点颜色表示 phase_label，点大小表示样本量或测量置信度。
- 叠加相边界、已知相区和实验采样范围。
- 三个顶点用中文元素或相组分名称标注。
- 不得把三元比例错误映射为普通二维笛卡尔坐标。

B. 三元性能响应面
- 颜色表示 strength 或目标性能。
- 使用交叉验证模型预测连续响应面。
- 对无数据覆盖或距离训练样本过远区域进行遮罩，不得无边界外推。
- 叠加原始实验点和预测不确定性等高线。
- 色条标注物理单位。

C. 多目标 Pareto 前沿
- 横轴强度，纵轴延性，点颜色表示稳定性或温度。
- 标出非支配解、候选最佳样品和设计目标区。
- 添加实验误差条。
- 对性能量纲差异进行清晰说明，不得用未经解释的综合评分替代原始指标。

D. 三维微结构
- 使用 PyVista 显示体素或网格数据。
- 通过切片、等值面或体渲染表现两相/多相分布。
- 增加真实比例尺、坐标方向和体积分数说明。
- 使用正交相机或明确透视参数。
- 光照仅用于增强空间结构，不得改变颜色对数值的解释。
- 渲染背景透明或纯白。

E. 结构描述符与性能关联
- 绘制晶粒尺寸、孔隙率、界面密度等描述符与性能的偏依赖或稳健回归关系。
- 展示个体样本、回归趋势、95% CI 和边际分布。
- 标注相关系数时同时报告置信区间。
- 若使用机器学习解释，明确这是关联而非因果。

F. 模型验证与误差结构
- 左侧观察值—预测值散点，含 identity line。
- 右侧残差—预测值图或标准化残差分布。
- 标注外部测试集 R²、MAE、RMSE 和 bootstrap CI。
- 按 phase_label 使用不同形状，检查相区特异性偏差。
- 标记高杠杆样本但不擅自删除。

【风格规范】
- 中文标注，画布 180 mm × 158 mm。
- 三元图、散点和三维渲染采用一致的相颜色。
- 连续变量使用感知均匀色图。
- 不使用彩虹色、厚重阴影、伪 3D 柱图。
- 所有比例尺、单位、误差定义和模型训练范围清楚可见。

【代码要求】
- 输出完整 Python 脚本。
- 将绘图、三元插值、Pareto 识别、交叉验证、PyVista 渲染分别封装。
- 预测响应面必须输出有效域遮罩和不确定性。
- 对无法离屏渲染的 PyVista 环境提供 off-screen 设置和明确报错。
- 导出 SVG/PDF；三维面板以至少 600 dpi 透明 PNG 嵌入。
- 同时保存模型、交叉验证结果、Pareto 样本表和响应面数据。
- 自动生成中文图注，列出成分约束、模型方法、交叉验证、微结构表示和误差定义。
```

---

## 07｜复杂系统——动态网络、群落结构与鲁棒性图

**推荐组合：** NetworkX、HyperNetX、pyCirclize、Seaborn、Matplotlib

```markdown
你是一名复杂网络、系统生物学、网络科学与顶刊科研可视化专家。请使用 Python、NetworkX、HyperNetX、pyCirclize、NumPy、Pandas 和 Matplotlib 绘制一张中文标注的“动态复杂网络结构与鲁棒性”六面板主图。

【输入】
- 节点表：[nodes.csv]
  node_id、node_type、module、time、abundance、importance
- 边表：[edges.csv]
  source、target、weight、sign、time、interaction_type
- 可选超边表：[hyperedges.csv]
  hyperedge_id、member、weight、time
- 扰动实验：[perturbation.csv]

【分析要求】
- 验证自环、重复边、孤立节点、方向性和权重符号。
- 不得因绘图方便把有向图静默转成无向图。
- 社区检测固定随机种子，并报告算法和分辨率参数。
- 将视觉布局与统计结论分开：布局距离不能被解释为真实物理距离。
- 对中心性、模块富集、网络差异采用置换或适当的 null model。
- 多节点、多模块检验使用 FDR。

【六面板】
A. 模块化网络总览
- 使用稳定布局算法，所有时间点尽可能保持节点位置一致。
- 节点颜色表示 module，形状表示 node_type，大小表示预定义 importance。
- 边宽表示 |weight|，正负边使用不同线型。
- 仅显示达到统计阈值或预定义强度阈值的边。
- 对超高连接节点使用标签，其余节点不强制标注。

B. 环形模块互作图
- 使用 pyCirclize 绘制模块间汇总连接。
- 扇区长度表示模块节点数。
- 弦宽表示模块间总权重或显著边数。
- 弦颜色继承来源模块，透明度适中。
- 对方向性使用箭头或分层环带，不得丢失方向信息。

C. 网络拓扑分布
- 同一面板展示 degree/strength 的 CCDF，并与候选分布或 null network 比较。
- 使用对数坐标时正确处理 0 值。
- 不要仅凭 log–log 直线声称幂律。
- 图内注明拟合范围、估计方法和比较指标。

D. 群落与超图结构
- 左侧显示节点—超边关联矩阵或 HyperNetX 超图示意。
- 右侧显示模块纯度、模块度或超边规模分布。
- 通过随机重连网络获得 null distribution。
- 标注实际值在 null distribution 中的分位数和经验 P 值。

E. 动态网络演化
- 使用 alluvial/Sankey 风格展示节点从时间 t1 到 t2 到 t3 的模块迁移。
- 流宽表示节点数或总丰度。
- 只对高置信迁移进行着色，其余使用浅灰。
- 同时在下方绘制模块稳定性指标及 bootstrap CI。

F. 攻击与鲁棒性曲线
- 横轴为移除节点比例，纵轴为最大连通分量、效率或功能指标。
- 比较随机移除、按 degree、betweenness 和研究定义指标移除。
- 每种策略通过多次重复获得均值与 95% CI。
- 标注临界崩溃点及置信区间。
- 网络指标和功能指标不得混用同一纵轴。

【视觉规范】
- 中文标注，180 mm × 160 mm。
- 同一模块在所有面板使用相同颜色。
- 网络边透明度控制在 0.08–0.45，避免“毛线团”。
- 图例分层设计：节点、边、模块、统计阈值分别说明。
- 不使用随机布局导致结果每次变化。
- 面板字母和轴标题统一。

【代码要求】
- 完整可运行脚本。
- 分别实现数据验证、图构建、社区分析、超图分析、null model、鲁棒性模拟和绘图。
- 所有随机过程设置 seed。
- 大型网络自动采用边抽样、骨架化或栅格化节点，但统计分析仍基于完整网络。
- 输出节点指标表、模块互作矩阵、显著性结果、迁移矩阵和鲁棒性模拟结果。
- 导出 SVG、PDF、TIFF、PNG。
- 自动生成中文图注，说明网络类型、阈值、社区算法、null model 和扰动策略。
```

---

## 08｜贝叶斯层级模型——后验、诊断与预测检验图

**推荐组合：** ArviZ、Matplotlib、Seaborn

```markdown
你是一名贝叶斯统计、层级模型、因果推断和顶刊科研可视化专家。请使用 Python、ArviZ、PyMC/NumPyro 兼容的 InferenceData、Matplotlib 和 Seaborn 绘制一张中文标注的“贝叶斯层级模型估计与模型检验”六面板主图。

【输入】
- ArviZ InferenceData：[posterior.nc]
- 观测数据：[observed_data.csv]
- 参数映射配置：[parameter_labels.json]
- 可选模型比较文件：[model_comparison.csv]

【统计与诊断要求】
- 检查 chain、draw、warmup、divergence、tree depth、BFMI、R-hat 和 ESS。
- 对关键参数展示完整后验，而非只给后验均值。
- 可信区间统一为 94% HDI 或预注册水平，并在所有面板保持一致。
- 明确区分 posterior probability、credible interval 和频率学置信区间。
- 若存在发散或 R-hat 异常，应在图中标记并在代码输出警告，禁止隐藏。
- 模型比较应报告不确定性，不得只按单一 LOO 值机械排序。

【六面板】
A. 关键参数后验森林图
- 行为参数或组别效应。
- 点为后验中位数，粗线为 50% HDI，细线为 94% HDI。
- 0 或无效应值作为参考线。
- 右侧增加 P(参数>0) 或领域预定义阈值概率。
- 参数名称翻译为规范中文。

B. MCMC 诊断
- 展示关键参数 trace 和 rank plot。
- 每条链使用不同但低饱和颜色。
- 标出 warmup 之外的抽样。
- 图中汇总最大 R-hat、最小 bulk ESS、最小 tail ESS 和发散次数。
- 若参数很多，只显示预定义关键参数，完整诊断另存文件。

C. 后验预测检验
- 叠加观测分布和多条 posterior predictive 分布。
- 同时绘制关键统计量的 PPC，例如均值、方差、尾部比例。
- 避免只用一条平均预测曲线掩盖模型失配。
- 标注模型无法解释的系统性偏差。

D. 层级收缩
- 横轴为各组原始估计，纵轴为层级模型后验估计，或使用配对森林图。
- 连接同一组的非池化估计与部分池化估计。
- 点大小表示该组样本量。
- identity line 表示无收缩。
- 清楚说明收缩不是数据删除。

E. 条件效应与不确定性
- 横轴为连续预测变量，纵轴为预测响应。
- 绘制不同组别的后验中位数、50% 和 94% credible bands。
- 背景显示真实观测点或分箱摘要。
- 对缺乏数据支持的外推区使用阴影或遮罩。
- 若模型含非线性项，显示其完整曲线而非线性近似。

F. 模型比较与敏感性
- 左侧绘制 LOO/WAIC 差值及标准误。
- 右侧展示关键参数在不同先验、不同模型设定下的后验变化。
- 使用连接线强调同一参数。
- 标注 Pareto-k 异常点数量。
- 不将预测性能轻微差异夸大为确定性的模型优胜。

【视觉要求】
- 简体中文，180 mm × 155 mm。
- 后验区间使用线条和透明填充，不用柱状图。
- 相同参数在不同面板保持相同颜色。
- 诊断异常使用醒目但不过度饱和的橙红色。
- 所有概率和区间水平写清楚。
- 不使用星号表示贝叶斯“显著性”。

【代码要求】
- 输出完整脚本，自动读取 NetCDF InferenceData。
- 对 posterior、sample_stats、posterior_predictive 缺失提供友好提示。
- 自动生成诊断汇总 CSV、参数摘要 CSV、LOO 比较表和 PPC 统计表。
- 所有图形对象返回 Axes，便于二次编辑。
- 导出 SVG、PDF、600 dpi TIFF 和 PNG。
- 自动生成中文图注，说明先验、采样器、链数、有效样本量、HDI、PPC 和模型比较指标。
```

---

## 09｜多组学交集——UpSet、富集与效应方向一致性图

**推荐组合：** UpSetPlot、PyComplexHeatmap、Seaborn、Matplotlib

```markdown
你是一名多组学整合、生物信息学、功能富集和顶刊科研可视化专家。请使用 Python、UpSetPlot、PyComplexHeatmap、Pandas、SciPy、Statsmodels、Seaborn 和 Matplotlib 绘制一张中文标注的“多组学证据交集与功能机制”六面板主图。

【输入】
- 转录组结果：[transcriptomics.csv]
- 蛋白组结果：[proteomics.csv]
- 表观组结果：[epigenomics.csv]
- 代谢组结果：[metabolomics.csv]
- 通路富集结果：[pathway_enrichment.csv]
- 特征注释：[feature_annotation.csv]

每个组学结果至少包含：
feature_id、effect_size、p_value、q_value、direction、group、comparison。

【数据规则】
- 统一 feature_id 和物种注释版本。
- 明确同名基因、多探针、多蛋白亚型的处理策略。
- “进入集合”的规则必须预先定义，例如 q<0.05 且 |effect|>阈值。
- 不允许不同组学使用任意不同阈值而不说明。
- 富集分析使用可检测背景集合，不以全基因组作为默认背景。
- 多通路比较使用 FDR。
- 交集大小不等于生物学重要性，应同时展示效应方向和强度。

【六面板】
A. 各组学总体发现数量
- 使用横向棒棒糖图或点图展示每个组学的检测特征数、显著上调数和显著下调数。
- 标注总检测量和显著比例。
- 上下调使用色盲友好双色，未显著为浅灰。

B. UpSet 交集图
- 展示主要组学集合及其交集。
- 集合大小条和交集大小条分开。
- 按交集大小排序，但保留生物学重点交集的高亮。
- 将上调一致、下调一致、方向冲突用附加颜色或堆叠条表示。
- 过滤极小交集时必须在图注中说明阈值。
- 不使用四集合以上难以阅读的 Venn 图。

C. 交集特征效应一致性
- 横轴为转录组效应，纵轴为蛋白组或另一组学效应。
- 点颜色表示交集类别，形状表示功能类别。
- 添加 x=0、y=0 和稳健回归线。
- 四象限分别标注“同向升高、同向降低、方向冲突”。
- 报告 Spearman 相关、置信区间和样本数。

D. 多组学效应热图
- 行为精选特征，列为组学 × 比较。
- 颜色表示标准化效应方向和强度。
- 顶部注释条显示组学、条件和批次。
- 侧边注释显示功能类别、证据等级和交集类型。
- 聚类距离和链接方法写入图注。
- 缺失值使用独立颜色，不能误当作效应为零。

E. 通路富集气泡图
- 横轴为富集效应或 GeneRatio，纵轴为去冗余后的通路。
- 点大小表示命中特征数，颜色表示 −log10(FDR)。
- 使用语义相似度或重叠率去除高度重复通路。
- 以功能模块分组并增加分隔线。
- 标明背景集合和富集方法。

F. 证据整合网络
- 特征节点与通路节点构成二部图。
- 特征节点颜色表示综合效应方向，大小表示跨组学支持数量。
- 通路节点按功能模块着色。
- 仅显示高置信边或头部通路。
- 使用固定布局，避免边过密。
- 图旁增加综合证据评分公式和组成部分说明。

【视觉要求】
- 中文标注，宽 180 mm，高约 160 mm。
- 各组学拥有固定颜色，并贯穿所有面板。
- 方向颜色与组学颜色分开编码，避免图例混乱。
- 图例分为“组学来源”“效应方向”“统计显著性”三个部分。
- 复杂热图文字最小不得低于最终印刷 6.5 pt。

【代码要求】
- 生成完整脚本和配置区。
- 自动验证特征 ID、重复项、方向与效应符号一致性。
- 输出交集成员表、方向一致性表、富集结果和绘图矩阵。
- 对没有足够交集、没有显著通路等情况生成信息性空面板，不得报错终止。
- 导出 SVG、PDF、TIFF、PNG。
- 自动生成中文图注，说明集合阈值、背景集、多重检验、聚类和证据评分。
```

---

## 10｜纵向队列——轨迹、状态转移和变化点综合图

**推荐组合：** JoyPy、Seaborn、plotnine、Matplotlib、pySankey2

```markdown
你是一名纵向数据分析、时间序列、混合效应模型和顶刊科研可视化专家。请使用 Python 绘制一张中文标注的“长期随访轨迹、个体异质性与状态转移”六面板主图。

【输入】
纵向表：[longitudinal_data.csv]

必须包含：
- subject_id
- time
- outcome
- group
- state
- treatment
- age、sex 或其他协变量
- 可选 event_time、dropout、site

【统计原则】
- subject_id 是独立单位，重复测量不是独立样本。
- 检查不规则随访、重复时间点、失访模式和不同组随访长度。
- 使用线性/广义线性混合模型、GAMM 或其他适合模型。
- 个体随机截距、随机斜率应由模型和数据支持决定。
- 不可把所有测量点直接做普通线性回归。
- 对非随机失访进行敏感性分析或至少可视化。
- 时间窗、变化点和状态定义必须预先设定或明确为探索性分析。

【六面板】
A. 个体纵向轨迹
- 每位受试者使用细透明线。
- 叠加组别模型估计均值及 95% CI。
- 对样本特别密集时使用分层抽样显示个体线，但模型基于完整数据。
- 图中展示各时间点实际在访人数。

B. 时间分布山脊图
- 使用 JoyPy 展示不同随访阶段 outcome 分布。
- 时间按临床合理区间分箱。
- 每条分布标注中位数和四分位范围。
- 核密度采用一致带宽策略。
- 同时显示每个时间窗样本数，避免将稀疏后期误认为稳定分布。

C. 混合模型效应森林图
- 展示时间、组别、时间×组别及关键协变量的估计值和 95% CI。
- 对非线性时间项展示整体检验和关键导数/差异。
- 明确连续变量单位变化。
- 参考线为 0 或无效应值。

D. 个体变化率异质性
- 展示随机斜率后验/BLUP 分布或患者级稳健斜率。
- 按组别绘制雨云图。
- 标出极端轨迹个体，但避免将收缩估计当作无偏真实个体参数。
- 显示组间差异及 bootstrap CI。

E. 状态转移 Sankey
- 展示基线、中期、末期三个阶段的状态转移。
- 流宽表示人数。
- 流颜色继承起始状态或使用一致状态颜色。
- 每个节点标注人数和比例。
- 失访作为独立状态显示，不得直接删除。
- 状态顺序固定，减少不必要交叉。

F. 变化点与临床事件
- 绘制总体标准化 outcome 时间序列及模型平滑趋势。
- 展示候选变化点的置信区间或后验概率。
- 在下方添加治疗调整、政策变化或重要临床事件时间轴。
- 区分确认性变化点和探索性变化点。
- 不得只选择最符合叙事的单一变化点。

【排版】
- 中文标注，180 mm × 155 mm。
- 同一组别、状态在所有面板颜色保持一致。
- 时间单位统一。
- 置信区间使用透明带，不用误导性的标准误差柱。
- 失访、缺失和未观测使用浅灰或独立符号。
- 图中尽可能展示有效样本量。

【代码要求】
- 完整脚本，使用 statsmodels、PyMC 或适当模型库。
- 自动检查每位受试者随访次数和时间排序。
- 模型拟合与绘图数据分离。
- 输出固定效应、随机效应、预测轨迹、状态转移矩阵和失访汇总表。
- 对模型不收敛、奇异随机效应结构和极少状态转移给出警告。
- 导出 SVG、PDF、600 dpi TIFF 和 PNG。
- 自动生成中文图注，说明模型、随机效应、置信区间、状态定义和失访处理。
```

---

# 二、英文科研绘图提示词

> 以下提示词使用中文说明，但明确要求最终图中所有标题、坐标轴、图例、注释和图注均使用专业英文。

## 11｜Spatial transcriptomics tissue architecture figure

**推荐组合：** Squidpy、Scanpy、PyComplexHeatmap、pyCirclize

```markdown
Act as a computational pathologist, spatial-transcriptomics analyst, and senior scientific-visualization designer. Produce a publication-ready six-panel Python figure describing spatial tissue architecture and cell–cell interactions. All visible figure text must be written in concise, professional English.

【Input】
- Spatial AnnData/SpatialData object: [spatial_data.h5ad]
- Histology image: [histology.tif]
- Spatial coordinates: adata.obsm["spatial"]
- Metadata:
  sample_id, patient_id, region, condition, response, cell_type, spatial_domain
- Raw counts: adata.layers["counts"]
- Optional segmentation polygons: [cell_boundaries.geojson]

【Statistical requirements】
- Treat patients or tissue sections—not individual spots/cells—as independent biological replicates.
- Report the number of patients, sections, cells/spots, spatial domains, and excluded observations.
- Perform differential expression using patient-aware pseudobulk or an explicitly justified mixed model.
- Correct gene-, pathway-, and interaction-level tests using Benjamini–Hochberg FDR.
- Spatial autocorrelation must be evaluated against an appropriate spatial permutation null.
- Do not claim cell–cell communication from ligand/receptor co-expression alone without stating the inferential limitation.

【Figure layout: 3 × 2 panels】
A. Histology-aligned spatial cell map
- Display the histology image in muted grayscale.
- Overlay segmented cells or spots colored by cell type.
- Preserve image aspect ratio and coordinate orientation.
- Include a physical scale bar in μm or mm.
- Use rasterized cell points while retaining vector labels and scale bars.
- Label only major tissue regions.

B. Spatial-domain map
- Show inferred spatial domains with discrete colors.
- Overlay domain boundaries using thin vector contours.
- Use the same coordinate limits as panel A.
- Add a compact inset summarizing domain size and patient representation.
- Do not interpret arbitrary cluster numbers as biological identities.

C. Spatial-neighborhood enrichment
- Plot a symmetric cell-type neighborhood-enrichment matrix.
- Order cell types by lineage or hierarchical clustering.
- Colors must represent standardized enrichment/depletion scores centered at zero.
- Mark FDR-significant entries using small outlined symbols rather than asterisks covering the matrix.
- Include the permutation count and FDR threshold in the panel note.

D. Spatially variable programs
- Create a complex heatmap of selected spatial genes or pathway scores across domains and patients.
- Add top annotations for patient, condition, tissue region, and batch.
- Add row annotations for biological program.
- Missing values must have a distinct color and must not be interpreted as zero.
- Standardize within gene only when biologically justified and label the scale as “Row z-score”.

E. Ligand–receptor communication
- Create a circular chord diagram summarizing significant sender–receiver interactions.
- Sector size represents the number of cells/spots or total interaction capacity.
- Chord width represents an interaction effect score, not raw cell count.
- Show only interactions reproduced across a predefined fraction of patients.
- Use directional arrows when direction is part of the analysis.
- Add a small legend explaining sender, receiver, width, and significance.

F. Spatial gradient and outcome association
- Display a spatial distance gradient from a predefined anatomical boundary or niche.
- In an adjacent inset, plot patient-level pathway score against treatment response or clinical outcome.
- Show individual patient values, robust regression, and 95% confidence interval.
- Report effect size, confidence interval, sample size, and adjusted P value.
- Clearly distinguish exploratory from confirmatory associations.

【Design】
- Figure size: 180 mm × approximately 160 mm.
- Use Arial, Helvetica, or Noto Sans.
- Final text sizes: panel labels 10–11 pt; axis labels 7–8 pt; tick labels at least 6.5 pt.
- Use a colorblind-safe palette and perceptually uniform continuous colormaps.
- Avoid rainbow maps, glossy effects, thick shadows, and decorative 3D.
- Maintain identical cell-type colors across all panels.
- Keep histology visible without overpowering the molecular overlay.

【Code deliverables】
- Return a complete executable Python script.
- Use Scanpy/Squidpy-compatible APIs where appropriate.
- Separate functions for loading, validation, spatial statistics, pseudobulk analysis, interaction analysis, plotting, and export.
- Check image-coordinate transformations, spatial scaling, missing metadata, duplicated cells, and mismatched patient identifiers.
- Save all statistical results and panel-ready tables.
- Export SVG, font-embedded PDF, 600-dpi TIFF, and 300-dpi PNG.
- Generate a publication-style English figure legend specifying cohort size, spatial statistics, permutation scheme, multiple-testing correction, and abbreviations.
```

---

## 12｜Multi-omics genomic Circos and regulatory integration figure

**推荐组合：** pyCirclize、PyComplexHeatmap、UpSetPlot、Matplotlib

```markdown
Act as a genomics, epigenomics, and regulatory-network visualization expert. Create a six-panel, English-language, publication-quality Python figure integrating genomic alterations, gene expression, chromatin accessibility, and regulatory interactions.

【Input files】
- Genome coordinates: [genome_features.bed]
- Differential expression: [rna_de.csv]
- Differential accessibility: [atac_de.csv]
- Copy-number segments: [cnv_segments.csv]
- Structural variants: [sv_links.csv]
- Enhancer–gene links: [regulatory_links.csv]
- Sample annotations: [sample_metadata.csv]

Required columns must be validated explicitly. Genomic coordinates must use a single genome assembly, stated in the figure legend.

【Analysis requirements】
- Verify chromosome naming conventions and genome assembly consistency.
- Resolve duplicated gene identifiers using a documented rule.
- Separate sample-level events from cohort-level frequencies.
- Apply FDR correction to gene, peak, and regulatory-link tests.
- Do not treat nearby enhancer–gene pairs as validated regulation unless supported by the specified evidence.
- Use patient/sample as the replication unit.
- Preserve effect direction across omics layers.

【Panels】
A. Multi-track Circos overview
- Use pyCirclize.
- Outer track: chromosome ideograms.
- Track 2: cohort-level CNV frequency, gains outward and losses inward.
- Track 3: differential RNA expression.
- Track 4: differential chromatin accessibility.
- Inner links: high-confidence structural variants or enhancer–gene interactions.
- Use shared genomic coordinates and carefully aligned track scales.
- Label only predefined driver genes and major rearrangements.
- Include the genome assembly in the panel subtitle.

B. Regional locus zoom
- Display one mechanistically important genomic region.
- Show gene models, accessibility peaks, enhancer annotations, CNV segments, and regulatory links.
- Align every track to the same genomic x-axis.
- Use arrowheads for gene direction.
- Highlight the focal gene with a restrained accent color.
- Include genomic coordinates and scale.

C. Cross-omics effect concordance
- Plot RNA log2 fold change against accessibility or methylation effect.
- Use point shape for genomic context and color for regulatory evidence.
- Add zero reference lines and robust regression.
- Show Spearman correlation, confidence interval, FDR, and number of matched features.
- Label a limited set of predefined genes using collision-resistant text placement.

D. Multi-omics UpSet plot
- Define sets using explicit thresholds.
- Show intersections among RNA, ATAC, CNV, methylation, or proteomic evidence.
- Add stacked bars indicating concordant versus discordant effect directions.
- State filtering rules and omitted low-frequency intersections.

E. Regulatory program heatmap
- Rows: selected genes/regulatory programs.
- Columns: samples grouped by phenotype.
- Heatmap values: standardized activity or effect scores.
- Top annotations: phenotype, batch, molecular subtype, treatment.
- Side annotations: pathway, chromosome, evidence class.
- Use a distinct missing-value color.
- Include dendrograms only when clustering is scientifically intended.

F. Regulatory network
- Construct a directed graph linking enhancers, transcription factors, genes, and pathways.
- Node shape indicates entity type.
- Node size indicates evidence-weighted centrality.
- Edge width indicates support strength.
- Edge style distinguishes activation, repression, and structural linkage.
- Show only reproducible high-confidence edges.
- Add an explicit legend and a formula describing the integrated evidence score.

【Visual design】
- All text in English.
- Figure width 180 mm, height 160–170 mm.
- Chromosome and omics colors must remain consistent across panels.
- Avoid saturated rainbow palettes.
- Do not overload the Circos plot with every detected event.
- Export text and simple geometry as vectors.
- Ensure minimum final font size of 6.5 pt.

【Code】
- Return a complete Python program with a configuration block.
- Use pyCirclize, PyComplexHeatmap, UpSetPlot, NetworkX, Pandas, NumPy, and Matplotlib.
- Validate chromosome coordinates and automatically report out-of-range events.
- Save matched-feature tables, intersection membership, regulatory-network edges, and plot-ready matrices.
- Export SVG, PDF, 600-dpi TIFF, and PNG.
- Produce an English figure legend explaining genome build, thresholds, statistical tests, FDR correction, and visual encodings.
```

---

## 13｜Geospatial health disparity and accessibility figure

**推荐组合：** GeoPandas、Cartopy、Xarray、NetworkX、Matplotlib

```markdown
Act as a spatial epidemiologist, GIS scientist, and journal cartographer. Create a six-panel English-language figure quantifying geographic health disparities, service accessibility, and spatial uncertainty.

【Input】
- Administrative boundaries: [regions.geojson]
- Population raster or table: [population.tif/csv]
- Disease outcomes: [health_outcomes.csv]
- Facility locations: [facilities.geojson]
- Travel-time surface: [travel_time.nc]
- Socioeconomic indicators: [socioeconomic.csv]
- Region identifier: [region_id]

【Spatial-statistical requirements】
- Validate CRS for every layer.
- Reproject to a suitable local equal-area/equidistant CRS for area and distance calculations.
- Use population denominators and report whether rates are crude, age-standardized, or model-based.
- Suppress or model unstable estimates in low-population areas.
- Quantify uncertainty for mapped estimates.
- Account for spatial autocorrelation in regression or clearly label ordinary regression as descriptive.
- Correct multiple local spatial tests when applicable.
- Never compare polygon areas or distances in geographic latitude/longitude coordinates.

【Panels】
A. Population-adjusted health outcome map
- Choropleth of age-standardized rate or modeled risk.
- Use a sequential perceptually uniform colormap.
- Show missing/suppressed regions with hatching or neutral gray.
- Include scale bar, north arrow only if useful, projection, data year, and compact source note.
- Avoid class breaks that exaggerate small differences; report the classification method.

B. Uncertainty map
- Map standard error, credible-interval width, or coefficient of variation.
- Use a different single-hue palette from panel A.
- Flag regions with estimates too uncertain for reliable ranking.
- Keep identical geographic extent and boundary styling.

C. Bivariate disparity map
- Combine health burden and socioeconomic disadvantage using a documented 3×3 bivariate legend.
- Ensure color combinations remain distinguishable for color-vision deficiencies.
- Include a clear two-dimensional legend with low-to-high directions.
- Avoid interpreting bivariate classes as causal categories.

D. Healthcare accessibility
- Map modeled travel time to the nearest appropriate facility.
- Overlay facility points scaled by capacity.
- Add contours for clinically relevant thresholds such as 30, 60, and 120 minutes.
- Mask oceans and no-data areas.
- Include population-weighted coverage summaries in an inset.

E. Spatial flow/network panel
- Display major patient flows, referral links, or origin–destination movements.
- Line width represents flow volume.
- Curved links reduce overlap.
- Show only major flows or statistically significant excess flows.
- Node size represents receiving capacity; node color represents region type.
- Preserve geographic coordinates rather than applying an abstract force layout.

F. Spatial regression and equity gradient
- Plot predicted outcome against deprivation or access metric.
- Show region-level points weighted visually by population.
- Add model estimate and 95% interval.
- Include a coefficient forest inset for key covariates.
- Report Moran’s I or residual spatial diagnostic when available.
- Clearly distinguish association from causation.

【Design】
- All visible labels in English.
- Figure dimensions 180 mm × approximately 160 mm.
- Use Natural Earth or supplied boundaries at a resolution appropriate to the output size.
- Use thin administrative borders and avoid excessive place labels.
- Harmonize map extents, projection, scale-bar style, and typography.
- Never use rainbow color maps.
- Include units in every colorbar.

【Code requirements】
- Return an executable Python script using GeoPandas, Cartopy, Xarray/Rasterio, Shapely, NetworkX, Matplotlib, and appropriate spatial-statistics libraries.
- Include CRS validation, geometry repair, population weighting, spatial joins, and uncertainty calculation.
- Handle antimeridian issues, invalid geometries, missing denominators, and duplicated region IDs.
- Save processed geospatial layers and plot-ready statistics.
- Export SVG/PDF plus 600-dpi TIFF/PNG.
- Generate an English figure legend documenting CRS, standardization, uncertainty, spatial model, thresholds, and data years.
```

---

## 14｜CFD/FEA three-dimensional simulation validation figure

**推荐组合：** PyVista、Xarray、Matplotlib、Seaborn

```markdown
Act as a computational-mechanics, CFD/FEA, and scientific-visualization specialist. Produce a six-panel English-language figure suitable for Journal of Fluid Mechanics, Nature Communications, or a leading engineering journal.

【Input】
- Simulation mesh/results: [simulation.vtu/vtk/xdmf]
- Time-resolved fields: velocity, pressure, temperature, stress, displacement, or user-defined scalar
- Experimental validation profiles: [experiment.csv]
- Solver convergence history: [residuals.csv]
- Mesh-independence results: [mesh_study.csv]
- Boundary-condition metadata: [config.yaml]

【Scientific requirements】
- Verify field units, mesh dimensionality, coordinate system, and time step.
- Distinguish nodal from cell-centered variables.
- Do not interpolate across disconnected regions without explicit justification.
- Use the same scalar range when comparing cases.
- State whether values are instantaneous, phase-averaged, time-averaged, or normalized.
- Experimental comparison must retain measurement uncertainty.
- Mesh-independence and convergence evidence must be visible.

【Panels】
A. Geometry and computational mesh
- Render the full geometry in PyVista.
- Show surface mesh or a clipped section exposing internal cells.
- Add coordinate triad, physical scale, inlet/outlet labels, and boundary-condition arrows.
- Use a neutral material color and thin mesh lines.
- Avoid perspective distortion; use an orthographic camera when appropriate.

B. Scalar-field surface or volume rendering
- Display pressure, temperature, von Mises stress, or the primary scalar field.
- Use a perceptually uniform colormap and a labeled physical-unit colorbar.
- Add an isosurface or clipped volume only when it clarifies internal structure.
- Preserve the same color scale across cases.

C. Vector field and stream structures
- Display streamlines, pathlines, glyphs, or displacement vectors.
- Seed locations must be physically meaningful and stated.
- Encode velocity magnitude by color and direction by geometry.
- Limit streamline density to avoid occlusion.
- For structural mechanics, use a clearly stated displacement amplification factor.

D. Quantitative slice/line profile
- Extract one or more predefined planes or centerlines.
- Plot simulation profiles against experimental measurements.
- Include experimental error bars and, if available, simulation uncertainty.
- Report normalized RMSE, bias, and confidence interval.
- Do not tune the plotted slice after viewing the discrepancy.

E. Solver and mesh convergence
- Plot residual histories on a log scale.
- Add a second inset showing the quantity of interest versus mesh size or cell count.
- Mark the selected production mesh.
- Report asymptotic convergence or grid-convergence index where available.
- Clearly distinguish nonlinear iteration, physical time, and mesh refinement.

F. Error or sensitivity field
- Show simulation–experiment error, case difference, or parameter sensitivity.
- Use a diverging colormap centered at zero for signed differences.
- Include a histogram or cumulative distribution inset of absolute error.
- Mark regions exceeding a predefined engineering tolerance.
- Do not use different color ranges to make cases appear artificially similar.

【Rendering and layout】
- 180 mm × 155–165 mm.
- White or transparent rendering background.
- Consistent camera, lighting, and scalar bar dimensions.
- Use screen-space ambient occlusion only subtly.
- Avoid glossy, cinematic, or decorative rendering.
- Embed high-resolution PyVista renders into a vector Matplotlib layout.
- All labels, annotations, and legends in English.

【Code】
- Return a complete executable script.
- Use PyVista off-screen rendering to support servers and CI.
- Separate mesh loading, field validation, derived quantities, profile extraction, convergence analysis, plotting, and export.
- Check missing arrays, mixed units, invalid cells, NaNs, and incompatible experimental coordinates.
- Save extracted profiles, error metrics, convergence metrics, and camera settings.
- Export SVG/PDF with 600-dpi embedded renders, plus TIFF and PNG.
- Produce an English legend stating solver, mesh size, field definition, normalization, comparison metrics, and displacement/visualization scaling.
```

---

## 15｜Ecological composition, environmental gradient and community assembly figure

**推荐组合：** mpltern、Cartopy、JoyPy、NetworkX、Seaborn

```markdown
Act as a quantitative ecologist, community-composition analyst, and publication-figure designer. Create a six-panel English-language Python figure linking species composition, environmental gradients, spatial distribution, and community assembly.

【Input】
- Community abundance table: [community.csv]
- Sample metadata: [metadata.csv]
- Geographic coordinates: longitude, latitude
- Environmental variables: temperature, precipitation, pH, nutrient indices
- Functional groups: [functional_groups.csv]
- Optional phylogenetic or interaction network: [network_edges.csv]

【Statistical requirements】
- Explicitly handle compositional data constraints.
- State transformation used for community data, such as Hellinger or CLR with an appropriate zero strategy.
- Use sites/sampling units as replicates.
- Account for repeated surveys or spatial dependence.
- Correct multiple taxon and pathway tests.
- Ordination significance must use permutation tests respecting the sampling design.
- Do not infer ecological interaction solely from correlation.

【Panels】
A. Ternary functional composition
- Use mpltern to show relative abundance of three predefined functional groups.
- Points represent sites, color represents habitat, and size represents sampling completeness.
- Add confidence regions or group centroids with bootstrap uncertainty.
- Verify that the three components sum to one.
- Label triangle axes with group names and percentage ticks.

B. Ordination and environmental vectors
- Use PCoA/NMDS/RDA as scientifically appropriate.
- Plot sites with confidence ellipses based on resampling, not visual decoration.
- Add significant environmental vectors from permutation testing.
- Report stress or explained variance.
- Avoid interpreting arbitrary axis rotations biologically.

C. Spatial community map
- Map site-level diversity or community score with Cartopy.
- Use an appropriate projection and a physical scale bar.
- Encode uncertainty or sample completeness using point outline/opacity.
- Add only necessary geographic context.

D. Seasonal distribution ridgelines
- Use JoyPy to show the distribution of a diversity or trait metric across seasons/elevational bands.
- Use consistent bandwidth and normalization.
- Label median, interquartile range, and sample size.
- Avoid comparing density heights when normalization differs.

E. Environmental response curves
- Plot modeled response of diversity or focal taxa along environmental gradients.
- Use GAMM/mixed-model predictions with 95% intervals.
- Show observed points with low opacity.
- Shade extrapolation regions outside the central data support.
- Include site or year random effects when appropriate.

F. Assembly or interaction network
- Nodes represent taxa or functional groups.
- Edges represent independently supported associations or known interactions.
- Node size represents prevalence; color represents guild.
- Show only stable edges recovered across bootstrap samples.
- Include a null-model comparison of modularity or nestedness in an inset.
- State clearly that statistical associations do not prove direct interaction.

【Design and code】
- All text in English.
- 180 mm × 160 mm.
- Use a muted, colorblind-safe habitat palette.
- Use consistent group colors across ternary, ordination, ridgeline, and network panels.
- Return a complete modular Python script.
- Save transformed community matrices, ordination results, permutation tests, model predictions, and network stability.
- Export SVG, PDF, 600-dpi TIFF, and PNG.
- Generate a detailed English figure legend including transformation, distance metric, permutation restrictions, model structure, and uncertainty estimation.
```

---

## 16｜Energy/material-flow Sankey and efficiency-loss figure

**推荐组合：** Matplotlib Sankey、pySankey2、Seaborn、SciencePlots

```markdown
Act as an energy-systems analyst, industrial-ecology researcher, and high-end scientific-figure designer. Generate a six-panel English-language Python figure describing system-level energy or material flows, efficiencies, losses, and uncertainty.

【Input】
- Flow table: [flows.csv]
  source, target, flow_value, unit, stage, scenario, uncertainty_sd
- Process metrics: [process_metrics.csv]
- Scenario results: [scenarios.csv]
- Time series: [annual_flows.csv]
- Optional life-cycle impacts: [lca_impacts.csv]

【Accounting requirements】
- Validate conservation at every process node.
- Report absolute and relative balance error.
- Do not silently normalize inconsistent flows.
- Use one physical unit per Sankey panel or convert all flows transparently.
- Distinguish energy, exergy, mass, carbon, or monetary flows.
- Propagate uncertainty where source distributions are available.
- State whether losses are physical losses, conversion losses, rejected heat, or unaccounted balance.

【Panels】
A. System-boundary schematic
- Draw a clean process diagram using Matplotlib patches.
- Identify inputs, conversion stages, products, recirculation, losses, and the study boundary.
- Include functional unit and reference year.
- Keep this schematic qualitative; do not encode flow width unless values are shown.

B. Quantitative Sankey diagram
- Use Matplotlib Sankey or pySankey2.
- Flow widths must be exactly proportional to the reported values.
- Separate useful outputs, internal recirculation, and losses.
- Use consistent colors by flow type.
- Label major flows with value and unit.
- Aggregate flows below a documented threshold into “Other”.
- Display node-balance error if it exceeds tolerance.

C. Stage-wise efficiency
- Plot conversion efficiency or yield for each stage as point estimates with uncertainty intervals.
- Avoid bar charts starting above zero.
- Add an overall system-efficiency reference.
- Clearly distinguish efficiency percentage from contribution percentage.

D. Loss decomposition
- Use a horizontal waterfall or ranked dot plot to quantify loss mechanisms.
- Show both absolute loss and percentage of total input.
- Include uncertainty bars.
- Order loss categories by physical stage or magnitude, whichever better supports interpretation.

E. Scenario comparison
- Compare baseline and alternative scenarios for total input, useful output, emissions, and efficiency.
- Use paired points or dumbbell plots rather than grouped 3D bars.
- Report absolute change, relative change, and uncertainty.
- Mark scenarios that violate feasibility or balance constraints.

F. Temporal transition
- Plot annual system input, useful output, and losses as lines or stacked areas only when components form a meaningful total.
- Add policy/technology milestone annotations.
- Include uncertainty bands where available.
- Use a secondary axis only if units are genuinely incompatible and make the distinction explicit.

【Visual specification】
- All labels in English.
- Figure width 180 mm; height 155 mm.
- Maintain one color per flow category across all panels.
- Keep Sankey labels horizontal where possible.
- Avoid excessive gradients and shadow effects.
- Use vector paths and embedded fonts.
- Add compact notes for functional unit, system boundary, and balance tolerance.

【Code requirements】
- Return a complete executable script.
- Implement balance validation, unit conversion, uncertainty propagation, Sankey construction, efficiency analysis, scenario comparison, and export.
- Output a balance-audit table for every node.
- Raise a clear error when mixed units cannot be converted.
- Save all panel-ready data.
- Export SVG, PDF, 600-dpi TIFF, and PNG.
- Generate a journal-style English legend specifying system boundary, functional unit, conservation tolerance, uncertainty model, and scenario definitions.
```

---

## 17｜High-dimensional omics complex heatmap figure

**推荐组合：** PyComplexHeatmap、Scanpy、Seaborn、Matplotlib

```markdown
Act as a high-dimensional omics analyst and expert scientific-figure designer. Create a six-panel English-language figure centered on a complex, information-dense but readable heatmap for molecular subtyping.

【Input】
- Expression matrix: [expression.csv], rows=features, columns=samples
- Sample annotations: [sample_metadata.csv]
- Feature annotations: [feature_metadata.csv]
- Differential-analysis results: [differential_results.csv]
- Consensus-clustering results: [consensus.npz]
- Optional clinical outcomes: [clinical.csv]

【Statistical requirements】
- Use raw counts only for count-aware differential models; do not perform inference on visual z-scores.
- Define filtering criteria before clustering.
- Standardize rows only for visualization and explicitly label “Row z-score”.
- Detect and report batch effects.
- Consensus clustering must include resampling and stability assessment.
- Avoid choosing the number of clusters solely because one heatmap looks attractive.
- Use FDR correction for differential features.
- Clinical associations must be patient-level.

【Panels】
A. Sample-quality overview
- Show library size, detected features, missingness, and batch composition.
- Use compact dot/range plots.
- Flag excluded samples with explicit reasons.
- Do not remove outliers solely from PCA distance without a documented criterion.

B. PCA/UMAP sample embedding
- Color by molecular subtype.
- Shape by batch or cohort.
- Add confidence ellipses only when justified.
- Label a limited set of predefined samples.
- Report variance explained for PCA axes.

C. Main complex heatmap
- Rows: selected molecular features grouped by pathway/module.
- Columns: samples ordered by consensus subtype.
- Top annotation tracks: subtype, cohort, batch, treatment, response, survival status.
- Side annotation tracks: pathway, chromosome, evidence class, differential direction.
- Add column splits and row-module gaps.
- Use a diverging color scale centered at zero.
- Missing values must be shown separately.
- Include row names only for a curated feature subset.

D. Consensus-clustering stability
- Show consensus matrix or sample co-clustering matrix.
- Add silhouette score or cluster-consensus distributions.
- Use the same subtype order and colors as panel C.
- State the selected cluster number and the objective stability criteria.

E. Differential-effect forest or volcano
- Display subtype-defining effects with confidence intervals.
- If using a volcano plot, label only predefined and threshold-qualified features.
- Show effect-size and FDR thresholds.
- Do not equate statistical significance with biological importance.

F. Clinical association
- Show subtype-specific outcome distribution or survival analysis.
- For survival, include confidence bands and a number-at-risk table.
- For continuous outcome, show individual patients and adjusted model estimates.
- Report sample size, effect size, confidence interval, and adjusted P value.

【Design】
- All text in English.
- Figure size 180 mm × 165–175 mm.
- Heatmap cells may be rasterized, but annotations and text must remain vector.
- Use a colorblind-safe subtype palette.
- Ensure final annotation text remains readable at publication size.
- Avoid dendrograms thicker than the heatmap’s data structure.
- Use thin separators and minimal borders.

【Code】
- Return a complete script using PyComplexHeatmap, Pandas, NumPy, Scikit-learn, Statsmodels or appropriate differential-analysis outputs, and Matplotlib.
- Validate matrix orientation, duplicate identifiers, sample alignment, missing annotations, and constant features.
- Save filtered feature list, clustering assignments, stability metrics, differential results, and plotted matrix.
- Export SVG, PDF, 600-dpi TIFF, and PNG.
- Generate an English legend defining normalization, row scaling, clustering distance/linkage, resampling, subtype selection, and statistical tests.
```

---

## 18｜Hypergraph-based molecular interaction figure

**推荐组合：** HyperNetX、NetworkX、pyCirclize、Matplotlib

```markdown
Act as a systems-biology, hypergraph-analysis, and network-visualization expert. Produce a six-panel English-language figure showing higher-order molecular interactions that cannot be represented faithfully by ordinary pairwise graphs.

【Input】
- Node metadata: [nodes.csv]
- Hyperedge membership: [hyperedges.csv]
  hyperedge_id, node_id, condition, weight, evidence_type
- Pairwise interactions: [pairwise_edges.csv]
- Perturbation response: [perturbation.csv]
- Pathway annotations: [pathways.csv]

【Scientific requirements】
- Preserve higher-order interactions as hyperedges; do not automatically project everything into pairwise edges.
- If a pairwise projection is used, state the projection rule and information loss.
- Validate duplicate membership, singleton hyperedges, node identity, and condition labels.
- Hyperedge enrichment and differential participation must use a permutation/null model respecting node degree or abundance where possible.
- Correct multiple tests using FDR.
- Separate experimentally validated interactions from inferred interactions.

【Panels】
A. Hypergraph overview
- Use HyperNetX or a custom incidence-based layout.
- Nodes are colored by molecular class and sized by prevalence or activity.
- Hyperedges are shown as enclosing regions, convex hulls, or incidence structures.
- Use edge opacity to distinguish evidence strength.
- Label only major complexes or pathways.

B. Incidence matrix
- Rows represent nodes and columns represent hyperedges.
- Reorder using biclustering or hierarchical clustering.
- Add annotation tracks for node class, pathway, condition, and evidence.
- Use binary presence or signed/weighted membership with an explicit legend.

C. Hyperedge-size and participation distributions
- Show hyperedge cardinality, node participation count, and weighted participation.
- Use CCDF or violin/raincloud plots as appropriate.
- Compare observed distributions with degree-preserving null models.
- Include empirical P values and effect sizes.

D. Condition-specific differential hyperedges
- Plot differential hyperedge activity as a forest plot.
- Show estimate, 95% interval, and FDR.
- Group hyperedges by pathway.
- Use a zero reference line.
- Avoid interpreting a larger complex as inherently more important.

E. Pairwise projection comparison
- Compare hypergraph centrality with conventional graph centrality.
- Plot paired values and identify nodes whose rankings change substantially.
- Report rank correlation and uncertainty.
- Include a small schematic explaining how higher-order information is lost during projection.

F. Perturbation robustness
- Simulate or analyze removal/inhibition of nodes or hyperedges.
- Plot retained functional connectivity or modeled response against perturbation fraction.
- Compare random node removal, targeted node removal, and targeted hyperedge disruption.
- Use repeated simulations and 95% confidence bands.
- Mark critical thresholds and quantify uncertainty.

【Visual specification】
- All figure text in English.
- 180 mm × 160 mm.
- Use consistent molecular-class colors.
- Hyperedge regions should be transparent enough to preserve node visibility.
- Limit the displayed network to interpretable high-confidence structures while keeping analysis on the full dataset.
- Provide separate legends for node class, hyperedge evidence, and statistical significance.

【Code】
- Return a complete executable script using HyperNetX, NetworkX, NumPy, Pandas, SciPy, Statsmodels, and Matplotlib.
- Implement null-model generation, differential analysis, projection, centrality comparison, perturbation simulation, and export.
- Fix random seeds and save layout coordinates.
- Save node metrics, hyperedge metrics, null distributions, and perturbation results.
- Export SVG, PDF, TIFF, and PNG.
- Produce an English legend explaining hyperedge definition, null model, projection rule, evidence classes, and perturbation design.
```

---

## 19｜Source-resolved electrophysiology and connectivity figure

**推荐组合：** MNE-Python、Nilearn、NetworkX、Matplotlib

```markdown
Act as a senior MEG/EEG source-imaging, time–frequency, and brain-connectivity scientist. Create a six-panel English-language figure suitable for Nature Neuroscience or a leading neurophysiology journal.

【Input】
- Preprocessed epochs: [epochs-epo.fif]
- Forward model: [forward-fwd.fif]
- Noise covariance: [noise-cov.fif]
- Source space and anatomy: [subjects_dir]
- Subject metadata: [participants.csv]
- Conditions: [condition_A, condition_B]
- Behavioral measure: [behavior_score]

【Methodological constraints】
- Subjects are the independent units.
- Use a predefined source-reconstruction method such as dSPM, sLORETA, or beamforming and state all regularization parameters.
- Avoid circular ROI selection; ROIs must be anatomical, independently defined, or cross-validated.
- Correct source-space and time–frequency multiple comparisons.
- Connectivity metrics should reduce zero-lag/volume-conduction bias where appropriate.
- Report both effect sizes and uncertainty.
- Do not infer directional causality from undirected connectivity.

【Panels】
A. Sensor-level evoked response
- Plot condition grand averages with subject-level 95% confidence bands.
- Show a predefined sensor ROI.
- Add a significance strip from cluster-based permutation testing.
- Mark stimulus onset, baseline, and analysis windows.

B. Time–frequency response
- Plot induced power change for the predefined sensor/source ROI.
- Use a diverging colormap centered at zero.
- Overlay corrected significant clusters.
- Label canonical frequency bands only as guides.
- State baseline normalization and units.

C. Source activation maps
- Show left/right lateral and medial cortical views at the predefined time window.
- Use the same symmetric color scale for both hemispheres.
- Include method, time window, and threshold in the subtitle.
- Use restrained lighting and a neutral cortex.

D. ROI source time courses
- Plot selected anatomical ROI time courses for both conditions.
- Show posterior/bootstrapped confidence bands.
- Use consistent ROI colors.
- Add effect-size estimates for predefined windows.
- Avoid selecting windows from the same plotted peak without correction.

E. Source-space connectivity
- Display a sparse network among anatomical ROIs.
- Node color indicates network membership.
- Node size indicates differential strength or centrality.
- Edge width represents condition difference.
- Show only corrected significant edges or a predefined density.
- Include an inset connectivity matrix ordered by network.

F. Brain–behavior association
- Plot patient/subject-level source or connectivity metric against behavior.
- Show robust regression and 95% CI.
- Report effect estimate, confidence interval, sample size, and adjusted P value.
- Display influential observations and a sensitivity estimate without those observations, but do not automatically exclude them.

【Design】
- All visible text in English.
- 180 mm × approximately 160 mm.
- Use the same condition colors across panels A–F.
- Use perceptually uniform maps; never use jet.
- Keep brain renders high resolution and embed them in a vector layout.
- Use panel labels A–F and journal-scale typography.

【Code】
- Return a complete MNE-Python script.
- Validate channel names, montage, forward/epoch compatibility, source-space subject, covariance rank, and event counts.
- Implement subject-level source estimation and group statistics.
- Save source estimates, ROI time courses, connectivity matrices, statistical clusters, and plot-ready values.
- Support off-screen cortical rendering where possible.
- Export SVG/PDF with 600-dpi raster brain panels, TIFF, and PNG.
- Generate an English legend describing inverse solution, regularization, baseline, permutation design, connectivity metric, multiple-testing correction, and ROI definition.
```

---

## 20｜Machine-learning performance, calibration and uncertainty figure

**推荐组合：** Matplotlib、Seaborn、ArviZ-style posterior diagnostics、SciencePlots、tueplots

```markdown
Act as a machine-learning evaluation, uncertainty-quantification, and biomedical-AI visualization expert. Create a six-panel English-language figure that evaluates a predictive model rigorously without overstating performance.

【Input】
- Out-of-fold predictions: [oof_predictions.csv]
- External-validation predictions: [external_predictions.csv]
- Required columns:
  sample_id, y_true, y_probability, y_pred, cohort, subgroup
- Bootstrap metrics: [bootstrap_metrics.csv] or compute internally
- Feature attributions: [feature_attributions.csv]
- Optional embedding: [embedding.csv]
- Optional decision-cost configuration: [costs.yaml]

【Evaluation principles】
- Use only out-of-fold or genuinely external predictions for main performance panels.
- Do not plot training-set ROC as the primary result.
- Confidence intervals must be based on patient/sample-level bootstrap or an appropriate clustered bootstrap.
- If prevalence differs across cohorts, report PR curves and calibration, not ROC alone.
- Threshold selection must occur in the training/validation process and then be frozen for testing.
- Subgroup comparison must include sample size and uncertainty.
- Correct multiplicity for many subgroup comparisons.
- Feature attribution is model explanation, not causal evidence.

【Panels】
A. Cohort and prediction overview
- Show sample counts, outcome prevalence, missingness, and cohort composition.
- Use compact dot/bar summaries.
- Explicitly separate development, internal validation, and external validation.
- Include a small flow schematic if exclusions occurred.

B. ROC and precision–recall curves
- Plot internal and external validation curves.
- Show bootstrap confidence bands.
- Include chance references.
- Report ROC-AUC and average precision with 95% CI.
- Keep curves based on the same set of eligible samples per cohort.
- Avoid excessive interpolation artifacts.

C. Calibration
- Plot observed versus predicted risk using quantile bins or a smooth calibration model.
- Include the identity line.
- Show histogram/rug of predicted probabilities.
- Report calibration intercept, slope, Brier score, and confidence intervals.
- Avoid using only Hosmer–Lemeshow P values.

D. Clinical utility or cost-sensitive performance
- Plot decision-curve net benefit across a plausible threshold range, or expected cost under predefined cost ratios.
- Include treat-all and treat-none references.
- Shade thresholds outside the clinically meaningful range.
- Do not claim utility beyond the evaluated threshold interval.

E. Subgroup robustness
- Forest plot of subgroup AUC difference, sensitivity, calibration slope, or standardized performance gap.
- Show estimate, 95% CI, subgroup sample size, and event count.
- Use a prespecified subgroup order.
- Flag estimates with insufficient events.
- Do not interpret overlapping confidence intervals as a formal equality test.

F. Error structure and model explanation
- Left: low-dimensional embedding colored by correct/incorrect prediction or residual.
- Right: SHAP/attribution beeswarm for the top predefined features.
- Mark regions with concentrated errors.
- Use cross-validated or external predictions to define errors.
- State that attribution reflects model behavior rather than causal influence.
- If the embedding is fitted, fit it without outcome leakage.

【Visual design】
- All text in professional English.
- Figure dimensions 180 mm × 160 mm.
- Use consistent cohort colors and outcome symbols.
- Continuous risk maps must be perceptually uniform.
- Use confidence bands, intervals, and distributions rather than decorative bars.
- Ensure all metrics state whether they refer to internal or external validation.
- Minimum final font size 6.5–7 pt.

【Code requirements】
- Return a complete executable Python script using scikit-learn, Pandas, NumPy, SciPy, Statsmodels, Seaborn, and Matplotlib.
- Implement input validation, patient-level bootstrap, ROC/PR, calibration, decision analysis, subgroup testing, attribution plotting, and export.
- Verify that sample IDs do not overlap improperly between development and external cohorts.
- Detect probabilities outside [0,1], duplicated predictions, missing outcomes, and single-class bootstrap samples.
- Save metric tables, bootstrap distributions, calibration-bin data, subgroup results, and plotted attribution values.
- Export SVG, font-embedded PDF, 600-dpi TIFF, and PNG.
- Generate an English figure legend explaining dataset splits, bootstrap method, threshold selection, calibration procedure, subgroup analysis, and the non-causal interpretation of feature attributions.
```

---

# 使用建议

1. 将每组提示词中的 `[文件名]`、`[列名]`、`[变量名]` 和研究对象替换为真实项目配置。
2. 对代码模型明确要求“不得伪造真实结果”，仅允许在单独的、默认关闭的 demo 模式下生成模拟数据。
3. 将统计检验单位固定为患者、受试者、样本、站点或实验批次，避免伪重复。
4. 要求同时输出：
   - 完整 Python 脚本；
   - 统计结果 CSV；
   - 面板级整理数据；
   - SVG/PDF 矢量图；
   - 600 dpi TIFF；
   - 300 dpi PNG；
   - 正式图注；
   - 依赖版本和随机种子。
5. 投稿前应根据目标期刊的实际版芯宽度、字体和文件格式要求再次调整。

---

# 统一顶刊级质量检查清单

- [ ] 独立重复单位定义正确
- [ ] 未将细胞、体素、时间点或重复测量误当作独立样本
- [ ] 展示效应量与不确定性
- [ ] 执行适当的多重检验校正
- [ ] 训练、验证和测试严格分离
- [ ] 无数据泄漏
- [ ] 图中单位完整
- [ ] 色图感知均匀且色盲友好
- [ ] 不使用 rainbow/jet
- [ ] 不使用伪 3D 柱状图
- [ ] 面板颜色映射全图一致
- [ ] 最终字号满足印刷要求
- [ ] 矢量元素与栅格元素合理混合
- [ ] 复杂散点或热图适当栅格化
- [ ] SVG/PDF 字体嵌入
- [ ] TIFF 达到 600 dpi
- [ ] 图注说明统计方法、样本量和缩写
- [ ] 所有随机过程固定 seed
- [ ] 异常输入有明确报错
- [ ] 所有中间统计结果可追溯
