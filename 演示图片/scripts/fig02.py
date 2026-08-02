# -*- coding: utf-8 -*-
"""fig02 临床生存预后：纳入流程、KM、Cox 森林、时间依赖 AUC、校准/DCA、风险分布（模拟 demo）"""
import sys
from pathlib import Path

import numpy as np
from scipy import stats
from scipy.stats import gaussian_kde

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

fc.apply_style()
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
rng = np.random.default_rng(22)

# ---------------------------------------------------------------- 数据模拟
N_PAT = 900
group = rng.choice(["低风险", "中风险", "高风险"], N_PAT, p=[0.42, 0.34, 0.24])
lam = {"低风险": 0.012, "中风险": 0.025, "高风险": 0.045}
t_event = np.array([rng.exponential(1 / lam[g]) for g in group])
t_censor = rng.uniform(6, 60, N_PAT)
time = np.minimum(t_event, t_censor)
event = t_event < t_censor
FOLLOW_MAX = 60


def logrank_p(groups, times, evs):
    times = np.asarray(times)
    evs = np.asarray(evs, bool)
    uni = np.unique(times[evs])
    gl = np.unique(groups)
    K = len(gl)
    O = np.zeros(K)
    E = np.zeros(K)
    V = np.zeros((K, K))
    for ti in uni:
        at_risk = times >= ti
        N = at_risk.sum()
        d_tot = evs[at_risk].sum()
        if d_tot < 2 or N < 2:
            continue
        for a in range(K):
            ga = (groups == gl[a]) & at_risk
            na = ga.sum()
            da = (evs & ga).sum()
            O[a] += da
            E[a] += da * na / N
            for b in range(K):
                nb = (groups == gl[b])[at_risk].sum()
                cov = (d_tot * na * (N - na) / (N * N * (N - 1))) if a == b else \
                    -d_tot * na * nb / (N * N * (N - 1))
                V[a, b] += cov
    diff = O - E
    Vsub = np.linalg.pinv(V[:K - 1, :K - 1])
    chi2 = diff[:K - 1] @ Vsub @ diff[:K - 1]
    return 1 - stats.chi2.cdf(chi2, K - 1)


logrank_pval = logrank_p(group, time, event)

# 多变量 Cox 模拟（HR / CI / P）
cox_rows = [
    ("年龄（每 +10 岁）", 1.12, 1.05, 1.20, 0.001),
    ("性别（男 vs 女）", 1.08, 0.91, 1.29, 0.372),
    ("分期 III–IV（vs I–II）", 1.95, 1.52, 2.50, "<0.001"),
    ("体能状态 ≥2（vs 0–1）", 1.46, 1.16, 1.84, 0.001),
    ("联合治疗（vs 标准）", 0.72, 0.58, 0.89, 0.003),
    ("生物标志物高（vs 低）", 1.88, 1.47, 2.40, "<0.001"),
    ("白蛋白 <35 g/L", 1.31, 1.02, 1.68, 0.034),
]
cox_labels = [r[0] for r in cox_rows]
cox_hr = np.array([r[1] for r in cox_rows])
cox_lo = np.array([r[2] for r in cox_rows])
cox_hi = np.array([r[3] for r in cox_rows])
cox_p = [r[4] for r in cox_rows]

# 时间依赖 AUC（训练/验证）与 C-index
t_pts = np.arange(12, 61, 6)
auc_tr = 0.745 - 0.045 * (t_pts / 60) + rng.normal(0, 0.004, len(t_pts))
auc_va = 0.716 - 0.055 * (t_pts / 60) + rng.normal(0, 0.004, len(t_pts))
tr_lo = auc_tr - 0.032
tr_hi = auc_tr + 0.032
va_lo = auc_va - 0.034
va_hi = auc_va + 0.034

# 风险预测概率（训练 672 / 验证 228）
n_tr, n_va = 672, 228
risk_tr = 1 / (1 + np.exp(-(rng.normal(0, 0.9, n_tr) + 0.9 * (group[:n_tr] == "高风险"))))
risk_va = 1 / (1 + np.exp(-(rng.normal(0, 0.9, n_va) + 0.9 * (group[n_tr:] == "高风险"))))
ev3_tr = rng.random(n_tr) < (0.12 + 0.55 * risk_tr)
ev3_va = rng.random(n_va) < (0.12 + 0.55 * risk_va)

# 校准分箱 + bootstrap 带
xb, yb, nb = fc.calibration_bins(np.r_[ev3_tr.astype(int), ev3_va.astype(int)],
                                 np.r_[risk_tr, risk_va], n_bins=8)
all_ev = np.r_[ev3_tr.astype(int), ev3_va.astype(int)]
all_risk = np.r_[risk_tr, risk_va]
band_lo, band_hi = [], []
for k, (x0, y0) in enumerate(zip(xb, yb)):
    m = (all_risk >= (k / 8)) & (all_risk < ((k + 1) / 8))
    if k == 7:
        m = all_risk >= 7 / 8
    if m.sum() < 5:
        band_lo.append(np.nan)
        band_hi.append(np.nan)
        continue
    lo, hi = fc.bootstrap_ci(rng, all_ev[m], stat=np.mean, n_boot=800)
    band_lo.append(lo)
    band_hi.append(hi)
band_lo = np.array(band_lo)
band_hi = np.array(band_hi)

# DCA 曲线
thr = np.linspace(0.02, 0.5, 60)
prevalence = np.r_[ev3_tr.astype(int), ev3_va.astype(int)].mean()
dc_vals = []
for t in thr:
    pos = all_risk >= t
    tp = np.mean(all_ev[pos]) * pos.mean() if pos.sum() > 0 else 0
    fp = (1 - np.mean(all_ev[pos])) * pos.mean() if pos.sum() > 0 else 0
    dc_vals.append(tp - (t / (1 - t)) * fp)
dc_vals = np.array(dc_vals)
nb_all = prevalence - (thr / (1 - thr)) * (1 - prevalence)

# bootstrap 系数分布（关键变量）
boot_vars = ["年龄", "分期", "生物标志物", "联合治疗", "白蛋白"]
boot_mean = [0.11, 0.67, 0.63, -0.33, 0.27]
boot_sd = [0.035, 0.13, 0.12, 0.11, 0.13]
boot_samples = {v: rng.normal(m, s, 800) for v, m, s in zip(boot_vars, boot_mean, boot_sd)}

# ---------------------------------------------------------------- 绘图
fig, axs = fc.make_canvas(180, 165, 3, 2)

# ---------- A：患者纳入流程图
ax = axs[0, 0]
fc.add_panel_label(ax, "A")
ax.set_xlim(0, 10)
ax.set_ylim(0, 12.5)
fc.flow_box(ax, 5.0, 11.4, 5.6, 1.2, "原始病例 n = 1,248", fc="#E8EDF4", bold=True)
fc.flow_arrow(ax, 5.0, 10.7, 5.0, 9.7)
fc.flow_box(ax, 5.0, 9.0, 9.2, 2.6,
            "排除 n = 348（27.9%）\n随访时间缺失 214 · 结局不全 96 · 数据错误 38",
            fc="#F7E8E6", ec=fc.PALETTE["coral"])
fc.flow_arrow(ax, 5.0, 7.6, 5.0, 6.4)
fc.flow_box(ax, 5.0, 5.7, 5.2, 1.2, "纳入队列 n = 900", fc="#EDF5EC", bold=True)
fc.flow_arrow(ax, 4.0, 5.0, 2.9, 3.8)
fc.flow_box(ax, 2.4, 3.0, 4.0, 1.5, "训练队列 n = 672\n（75%，分层随机）")
fc.flow_arrow(ax, 6.0, 5.0, 7.1, 3.8)
fc.flow_box(ax, 7.6, 3.0, 4.0, 1.5, "验证队列 n = 228\n（25%）")
ax.text(0.5, 0.985, "患者纳入流程（2018.1–2025.6 随访）", transform=ax.transAxes,
        ha="center", fontsize=6.6)
ax.axis("off")

# ---------- B：KM 曲线
ax = axs[0, 1]
fc.add_panel_label(ax, "B")
order = ["低风险", "中风险", "高风险"]
cols = [fc.CB[0], fc.CB[1], fc.CB[3]]
tmax = min(FOLLOW_MAX, np.percentile(time, 99))
for g, c in zip(order, cols):
    m = group == g
    fc.km_curve(ax, time[m], event[m], c, label=f"{g}（n={m.sum()}，事件 {event[m].sum()}）")
ax.set_xlim(0, tmax)
ax.set_ylim(0, 1.04)
ax.set_xlabel("随访时间（月）")
ax.set_ylabel("总生存概率")
ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
p_txt = "<0.001" if logrank_pval < 0.001 else f"{logrank_pval:.3f}"
ax.legend(loc="upper right", fontsize=5.8, title=f"log-rank P = {p_txt}",
          title_fontsize=6.0)
fc.at_risk_table(ax, [0, 12, 24, 36, 48],
                 [(g, time[group == g]) for g in order], tmax)
ax.set_title("Kaplan–Meier 生存曲线", fontsize=7.5)

# ---------- C：多变量 Cox 森林图
ax = axs[1, 0]
fc.add_panel_label(ax, "C")
lhr = np.log(cox_hr)
llo = np.log(cox_lo)
lhi = np.log(cox_hi)
fc.forest_plot(ax, cox_labels, lhr, llo, lhi, ref=0.0, unit="")
ax.set_xticks(np.log([0.5, 1, 2]))
ax.set_xticklabels(["0.5", "1", "2"])
ax.set_xlim(-1.15, 3.1)
ax.set_ylim(-0.75, 6.65)
ax.set_xlabel("HR（95% CI，对数尺度）")
ax.set_title("多变量 Cox 回归森林图", fontsize=7.5)
ypos = np.arange(len(cox_labels))[::-1]
vx = {"hr": 1.52, "ci": 2.06, "p": 2.58}
ax.text(vx["hr"], 6.55, "HR", fontsize=6.0, ha="center", fontweight="bold")
ax.text(vx["ci"], 6.55, "95% CI", fontsize=6.0, ha="center", fontweight="bold")
ax.text(vx["p"], 6.55, "P", fontsize=6.0, ha="center", fontweight="bold")
for i, (h, lo, hi, p) in enumerate(zip(cox_hr, cox_lo, cox_hi, cox_p)):
    ax.text(vx["hr"], ypos[i], f"{h:.2f}", fontsize=6.0, ha="center")
    ax.text(vx["ci"], ypos[i], f"{lo:.2f}–{hi:.2f}", fontsize=6.0, ha="center")
    ax.text(vx["p"], ypos[i], f"{p}", fontsize=5.5, ha="center")
ax.text(0.02, -0.45, "注：HR 对应单位变化（如年龄每增 10 岁）；参考组见变量名",
        transform=ax.transAxes, fontsize=5.4)

# ---------- D：时间依赖判别性能
ax = axs[1, 1]
fc.add_panel_label(ax, "D")
ax.fill_between(t_pts, tr_lo, tr_hi, color=fc.CB[0], alpha=0.15, lw=0)
ax.fill_between(t_pts, va_lo, va_hi, color=fc.CB[1], alpha=0.15, lw=0)
ax.plot(t_pts, auc_tr, "o-", color=fc.CB[0], ms=3, lw=1.3, label="训练队列")
ax.plot(t_pts, auc_va, "s-", color=fc.CB[1], ms=3, lw=1.3, label="验证队列")
ax.axhline(0.5, ls="--", color="#8A8A8A", lw=0.7)
ax.set_xlim(10, 62)
ax.set_ylim(0.5, 0.85)
ax.set_xlabel("随访时间（月）")
ax.set_ylabel("时间依赖 AUC")
ax.legend(fontsize=5.8, loc="lower left")
ax.text(0.98, 0.98, "UNO 估计 · bootstrap 95% CI",
        transform=ax.transAxes, ha="right", va="top", fontsize=5.8)
ax.text(0.98, 0.80, "训练 C-index = 0.742（0.712–0.772）\n验证 C-index = 0.718（0.689–0.748）",
        transform=ax.transAxes, fontsize=6.0, va="top", ha="right",
        bbox=dict(fc="white", ec="#999999", lw=0.6, boxstyle="round,pad=0.35"))
ax.set_title("时间依赖判别性能", fontsize=7.5)

# ---------- E：校准曲线 + DCA
ax = axs[2, 0]
fc.add_panel_label(ax, "E")
ca = ax.inset_axes([0.055, 0.50, 0.90, 0.44])
ca.plot([0, 1], [0, 1], ls="--", color="#8A8A8A", lw=0.8, label="理想校准")
m = ~np.isnan(band_lo)
ca.fill_between(xb[m], band_lo[m], band_hi[m], color=fc.CB[1], alpha=0.18, lw=0)
ca.plot(xb, yb, "o-", color=fc.CB[1], ms=3.2, lw=1.2, label="模型（bootstrap 校正）")
ca.plot([], [], lw=5, color=fc.CB[1], alpha=0.2, label="95% 带")
ca.set_xlim(0, 1)
ca.set_ylim(0, 1)
ca.set_xlabel("预测概率", fontsize=6.5)
ca.set_ylabel("观察事件率", fontsize=6.5)
ca.legend(fontsize=5.5, loc="upper left")
ca.set_title("校准曲线（3 年）", fontsize=6.8)
ca.tick_params(labelsize=5.5)
da = ax.inset_axes([0.055, 0.04, 0.90, 0.40])
da.plot(thr, dc_vals, color=fc.CB[4], lw=1.3, label="预后模型")
da.plot(thr, nb_all, color="#8A8A8A", lw=1.0, ls="--", label="全部治疗")
da.plot(thr, np.zeros_like(thr), color="#8A8A8A", lw=1.0, ls=":", label="全部不治疗")
da.axhline(0, color="#DDDDDD", lw=0.6)
da.set_xlim(0.02, 0.5)
da.set_xlabel("阈值概率", fontsize=6.5)
da.set_ylabel("净获益", fontsize=6.5)
da.legend(fontsize=5.5, loc="upper right")
da.set_title("决策曲线分析（DCA）", fontsize=6.8)
da.tick_params(labelsize=5.5)
ax.axis("off")

# ---------- F：风险分布 + 系数稳定性
ax = axs[2, 1]
fc.add_panel_label(ax, "F")
rl = ax.inset_axes([0.03, 0.05, 0.46, 0.90])
for i, (data, lab, col) in enumerate([(risk_tr, "训练", fc.CB[0]),
                                      (risk_va, "验证", fc.CB[1])]):
    kd = gaussian_kde(data, bw_method=0.12)
    xx = np.linspace(0, 1, 200)
    yy = kd(xx)
    yy = yy / yy.max() * 0.62
    side = 1 if i == 0 else -1
    rl.fill_between(xx, i + 0.06, i + 0.06 + side * yy, color=col, alpha=0.45, lw=0)
    rl.plot(xx, i + 0.06 + side * yy, color=col, lw=1.0)
    rng2 = rng
    jx = data + rng2.uniform(-0.045, 0.045, len(data))
    rl.scatter(jx, i + 0.06 - side * 0.16 * np.ones_like(jx) + rng2.uniform(-0.03, 0.03, len(data)),
               s=1.2, color=col, alpha=0.4, rasterized=True)
    rl.plot([np.median(data)] * 2, [i - 0.1, i + 0.08], color="#333333", lw=0.9)
    rl.text(0.985, i + 0.24 if i == 0 else i - 0.28, lab, ha="right",
            va="center", fontsize=6.5, color=col, fontweight="bold")
rl.set_xlim(-0.12, 1.12)
rl.set_ylim(-0.5, 1.15)
rl.set_yticks([])
rl.set_xlabel("预测风险概率", fontsize=6.5)
rl.set_title("个体风险分布（雨云图）", fontsize=6.8)
rl.tick_params(labelsize=5.5)
rr = ax.inset_axes([0.53, 0.05, 0.44, 0.90])
for i, v in enumerate(boot_vars):
    kd = gaussian_kde(boot_samples[v], bw_method=0.12)
    xx = np.linspace(boot_samples[v].min() * 1.2, boot_samples[v].max() * 1.2, 200)
    yy = kd(xx)
    yy = yy / yy.max() * 0.6
    rr.fill_between(xx, i + 0.06, i + 0.06 + yy, color=fc.PALETTE["blue2"],
                    alpha=0.35, lw=0)
    rr.plot(xx, i + 0.06 + yy, color=fc.PALETTE["blue2"], lw=0.8)
    rr.plot([0, 0], [i - 0.05, i + 0.7], color="#8A8A8A", lw=0.7, ls=":")
    rr.text(-0.42, i + 0.06, v, ha="right", va="center", fontsize=6.2)
rr.set_xlim(-0.5, 0.55)
rr.set_ylim(-0.1, len(boot_vars) - 0.05)
rr.set_yticks([])
rr.set_xlabel("bootstrap 系数 (log HR)", fontsize=6.5)
rr.set_title("变量系数稳定性（800×bootstrap）", fontsize=6.8)
rr.tick_params(labelsize=5.5)
ax.axis("off")

fc.save_fig(fig, OUT / "fig02_临床生存预后")
print("fig02 done")
