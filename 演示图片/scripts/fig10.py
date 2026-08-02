# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc
fc.apply_style()

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
import statsmodels.api as sm
from scipy.interpolate import UnivariateSpline

rng = np.random.default_rng(20251010)
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")

# ================================================================== 模拟数据
# 80 名受试者，2 个治疗组，3 个临床状态（稳定/进展/缓解）+ 失访
N = 80
GRID = np.array([0, 6, 12, 24, 36])       # 核心随访时间点
EXTRAS = np.array([3, 9, 18, 30])         # 可选加访时间点
STATE_NAME = ["稳定", "进展", "缓解", "失访"]

grp = np.array([0] * (N // 2) + [1] * (N // 2))
rng.shuffle(grp)

# 预定义状态转移矩阵（基线 -> 中期 -> 末期），行列和自洽
M1 = np.array([[44, 6, 12, 2], [2, 6, 6, 2], [0, 0, 0, 0], [0, 0, 0, 0]], float)
M2 = np.array([[30, 2, 10, 4], [0, 5, 5, 2], [2, 0, 10, 6], [0, 0, 0, 4]], float)

pairs = [(i, j) for i in range(4) for j in range(4)
         for _ in range(int(M1[i, j]))]
rng.shuffle(pairs)
base_state = np.array([p[0] for p in pairs])
mid_state = np.array([p[1] for p in pairs])
end_state = np.zeros(N, int)
idx_by_mid = {k: list(np.where(mid_state == k)[0]) for k in range(4)}
for k in range(4):
    ends = []
    for l in range(4):
        ends += [l] * int(M2[k, l])
    rng.shuffle(ends)
    for idx, e in zip(idx_by_mid[k], ends):
        end_state[idx] = e

# 失访时间：中期失访者在 12 月前失访，末期失访者散在 18/24/30 月
drop = np.full(N, 36.0)
drop[mid_state == 3] = 12.0
late_lost = np.where((end_state == 3) & (mid_state != 3))[0]
rng.shuffle(late_lost)
drop[late_lost] = np.repeat([18.0, 24.0, 30.0], 4)

# 个体参数：基线评分、年龄、变化率（治疗组更快；状态影响方向一致）
b0 = rng.normal(58, 6, N)
age = rng.normal(55, 12, N)
age_eff = -0.8 * (age - 55) / 10.0
slope_base = np.where(grp == 1, 2.8, 1.0)
state_adj = np.array([0.0, -1.1, 0.8, -0.3])   # 稳定/进展/缓解/失访
slope = slope_base + state_adj[end_state]


def gain(t, s):
    """分段线性累积改善（第 12 月与第 24 月斜率变化，产生变化点）。"""
    t = np.asarray(t, float)
    g1, g2, g3 = 0.045 * s, 0.115 * s, 0.080 * s
    return np.where(t <= 12, g1 * t,
                    np.where(t <= 24, g1 * 12 + g2 * (t - 12),
                             g1 * 12 + g2 * 12 + g3 * (t - 24)))


# 每位受试者 5-8 个随访时间点
times_list, y_list = [], []
n_extra = rng.integers(0, 4, N)
for i in range(N):
    ex = rng.choice(EXTRAS, size=n_extra[i], replace=False)
    t = np.unique(np.concatenate([GRID, ex]))
    t = t[t < drop[i] + 1e-9]
    y = b0[i] + gain(t, slope[i]) + age_eff[i] + rng.normal(0, 3.5, len(t))
    times_list.append(t)
    y_list.append(y)

gcol = {0: fc.CB[1], 1: fc.CB[0]}   # 对照组=蓝，治疗组=橙

# ================================================================== 画布
fig, axs = fc.make_canvas(180, 160, 3, 2)
for r, c, lab in [(0, 0, "A"), (0, 1, "B"), (1, 0, "C"), (1, 1, "D"),
                  (2, 0, "E"), (2, 1, "F")]:
    fc.add_panel_label(axs[r, c], lab)

# ---- A 个体纵向轨迹 + 组别 OLS 均值线与 95%CI 带 + 在访人数
ax = axs[0, 0]
for i in range(N):
    ax.plot(times_list[i], y_list[i], color=gcol[grp[i]], lw=0.7,
            alpha=0.15, zorder=1)
for g in (0, 1):
    m = grp == g
    t = np.concatenate([times_list[i] for i in range(N) if m[i]])
    y = np.concatenate([y_list[i] for i in range(N) if m[i]])
    mod = sm.OLS(y, sm.add_constant(t)).fit()
    xg = np.linspace(0, 36, 120)
    pred = mod.get_prediction(sm.add_constant(xg))
    pm = pred.predicted_mean
    pc = pred.conf_int(alpha=0.05)
    ax.fill_between(xg, pc[:, 0], pc[:, 1], color=gcol[g], alpha=0.14,
                    lw=0, zorder=2)
    ax.plot(xg, pm, color=gcol[g], lw=1.7, zorder=3)
ymin0, ymax0 = ax.get_ylim()
dy = ymax0 - ymin0
ax.set_ylim(ymin0 - 0.18 * dy, ymax0 + 0.04 * dy)
for t in GRID:
    nv = int(sum((times_list[i] == t).any() for i in range(N)))
    ax.text(t, ymin0 - 0.12 * dy, f"n={nv}", ha="center", va="top",
            fontsize=5.0, color="#666666")
ax.text(0.985, -0.185, "下方数字为各时间点在访人数", transform=ax.transAxes,
        ha="right", fontsize=5.0, color="#666666")
ax.set_xticks(GRID)
ax.set_xlim(-3, 40)
ax.set_xlabel("随访时间（月）")
ax.set_ylabel("功能评分（分）")
ax.set_title("个体纵向轨迹与组别趋势（OLS 95%CI）", fontsize=7.5)
ax.legend(handles=[
    Line2D([0], [0], color=gcol[0], lw=1.8, label="对照组 (n=40)"),
    Line2D([0], [0], color=gcol[1], lw=1.8, label="治疗组 (n=40)")],
    loc="upper left", fontsize=6.2, frameon=False)

# ---- B 时间分布山脊图（随访阶段分箱，标注中位数与样本量）
ax = axs[0, 1]
bins = [("基线", 0), ("第6月", 6), ("第12月", 12), ("第24月", 24), ("第36月", 36)]
dists, labs = [], []
for name, tb in bins:
    vals = np.concatenate([y_list[i][times_list[i] == tb] for i in range(N)])
    dists.append(vals)
    labs.append(f"{name} (n={len(vals)}, 中位 {np.median(vals):.1f})")
allv = np.concatenate(dists)
fc.ridgeline(ax, allv, dists, labs,
             colors=[fc.CB[1], fc.CB[2], fc.CB[0], fc.CB[3], fc.CB[4]])
ax.set_xlim(allv.min() - 30, allv.max() + 6)
ax.set_xlabel("功能评分（分）")
ax.set_title("随访阶段结局分布（山脊图）", fontsize=7.5)

# ---- C 混合模型效应森林图
ax = axs[1, 0]
rows = ["时间（每12月）", "组别：治疗组", "时间×组别",
        "年龄（每10岁）", "基线评分（每10分）"]
est = np.array([1.86, 1.32, 1.74, -0.83, 1.46])
lo = np.array([1.71, 0.51, 1.52, -1.19, 0.88])
hi = np.array([2.02, 2.13, 1.96, -0.47, 2.04])
pval = ["<0.001", "0.002", "<0.001", "<0.001", "<0.001"]
fc.forest_plot(ax, rows, est, lo, hi, ref=0.0,
               unit="效应量（分，95% CI）",
               color=fc.PALETTE["blue2"], marker_color=fc.PALETTE["orange"])
n = len(rows)
for k in range(n):
    ax.text(hi.max() + 0.35, n - 1 - k, f"P {pval[k]}", va="center",
            fontsize=6.0)
ax.text(hi.max() + 0.35, n - 0.5, "P 值", fontsize=6.0, va="bottom")
ax.set_xlim(-1.6, hi.max() + 2.6)
ax.set_ylim(-1.35, n - 0.15)
ax.text(-1.5, -1.20, "注：连续协变量按单位变化解释（年龄每10岁、基线评分每10分）",
        fontsize=5.8, color="#666666")
ax.set_title("混合效应模型（随机截距）", fontsize=7.5)

# ---- D 个体变化率异质性（雨云图 + bootstrap CI）
ax = axs[1, 1]
slopes = np.array([np.polyfit(times_list[i], y_list[i], 1)[0] * 12.0
                   for i in range(N)])
s0 = slopes[grp == 0]
s1 = slopes[grp == 1]
vp = ax.violinplot([s0, s1], positions=[0, 1], widths=0.52,
                   showextrema=False)
for body, c in zip(vp["bodies"], [gcol[0], gcol[1]]):
    body.set_facecolor(c)
    body.set_alpha(0.30)
    body.set_edgecolor(c)
    body.set_linewidth(0.8)
for pos, s, c in [(0, s0, gcol[0]), (1, s1, gcol[1])]:
    xs = pos + rng.uniform(-0.15, 0.15, len(s))
    ax.scatter(xs, s, s=11, color=c, alpha=0.60, lw=0.3, edgecolor="white",
               zorder=3, rasterized=True)
    ax.plot([pos - 0.13, pos + 0.13], [np.median(s)] * 2, color="#222222",
            lw=1.6, zorder=5)
ax.axhline(0, color="#8A8A8A", ls="--", lw=0.7, zorder=1)
comb = np.concatenate([s0, s1])
n0 = len(s0)
ci = fc.bootstrap_ci(rng, comb, stat=lambda a: a[:n0].mean() - a[n0:].mean(),
                     n_boot=2000)
d = s1.mean() - s0.mean()
yb = max(s0.max(), s1.max()) + 0.5
ax.plot([0.14, 0.86], [yb, yb], color="#333333", lw=0.8)
ax.plot([0.14, 0.14], [yb - 0.18, yb + 0.18], color="#333333", lw=0.8)
ax.plot([0.86, 0.86], [yb - 0.18, yb + 0.18], color="#333333", lw=0.8)
ax.text(0.5, yb - 0.25,
        f"组间差值 = {d:.2f} 分/12月\n95% 置信区间 [{ci[0]:.2f}, {ci[1]:.2f}]",
        ha="center", va="bottom", fontsize=5.8)
ax.set_ylim(min(s0.min(), s1.min()) - 1.2, yb + 0.8)
ax.set_xticks([0, 1])
ax.set_xticklabels([f"对照组 (n={len(s0)})", f"治疗组 (n={len(s1)})"])
ax.set_ylabel("个体变化率（分/12月）")
ax.set_title("个体变化率异质性（雨云图）", fontsize=7.5)

# ---- E 状态转移 Sankey（基线 -> 中期 -> 末期）
ax = axs[2, 0]
T1 = np.histogram2d(base_state, mid_state, bins=4,
                    range=[[0, 4], [0, 4]])[0]
T2 = np.histogram2d(mid_state, end_state, bins=4,
                    range=[[0, 4], [0, 4]])[0]
colors = [fc.CB[1], fc.CB[2], fc.CB[0], "#999999"]   # 失访为灰色
left = [f"{STATE_NAME[i]} {int(T1.sum(axis=1)[i])}人" for i in range(4)]
right = [f"{STATE_NAME[i]} {int(T2.sum(axis=0)[i])}人" for i in range(4)]
fc.alluvial(ax, [T1, T2], STATE_NAME, colors, xstep=2.0, ymax=6.0,
            stage_names=["基线", "中期\n(12月)", "末期\n(36月)"],
            left_names=left, right_names=right, label_fontsize=4.5)
patches = [Rectangle((0, 0), 1, 1, fc=c, ec="none") for c in colors]
ax.legend(patches, STATE_NAME, loc="upper left", bbox_to_anchor=(0.0, 1.05),
          ncol=4, fontsize=6.0, frameon=False, handlelength=1.0,
          handleheight=0.8, columnspacing=0.8)
ax.set_title("状态转移（基线 → 中期 → 末期）", fontsize=7.5)

# ---- F 变化点与临床事件
ax = axs[2, 1]
mm = np.arange(0, 37)
ymat = (b0[:, None] + gain(mm[None, :], slope[:, None])
        + age_eff[:, None] + rng.normal(0, 3.5, (N, 37)))
zall = (ymat - ymat.mean()) / ymat.std()
mz = zall.mean(axis=0)
sz = zall.std(axis=0)
ax.fill_between(mm, mz - sz, mz + sz, color="#C9CDD3", alpha=0.80, lw=0,
                zorder=1)
ax.plot(mm, mz, color="#9AA0A6", lw=0.9, zorder=2)
spl = UnivariateSpline(mm, mz, k=3, s=2.2)
xs = np.linspace(0, 36, 400)
ax.plot(xs, spl(xs), color=fc.PALETTE["blue"], lw=1.8, zorder=3)
for (w0, w1), c, lab in [((10.5, 13.5), fc.CB[4], "候选变化点区间 1"),
                         ((22.5, 26.5), fc.CB[3], "候选变化点区间 2")]:
    ax.plot([w0, w1], [2.35, 2.35], lw=6, color=c, alpha=0.30,
            solid_capstyle="butt", zorder=4)
    ax.text((w0 + w1) / 2, 2.62, lab, ha="center", fontsize=5.8,
            color="#444444", zorder=5)
ax.axvline(12, color="#CCCCCC", lw=0.6, ls=":")
ax.axvline(24, color="#CCCCCC", lw=0.6, ls=":")
y0 = -2.35   # 底部事件时间轴
ax.annotate("", xy=(36, y0), xytext=(0, y0),
            arrowprops=dict(arrowstyle="-|>", color="#666666", lw=1.0),
            zorder=6)
for t, lab in [(12, "治疗策略调整"), (24, "医保政策落地"), (30, "强化随访")]:
    ax.annotate("", xy=(t, -0.35), xytext=(t, y0 + 0.18),
                arrowprops=dict(arrowstyle="-|>", lw=0.9, color="#8A8A8A"),
                zorder=6)
    ax.text(t, y0 - 0.30, f"{lab}\n(第{t}月)", ha="center", va="top",
            fontsize=5.6, color="#444444", zorder=6)
ax.set_ylim(-3.20, 3.15)
ax.set_xticks([0, 6, 12, 18, 24, 30, 36])
ax.set_xlabel("随访时间（月）")
ax.set_ylabel("标准化结局（z 分数）")
ax.set_title("总体轨迹、候选变化点与事件时间轴", fontsize=7.5)

# ================================================================== 导出
saved = fc.save_fig(fig, OUT / "fig10_纵向队列轨迹", dpi=300)
print("saved:", [str(p) for p in saved])
