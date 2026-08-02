# -*- coding: utf-8 -*-
"""Fig 20: ML performance, calibration and uncertainty across three simulated cohorts."""
import sys
import warnings
from pathlib import Path

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.lines import Line2D
import fig_common as fc

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (roc_auc_score, roc_curve, precision_recall_curve,
                             average_precision_score)
from sklearn.manifold import TSNE
from scipy.optimize import curve_fit
from scipy.spatial.distance import cdist

fc.apply_style()
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
CB = fc.CB
rng = np.random.default_rng(20252020)

# ---------------------------------------------------------------- simulation
def make_cohort(n, shift=0.0, missing=0.08):
    X = rng.normal(0.0, 1.0, (n, 8))
    X[:, 1] += 0.30 * X[:, 0]
    meta = {
        "age": 50.0 + 14.0 * X[:, 0],
        "sex": rng.binomial(1, 0.5, n),
        "stage": np.clip(1 + rng.binomial(3, 0.20 + 0.06 * X[:, 2]), 1, 4),
        "com": rng.binomial(1, 0.22 + 0.05 * X[:, 3]),
    }
    logit = (-0.7 + 0.65 * X[:, 0] - 0.45 * X[:, 1] + 0.50 * X[:, 2]
             + 0.30 * X[:, 3] + 0.22 * X[:, 4] + shift * X[:, 1])
    p = 1.0 / (1.0 + np.exp(-logit))
    y = rng.binomial(1, p)
    miss = rng.binomial(1, missing, n)
    return X, y, p, meta, miss

Xdev, ydev, pdev, mdev, missdev = make_cohort(600)
Xint, yint, pint, mint, missint = make_cohort(300)
Xext, yext, pext, mext, missext = make_cohort(400, shift=0.25)

model = LogisticRegression(C=1.0, max_iter=2000)
model.fit(Xdev, ydev)
pint = model.predict_proba(Xint)[:, 1]
pext = model.predict_proba(Xext)[:, 1]

# ---------------------------------------------------------------- helpers
def fmt(v):
    return f"{v:.2f}"


def ci_str(vals):
    return f"[{fmt(vals[0])}, {fmt(vals[1])}]"


def auc_ci(y, p, n_boot=1000):
    vals = []
    for _ in range(n_boot):
        ii = rng.integers(0, len(y), len(y))
        if len(np.unique(y[ii])) < 2:
            continue
        vals.append(roc_auc_score(y[ii], p[ii]))
    return tuple(np.quantile(vals, [0.025, 0.975]))


def ap_ci(y, p, n_boot=1000):
    vals = []
    for _ in range(n_boot):
        ii = rng.integers(0, len(y), len(y))
        if len(np.unique(y[ii])) < 2:
            continue
        vals.append(average_precision_score(y[ii], p[ii]))
    return tuple(np.quantile(vals, [0.025, 0.975]))


def roc_band(y, p, n_boot=400, grid=101):
    fg = np.linspace(0, 1, grid)
    tprs = []
    for _ in range(n_boot):
        ii = rng.integers(0, len(y), len(y))
        if len(np.unique(y[ii])) < 2:
            continue
        f, t, _ = roc_curve(y[ii], p[ii])
        tprs.append(np.interp(fg, f, t))
    T = np.asarray(tprs)
    return fg, T.mean(0), np.quantile(T, 0.025, 0), np.quantile(T, 0.975, 0)


def pr_band(y, p, n_boot=300, grid=101):
    rg = np.linspace(0, 1, grid)
    prs = []
    for _ in range(n_boot):
        ii = rng.integers(0, len(y), len(y))
        if len(np.unique(y[ii])) < 2:
            continue
        r_, pr_, _ = precision_recall_curve(y[ii], p[ii])
        prs.append(np.interp(rg, r_, pr_))
    P = np.asarray(prs)
    return rg, P.mean(0), np.quantile(P, 0.025, 0), np.quantile(P, 0.975, 0)


def platt(z, a, b):
    return 1.0 / (1.0 + np.exp(-(a + b * z)))


def cal_stats(y, p):
    z = np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        popt, _ = curve_fit(platt, z, y, p0=[0.0, 1.0], maxfev=100000)
    slope, intercept = popt[1], -popt[0] / popt[1]
    err2 = (y - p) ** 2
    brier = float(np.mean(err2))
    bci = fc.bootstrap_ci(rng, err2, stat=np.mean, n_boot=800)
    sl, ic = [], []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for _ in range(300):
            ii = rng.integers(0, len(y), len(y))
            try:
                pa, _ = curve_fit(platt, z[ii], y[ii], p0=[0.0, 1.0], maxfev=5000)
                sl.append(pa[1])
                ic.append(-pa[0] / pa[1])
            except Exception:
                pass
    sl, ic = np.array(sl), np.array(ic)
    sci = tuple(np.quantile(sl, [0.025, 0.975]))
    ici = tuple(np.quantile(ic, [0.025, 0.975]))
    return slope, intercept, sci, ici, brier, bci


fig, axs = fc.make_canvas(180, 160, 3, 2)
axA, axB, axC = axs[0, 0], axs[0, 1], axs[1, 0]
axD, axE, axF = axs[1, 1], axs[2, 0], axs[2, 1]

# ================================================================ A cohort
fc.add_panel_label(axA, "A")
names = ["Development", "Internal validation", "External validation"]
ns = np.array([600, 300, 400], dtype=float)
prev = np.array([ydev.mean(), yint.mean(), yext.mean()])
miss = np.array([missdev.mean(), missint.mean(), missext.mean()])
fc.lollipop(axA, names, ns, xlabel="Sample size (n)")
order = np.argsort(ns)
ns_s, prev_s, miss_s = ns[order], prev[order], miss[order]
for i, (n_, pr_, ms_) in enumerate(zip(ns_s, prev_s, miss_s)):
    axA.text(n_ * 0.5, i, f"n = {int(n_)}  |  events {pr_ * 100:.1f}%",
             ha="center", va="center", fontsize=5.8, color="#3F3F3F")
xpos = ns_s * 1.08
axA2 = axA.twiny()
axA2.scatter(xpos, np.arange(3), s=13, color="#8A8A8A", zorder=5)
axA2.set_xlim(xpos.min() - 40, xpos.max() + 40)
axA2.set_xticks(xpos)
axA2.set_xticklabels([f"{m * 100:.1f}%" for m in miss_s], fontsize=5.5)
axA2.set_xlabel("Missing rate", fontsize=6.0)
axA.set_xlim(-120, ns.max() * 1.12)
axA.set_title("Cohort overview (n = 1300)", fontsize=7.0)

axFl = axA.inset_axes([0.03, 0.02, 0.94, 0.30])
xf = [0.16, 0.50, 0.84]
txts = ["Development\nn = 600\ntrain + CV", "Internal validation\nn = 300\ntuning",
        "External validation\nn = 400\nheld-out"]
for x_, t_ in zip(xf, txts):
    fc.flow_box(axFl, x_, 0.55, 0.28, 0.44, t_, fc="#F2F4F8", ec="#5B6770", fs=5.3)
for x0_, x1_ in [(0.295, 0.365), (0.635, 0.705)]:
    axFl.annotate("", xy=(x1_, 0.55), xytext=(x0_, 0.55), xycoords=axFl.transAxes,
                  textcoords=axFl.transAxes,
                  arrowprops=dict(arrowstyle="-|>", color="#5B6770", lw=1.0))
axFl.set_xlim(0, 1)
axFl.set_ylim(0, 1)
axFl.axis("off")

# ================================================================ B ROC & PR
fc.add_panel_label(axB, "B")
axR = axB.inset_axes([0.02, 0.08, 0.50, 0.80])
axP = axB.inset_axes([0.55, 0.08, 0.43, 0.80])
c_int, c_ext = "#0072B2", "#E69F00"

for ax_ in (axR, axP):
    ax_.set_title("", fontsize=6.5)
    ax_.tick_params(labelsize=5.5)
axR.set_title("ROC", fontsize=6.5)
axP.set_title("Precision-recall", fontsize=6.5)

fg, tm, tl_, th_ = roc_band(yint, pint)
axR.plot(fg, tm, color=c_int, lw=1.4, label="Internal (n=300)")
axR.fill_between(fg, tl_, th_, color=c_int, alpha=0.15, lw=0)
fg, tm, tl_, th_ = roc_band(yext, pext)
axR.plot(fg, tm, color=c_ext, lw=1.4, label="External (n=400)")
axR.fill_between(fg, tl_, th_, color=c_ext, alpha=0.15, lw=0)
axR.plot([0, 1], [0, 1], ls="--", c="#8A8A8A", lw=0.8)
axR.set_xlim(0, 1)
axR.set_ylim(0, 1)
axR.set_xlabel("1 − Specificity", fontsize=6.5)
axR.set_ylabel("Sensitivity", fontsize=6.5)
axR.legend(fontsize=5.2, loc="lower right")

rg, pm, pl_, ph_ = pr_band(yint, pint)
axP.plot(rg, pm, color=c_int, lw=1.4)
axP.fill_between(rg, pl_, ph_, color=c_int, alpha=0.15, lw=0)
rg, pm, pl_, ph_ = pr_band(yext, pext)
axP.plot(rg, pm, color=c_ext, lw=1.4)
axP.fill_between(rg, pl_, ph_, color=c_ext, alpha=0.15, lw=0)
axP.axhline((yint.sum() + yext.sum()) / 700.0, ls="--", c="#8A8A8A", lw=0.8)
axP.set_xlim(0, 1)
axP.set_ylim(0, 1)
axP.set_xlabel("Recall", fontsize=6.5)
axP.set_ylabel("Precision", fontsize=6.5)

a_i, ci_i = roc_auc_score(yint, pint), auc_ci(yint, pint)
a_e, ci_e = roc_auc_score(yext, pext), auc_ci(yext, pext)
ap_i, cpi_i = average_precision_score(yint, pint), ap_ci(yint, pint)
ap_e, cpi_e = average_precision_score(yext, pext), ap_ci(yext, pext)
axR.text(0.02, 1.0, f"AUC int {fmt(a_i)} {ci_str(ci_i)}\n"
                     f"AUC ext {fmt(a_e)} {ci_str(ci_e)}",
         transform=axR.transAxes, va="top", fontsize=5.5)
axP.text(0.02, 1.0, f"AP int {fmt(ap_i)} {ci_str(cpi_i)}\n"
                    f"AP ext {fmt(ap_e)} {ci_str(cpi_e)}",
         transform=axP.transAxes, va="top", fontsize=5.5)
axB.text(0.5, -0.02, "ROC/PR on internal + external only (development excluded)",
         transform=axB.transAxes, ha="center", va="top", fontsize=5.3, color="#666666")

# ================================================================ C calibration
fc.add_panel_label(axC, "C")
axC.plot([0, 1], [0, 1], ls="--", c="#8A8A8A", lw=0.9, label="Ideal")
for y_, p_, c_, lab_ in [(yint, pint, c_int, "Internal"),
                         (yext, pext, c_ext, "External")]:
    xb, yb, nb = fc.calibration_bins(y_, p_, n_bins=8)
    axC.plot(xb, yb, "-o", color=c_, ms=3.2, lw=0.8, label=lab_, zorder=3)
axC.set_xlim(0, 1)
axC.set_ylim(0, 1)
axC.set_xlabel("Predicted probability")
axC.set_ylabel("Observed proportion")
axC.legend(fontsize=5.5, loc="lower right")

s_i, ic_i, sci_i, ici_i, b_i, bci_i = cal_stats(yint, pint)
s_e, ic_e, sci_e, ici_e, b_e, bci_e = cal_stats(yext, pext)
stats_txt = (f"Internal  slope {fmt(s_i)} {ci_str(sci_i)}  "
             f"intercept {fmt(ic_i)} {ci_str(ici_i)}  "
             f"Brier {fmt(b_i)} {ci_str(bci_i)}\n"
             f"External  slope {fmt(s_e)} {ci_str(sci_e)}  "
             f"intercept {fmt(ic_e)} {ci_str(ici_e)}  "
             f"Brier {fmt(b_e)} {ci_str(bci_e)}")
axC.text(0.02, 1.0, stats_txt, transform=axC.transAxes, va="top",
         fontsize=5.4, color="#333333")

axH = axC.inset_axes([0.46, 0.55, 0.52, 0.42])
axH.hist(pint, bins=18, density=True, histtype="stepfilled", color=c_int,
         alpha=0.35, lw=0)
axH.hist(pext, bins=18, density=True, histtype="stepfilled", color=c_ext,
         alpha=0.35, lw=0)
axH.hist(pint, bins=18, density=True, histtype="step", color=c_int, lw=0.7)
axH.hist(pext, bins=18, density=True, histtype="step", color=c_ext, lw=0.7)
axH.set_xticks([0, 0.5, 1])
axH.tick_params(labelsize=5.0)
axH.set_title("Predicted-risk distribution", fontsize=5.8)

# ================================================================ D decision curve
fc.add_panel_label(axD, "D")
th = np.linspace(0.0005, 0.995, 500)
prev_ext = yext.mean()
y2 = yext.astype(bool)
mask = pext[:, None] >= th[None, :]
tpr = mask[y2].mean(axis=0)
fpr = mask[~y2].mean(axis=0)
nb_m = tpr * prev_ext - fpr * (1 - prev_ext) * (th / (1 - th))
nb_all = prev_ext - (1 - prev_ext) * (th / (1 - th))
axD.axvspan(0.5, 1.0, color="#EDEDED", zorder=0)
axD.plot(th, nb_m, color="#0F4D92", lw=1.6, label="Model (external)")
axD.plot(th, nb_all, color=CB[0], lw=1.1, ls="--", label="Treat all")
axD.axhline(0.0, color="#8A8A8A", lw=1.0, label="Treat none")
axD.axvline(0.5, color="#9A9A9A", lw=0.8, ls=":")
axD.text(0.75, 0.05, "low clinical utility",
         transform=axD.transAxes, ha="center", va="bottom", fontsize=5.3,
         color="#8A8A8A")
axD.set_xlim(0, 1)
axD.set_ylim(-0.10, 0.50)
axD.set_xlabel("Threshold probability (risk cutoff)")
axD.set_ylabel("Net benefit")
axD.legend(fontsize=5.5, loc="upper right")
axD.set_title("Decision curve (external cohort)", fontsize=7.0)

# ================================================================ E subgroups
fc.add_panel_label(axE, "E")
subs = [
    ("Age < 65", mint["age"] < 65, mext["age"] < 65),
    ("Age ≥ 65", mint["age"] >= 65, mext["age"] >= 65),
    ("Female", mint["sex"] == 0, mext["sex"] == 0),
    ("Male", mint["sex"] == 1, mext["sex"] == 1),
    ("Stage I-II", mint["stage"] <= 2, mext["stage"] <= 2),
    ("Stage III", mint["stage"] == 3, mext["stage"] == 3),
    ("No comorbidity", mint["com"] == 0, mext["com"] == 0),
    ("Comorbidity", mint["com"] == 1, mext["com"] == 1),
]
ecog_int = rng.random(300) < 0.05
ecog_ext = rng.random(400) < 0.05
subs.append(("ECOG ≥ 2 (functional status)", ecog_int, ecog_ext))

labels, est, los, his = [], [], [], []
gray_idx = None
for k, (name, mi, me) in enumerate(subs):
    yi, pi, ye, pe = yint[mi], pint[mi], yext[me], pext[me]
    ei, ee = int(yi.sum()), int(ye.sum())
    if k == len(subs) - 1:
        gray_idx = len(labels)
    if ei < 8 or ee < 8 or len(np.unique(yi)) < 2 or len(np.unique(ye)) < 2:
        labels.append(f"{name}  †")
        est.append(float(roc_auc_score(yi, pi) - roc_auc_score(ye, pe)))
        los.append(np.nan)
        his.append(np.nan)
        continue
    diffs = []
    for _ in range(800):
        ii = rng.integers(0, len(yi), len(yi))
        ie = rng.integers(0, len(ye), len(ye))
        if len(np.unique(yi[ii])) < 2 or len(np.unique(ye[ie])) < 2:
            continue
        diffs.append(roc_auc_score(yi[ii], pi[ii]) - roc_auc_score(ye[ie], pe[ie]))
    d = np.asarray(diffs)
    labels.append(name)
    est.append(float(d.mean()))
    los.append(float(np.quantile(d, 0.025)))
    his.append(float(np.quantile(d, 0.975)))

fc.forest_plot(axE, labels, est, los, his, ref=0.0,
               unit="AUC difference (internal − external)")
axE.set_xlim(-0.62, 0.62)
if gray_idx is not None:
    y0 = len(labels) - 1 - gray_idx
    axE.plot([-0.30, 0.30], [y0, y0], color="#B8B8B8", lw=1.2,
             ls=(0, (3, 2)), zorder=2)
    axE.scatter([est[gray_idx]], [y0], s=16, color="#B8B8B8", zorder=4)
    axE.get_yticklabels()[gray_idx].set_color("#8A8A8A")
axE.text(0.01, 0.985, f"Events: internal {int(yint.sum())} / external {int(yext.sum())}",
         transform=axE.transAxes, va="top", fontsize=5.3, color="#666666")
axE.text(0.5, -0.32, "Overlapping CIs ≠ equivalence   ·   † < 8 events in a cohort "
                     "(estimate unstable)",
         transform=axE.transAxes, ha="center", va="top", fontsize=5.0,
         color="#666666")
axE.set_title("Subgroup robustness (internal vs external)", fontsize=7.0)

# ================================================================ F errors
fc.add_panel_label(axF, "F")
Xpool = np.vstack([Xint, Xext])
ypool = np.concatenate([yint, yext])
ppool = np.concatenate([pint, pext])
ypb = ypool.astype(bool)
pred = ppool >= 0.5
err = pred != ypb
fp = err & ~ypb
fn = err & ypb

with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    emb = TSNE(n_components=2, init="pca", perplexity=30, random_state=2025,
               max_iter=800).fit_transform(Xpool)

axTs = axF.inset_axes([0.02, 0.08, 0.50, 0.80])
axSw = axF.inset_axes([0.55, 0.10, 0.43, 0.78])
axTs.scatter(emb[~err, 0], emb[~err, 1], s=2.5, c="#9A9A9A", lw=0, alpha=0.55,
             rasterized=True, zorder=2)
axTs.scatter(emb[fp, 0], emb[fp, 1], s=3.5, c=CB[0], lw=0, alpha=0.85,
             rasterized=True, zorder=3)
axTs.scatter(emb[fn, 0], emb[fn, 1], s=3.5, c="#0072B2", lw=0, alpha=0.85,
             rasterized=True, zorder=3)
if int(err.sum()) > 10:
    d2 = cdist(emb[err], emb[err])
    nbr = (d2 < 6.0).sum(axis=1)
    ck = int(np.argmax(nbr))
    cx, cy = emb[err][ck]
    axTs.add_patch(Circle((cx, cy), 6.0, fc="none", ec="#B64342", lw=1.1,
                          ls=(0, (3, 2)), zorder=5))
    axTs.annotate("error cluster", (cx, cy), xytext=(cx - 4, cy + 11),
                  fontsize=5.2, color="#B64342",
                  arrowprops=dict(arrowstyle="-", lw=0.6, color="#B64342"))
axTs.set_xticks([])
axTs.set_yticks([])
for sp_ in axTs.spines.values():
    sp_.set_visible(False)
n_c = int((~err).sum())
axTs.legend(handles=[
    Line2D([], [], marker="o", ls="", ms=3, color="#9A9A9A", label=f"Correct ({n_c})"),
    Line2D([], [], marker="o", ls="", ms=3, color=CB[0], label=f"FP ({int(fp.sum())})"),
    Line2D([], [], marker="o", ls="", ms=3, color="#0072B2", label=f"FN ({int(fn.sum())})"),
], fontsize=5.0, loc="lower right", frameon=False)
axTs.set_title("t-SNE (internal + external, n = 700)", fontsize=6.0)

shap = (Xext - Xext.mean(0)) * model.coef_[0] * (pext * (1 - pext))[:, None]
fnames = ["Age", "BMI", "SBP", "Glucose", "Albumin", "CRP", "eGFR", "WBC"]
top6 = np.argsort(np.abs(shap).mean(0))[::-1][:6]
fc.beeswarm(axSw, shap[:, top6], [fnames[i] for i in top6], cmap="RdBu_r",
            s=2.2, alpha=0.8)
axSw.set_ylabel("SHAP value")
axSw.set_title("Top-6 attributions (external)", fontsize=6.0)
axF.text(0.5, -0.18, "Attributions ≠ causality",
         transform=axF.transAxes, ha="center", va="top", fontsize=5.3,
         color="#666666")
axF.set_title("Error structure", fontsize=7.0)

# ---------------------------------------------------------------- export
fc.save_fig(fig, OUT / "fig20_MLCalibration", dpi=300)
print("done")
