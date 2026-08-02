# -*- coding: utf-8 -*-
"""Fig 19: Source-resolved electrophysiology and connectivity (six-panel)."""
import sys
from pathlib import Path
sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle
from scipy import stats as sps
from scipy.ndimage import label as nd_label

fc.apply_style()
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
rng = np.random.default_rng(20251919)

N_SUB = 24
t = np.arange(-200, 601, 2)
nt = t.size
FREQS = np.arange(4, 41)
nf = FREQS.size
CONDS = ["Auditory", "Visual"]
CCOL = {c: fc.CB[i] for i, c in enumerate(CONDS)}
tcrit = sps.t.ppf(0.975, N_SUB - 1)

fig, axs = fc.make_canvas(180, 160, 3, 2)
for k in range(6):
    fc.add_panel_label(axs.ravel()[k], "ABCDEF"[k])

# ---------------------------------------------------------------- shared ERP
xy, eeg_names = fc.eeg_montage()

def chan_weights(focus, k):
    return np.exp(-((xy - np.asarray(focus)) ** 2).sum(axis=1) / k)

w_central = chan_weights((0.0, 0.02), 0.30)
w_aud = chan_weights((-0.48, 0.05), 0.28)
w_vis = chan_weights((0.02, -0.30), 0.20)
fc_sel = np.array([i for i, n in enumerate(eeg_names)
                   if n in ("F3", "F4", "C3", "C4", "Fz", "Cz")])

def gauss_erp(tt, t0, amp, tau):
    return amp * np.exp(-0.5 * ((tt - t0) / tau) ** 2)

PROTO = {
    "Auditory": [(100.0, -6.4, 26.0), (192.0, 3.1, 44.0), (40.0, 1.3, 70.0)],
    "Visual":   [(145.0, -7.0, 28.0), (238.0, 3.5, 46.0), (48.0, 1.1, 72.0)],
}
TOPO = {"Auditory": 0.85 * w_central + 0.95 * w_aud,
        "Visual": 0.80 * w_central + 1.00 * w_vis}

eeg = np.zeros((N_SUB, 2, len(eeg_names), nt))
base_gain = 1.0 + 0.40 * rng.standard_normal(N_SUB)
for s in range(N_SUB):
    for c in range(2):
        cond = CONDS[c]
        jit = rng.normal(0.0, 6.0)
        proto = np.zeros(nt)
        for t0, amp, tau in PROTO[cond]:
            proto += gauss_erp(t, t0 + jit, amp * base_gain[s], tau)
        topo = TOPO[cond] / TOPO[cond].max()
        noise = rng.normal(0.0, 0.35, (len(eeg_names), nt))
        eeg[s, c] = topo[:, None] * proto[None, :] + noise
eeg -= eeg[..., t <= 0].mean(axis=-1, keepdims=True)

# ------------------------------------------------------------------ panel A
axA = axs[0, 0]
av = eeg[:, :, fc_sel, :].mean(axis=2)
mA = av.mean(axis=0)
seA = av.std(axis=0, ddof=1) / np.sqrt(N_SUB)
for c in range(2):
    axA.plot(t, mA[c], color=CCOL[CONDS[c]], lw=1.4,
             label=f"{CONDS[c]} (n={N_SUB})")
    axA.fill_between(t, mA[c] - 1.96 * seA[c], mA[c] + 1.96 * seA[c],
                     color=CCOL[CONDS[c]], alpha=0.16, lw=0)

dA = av[:, 0] - av[:, 1]
tA = dA.mean(axis=0) / (dA.std(axis=0, ddof=1) / np.sqrt(N_SUB))
bA = np.abs(tA) > tcrit
labA, nclA = nd_label(bA)
csumA = {k: tA[labA == k].sum() for k in range(1, nclA + 1)}
nullA = []
for _ in range(2000):
    flip = rng.choice([-1, 1], N_SUB)
    tp = (dA * flip[:, None]).mean(axis=0)
    tp = tp / (dA.std(axis=0, ddof=1) / np.sqrt(N_SUB))
    b2, n2 = nd_label(np.abs(tp) > tcrit)
    nullA.append(max((abs(tp[b2 == k].sum()) for k in range(1, n2 + 1)),
                     default=0.0))
nullA = np.array(nullA)
sigA = np.zeros(nt, bool)
for k, cs in csumA.items():
    if (np.abs(nullA) >= abs(cs)).mean() < 0.05:
        sigA |= (labA == k)
seg = np.diff(np.r_[False, sigA, False])
for st, en in zip(np.where(seg == 1)[0], np.where(seg == -1)[0]):
    col = CCOL["Auditory"] if tA[st:en].mean() > 0 else CCOL["Visual"]
    axA.axvspan(t[st], t[en - 1], ymin=0.0, ymax=0.030, color=col, zorder=5)

axA.axvspan(-200, 0, color="#999999", alpha=0.07)
axA.axhline(0, color="#333333", lw=0.6)
axA.axvline(0, color="#333333", lw=0.8, ls="--")
axA.set_xlim(-200, 600)
axA.set_ylim(mA.max() + 0.6, mA.min() - 1.3)
axA.invert_yaxis()
ytop = axA.get_ylim()[0]
axA.annotate("", xy=(600, ytop), xytext=(0, ytop),
             arrowprops=dict(arrowstyle="<->", lw=0.8, color="#666666"))
axA.text(300, ytop, " analysis window ", ha="center", va="bottom",
         fontsize=5.5, color="#666666")
axA.text(0, ytop, " onset ", ha="left", va="bottom", fontsize=5.5,
         color="#444444")
axA.text(-100, axA.get_ylim()[1], "baseline", ha="center", va="top",
         fontsize=5.5, color="#666666")
axA.set_xlabel("Time from stimulus (ms)")
axA.set_ylabel("Amplitude (µV, negative up)")
axA.set_title("Sensor evoked potentials (frontocentral)", fontsize=7.0)
axA.legend(loc="upper right", fontsize=5.8, handlelength=1.6,
           borderaxespad=0.2)

# ------------------------------------------------------------------ panel B
axB = axs[0, 1]
FF, TT = np.meshgrid(FREQS, t, indexing="ij")

def g2d(amp, mf, sf, mt, st):
    return amp * np.exp(-0.5 * ((FF - mf) / sf) ** 2 - 0.5 * ((TT - mt) / st) ** 2)

tf = np.zeros((N_SUB, nf, nt))
for s in range(N_SUB):
    base_tf = (g2d(10.0, 6.0, 1.8, 110.0, 45.0) + g2d(-13.0, 10.0, 2.2, 260.0, 95.0)
               + g2d(6.5, 20.0, 5.0, 60.0, 40.0) + g2d(5.0, 33.0, 4.0, 330.0, 60.0))
    tf[s] = base_tf * (1.0 + 0.25 * rng.standard_normal()) + rng.normal(0.0, 3.2, (nf, nt))
tf_mean = tf.mean(axis=0)
tB = tf_mean / (tf.std(axis=0, ddof=1) / np.sqrt(N_SUB))
bB = np.abs(tB) > tcrit
labB, nclB = nd_label(bB)
csumB = {k: (tB[labB == k] ** 2).sum() for k in range(1, nclB + 1)}
nullB = []
for _ in range(500):
    flip = rng.choice([-1, 1], N_SUB)
    tp = (tf * flip[:, None, None]).mean(axis=0)
    tp = tp / (tf.std(axis=0, ddof=1) / np.sqrt(N_SUB))
    b2, n2 = nd_label(np.abs(tp) > tcrit)
    nullB.append(max(((tp[b2 == k] ** 2).sum() for k in range(1, n2 + 1)),
                     default=0.0))
nullB = np.array(nullB)
sigB = np.zeros((nf, nt), bool)
for k, cs in csumB.items():
    if (nullB >= cs).mean() < 0.05:
        sigB |= (labB == k)

vmaxB = np.nanpercentile(np.abs(tf_mean), 97)
imB = axB.imshow(tf_mean, cmap="RdBu_r", vmin=-vmaxB, vmax=vmaxB,
                 extent=[-200, 600, 4, 40], origin="lower", aspect="auto",
                 interpolation="bilinear")
fc.colorbar(fig, imB, ax=axB, label="% change from baseline")
axB.contour(t, FREQS, sigB.astype(float), levels=[0.5], colors="white",
            linewidths=0.9)
for f0, lab in [(8, "θ (4–8)"), (12, "α (8–12)"), (30, "β (13–30)")]:
    axB.axhline(f0, color="#666666", lw=0.7, ls="--")
    axB.text(585, f0, lab, fontsize=5.5, ha="right", va="center",
             color="#333333")
axB.axvline(0, color="#333333", lw=0.8, ls=":")
axB.axvspan(-200, 0, color="#CCCCCC", alpha=0.10)
axB.set_xlim(-218, 600)
axB.set_ylim(4, 40)
axB.set_xlabel("Time from stimulus (ms)")
axB.set_ylabel("Frequency (Hz)")
axB.set_title("Time–frequency power (Auditory)", fontsize=7.0)

# ------------------------------------------------------------------ panel C
axC = axs[1, 0]
shape = (60, 72, 64)
brain = fc.make_brain_mask(shape)
src = fc.gaussian_blobs(shape, [(18, 36, 30), (21, 33, 33)], [0.95, 0.80],
                        [6.0, 5.5])
src -= fc.gaussian_blobs(shape, [(44, 36, 30), (47, 33, 28)], [0.90, 0.70],
                         [5.5, 5.0])
vmaxC = np.abs(src).max() * 0.85
axC.set_title("Source maps (Vis − Aud): dSPM, 120–180 ms, FWE P<0.05",
              fontsize=7.0)
axC.axis("off")

insets = [axC.inset_axes([0.02, 0.30, 0.30, 0.38]),
          axC.inset_axes([0.35, 0.30, 0.30, 0.38]),
          axC.inset_axes([0.68, 0.30, 0.30, 0.38])]
for iax, view, nm in zip(insets, ["sagittal", "coronal", "axial"],
                         ["Sagittal", "Coronal", "Axial"]):
    fc.glass_brain(iax, src, brain, view=view, cmap="RdBu_r",
                   vmin=-vmaxC, vmax=vmaxC)
    iax.set_title(nm, fontsize=6.0)
    for sp in iax.spines.values():
        sp.set_visible(False)

def mip(v, m, view):
    with np.errstate(invalid="ignore"):
        v = np.where(np.where(m, v, np.nan), 0.0, -np.inf)
    if view == "sagittal":
        return np.max(v, axis=2), np.any(m, axis=2)
    if view == "coronal":
        return np.max(v, axis=1), np.any(m, axis=1)
    return np.max(v, axis=0), np.any(m, axis=0)

axW = axC.inset_axes([0.10, 0.02, 0.80, 0.26])
comps = []
for view in ["sagittal", "coronal", "axial"]:
    p, m2 = mip(src, brain, view)
    p = np.where(m2, p, np.nan)
    comps.append(np.vstack([p, np.full((72 - p.shape[0], p.shape[1]), np.nan)]))
gap = np.full((72, 4), np.nan)
whole = np.hstack([comps[0], gap, comps[1], gap, comps[2]])
imW = axW.imshow(whole, cmap="RdBu_r", vmin=-vmaxC, vmax=vmaxC,
                 origin="lower", aspect="auto", interpolation="bilinear")
imW.cmap.set_bad("white")
axW.set_title("Whole-brain MIP (S / C / A)", fontsize=6.0)
for xc, let in [(31.5, "S"), (99.5, "C"), (167.5, "A")]:
    axW.text(xc, 72.0, let, fontsize=6.0, ha="center", va="top",
             fontweight="bold", color="#222222")
axW.set_xticks([])
axW.set_yticks([])
for sp in axW.spines.values():
    sp.set_visible(False)
axW.text(100, -2.5, "MIP = max intensity projection", fontsize=4.8,
         ha="center", va="top", color="#666666")

imC = insets[0].images[0]
fc.colorbar(fig, imC, ax=axC, label="dSPM (a.u.)")

# ------------------------------------------------------------------ panel D
axD = axs[1, 1]
roi_names = ["Auditory cortex", "Visual cortex", "Motor (control)"]
roi_w = [chan_weights((-0.50, 0.08), 0.25), chan_weights((0.0, -0.30), 0.18),
         chan_weights((0.35, 0.30), 0.20)]
roi_gain = np.array([[1.35, 0.55], [0.50, 1.30], [0.85, 0.88]])
roi_ls = ["-", "--", ":"]
roi_col = ["#444444", "#777777", "#AAAAAA"]
tc = np.zeros((N_SUB, 3, 2, nt))
for r in range(3):
    w = roi_w[r] / roi_w[r].sum()
    for s in range(N_SUB):
        for c in range(2):
            tc[s, r, c] = (eeg[s, c] * w[:, None]).sum(axis=0) * roi_gain[r, c] \
                + rng.normal(0.0, 0.12, nt)

win = (t >= 100) & (t <= 180)
axD.axvspan(t[win][0], t[win][-1], color="#999999", alpha=0.10)
axD.axhline(0, color="#333333", lw=0.6)
for r in range(3):
    for c in range(2):
        mD = tc[:, r, c].mean(axis=0)
        seD = tc[:, r, c].std(axis=0, ddof=1) / np.sqrt(N_SUB)
        axD.plot(t, mD, color=CCOL[CONDS[c]], ls=roi_ls[r], lw=1.2)
        axD.fill_between(t, mD - 1.96 * seD, mD + 1.96 * seD,
                         color=CCOL[CONDS[c]], alpha=0.08, lw=0)
etxt = []
for r in range(3):
    diffw = tc[:, r, 0, win].mean(axis=1) - tc[:, r, 1, win].mean(axis=1)
    d = diffw.mean() / diffw.std(ddof=1)
    se_d = np.sqrt(1.0 / N_SUB + d ** 2 / (2 * (N_SUB - 1)))
    etxt.append(f"{roi_names[r]}: d = {d:.2f} [{d - 1.96 * se_d:.2f}, "
                f"{d + 1.96 * se_d:.2f}]")
for i, s in enumerate(etxt):
    axD.text(0.985, 0.96 - 0.14 * i, s, transform=axD.transAxes, ha="right",
             va="top", fontsize=5.2, color="#333333")
axD.text(100, axD.get_ylim()[1] - 0.05, "effect window 100–180 ms",
         ha="center", va="top", fontsize=5.3, color="#666666")
axD.set_xlim(-200, 600)
axD.set_xlabel("Time from stimulus (ms)")
axD.set_ylabel("Source amplitude (a.u.)")
axD.set_title("ROI time courses (source level)", fontsize=7.0)
handles = [Line2D([0], [0], color=CCOL[c], lw=1.4, label=c)
           for c in CONDS]
handles += [Line2D([0], [0], color="#555555", ls=roi_ls[r],
                   label=roi_names[r]) for r in range(3)]
axD.legend(handles=handles, loc="lower left", fontsize=5.6,
           handlelength=1.7, ncol=2, borderaxespad=0.2)

# ------------------------------------------------------------------ panel E
axE = axs[2, 0]
node_names = ["A1-L", "A1-R", "STG", "MTG", "V1-L", "V1-R", "V5", "IFG"]
net_id = np.array([0, 0, 0, 2, 1, 1, 1, 2])
net_col = {0: CCOL["Auditory"], 1: CCOL["Visual"], 2: fc.CB[3]}
pos = {0: (-1.25, -0.42), 1: (-0.72, 0.22), 2: (-1.38, 0.34),
       3: (-0.28, 1.20), 4: (1.25, -0.42), 5: (0.72, 0.22),
       6: (1.38, 0.34), 7: (0.28, 1.20)}
mu_aud = np.zeros((8, 8))
mu_vis = np.zeros((8, 8))
for i, j in [(0, 1), (0, 2), (1, 2)]:
    mu_aud[i, j] = mu_aud[j, i] = 1.05
    mu_vis[i, j] = mu_vis[j, i] = 0.35
for i, j in [(4, 5), (4, 6), (5, 6)]:
    mu_aud[i, j] = mu_aud[j, i] = 0.30
    mu_vis[i, j] = mu_vis[j, i] = 1.00
mu_aud[3, 7] = mu_aud[7, 3] = 0.50
mu_vis[3, 7] = mu_vis[7, 3] = 0.85
mu_aud[3, 2] = mu_aud[2, 3] = 0.75
mu_vis[3, 2] = mu_vis[2, 3] = 0.40
mu_aud[7, 6] = mu_aud[6, 7] = 0.40
mu_vis[7, 6] = mu_vis[6, 7] = 0.70
for i, j in [(2, 4), (2, 5), (3, 6), (1, 5), (0, 4), (1, 4), (2, 7)]:
    mu_aud[i, j] = mu_aud[j, i] = mu_vis[i, j] = mu_vis[j, i] = 0.28
conn = np.zeros((2, N_SUB, 8, 8))
for s in range(N_SUB):
    for c, mu in enumerate([mu_aud, mu_vis]):
        a = mu + rng.normal(0.0, 0.30, (8, 8))
        a = (a + a.T) / 2
        np.fill_diagonal(a, 0.0)
        conn[c, s] = np.clip(a, 0.0, None)
Dmean = conn[1].mean(axis=0) - conn[0].mean(axis=0)
dvar = conn[1].std(axis=0, ddof=1) ** 2 / N_SUB \
    + conn[0].std(axis=0, ddof=1) ** 2 / N_SUB
tE = Dmean / np.sqrt(dvar + 1e-12)
sigE = (np.abs(tE) > tcrit)
for i in range(8):
    sigE[i, i] = False
str_i = np.abs(Dmean * sigE).sum(axis=1) / 2
sizes = 70 + 360 * str_i / (str_i.max() + 1e-9)
wmax = np.abs(Dmean[sigE]).max()

axE.set_title("Source connectivity (8 ROIs)", fontsize=7.0)
axE.text(0.02, 0.96, "Edges: significant condition difference (P<0.05); "
         "width ∝ |Δ|", transform=axE.transAxes, fontsize=5.3, ha="left",
         va="top", color="#555555")
for i in range(8):
    for j in range(i + 1, 8):
        if not sigE[i, j]:
            continue
        col = CCOL["Visual"] if Dmean[i, j] > 0 else CCOL["Auditory"]
        w = 0.6 + 2.6 * abs(Dmean[i, j]) / wmax
        axE.plot([pos[i][0], pos[j][0]], [pos[i][1], pos[j][1]],
                 color=col, lw=w, alpha=0.75, zorder=1)
for i in range(8):
    axE.scatter([pos[i][0]], [pos[i][1]], s=sizes[i], color=net_col[net_id[i]],
                zorder=3, edgecolor="white", linewidth=0.5)
    axE.text(pos[i][0], pos[i][1], node_names[i], ha="center", va="center",
             fontsize=4.8, fontweight="bold", color="white", zorder=4)
axE.set_xlim(-1.8, 1.8)
axE.set_ylim(-1.6, 1.75)
axE.set_aspect("equal")
axE.axis("off")
legE = [Line2D([0], [0], marker="o", ls="none", ms=6,
               color=net_col[k], label=n) for k, n in
        [(0, "Auditory network"), (1, "Visual network"),
         (2, "Frontoparietal")]]
axE.legend(handles=legE, loc="lower left", fontsize=5.5, borderaxespad=0.2,
           handlelength=1.0, ncol=3, bbox_to_anchor=(0.0, -0.02))

insE = axE.inset_axes([0.62, 0.62, 0.36, 0.36])
Dplt = np.where(sigE, Dmean, np.nan)
vmaxE = np.nanmax(np.abs(Dplt))
fc.matrix_heatmap(insE, Dplt, cmap="RdBu_r", vmin=-vmaxE, vmax=vmaxE,
                  row_labels=node_names, col_labels=node_names, tick_fs=4.0,
                  rot=90, cbar=True, cbar_label="Δ conn. (Vis−Aud)")

# ------------------------------------------------------------------ panel F
axF = axs[2, 1]
z = rng.normal(0, 1, N_SUB)
x_src = 0.6 + 0.35 * z + rng.normal(0, 0.12, N_SUB)
y_beh = 1.55 - 0.62 * z + rng.normal(0, 0.50, N_SUB)
y_beh[7] = y_beh[7] - 0.55
x_src[7] = x_src[7] + 0.95

r_pear, p_pear = sps.pearsonr(x_src, y_beh)
zr = np.arctanh(np.clip(r_pear, -0.999, 0.999))
se_z = 1.0 / np.sqrt(N_SUB - 3)
r_ci = (np.tanh(zr - 1.96 * se_z), np.tanh(zr + 1.96 * se_z))

try:
    import statsmodels.api as sm
    X = sm.add_constant(x_src)
    rlm = sm.RLM(y_beh, X, M=sm.robust.norms.HuberT()).fit()
    slope, inter = rlm.params[1], rlm.params[0]
    boot = np.empty(1500)
    for b in range(1500):
        idx = rng.integers(0, N_SUB, N_SUB)
        fb = sm.RLM(y_beh[idx], X[idx],
                    M=sm.robust.norms.HuberT()).fit()
        boot[b] = fb.params[1]
    s_ci = np.quantile(boot, [0.025, 0.975])
    ci_ok = True
except Exception:
    from sklearn.linear_model import HuberRegressor
    hu = HuberRegressor(max_iter=5000).fit(x_src[:, None], y_beh)
    slope, inter = hu.coef_[0], hu.intercept_
    s_ci = (slope, slope)
    ci_ok = False

try:
    ols = sm.OLS(y_beh, X).fit()
    cooks = ols.get_influence().cooks_distance[0]
except Exception:
    cooks = np.zeros(N_SUB)
infl_idx = np.where(cooks > 4.0 / N_SUB)[0]

xg = np.linspace(x_src.min() - 0.15, x_src.max() + 0.15, 100)
axF.scatter(x_src, y_beh, s=16, color="#4C6E91", lw=0.3,
            edgecolor="white", zorder=3, rasterized=True)
axF.plot(xg, inter + slope * xg, color="#222222", lw=1.5, zorder=4)
boot_lines = np.zeros((len(xg), 200))
for b in range(200):
    idx = rng.integers(0, N_SUB, N_SUB)
    if ci_ok:
        fb = sm.RLM(y_beh[idx], X[idx], M=sm.robust.norms.HuberT()).fit()
        boot_lines[:, b] = fb.params[0] + fb.params[1] * xg
    else:
        fh = HuberRegressor(max_iter=5000).fit(x_src[idx, None], y_beh[idx])
        boot_lines[:, b] = fh.intercept_ + fh.coef_[0] * xg
lo, hi = np.percentile(boot_lines, [2.5, 97.5], axis=1)
axF.fill_between(xg, lo, hi, color="#222222", alpha=0.10, lw=0, zorder=2)
for i in infl_idx:
    axF.add_patch(Circle((x_src[i], y_beh[i]), 0.16, fill=False,
                         ls=(0, (3, 2)), ec="#999999", lw=0.9, zorder=5))
axF.annotate("high influence\n(retained)", (x_src[infl_idx[0]],
             y_beh[infl_idx[0]]), fontsize=5.0, color="#666666",
             xytext=(x_src[infl_idx[0]] - 0.05, y_beh[infl_idx[0]] - 0.55),
             ha="center", va="top",
             arrowprops=dict(arrowstyle="->", lw=0.6,
                             color="#999999"))
pfmt = "P < 0.001" if p_pear < 0.001 else f"P = {p_pear:.3f}"
if ci_ok:
    s_txt = (f"robust slope β = {slope:.2f} [{s_ci[0]:.2f}, {s_ci[1]:.2f}] "
             "(Huber)")
else:
    s_txt = f"robust slope β = {slope:.2f}"
txt = (f"r = {r_pear:.2f}, 95% CI [{r_ci[0]:.2f}, {r_ci[1]:.2f}]\n"
       f"n = {N_SUB}, {pfmt}\n{s_txt}")
axF.text(0.03, 0.97, txt, transform=axF.transAxes, ha="left", va="top",
         fontsize=5.8, color="#222222")
axF.set_xlabel("Occipital source amplitude (dSPM, a.u.)")
axF.set_ylabel("Behavioral score (d′)")
axF.set_title("Brain–behavior association", fontsize=7.0)

fc.save_fig(fig, OUT / "fig19_SourceElectrophysiology", dpi=300)
print("saved fig19")
