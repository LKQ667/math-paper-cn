# -*- coding: utf-8 -*-
"""Fig 17: High-dimensional omics complex heatmap for molecular subtyping (6 panels, EN labels)."""
import sys
from pathlib import Path

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from sklearn.decomposition import PCA
from scipy.stats import chi2

fc.apply_style()

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
fig, axs = fc.make_canvas(180, 160, 3, 2)
rng = np.random.default_rng(20251717)

# ----------------------------------------------------------------- data
N = 120
EXCL = [17, 43, 81, 102]
keep = np.array([i not in EXCL for i in range(N)], dtype=bool)
n_keep = int(keep.sum())  # 116

subtype = np.repeat([0, 1, 2], 40)
rng.shuffle(subtype)
batch = rng.integers(0, 2, N)
cohort = rng.choice([0, 1], N, p=[0.62, 0.38])
treat = rng.choice([0, 1], N)
resp_p = np.where(subtype == 0, 0.72, np.where(subtype == 1, 0.52, 0.28))
resp = rng.uniform(size=N) < resp_p

N_MOD, GP = 3, 12
gene_name = {0: "CDK1", 3: "CCNB2", 6: "AURKA", 9: "CCNE1",
             12: "CXCL9", 15: "CXCL10", 18: "GBP1", 21: "STAT1",
             24: "G6PD", 27: "IDH1", 30: "TALDO1", 33: "PKM"}
NG = N_MOD * GP

X = rng.normal(0.0, 1.0, (N, NG))
for i in range(N):
    m0 = subtype[i] * GP
    X[i, m0:m0 + 8] += 2.4
    X[i, m0 + 8:m0 + GP] -= 1.8
X += (batch == 1)[:, None] * rng.normal(0.0, 0.25, (N, NG))

Xk = X[keep]
sub_k, batch_k = subtype[keep], batch[keep]
cohort_k, treat_k, resp_k = cohort[keep], treat[keep], resp[keep]

Xz = (Xk - Xk.mean(axis=0)) / (Xk.std(axis=0, ddof=1) + 1e-12)
Z = Xz.copy()
Z[rng.uniform(size=Z.shape) < 0.015] = np.nan

order = np.argsort(sub_k, kind="stable")
sub_o = sub_k[order]
Z_o = Z.T[:, order]
top_anns = [
    (list(sub_o), {0: fc.CB[0], 1: fc.CB[1], 2: fc.CB[2]}),
    (list(cohort_k[order]), {0: fc.PALETTE["blue2"], 1: fc.PALETTE["gold"]}),
    (list(treat_k[order]), {0: fc.PALETTE["teal"], 1: fc.PALETTE["coral"]}),
    (list(resp_k[order]), {0: fc.CB[2], 1: fc.CB[5]}),
]
mod = np.repeat([0, 1, 2], GP)
direc = np.tile([1] * 8 + [0] * 4, 3)
row_anns = [
    (list(mod), {0: fc.PALETTE["blue"], 1: fc.PALETTE["orange"],
                 2: fc.PALETTE["green"]}),
    (list(direc), {1: fc.PALETTE["red"], 0: fc.PALETTE["blue2"]}),
]
row_labels = [gene_name.get(r, "") for r in range(NG)]

# ----------------------------------------------------------------- A: QC
axA = axs[0, 0]
fc.add_panel_label(axA, "A")
axA.axis("off")

lib = rng.lognormal(mean=12.6, sigma=0.45, size=N)
feat = np.clip(lib / 900 + rng.normal(0, 120, N), 2000, 28000)
missg = np.clip(rng.uniform(0, 0.028, N) + rng.normal(0, 0.004, N), 0.0005, 0.05)
lib[EXCL] *= 0.05
missg[EXCL] = rng.uniform(0.20, 0.30, len(EXCL))
xs = np.arange(N) + 1


def _qc(rect, title, ylab):
    ai = axA.inset_axes(rect)
    ai.set_title(title, fontsize=6.5)
    ai.set_xlabel("Sample (sorted)", fontsize=6.0)
    ai.set_ylabel(ylab, fontsize=6.0)
    ai.tick_params(labelsize=5.5)
    fc.style_panel(ai)
    return ai


i1 = _qc([0, 0.60, 1, 0.38], "Library size", "log10 total counts")
o1 = np.argsort(np.log10(lib))
y1 = np.log10(lib)[o1]
i1.scatter(xs, y1, s=5, c="#9AA0A6", lw=0, alpha=0.8, rasterized=True)
p1 = [int(np.where(o1 == e)[0][0]) + 1 for e in EXCL]
i1.scatter(p1, np.log10(lib)[EXCL], s=9, c=fc.PALETTE["red"], lw=0,
           zorder=3, rasterized=True)
i1.axhline(np.log10(4e4), ls="--", c="#8A8A8A", lw=0.7)
i1.set_ylim(np.log10(lib.min()) - 0.15, np.log10(lib.max()) + 0.15)

i2 = _qc([0, 0.32, 1, 0.26], "Detected features", "Features (x10^3)")
o2 = np.argsort(feat)
i2.scatter(xs, feat[o2] / 1000, s=5, c="#9AA0A6", lw=0, alpha=0.8,
           rasterized=True)
p2 = [int(np.where(o2 == e)[0][0]) + 1 for e in EXCL]
i2.scatter(p2, feat[EXCL] / 1000, s=9, c=fc.PALETTE["red"], lw=0, zorder=3,
           rasterized=True)

i3 = _qc([0, 0.05, 1, 0.24], "Missingness", "Fraction missing (%)")
o3 = np.argsort(missg)
i3.scatter(xs, missg[o3] * 100, s=5, c="#B8B8B8", lw=0, alpha=0.85,
           rasterized=True)
p3 = [int(np.where(o3 == e)[0][0]) + 1 for e in EXCL]
i3.scatter(p3, missg[EXCL] * 100, s=9, c=fc.PALETTE["red"], lw=0, zorder=3,
           rasterized=True)
i3.axhline(8, ls="--", c="#8A8A8A", lw=0.7)
i3.set_ylim(-0.5, 34)

axA.text(0.0, 0.003,
         "Excluded (QC fail): S017, S043, S081, S102 - low library size / missingness > 8%",
         transform=axA.transAxes, fontsize=5.8, va="bottom")

# ----------------------------------------------------------------- B: PCA
axB = axs[0, 1]
fc.add_panel_label(axB, "B")
pca = PCA(n_components=2, random_state=0)
xy = pca.fit_transform(Xz)
for s in range(3):
    for b in range(2):
        m = (sub_k == s) & (batch_k == b)
        axB.scatter(xy[m, 0], xy[m, 1], s=9, c=fc.CB[s],
                    marker="o" if b == 0 else "s", lw=0, alpha=0.85,
                    rasterized=True)
vr = pca.explained_variance_ratio_ * 100
axB.set_xlabel(f"PC1 ({vr[0]:.1f}%)")
axB.set_ylabel(f"PC2 ({vr[1]:.1f}%)")
for s in range(3):
    c = xy[sub_k == s].mean(axis=0)
    axB.text(c[0], c[1], f"S{s + 1}", fontsize=6.5, color=fc.CB[s],
             fontweight="bold", ha="center", va="bottom")
h1 = [Line2D([0], [0], marker="o", ls="", color=fc.CB[s], label=f"S{s + 1}")
      for s in range(3)]
h2 = [Line2D([0], [0], marker="o", ls="", color="#666666", label="Batch 1"),
      Line2D([0], [0], marker="s", ls="", color="#666666", label="Batch 2")]
axB.legend(handles=h1 + h2, loc="best", fontsize=5.8, frameon=False)

# ----------------------------------------------------------------- C: complex heatmap
axC = axs[1, 0]
fc.add_panel_label(axC, "C")
inner = axC.inset_axes([0.0, 0.20, 1.0, 0.80])
imC = fc.heatmap_block(inner, Z_o, col_anns=top_anns, row_anns=row_anns,
                       cmap="RdBu_r", vmin=-3, vmax=3, row_labels=row_labels,
                       cbar=True, cbar_label="Row z-score", tick_fs=5.6)
main = imC.axes
main.yaxis.tick_right()
for bnd in (GP - 0.5, 2 * GP - 0.5):
    main.plot([-0.5, NG - 0.5], [bnd, bnd], color="#222222", lw=0.9)
axC.axis("off")

y_in = lambda r: 0.045 + 0.75 * (NG - r - 0.5) / NG
for m, name in enumerate(["Cell cycle", "Immune", "Metabolic"]):
    r_center = m * GP + GP / 2 - 0.5
    yc = 0.20 + 0.80 * y_in(r_center)
    axC.text(0.002, yc, name, rotation=90, ha="left", va="center",
             fontsize=6.0, transform=axC.transAxes)


def leg_items(ax, items, x0, y, fs=5.8, sq=0.014):
    x = x0
    for lab, col in items:
        ax.add_patch(Rectangle((x, y - sq / 2), sq, sq, fc=col, ec="none",
                               transform=ax.transAxes, clip_on=False))
        ax.text(x + sq + 0.004, y, lab, fontsize=fs, va="center",
                transform=ax.transAxes)
        x += sq + 0.004 + 0.0125 * len(lab) + 0.01


leg_items(axC, [("S1", fc.CB[0]), ("S2", fc.CB[1]), ("S3", fc.CB[2]),
                ("C1", fc.PALETTE["blue2"]), ("C2", fc.PALETTE["gold"])],
          0.005, 0.17)
leg_items(axC, [("Trt A", fc.PALETTE["teal"]), ("Trt B", fc.PALETTE["coral"]),
                ("Resp", fc.CB[2]), ("NR", fc.CB[5]),
                ("Up", fc.PALETTE["red"]), ("Down", fc.PALETTE["blue2"])],
          0.005, 0.105)
leg_items(axC, [("Cell cycle", fc.PALETTE["blue"]),
                ("Immune", fc.PALETTE["orange"]),
                ("Metabolic", fc.PALETTE["green"])], 0.005, 0.04)

# ----------------------------------------------------------------- D: consensus
axD = axs[1, 1]
fc.add_panel_label(axD, "D")
cons = np.where(sub_o[:, None] == sub_o[None, :], 0.93, 0.06)
cons = cons + rng.uniform(-0.045, 0.045, cons.shape)
cons = (cons + cons.T) / 2
np.fill_diagonal(cons, 1.0)
cons = np.clip(cons, 0, 1)
fc.matrix_heatmap(axD, cons, cmap="YlGnBu", vmin=0, vmax=1, cbar=True,
                  cbar_label="Consensus index")
counts = [int(np.sum(sub_o == s)) for s in range(3)]
cum = np.cumsum([0] + counts)
for s in range(3):
    c0, c1 = cum[s], cum[s + 1]
    cx = (c0 + c1) / 2 - 1
    axD.plot([c0 - 0.5, c0 - 0.5], [-0.5, n_keep - 0.5], color="#333333",
             lw=0.8)
    axD.plot([-0.5, n_keep - 0.5], [c0 - 0.5, c0 - 0.5], color="#333333",
             lw=0.8)
    axD.text(cx, -1.1, f"S{s + 1}", ha="center", fontsize=6.0,
             color=fc.CB[s], fontweight="bold")
    axD.text(-1.1, cx, f"S{s + 1}", rotation=90, ha="center", va="center",
             fontsize=6.0, color=fc.CB[s], fontweight="bold")
axD.text(0.02, 0.96, "K=3 selected, mean silhouette 0.42",
         transform=axD.transAxes, fontsize=6.5, va="top",
         bbox=dict(facecolor="white", alpha=0.85, edgecolor="#999999",
                   lw=0.5, pad=1.5))

# ----------------------------------------------------------------- E: forest
axE = axs[2, 0]
fc.add_panel_label(axE, "E")
sel = [("CDK1", 0, 0), ("CCNB2", 0, 3), ("AURKA", 0, 6),
       ("CXCL9", 1, 12), ("CXCL10", 1, 15), ("GBP1", 1, 18),
       ("G6PD", 2, 24), ("IDH1", 2, 27), ("TALDO1", 2, 30)]
labels, ests, los, his, scol = [], [], [], [], []
for name, s, g in sel:
    a = Xz[sub_k == s, g]
    b = Xz[sub_k != s, g]
    e = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    labels.append(f"{name} (S{s + 1})")
    ests.append(e)
    los.append(e - 1.96 * se)
    his.append(e + 1.96 * se)
    scol.append(fc.CB[s])
fc.forest_plot(axE, labels, ests, los, his, ref=0.0,
               unit="Mean z-score difference", color=fc.PALETTE["blue2"],
               marker_color="#9AA0A6")
y_pos = np.arange(len(labels))[::-1]
axE.scatter(ests, y_pos, s=16, c=scol, zorder=4)
for t, c in zip(axE.get_yticklabels(), scol):
    t.set_color(c)
axE.text(0.02, 0.97, "FDR < 0.05 (BH-adjusted); ref = 0",
         transform=axE.transAxes, fontsize=6.0, va="top")
axE.set_xlim(min(los) - 0.4, max(his) + 0.4)

# ----------------------------------------------------------------- F: survival
axF = axs[2, 1]
fc.add_panel_label(axF, "F")
haz = np.array([0.035, 0.07, 0.13])
Tsurv = rng.exponential(1.0 / haz[sub_k])
Cens = rng.uniform(0.5, 26.0, n_keep)
obs = np.minimum(Tsurv, Cens)
ev = (Tsurv <= Cens) & (obs < 24.0)
obs = np.minimum(obs, 24.0)

for s in range(3):
    m = sub_k == s
    fc.km_curve(axF, obs[m], ev[m], fc.CB[s], label=f"S{s + 1}", lw=1.4,
                ci_alpha=0.12)


def logrank_pval(times, events, groups):
    gs = np.unique(groups)
    k = len(gs)
    O = np.zeros(k)
    E = np.zeros(k)
    V = np.zeros(k)
    for t in np.unique(times[events]):
        risk = times >= t
        d_all = (times == t) & events
        n = int(risk.sum())
        d = int(d_all.sum())
        if d == 0 or n <= d:
            continue
        for j, g in enumerate(gs):
            ng = int((risk & (groups == g)).sum())
            dg = int((d_all & (groups == g)).sum())
            O[j] += dg
            E[j] += dg * ng / n
            V[j] += d * (ng / n) * (1 - ng / n) * (n - d) / (n - 1)
    chi2v = np.sum((O - E) ** 2 / np.maximum(V, 1e-12))
    return chi2.sf(chi2v, k - 1)


p = logrank_pval(obs, ev, sub_k)
axF.set_xlim(0, 24)
axF.set_xticks([0, 6, 12, 18, 24])
axF.set_xlabel("Time (months)")
axF.set_ylabel("Survival probability")
axF.legend(loc="upper right", fontsize=6.5, frameon=False)
axF.text(0.03, 0.92, f"Log-rank {fc.format_p(p)}", transform=axF.transAxes,
         fontsize=6.5)
fc.at_risk_table(axF, [0, 6, 12, 18, 24],
                 [(f"S{s + 1}", obs[sub_k == s]) for s in range(3)], 24,
                 n_labels=4)

# ----------------------------------------------------------------- save
saved = fc.save_fig(fig, OUT / "fig17_OmicsSubtyping", dpi=300)
print("SAVED:")
for p in saved:
    print(p)
