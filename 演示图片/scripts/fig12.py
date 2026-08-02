# -*- coding: utf-8 -*-
"""Fig 12: Multi-omics genomic regulation integration (6 panels, English labels)."""
import sys
from pathlib import Path
import math

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Wedge, PathPatch
from matplotlib.path import Path as MplPath
from matplotlib.lines import Line2D
from scipy.stats import spearmanr
from sklearn.linear_model import TheilSenRegressor
from statsmodels.stats.multitest import multipletests

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

fc.apply_style()

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
rng = np.random.default_rng(20251212)

fig, axs = fc.make_canvas(180, 160, 3, 2)

# ============================================================== A: Circos
def draw_circos(ax):
    names = [str(i) for i in range(1, 23)] + ["X", "Y"]
    sizes = [249, 242, 199, 191, 181, 171, 159, 146, 141, 135, 135, 134,
             115, 107, 102, 90, 83, 80, 59, 64, 47, 51, 156, 57]
    cols = [fc.CB[0], fc.CB[1], fc.CB[2], fc.CB[3], fc.CB[4], fc.CB[5],
            fc.CB[8], fc.CB[9], fc.PALETTE["violet"], fc.PALETTE["pink"],
            fc.PALETTE["sky"], fc.PALETTE["teal"]]
    total = float(sum(sizes))
    gap = 0.021
    total_arc = 2 * np.pi - gap * len(names)
    th0, spans = [], []
    acc = 0.0
    for s in sizes:
        span = total_arc * s / total
        th0.append(np.pi / 2 + acc)
        spans.append(span)
        acc += span + gap

    def th(chr_i, frac):
        return th0[chr_i] + spans[chr_i] * frac

    # outer ideogram: 24 chromosome bands
    for i in range(24):
        t0, t1 = th0[i], th0[i] + spans[i]
        w = Wedge((0, 0), 1.0, math.degrees(t0), math.degrees(t1), width=0.06,
                  facecolor=cols[i % len(cols)], edgecolor="white", lw=0.4,
                  alpha=0.92)
        ax.add_patch(w)
        tm = th0[i] + spans[i] / 2
        lx, ly = 1.075 * np.cos(tm), 1.075 * np.sin(tm)
        ha = "left" if np.cos(tm) >= 0 else "right"
        ax.text(lx, ly, names[i], ha=ha, va="center", fontsize=4.3,
                color="#333333")

    # track 2: CNV frequency ticks (outward gain / inward loss)
    for i in range(24):
        for _ in range(int(rng.integers(4, 9))):
            frac = rng.uniform(0.03, 0.97)
            mag = rng.uniform(0.35, 1.0)
            kind = "gain" if rng.random() < 0.55 else "loss"
            t = th(i, frac)
            c, s_ = np.cos(t), np.sin(t)
            r0, dr = 0.86, 0.062 * mag
            r1 = r0 + dr if kind == "gain" else r0 - dr
            col = "#D55E00" if kind == "gain" else "#0072B2"
            ax.plot([r0 * c, r1 * c], [r0 * s_, r1 * s_], color=col, lw=1.0,
                    alpha=0.8, solid_capstyle="round")

    # track 3: RNA differential expression line along angle
    gth = np.linspace(0, 2 * np.pi, 360)
    ax.plot(0.76 * np.cos(gth), 0.76 * np.sin(gth), color="#DDDDDD",
            lw=0.5, zorder=1)
    for i in range(24):
        f = np.linspace(0.01, 0.99, 46)
        v = np.cumsum(rng.normal(0, 0.11, len(f)))
        v = v / (np.abs(v).max() + 1e-9) * rng.uniform(0.55, 1.0)
        t = th(i, f)
        rad = 0.76 + v * 0.033
        xs, ys = rad * np.cos(t), rad * np.sin(t)
        for k in range(len(f) - 1):
            mid = (v[k] + v[k + 1]) / 2
            if mid > 0.02:
                col = "#D55E00"
            elif mid < -0.02:
                col = "#0072B2"
            else:
                col = "#C9C9C9"
            ax.plot([xs[k], xs[k + 1]], [ys[k], ys[k + 1]], color=col, lw=0.8,
                    alpha=0.9)

    # innermost: 7 high-confidence enhancer-gene links (bezier arcs)
    links = [("8", 0.63, "8", 0.74), ("7", 0.20, "7", 0.17),
             ("3", 0.45, "3", 0.50), ("17", 0.29, "17", 0.33),
             ("12", 0.58, "12", 0.55), ("6", 0.26, "6", 0.21),
             ("1", 0.75, "1", 0.79)]
    link_names = ["MYC", "EGFR", "SOX2", "ERBB2", "CDK4", "ESR1", "MCL1"]
    for k, (ca, fa, cb, fb) in enumerate(links):
        ia, ib = names.index(ca), names.index(cb)
        ta, tb = th(ia, fa), th(ib, fb)
        p0 = (0.93 * np.cos(ta), 0.93 * np.sin(ta))
        p1 = (0.93 * np.cos(tb), 0.93 * np.sin(tb))
        mid = (ta + tb) / 2
        if abs(ta - tb) > np.pi:
            mid += np.pi
        ctrl = (0.42 * np.cos(mid), 0.42 * np.sin(mid))
        col = fc.CB[k % 10]
        tt = np.linspace(0, 1, 50)
        pts = np.array([(1 - u) ** 2 * np.array(p0) + 2 * (1 - u) * u
                        * np.array(ctrl) + u ** 2 * np.array(p1) for u in tt])
        ax.plot(pts[:, 0], pts[:, 1], color=col, lw=1.1, alpha=0.75, zorder=2)
        ax.scatter([p0[0], p1[0]], [p0[1], p1[1]], s=7, color=col, zorder=3,
                   edgecolor="white", lw=0.3)
        mx, my = pts[25]
        ax.text(mx * 1.05, my * 1.05, link_names[k], fontsize=4.2,
                ha="center", color="#333333", zorder=4)

    # subtitle
    ax.text(0, 1.27, "Genome build: hg38", ha="center", fontsize=5.5,
            style="italic", color="#555555")
    # legend (manual) — spread across two rows to avoid overlap
    ly0 = -1.33
    ax.plot([-1.38, -1.30], [ly0, ly0], color="#D55E00", lw=2.4,
            solid_capstyle="butt")
    ax.text(-1.29, ly0, "CNV gain", fontsize=4.2, va="center")
    ax.plot([-0.96, -0.88], [ly0, ly0], color="#0072B2", lw=2.4,
            solid_capstyle="butt")
    ax.text(-0.87, ly0, "CNV loss", fontsize=4.2, va="center")
    ax.plot([-0.52, -0.44], [ly0, ly0], color="#D55E00", lw=1.4)
    ax.text(-0.43, ly0, "RNA up", fontsize=4.2, va="center")
    ax.plot([-0.10, -0.02], [ly0, ly0], color="#0072B2", lw=1.4)
    ax.text(-0.01, ly0, "RNA down", fontsize=4.2, va="center")
    ax.plot([0.32, 0.40], [ly0, ly0], color=fc.CB[5], lw=1.4, alpha=0.8)
    ax.text(0.41, ly0, "Enhancer–gene link", fontsize=4.2, va="center")

    ax.set_xlim(-1.44, 1.44)
    ax.set_ylim(-1.40, 1.34)
    ax.set_aspect("equal")
    ax.axis("off")


draw_circos(axs[0, 0])
fc.add_panel_label(axs[0, 0], "A")

# ============================================================== B: Regional zoom
axB = axs[0, 1]
X0, X1 = 55.0, 56.0
axB.set_xlim(X0, X1)
axB.set_ylim(-0.2, 4.15)
axB.set_yticks([])
for y in (1.0, 2.0, 3.0):
    axB.axhline(y, color="#E3E3E3", lw=0.6, zorder=0)

# track 1: gene models
genes = [("SP8", 55.060, 55.100, "+", False),
         ("C7orf50", 55.140, 55.165, "-", False),
         ("EGFR", 55.190, 55.212, "+", True),
         ("LANCL2", 55.290, 55.312, "-", False),
         ("VOPP1", 55.360, 55.374, "+", False),
         ("DAGLB", 55.480, 55.502, "+", False),
         ("CALCR", 55.620, 55.642, "-", False),
         ("GBAS", 55.700, 55.722, "+", False)]
axB.axvspan(55.190, 55.212, color="#FBE5DF", zorder=0)
for name, s, e, strand, focus in genes:
    fill = fc.PALETTE["coral"] if focus else "#DCE1E6"
    ec = fc.PALETTE["red"] if focus else "#8A8A8A"
    axB.add_patch(Rectangle((s, 0.15), e - s, 0.70, fc=fill, ec=ec, lw=0.8,
                            zorder=2))
    axB.annotate("", xy=(e, 0.5) if strand == "+" else (s, 0.5),
                 xytext=(s, 0.5) if strand == "+" else (e, 0.5),
                 arrowprops=dict(arrowstyle="-|>", color=ec, lw=0.9),
                 zorder=3)
    # Adjust y position for overlapping gene labels
    y_offset = 0.96
    if name in ["C7orf50"]:
        y_offset = 1.08  # Move up more
    elif name in ["LANCL2"]:
        y_offset = 1.02  # Move up
    elif name in ["EGFR"]:
        y_offset = 0.84  # Move down more
    elif name in ["VOPP1"]:
        y_offset = 0.90  # Move down
    axB.text((s + e) / 2, y_offset, name, ha="center", fontsize=5.0,
             color=fc.PALETTE["red"] if focus else "#333333",
             fontweight="bold" if focus else "normal", zorder=4)
axB.plot([55.190, 55.190], [1.0, 1.95], color="#888888", lw=0.5, ls=":")

# track 2: ATAC peaks
n_peaks = 34
px = rng.uniform(X0 + 0.02, X1 - 0.02, n_peaks)
ph = rng.uniform(0.15, 0.90, n_peaks)
pw = rng.uniform(0.004, 0.011, n_peaks)
# cluster of strong peaks around EGFR promoter
for _ in range(9):
    px = np.append(px, rng.uniform(55.192, 55.210))
    ph = np.append(ph, rng.uniform(0.6, 0.95))
    pw = np.append(pw, rng.uniform(0.004, 0.009))
axB.bar(px, ph, width=pw, bottom=1.02, color="#56B4E9", alpha=0.78,
        edgecolor="none")

# track 3: CNV segments
cnv = [(55.03, 55.18, "loss", 0.8), (55.19, 55.23, "gain", 1.0),
       (55.24, 55.33, "neutral", 0.5), (55.34, 55.47, "gain", 0.7),
       (55.48, 55.58, "loss", 0.9), (55.59, 55.66, "neutral", 0.5),
       (55.67, 55.79, "gain", 0.75), (55.80, 55.95, "loss", 0.65)]
cnv_col = {"gain": "#D55E00", "loss": "#0072B2", "neutral": "#BBBBBB"}
for s, e, kind, _ in cnv:
    axB.add_patch(Rectangle((s, 2.12), e - s, 0.38, fc=cnv_col[kind],
                            ec="none", alpha=0.75, zorder=2))
axB.text(55.215, 2.62, "Amp.", fontsize=4.8, color="#D55E00", ha="center")

# track 4: enhancer-gene regulatory links
links = [(55.197, 55.190, "eQTL"), (55.205, 55.212, "HiChIP"),
         (55.210, 55.198, "both"), (55.365, 55.362, "eQTL"),
         (55.485, 55.495, "HiChIP"), (55.625, 55.628, "both"),
         (55.705, 55.712, "eQTL")]
link_col = {"eQTL": "#E69F00", "HiChIP": "#009E73", "both": "#0072B2"}
for xe, xg, ev in links:
    c = link_col[ev]
    verts = [(xe, 3.06), ((xe + xg) / 2, 3.82), (xg, 3.06)]
    codes = [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3]
    axB.add_patch(PathPatch(MplPath(verts, codes), fc="none", ec=c, lw=1.2,
                            alpha=0.9, zorder=2))
    axB.scatter([xe, xg], [3.06, 3.06], s=6, color=c, zorder=3,
                edgecolor="white", lw=0.3)

# track labels
for y, lab in [(0.5, "Genes"), (1.5, "ATAC"), (2.5, "CNV"),
               (3.5, "Enhancer-gene")]:
    axB.text(54.955, y, lab, ha="right", va="center", fontsize=5.5)

axB.set_xticks([55.0, 55.25, 55.5, 55.75, 56.0])
axB.set_xlabel("chr7: 55.0-56.0 Mb")
fc.add_panel_label(axB, "B")

# ============================================ C: Cross-omics concordance
axC = axs[1, 0]
n = 260
ctx = rng.choice(["Enhancer", "Promoter", "Intergenic"], n,
                 p=[0.45, 0.35, 0.20])
ev = rng.choice(["eQTL", "HiChIP", "Both"], n, p=[0.40, 0.35, 0.25])
x = rng.normal(0, 1.05, n)
y = np.where(ev == "Both", 0.75, 0.55) * x + rng.normal(0, 0.78, n)

shape_map = {"Enhancer": "o", "Promoter": "^", "Intergenic": "s"}
col_map = {"eQTL": "#999999", "HiChIP": "#56B4E9", "Both": "#E69F00"}
for ck in ("eQTL", "HiChIP", "Both"):
    m = ev == ck
    for ck2 in ("Enhancer", "Promoter", "Intergenic"):
        mm = m & (ctx == ck2)
        axC.scatter(x[mm], y[mm], s=7, c=col_map[ck],
                    marker=shape_map[ck2], alpha=0.85, lw=0,
                    rasterized=True, zorder=2)
axC.axhline(0, color="#999999", lw=0.6, ls=":")
axC.axvline(0, color="#999999", lw=0.6, ls=":")

reg = TheilSenRegressor(random_state=123, max_subpopulation=1000)
reg.fit(x[:, None], y)
xs = np.linspace(x.min(), x.max(), 60)
axC.plot(xs, reg.predict(xs[:, None]), color="#222222", lw=1.1, ls="--",
         zorder=3)

sr = spearmanr(x, y)
rho, pv = sr[0], sr[1]
boot = np.empty(800)
for k in range(800):
    idx = rng.integers(0, n, n)
    boot[k] = spearmanr(x[idx], y[idx])[0]
lo, hi = np.quantile(boot, [0.025, 0.975])
pv_i = np.clip(np.exp(-1.4 * (np.abs(x) + np.abs(y))), 1e-12, 1.0)
fdr_min = float(multipletests(pv_i, alpha=0.05, method="fdr_bh")[1].min())

score = x ** 2 + y ** 2
ids = np.argsort(-score)
ids = [i for i in ids if abs(x[i]) > 0.9 and abs(y[i]) > 0.8][:5]
gnames = ["EGFR", "MYC", "CDK4", "FOXA1", "ESR1"]
# Adjust positions to avoid overlap with stats text box
offsets = [(0.09, 0.10), (0.09, 0.10), (-0.30, 0.20), (-0.35, -0.25), (-0.50, -0.30)]
texts = [axC.text(x[i] + offsets[idx][0], y[i] + offsets[idx][1], gn, fontsize=5.5, color="#333333")
         for gn, i, idx in zip(gnames, ids, range(len(gnames)))]
try:
    from adjustText import adjust_text
    adjust_text(texts, ax=axC, arrowprops=dict(arrowstyle="-", color="#555555",
                lw=0.5), fontsize=5.5)
except Exception:
    pass

axC.set_xlabel("RNA log2 fold change")
axC.set_ylabel("ATAC effect (delta accessibility)")
stat_txt = ("Spearman r = {:.2f}\n95% CI [{:.2f}, {:.2f}]\n"
            "FDR = {:.1e}\nn = {}".format(rho, lo, hi, fdr_min, n))
axC.text(0.975, 0.975, stat_txt, transform=axC.transAxes, ha="right",
         va="top", fontsize=4.8, zorder=10,
         bbox=dict(fc="white", ec="#CCCCCC", lw=0.5, boxstyle="round,pad=0.25"))

ev_handles = [Line2D([0], [0], marker="o", ls="", color=col_map[k], ms=5,
                     label=k) for k in ("eQTL", "HiChIP", "Both")]
l1 = axC.legend(handles=ev_handles, loc="upper left", fontsize=5,
                title="Regulatory evidence", title_fontsize=5.2, frameon=False)
sh_handles = [Line2D([0], [0], marker=shape_map[k], ls="", color="#666666",
                     ms=5, label=k) for k in ("Enhancer", "Promoter",
                                              "Intergenic")]
l2 = axC.legend(handles=sh_handles, loc="lower right", fontsize=5,
                title="Genomic context", title_fontsize=5.2, frameon=False)
axC.add_artist(l1)
fc.add_panel_label(axC, "C")

# ============================================================== D: UpSet plot
fc.upset_plot(
    fig, [0.02, 0.08, 0.48, 0.85],
    set_sizes=[("RNA", 4216), ("ATAC", 3598), ("CNV", 1287), ("Methyl", 2731)],
    set_colors=["#0072B2", "#E69F00", "#009E73", "#CC79A7"],
    intersections=[
        (("RNA", "ATAC"), 941, "#56B4E9"),
        (("RNA", "ATAC", "Methyl"), 623, "#E69F00"),
        (("RNA", "Methyl"), 512, "#009E73"),
        (("RNA",), 1102, "#999999"),
        (("ATAC", "CNV"), 287, "#CC79A7"),
        (("RNA", "ATAC", "CNV"), 174, "#D55E00"),
        (("ATAC", "CNV", "Methyl"), 96, "#7A6FB0"),
    ],
    xlabel="Intersection", ylabel_sets="Set size",
    ylabel_int="Intersection size", title="Multi-omics intersections")
axD = axs[1, 1]
axD.set_xticks([])
axD.set_yticks([])
fc.add_panel_label(axD, "D")

# ========================================= E: Regulatory program heatmap
axE = axs[2, 0]
programs = ["EMT", "Glycolysis", "Cell cycle", "ISG response",
            "Hormone response", "DNA repair", "Angiogenesis", "Apoptosis",
            "Metastasis"]
paths = ["EMT", "Metabolic", "Cell cycle", "Immune", "Signaling",
         "DNA repair", "Angiogenesis", "Apoptosis", "Metastasis"]
chroms = ["chr7", "chr6", "chr11", "chr17", "chr19", "chr8", "chr13",
          "chr9", "chr10"]
ns, nt = 16, 8
Z = np.empty((len(programs), ns))
for i in range(len(programs)):
    tumor = rng.uniform(0.6, 1.5)
    norm = rng.uniform(-1.3, -0.2)
    for j in range(ns):
        Z[i, j] = (tumor if j < nt else norm) + rng.normal(0, 0.55)
Z = (Z - Z.mean(axis=1, keepdims=True)) / (Z.std(axis=1, keepdims=True) + 1e-9)
col_labels = [f"T{j + 1}" if j < nt else f"N{j - nt + 1}" for j in range(ns)]
pheno = ["Tumor"] * nt + ["Normal"] * (ns - nt)
batch = [str(rng.choice(["B1", "B2", "B3"])) for _ in range(ns)]
treat = (["Treated"] * 4 + ["Untreated"] * 4) * 2

ph_pal = {"Tumor": "#D55E00", "Normal": "#0072B2"}
ba_pal = {"B1": "#56B4E9", "B2": "#009E73", "B3": "#F0E442"}
tr_pal = {"Treated": "#CC79A7", "Untreated": "#999999"}
pw_pal = {"EMT": "#E69F00", "Metabolic": "#56B4E9", "Cell cycle": "#009E73",
          "Immune": "#CC79A7", "Signaling": "#0072B2",
          "DNA repair": "#D55E00", "Angiogenesis": "#44AA99",
          "Apoptosis": "#999999", "Metastasis": "#7A6FB0"}
ch_pal = {"chr6": "#E69F00", "chr7": "#56B4E9", "chr8": "#009E73",
          "chr9": "#CC79A7", "chr10": "#0072B2", "chr11": "#D55E00",
          "chr13": "#F0E442", "chr17": "#44AA99", "chr19": "#999999"}

fc.heatmap_block(axE, Z, col_anns=[(pheno, ph_pal), (batch, ba_pal),
                                   (treat, tr_pal)],
                 row_anns=[(paths, pw_pal), (chroms, ch_pal)],
                 cmap="RdBu_r", cbar_label="Row z-score",
                 col_labels=col_labels, row_labels=programs, tick_fs=5.5,
                 title="Regulatory programs by phenotype")
fc.add_panel_label(axE, "E")

# ===================================================== F: Regulatory network
axF = axs[2, 1]
layers = [
    ("Enhancer", ["E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8"], 0.40, "o"),
    ("TF", ["MYC", "TP53", "FOXA1", "CTCF", "GATA3", "RUNX1"], 0.60, "s"),
    ("Gene", ["EGFR", "CDK4", "BRCA1", "ESR1", "SOX2", "VEGFA", "MET"],
     0.80, "^"),
    ("Pathway", ["Cell cycle", "Apoptosis", "EMT", "DNA repair",
                 "Angiogenesis"], 0.965, "D"),
]
node_pos, node_meta = {}, {}
for tname, nodes, y, shape in layers:
    xs = np.linspace(0.08, 0.92, len(nodes)) + rng.uniform(-0.014, 0.014,
                                                           len(nodes))
    for k, nd in enumerate(nodes):
        node_pos[nd] = (xs[k], y + rng.uniform(-0.005, 0.005))
        node_meta[nd] = (tname, shape)

enh = [n for n in node_pos if node_meta[n][0] == "Enhancer"]
tfs = [n for n in node_pos if node_meta[n][0] == "TF"]
gns = [n for n in node_pos if node_meta[n][0] == "Gene"]
pws = [n for n in node_pos if node_meta[n][0] == "Pathway"]

edges = []
for e in enh:
    for tf in rng.choice(tfs, size=int(rng.integers(1, 3)), replace=False):
        edges.append((e, tf, "act"))
for tf in tfs:
    for g in rng.choice(gns, size=int(rng.integers(1, 3)), replace=False):
        edges.append((tf, g, "act" if rng.random() < 0.7 else "rep"))
for _ in range(5):
    edges.append((str(rng.choice(enh)), str(rng.choice(gns)), "struct"))
for g in gns:
    p = str(rng.choice(pws))
    edges.append((g, p, "act" if rng.random() < 0.75 else "rep"))

w_map = {"act": 1.0, "rep": 0.85, "struct": 0.5}
cent = {nd: 0.0 for nd in node_pos}
for u, v, k in edges:
    cent[u] += w_map[k]
    cent[v] += w_map[k]
sizes = {nd: 20 + 20 * cent[nd] for nd in node_pos}

edge_style = {"act": "-", "rep": "--", "struct": ":"}
edge_col = {"act": "#333333", "rep": fc.PALETTE["red"],
            "struct": "#999999"}
for u, v, k in edges:
    axF.plot([node_pos[u][0], node_pos[v][0]],
             [node_pos[u][1], node_pos[v][1]], ls=edge_style[k],
             color=edge_col[k], lw=0.9, alpha=0.85, zorder=1)

type_col = {"Enhancer": "#E69F00", "TF": "#56B4E9", "Gene": "#009E73",
            "Pathway": "#CC79A7"}
for nd, (x0, y0) in node_pos.items():
    tname, shape = node_meta[nd]
    axF.scatter([x0], [y0], s=sizes[nd], marker=shape, c=type_col[tname],
                zorder=3, edgecolor="white", lw=0.4)
    if tname == "Pathway":
        axF.text(x0, y0 - 0.032, nd, ha="center", va="top", fontsize=4.6,
                 color="#333333", zorder=4)
    else:
        axF.text(x0, y0 + 0.02, nd, ha="center", va="bottom", fontsize=4.6,
                 color="#333333", zorder=4)

# manual legend + formula
axF.text(0.5, 0.235, "Evidence score = w1*eQTL + w2*HiChIP + w3*TF motif",
         ha="center", va="center", fontsize=5.2, style="italic",
         color="#555555")
ly = 0.14
for x0, (tname, shape) in zip((0.10, 0.36, 0.60, 0.86),
                              [("Enhancer", "o"), ("TF", "s"), ("Gene", "^"),
                               ("Pathway", "D")]):
    axF.scatter([x0], [ly], s=26, marker=shape, c=type_col[tname], zorder=4,
                edgecolor="white", lw=0.4)
    axF.text(x0 + 0.035, ly, tname, va="center", fontsize=4.8)
ly = 0.06
for x0, k, lab in ((0.08, "act", "Activation"), (0.40, "rep", "Repression"),
                   (0.72, "struct", "Structural")):
    axF.plot([x0, x0 + 0.075], [ly, ly], ls=edge_style[k], color=edge_col[k],
             lw=1.1)
    axF.text(x0 + 0.085, ly, lab, va="center", fontsize=4.8)

axF.set_xlim(0, 1)
axF.set_ylim(0, 1)
axF.axis("off")
fc.add_panel_label(axF, "F")

# ================================================================= save
out_stem = OUT / "fig12_GenomicRegulation"
fc.save_fig(fig, out_stem, dpi=300, formats=("png", "svg", "pdf"))
print("Saved:", out_stem)
