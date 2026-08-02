# -*- coding: utf-8 -*-
import sys
from pathlib import Path

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import Rectangle, FancyArrowPatch
from scipy.ndimage import gaussian_filter

fc.apply_style()
rng = np.random.default_rng(20240613)

OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
fig, axs = fc.make_canvas(180, 160, 3, 2)

LON0, LON1, LAT0, LAT1 = 88.0, 112.0, 20.0, 44.0
NX, NY = 121, 121
lon = np.linspace(LON0, LON1, NX)
lat = np.linspace(LAT0, LAT1, NY)
XL, YL = np.meshgrid(lon, lat)

extent = (LON0, LON1, LAT0, LAT1)

in_region = (
    MplPath(fc.CHINA_OUTLINE).contains_points(np.column_stack([XL.ravel(), YL.ravel()]))
    | MplPath(fc.CHINA_HAINAN).contains_points(np.column_stack([XL.ravel(), YL.ravel()]))
    | MplPath(fc.CHINA_TAIWAN).contains_points(np.column_stack([XL.ravel(), YL.ravel()]))
)
in_region = in_region.reshape(XL.shape)

centers = [
    (104.1, 30.7, 21.0, 1.6), (114.3, 30.6, 18.0, 1.4), (108.9, 34.3, 14.0, 1.2),
    (106.5, 29.6, 16.0, 1.1), (103.8, 36.1, 11.0, 1.0), (102.7, 25.0, 9.0, 1.1),
    (100.8, 26.9, 7.0, 1.0), (92.9, 44.4, 4.0, 1.3), (96.7, 36.4, 3.5, 1.1),
    (109.5, 36.6, 4.5, 0.9), (101.8, 36.6, 4.0, 0.9), (111.9, 33.4, 3.0, 0.8),
]
pop = np.zeros_like(XL)
for cx, cy, a, s in centers:
    pop += a * np.exp(-(((XL - cx) / (2.2 * s)) ** 2 + ((YL - cy) / (2.2 * s)) ** 2))
pop = pop * 8.0e4
pop = gaussian_filter(pop, 0.8)
pop = np.where(in_region, pop * 0.9 + 2.0e3, 0.0)

noise_smooth = gaussian_filter(rng.normal(0, 1, XL.shape), 1.6)
disadv = (gaussian_filter(rng.normal(0, 1, XL.shape), 2.2) + 0.35 * noise_smooth)
disadv = (disadv - disadv[in_region].min()) / (disadv[in_region].max() - disadv[in_region].min())
disadv = np.clip(disadv, 0, 1)

rate = 8.5 + 18.0 * disadv + 3.0 * noise_smooth + 0.8 * np.log1p(pop / 1.0e4)
rate = np.clip(rate, 3.0, 45.0)

se = 1.5 / np.sqrt(1.0 + pop / 8.0e3) + 0.35 * rng.uniform(0.5, 1.0, XL.shape)
se = np.clip(se, 0.4, 8.0)
cv = se / np.maximum(rate, 0.5)

suppress = np.zeros(XL.shape, dtype=bool)
for _ in range(14):
    i0 = rng.integers(6, NX - 6)
    j0 = rng.integers(6, NY - 6)
    if pop[j0, i0] < 4.0e3:
        suppress[j0 - 2:j0 + 3, i0 - 2:i0 + 3] = True
suppress &= in_region

rate_m = np.ma.masked_array(rate, mask=~in_region | suppress)
se_m = np.ma.masked_array(se, mask=~in_region | suppress)
cv_m = np.ma.masked_array(cv, mask=~in_region | suppress)
unsure = (cv > 0.55) & in_region & ~suppress

cmap_rate = plt.cm.get_cmap("YlGnBu")
cmap_rate.set_bad("#D8D8D8")
cmap_se = plt.cm.get_cmap("Purples")
cmap_se.set_bad("#D8D8D8")

facility = [
    (104.1, 30.7, 2400, "Tier-2"), (114.3, 30.6, 2100, "Tier-2"), (108.9, 34.3, 1700, "Tier-3"),
    (106.5, 29.6, 1500, "Tier-3"), (103.8, 36.1, 1300, "Tier-3"), (102.7, 25.0, 900, "Tier-3"),
    (111.9, 33.4, 800, "Tier-3"), (92.9, 44.4, 600, "Tier-3"), (96.7, 36.4, 450, "Tier-3"),
    (101.8, 36.6, 420, "Tier-3"), (100.8, 26.9, 380, "Tier-3"), (109.5, 36.6, 350, "Tier-3"),
]
fac_xy = np.array([[f[0], f[1]] for f in facility])
fac_cap = np.array([f[2] for f in facility])

speed = 60.0 + 120.0 * (pop / pop.max()) + 20.0
speed = np.where(in_region, speed, 0.0)

dhat = np.sqrt(
    (XL[:, :, None] - fac_xy[:, 0]) ** 2 + (YL[:, :, None] - fac_xy[:, 1]) ** 2
)
cap_weighted = dhat / np.maximum(fac_cap[None, None, :] / 700.0, 1.0)
near_fac = np.argmin(cap_weighted, axis=2)
ii = np.arange(NY)[:, None]
jj = np.arange(NX)[None, :]
tt = 2.2 + 8.0 * (dhat[ii, jj, near_fac] / 100.0) ** 1.25
tt = tt * (1.0 + 0.4 * (1.0 - speed / speed.max()))
tt = gaussian_filter(tt, 0.6)
tt_m = np.ma.masked_array(tt, mask=~in_region)

# ---------------------------------------------------------------- A: outcome map
axA = axs[0, 0]
fc.draw_map_base(axA, LON0, LON1, LAT0, LAT1, region=fc.CHINA_OUTLINE, graticule=True)
axA.plot(fc.CHINA_HAINAN[:, 0], fc.CHINA_HAINAN[:, 1], color="#333333", lw=1.0, zorder=3)
axA.plot(fc.CHINA_TAIWAN[:, 0], fc.CHINA_TAIWAN[:, 1], color="#333333", lw=1.0, zorder=3)
imA = axA.imshow(rate_m, cmap=cmap_rate, extent=extent, origin="lower", aspect="equal",
                 interpolation="nearest", vmin=5, vmax=40, zorder=1)
fc.add_panel_label(axA, "A")
fc.add_scale_bar(axA, LON0, LON1, LAT0, LAT1, km=500)
ys, xs = np.where(suppress)
for j, i in zip(ys, xs):
    axA.add_patch(Rectangle((lon[i] - 0.10, lat[j] - 0.10), 0.20, 0.20,
                            facecolor="#E6E6E6", edgecolor="#999999", lw=0.4,
                            hatch="///", zorder=4))
fc.colorbar(fig, imA, ax=axA, label="Age-standardized rate (per 1,000)",
            size=0.025, pad=0.02)
axA.set_xlabel("Longitude (°E)")
axA.set_ylabel("Latitude (°N)")
axA.set_title("Population-adjusted outcome", fontsize=7.0)

# ---------------------------------------------------------------- B: uncertainty map
axB = axs[0, 1]
fc.draw_map_base(axB, LON0, LON1, LAT0, LAT1, region=fc.CHINA_OUTLINE, graticule=True)
axB.plot(fc.CHINA_HAINAN[:, 0], fc.CHINA_HAINAN[:, 1], color="#333333", lw=1.0, zorder=3)
axB.plot(fc.CHINA_TAIWAN[:, 0], fc.CHINA_TAIWAN[:, 1], color="#333333", lw=1.0, zorder=3)
imB = axB.imshow(cv_m, cmap=cmap_se, extent=extent, origin="lower", aspect="equal",
                 interpolation="nearest", vmin=0.1, vmax=0.9, zorder=1)
fc.add_panel_label(axB, "B")
ys, xs = np.where(unsure)
for j, i in zip(ys, xs):
    axB.add_patch(Rectangle((lon[i] - 0.10, lat[j] - 0.10), 0.20, 0.20,
                            facecolor="none", edgecolor="#222222", lw=0.5,
                            hatch="xx", zorder=4))
axB.scatter([104.8], [23.5], s=6, marker="x", color="#222222", zorder=5)
axB.text(105.2, 23.5, "too uncertain\nto rank", fontsize=5.5, va="center")
fc.colorbar(fig, imB, ax=axB, label="Coefficient of variation",
            size=0.025, pad=0.02)
axB.set_xlabel("Longitude (°E)")
axB.set_ylabel("Latitude (°N)")
axB.set_title("Estimate uncertainty", fontsize=7.0)

# ---------------------------------------------------------------- C: bivariate map
q_d = np.zeros_like(disadv, dtype=int)
q_r = np.zeros_like(rate, dtype=int)
d1, d2 = np.quantile(disadv[in_region], [1 / 3, 2 / 3])
r1, r2 = np.quantile(rate[in_region], [1 / 3, 2 / 3])
q_d[disadv >= d2] = 2
q_d[(disadv >= d1) & (disadv < d2)] = 1
q_r[rate >= r2] = 2
q_r[(rate >= r1) & (rate < r2)] = 1
rgb = np.zeros((NY, NX, 3))
rgb[:, :, 0] = 0.32 + 0.62 * q_d / 2.0      # red  = disadvantage
rgb[:, :, 1] = 0.32                          # green = neutral mid
rgb[:, :, 2] = 0.32 + 0.62 * q_r / 2.0      # blue = health burden
bad = ~in_region | suppress
rgb[bad] = (0.82, 0.82, 0.82)

axC = axs[1, 0]
fc.draw_map_base(axC, LON0, LON1, LAT0, LAT1, region=fc.CHINA_OUTLINE, graticule=True)
axC.plot(fc.CHINA_HAINAN[:, 0], fc.CHINA_HAINAN[:, 1], color="#333333", lw=1.0, zorder=3)
axC.plot(fc.CHINA_TAIWAN[:, 0], fc.CHINA_TAIWAN[:, 1], color="#333333", lw=1.0, zorder=3)
imC = axC.imshow(rgb, extent=extent, origin="lower", aspect="equal",
                 interpolation="nearest", zorder=1)
fc.add_panel_label(axC, "C")

leg = axC.inset_axes([0.045, 0.16, 0.30, 0.30])
leg.axis("off")
sq = 1 / 3.0
for ii in range(3):
    for jj in range(3):
        col = (0.32 + 0.62 * ii / 2.0, 0.32, 0.32 + 0.62 * jj / 2.0)
        leg.add_patch(Rectangle((jj * sq, ii * sq), sq, sq, fc=col, ec="white", lw=0.5))
leg.text(1.02, 0.16, "High\nburden", fontsize=5.5, va="center")
leg.text(-0.02, 0.84, "High\ndisadvantage", fontsize=5.5, ha="right", va="center")
leg.text(1.02, 0.84, "low→high", fontsize=5.0, va="center")
axC.text(110.2, 21.0, "health burden →", fontsize=5.5, color="#444444")
axC.text(90.0, 43.0, "↑ disadvantage", fontsize=5.5, color="#444444")
axC.set_xlabel("Longitude (°E)")
axC.set_ylabel("Latitude (°N)")
axC.set_title("Bivariate disparity (health × disadvantage)", fontsize=7.0, pad=14)

# ---------------------------------------------------------------- D: accessibility
axD = axs[1, 1]
fc.draw_map_base(axD, LON0, LON1, LAT0, LAT1, region=fc.CHINA_OUTLINE, graticule=True)
axD.plot(fc.CHINA_HAINAN[:, 0], fc.CHINA_HAINAN[:, 1], color="#333333", lw=1.0, zorder=3)
axD.plot(fc.CHINA_TAIWAN[:, 0], fc.CHINA_TAIWAN[:, 1], color="#333333", lw=1.0, zorder=3)
imD = axD.imshow(tt_m, cmap="YlOrRd", extent=extent, origin="lower", aspect="equal",
                 interpolation="nearest", vmin=0, vmax=240, zorder=1)
cs = axD.contour(XL, YL, tt_m.filled(400.0), levels=[30, 60, 120],
                 colors=["#3B3B3B", "#3B3B3B", "#3B3B3B"], linewidths=[1.2, 1.0, 0.8],
                 zorder=3)
axD.clabel(cs, inline=True, fontsize=5.5, fmt="%g min")
for fx, fy, cap, typ in facility:
    axD.scatter(fx, fy, s=np.sqrt(cap) * 2.6, c="none", edgecolors="#222222",
                lw=0.8, zorder=4)
    axD.scatter(fx, fy, s=np.sqrt(cap) * 1.4, c=fc.CB[3], edgecolors="none", zorder=4)
fc.add_panel_label(axD, "D")

cov30 = float(np.sum(pop[tt <= 30]) / np.sum(pop[in_region]))
cov60 = float(np.sum(pop[tt <= 60]) / np.sum(pop[in_region]))
cov120 = float(np.sum(pop[tt <= 120]) / np.sum(pop[in_region]))
ins = axD.inset_axes([0.045, 0.075, 0.40, 0.28])
ins.axis("off")
ins.text(0.02, 0.94, "Population-weighted coverage", fontsize=6.0, transform=ins.transAxes)
ins.text(0.02, 0.66, "within 30 min    {:.0f}%".format(cov30 * 100), fontsize=6.0)
ins.text(0.02, 0.42, "within 60 min    {:.0f}%".format(cov60 * 100), fontsize=6.0)
ins.text(0.02, 0.18, "within 120 min   {:.0f}%".format(cov120 * 100), fontsize=6.0)
ins.text(0.02, -0.06, "facilities: n = {}".format(len(facility)), fontsize=6.0)
fc.colorbar(fig, imD, ax=axD, label="Travel time to nearest facility (min)",
            size=0.025, pad=0.02)
axD.set_xlabel("Longitude (°E)")
axD.set_ylabel("Latitude (°N)")
axD.set_title("Healthcare accessibility", fontsize=7.0)

# ---------------------------------------------------------------- E: referral flows
axE = axs[2, 0]
fc.draw_map_base(axE, LON0, LON1, LAT0, LAT1, region=fc.CHINA_OUTLINE,
                 graticule=True, lon_step=10, lat_step=10)
fc.add_panel_label(axE, "E")

hubs = facility[:8]
hub_xy = np.array([[h[0], h[1]] for h in hubs])
hub_cap = np.array([h[2] for h in hubs])
hub_type = np.array(["urban" if i < 2 else "rural" for i in range(len(hubs))])

orig = []
for _ in range(60):
    k = rng.integers(0, len(centers))
    ox = centers[k][0] + rng.normal(0, 1.6)
    oy = centers[k][1] + rng.normal(0, 1.6)
    if LON0 < ox < LON1 and LAT0 < oy < LAT1:
        orig.append([ox, oy, pop[
            np.argmin(np.abs(lat - oy)), np.argmin(np.abs(lon - ox))]])
orig = np.array(orig[:42])

flows = []
for ox, oy, p in orig:
    d = np.hypot(hub_xy[:, 0] - ox, hub_xy[:, 1] - oy)
    f = p * hub_cap * np.exp(-d / 260.0)
    for j in np.argsort(f)[::-1][:2]:
        if f[j] > 0.15 * f.max():
            flows.append((ox, oy, hub_xy[j, 0], hub_xy[j, 1], f[j]))
flows.sort(key=lambda t: t[4], reverse=True)
flows = flows[:12]
fmax = max(t[4] for t in flows)

for ox, oy, hx, hy, f in flows:
    mx, my = (ox + hx) / 2, (oy + hy) / 2
    dx, dy = hx - ox, hy - oy
    nx, ny = -dy, dx
    nlen = np.hypot(nx, ny) or 1.0
    bend = 0.22 * (nlen / 10.0)
    cx, cy = mx + nx / nlen * bend * (rng.uniform(-1, 1)), my + ny / nlen * bend * (rng.uniform(-1, 1))
    col = fc.CB[0] if f > 0.6 * fmax else fc.CB[4]
    axE.add_patch(FancyArrowPatch((ox, oy), (hx, hy), connectionstyle=f"arc3,rad={rng.uniform(-0.25,0.25)}",
                                  lw=1.2 + 4.5 * f / fmax, color=col, alpha=0.8,
                                  arrowstyle="-", zorder=4))
axE.scatter(orig[:, 0], orig[:, 1], s=4, c="#AAAAAA", edgecolors="none", zorder=3)
for (hx, hy, cap, typ), cidx in zip(hubs, [0, 1, 2, 2, 3, 3, 3, 3]):
    axE.scatter(hx, hy, s=np.sqrt(cap) * 3.2, c=fc.CB[cidx], edgecolors="#222222",
                lw=0.6, zorder=5)
axE.text(89.0, 42.0, "top 12 flows (width ∝ volume)", fontsize=5.5, color="#333333")
axE.text(89.0, 40.6, "nodes: capacity, color = region type", fontsize=5.5, color="#333333")
axE.set_xlabel("Longitude (°E)")
axE.set_ylabel("Latitude (°N)")
axE.set_title("Patient referral flows (OD)", fontsize=7.0)

# ---------------------------------------------------------------- F: equity gradient
axF = axs[2, 1]
rngF = np.random.default_rng(13)
nreg = 45
rcx = rngF.uniform(LON0 + 1.5, LON1 - 1.5, nreg)
rcy = rngF.uniform(LAT0 + 1.5, LAT1 - 1.5, nreg)
depr = rngF.uniform(0.05, 0.95, nreg)
rpop = rngF.lognormal(13.0, 0.6, nreg)
outcome = 18 + 26 * depr + rngF.normal(0, 2.4, nreg)
idx = np.argsort(depr)
depr, outcome, rpop = depr[idx], outcome[idx], rpop[idx]
Xreg = np.column_stack([np.ones(nreg), depr])
beta, *_ = np.linalg.lstsq(Xreg, outcome, rcond=None)
yhat = Xreg @ beta
s2 = np.sum((outcome - yhat) ** 2) / (nreg - 2)
covb = s2 * np.linalg.inv(Xreg.T @ Xreg)
xx = np.linspace(0, 1, 100)
Xp = np.column_stack([np.ones(100), xx])
yp = Xp @ beta
se_p = np.sqrt(np.sum((Xp @ covb) * Xp, axis=1))
axF.scatter(depr, outcome, s=(rpop / rpop.max()) * 70, c=fc.CB[1], alpha=0.75,
            edgecolors="#222222", lw=0.3, rasterized=True, zorder=3)
axF.plot(xx, yp, color=fc.PALETTE["coral"], lw=1.4, zorder=4)
axF.fill_between(xx, yp - 1.96 * se_p, yp + 1.96 * se_p, color=fc.PALETTE["coral"],
                 alpha=0.18, lw=0, zorder=2)
axF.set_xlabel("Area deprivation index")
axF.set_ylabel("Predicted outcome (per 1,000)")
axF.set_title("Equity gradient (descriptive OLS)", fontsize=7.0)
fc.add_panel_label(axF, "F")

resid = outcome - yhat
n = len(resid)
D = np.hypot(rcx[:, None] - rcx[None, :], rcy[:, None] - rcy[None, :]) + 12.0
W = 1.0 / D
np.fill_diagonal(W, 0.0)
W = W / W.sum(axis=1, keepdims=True)
z = resid - resid.mean()
morans = (n / W.sum()) * (z @ W @ z) / np.sum(z ** 2)
perm = np.empty(300)
for b in range(300):
    zperm = rngF.permutation(z)
    perm[b] = (n / W.sum()) * (zperm @ W @ zperm) / np.sum(zperm ** 2)
p_moran = float((np.abs(perm) >= abs(morans)).mean())
axF.text(0.03, 0.97, "Moran's I = {:.2f}, P = {:.3f}\nspatial residual autocorrelation".format(
    morans, p_moran), transform=axF.transAxes, fontsize=5.5, va="top")

fin2 = axF.inset_axes([0.52, 0.52, 0.46, 0.42])
fc.forest_plot(fin2, ["Deprivation", "Urbanicity", "Access index",
                      "Age structure", "Rural share"],
               [1.62, 0.55, -0.41, 0.28, -0.19],
               [1.18, 0.21, -0.88, -0.12, -0.62],
               [2.06, 0.89, 0.06, 0.68, 0.24],
               ref=0.0, unit="Effect (per SD)", title="Covariate effects")
fin2.set_yticklabels(["Deprivation", "Urbanicity", "Access index",
                      "Age structure", "Rural share"], fontsize=4.6)
for t in fin2.get_xticklabels():
    t.set_fontsize(4.8)
fin2.set_xlabel("Effect (per SD)", fontsize=5.5)

# ---------------------------------------------------------------- save
fc.save_fig(fig, OUT / "fig13_GeospatialHealth")
print("fig13 done")
