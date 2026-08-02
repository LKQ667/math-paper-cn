# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc
fc.apply_style()

import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import pearsonr, t
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold

rng = np.random.default_rng(6206)
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")

# ------------------------------------------------------------------ 三元成分模拟
centers = np.array([
    [0.55, 0.30, 0.15],   # γ(FCC) 固溶体
    [0.30, 0.55, 0.15],   # α(BCC) 固溶体
    [0.18, 0.22, 0.60],   # σ(HCP) 相
    [0.42, 0.42, 0.16],   # L12 有序相
])
phase_names = ["γ (FCC)", "α (BCC)", "σ (HCP)", "L12 有序"]
phase_cols = [fc.CB[0], fc.CB[4], fc.CB[2], fc.CB[3]]
phases = []
comps = []
for k, c in enumerate(centers):
    for _ in range(42):
        f = rng.dirichlet([6, 6, 6]) * 0.10 + c
        f = f / f.sum()
        comps.append(f)
        phases.append(k)
comps = np.array(comps)
phases = np.array(phases)
n = len(comps)
a, b, c = comps[:, 0], comps[:, 1], comps[:, 2]

# 性能合成（真实未知，用平滑函数 + 噪声）
def synth_strength(A, B, C):
    return (330 + 300 * np.exp(-((A - 0.30) ** 2 + (B - 0.55) ** 2) / 0.02)
            + 200 * np.exp(-((A - 0.18) ** 2 + (B - 0.22) ** 2) / 0.03)
            + 90 * np.exp(-((A - 0.55) ** 2 + (B - 0.30) ** 2) / 0.03)
            - 150 * (A - 0.45) ** 2 - 60 * C ** 2)

strength = synth_strength(a, b, c) + rng.normal(0, 12, n)
ductility = (26 - 30 * c + 14 * b - 8 * a - 20 * (phases == 3)
             + rng.normal(0, 2.2, n))
grain = rng.normal(1.9, 0.45, n)
desc = 1 / np.sqrt(np.maximum(grain, 0.3))
strength_d = 260 + 420 * desc - 90 * desc ** 2 + rng.normal(0, 14, n)

# 响应面网格
N = 36
grid = []
for i in range(N + 1):
    for j in range(N + 1 - i):
        grid.append([i / N, j / N, 1 - (i + j) / N])
grid = np.array(grid)
xy = fc.ternary_to_xy(grid)
xy_train = fc.ternary_to_xy(comps)
dist = np.min(np.linalg.norm(xy[:, None, :] - xy_train[None, :, :], axis=2), axis=1)
covered = dist < 0.075
resp = synth_strength(grid[:, 0], grid[:, 1], grid[:, 2]) + 18 * np.exp(-((grid[:, 1] - 0.85) ** 2) / 0.05)

# Pareto 前沿
is_pareto = np.ones(n, dtype=bool)
for i in range(n):
    for j in range(n):
        if (strength[j] >= strength[i] and ductility[j] >= ductility[i]
                and (strength[j] > strength[i] or ductility[j] > ductility[i])):
            is_pareto[i] = False
            break
fp = strength[is_pareto]
dp = ductility[is_pareto]
order = np.argsort(fp)
best = np.argmax(ductility[is_pareto])
best_id = np.where(is_pareto)[0][best]

# 3D 微结构
M = 12
xx, yy, zz = np.meshgrid(np.arange(M), np.arange(M), np.arange(M))
blob1 = np.exp(-((xx - 5.5) ** 2 + (yy - 6.0) ** 2 + (zz - 5.0) ** 2) / 3.2)
blob2 = np.exp(-((xx - 7.0) ** 2 + (yy - 3.5) ** 2 + (zz - 7.5) ** 2) / 2.6)
phase_a = blob1 > 0.35
phase_b = (blob2 > 0.35) & ~phase_a
pv_a = np.column_stack([xx[phase_a], yy[phase_a], zz[phase_a]])
pv_b = np.column_stack([xx[phase_b], yy[phase_b], zz[phase_b]])

# 模型验证（5 折 CV）
Xf = comps[:, :2]
kf = KFold(n_splits=5, shuffle=True, random_state=7)
pred_cv = np.zeros(n)
for tr, te in kf.split(Xf):
    m = Ridge(alpha=1.0).fit(Xf[tr], strength[tr])
    pred_cv[te] = m.predict(Xf[te])
r2 = 1 - np.sum((strength - pred_cv) ** 2) / np.sum((strength - strength.mean()) ** 2)
mae = np.mean(np.abs(strength - pred_cv))
rmse = np.sqrt(np.mean((strength - pred_cv) ** 2))

# ------------------------------------------------------------------ 画布
fig, axs = fc.make_canvas(180, 160, 3, 2)
for r, c, lab in [(0, 0, "A"), (0, 1, "B"), (1, 0, "C"), (1, 1, "D"), (2, 0, "E"), (2, 1, "F")]:
    fc.add_panel_label(axs[r, c], lab)

# ---- A 三元成分空间与相区
ax = axs[0, 0]
fc.draw_ternary_frame(ax, ["Al", "Co", "Cr"])
for k, col in enumerate(phase_cols):
    m = phases == k
    ax.scatter(fc.ternary_to_xy(comps[m])[:, 0], fc.ternary_to_xy(comps[m])[:, 1],
               s=11, color=col, alpha=0.85, edgecolors="none", label=phase_names[k],
               zorder=3, rasterized=True)
bnd = np.array([[0.44, 0.38, 0.18], [0.30, 0.38, 0.32], [0.20, 0.34, 0.46]])
bxy = fc.ternary_to_xy(bnd)
ax.plot(bxy[:, 0], bxy[:, 1], color="#777777", lw=0.9, ls="--", zorder=4)
ax.text(0.30, 0.62, "σ 相区", fontsize=6.5, color="#555555", ha="center")
ax.text(0.60, 0.20, "γ 相区", fontsize=6.5, color="#555555", ha="center")
ax.text(0.12, 0.10, "α 相区", fontsize=6.5, color="#555555", ha="center")
ax.legend(fontsize=5.6, loc="upper right", bbox_to_anchor=(1.02, 1.0), frameon=False)

# ---- B 三元性能响应面
ax = axs[0, 1]
fc.draw_ternary_frame(ax, ["Al", "Co", "Cr"])
ax.scatter(xy[~covered, 0], xy[~covered, 1], s=4, color="#D0D0D0", lw=0,
           alpha=0.9, zorder=1, rasterized=True)
sc = fc.ternary_scatter(ax, grid[covered], values=resp[covered], cmap="viridis",
                        vmin=resp.min(), vmax=resp.max(), s=5, alpha=0.95, zorder=2)
ax.tricontour(xy[covered, 0], xy[covered, 1], resp[covered], levels=8,
              colors="#222222", linewidths=0.45, alpha=0.55, zorder=4)
ax.text(0.985, 0.92, "灰色：无数据覆盖区", transform=ax.transAxes, ha="right",
        va="top", fontsize=5.4, color="#555555")
fc.colorbar(fig, sc, ax=ax, label="预测强度 (MPa)")

# ---- C 多目标 Pareto 前沿
ax = axs[1, 0]
ax.scatter(strength[~is_pareto], ductility[~is_pareto], s=7, color="#C6C6C6",
           lw=0, alpha=0.8, rasterized=True, label="全部候选")
ax.scatter(fp, dp, s=14, color=fc.PALETTE["orange"], zorder=3, label="Pareto 前沿")
ax.plot(fp[order], dp[order], color=fc.PALETTE["orange"], lw=1.0, zorder=2)
for i in np.where(is_pareto)[0]:
    ax.errorbar(strength[i], ductility[i], xerr=6, yerr=1.6, fmt="none",
                ecolor="#BBBBBB", elinewidth=0.5, capsize=1.0, zorder=1)
ax.scatter([strength[best_id]], [ductility[best_id]], s=60, facecolor="none",
           edgecolor=fc.PALETTE["red"], lw=1.2, zorder=5)
ax.annotate(f"最优候选样品 #{best_id}", (strength[best_id], ductility[best_id]),
            xytext=(strength[best_id] - 95, ductility[best_id] - 4),
            fontsize=6.5, arrowprops=dict(arrowstyle="-", color="#555555", lw=0.7))
ax.set_xlabel("抗拉强度 (MPa)")
ax.set_ylabel("延性 (%)")
ax.legend(fontsize=6.0, loc="lower right")

# ---- D 三维微结构
axs[1, 1].remove()
axd = fig.add_subplot(axs[1, 1].get_subplotspec(), projection="3d")
axd.scatter(pv_a[:, 0], pv_a[:, 1], pv_a[:, 2], s=3.5, color=fc.CB[0], alpha=0.55,
            lw=0, depthshade=False, rasterized=True)
axd.scatter(pv_b[:, 0], pv_b[:, 1], pv_b[:, 2], s=3.5, color=fc.CB[4], alpha=0.55,
            lw=0, depthshade=False, rasterized=True)
for k in range(M + 1):
    axd.plot([k, k], [0, M], [0, 0], color="#9AA0A6", lw=0.4, alpha=0.5)
    axd.plot([k, k], [0, 0], [0, M], color="#9AA0A6", lw=0.4, alpha=0.5)
    axd.plot([0, M], [k, k], [0, 0], color="#9AA0A6", lw=0.4, alpha=0.5)
    axd.plot([0, 0], [k, k], [0, M], color="#9AA0A6", lw=0.4, alpha=0.5)
    axd.plot([0, 0], [0, 0], [k, k], color="#9AA0A6", lw=0.4, alpha=0.5)
    axd.plot([M, M], [0, 0], [k, k], color="#9AA0A6", lw=0.4, alpha=0.5)
axd.set_facecolor("white")
axd.set_xlabel("x (μm)", fontsize=6.5)
axd.set_ylabel("y (μm)", fontsize=6.5)
axd.set_zlabel("z (μm)", fontsize=6.5)
axd.set_xticks([0, 6, 12]); axd.set_yticks([0, 6, 12]); axd.set_zticks([0, 6, 12])
axd.tick_params(labelsize=5.5)
axd.view_init(elev=26, azim=-62)
axd.text2D(0.02, 0.92, "α 相 (橙) / γ 相 (蓝)", transform=axd.transAxes, fontsize=6.2)
axd.text2D(0.02, 0.84, "网格间距 = 1 μm；比例尺：每格 1 μm", transform=axd.transAxes, fontsize=6.2)
axd.text2D(0.02, 1.06, "D", transform=axd.transAxes, fontsize=11.0,
           fontweight="bold", color="#222222", ha="left")

# ---- E 结构描述符与性能关联
ax = axs[2, 0]
ax.scatter(desc, strength_d, s=9, color=fc.PALETTE["blue2"], alpha=0.7,
           edgecolors="none", rasterized=True)
xg = np.linspace(desc.min(), desc.max(), 100)
V = np.vander(xg, 3)
coef, *_ = np.linalg.lstsq(np.vander(desc, 3), strength_d, rcond=None)
pred = V @ coef
resid = strength_d - np.vander(desc, 3) @ coef
s2 = resid @ resid / (n - 3)
covb = s2 * np.linalg.pinv(np.vander(desc, 3).T @ np.vander(desc, 3))
se = np.sqrt(np.maximum(np.einsum("ij,jk,ik->i", V, covb, V), 0))
ci = t.ppf(0.975, n - 3) * se
ax.plot(xg, pred, color=fc.PALETTE["coral"], lw=1.3)
ax.fill_between(xg, pred - ci, pred + ci, color=fc.PALETTE["coral"], alpha=0.16, lw=0)
r, pv = pearsonr(desc, strength_d)
z = np.arctanh(np.clip(r, -0.999, 0.999))
ci_r = np.tanh(z + np.array([-1.96, 1.96]) / np.sqrt(n - 3))
ax.text(0.04, 0.96, f"r = {r:.2f} [{ci_r[0]:.2f}, {ci_r[1]:.2f}]\nP = {pv:.1e}", 
        transform=ax.transAxes, fontsize=6.2, va="top")
ax.set_xlabel("结构描述符：Hall–Petch 因子 d$^{-1/2}$ (μm$^{-1/2}$)")
ax.set_ylabel("强度 (MPa)")
ins_y = ax.inset_axes([0.60, 0.66, 0.36, 0.26])
ins_y.hist(strength_d, bins=22, color="#D8D8D8", edgecolor="white", lw=0.4)
ins_y.axis("off")
ins_x = ax.inset_axes([0.60, 0.04, 0.36, 0.24])
ins_x.hist(desc, bins=22, color="#D8D8D8", edgecolor="white", lw=0.4, orientation="horizontal")
ins_x.axis("off")

# ---- F 模型验证与误差结构
ax = axs[2, 1]
L = ax.inset_axes([0.03, 0.14, 0.44, 0.80])
for k, mkm in enumerate([".", "^", "s", "D"]):
    mk = phases == k
    L.scatter(pred_cv[mk], strength[mk], s=8, color=phase_cols[k], marker=mkm,
              alpha=0.8, lw=0, rasterized=True)
lim = (180, 560)
L.plot(lim, lim, ls="--", color="#8A8A8A", lw=0.9)
L.set_xlim(lim); L.set_ylim(lim)
L.set_xlabel("模型预测 (MPa)", fontsize=6.5)
L.set_ylabel("观测值 (MPa)", fontsize=6.5)
L.tick_params(labelsize=5.5)
R = ax.inset_axes([0.52, 0.14, 0.44, 0.80])
for k, mkm in enumerate([".", "^", "s", "D"]):
    mk = phases == k
    R.scatter(pred_cv[mk], strength[mk] - pred_cv[mk], s=8, color=phase_cols[k],
              marker=mkm, alpha=0.8, lw=0, rasterized=True)
R.axhline(0, color="#8A8A8A", lw=0.8, ls="--")
R.set_xlabel("模型预测 (MPa)", fontsize=6.5)
R.set_ylabel("残差 (MPa)", fontsize=6.5)
R.tick_params(labelsize=5.5)
ax.text(0.03, 0.03, f"5 折交叉验证\nR$^2$ = {r2:.3f}\nMAE = {mae:.1f} MPa\nRMSE = {rmse:.1f} MPa",
        transform=ax.transAxes, fontsize=6.2)
ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)

saved = fc.save_fig(fig, OUT / "fig06_材料三元性能优化")
print("saved:", [str(p) for p in saved])
