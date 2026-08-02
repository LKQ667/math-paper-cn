# -*- coding: utf-8 -*-
"""Fig 18: Hypergraph-based molecular interaction (6 panels, all-English labels)."""
import sys
from pathlib import Path

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

import numpy as np
import networkx as nx
import matplotlib.lines as mlines
from matplotlib.patches import Polygon
from matplotlib.colors import ListedColormap
from scipy.spatial import ConvexHull, QhullError
from scipy.cluster.hierarchy import linkage, leaves_list
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr, norm, rankdata
from statsmodels.stats.multitest import multipletests

fc.apply_style()

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
fig, axs = fc.make_canvas(180, 160, 3, 2)
rng = np.random.default_rng(20251818)

# ===================================================================== data
N = 40
cat_names = ["Kinase", "Phosphatase", "Scaffold", "Adaptor", "TF"]
cat_vals = rng.choice(np.arange(5), N, p=[0.28, 0.16, 0.22, 0.18, 0.16])
activity = rng.uniform(0.25, 1.0, N)
node_names = [f"P{i + 1:02d}" for i in range(N)]

pathways = (["MAPK"] * 3 + ["PI3K/AKT"] * 2 + ["TOR"] * 2 + ["NF-\u03baB"] * 2
            + ["JAK-STAT"] * 2 + ["Wnt"] * 2 + ["TGF-\u03b2"] * 1)
comp_names = ["RAS-RAF-MEK-ERK", "p38 module", "JNK module",
              "PI3K-AKT", "PDK1-AKT",
              "TORC1", "TORC2",
              "IKK-NF-\u03baB", "NEMO complex",
              "JAK1-STAT3", "STAT5 dimer",
              "\u03b2-cat destruction", "TCF/LEF",
              "SMAD complex"]
m = len(comp_names)

sizes0 = np.array([8, 8, 8, 8, 8, 8, 8, 8, 8, 3, 3, 3, 3, 3])
rng.shuffle(sizes0)
sizes = sizes0
members = [np.sort(rng.choice(N, s, replace=False)) for s in sizes]
uncovered = np.setdiff1d(np.arange(N), np.unique(np.concatenate(members)))
for u in uncovered:
    j = int(np.argmin([len(x) for x in members]))
    members[j] = np.sort(np.append(members[j], u))
sizes = np.array([len(x) for x in members])
evidence = rng.uniform(0.18, 0.5, m)
conditions = rng.choice(["ctrl", "EGF", "TNF\u03b1", "insulin"], m)

Inc = np.zeros((N, m), dtype=int)
for j, mem in enumerate(members):
    Inc[mem, j] = 1
deg = Inc.sum(axis=1)

pw_idx = {p: k for k, p in enumerate(sorted(set(pathways)))}
pw_color = np.array([fc.CB[pw_idx[p] % len(fc.CB)] for p in pathways])


def lcc_fraction(M):
    G = nx.Graph()
    G.add_nodes_from(range(M.shape[0]))
    for j in range(M.shape[1]):
        mm = np.nonzero(M[:, j])[0]
        for a in range(len(mm)):
            for b in range(a + 1, len(mm)):
                G.add_edge(int(mm[a]), int(mm[b]))
    return max((len(c) for c in nx.connected_components(G)), default=0) / M.shape[0]


# ================================================================= panel A
ax = axs[0, 0]
angles = np.linspace(0, 2 * np.pi, N, endpoint=False) + rng.uniform(-0.10, 0.10, N)
rad = 0.90 + 0.10 * activity
pos = np.c_[rad * np.cos(angles), rad * np.sin(angles)]
cat_color = [fc.CB[c] for c in cat_vals]

hull_texts, hull_pts = [], []
for j in range(m):
    pts = pos[members[j]]
    try:
        hull = ConvexHull(pts)
        poly = pts[hull.vertices]
    except QhullError:
        c = pts.mean(axis=0)
        order = np.argsort(np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0]))
        poly = pts[order]
    c = poly.mean(axis=0)
    poly = c + 1.04 * (poly - c)
    alpha = float(np.clip(evidence[j], 0.15, 0.45))
    ax.add_patch(Polygon(poly, closed=True, fc=pw_color[j], ec=pw_color[j],
                         lw=0.5, alpha=alpha, zorder=1))
    if evidence[j] >= 0.32:
        hull_texts.append(comp_names[j])
        hull_pts.append(c)

ax.scatter(pos[:, 0], pos[:, 1], s=18 + 130 * activity, c=cat_color,
           edgecolor="white", lw=0.4, zorder=3)
ax.text(1.50, -1.30, "Node size \u221d activity", ha="right", fontsize=5.8)

handles = [mlines.Line2D([], [], marker="o", ls="", c=fc.CB[c], ms=4.2,
                         label=cat_names[c]) for c in range(5)]
leg = ax.legend(handles=handles, loc="lower left", ncol=2, fontsize=5.2,
                handletextpad=0.3, borderpad=0.25, labelspacing=0.25,
                columnspacing=0.8)

pa = hull_pts[hull_texts.index("PDK1-AKT")]
ax.annotate("PDK1-AKT", xy=pa, xytext=(-0.62, -0.72), fontsize=5.0,
            ha="center", va="center",
            arrowprops=dict(arrowstyle="-", color="#555555", lw=0.5))
texts = [ax.text(x, y, t, fontsize=5.0, zorder=6)
         for t, (x, y) in zip(hull_texts, hull_pts)
         if t != "PDK1-AKT"]
try:
    from adjustText import adjust_text
    adjust_text(texts, ax=ax, prevent_crossings=False,
                arrowprops=dict(arrowstyle="-", color="#555555", lw=0.5),
                fontsize=5.0, iter_lim=3000, force_text=(1.2, 2.0),
                force_pull=(0.01, 0.01), expand=(1.4, 1.8))
except Exception:
    pass

ax.set_xticks([])
ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)
ax.set_xlim(-1.55, 1.55)
ax.set_ylim(-1.50, 1.50)
ax.set_aspect("equal")
ax.set_title("Hypergraph overview", fontsize=7.2, pad=3)

# ================================================================= panel B
ax = axs[0, 1]
drow = pdist(Inc.astype(float), metric="jaccard")
dcol = pdist(Inc.astype(float).T, metric="jaccard")
r_order = leaves_list(linkage(drow, method="average"))
c_order = leaves_list(linkage(dcol, method="average"))
Z = Inc[np.ix_(r_order, c_order)]

im = fc.matrix_heatmap(ax, Z, cmap=ListedColormap(["#ECECEC", fc.PALETTE["blue2"]]),
                       vmin=0, vmax=1, cbar=False)
ax.set_title("Incidence matrix \u2014 Binary membership", fontsize=7.2, pad=3)
ax.set_xlabel("Hyperedge (biclustered)", fontsize=6.5)
ax.set_ylabel("Node (biclustered)", fontsize=6.5)
ax.set_xticks(range(0, m, 2))
ax.set_xticklabels([str(k) for k in range(0, m, 2)], fontsize=5.0)
ax.set_yticks(range(0, N, 10))
ax.set_yticklabels([str(k) for k in range(0, N, 10)], fontsize=5.0)

ann = ax.inset_axes([-0.135, 0.0, 0.035, 1.0])
from matplotlib.colors import to_rgb
rgb = np.array([[to_rgb(fc.CB[c]) for c in cat_vals[r_order]]])
ann.imshow(rgb, aspect="auto")
ann.set_xticks([])
ann.set_yticks([])
ann.text(0.5, 1.03, "class", transform=ann.transAxes, ha="center",
         fontsize=4.8)

prox = [mlines.Line2D([], [], marker="s", ls="", c=fc.CB[c], ms=3.2,
                      label=cat_names[c]) for c in range(5)]
ax.legend(handles=prox, loc="upper right", fontsize=4.6, handletextpad=0.2,
          borderpad=0.2, labelspacing=0.2)

cb = fc.colorbar(fig, im, ax=ax, label="Membership")
cb.set_ticks([0.25, 0.75])
cb.set_ticklabels(["0", "1"])

# ================================================================= panel C
ax = axs[1, 0]
grid = np.arange(2, 13)
ccdf_obs = np.array([np.mean(sizes >= s) for s in grid])

null_sizes_all, null_n7 = [], []
for _ in range(500):
    Mnull = np.zeros((N, m), dtype=int)
    for i in range(N):
        cols = rng.choice(m, size=int(deg[i]), replace=False)
        Mnull[i, cols] = 1
    sz = Mnull.sum(axis=0)
    null_sizes_all.append(sz)
    null_n7.append(int((sz >= 7).sum()))

ccdf_null = np.array([np.mean(np.concatenate(null_sizes_all) >= s)
                      for s in grid])
obs_n7 = int((sizes >= 7).sum())
p_val = (1 + np.sum(np.array(null_n7) >= obs_n7)) / (1 + 500)

ax.loglog(grid, ccdf_null, color=fc.PALETTE["blue2"], lw=1.3,
          label="Degree-preserving null")
ax.loglog(grid, ccdf_obs, color=fc.PALETTE["coral"], lw=1.2, ls="--",
          marker="o", ms=4, label="Observed")
ax.text(0.03, 0.98, "Empirical P = {:.3f} (n large \u2265 7)".format(p_val),
        transform=ax.transAxes, ha="left", va="top", fontsize=6.0)
ax.set_xlabel("Hyperedge size (k)")
ax.set_ylabel("P(size \u2265 k), CCDF")
ax.legend(loc="lower left", fontsize=5.6)
ax.set_title("Hyperedge-size distribution", fontsize=7.2, pad=3)

# ================================================================= panel D
ax = axs[1, 1]
est = rng.normal(0, 0.55, m)
boost = [1, 3, 4, 6, 8, 10, 11, 13]
for k in boost:
    est[k] += np.sign(rng.uniform(-1, 1) + 0.4) * rng.uniform(0.9, 1.6)
se = rng.uniform(0.22, 0.45, m)
pvals = 2 * norm.sf(np.abs(est) / se)
rej, fdr, _, _ = multipletests(pvals, alpha=0.05, method="fdr_bh")
lows, highs = est - 1.96 * se, est + 1.96 * se
labs = [f"{pathways[i]} \u00b7 {comp_names[i]}" for i in range(m)]

fc.forest_plot(ax, labs, est, lows, highs, ref=0.0,
               color=fc.PALETTE["blue2"], marker_color=fc.CB[8],
               unit="Differential activity (log2 FC)")
for k in range(m):
    if rej[k]:
        yk = m - 1 - k
        ax.scatter([est[k]], [yk], s=16, color=fc.PALETTE["coral"], zorder=4)
cut = np.cumsum([3, 2, 2, 2, 2, 2, 1])
for c in cut[:-1]:
    ax.axhline(m - c - 0.5, color="#D9D9D9", lw=0.6, zorder=0)
ax.text(0.02, 0.98, "FDR < 0.05 (BH)", transform=ax.transAxes,
        ha="left", va="top", fontsize=5.8)
ax.text(0.98, 0.02, "Larger complex \u2260 more important",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=5.8,
        style="italic")
ax.set_title("Differential hyperedges", fontsize=7.2, pad=3)

# ================================================================= panel E
ax = axs[2, 0]
G = nx.Graph()
G.add_nodes_from(range(N))
for j in range(m):
    mm = members[j]
    for a in range(len(mm)):
        for b in range(a + 1, len(mm)):
            G.add_edge(int(mm[a]), int(mm[b]))
centr = np.array(list(nx.degree_centrality(G).values()))
x, y = deg.astype(float), centr

ax.scatter(x, y, s=12, c=fc.CB[4], alpha=0.85, lw=0, rasterized=True)
rho, rp = spearmanr(x, y)
ax.text(0.03, 0.97, f"Spearman \u03c1 = {rho:.2f}", transform=ax.transAxes,
        ha="left", va="top", fontsize=6.0)

drank = np.abs(rankdata(x) - rankdata(y))
top = np.argsort(-drank)[:5]
texts = [ax.text(x[i], y[i], node_names[i], fontsize=5.2) for i in top]
try:
    adjust_text(texts, ax=ax, arrowprops=dict(arrowstyle="-", color="#555555",
                lw=0.5), fontsize=5.2)
except Exception:
    pass

ins = ax.inset_axes([0.58, 0.04, 0.40, 0.37])
tri = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, 0.87]])
t1 = tri * 0.60
ins.add_patch(Polygon(t1, closed=True, fc=fc.PALETTE["blue2"],
                      ec=fc.PALETTE["blue2"], alpha=0.22, lw=0.8, zorder=2))
ins.scatter(t1[:, 0], t1[:, 1], s=9, c="#222222", zorder=5)
ins.text(0.30, 0.58, "1 hyperedge", ha="center", fontsize=4.6)
ins.annotate("", xy=(1.36, 0.30), xytext=(0.98, 0.30),
             arrowprops=dict(arrowstyle="-|>", lw=0.7, color="#555555"))
t2 = tri * 0.60 + np.array([1.52, 0.0])
for a, b in [(0, 1), (1, 2), (0, 2)]:
    ins.plot([t2[a, 0], t2[b, 0]], [t2[a, 1], t2[b, 1]],
             color=fc.PALETTE["coral"], lw=0.9, zorder=1)
ins.scatter(t2[:, 0], t2[:, 1], s=9, c="#222222", zorder=5)
ins.text(2.12, 0.58, "3 pairwise edges", ha="center", fontsize=4.6)
ins.set_xlim(-0.08, 2.62)
ins.set_ylim(-0.28, 0.95)
ins.axis("off")

ax.set_xlabel("Hypergraph centrality (participation)")
ax.set_ylabel("Clique-projection degree centrality")
ax.set_title("Pairwise projection comparison", fontsize=7.2, pad=3)

# ================================================================= panel F
ax = axs[2, 1]
fracs = np.array([0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
n_rep = 20
series = [("Random nodes", fc.CB[1]), ("Targeted nodes", fc.CB[4]),
          ("Targeted hyperedges", fc.CB[2])]
stored = {}
for name, col in series:
    means, los, his = [], [], []
    for f in fracs:
        vals = []
        for _ in range(n_rep):
            M = Inc.copy()
            if name == "Random nodes":
                k = int(round(f * N))
                M[rng.choice(N, k, replace=False)] = 0
            elif name == "Targeted nodes":
                k = int(round(f * N))
                M[np.argsort(-M.sum(axis=1))[:k]] = 0
            else:
                k = int(round(f * m))
                M[:, np.argsort(-evidence)[:k]] = 0
            vals.append(lcc_fraction(M))
        vals = np.array(vals)
        mm = vals.mean()
        se = vals.std(ddof=1) / np.sqrt(n_rep)
        means.append(mm)
        los.append(mm - 1.96 * se)
        his.append(mm + 1.96 * se)
    means = np.array(means)
    ax.fill_between(fracs, los, his, color=col, alpha=0.13, lw=0)
    ax.plot(fracs, means, color=col, lw=1.3, marker="o", ms=2.8,
            label=name)
    stored[name] = means

yn = stored["Targeted nodes"]
fcrit = None
for k in range(len(fracs) - 1):
    if yn[k] >= 0.5 > yn[k + 1]:
        fcrit = fracs[k] + (fracs[k + 1] - fracs[k]) * (0.5 - yn[k]) / (yn[k + 1] - yn[k])
        break
if fcrit:
    ax.axvline(fcrit, color="#888888", ls="--", lw=0.8)
    ax.annotate(f"Critical threshold \u2248 {fcrit:.2f}", xy=(fcrit, 0.52),
                xytext=(fcrit + 0.05, 0.78), fontsize=5.6,
                arrowprops=dict(arrowstyle="-", lw=0.6, color="#555555"))
ax.set_xlabel("Perturbation fraction")
ax.set_ylabel("Retained functional connectivity (LCC)")
ax.set_ylim(0.0, 1.05)
ax.set_title("Perturbation robustness", fontsize=7.2, pad=3)
ax.legend(loc="lower left", fontsize=5.4)

# ================================================================= finish
for i, lab in enumerate("ABCDEF"):
    fc.add_panel_label(axs[i // 2, i % 2], lab)

fc.save_fig(fig, OUT / "fig18_HypergraphInteractions", dpi=300)
print("OK  fig18 saved")
print(f"  hyperedges = {m}, mean size = {sizes.mean():.2f}, "
      f"max size = {sizes.max()}")
print(f"  empirical P (n large >= 7) = {p_val:.4f}")
print(f"  spearman rho = {rho:.3f} (p = {rp:.3g})")
print(f"  critical threshold = {fcrit:.3f}")
