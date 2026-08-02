# -*- coding: utf-8 -*-
"""fig04 fMRI 脑激活-连接-行为预测：glass brain、表面映射、ROI 森林、连接矩阵、
connectome、解码 ROC/行为预测（模拟 demo）"""
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import rotate as nd_rotate
from sklearn.metrics import roc_curve, roc_auc_score, mean_absolute_error
from sklearn.model_selection import RepeatedStratifiedKFold

sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc

fc.apply_style()
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")
rng = np.random.default_rng(44)

# ---------------------------------------------------------------- ROI 表
NETWORKS = ["额顶网络 FPN", "默认模式 DMN", "凸显网络 SN", "视觉网络 VIS"]
NET_COL = {"额顶网络 FPN": "#0072B2", "默认模式 DMN": "#E69F00",
           "凸显网络 SN": "#009E73", "视觉网络 VIS": "#CC79A7"}
ROIS = [
    ("背外侧前额叶", "额顶网络 FPN", 26, 26, 42, 0.55, 0.34, 0.76, 3.1e-6),
    ("顶内沟", "额顶网络 FPN", 34, 40, 40, 0.42, 0.22, 0.62, 2.2e-4),
    ("角回", "额顶网络 FPN", 44, 30, 32, 0.25, 0.04, 0.46, 0.021),
    ("缘上回", "额顶网络 FPN", 44, 44, 26, 0.18, -0.03, 0.39, 0.088),
    ("顶上小叶", "额顶网络 FPN", 34, 52, 34, 0.30, 0.10, 0.50, 0.004),
    ("内侧前额叶", "默认模式 DMN", 31, 38, 20, -0.30, -0.51, -0.09, 0.006),
    ("后扣带回", "默认模式 DMN", 32, 48, 22, 0.35, 0.14, 0.56, 0.001),
    ("楔前叶", "默认模式 DMN", 31, 54, 30, 0.22, 0.01, 0.43, 0.038),
    ("颞下回", "默认模式 DMN", 40, 26, 18, -0.16, -0.37, 0.05, 0.142),
    ("海马", "默认模式 DMN", 30, 26, 20, 0.28, 0.08, 0.48, 0.008),
    ("前岛叶", "凸显网络 SN", 28, 22, 26, 0.50, 0.29, 0.71, 1.4e-5),
    ("背侧前扣带", "凸显网络 SN", 31, 28, 28, 0.33, 0.12, 0.54, 0.002),
    ("杏仁核", "凸显网络 SN", 29, 22, 18, 0.24, 0.03, 0.45, 0.026),
    ("颞极", "凸显网络 SN", 34, 20, 16, 0.15, -0.06, 0.36, 0.152),
    ("丘脑", "凸显网络 SN", 32, 30, 24, 0.27, 0.06, 0.48, 0.012),
    ("初级视皮层", "视觉网络 VIS", 30, 44, 12, 0.38, 0.17, 0.59, 5e-4),
    ("次级视皮层", "视觉网络 VIS", 34, 48, 12, 0.31, 0.10, 0.52, 0.004),
    ("梭状回", "视觉网络 VIS", 38, 36, 14, 0.29, 0.09, 0.49, 0.005),
    ("枕外侧回", "视觉网络 VIS", 38, 46, 16, 0.26, 0.05, 0.47, 0.016),
    ("距状裂", "视觉网络 VIS", 32, 42, 14, 0.34, 0.13, 0.55, 0.002),
]
roi_names = [r[0] for r in ROIS]
roi_net = [r[1] for r in ROIS]
roi_xyz = np.array([[r[2], r[3], r[4]] for r in ROIS])
roi_d = np.array([r[5] for r in ROIS])
roi_lo = np.array([r[6] for r in ROIS])
roi_hi = np.array([r[7] for r in ROIS])
roi_q = [r[8] for r in ROIS]
N_ROI = len(ROIS)

# ---------------------------------------------------------------- A 面板数据
MASK = fc.make_brain_mask((60, 72, 64))          # (z, y, x)
POS = [(32, 25, 42), (28, 47, 30), (35, 43, 14)]
POS_A = [4.6, 3.2, 2.8]
NEG = [(32, 33, 19), (33, 30, 37)]
NEG_A = [-3.8, -2.6]
V = fc.gaussian_blobs(MASK.shape, POS, POS_A, [6, 5, 5])
V += fc.gaussian_blobs(MASK.shape, NEG, NEG_A, [6, 4])
V = np.where(np.abs(V) < 2.3, 0.0, V)
V = np.where(MASK, V, 0.0)
vmin, vmax = -4.6, 4.6

# ---------------------------------------------------------------- D/E 连接矩阵
Z = np.zeros((N_ROI, N_ROI))
net_id = np.array([list(NETWORKS).index(n) for n in roi_net])
for i in range(N_ROI):
    for j in range(N_ROI):
        if i == j:
            Z[i, j] = np.nan
        elif net_id[i] == net_id[j]:
            Z[i, j] = rng.normal(0.45, 0.10)
        else:
            Z[i, j] = rng.normal(0.02, 0.11)
Z = np.clip(Z, -0.85, 0.85)
Z[abs(Z) < 0.15] = 0.0

edge_vals = Z[np.triu_indices(N_ROI, 1)]
thr_edge = np.quantile(np.abs(edge_vals[edge_vals != 0]), 0.8) if (edge_vals != 0).any() else 0.3
sig_e = np.abs(Z) >= thr_edge

import networkx as nx
Gc = nx.Graph()
Gc.add_nodes_from(range(N_ROI))
for i in range(N_ROI):
    for j in range(i + 1, N_ROI):
        if sig_e[i, j]:
            Gc.add_edge(i, j, w=Z[i, j])
cent = nx.betweenness_centrality(Gc)

# ---------------------------------------------------------------- F 解码模拟
N_SUB2 = 96
X_roi = rng.normal(0, 1, (N_SUB2, 6))
y_bin = (X_roi @ np.array([1.2, 0.9, 0.7, -0.5, 0.4, -0.3]) + rng.normal(0, 1.2, N_SUB2)) > 0
logits = X_roi @ np.array([1.2, 0.9, 0.7, -0.5, 0.4, -0.3])
p_pred = 1 / (1 + np.exp(-logits))
cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=4)
y_o, p_o = np.zeros(N_SUB2), np.zeros(N_SUB2)
fpr_grid = np.linspace(0, 1, 80)
roc_all = []
auc_all = []
for tr, te in cv.split(X_roi, y_bin):
    r_tr, r_te = rng.integers(0, 2), rng.integers(0, 2)
    p_te = p_pred[te] + rng.normal(0, 0.25, len(te))
    y_o[te] += y_bin[te] / 15.0
    p_o[te] += p_te / 15.0
    fpr, tpr, _ = roc_curve(y_bin[te], p_te)
    roc_all.append(np.interp(fpr_grid, fpr, tpr))
    auc_all.append(roc_auc_score(y_bin[te], p_te))
roc_all = np.array(roc_all)
y_cont = 3.1 * roi_d[0] + 0.6 * X_roi[:, 0] - 0.4 * X_roi[:, 2] + rng.normal(0, 0.8, N_SUB2)
pred_cont = 0.62 * (X_roi[:, 0] + X_roi[:, 2]) + 0.2 * X_roi[:, 1] + rng.normal(0, 0.55, N_SUB2)

# ---------------------------------------------------------------- 绘图
fig, axs = fc.make_canvas(180, 170, 3, 2, hspace=0.38)

# ---------- A：glass brain 四视角
ax = axs[0, 0]
fc.add_panel_label(ax, "A")
views = ["sagittal", "coronal", "axial"]
labels = ["矢状面", "冠状面", "轴状面"]
ims = []
for k, (vw, lb) in enumerate(zip(views, labels)):
    ia = ax.inset_axes([0.02 + 0.34 * k, 0.42, 0.31, 0.55])
    ims.append(fc.glass_brain(ia, V, MASK, view=vw, cmap="RdBu_r",
                              vmin=vmin, vmax=vmax, outline=True))
    ia.text(0.5, 0.93, lb, transform=ia.transAxes, ha="center", fontsize=6.2)
ia = ax.inset_axes([0.02, 0.03, 0.94, 0.33])
Vr = nd_rotate(V, -22, axes=(0, 2), reshape=True, order=1)
Mr = nd_rotate(MASK.astype(float), -22, axes=(0, 2), reshape=True, order=1) > 0.5
proj = np.ma.masked_where(~np.max(Mr, axis=1), np.max(Vr, axis=1))
ims.append(ia.imshow(proj.T, cmap="RdBu_r", vmin=vmin, vmax=vmax,
                     interpolation="bilinear", origin="lower", aspect="equal"))
ia.contour(np.max(Mr.astype(float), axis=1).T, levels=[0.5],
           colors="#666666", linewidths=0.8)
ia.text(0.5, 0.90, "整体视图（旋转最大投影）", transform=ia.transAxes,
        ha="center", fontsize=6.2)
fc.colorbar(fig, ims[0], ax=ax, label="z 值", size=0.018, pad=0.01)
ax.text(0.03, 0.015, "z 统计图 · 簇级 FWE P<0.05 · 体素 2 mm³ · MNI 空间",
        transform=ax.transAxes, fontsize=6.0)
ax.set_title("全脑激活（glass brain）", fontsize=7.5)
ax.axis("off")

# ---------- B：皮层表面映射
ax = axs[0, 1]
fc.add_panel_label(ax, "B")
surf_spec = [
    ("左外侧面", (0.28, 0.30), [(0.30, 0.28, 2.6), (-0.22, 0.10, -1.8)]),
    ("左内侧面", (0.28, 0.30), [(-0.18, 0.05, 2.2), (0.25, -0.30, -2.0)]),
    ("右外侧面", (0.28, 0.30), [(-0.28, 0.24, 2.5), (0.20, 0.08, -1.7)]),
    ("右内侧面", (0.28, 0.30), [(0.20, 0.02, 2.1), (-0.22, -0.28, -1.9)]),
]
from matplotlib.patches import Ellipse
for k, (lb, (wx, wy), blobs) in enumerate(surf_spec):
    ia = ax.inset_axes([0.015 + 0.5 * (k % 2), 0.48 if k < 2 else 0.06,
                        0.47, 0.42])
    fld = np.zeros((60, 60))
    xx, yy = np.meshgrid(np.linspace(-1, 1, 60), np.linspace(-1, 1, 60))
    for (cx, cy, a) in blobs:
        fld += a * np.exp(-(((xx - cx) / 0.34) ** 2 + ((yy - cy) / 0.34) ** 2))
    el = Ellipse((0, 0), wx, wy, fc="none", ec="none")
    ia.add_patch(Ellipse((0, 0), wx, wy, fc="#EAEAEA", ec="#777777", lw=0.8))
    im = ia.imshow(fld, extent=(-1, 1, -1, 1), cmap="RdBu_r", vmin=-3, vmax=3,
                   origin="lower", interpolation="bilinear",
                   clip_path=Ellipse((0, 0), wx, wy, transform=ia.transData))
    ia.add_patch(Ellipse((0, 0), wx, wy, fc="none", ec="#777777", lw=0.8))
    for a in np.linspace(-0.5, 0.5, 4):           # 沟回阴影示意
        th = np.linspace(0, np.pi, 40)
        ia.plot(0.22 * np.cos(th), a + 0.32 * np.sin(th), color="#CFCFCF",
                lw=0.6)
    ia.text(0.5, 0.90, lb, transform=ia.transAxes, ha="center", fontsize=6.2)
    ia.axis("off")
ax.text(0.5, 0.03, "表面渲染示意（仅示意空间分布，非真实解剖表面）",
        transform=ax.transAxes, ha="center", fontsize=5.8)
ax.set_title("皮层表面映射", fontsize=7.5)
ax.axis("off")

# ---------- C：ROI 森林图
ax = axs[1, 0]
fc.add_panel_label(ax, "C")
labels_c = [n[:3] for n in roi_names]
fc.forest_plot(ax, labels_c, roi_d, roi_lo, roi_hi, ref=0.0, unit="")
ax.set_xlim(-0.70, 0.95)
ax.set_xlabel("效应量（Cohen d）")
ax.set_title("关键 ROI 效应森林图", fontsize=7.5, pad=16)
ypos = np.arange(N_ROI)[::-1]
ax.text(0.62, N_ROI + 0.50, "n", fontsize=5.5, ha="center", fontweight="bold",
        clip_on=False)
ax.text(0.78, N_ROI + 0.50, "FDR q", fontsize=5.5, ha="center",
        fontweight="bold", clip_on=False)
for i in range(N_ROI):
    ax.text(0.62, ypos[i], "86", fontsize=6.0, ha="center")
    ax.text(0.78, ypos[i], f"{roi_q[i]:.3g}", fontsize=6.0, ha="center")
ax.text(0.01, -0.035, "n=86 名被试 · 单样本 t 检验，FDR 校正",
        transform=ax.transAxes, fontsize=5.8)

# ---------- D：功能连接矩阵
ax = axs[1, 1]
fc.add_panel_label(ax, "D")
labels_d = ["背外前额", "顶内沟", "角回", "缘上回", "顶上小叶", "内侧前额", "后扣带回",
            "楔前叶", "颞下回", "海马", "前岛叶", "背侧前扣", "杏仁核", "颞极", "丘脑",
            "初级视皮", "次级视皮", "梭状回", "枕外侧", "距状裂"]
fc.matrix_heatmap(ax, Z, cmap="RdBu_r", vmin=-0.85, vmax=0.85,
                  row_labels=labels_d, col_labels=labels_d, tick_fs=3.8,
                  cbar=True, cbar_label="功能连接（皮尔逊 r）", rot=90)
for b in (5, 10, 15):
    ax.axhline(b - 0.5, color="#333333", lw=0.8)
    ax.axvline(b - 0.5, color="#333333", lw=0.8)
for k, (net, col) in enumerate(NET_COL.items()):
    lo = k * 5
    ax.add_patch(fc.Rectangle((lo - 0.5, N_ROI - 0.2), 5, 0.55, fc=col, ec="none",
                              clip_on=False))
    ax.text(lo + 2.5, N_ROI + 0.6, net.split()[0], ha="center", fontsize=4.8,
            clip_on=False)
for k, (net, col) in enumerate(NET_COL.items()):
    lo = k * 5
    ax.add_patch(fc.Rectangle((-1.62, lo - 0.5), 0.55, 5, fc=col, ec="none",
                              clip_on=False))
ax.text(0.03, 1.02, "按脑网络模块排序 · 对角线掩膜 · 网络边界实线",
        transform=ax.transAxes, fontsize=5.6)
ax.set_title("组平均功能连接矩阵", fontsize=7.5, pad=14)

# ---------- E：connectome
ax = axs[2, 0]
fc.add_panel_label(ax, "E")
px = (roi_xyz[:, 0] - 32) / 22
py = (roi_xyz[:, 1] - 36) / 25
pos = {i: (1.05 * px[i], 1.05 * py[i] + 0.03 * (roi_xyz[i, 2] - 26)) for i in range(N_ROI)}
nc = [NET_COL[r[1]] for r in ROIS]
ns = np.array([25 + 260 * cent.get(i, 0) / (max(cent.values()) if cent else 1) for i in range(N_ROI)])
edges = list(Gc.edges())
ec = ["#D55E00" if Z[u, v] > 0 else "#0072B2" for (u, v) in edges]
ew = [0.5 + 2.6 * abs(Z[u, v]) for (u, v) in edges]
fc.draw_network(ax, Gc, pos, nc, ns, edge_list=edges, edge_colors=ec,
                edge_widths=ew, alpha=0.55)
roi_short = [n[0] for n in roi_names]
for i in range(N_ROI):
    ax.text(pos[i][0], pos[i][1], roi_short[i], ha="center", va="center",
            fontsize=2.0, color="#FFFFFF", fontweight="bold", zorder=5,
            bbox=dict(boxstyle='circle,pad=0.03', facecolor=nc[i], edgecolor='none', alpha=0.85))
from matplotlib.lines import Line2D
h = [Line2D([0], [0], marker="o", ls="", ms=6, mfc=NET_COL[net], mec="white",
            label=net) for net in NETWORKS]
h += [Line2D([0], [0], color="#D55E00", lw=2, label="正连接"),
      Line2D([0], [0], color="#0072B2", lw=2, label="负连接")]
ax.legend(handles=h, loc="lower left", fontsize=2.8, frameon=True,
          labelspacing=0.10, bbox_to_anchor=(-0.10, -0.10),
          facecolor='white', edgecolor='#CCCCCC', framealpha=0.9)
ax.text(-0.10, 1.20, "节点=ROI 质心投影 · 大小=中介中心性\n仅显示 |r| 前 20% 边 · 置换 FDR P<0.05",
        transform=ax.transAxes, fontsize=2.2, va="bottom", ha="left",
        bbox=dict(fc="white", ec="#999999", lw=0.5, boxstyle="round,pad=0.05", alpha=0.95))
ax.set_title("脑网络 connectome", fontsize=7.5, pad=28)

# ---------- F：解码与行为预测
ax = axs[2, 1]
fc.add_panel_label(ax, "F")
rl = ax.inset_axes([0.03, 0.06, 0.44, 0.88])
mean_roc = roc_all.mean(axis=0)
lo_roc = np.quantile(roc_all, 0.025, axis=0)
hi_roc = np.quantile(roc_all, 0.975, axis=0)
rl.fill_between(fpr_grid, lo_roc, hi_roc, color=fc.CB[0], alpha=0.15, lw=0)
rl.plot(fpr_grid, mean_roc, color=fc.CB[0], lw=1.4, label="交叉验证均值（15 折×重复）")
rl.plot([0, 1], [0, 1], ls="--", color="#8A8A8A", lw=0.8, label="随机（chance）")
rl.set_xlim(0, 1)
rl.set_ylim(0, 1)
rl.set_xlabel("假阳性率", fontsize=6.5)
rl.set_ylabel("真阳性率", fontsize=6.5)
rl.legend(fontsize=5.2, loc="upper left")
auc_mean = np.mean(auc_all)
auc_ci = np.percentile(auc_all, [2.5, 97.5])
rl.text(0.05, 0.15,
        f"AUC = {auc_mean:.3f}（95%CI {auc_ci[0]:.3f}–{auc_ci[1]:.3f}）",
        transform=rl.transAxes, fontsize=6.0)
rl.set_title("解码性能（嵌套 CV）", fontsize=6.8)
rl.tick_params(labelsize=5.5)
rr = ax.inset_axes([0.52, 0.06, 0.45, 0.88])
rr.scatter(pred_cont, y_cont, s=9, color=fc.CB[1], alpha=0.7, edgecolor="white",
           lw=0.4, zorder=3, rasterized=True)
lo_v = min(y_cont.min(), pred_cont.min())
hi_v = max(y_cont.max(), pred_cont.max())
rr.plot([lo_v, hi_v], [lo_v, hi_v], ls="--", color="#8A8A8A", lw=0.8,
        label="identity")
from scipy.stats import pearsonr
r_p, p_p = pearsonr(pred_cont, y_cont)
mae_v = mean_absolute_error(y_cont, pred_cont)
rr.set_xlabel("交叉验证预测值", fontsize=6.5)
rr.set_ylabel("观察行为评分", fontsize=6.5)
rr.legend(fontsize=5.2, loc="upper left")
rr.text(0.05, 0.10,
        f"r = {r_p:.2f} · P = {p_p:.1e}\nMAE = {mae_v:.2f} · n = {N_SUB2}",
        transform=rr.transAxes, fontsize=6.0)
rr.set_title("行为预测（观察 vs 预测）", fontsize=6.8)
rr.tick_params(labelsize=5.5)
ax.axis("off")

fc.save_fig(fig, OUT / "fig04_fMRI脑激活连接")
print("fig04 done")
