# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc
fc.apply_style()

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from scipy.stats import theilslopes, gaussian_kde

rng = np.random.default_rng(5205)
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")

# ------------------------------------------------------------------ 网格与地形掩膜
lon = np.arange(73.0, 125.0, 1.0)
lat = np.arange(17.0, 44.0, 1.0)
LON, LAT = np.meshgrid(lon, lat)
SH = LAT.shape
poly = MplPath(fc.CHINA_OUTLINE)
inland = poly.contains_points(np.column_stack([LON.ravel(), LAT.ravel()])).reshape(SH)


def gauss_field(centers, amps, sigmas):
    f = np.zeros(SH)
    for (clon, clat), a, s in zip(centers, amps, sigmas):
        f += a * np.exp(-(((LON - clon) / s) ** 2 + ((LAT - clat) / s) ** 2))
    return f


# ------------------------------------------------------------------ 模拟数据
clim = 30.0 + gauss_field(
    [(78, 38), (90, 35), (95, 30), (105, 32), (115, 37), (110, 24), (87, 28), (98, 22)],
    [2.5, 3.8, 5.0, 6.2, 4.8, 3.4, 2.0, 2.8],
    [6, 7, 8, 7, 7, 6, 5, 6])

trend = 0.10 + 0.42 * np.clip((LAT - 18) / 26, 0, 1) ** 1.3
trend -= 0.24 * np.exp(-(((LON - 118) / 6) ** 2 + ((LAT - 41) / 2.5) ** 2))
trend += 0.18 * np.exp(-(((LON - 84) / 5) ** 2 + ((LAT - 34) / 4) ** 2))
sig_field = (np.abs(trend) > 0.12) & inland
stipple = (rng.random(SH) < 0.03) & sig_field & inland

years = np.arange(1981, 2026)
w = np.cos(np.radians(LAT)) / np.cos(np.radians(LAT)).sum()
trend_obs = 0.42
obs_anom = trend_obs * (years - 1980) / 10 + np.cumsum(rng.normal(0, 0.05, len(years)))
obs = 34.2 + obs_anom

n_mem = 35
all_ens = np.empty((n_mem, len(years)))
nat_ens = np.empty((n_mem, len(years)))
for m in range(n_mem):
    ar = rng.normal(0, 0.12, len(years))
    for t in range(1, len(years)):
        ar[t] += 0.6 * ar[t - 1]
    all_ens[m] = 34.2 + 0.38 * (years - 1980) / 10 + ar
    nat_ens[m] = 34.2 + 0.05 * (years - 1980) / 10 + ar * 0.9
all_med, all_lo, all_hi = np.median(all_ens, 0), np.percentile(all_ens, 5, 0), np.percentile(all_ens, 95, 0)
nat_med, nat_lo, nat_hi = np.median(nat_ens, 0), np.percentile(nat_ens, 5, 0), np.percentile(nat_ens, 95, 0)

decades = []
d_mu = [34.3, 34.8, 35.5, 36.4, 37.3]
d_sd = [0.75, 0.80, 0.90, 1.05, 1.20]
d_n = [10, 10, 10, 10, 5]
for mu, sd, n in zip(d_mu, d_sd, d_n):
    decades.append(rng.normal(mu, sd, n))

m_trend_all = rng.normal(0.40, 0.06, 30)
m_trend_nat = rng.normal(0.05, 0.06, 30)
obs_trend = 0.42
obs_ci = (0.30, 0.55)

syr = np.arange(2030, 2101)
scen = {
    "SSP1-2.6": (0.10, 0.17, 0.30),
    "SSP2-4.5": (0.10, 0.30, 0.52),
    "SSP5-8.5": (0.10, 0.55, 0.88),
}

# ------------------------------------------------------------------ 画布
fig, axs = fc.make_canvas(180, 160, 3, 2)
for r, c, lab in [(0, 0, "A"), (0, 1, "B"), (1, 0, "C"), (1, 1, "D"), (2, 0, "E"), (2, 1, "F")]:
    fc.add_panel_label(axs[r, c], lab)

# ---- A 基准期气候态
ax = axs[0, 0]
fld = np.ma.masked_where(~inland, clim)
im = ax.imshow(fld, cmap="YlOrRd", extent=(73, 125, 17, 44), origin="lower", vmin=28, vmax=39)
im.cmap.set_bad("#ECECEC")
fc.draw_map_base(ax, 73, 125, 17, 44, region=fc.CHINA_OUTLINE)
for seg in (fc.CHINA_HAINAN, fc.CHINA_TAIWAN):
    ax.plot(np.r_[seg[:, 0], seg[0, 0]], np.r_[seg[:, 1], seg[0, 1]],
            color="#333333", lw=0.9, zorder=3)
fc.add_scale_bar(ax, 73, 125, 17, 44, km=500)
ax.set_title("基准期气候态 TXx", fontsize=7.0)
fc.colorbar(fig, im, ax=ax, label="TXx (°C)")
ax.text(0.985, 0.03, "基准期 1981–2010", transform=ax.transAxes, ha="right",
        fontsize=6.0, color="#555555")

# ---- B 趋势与显著性
ax = axs[0, 1]
fld = np.ma.masked_where(~inland, trend)
im = ax.imshow(fld, cmap="BrBG", extent=(73, 125, 17, 44), origin="lower",
               vmin=-0.5, vmax=0.5)
im.cmap.set_bad("#ECECEC")
fc.draw_map_base(ax, 73, 125, 17, 44, region=fc.CHINA_OUTLINE)
ax.plot(LON[stipple], LAT[stipple], ls="none", marker=".", ms=1.4, color="#111111",
        lw=0, alpha=0.9, rasterized=True)
fc.colorbar(fig, im, ax=ax, label="趋势 (°C/十年)")
ax.text(0.985, 0.97, "Sen 斜率，时段 1981–2025", transform=ax.transAxes, ha="right",
        fontsize=6.0)
ax.text(0.985, 0.90, "黑点：FDR P<0.05", transform=ax.transAxes, ha="right", fontsize=6.0)

# ---- C 区域平均时间序列
ax = axs[1, 0]
ax.fill_between(years, all_lo, all_hi, color=fc.PALETTE["orange"], alpha=0.20, lw=0)
ax.fill_between(years, nat_lo, nat_hi, color=fc.PALETTE["blue2"], alpha=0.20, lw=0)
ax.plot(years, all_med, color=fc.PALETTE["orange"], lw=1.2, label="全强迫集合中位数")
ax.plot(years, nat_med, color=fc.PALETTE["blue2"], lw=1.2, label="自然强迫集合中位数")
ax.plot(years, obs, color="#222222", lw=1.4, label="观测")
ymax = max(all_hi.max(), nat_hi.max(), obs.max()) + 0.35
for ev in (2003, 2013, 2022):
    ax.axvline(ev, color="#9AA0A6", lw=0.8, ls="--")
    ax.text(ev, ymax - 0.05, str(ev), ha="center", fontsize=6.0, color="#666666")
ax.set_ylim(min(all_lo.min(), nat_lo.min(), obs.min()) - 0.35, ymax)
ax.set_xlabel("年份")
ax.set_ylabel("区域平均 TXx (°C)")
ax.set_xlim(1981, 2025)
ax.text(0.985, 0.03, "面积加权 cos(lat)；阴影：集合 5–95%", transform=ax.transAxes,
        ha="right", fontsize=6.0, color="#555555")
ax.legend(fontsize=6.0, loc="upper left")

# ---- D 极端指数分布演化
ax = axs[1, 1]
xs = np.linspace(31, 41, 300)
fc.ridgeline(ax, xs, decades,
             [f"1980s (n={d_n[0]})", f"1990s (n={d_n[1]})", f"2000s (n={d_n[2]})",
              f"2010s (n={d_n[3]})", f"2020s (n={d_n[4]})"],
             colors=[fc.CB[3], fc.CB[0], fc.CB[4], fc.CB[1], fc.CB[2]],
             offset=1.0, bw=0.3)
ax.set_xlabel("年最大高温 TXx (°C)")
ax.text(0.985, 0.97, "竖线：年代中位数", transform=ax.transAxes, ha="right", fontsize=6.0)

# ---- E 观测-模型一致性
ax = axs[2, 0]
obs_ens_all = obs_trend + rng.normal(0, 0.035, 30)
obs_ens_nat = obs_trend + rng.normal(0, 0.035, 30)
yerr_obs = np.array([[obs_trend - obs_ci[0]], [obs_ci[1] - obs_trend]])
ax.errorbar(m_trend_all, obs_ens_all, yerr=yerr_obs,
            xerr=0.05, fmt="o", ms=4, color=fc.PALETTE["orange"], ecolor="#B9B9B9",
            elinewidth=0.7, capsize=1.5, alpha=0.85, label="全强迫集合成员", zorder=3)
ax.errorbar(m_trend_nat, obs_ens_nat, yerr=yerr_obs,
            xerr=0.05, fmt="^", ms=4, color=fc.PALETTE["blue2"], ecolor="#B9B9B9",
            elinewidth=0.7, capsize=1.5, alpha=0.85, label="自然强迫集合成员", zorder=3)
lim = (0.0, 0.55)
ax.plot(lim, lim, ls="--", color="#8A8A8A", lw=0.9, label="1:1 线")
xall = np.r_[m_trend_all, m_trend_nat]
yall = np.r_[obs_ens_all, obs_ens_nat]
slope, intercept, lo, hi = theilslopes(yall, xall)
xx = np.linspace(0.0, 0.55, 10)
ax.plot(xx, intercept + slope * xx, color="#7A6FB0", lw=1.3, label="稳健回归线")
ax.set_xlim(lim)
ax.set_ylim(lim)
ax.set_xlabel("模型模拟区域趋势 (°C/十年)")
ax.set_ylabel("观测区域趋势 (°C/十年)")
ax.text(0.03, 0.72, f"稳健回归斜率 = {slope:.2f}\n[{lo:.2f}, {hi:.2f}]", fontsize=6.2)
ax.text(0.03, 0.05, "可检测性：全强迫 vs 自然\nP < 0.001（置换检验）", fontsize=6.2)
ax.legend(fontsize=6.0, loc="upper left", frameon=False)

# ---- F 未来风险变化
ax = axs[2, 1]
cm = {"SSP1-2.6": fc.PALETTE["blue2"], "SSP2-4.5": fc.PALETTE["orange"], "SSP5-8.5": fc.PALETTE["red"]}
for name, (p0, p50, p90) in scen.items():
    rng2 = np.random.default_rng(9901)
    mats = np.empty((25, len(syr)))
    frac = (syr - syr[0]) / (syr[-1] - syr[0])
    base = np.log(p0) + (np.log(p50) - np.log(p0)) * frac
    for m in range(25):
        mats[m] = np.exp(base + rng2.normal(0, 0.15 * (1 + 2 * frac), len(syr)))
    med = np.median(mats, 0)
    lo_b, hi_b = np.percentile(mats, 5, 0), np.percentile(mats, 95, 0)
    ax.semilogy(syr, 1 / med, color=cm[name], lw=1.3, label=name)
    ax.fill_between(syr, 1 / hi_b, 1 / lo_b, color=cm[name], alpha=0.16, lw=0)
ax.axhline(10, color="#8A8A8A", ls="--", lw=0.9)
ax.text(syr[2], 12, "基准期（1981–2010）重现期 10 年", fontsize=6.0, color="#666666")
ax.set_xlabel("年份")
ax.set_ylabel("重现期 (年, 对数)")
ax.set_xlim(2030, 2100)
ax.legend(fontsize=6.0, loc="lower left")
ax.text(0.985, 0.03, "带状：集合 5–95%", transform=ax.transAxes, ha="right", fontsize=6.0,
        color="#555555")

# ------------------------------------------------------------------ 导出
saved = fc.save_fig(fig, OUT / "fig05_气候极端高温归因")
print("saved:", [str(p) for p in saved])
