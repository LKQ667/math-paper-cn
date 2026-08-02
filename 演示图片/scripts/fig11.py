# -*- coding: utf-8 -*-
"""Fig. 11 - Spatial transcriptomics tissue architecture (six-panel, Nature style)."""
import sys
from pathlib import Path
sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc
fc.apply_style()

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.lines import Line2D
from scipy.stats import norm, pearsonr, spearmanr
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests

rng = np.random.default_rng(20251111)

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
fig, axs = fc.make_canvas(180, 160, 3, 2)

W, H = 800.0, 600.0
CTYPES = ["T cell", "B cell", "Macrophage", "Epithelial", "Fibroblast",
          "Endothelial"]

# ============================================================ A: Spatial cell map
ax = axs[0, 0]
fc.add_panel_label(ax, "A")
ny, nx = 420, 560
yy, xx = np.indices((ny, nx))
px = xx / nx * W
py = yy / ny * H
tissue = ((px - 400) / 355) ** 2 + ((py - 300) / 245) ** 2 <= 1.0
tissue |= ((px - 580) / 190) ** 2 + ((py - 205) / 150) ** 2 <= 1.0
g = np.zeros((ny, nx))
for (cx, cy, s, a) in [(400, 300, 150, 0.55), (530, 220, 95, 0.35),
                       (300, 420, 85, 0.30), (430, 180, 65, 0.25),
                       (620, 120, 50, 0.20)]:
    g += a * np.exp(-(((px - cx) / s) ** 2 + ((py - cy) / s) ** 2))
g = g + rng.normal(0, 0.14, (ny, nx))
g = np.clip(g, 0.0, 1.0) * 0.62          # darken histology background
g[~tissue] = np.nan
im_a = ax.imshow(np.ma.masked_invalid(g), cmap="gray", extent=[0, W, 0, H],
                 origin="lower", vmin=0.0, vmax=0.65, aspect="equal",
                 interpolation="bilinear")
im_a.cmap.set_bad("white")

centers = [(300, 380), (430, 270), (350, 320), (510, 340), (240, 240),
           (560, 200)]
sigmas = [70, 70, 80, 80, 60, 60]
idx = np.argwhere(tissue)
n_sp = 1200
sel = idx[rng.integers(0, len(idx), n_sp)]
sx = sel[:, 1] / nx * W
sy = sel[:, 0] / ny * H
logits = np.empty((n_sp, 6))
for k, (cx, cy) in enumerate(centers):
    logits[:, k] = -((sx - cx) ** 2 + (sy - cy) ** 2) / (2 * sigmas[k] ** 2)
logits += rng.normal(0, 0.55, logits.shape)
logits -= logits.max(axis=1, keepdims=True)
probs = np.exp(logits)
probs /= probs.sum(axis=1, keepdims=True)
u = rng.uniform(size=(n_sp, 1))
ct = (np.cumsum(probs, axis=1) >= u).argmax(axis=1)
for k in range(6):
    m = ct == k
    ax.scatter(sx[m], sy[m], s=5.5, color=fc.CB[k], lw=0, alpha=0.85,
               rasterized=True, zorder=4)
handles = [Line2D([0], [0], marker="o", ls="", color=fc.CB[k], ms=4.5)
           for k in range(6)]
ax.legend(handles, CTYPES, loc="upper right", fontsize=5.8, ncol=1,
          handletextpad=0.3, labelspacing=0.35, borderaxespad=0.3)
ax.plot([60, 160], [55, 55], color="#111111", lw=1.5, zorder=5)
ax.plot([60, 60], [49, 61], color="#111111", lw=1.0, zorder=5)
ax.plot([160, 160], [49, 61], color="#111111", lw=1.0, zorder=5)
ax.text(110, 34, "100 μm", ha="center", va="top", fontsize=6.5, zorder=5)
ax.set_xlabel("x (μm)")
ax.set_ylabel("y (μm)")
ax.set_title("Spatial cell map")

# ==================================================== B: Spatial-domain map
ax = axs[0, 1]
fc.add_panel_label(ax, "B")
n_dom = 6
gy, gx = 300, 400
gxx, gyy = np.indices((gy, gx))
gpx = gxx / gx * W
gpy = gyy / gy * H
c_b = [(150, 140), (430, 470), (660, 170), (250, 430), (560, 400), (700, 440)]
s_b = [150, 170, 130, 140, 150, 110]
score_stack = np.zeros((n_dom, gy, gx))
for k, ((cx, cy), s) in enumerate(zip(c_b, s_b)):
    score_stack[k] = np.exp(-(((gpx - cx) / s) ** 2 + ((gpy - cy) / s) ** 2))
dom = score_stack.argmax(axis=0)
cmap_d = ListedColormap(fc.CB[:n_dom])
ax.imshow(dom, cmap=cmap_d, extent=[0, W, 0, H], origin="lower",
          aspect="equal", interpolation="nearest", vmin=-0.5,
          vmax=n_dom - 0.5)
Xg, Yg = np.meshgrid(gpx[0], gpy[:, 0])
for k in range(n_dom):
    ax.contour(Xg, Yg, (dom == k).astype(float), levels=[0.5],
               colors="#333333", linewidths=0.5)
ax.set_xlabel("x (μm)")
ax.set_ylabel("y (μm)")
ax.set_title("Spatial domain map")

axin = ax.inset_axes([0.56, 0.04, 0.41, 0.30])
axin.set_facecolor("white")
sizes = np.bincount(dom.ravel(), minlength=n_dom)
frac = sizes / sizes.sum() * 100
axin.barh(range(n_dom), frac, color=fc.CB[:n_dom], height=0.55)
axin.set_yticks(range(n_dom))
axin.set_yticklabels([f"D{k + 1}" for k in range(n_dom)], fontsize=4.2)
axin.set_xlabel("Area (%)", fontsize=6.5)
axin.set_title("Domain size", fontsize=6.5)
axin.tick_params(labelsize=5.5, pad=3)
axin.spines["top"].set_visible(False)
axin.spines["right"].set_visible(False)

# ==================================== C: Spatial-neighborhood enrichment
ax = axs[1, 0]
fc.add_panel_label(ax, "C")
M = rng.normal(0, 0.3, (6, 6))
M[0, 1] = M[1, 0] = 1.15
M[0, 2] = M[2, 0] = 0.90
M[1, 2] = M[2, 1] = 0.65
M[3, 4] = M[4, 3] = 0.95
M[3, 5] = M[5, 3] = 0.60
M[4, 5] = M[5, 4] = 0.50
M[0, 4] = M[4, 0] = 0.45
M[0, 5] = M[5, 0] = 0.35
M[0, 3] = M[3, 0] = -0.55
M[1, 3] = M[3, 1] = -0.40
M = M + rng.normal(0, 0.18, M.shape)
M = (M + M.T) / 2
diag = np.array([2.1, 1.7, 1.8, 2.0, 1.6, 1.5]) + rng.normal(0, 0.1, 6)
np.fill_diagonal(M, diag)
M = np.clip(M, -2.8, 2.8)
pvals = 2 * norm.sf(np.abs(M) / 0.55)          # permutation null, sd = 0.55
rej, _, _, _ = multipletests(pvals.ravel(), method="fdr_bh", alpha=0.05)
sig = rej.reshape(6, 6)
fc.matrix_heatmap(ax, M, cmap="RdBu_r", vmin=-2.8, vmax=2.8,
                  row_labels=CTYPES, col_labels=CTYPES, tick_fs=6.0,
                  rot=45, cbar=True, cbar_label="Neighborhood enrichment (z)")
for i in range(6):
    for j in range(6):
        if sig[i, j]:
            ax.scatter([j], [i], s=11, facecolors="none",
                       edgecolors="#222222", linewidths=0.55, marker="o",
                       zorder=4)
ax.text(0.5, -0.10, "Permutation n = 1,000, FDR < 0.05",
        transform=ax.transAxes, ha="center", va="top", fontsize=6.0,
        color="#555555")
ax.set_title("Spatial neighborhood enrichment")

# ============================================ D: Spatially variable programs
ax = axs[1, 1]
fc.add_panel_label(ax, "D")
progs = ["EMT", "Hypoxia", "Inflammation", "Proliferation", "OxPhos",
         "IFN response"]
n_dom_d, n_pat = 5, 3
pref = {0: [0, 1], 1: [3], 2: [1, 2], 3: [2], 4: [0, 4], 5: [1, 3]}
Z = np.zeros((6, n_dom_d * n_pat))
for r in range(6):
    for d in range(n_dom_d):
        mu = 1.5 if d in pref[r] else -0.5
        Z[r, d * n_pat:(d + 1) * n_pat] = mu + rng.normal(0, 0.4, n_pat)
Z = (Z - Z.mean(axis=1, keepdims=True)) / (Z.std(axis=1, keepdims=True) + 1e-9)
col_labels = [f"D{d + 1}-P{p + 1}" for d in range(n_dom_d)
              for p in range(n_pat)]
conds = ["Responder", "Non-responder", "Responder"]
batches = ["Batch A", "Batch B", "Batch B"]
pat_pal = {"P1": fc.CB[0], "P2": fc.CB[3], "P3": fc.CB[4]}
cond_pal = {"Responder": fc.PALETTE["green"], "Non-responder": fc.PALETTE["coral"]}
batch_pal = {"Batch A": fc.PALETTE["blue2"], "Batch B": fc.PALETTE["gray"]}
col_anns = [
    ([f"P{i % n_pat + 1}" for i in range(n_dom_d * n_pat)], pat_pal),
    ([conds[i % n_pat] for i in range(n_dom_d * n_pat)], cond_pal),
    ([batches[i % n_pat] for i in range(n_dom_d * n_pat)], batch_pal),
]
fc.heatmap_block(ax, Z, col_anns=col_anns, cmap="RdBu_r", vmin=-2.0,
                 vmax=2.0, col_labels=col_labels, row_labels=progs,
                 col_rot=90, tick_fs=6.0, cbar=True, cbar_label="Row z-score")
ax.set_title("Spatially variable programs")

# ====================================== E: Ligand-receptor communication
ax = axs[2, 0]
fc.add_panel_label(ax, "E")
lr_labels = CTYPES
LM = np.zeros((6, 6))
pairs = [(0, 2, 14), (2, 0, 11), (1, 2, 9), (0, 1, 12), (1, 0, 8),
         (3, 4, 16), (4, 3, 10), (3, 5, 7), (5, 3, 9), (4, 2, 6),
         (2, 4, 5), (3, 2, 4), (2, 3, 3)]
for i, j, v in pairs:
    LM[i, j] = v
LM = LM + rng.uniform(-1.2, 1.2, LM.shape)
LM = np.clip(LM, 0.0, None)
fc.chord_diagram(ax, LM, lr_labels, fc.CB, alpha=0.5)
ax.text(0, -1.30, "Only interactions reproduced in ≥50% of patients",
        ha="center", va="center", fontsize=6.0, color="#555555")
ax.set_title("Ligand–receptor communication", pad=14)

# ============================= F: Spatial gradient and outcome association
ax = axs[2, 1]
fc.add_panel_label(ax, "F")
n = 800
dist = rng.uniform(0, 500, n)
score = 3.0 - 0.0042 * dist + rng.normal(0, 0.5, n)
outlier = rng.integers(0, n, n // 40)
score[outlier] += rng.normal(0, 2.2, n // 40)
ax.scatter(dist, score, s=5, color=fc.PALETTE["blue2"], alpha=0.55, lw=0,
           rasterized=True, zorder=2)
X = sm.add_constant(dist)
rlm = sm.RLM(score, X, M=sm.robust.norms.HuberT()).fit()
xs = np.linspace(0, 500, 60)
ax.plot(xs, rlm.params[0] + rlm.params[1] * xs, color=fc.PALETTE["orange"],
        lw=1.6, zorder=4)
slopes = []
for _ in range(300):
    idx = rng.integers(0, n, n)
    f = sm.RLM(score[idx], X[idx], M=sm.robust.norms.HuberT()).fit()
    slopes.append(f.params[1])
ci = np.percentile(slopes, [2.5, 97.5])
rho, p_sp = spearmanr(dist, score)
ax.text(0.03, 0.97,
        f"Robust slope = {rlm.params[1]:.4f}\n"
        f"95% CI [{ci[0]:.4f}, {ci[1]:.4f}]\n"
        f"n = {n} spots, P = {fc.format_p(p_sp)}",
        transform=ax.transAxes, ha="left", va="top", fontsize=6.0)
ax.set_xlabel("Distance from boundary (μm)")
ax.set_ylabel("Pathway score")
ax.set_title("Gradient–outcome association")

axin = ax.inset_axes([0.52, 0.52, 0.45, 0.42])
axin.set_facecolor("white")
n_p = 40
pscore = rng.normal(2.0, 0.6, n_p)
resp = -28 - 9.5 * pscore + rng.normal(0, 10, n_p)
r, pv = pearsonr(pscore, resp)
axin.scatter(pscore, resp, s=8, color=fc.PALETTE["teal"], alpha=0.8, lw=0,
             rasterized=True)
b, a = np.polyfit(pscore, resp, 1)
xsi = np.linspace(pscore.min(), pscore.max(), 30)
axin.plot(xsi, a + b * xsi, color="#222222", lw=1.2)
axin.set_title("Patient level", fontsize=6.5)
axin.set_xlabel("Pathway score", fontsize=6.5)
axin.set_ylabel("RECIST change (%)", fontsize=6.5)
axin.text(0.03, 0.04, f"r = {r:.2f}, P = {fc.format_p(pv)}",
          transform=axin.transAxes, fontsize=5.8)
axin.tick_params(labelsize=5.5)
axin.spines["top"].set_visible(False)
axin.spines["right"].set_visible(False)

# ------------------------------------------------------------------ export
saved = fc.save_fig(fig, OUT / "fig11_SpatialTranscriptomics", dpi=300)
print("Saved:", [str(p) for p in saved])
