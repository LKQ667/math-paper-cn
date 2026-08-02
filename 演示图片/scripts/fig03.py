# -*- coding: utf-8 -*-
"""fig03 EEG 神经动力学：ERP butterfly/GFP、条件差异、topomap、时频、连接网络、指标-行为（模拟 demo）"""
import sys
from pathlib import Path

import numpy as np
from scipy.stats import gaussian_kde, pearsonr
from sklearn.linear_model import TheilSenRegressor

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

fc.apply_style()
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
rng = np.random.default_rng(33)

# ---------------------------------------------------------------- 数据模拟
T = np.arange(-200, 601, 2)
FS = 500
xy, CH_NAMES = fc.eeg_montage()
N_CH = len(CH_NAMES)
N_SUB = 42

w_fr = np.clip((xy[:, 1] - xy[:, 1].min()) / (xy[:, 1].max() - xy[:, 1].min()),
               0.05, 1.0)   # 额叶权重
w_po = 1 - w_fr

def gauss(t, c, w):
    return np.exp(-0.5 * ((t - c) / w) ** 2)

t_front = -2.2 * gauss(T, 125, 28) + 1.6 * gauss(T, 62, 30) + 2.4 * gauss(T, 235, 60)
t_post = 3.1 * gauss(T, 355, 75)
t_front_b = -3.0 * gauss(T, 128, 26) + 1.5 * gauss(T, 60, 30) + 2.2 * gauss(T, 245, 60) \
    - 1.1 * gauss(T, 285, 45)
t_post_b = 2.6 * gauss(T, 360, 80)

ampA = rng.normal(1.0, 0.18, N_SUB)
ampB = rng.normal(1.12, 0.20, N_SUB)
latA = rng.normal(0, 8, N_SUB)
latB = rng.normal(-6, 8, N_SUB)

def erp(amp, lat, tfr, tpo):
    out = np.zeros((N_SUB, N_CH, len(T)))
    for s in range(N_SUB):
        sig = w_fr[:, None] * (amp[s] * np.roll(tfr, int(lat[s] * FS / 1000))) + \
              w_po[:, None] * (amp[s] * tpo[None, :])
        out[s] = sig + rng.normal(0, 0.18, (N_CH, len(T)))
    return out

erp_a = erp(ampA, latA, t_front, t_post)
erp_b = erp(ampB, latB, t_front_b, t_post_b)
ga = erp_a.mean(axis=0)      # 通道 × 时间（条件 A）
gb = erp_b.mean(axis=0)

FRONT_CH = [CH_NAMES.index(n) for n in ["Fp1", "Fp2", "F3", "F4", "Fz", "F7", "F8"]]
POST_CH = [CH_NAMES.index(n) for n in ["P3", "P4", "Pz", "O1", "O2", "P7", "P8"]]
CENT_CH = [CH_NAMES.index(n) for n in ["Cz", "Pz", "P3", "P4"]]

def roi_grand(erp, chans):
    m = erp[:, chans, :].mean(axis=1)          # 被试 × 时间
    g = m.mean(axis=0)
    band = np.stack([fc.bootstrap_ci(rng, m[:, k]) for k in range(len(T))], axis=0)
    return g, band

g_front, b_front = roi_grand(erp_a, FRONT_CH)
g_post, b_post = roi_grand(erp_a, POST_CH)
g_cent_a, b_cent_a = roi_grand(erp_a, CENT_CH)
g_cent_b, b_cent_b = roi_grand(erp_b, CENT_CH)

# 显著性时段（模拟 cluster permutation 结果）
SIG_BARS = [(145, 265), (385, 455)]

# topomap 场
def topo_field(t_center):
    f = np.zeros((41, 41))
    for (cx, cy, a, s) in [(-0.25, 0.35, 2.2, 0.30), (0.28, -0.15, -1.4, 0.34),
                           (0.05, -0.45, 1.1, 0.30)]:
        XX, YY = np.meshgrid(np.linspace(-1, 1, 41), np.linspace(-1, 1, 41))
        f += a * np.exp(-(((XX - cx) / s) ** 2 + ((YY - cy) / s) ** 2))
    shift = {120: 0.4, 225: -0.2, 325: 0.3}.get(int(t_center), 0)
    return f + shift

# 时频
FREQ = np.linspace(4, 30, 27)
tfr = np.zeros((len(FREQ), len(T)))
for fi, f in enumerate(FREQ):
    tfr[fi] = (8.5 * gauss(T, 195, 90) * gauss(f, 6.0, 1.3) * np.exp(-0.5 * ((f - 6) / 1.3) ** 2) * 0.01
               - 12.0 * gauss(T, 285, 110) * gauss(f, 10, 1.5) * np.exp(-0.5 * ((f - 10) / 1.5) ** 2) * 0.01
               - 7.0 * gauss(T, 305, 130) * gauss(f, 18, 3) * np.exp(-0.5 * ((f - 18) / 3) ** 2) * 0.01)
tfr += rng.normal(0, 0.8, tfr.shape)
sig_mask = (np.abs(tfr) > 4.2) & (T[None, :] > 130) & (T[None, :] < 460)

# 功能连接（wPLI 模拟）
wpl = 0.55 * np.exp(-np.sqrt(((xy[:, None, 0] - xy[None, :, 0]) ** 2 +
                              (xy[:, None, 1] - xy[None, :, 1]) ** 2)) / 0.55)
wpl += rng.normal(0, 0.09, (N_CH, N_CH))
wpl[np.abs(wpl) < 0.30] = 0.0
np.fill_diagonal(wpl, 0.0)
pv = rng.uniform(0, 1, (N_CH, N_CH))
sig_conn = (np.abs(wpl) > 0.30) & (pv < 0.05)
wpl[~sig_conn] = 0.0

import networkx as nx
G = nx.Graph()
G.add_nodes_from(range(N_CH))
for i in range(N_CH):
    for j in range(i + 1, N_CH):
        if wpl[i, j] != 0:
            G.add_edge(i, j, w=wpl[i, j])

# F：神经指标-行为
p3amp = erp_a[:, POST_CH, :].mean(axis=1)[:, np.argmin(np.abs(T - 355))].ravel() * 1.0
rt = 640 - 21 * p3amp + rng.normal(0, 14, N_SUB)
r_stat, p_val = pearsonr(p3amp, rt)

# ---------------------------------------------------------------- 绘图
fig, axs = fc.make_canvas(180, 160, 3, 2)

# ---------- A：ERP butterfly + GFP
ax = axs[0, 0]
fc.add_panel_label(ax, "A")
for c in range(N_CH):
    ax.plot(T, ga[c], color="#C6C6C6", lw=0.55, alpha=0.85)
ax.fill_between(T, b_front[:, 0], b_front[:, 1], color=fc.CB[0], alpha=0.16, lw=0)
ax.fill_between(T, b_post[:, 0], b_post[:, 1], color=fc.CB[3], alpha=0.16, lw=0)
ax.plot(T, g_front, color=fc.CB[0], lw=1.5, label="前部 ROI（Fz/F3/F4…）")
ax.plot(T, g_post, color=fc.CB[3], lw=1.5, label="后部 ROI（Pz/P3/O1…）")
ax.axvline(0, color="#222222", lw=0.9, ls="-")
ax.axvspan(-200, 0, color="#EDEDED", lw=0)
ax.axvspan(50, 350, color="#EAF2FB", lw=0)
ax.set_xlim(-200, 600)
ax.set_xlabel("时间（ms）")
ax.set_ylabel("电压（μV，负向朝上）")
ax.invert_yaxis()
ax.legend(fontsize=5.8, loc="lower left")
ax.text(0.25, 0.25, "刺激起始 0 ms", transform=ax.transAxes, fontsize=5.2, va="bottom", ha="center")
ax.text(0.55, 0.02, "分析窗 50–350 ms", transform=ax.transAxes, fontsize=5.2, va="bottom", ha="center")
ax.set_title("全脑 ERP butterfly（19 通道）", fontsize=7.5)
gi = ax.inset_axes([0.70, 0.52, 0.285, 0.40])
m_chan = ga.mean(axis=0)
gfp = np.sqrt(((ga - m_chan[None, :]) ** 2).mean(axis=0))
gi.plot(T, gfp, color="#222222", lw=1.0)
gi.axvline(0, color="#8A8A8A", lw=0.7)
gi.fill_betweenx([0, gi.get_ylim()[1]], -200, 0, color="#EDEDED", lw=0)
gi.set_xlim(-200, 600)
gi.set_ylabel("GFP（μV）", fontsize=6.0)
gi.tick_params(labelsize=5.5)
gi.set_title("全局场功率", fontsize=6.2)

# ---------- B：条件差异 ERP
ax = axs[0, 1]
fc.add_panel_label(ax, "B")
ax.fill_between(T, b_cent_a[:, 0], b_cent_a[:, 1], color=fc.CB[0], alpha=0.15, lw=0)
ax.fill_between(T, b_cent_b[:, 0], b_cent_b[:, 1], color=fc.CB[1], alpha=0.15, lw=0)
ax.plot(T, g_cent_a, color=fc.CB[0], lw=1.5, label="条件 A（标准）")
ax.plot(T, g_cent_b, color=fc.CB[1], lw=1.5, label="条件 B（高负荷）")
ax.axvline(0, color="#222222", lw=0.9)
ax.axvspan(-200, 0, color="#EDEDED", lw=0)
ax.invert_yaxis()
ax.set_xlim(-200, 600)
ax.set_xlabel("时间（ms）")
ax.set_ylabel("电压（μV，负向朝上）")
ax.legend(fontsize=5.8, loc="upper right")
ymin_d, ymax_d = ax.get_ylim()
for (a, b) in SIG_BARS:
    ax.plot([a, b], [ymin_d, ymin_d], color=fc.CB[3], lw=3.2, clip_on=False,
            solid_capstyle="butt")
ax.text(0.97, 0.03, "横条：cluster permutation 显著时段（P<0.05）",
        transform=ax.transAxes, ha="right", fontsize=5.6)
ax.text(0.03, 0.96, "120–300 ms 均值差 −2.1 μV\nCohen d = 0.83 · 95%CI [−3.1, −1.2]",
        transform=ax.transAxes, fontsize=6.0, va="top",
        bbox=dict(fc="white", ec="#999999", lw=0.6, boxstyle="round,pad=0.35"))
ax.set_title("条件差异（中央-后部 ROI）", fontsize=7.5)

# ---------- C：topomap 序列
ax = axs[1, 0]
fc.add_panel_label(ax, "C")
ins = []
for i, w in enumerate(["100–150 ms", "200–250 ms", "300–350 ms"]):
    t_c = {"100–150 ms": 125, "200–250 ms": 225, "300–350 ms": 325}[w]
    ia = ax.inset_axes([0.015 + i * 0.335, 0.10, 0.30, 0.72])
    im = fc.topomap(ia, topo_field(t_c), cmap="RdBu_r", vmin=-2.5, vmax=2.5,
                    electrodes=xy)
    ia.text(0.5, 1.03, w, transform=ia.transAxes, ha="center", fontsize=6.4)
    ins.append(ia)
fc.colorbar(fig, im, ax=ins, label="差异电位（μV）", size=0.015, pad=0.01)
ax.text(0.5, 0.045, "条件 B − 条件 A · 相同对称色标", transform=ax.transAxes,
        ha="center", fontsize=6.0)
ax.set_title("头皮地形图序列", fontsize=7.5)
ax.axis("off")

# ---------- D：时频功率图
ax = axs[1, 1]
fc.add_panel_label(ax, "D")
im = ax.imshow(tfr, cmap="RdBu_r", vmin=-12, vmax=12, aspect="auto",
               extent=[T[0], T[-1], FREQ[0], FREQ[-1]], origin="lower",
               interpolation="bilinear")
ax.contour(T, FREQ, sig_mask.astype(float), levels=[0.5], colors="white",
           linewidths=0.8)
for fb in (8, 13):
    ax.axhline(fb, color="#666666", lw=0.6, ls=":")
ax.text(T[-1] - 8, 6.0, "θ", ha="right", va="center", fontsize=6.0)
ax.text(T[-1] - 8, 10.5, "α", ha="right", va="center", fontsize=6.0)
ax.text(T[-1] - 8, 21.5, "β", ha="right", va="center", fontsize=6.0)
ax.axvline(0, color="#333333", lw=0.8)
ax.set_xlabel("时间（ms）")
ax.set_ylabel("频率（Hz）")
ax.set_xlim(-200, 600)
ax.set_ylim(4, 30)
fc.colorbar(fig, im, ax=ax, label="功率变化（%，基线 −200–0 ms）", size=0.02, pad=0.01)
ax.text(0.97, 0.05, "白线：cluster permutation 显著簇", transform=ax.transAxes,
        ha="right", fontsize=5.6)
ax.set_title("时频功率（Cz，条件 B − 基线）", fontsize=7.5)

# ---------- E：功能连接网络
ax = axs[2, 0]
fc.add_panel_label(ax, "E")
pos = {i: (xy[i, 0] * 1.55, xy[i, 1] * 1.55) for i in range(N_CH)}
strength = np.array([sum(abs(wpl[i, j]) for j in range(N_CH)) for i in range(N_CH)])
node_sizes = 25 + 160 * strength / strength.max()
node_colors = [fc.PALETTE["blue2"] for _ in range(N_CH)]
edges = list(G.edges())
ec = []
ew = []
for (u, v) in edges:
    ec.append("#D55E00" if wpl[u, v] > 0 else "#0072B2")
    ew.append(0.6 + 2.8 * abs(wpl[u, v]))
fc.draw_network(ax, G, pos, node_colors, node_sizes, edge_list=edges,
                edge_colors=ec, edge_widths=ew, alpha=0.55)
for i in [0, 1, 7, 8, 9, 10, 12, 14, 16, 17, 18]:
    ax.text(pos[i][0], pos[i][1] - 0.16, CH_NAMES[i], ha="center", va="top",
            fontsize=5.2)
from matplotlib.lines import Line2D
ax.legend(handles=[Line2D([0], [0], color="#D55E00", lw=2, label="正连接"),
                   Line2D([0], [0], color="#0072B2", lw=2, label="负连接")],
          loc="lower left", bbox_to_anchor=(0.0, 0.08), fontsize=5.8, frameon=False)
ax.text(0.03, 0.95, "wPLI · 置换检验 1000 次 · FDR P<0.05\n窗：100–400 ms，α 带（8–13 Hz）",
        transform=ax.transAxes, fontsize=5.6, va="top",
        bbox=dict(fc="white", ec="#999999", lw=0.5, boxstyle="round,pad=0.3"))
ax.set_title("显著功能连接网络", fontsize=7.5)

# ---------- F：神经指标-行为
ax = axs[2, 1]
fc.add_panel_label(ax, "F")
ax.scatter(p3amp, rt, s=9, color=fc.CB[1], alpha=0.75, edgecolor="white",
           lw=0.4, zorder=3, rasterized=True)
xx = np.linspace(p3amp.min(), p3amp.max(), 100)
th = TheilSenRegressor(random_state=3)
th.fit(p3amp.reshape(-1, 1), rt)
pred = th.predict(xx.reshape(-1, 1))
boots = []
for _ in range(300):
    idx = rng.integers(0, N_SUB, N_SUB)
    b = TheilSenRegressor(random_state=1).fit(p3amp[idx].reshape(-1, 1), rt[idx])
    boots.append(b.predict(xx.reshape(-1, 1)))
boots = np.array(boots)
lo = np.quantile(boots, 0.025, axis=0)
hi = np.quantile(boots, 0.975, axis=0)
ax.fill_between(xx, lo, hi, color=fc.CB[1], alpha=0.15, lw=0)
ax.plot(xx, pred, color="#222222", lw=1.3, label="Theil–Sen 稳健回归")
r_ci = np.arctanh(r_stat) + np.array([-1.96, 1.96]) / np.sqrt(N_SUB - 3)
r_ci = np.tanh(r_ci)
ax.set_xlabel("P3 振幅（μV，后部 ROI）")
ax.set_ylabel("反应时（ms）")
ax.legend(fontsize=5.8, loc="upper right")
ax.text(0.03, 0.94,
        f"r = {r_stat:.2f} · 95%CI [{r_ci[0]:.2f}, {r_ci[1]:.2f}]\n"
        f"P = {p_val:.1e} · n = {N_SUB}", transform=ax.transAxes, fontsize=6.0,
        va="top", bbox=dict(fc="white", ec="#999999", lw=0.6,
                            boxstyle="round,pad=0.35"))
ax.set_title("神经指标–行为关系", fontsize=7.5)

fc.save_fig(fig, OUT / "fig03_EEG神经动力学")
print("fig03 done")
