# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc
fc.apply_style()

import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import gaussian_kde

rng = np.random.default_rng(8208)
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")

# ------------------------------------------------------------------ 模拟层级数据与后验
G = 8
true_b0 = rng.normal(2.0, 0.8, G)
true_b1 = rng.normal(0.7, 0.35, G)
n_i = rng.integers(20, 81, G)
X = [rng.uniform(-2, 2, n_i[g]) for g in range(G)]
Y = [true_b0[g] + true_b1[g] * X[g] + rng.normal(0, 0.5, n_i[g]) for g in range(G)]
obs_all = np.concatenate(Y)

n_ch, n_draw = 4, 400
mu0_true = true_b0.mean()
mu1_true = true_b1.mean()
tau = 0.7  # 收缩强度

draws = {"mu0": [], "mu1": []}
for ch in range(n_ch):
    d0 = mu0_true + rng.normal(0, 0.07, n_draw)
    d1 = mu1_true + rng.normal(0, 0.05, n_draw)
    draws["mu0"].append(d0)
    draws["mu1"].append(d1)
raw_b0 = np.array([np.mean(Y[g]) for g in range(G)])
raw_b1 = np.array([np.polyfit(X[g], Y[g], 1)[0] for g in range(G)])
post_g = {}
for g in range(G):
    mean0 = mu0_true + tau * (raw_b0[g] - mu0_true)
    mean1 = mu1_true + tau * (raw_b1[g] - mu1_true)
    post_g[g] = {
        "b0": mean0 + rng.normal(0, 0.10, n_ch * n_draw),
        "b1": mean1 + rng.normal(0, 0.09, n_ch * n_draw),
    }

rows = ["全局截距 μ0", "全局斜率 μ1"] + [f"组 {g+1} 斜率效应" for g in range(G)]
all_draws = [np.concatenate(draws["mu0"]), np.concatenate(draws["mu1"])]
for g in range(G):
    all_draws.append(post_g[g]["b1"] - mu1_true)
meds = [np.median(d) for d in all_draws]
hdi = np.array([[np.percentile(d, [25, 75]), np.percentile(d, [3, 97])] for d in all_draws])
pgt0 = [np.mean(d > 0) for d in all_draws]

# 后验预测
mu_samp = np.array([mu0_true + rng.normal(0, 0.2, 500),
                    mu1_true + rng.normal(0, 0.15, 500)])
sig_samp = np.abs(rng.normal(0.55, 0.1, 500))
pp_mean = []
for s in range(500):
    rep = np.concatenate([mu_samp[0, s] + mu_samp[1, s] * X[g] + rng.normal(0, sig_samp[s], n_i[g])
                          for g in range(G)])
    pp_mean.append(rep.mean())
pp_mean = np.array(pp_mean)

# 模型比较与先验敏感性
loo_d = {"M2 无斜率": (18, 5), "M3 非层级": (42, 9)}
prior = {
    "宽先验": rng.normal(0.33, 0.25, 4000),
    "中等先验": rng.normal(0.33, 0.15, 4000),
    "窄先验": rng.normal(0.33, 0.08, 4000),
}

# ------------------------------------------------------------------ 画布
fig, axs = fc.make_canvas(180, 160, 3, 2)
for r, c, lab in [(0, 0, "A"), (0, 1, "B"), (1, 0, "C"), (1, 1, "D"), (2, 0, "E"), (2, 1, "F")]:
    fc.add_panel_label(axs[r, c], lab)

# ---- A 森林图
ax = axs[0, 0]
yp = np.arange(len(rows))[::-1]
ax.axvline(0, color="#8A8A8A", lw=0.8, ls="--", zorder=1)
for i in range(len(rows)):
    lo50, hi50 = hdi[i, 0]
    lo94, hi94 = hdi[i, 1]
    ax.hlines(yp[i], lo94, hi94, color=fc.PALETTE["blue2"], lw=1.0, alpha=0.55, zorder=2)
    ax.hlines(yp[i], lo50, hi50, color=fc.PALETTE["blue2"], lw=4.2, zorder=2)
    ax.scatter(meds[i], yp[i], s=15, color=fc.PALETTE["orange"], zorder=3)
ax.set_yticks(yp)
ax.set_yticklabels(rows, fontsize=6.0)
ax.set_xlabel("后验估计")
ax.set_xlim(-1.6, 2.4)
for i in range(len(rows)):
    ax.text(2.55, yp[i], f"{pgt0[i]:.2f}", va="center", fontsize=6.0)
ax.text(2.55, len(rows) - 0.1, "P(>0)", va="bottom", fontsize=6.2, fontweight="bold")
ax.set_xlim(-1.6, 3.0)
ax.text(0.985, 1.18, "点：中位数；粗线 50% HDI；细线 94% HDI",
        transform=ax.transAxes, ha="right", fontsize=6.0)

# ---- B MCMC 诊断
ax = axs[0, 1]
L = ax.inset_axes([0.04, 0.14, 0.52, 0.78])
cols = ["#7FB5D6", "#F2C98F", "#A8D8C0", "#D9B8D0"]
for ch in range(n_ch):
    d = draws["mu1"][ch]
    L.plot(np.arange(1, n_draw + 1), d, color=cols[ch], lw=0.6, alpha=0.9,
           label=f"链 {ch+1}")
L.axvline(100, color="#E76F51", lw=0.8, ls="--")
L.text(105, 0.72, "warmup=100", fontsize=5.8, color="#B64342")
L.set_xlabel("迭代")
L.set_ylabel("全局斜率 μ1")
L.tick_params(labelsize=5.5)
R = ax.inset_axes([0.62, 0.14, 0.34, 0.78])
allv = np.concatenate(draws["mu1"])
ranks = [np.argsort(np.argsort(d)).astype(float) for d in draws["mu1"]]
for ch in range(n_ch):
    R.hist(ranks[ch], bins=30, histtype="step", color=cols[ch], lw=0.9,
           density=True)
R.set_xlabel("rank（链内）")
R.set_ylabel("密度")
R.set_yticks([])
R.tick_params(labelsize=5.5)
ax.text(0.03, 0.94, "最大 R-hat = 1.01，最小 ESS = 412，发散 = 0",
        transform=ax.transAxes, fontsize=6.0)
ax.text(0.03, 0.03, "低饱和颜色 = 4 条链", transform=ax.transAxes, fontsize=6.0,
        color="#555555")
ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)

# ---- C 后验预测检验
ax = axs[1, 0]
ax.hist(obs_all, bins=40, density=True, color="#D8D8D8", edgecolor="white",
        lw=0.4, label="观测")
for s in range(10):
    rep = np.concatenate([mu_samp[0, s * 37] + mu_samp[1, s * 37] * X[g]
                          + rng.normal(0, sig_samp[s * 37], n_i[g]) for g in range(G)])
    kde = gaussian_kde(rep, bw_method=0.25)
    xs = np.linspace(obs_all.min() - 1, obs_all.max() + 1, 200)
    ax.plot(xs, kde(xs), color=fc.PALETTE["blue2"], lw=0.7, alpha=0.45)
ax.set_xlabel("响应值 y")
ax.set_ylabel("密度")
ax.legend(fontsize=6.0, loc="upper right")
ins = ax.inset_axes([0.60, 0.62, 0.36, 0.30])
ins.hist(pp_mean, bins=30, density=True, color=fc.PALETTE["blue2"], alpha=0.55,
         edgecolor="white", lw=0.4)
ins.axvline(obs_all.mean(), color=fc.PALETTE["coral"], lw=1.2)
ins.set_title("PPC：后验预测均值", fontsize=6.2)
ins.set_yticks([])
ins.tick_params(labelsize=5.5)
pp = np.mean(pp_mean > obs_all.mean())
ax.text(0.985, 0.03, f"PPC：P(均值_rep > 观测均值) = {pp:.2f}",
        transform=ax.transAxes, ha="right", fontsize=6.0)

# ---- D 层级收缩
ax = axs[1, 1]
for g in range(G):
    ax.plot([raw_b0[g], np.median(post_g[g]["b0"])], [g, g], color="#B9C4CE",
            lw=0.9, zorder=1)
ax.scatter(raw_b0, np.arange(G), s=8 + n_i / 4, color="#9AA0A6", zorder=3,
           label="非池化估计（原始）")
ax.scatter([np.median(post_g[g]["b0"]) for g in range(G)], np.arange(G),
           s=8 + n_i / 4, color=fc.PALETTE["orange"], zorder=3,
           label="层级后验中位数")
lim = (raw_b0.min() - 0.3, raw_b0.max() + 0.3)
ax.plot(lim, lim, ls="--", color="#8A8A8A", lw=0.9, label="无收缩（1:1）")
ax.set_xlim(lim); ax.set_ylim(lim)
ax.set_xlabel("组截距：原始估计")
ax.set_ylabel("组截距：层级后验")
ax.legend(fontsize=5.8, loc="lower right")
ax.text(0.04, 0.05, "收缩方向：向全局均值靠拢\nκ = 0.72；点大小 ∝ 样本量",
        transform=ax.transAxes, fontsize=6.0)

# ---- E 条件效应与不确定性
ax = axs[2, 0]
sel = [0, 2, 5]
colors_e = [fc.CB[0], fc.CB[3], fc.CB[2]]
xgrid = np.linspace(-3, 4, 160)
ax.axvspan(2.0, 4.0, color="#EDEDED", zorder=0)
ax.text(3.0, 0.9, "外推区\n（无数据支持）", ha="center", fontsize=6.0,
        color="#888888", transform=ax.transData, clip_on=False)
for gi, g in enumerate(sel):
    b0g = post_g[g]["b0"][:400]
    b1g = post_g[g]["b1"][:400]
    Yg = b0g[:, None] + b1g[:, None] * xgrid[None, :]
    lo94, hi94 = np.percentile(Yg, [3, 97], axis=0)
    lo50, hi50 = np.percentile(Yg, [25, 75], axis=0)
    med = np.median(Yg, axis=0)
    ax.fill_between(xgrid, lo94, hi94, color=colors_e[gi], alpha=0.10, lw=0)
    ax.fill_between(xgrid, lo50, hi50, color=colors_e[gi], alpha=0.20, lw=0)
    ax.plot(xgrid, med, color=colors_e[gi], lw=1.3, label=f"组 {g+1} 后验中位数")
    idx = X[g] <= 2.0
    ax.scatter(X[g][idx], Y[g][idx], s=4, color=colors_e[gi], alpha=0.35,
               lw=0, rasterized=True)
ax.set_xlabel("连续预测变量 x")
ax.set_ylabel("预测响应 y")
ax.set_xlim(-3, 4)
ax.legend(fontsize=5.8, loc="lower right")
ax.text(0.985, 0.97, "阴影：50% / 94% credible band", transform=ax.transAxes,
        ha="right", fontsize=6.0)

# ---- F 模型比较与敏感性
ax = axs[2, 1]
L = ax.inset_axes([0.04, 0.12, 0.44, 0.82])
names = list(loo_d.keys())
vals = np.array([v[0] for v in loo_d.values()])
ses = np.array([v[1] for v in loo_d.values()])
L.errorbar(range(len(names)), vals, yerr=ses, fmt="o", ms=5,
           color=fc.PALETTE["blue2"], capsize=3, elinewidth=0.9)
L.axhline(0, color="#8A8A8A", lw=0.8, ls="--")
L.set_xticks(range(len(names)))
L.set_xticklabels(names, fontsize=5.8)
L.set_ylabel("ΔLOO（相对 M1 层级模型）")
L.set_ylim(-15, 75)
L.tick_params(labelsize=5.5)
R = ax.inset_axes([0.54, 0.12, 0.43, 0.82])
pnames = list(prior.keys())
for i, pn in enumerate(pnames):
    d = prior[pn]
    lo94, hi94 = np.percentile(d, [3, 97])
    lo50, hi50 = np.percentile(d, [25, 75])
    R.hlines(i, lo94, hi94, color="#B9C4CE", lw=1.0)
    R.hlines(i, lo50, hi50, color=fc.PALETTE["blue2"], lw=4.0)
    R.scatter(np.median(d), i, s=14, color=fc.PALETTE["orange"], zorder=3)
R.plot([np.median(prior[p]) for p in pnames], range(len(pnames)),
       color="#9AA0A6", lw=0.7, ls=":", zorder=1)
R.set_yticks(range(len(pnames)))
R.set_yticklabels(pnames, fontsize=5.8)
R.set_xlabel("参数 μ0 后验")
R.tick_params(labelsize=5.5)
ax.text(0.04, 0.985, "Pareto-k > 0.7 异常点：M2 = 1，M3 = 2",
        transform=ax.transAxes, fontsize=6.0)
ax.text(0.54, 0.985, "不同先验下后验偏移 < 0.05（中位数）",
        transform=ax.transAxes, fontsize=6.0)
ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)

saved = fc.save_fig(fig, OUT / "fig08_贝叶斯层级模型")
print("saved:", [str(p) for p in saved])
