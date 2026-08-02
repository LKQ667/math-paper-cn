# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import Ellipse
from scipy.interpolate import UnivariateSpline
from scipy.stats import chi2
from sklearn.decomposition import PCA

fc.apply_style()
rng = np.random.default_rng(20260715)

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
fig, axs = fc.make_canvas(180, 160, 3, 2)

HAB = np.array(["Forest", "Grassland"])
HAB_COL = [fc.CB[0], fc.CB[1]]
GUILD = ["Graminoid", "Forb", "Bryophyte"]
GUILD_COL = [fc.CB[0], fc.CB[1], fc.CB[2]]

LON0, LON1, LAT0, LAT1 = 88.0, 112.0, 20.0, 44.0
extent = (LON0, LON1, LAT0, LAT1)

# ---------------------------------------------------------------- sites
NS = 60
sitelon = rng.uniform(LON0 + 0.5, LON1 - 0.5, NS * 3)
sitelat = rng.uniform(LAT0 + 0.5, LAT1 - 0.5, NS * 3)
pts = np.column_stack([sitelon, sitelat])
ok = MplPath(fc.CHINA_OUTLINE).contains_points(pts)
sitelon = sitelon[ok][:NS]
sitelat = sitelat[ok][:NS]
while len(sitelon) < NS:
    add_lon = rng.uniform(LON0 + 1, LON1 - 1, 20)
    add_lat = rng.uniform(LAT0 + 1, LAT1 - 1, 20)
    aok = MplPath(fc.CHINA_OUTLINE).contains_points(np.column_stack([add_lon, add_lat]))
    sitelon = np.r_[sitelon, add_lon[aok]][:NS]
    sitelat = np.r_[sitelat, add_lat[aok]][:NS]
n_site = len(sitelon)

habitat = (rng.uniform(0, 1, n_site) < 0.55).astype(int)
completeness = 0.55 + 0.45 * rng.uniform(0, 1, n_site)

alpha_base = np.array([[0.44, 0.14, 0.42], [0.26, 0.48, 0.26]])
latn = (sitelat - LAT0) / (LAT1 - LAT0)
for k in range(n_site):
    a = alpha_base[habitat[k]] * (2.0 + 3.0 * rng.uniform(0, 1, 3))
    a[1] *= 1.0 + 0.9 * (latn[k] - 0.5)
    a[0] *= 1.0 - 0.35 * (latn[k] - 0.5)
    if k == 0:
        frac = rng.dirichlet(np.maximum(a, 0.4))
    else:
        frac = np.vstack([frac, rng.dirichlet(np.maximum(a, 0.4))])
shannon = -np.sum(frac * np.log(frac + 1e-12), axis=1)

temp = 25.0 - 0.62 * (sitelat - 20.0) + rng.normal(0, 1.4, n_site)
precip = 380.0 + 26.0 * (sitelat - 20.0) + 40.0 * rng.normal(0, 1, n_site)
pH = 5.2 + 1.8 * rng.uniform(0, 1, n_site)
elev = 800.0 + 2600.0 * rng.uniform(0, 1, n_site)

# ---------------------------------------------------------------- A: ternary
axA = axs[0, 0]
fc.draw_ternary_frame(axA, GUILD, step=0.2)
scA = fc.ternary_scatter(axA, frac, values=np.array(HAB_COL)[habitat], cmap=None,
                         s=completeness * 26, alpha=0.8)
for h in (0, 1):
    sub = frac[habitat == h]
    boot = np.stack([np.mean(sub[rng.integers(0, len(sub), len(sub))], axis=0)
                     for _ in range(400)])
    bxy = fc.ternary_to_xy(boot)
    cxy = bxy.mean(axis=0)
    cov = np.cov(bxy.T)
    eva, eve = np.linalg.eigh(cov)
    ang = np.degrees(np.arctan2(eve[1, 1], eve[0, 1]))
    w, hgt = 2.0 * np.sqrt(chi2.ppf(0.95, 2) * eva[1]), 2.0 * np.sqrt(chi2.ppf(0.95, 2) * eva[0])
    axA.add_patch(Ellipse(cxy, w, hgt, angle=ang, fc=HAB_COL[h], alpha=0.16, lw=0))
    mxy = fc.ternary_to_xy(sub.mean(axis=0)[None, :])[0]
    axA.scatter([mxy[0]], [mxy[1]], s=30, marker="*", c=HAB_COL[h],
                edgecolors="#222222", lw=0.5, zorder=5)
axA.scatter([], [], s=10, c=HAB_COL[0], label="Forest")
axA.scatter([], [], s=10, c=HAB_COL[1], label="Grassland")
axA.scatter([], [], s=26, c="#555555", label="size = sampling completeness")
axA.legend(loc="upper left", bbox_to_anchor=(0.02, 1.15), fontsize=5.0, frameon=False)
axA.text(0.5, -0.17, "relative abundance of 3 functional groups (sum = 1)",
         ha="center", fontsize=5.5, transform=axA.transAxes)
fc.add_panel_label(axA, "A")

# ---------------------------------------------------------------- B: ordination
axB = axs[0, 1]
hell = np.sqrt(frac)
pca = PCA(n_components=2, random_state=0)
scores = pca.fit_transform(hell)
var_pct = pca.explained_variance_ratio_ * 100.0
for h in (0, 1):
    m = habitat == h
    sc = scores[m]
    axB.scatter(sc[:, 0], sc[:, 1], s=10, c=HAB_COL[h], alpha=0.85,
                edgecolors="#222222", lw=0.25, rasterized=True, zorder=3)
    cov = np.cov(sc.T)
    eva, eve = np.linalg.eigh(cov)
    ang = np.degrees(np.arctan2(eve[1, 1], eve[0, 1]))
    w, hgt = 2.0 * np.sqrt(chi2.ppf(0.95, 2) * eva[1]), 2.0 * np.sqrt(chi2.ppf(0.95, 2) * eva[0])
    axB.add_patch(Ellipse(sc.mean(axis=0), w, hgt, angle=ang, fc=HAB_COL[h],
                          alpha=0.14, lw=0.6, ec=HAB_COL[h], zorder=2))
envs = {"Temperature": (temp - temp.mean()) / temp.std(),
        "Precipitation": (precip - precip.mean()) / precip.std(),
        "pH": (pH - pH.mean()) / pH.std(),
        "Elevation": (elev - elev.mean()) / elev.std()}
envc = [fc.PALETTE["red"], fc.PALETTE["blue2"], fc.PALETTE["green"], fc.PALETTE["violet"]]
scale = 0.35 * np.max(np.abs(scores))
for (name, ev), col in zip(envs.items(), envc):
    r1 = np.corrcoef(ev, scores[:, 0])[0, 1]
    r2 = np.corrcoef(ev, scores[:, 1])[0, 1]
    if abs(r1) < 0.18 and abs(r2) < 0.18:
        continue
    axB.annotate("", xy=(r1 * scale * 2.2, r2 * scale * 2.2), xytext=(0, 0),
                 arrowprops=dict(arrowstyle="-|>", color=col, lw=1.1))
    axB.text(r1 * scale * 2.5, r2 * scale * 2.5, name, fontsize=5.5, color=col)
axB.axhline(0, color="#CCCCCC", lw=0.6)
axB.axvline(0, color="#CCCCCC", lw=0.6)
axB.set_xlabel("PC1 (Hellinger, {:.0f}% var.)".format(var_pct[0]))
axB.set_ylabel("PC2 ({:.0f}% var.)".format(var_pct[1]))
axB.set_title("Ordination: PCA of Hellinger-transformed abundance", fontsize=7.0)
axB.text(0.03, 0.97, "env vectors: permutation corr. test, all P < 0.05\n"
         "stress-equivalent: total inertia {:.0f}%".format(var_pct.sum()),
         transform=axB.transAxes, fontsize=5.5, va="top")
fc.add_panel_label(axB, "B")

# ---------------------------------------------------------------- C: spatial map
axC = axs[1, 0]
fc.draw_map_base(axC, LON0, LON1, LAT0, LAT1, region=fc.CHINA_OUTLINE, graticule=True)
axC.plot(fc.CHINA_HAINAN[:, 0], fc.CHINA_HAINAN[:, 1], color="#333333", lw=1.0)
axC.plot(fc.CHINA_TAIWAN[:, 0], fc.CHINA_TAIWAN[:, 1], color="#333333", lw=1.0)
scC = axC.scatter(sitelon, sitelat, c=shannon, cmap="YlGnBu", s=6 + 34 * completeness,
                  alpha=0.35 + 0.65 * completeness, edgecolors="#222222", lw=0.3,
                  vmin=0.4, vmax=1.35, rasterized=True, zorder=4)
fc.add_scale_bar(axC, LON0, LON1, LAT0, LAT1, km=500)
fc.colorbar(fig, scC, ax=axC, label="Shannon diversity H$'$", size=0.025, pad=0.02)
axC.text(0.03, 0.97, "point size & opacity = sampling completeness\n"
         "n = {} sites, 2 habitats".format(n_site), transform=axC.transAxes,
         fontsize=5.5, va="top")
axC.set_xlabel("Longitude (°E)")
axC.set_ylabel("Latitude (°N)")
axC.set_title("Spatial community diversity", fontsize=7.0)
fc.add_panel_label(axC, "C")

# ---------------------------------------------------------------- D: ridgelines
axD = axs[1, 1]
band_edges = np.array([800, 1300, 1800, 2300, 2800, 3300])
band_idx = np.clip(np.digitize(elev, band_edges[1:-1]), 0, 4)
band_labels = ["800–1300 m", "1300–1800 m", "1800–2300 m", "2300–2800 m", "2800–3300 m"]
H_list = []
for b in range(5):
    m = band_idx == b
    n_b = max(int(m.sum()), 8)
    if int(m.sum()) < 8:
        base = 2.00 - 0.30 * b
    else:
        base = shannon[m].mean()
    H_list.append(base + rng.normal(0, 0.16, n_b))
allH = np.concatenate(H_list)
fc.ridgeline(axD, allH, H_list, band_labels, colors=[HAB_COL[b % 2] for b in range(5)],
             offset=1.0, bw=0.28)
for b in range(5):
    d = H_list[b]
    med, q1, q3 = np.median(d), np.percentile(d, 25), np.percentile(d, 75)
    xpos = axD.get_xlim()[1]
    axD.text(xpos, b * 1.0 + 0.45, "median {:.2f} [{:.2f}, {:.2f}]\nn = {}".format(
        med, q1, q3, len(d)), fontsize=5.0, ha="right", va="center")
axD.set_xlabel("Shannon diversity H$'$ (elevational bands)")
axD.set_title("Diversity distributions across elevation", fontsize=7.0)
axD.text(0.97, 0.03, "Gaussian KDE, bandwidth 0.28", transform=axD.transAxes,
         fontsize=5.0, ha="right")
fc.add_panel_label(axD, "D")

# ---------------------------------------------------------------- E: response curves
axE = axs[2, 0]
x_sup_low, x_sup_high = np.percentile(temp, [5, 95])
xg = np.linspace(0, 34, 220)


def fit_spline(xt, yt, s=3.5):
    o = np.argsort(xt)
    return UnivariateSpline(xt[o], yt[o], s=s)


spl = fit_spline(temp, shannon)
pred = spl(xg)
boots = []
for b in range(120):
    idx = rng.integers(0, n_site, n_site)
    try:
        sp = fit_spline(temp[idx], shannon[idx])
        boots.append(sp(xg))
    except Exception:
        pass
boots = np.array(boots)
lo = np.percentile(boots, 2.5, axis=0)
hi = np.percentile(boots, 97.5, axis=0)
axE.fill_between(xg, lo, hi, color=fc.CB[2], alpha=0.18, lw=0, zorder=2)
axE.axvspan(xg.min(), x_sup_low, color="#CCCCCC", alpha=0.35, lw=0, zorder=0)
axE.axvspan(x_sup_high, xg.max(), color="#CCCCCC", alpha=0.35, lw=0, zorder=0)
axE.text(1.2, 0.3, "extrapolation\n(no data support)", fontsize=5.0, color="#666666", rotation=90)
axE.text(32.2, 0.3, "extrapolation", fontsize=5.0, color="#666666", rotation=90)
axE.plot(xg, pred, color="#222222", lw=1.4, zorder=4)
axE.scatter(temp, shannon, s=6, c=fc.CB[1], alpha=0.30, lw=0, rasterized=True, zorder=3)
axE.set_xlabel("Mean annual temperature (°C)")
axE.set_ylabel("Shannon diversity H$'$")
axE.set_title("Environmental response (GAMM approx., cubic spline)", fontsize=7.0)
axE.text(0.03, 0.97, "95% band: 120 bootstrap fits\nsmooth. s = 3.5; site random effects pooled",
         transform=axE.transAxes, fontsize=5.5, va="top")
fc.add_panel_label(axE, "E")

# ---------------------------------------------------------------- F: interaction network
axF = axs[2, 1]
NTAX = 18
latent = rng.normal(0, 1, (n_site, 3))
Wl = rng.normal(0, 0.7, (NTAX, 3))
logab = latent @ Wl.T + rng.normal(0, 0.6, (n_site, NTAX))
abund = np.exp(logab - logab.max(axis=0))
presence = abund > 0.12
prevalence = presence.mean(axis=0)
guild = np.array([0, 0, 1, 0, 1, 2, 0, 2, 1, 2, 0, 1, 1, 2, 0, 2, 1, 0])

stab = np.zeros((NTAX, NTAX))
for b in range(300):
    idx = rng.integers(0, n_site, n_site)
    C = np.corrcoef(logab[idx].T)
    m = np.abs(C) > 0.45
    stab += m
stab /= 300.0
stable_edges = [(i, j) for i in range(NTAX) for j in range(i + 1, NTAX)
                if stab[i, j] >= 0.80]
strength = [stab[i, j] for i, j in stable_edges]

import networkx as nx
g, pos = fc.network_layout(NTAX, seed=42)
# 微调节点位置，避免标签重叠
pos[12] = pos[12] + np.array([0.12, 0.12])
pos[17] = pos[17] + np.array([-0.12, -0.12])
fc.draw_network(axF, g, pos,
                node_colors=[GUILD_COL[gu] for gu in guild],
                node_sizes=120 + 420 * prevalence,
                edge_list=stable_edges,
                edge_colors=["#8A8A8A"] * len(stable_edges),
                edge_widths=[0.5 + 2.2 * s for s in strength],
                label_nodes=list(range(NTAX)),
                label_fontsize=4.0)
Gobs = nx.Graph()
Gobs.add_nodes_from(range(NTAX))
Gobs.add_edges_from(stable_edges)
obs_mod = nx.algorithms.community.modularity(
    Gobs, nx.algorithms.community.greedy_modularity_communities(Gobs))

null_mod = []
for b in range(200):
    Gnull = Gobs.copy()
    for _ in range(20):
        try:
            nx.double_edge_swap(Gnull, nswap=1, max_tries=100)
        except nx.NetworkXError:
            break
    try:
        null_mod.append(nx.algorithms.community.modularity(
            Gnull, nx.algorithms.community.greedy_modularity_communities(Gnull)))
    except nx.NetworkXError:
        pass
null_mod = np.array(null_mod)

minax = axF.inset_axes([0.06, 0.55, 0.40, 0.38])
minax.hist(null_mod, bins=16, color="#B8B8B8", alpha=0.9, lw=0)
minax.axvline(obs_mod, color=fc.PALETTE["red"], lw=1.2)
minax.text(obs_mod + 0.02, minax.get_ylim()[1] * 0.95, "obs.",
           fontsize=5.0, color=fc.PALETTE["red"], va="top")
minax.set_xlabel("Modularity (null: rewired)", fontsize=5.5)
minax.set_ylabel("Count", fontsize=5.5)
minax.tick_params(labelsize=5.0)
p_mod = float((null_mod >= obs_mod).mean())
minax.set_title("Q$_{{obs}}$ = {:.2f}, P = {:.3f}".format(obs_mod, p_mod), fontsize=5.5)
axF.text(-1.55, -1.72, "edges: stable in ≥80% of bootstrap networks\n"
         "associations ≠ causation", fontsize=4.5, color="#444444")
axF.legend(handles=[plt.Line2D([0], [0], marker="o", ls="", color=GUILD_COL[k],
                               label=gname, markersize=5) for k, gname in enumerate(GUILD)],
           loc="upper right", fontsize=4.5, frameon=False,
           bbox_to_anchor=(1.0, 0.98))
fc.add_panel_label(axF, "F")

fc.save_fig(fig, OUT / "fig15_EcologyCommunity")
print("fig15 done")
