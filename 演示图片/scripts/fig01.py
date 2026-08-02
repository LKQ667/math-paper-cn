# -*- coding: utf-8 -*-
"""fig01 单细胞免疫微环境与治疗响应（3x2 六面板，全部中文标注，模拟 demo 数据）"""
import sys
from pathlib import Path

import numpy as np
from sklearn.manifold import TSNE

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

fc.apply_style()
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
rng = np.random.default_rng(11)

# ---------------------------------------------------------------- 数据模拟
CELL_TYPES = ["CD4 T", "CD8 T", "调节T", "自然杀伤", "B细胞", "单核细胞", "树突状", "中性粒"]
N_TYPE = len(CELL_TYPES)
COUNTS = [1480, 1250, 640, 830, 1200, 1160, 760, 894]          # 合计 8,214
N_CELL = sum(COUNTS)
N_PAT = 24                                                     # 患者 24
N_RESP = 12                                                    # 应答者 12

# 生成高维细胞嵌入（40 维，簇中心位于 2D 圆周）
angles = np.linspace(0, 2 * np.pi, N_TYPE, endpoint=False) + 0.5
centers2d = np.stack([5.6 * np.cos(angles), 5.6 * np.sin(angles)], axis=1)
X = np.zeros((N_CELL, 40))
cell_type = np.repeat(np.arange(N_TYPE), COUNTS)
for k in range(N_CELL):
    c = cell_type[k]
    X[k, :2] = centers2d[c] + rng.normal(0, 1.05, 2)
    X[k, 2:] = rng.normal(0, 0.55, 38)
emb = TSNE(n_components=2, perplexity=30, random_state=1, init="pca",
           max_iter=800).fit_transform(X)

# 患者 / 应答状态 分配
patient_id = np.repeat(rng.permutation(N_PAT)[: N_CELL], 1) if N_CELL == 0 else np.empty(N_CELL, int)
for k in range(N_CELL):
    patient_id[k] = rng.integers(0, N_PAT)
resp_pat = np.zeros(N_PAT, bool)
resp_pat[rng.choice(N_PAT, N_RESP, replace=False)] = True
is_resp = resp_pat[patient_id]

# C 面板：患者级细胞组成（治疗前后，Dirichlet 微环境模型）
from scipy.stats import dirichlet
alpha0 = np.array([2.2, 1.8, 1.1, 1.3, 1.9, 1.7, 1.1, 1.0])
shift = np.array([0.35, 0.55, -0.30, 0.10, -0.15, -0.10, 0.05, -0.05])
pre = dirichlet.rvs(alpha0, size=N_PAT, random_state=rng)
post = dirichlet.rvs(alpha0 * 1.6, size=N_PAT, random_state=rng)
for p in range(N_PAT):
    post[p] += shift * (1.2 if resp_pat[p] else -0.3)
    post[p] = np.clip(post[p], 0.004, None)
post /= post.sum(axis=1, keepdims=True)
pre_pct = pre * 100
post_pct = post * 100

# D 面板：标记基因气泡
GENE_MODS = [
    ("谱系", ["CD3D", "CD79A", "MS4A1", "NKG7"]),
    ("激活", ["CD69", "HLA-DRA", "IFNG"]),
    ("耗竭", ["PDCD1", "LAG3", "HAVCR2", "CTLA4"]),
    ("细胞毒", ["GZMB", "PRF1", "GZMA"]),
    ("增殖", ["MKI67", "TOP2A"]),
]
GENE_NAMES = [g for _, gs in GENE_MODS for g in gs]
target = {  # 基因 -> 高表达细胞类型下标
    "CD3D": [0, 1, 2], "CD79A": [4], "MS4A1": [4], "NKG7": [1, 3],
    "CD69": [0, 1, 3], "HLA-DRA": [0, 5, 6], "IFNG": [1, 3],
    "PDCD1": [0, 1], "LAG3": [1], "HAVCR2": [1, 5], "CTLA4": [0, 2],
    "GZMB": [1, 3], "PRF1": [1, 3], "GZMA": [1, 3], "MKI67": [0, 1], "TOP2A": [0, 1, 5],
}
frac_m = np.zeros((len(GENE_NAMES), N_TYPE))
zsc_m = np.zeros_like(frac_m)
for gi, g in enumerate(GENE_NAMES):
    for ci in range(N_TYPE):
        base = 0.72 if ci in target[g] else 0.10
        frac_m[gi, ci] = np.clip(base + rng.normal(0, 0.07), 0.01, 0.97)
        zsc_m[gi, ci] = np.clip((base - 0.3) * 2.6 + rng.normal(0, 0.25), -2.2, 2.2)

# E 面板：pseudobulk 火山图数据（CD8 T：应答 vs 非应答）
N_GENE = 8000
lfc = rng.normal(0, 0.95, N_GENE)
fdr = 10 ** -rng.uniform(0, 3.2, N_GENE)
n_up, n_dn = 260, 190
idx_up = rng.choice(N_GENE, n_up, replace=False)
idx_dn = rng.choice(np.setdiff1d(np.arange(N_GENE), idx_up), n_dn, replace=False)
lfc[idx_up] = rng.normal(1.7, 0.45, n_up)
lfc[idx_dn] = rng.normal(-1.6, 0.45, n_dn)
fdr[idx_up] = 10 ** -rng.uniform(1.6, 4.6, n_up)
fdr[idx_dn] = 10 ** -rng.uniform(1.6, 4.6, n_dn)
KEYGENES = ["GZMB", "PRF1", "CXCL13", "CD69", "PDCD1", "LAG3"]
key_idx = {}
for g in KEYGENES:
    i = rng.integers(0, N_GENE)
    key_idx[g] = i
    lfc[i] = {"GZMB": 2.4, "PRF1": 1.8, "CXCL13": 2.0, "CD69": 1.5,
              "PDCD1": -1.4, "LAG3": -1.1}[g]
    fdr[i] = {"GZMB": 1e-9, "PRF1": 1e-7, "CXCL13": 1e-8, "CD69": 1e-5,
              "PDCD1": 3e-5, "LAG3": 8e-4}[g]
ann = [(g, key_idx[g]) for g in KEYGENES]

# F 面板：细胞通讯弦图矩阵 + 通路热图
COM_TYPES = ["CD8 T", "CD4 T", "NK", "B细胞", "单核细胞", "树突状"]
com_mat = rng.poisson(14.0, (6, 6))
for i in range(6):
    com_mat[i, i] = 0
    com_mat[i, 5 - i] += 22
com_mat[0, 1] += 18
com_mat[3, 4] += 16
com_mat[1, 5] += 12
PATHWAYS = ["干扰素信号", "TNF/NF-κB", "细胞毒性", "T细胞耗竭", "缺氧应答",
            "增殖/周期", "补体级联", "代谢重编程"]
pw_base = [[1.2, -0.2], [0.5, 0.1], [1.1, -0.3], [-0.9, 1.2], [-0.6, 0.9],
           [0.3, 0.4], [-0.4, 0.8], [0.2, -0.1]]
pw_z = np.array(pw_base) + rng.normal(0, 0.12, (8, 2))

# ---------------------------------------------------------------- 绘图
fig, axs = fc.make_canvas(180, 160, 3, 2)

# ---------- A：t-SNE 嵌入
ax = axs[0, 0]
fc.add_panel_label(ax, "A")
cmap_ct = dict(zip(range(N_TYPE), fc.CB))
for k in range(N_TYPE):
    m = cell_type == k
    ax.scatter(emb[m, 0], emb[m, 1], s=1.4, c=fc.CB[k % len(fc.CB)], lw=0,
               alpha=0.55, rasterized=True, label=CELL_TYPES[k])
cent = np.array([emb[cell_type == k].mean(axis=0) for k in range(N_TYPE)])
leg = ax.legend(loc="upper left", fontsize=5.2, ncol=2, markerscale=2.2,
                handletextpad=0.3, columnspacing=0.7, bbox_to_anchor=(1.01, 1.0))
info_box = fc.Rectangle((ax.get_xlim()[0] + 0.02 * (ax.get_xlim()[1] - ax.get_xlim()[0]),
                         ax.get_ylim()[0] + 0.02 * (ax.get_ylim()[1] - ax.get_ylim()[0])),
                        np.abs(ax.get_xlim()[1] - ax.get_xlim()[0]) * 0.42,
                        np.abs(ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.11,
                        fc="white", ec="#999999", lw=0.7, zorder=5)
ax.add_patch(info_box)
info_txt = ax.text(ax.get_xlim()[0] + 0.045 * (ax.get_xlim()[1] - ax.get_xlim()[0]),
                   ax.get_ylim()[0] + 0.065 * (ax.get_ylim()[1] - ax.get_ylim()[0]),
                   "细胞 8,214 · 患者 24 · 样本 48", fontsize=6.2, zorder=6)
from adjustText import adjust_text
txts = [ax.text(cent[k, 0], cent[k, 1], CELL_TYPES[k], fontsize=6.5,
                fontweight="bold") for k in range(N_TYPE)]
adjust_text(txts, ax=ax, objects=list(leg.get_texts()) + [info_txt, info_box],
            arrowprops=dict(arrowstyle="-", color="#555555", lw=0.6),
            force_text=1.5, force_object=2.0, max_move=1.5)
ax.set_title("t-SNE 嵌入（示意）", fontsize=7.5)
ax.set_xlabel("t-SNE 1")
ax.set_ylabel("t-SNE 2")
xlim = ax.get_xlim()
ylim = ax.get_ylim()

# ---------- B：应答/非应答分面（同嵌入坐标）
ax = axs[0, 1]
fc.add_panel_label(ax, "B")
for i, (lab, sel, col) in enumerate(
        [("应答者", is_resp, fc.CB[1]), ("非应答者", ~is_resp, fc.CB[0])]):
    ia = ax.inset_axes([0.055 + 0.50 * i, 0.10, 0.435, 0.80])
    sub = emb[sel]
    ia.scatter(sub[:, 0], sub[:, 1], s=0.9, c="#C9C9C9", lw=0, alpha=0.5,
               rasterized=True)
    from scipy.stats import gaussian_kde
    rs = rng.choice(np.where(sel)[0], min(2500, sel.sum()), replace=False)
    xy = emb[rs]
    kd = gaussian_kde(xy.T, bw_method=0.18)
    xx = np.linspace(xlim[0], xlim[1], 90)
    yy = np.linspace(ylim[0], ylim[1], 90)
    XX, YY = np.meshgrid(xx, yy)
    ZZ = kd(np.vstack([XX.ravel(), YY.ravel()])).reshape(XX.shape)
    ia.contour(XX, YY, ZZ, levels=5, colors=[col], linewidths=0.7, alpha=0.9)
    ia.text(0.04, 0.93, lab, transform=ia.transAxes, fontsize=7.0,
            fontweight="bold", color=col)
    ia.set_xlim(xlim)
    ia.set_ylim(ylim)
    ia.tick_params(labelsize=5.5)
    if i == 0:
        ia.set_ylabel("t-SNE 2")
    ia.set_xlabel("t-SNE 1")
ax.set_title("治疗响应分组（同坐标）", fontsize=7.5)

# ---------- C：患者级组成变化（配对 + 均值 + bootstrap CI）
ax = axs[1, 0]
fc.add_panel_label(ax, "C")
jit = rng.uniform(-0.10, 0.10, N_PAT)
for p in range(N_PAT):
    ax.plot([np.arange(N_TYPE) - 0.16 + jit[p], np.arange(N_TYPE) + 0.16 + jit[p]],
            [pre_pct[p], post_pct[p]], color="#B0B0B0", lw=0.55, alpha=0.55,
            zorder=1)
for k in range(N_TYPE):
    lo, hi = fc.bootstrap_ci(rng, pre_pct[:, k])
    ax.errorbar(k - 0.16, pre_pct[:, k].mean(), yerr=[[pre_pct[:, k].mean() - lo],
                                                      [hi - pre_pct[:, k].mean()]],
                fmt="o", ms=4, color=fc.CB[0], elinewidth=0.8, capsize=2, zorder=3)
    lo, hi = fc.bootstrap_ci(rng, post_pct[:, k])
    ax.errorbar(k + 0.16, post_pct[:, k].mean(), yerr=[[post_pct[:, k].mean() - lo],
                                                       [hi - post_pct[:, k].mean()]],
                fmt="^", ms=4, color=fc.CB[1], elinewidth=0.8, capsize=2, zorder=3)
ax.set_xticks(range(N_TYPE))
ax.set_xticklabels(CELL_TYPES, fontsize=6.0, rotation=30, ha="right")
ax.set_ylabel("患者级细胞比例 (%)")
ax.set_ylim(0, max(pre_pct.max(), post_pct.max()) * 1.12)
ax.plot([], [], color="#B0B0B0", lw=0.8, label="患者配对线（n=24）")
ax.plot([], [], "o", color=fc.CB[0], ms=4, label="治疗前均值 ± 95% CI")
ax.plot([], [], "^", color=fc.CB[1], ms=4, label="治疗后均值 ± 95% CI")
ax.legend(fontsize=5.8, loc="upper left", frameon=False)
ax.set_title("治疗前后细胞组成变化", fontsize=7.5)

# ---------- D：标记基因气泡图
ax = axs[1, 1]
fc.add_panel_label(ax, "D")
sc = ax.scatter(np.tile(np.arange(N_TYPE), len(GENE_NAMES)),
                np.repeat(np.arange(len(GENE_NAMES)), N_TYPE),
                s=(frac_m.ravel() * 240 + 6), c=zsc_m.ravel(), cmap="RdBu_r",
                vmin=-2.2, vmax=2.2, lw=0.4, edgecolor="white", zorder=3)
y0 = 0
mod_col = [fc.CB[0], fc.CB[1], fc.CB[4], fc.CB[3], fc.CB[2]]
for mi, (mname, _) in enumerate(GENE_MODS):
    y1 = y0 + len(GENE_MODS[mi][1])
    ax.axhline(y1 - 0.5, color="#9AA0A6", lw=0.7, ls="--", zorder=2)
    ax.text(N_TYPE + 0.55, (y0 + y1 - 1) / 2, mname, fontsize=6.0, color="#222222",
            va="center", ha="left")
    ax.text(-1.35, (y0 + y1 - 1) / 2, mname, fontsize=6.0,
            color=mod_col[mi], va="center", ha="right", rotation=90)
    y0 = y1
ax.set_yticks(range(len(GENE_NAMES)))
ax.set_yticklabels(GENE_NAMES, fontsize=6.0)
ax.set_xticks(range(N_TYPE))
ax.set_xticklabels(CELL_TYPES, fontsize=6.0, rotation=30, ha="right")
ax.set_ylim(-0.6, len(GENE_NAMES) - 0.4)
ax.set_xlim(-1.7, N_TYPE + 1.5)
ax.set_xticks(list(range(N_TYPE)) + [N_TYPE + 0.55])
ax.set_xticklabels(CELL_TYPES + [""], fontsize=6.0, rotation=30, ha="right")
fc.colorbar(fig, sc, ax=ax, label="标准化平均表达 (z)", size=0.02, pad=0.01)
for lab, s in [("20%", 0.2 * 240 + 6), ("50%", 0.5 * 240 + 6), ("80%", 0.8 * 240 + 6)]:
    ax.scatter([], [], s=s, c="#9AA0A6", lw=0.5, edgecolor="white")
from matplotlib.lines import Line2D
h = [Line2D([0], [0], marker="o", ls="", ms=4.2, mfc="#9AA0A6", mec="white",
            label="20%"),
     Line2D([0], [0], marker="o", ls="", ms=7, mfc="#9AA0A6", mec="white",
            label="50%"),
     Line2D([0], [0], marker="o", ls="", ms=9, mfc="#9AA0A6", mec="white",
            label="80%")]
leg = ax.legend(handles=h, title="表达细胞比例", loc="upper center", fontsize=5.5,
                title_fontsize=5.8, labelspacing=0.5, bbox_to_anchor=(0.5, 1.65))
ax.set_title("标记基因模块气泡图", fontsize=7.5, pad=16)

# ---------- E：pseudobulk 火山图
ax = axs[2, 0]
fc.add_panel_label(ax, "E")
fc.volcano_plot(ax, lfc, fdr, fdr_thr=0.05, fc_thr=1.0, annotate=ann,
                up_color=fc.CB[3], dn_color=fc.CB[4])
ax.set_title("pseudobulk 差异表达（CD8 T，应答 vs 非应答）", fontsize=7.5)
ax.text(0.03, 0.97, "患者级 pseudobulk · n=24 患者 · FDR<0.05",
        transform=ax.transAxes, fontsize=6.0, va="top")

# ---------- F：细胞通讯弦图 + 通路活性热图
ax = axs[2, 1]
fc.add_panel_label(ax, "F")
ax.text(0.5, 0.985, "配体–受体互作（置换 P<0.05）   |   应答组通路活性",
        ha="center", fontsize=6.2)
ca = ax.inset_axes([0.015, 0.06, 0.44, 0.90])
fc.chord_diagram(ca, com_mat, COM_TYPES, fc.CB, threshold=8.0, alpha=0.4)
ha = ax.inset_axes([0.50, 0.06, 0.49, 0.90])
fc.heatmap_block(ha, pw_z, row_labels=PATHWAYS,
                 col_labels=["应答者", "非应答者"],
                 col_anns=[(["应答者", "非应答者"],
                            {"应答者": fc.CB[1], "非应答者": fc.CB[0]})],
                 cmap="RdBu_r", vmin=-1.6, vmax=1.6, cbar=True,
                 cbar_label="通路活性 (z)", tick_fs=5.8)
ax.set_axis_off()

# ---------------------------------------------------------------- 导出
fc.save_fig(fig, OUT / "fig01_单细胞免疫微环境")
print("fig01 完成")
