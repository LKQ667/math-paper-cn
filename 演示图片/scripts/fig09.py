# -*- coding: utf-8 -*-
"""图 9 多组学证据交集与功能机制：六面板顶刊级科研图（简体中文标注）。"""
import sys
from pathlib import Path
sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc
fc.apply_style()

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.colors import to_rgb
from scipy import stats
from statsmodels.api import RLM
from statsmodels.formula.api import rlm as rlm_f
from adjustText import adjust_text
import pandas as pd

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
fig, axs = fc.make_canvas(180, 160, 3, 2)

CB = fc.CB
ORANGE, BLUE = CB[0], CB[3]
GREEN, YELLOW = CB[2], CB[6]
rng = np.random.default_rng(20250909)

OMICS = ["转录组", "蛋白组", "表观组", "代谢组"]
OMICS_EN = {"转录组": "RNA", "蛋白组": "PROT", "表观组": "EPI", "代谢组": "MET"}
DETECT = {"转录组": 14520, "蛋白组": 5312, "表观组": 812, "代谢组": 1006}
N_SIG = {"转录组": 1520, "蛋白组": 648, "表观组": 231, "代谢组": 284}

# ---------------------------------------------------------------- A 显著发现
ax = axs[0, 0]
fc.add_panel_label(ax, "A")
for i, om in enumerate(OMICS):
    n_up = int(N_SIG[om] * rng.uniform(0.44, 0.56))
    n_dn = N_SIG[om] - n_up
    y = len(OMICS) - 1 - i
    ax.hlines(y, 0, n_up, color=ORANGE, lw=2.2)
    ax.hlines(y, 0, n_dn, color=BLUE, lw=2.2)
    ax.scatter([n_up], [y], s=34, color=ORANGE, zorder=3,
               edgecolor="white", lw=0.5)
    ax.scatter([-n_dn], [y], s=34, color=BLUE, zorder=3,
               edgecolor="white", lw=0.5)
    frac = N_SIG[om] / DETECT[om] * 100
    ax.text(n_up * 1.50, y + 0.28, f"上调 {n_up}", fontsize=4.0,
            color="#8a6d1a", va="center", ha="left")
    ax.text(-n_dn * 1.50, y + 0.28, f"下调 {n_dn}", fontsize=4.0,
            color="#1c4e7c", va="center", ha="right")
    ax.text(n_up * 1.50, y - 0.32, f"检测 {DETECT[om]} / 显著 {frac:.1f}%",
            fontsize=4.0, color="#666666", va="center", ha="left")
ax.axvline(0, color="#555555", lw=0.8)
ax.set_yticks(np.arange(4)[::-1])
ax.set_yticklabels(OMICS, fontsize=7)
ax.set_xlabel("显著差异特征数", fontsize=7.5)
ax.set_xlim(-max(N_SIG.values()) * 1.55, max(N_SIG.values()) * 1.55)
ax.spines["top"].set_visible(False)
ax.spines["right"].set_visible(False)
ax.tick_params(axis="x", labelsize=6)
ax.text(0.02, 0.94, "橙色=显著上调 · 蓝色=显著下调 (FDR<0.05)",
        transform=ax.transAxes, fontsize=6, color="#444444")

# ---------------------------------------------------------------- B UpSet
fc.upset_plot(
    fig, [0.02, 0.08, 0.48, 0.85],
    set_sizes=[("转录组", 1520), ("蛋白组", 648), ("表观组", 231),
               ("代谢组", 284)],
    intersections=[
        (("转录组", "蛋白组"), 138, CB[0]),
        (("转录组", "代谢组"), 97, CB[5]),
        (("转录组", "表观组"), 76, CB[1]),
        (("转录组", "蛋白组", "代谢组"), 64, CB[2]),
        (("蛋白组", "代谢组"), 41, CB[6]),
        (("转录组", "表观组", "蛋白组"), 28, CB[4]),
        (("表观组", "代谢组"), 19, CB[7]),
    ],
    xlabel="交集",
)
fig.text(0.02, 0.985, "B", fontsize=11, fontweight="bold")

# ---------------------------------------------------------------- C 效应一致性
ax = axs[0, 1]
fc.add_panel_label(ax, "C", x=-0.24)
n_c = 420
rna = rng.normal(0, 1.1, n_c)
prot = 0.68 * rna + rng.normal(0, 1.05, n_c)
prot = np.clip(prot, -3.2, 3.2)
rna = np.clip(rna, -3.2, 3.2)
ax.axhline(0, color="#999999", lw=0.8, ls="--", zorder=1)
ax.axvline(0, color="#999999", lw=0.8, ls="--", zorder=1)
ax.scatter(rna, prot, s=7, c="#B9C4D2", lw=0, alpha=0.8, zorder=2,
           rasterized=True)
df = pd.DataFrame({"x": rna, "y": prot})
fit = rlm_f("y ~ x", df).fit()
xs = np.linspace(rna.min(), rna.max(), 50)
ax.plot(xs, fit.params["Intercept"] + fit.params["x"] * xs, color=CB[2],
        lw=1.6, zorder=4, label="稳健回归")
rho, pval = stats.spearmanr(rna, prot)
se = 1 / np.sqrt(n_c - 3)
z = np.arctanh(rho)
ci = np.tanh([z - 1.96 * se, z + 1.96 * se])
up = (rna > 0) & (prot > 0)
dn = (rna < 0) & (prot < 0)
cf = ~up & ~dn
ax.scatter(rna[up], prot[up], s=7, c=ORANGE, lw=0, alpha=0.55, zorder=3,
           rasterized=True)
ax.scatter(rna[dn], prot[dn], s=7, c=BLUE, lw=0, alpha=0.55, zorder=3,
           rasterized=True)
ax.scatter(rna[cf], prot[cf], s=7, c="#8A8A8A", lw=0, alpha=0.45, zorder=3,
           rasterized=True)
ax.text(0.96, 0.90, "同向升高", transform=ax.transAxes, ha="right",
        fontsize=6.5, color="#8a6d1a")
ax.text(0.04, 0.10, "同向降低", transform=ax.transAxes, ha="left",
        fontsize=6.5, color="#1c4e7c")
ax.text(0.96, 0.20, "方向冲突", transform=ax.transAxes, ha="right",
        fontsize=6.5, color="#666666")
ax.text(0.04, 0.94, f"n = {n_c}", transform=ax.transAxes, fontsize=6.5)
ax.text(0.04, 0.88, f"Spearman ρ = {rho:.2f}", transform=ax.transAxes,
        fontsize=6.5)
ax.text(0.04, 0.82, f"95% CI [{ci[0]:.2f}, {ci[1]:.2f}]",
        transform=ax.transAxes, fontsize=6.5)
ax.text(0.04, 0.76, "同向 {:.1f}% · 冲突 {:.1f}%".format(
    (up.sum() + dn.sum()) / n_c * 100, cf.sum() / n_c * 100),
        transform=ax.transAxes, fontsize=6.5)
ax.set_xlabel("转录组 log2 效应", fontsize=7.5)
ax.set_ylabel("蛋白组 log2 效应", fontsize=7.5)
ax.legend(loc="lower right", fontsize=6, frameon=False)
ax.tick_params(labelsize=6)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)

# ---------------------------------------------------------------- D 多组学效应热图
ax = axs[1, 0]
fc.add_panel_label(ax, "D", x=-0.18)
genes = ["TP53", "MYC", "EGFR", "BRCA1", "CDK2", "STAT3", "GAPDH", "AKT1",
         "VEGFA", "MDM2", "KRAS", "CCND1", "PTEN", "HIF1A", "JAK2"]
comps = ["RNA_组A", "RNA_组B", "PROT_组A", "PROT_组B",
         "MET_组A", "MET_组B", "MET_组C"]
rng_d = np.random.default_rng(20250910)
Z = rng_d.normal(0, 1.2, (len(genes), len(comps)))
for g in range(len(genes)):
    base = rng_d.normal(0, 0.9)
    for c in range(len(comps)):
        Z[g, c] += base * 0.9 + rng_d.normal(0, 0.25)
Z[4, 3] = np.nan
Z[9, 0] = np.nan
Z[12, 5] = np.nan
om_cmap = {om: to_rgb(CB[i % 10]) for i, om in enumerate(["RNA", "PROT", "MET"])}
col_vals = [("RNA" if c.startswith("RNA") else "PROT" if c.startswith("PROT")
             else "MET") for c in comps]
fc.heatmap_block(
    ax, Z,
    col_anns=[(col_vals, om_cmap)],
    col_labels=comps, row_labels=genes,
    cmap="RdBu_r", vmin=-2.2, vmax=2.2,
    cbar=True, cbar_label="z 分数",
    title="", tick_fs=4.8, col_rot=90,
)
ax.set_title("行 z 分数（灰色=未检出）", fontsize=7, pad=2)

# ---------------------------------------------------------------- E 通路富集气泡
ax = axs[1, 1]
fc.add_panel_label(ax, "E", x=-0.24)
paths = [("代谢", ["脂肪酸氧化", "糖酵解/糖异生", "三羧酸循环", "氨基酸代谢",
                  "磷脂代谢"]),
         ("表观遗传", ["组蛋白修饰", "DNA 甲基化", "染色质重塑"]),
         ("信号传导", ["PI3K-Akt 信号", "MAPK 信号", "Wnt 信号"]),
         ("转录调控", ["p53 通路", "MYC 靶基因", "细胞周期检查点"])]
group_bounds = []
ypos = []
names = []
n_hit = []
gr = []
nlog = []
y = 0
for gi, (gname, plist) in enumerate(paths):
    for k, p in enumerate(plist):
        names.append(p)
        ypos.append(y)
        y += 1
    group_bounds.append((y - 0.5, gname))
for i in range(len(names)):
    n_hit.append(int(rng.integers(8, 66)))
    gr.append(float(rng.uniform(0.06, 0.42)))
    nlog.append(float(rng.uniform(1.4, 9.8)))
ypos = np.array(ypos)[::-1]
names = np.array(names)[::-1]
n_hit = np.array(n_hit)[::-1]
gr = np.array(gr)[::-1]
nlog = np.array(nlog)[::-1]
bounds = []
for b, gname in group_bounds:
    top = y - 0.5 - b
    lo = y - 0.5 - b
    bounds.append((lo, top, gname))
mapped = list(zip(ypos, names, n_hit, gr, nlog))
for yy, nm, nh, gg, nl in mapped:
    ax.scatter(gg, yy, s=nh * 1.5, c=nl, cmap="YlOrRd", vmin=1, vmax=10,
               edgecolor="#333333", lw=0.4, zorder=3)
    ax.text(gg + 0.012, yy, str(int(nh)), fontsize=4.8, va="center",
            color="#444444", zorder=4)
for lo, top, gname in bounds:
    ax.axhline(lo - 0.5, color="#CCCCCC", lw=0.7, ls=":")
    mid = (lo + top) / 2
    ax.text(-0.055, mid, gname, rotation=90, va="center", ha="center",
            fontsize=6, color="#555555")
ax.set_yticks(ypos)
ax.set_yticklabels(names, fontsize=6.5)
ax.set_xlabel("GeneRatio（命中/通路基因数）", fontsize=7)
ax.set_xlim(0, 0.5)
cbar = fc.colorbar(fig, ax.collections[0], ax=ax, label="-log10(FDR)",
                   size=0.025, pad=0.03)
cbar.ax.set_ylim(1, 10)
ax.tick_params(labelsize=6)
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)

# ---------------------------------------------------------------- F 证据整合网络
ax = axs[2, 0]
fc.add_panel_label(ax, "F", x=-0.18)
n_genes = 16
n_path = 7
rng_f = np.random.default_rng(20250912)
directions = rng_f.choice([-1, 1], n_genes, p=[0.42, 0.58])
support = rng_f.integers(1, 5, n_genes)
gx = np.linspace(-0.42, 0.42, n_genes)
gx = gx + rng_f.normal(0, 0.012, n_genes)
gy = np.full(n_genes, -0.30) + rng_f.normal(0, 0.015, n_genes)
px = np.linspace(-0.55, 0.55, n_path)
px = px + rng_f.normal(0, 0.008, n_path)
py = np.full(n_path, 0.34) + rng_f.normal(0, 0.015, n_path)
gene_names = ["TP53", "MYC", "EGFR", "BRCA1", "CDK2", "STAT3", "AKT1",
              "VEGFA", "MDM2", "KRAS", "CCND1", "PTEN", "HIF1A", "JAK2",
              "GAPDH", "CDH1"]
path_names = ["p53 通路", "细胞周期", "PI3K-Akt", "代谢重编程",
              "染色质重塑", "MAPK 信号", "血管生成"]
adj = np.zeros((n_genes, n_path), dtype=int)
for g in range(n_genes):
    k = int(rng_f.integers(1, 4))
    picks = rng_f.choice(n_path, k, replace=False)
    for p in picks:
        if rng_f.random() < 0.82:
            adj[g, p] = 1
for g in range(n_genes):
    for p in range(n_path):
        if adj[g, p] == 0 and rng_f.random() < 0.035:
            adj[g, p] = 1
for g in [0, 2, 5, 10]:
    for p in [0, 1, 3]:
        adj[g, p] = 1
edges = [(g, p) for g in range(n_genes) for p in range(n_path) if adj[g, p]]
edge_cols, edge_w = [], []
for g, p in edges:
    edge_cols.append("#B9C4D2")
    edge_w.append(0.7)
for (g, p), c, w in zip(edges, edge_cols, edge_w):
    ax.plot([gx[g], px[p]], [gy[g], py[p]], color=c, lw=w, alpha=0.75,
            zorder=1)
for g in range(n_genes):
    col = ORANGE if directions[g] > 0 else BLUE
    ax.scatter([gx[g]], [gy[g]], s=28 + support[g] * 11, color=col, zorder=3,
               edgecolor="white", lw=0.5, alpha=0.92)
for p in range(n_path):
    ax.scatter([px[p]], [py[p]], s=150, color=GREEN, zorder=3,
               edgecolor="white", lw=0.6, alpha=0.9)
texts = []
for g in range(n_genes):
    t = ax.text(gx[g], gy[g] - 0.095, gene_names[g], fontsize=5.0,
                ha="center", va="center", color="#333333")
    texts.append(t)
for p in range(n_path):
    ax.text(px[p], py[p], path_names[p], fontsize=4.8, ha="center",
            va="center", color="#FFFFFF", zorder=4, fontweight="bold")
try:
    adjust_text(texts, ax=ax, only_move={"text": "xy", "static": "xy"},
                expand=(1.3, 1.8), avoid_self=False, force=1.3,
                arrowprops=dict(arrowstyle="-", lw=0.4, color="#AAAAAA"))
except Exception:
    pass
ax.set_xlim(-0.72, 0.72)
ax.set_ylim(-0.62, 0.66)
ax.set_xticks([])
ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)
legend_elements = [
    mpatches.Patch(facecolor=ORANGE, edgecolor="white", label="特征上调"),
    mpatches.Patch(facecolor=BLUE, edgecolor="white", label="特征下调"),
    mpatches.Patch(facecolor=GREEN, edgecolor="white", label="通路"),
    mpatches.Patch(facecolor="#B9C4D2", edgecolor="none", label="高置信关联"),
]
leg = ax.legend(handles=legend_elements, loc="upper left", fontsize=5.5,
                frameon=False, bbox_to_anchor=(0.0, -0.15))
ax.text(0.72, -0.62, "节点大小∝跨组学支持数", fontsize=6, ha="right",
        va="bottom", color="#555555")

# ---------------------------------------------------------------- 空面板
ax = axs[2, 1]
ax.set_xticks([])
ax.set_yticks([])
ax.text(0.5, 0.5, "（本页留空 · 详见补充材料）", ha="center", va="center",
        fontsize=7, color="#888888")
for sp in ax.spines.values():
    sp.set_visible(False)

out = OUT / "fig09_多组学交集整合"
saved = fc.save_fig(fig, out, dpi=300)
print("SAVED:", [str(s) for s in saved])
