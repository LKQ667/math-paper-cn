# -*- coding: utf-8 -*-
"""共享绘图基础设施：Nature 风格、画布、导出与常用面板工具（仅依赖基础科学栈）。"""
from __future__ import annotations

import math
import warnings
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import gridspec
from matplotlib.colors import to_rgb
from matplotlib.patches import Rectangle, Wedge, PathPatch
from matplotlib.path import Path as MplPath

import numpy as np

# ------------------------------------------------------------------ 调色板
PALETTE = {
    "blue": "#0F4D92", "blue2": "#3775BA", "cyan": "#3F8EFC",
    "orange": "#E28E2C", "coral": "#E76F51", "red": "#B64342",
    "teal": "#42949E", "violet": "#7A6FB0", "gold": "#D8A431",
    "green": "#4F8A4B", "pink": "#C77BA0", "sky": "#7FB5D6",
    "gray_light": "#D8D8D8", "gray": "#8A8A8A", "gray_dark": "#3F3F3F",
    "black": "#222222", "bg": "#F2F4F8",
}
# Okabe-Ito 色盲友好序列
CB = ["#E69F00", "#56B4E9", "#009E73", "#CC79A7", "#0072B2",
      "#D55E00", "#F0E442", "#000000", "#999999", "#44AA99"]

MM = 1 / 25.4


def apply_style(font_size: float = 7.0) -> None:
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Microsoft YaHei", "SimHei", "Noto Sans CJK SC",
                            "Arial", "Helvetica", "DejaVu Sans"],
        "svg.fonttype": "none",
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "font.size": font_size,
        "axes.linewidth": 0.8,
        "axes.spines.right": False,
        "axes.spines.top": False,
        "axes.grid": False,
        "legend.frameon": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "text.color": "#222222",
        "axes.labelcolor": "#222222",
        "xtick.color": "#222222",
        "ytick.color": "#222222",
        "xtick.labelsize": 6.5,
        "ytick.labelsize": 6.5,
        "axes.labelsize": 7.5,
        "axes.titlesize": 7.5,
    })


def make_canvas(width_mm=180.0, height_mm=160.0, rows=3, cols=2,
                hspace=0.32, wspace=0.24, **kw):
    fig = plt.figure(figsize=(width_mm * MM, height_mm * MM))
    gs = gridspec.GridSpec(rows, cols, figure=fig,
                           hspace=hspace, wspace=wspace, **kw)
    axes = np.empty((rows, cols), dtype=object)
    for i in range(rows):
        for j in range(cols):
            axes[i, j] = fig.add_subplot(gs[i, j])
    return fig, axes


def add_panel_label(ax, label, x=-0.06, y=1.02, size=11.0):
    ax.text(x, y, label, transform=ax.transAxes, fontsize=size,
            fontweight="bold", ha="left", va="bottom", color="#222222")


def save_fig(fig, out_stem, dpi=300, formats=("png", "svg", "pdf")):
    out_stem = Path(out_stem)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    saved = []
    for fmt in formats:
        p = out_stem.with_suffix("." + fmt)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fig.savefig(p, dpi=dpi, bbox_inches="tight", facecolor="white")
        saved.append(p)
    plt.close(fig)
    return saved


def colorbar(fig, im, ax=None, label="", size=0.03, pad=0.02):
    cb = fig.colorbar(im, ax=ax, fraction=size, pad=pad)
    cb.set_label(label, fontsize=7.0)
    cb.ax.tick_params(labelsize=6.0)
    cb.outline.set_linewidth(0.6)
    return cb


def style_panel(ax, grid_axis=None):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    if grid_axis:
        ax.grid(axis=grid_axis, color="#EFEFEF", lw=0.5)
        ax.set_axisbelow(True)


def format_p(p):
    if p < 0.001:
        return "P < 0.001"
    return f"P = {p:.3f}"


def bootstrap_ci(rng, x, stat=np.mean, n_boot=2000, alpha=0.05):
    x = np.asarray(x, dtype=float)
    vals = np.empty(n_boot)
    for k in range(n_boot):
        idx = rng.integers(0, len(x), len(x))
        vals[k] = stat(x[idx])
    return tuple(np.quantile(vals, [alpha / 2, 1 - alpha / 2]))


# ------------------------------------------------------------------ 统计图
def km_curve(ax, times, events, color, label=None, lw=1.4, ci_alpha=0.13,
             censoring=True):
    times = np.asarray(times, dtype=float)
    events = np.asarray(events, dtype=bool)
    order = np.argsort(times)
    t, e = times[order], events[order]
    uniq = np.unique(t)
    T, S, V, cens = [], [], [], []
    s_cur, var_cur = 1.0, 0.0
    for ti in uniq:
        at_risk = float(np.sum(t >= ti))
        d = float(np.sum((t == ti) & e))
        c = float(np.sum((t == ti) & ~e))
        if d > 0 and at_risk > d:
            var_cur += d / (at_risk * (at_risk - d))
            s_cur *= (1 - d / at_risk)
        T.append(ti)
        S.append(s_cur)
        V.append(var_cur)
        if c > 0:
            cens.append(ti)
    T = np.array(T)
    S = np.array(S)
    se = np.array(S) * np.sqrt(np.maximum(V, 0.0))
    ax.plot(T, S, color=color, lw=lw, label=label, zorder=3)
    ax.fill_between(T, np.clip(S - 1.96 * se, 0, 1),
                    np.clip(S + 1.96 * se, 0, 1), color=color,
                    alpha=ci_alpha, lw=0, zorder=2)
    if censoring:
        for ti in cens:
            i = np.searchsorted(T, ti)
            ax.plot([ti], [S[i]], marker="|", ms=5, lw=0.8, color=color)
    return T, S


def at_risk_table(ax, time_ticks, group_arrays, tmax, n_labels=4):
    ymin, ymax = ax.get_ylim()
    row_h = (ymax - ymin) * 0.17
    base = ymin - row_h * 0.3
    ax.axhline(base + row_h * 0.35, color="#999999", lw=0.6, clip_on=False)
    t_arr = np.asarray(time_ticks, dtype=float)
    label_x = t_arr[0] + (t_arr[1] - t_arr[0]) * 0.5 if len(t_arr) > 1 else t_arr[0]
    for gi, (label, times) in enumerate(group_arrays):
        y = base - gi * row_h
        ax.text(label_x, y, label, ha="center", va="center", fontsize=6.0,
                clip_on=False, zorder=5)
        for ti in time_ticks:
            n = int(np.sum(np.asarray(times) >= ti))
            ax.text(ti, y, str(n), ha="center", va="center", fontsize=6.0)
    ax.set_ylim(base - (len(group_arrays) - 1) * row_h - row_h * 0.6, ymax)


def forest_plot(ax, labels, estimates, lows, highs, ref=0.0, color=None,
                marker_color=None, unit="", title=""):
    labels = list(labels)
    y = np.arange(len(labels))[::-1]
    ax.axvline(ref, color="#8A8A8A", lw=0.8, ls="--", zorder=1)
    ax.hlines(y, lows, highs, lw=1.5, color=color or PALETTE["blue2"], zorder=2)
    ax.scatter(estimates, y, s=16, color=marker_color or PALETTE["orange"],
               zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel(unit)
    if title:
        ax.set_title(title, fontsize=7.0)
    ax.set_ylim(-0.7, len(labels) - 0.3)
    ax.grid(axis="x", color="#EFEFEF", lw=0.5)
    ax.set_axisbelow(True)


def volcano_plot(ax, lfc, pv, fdr_thr=0.05, fc_thr=1.0, annotate=None,
                 ann_offset=0.06, up_color=None, dn_color=None):
    lfc = np.asarray(lfc, dtype=float)
    pv = np.asarray(pv, dtype=float)
    neg = -np.log10(np.clip(pv, 1e-12, None))
    up = (lfc >= fc_thr) & (pv < fdr_thr)
    dn = (lfc <= -fc_thr) & (pv < fdr_thr)
    mid = ~up & ~dn
    ax.scatter(lfc[mid], neg[mid], s=5, c="#B8B8B8", lw=0, alpha=0.85,
               rasterized=True)
    ax.scatter(lfc[up], neg[up], s=7, c=up_color or PALETTE["coral"], lw=0,
               alpha=0.9, rasterized=True)
    ax.scatter(lfc[dn], neg[dn], s=7, c=dn_color or PALETTE["blue2"], lw=0,
               alpha=0.9, rasterized=True)
    ax.axhline(-np.log10(fdr_thr), ls="--", c="#8A8A8A", lw=0.7)
    ax.axvline(fc_thr, ls="--", c="#8A8A8A", lw=0.7)
    ax.axvline(-fc_thr, ls="--", c="#8A8A8A", lw=0.7)
    if annotate:
        try:
            from adjustText import adjust_text
            texts = []
            for name, i in annotate:
                texts.append(ax.text(lfc[i], neg[i], name, fontsize=6.0))
            adjust_text(texts, ax=ax, arrowprops=dict(arrowstyle="-",
                        color="#555555", lw=0.6), fontsize=6.0)
        except Exception:
            for name, i in annotate:
                ax.annotate(name, (lfc[i], neg[i]), fontsize=6.0,
                            xytext=(lfc[i], neg[i] + ann_offset),
                            ha="center", arrowprops=dict(
                                arrowstyle="-", lw=0.5, color="#555555"))
    ax.set_xlabel("log2 倍数变化")
    ax.set_ylabel("−log10 (FDR)")


def lollipop(ax, labels, values, color=None, ref=0.0, xlabel=""):
    labels = np.asarray(labels)
    values = np.asarray(values, dtype=float)
    idx = np.argsort(values)
    labels, values = labels[idx], values[idx]
    y = np.arange(len(labels))
    ax.axvline(ref, color="#8A8A8A", lw=0.8, ls="--")
    ax.hlines(y, np.zeros_like(values), values,
              color=color or PALETTE["blue2"], lw=1.3)
    ax.scatter(values, y, s=15, color=color or PALETTE["orange"], zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_ylim(-0.6, len(labels) - 0.4)
    ax.grid(axis="x", color="#EFEFEF", lw=0.5)
    ax.set_axisbelow(True)
    if xlabel:
        ax.set_xlabel(xlabel)


def dumbbell(ax, labels, x1, x2, colors=("#0072B2", "#E69F00"), lw=1.0,
             ms=14, xlabel=""):
    y = np.arange(len(labels))
    ax.hlines(y, x1, x2, color="#9AA0A6", lw=lw)
    ax.scatter(x1, y, s=ms, color=colors[0], zorder=3)
    ax.scatter(x2, y, s=ms, color=colors[1], zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_ylim(-0.6, len(labels) - 0.4)
    if xlabel:
        ax.set_xlabel(xlabel)


def ridgeline(ax, xs, dists, labels, colors=None, offset=1.0, bw=0.3,
              show_median=True):
    from scipy.stats import gaussian_kde
    n = len(dists)
    x = np.linspace(np.min(xs), np.max(xs), 240)
    for i, (d, lab) in enumerate(zip(dists, labels)):
        kde = gaussian_kde(np.asarray(d, float), bw_method=bw)
        y = kde(x)
        y = y / y.max() * 0.86
        col = (colors or CB)[i % len(CB)]
        ax.fill_between(x, i * offset, i * offset + y, color=col, alpha=0.55,
                        lw=0)
        ax.plot(x, i * offset + y, color=col, lw=1.0)
        if show_median:
            med = np.median(d)
            mh = kde(med)[0] / kde(x).max() * 0.86
            ax.plot([med, med], [i * offset, i * offset + mh], color="#333333",
                    lw=0.9)
        ax.text(x[0] - (np.max(xs) - np.min(xs)) * 0.06, i * offset + 0.2,
                lab, ha="right", va="center", fontsize=6.5)
    ax.set_yticks([])
    ax.set_xlim(np.min(xs) - (np.max(xs) - np.min(xs)) * 0.14,
                np.max(xs) + (np.max(xs) - np.min(xs)) * 0.02)


def roc_pr(y, p):
    from sklearn.metrics import roc_curve, precision_recall_curve
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    fpr, tpr, _ = roc_curve(y, p)
    rec, prec, _ = precision_recall_curve(y, p)
    return (fpr, tpr), (rec, prec)


def pca_xy(X, n_components=2, seed=0):
    from sklearn.decomposition import PCA
    return PCA(n_components=n_components, random_state=seed).fit_transform(X)


def calibration_bins(y, p, n_bins=10, min_pts=5):
    y = np.asarray(y)
    p = np.asarray(p, dtype=float)
    edges = np.linspace(0, 1, n_bins + 1)
    xb, yb, nb = [], [], []
    for k in range(n_bins):
        m = (p >= edges[k]) & (p < edges[k + 1])
        if k == n_bins - 1:
            m = p >= edges[k]
        if m.sum() >= min_pts:
            xb.append(p[m].mean())
            yb.append(y[m].mean())
            nb.append(int(m.sum()))
    return np.array(xb), np.array(yb), np.array(nb)


# ------------------------------------------------------------------ 空间与地图
CHINA_OUTLINE = np.array([
    [73.6, 39.4], [75.9, 37.5], [78.9, 35.4], [76.9, 32.5], [74.9, 30.0],
    [76.0, 27.5], [79.3, 26.5], [80.9, 25.2], [81.0, 23.8], [83.0, 21.5],
    [88.0, 27.9], [92.0, 27.5], [94.0, 29.0], [97.0, 28.0], [97.0, 24.5],
    [99.0, 22.0], [101.0, 20.5], [104.0, 19.5], [107.0, 18.2], [108.5, 21.5],
    [110.5, 20.5], [111.0, 18.0], [114.5, 18.5], [114.5, 22.0], [117.0, 23.0],
    [119.0, 23.0], [121.0, 24.5], [121.0, 27.0], [119.0, 29.0], [121.5, 29.5],
    [122.5, 31.0], [121.5, 32.0], [120.0, 31.5], [121.0, 34.0], [119.0, 35.0],
    [121.0, 36.0], [122.0, 37.0], [120.5, 38.0], [121.5, 39.5], [120.0, 40.5],
    [122.5, 41.0], [121.0, 42.0], [119.0, 42.0], [116.0, 41.0], [114.0, 40.5],
    [112.0, 40.0], [111.0, 41.5], [107.0, 41.0], [105.0, 40.5], [103.0, 39.0],
    [100.0, 39.5], [97.0, 39.5], [95.0, 39.0], [92.0, 38.5], [90.0, 38.0],
    [87.0, 38.0], [85.0, 37.5], [83.0, 38.0], [80.5, 38.0], [78.0, 37.0],
    [77.0, 39.5], [75.0, 40.0], [73.0, 40.0]])
CHINA_HAINAN = np.array([[108.5, 18.2], [110.4, 18.4], [110.6, 20.4],
                         [108.9, 20.4]])
CHINA_TAIWAN = np.array([[120.9, 23.2], [121.9, 25.1], [121.2, 25.6],
                         [120.2, 23.7]])


def draw_map_base(ax, lon0, lon1, lat0, lat1, region=None, graticule=True,
                  lon_step=10, lat_step=10, boundary_color="#333333"):
    ax.set_xlim(lon0, lon1)
    ax.set_ylim(lat0, lat1)
    if graticule:
        for lo in np.arange(math.ceil(lon0 / lon_step) * lon_step,
                            lon1 + 1e-9, lon_step):
            ax.plot([lo, lo], [lat0, lat1], color="#E3E3E3", lw=0.5, zorder=0)
        for la in np.arange(math.ceil(lat0 / lat_step) * lat_step,
                            lat1 + 1e-9, lat_step):
            ax.plot([lon0, lon1], [la, la], color="#E3E3E3", lw=0.5, zorder=0)
    if region is not None:
        region = np.asarray(region, float)
        ax.plot(region[:, 0], region[:, 1], color=boundary_color, lw=1.0,
                zorder=3)
    ax.set_xlabel("经度 (°E)")
    ax.set_ylabel("纬度 (°N)")


def add_scale_bar(ax, lon0, lon1, lat0, lat1, km=500, pos_frac=(0.06, 0.06),
                  label=""):
    fx, fy = pos_frac
    lon = lon0 + fx * (lon1 - lon0)
    lat = lat0 + fy * (lat1 - lat0)
    deg = km / (111.32 * math.cos(math.radians((lat0 + lat1) / 2)))
    ax.plot([lon, lon + deg], [lat, lat], color="#222222", lw=1.2, zorder=5)
    ax.plot([lon, lon], [lat - 0.008 * (lat1 - lat0), lat + 0.008 * (lat1 - lat0)],
            color="#222222", lw=1.0, zorder=5)
    ax.plot([lon + deg, lon + deg], [lat - 0.008 * (lat1 - lat0),
                                     lat + 0.008 * (lat1 - lat0)],
            color="#222222", lw=1.0, zorder=5)
    ax.text(lon + deg / 2, lat + 0.015 * (lat1 - lat0),
            label or f"{km} km", ha="center", fontsize=6.0, zorder=5)


# ------------------------------------------------------------------ 脑图
def make_brain_mask(shape=(72, 88, 76)):
    z, y, x = np.indices(shape)
    cx, cy, cz = shape[1] / 2, shape[0] * 0.52, shape[2] / 2
    rx, ry, rz = shape[1] * 0.36, shape[0] * 0.42, shape[2] * 0.40
    ell = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 + ((z - cz) / rz) ** 2
    mask = ell <= 1.0
    return mask


def gaussian_blobs(shape, centers, amplitudes, sigmas):
    z, y, x = np.indices(shape)
    out = np.zeros(shape)
    for (cx, cy, cz), a, s in zip(centers, amplitudes, sigmas):
        out += a * np.exp(-(((x - cx) / s) ** 2 + ((y - cy) / s) ** 2 +
                            ((z - cz) / s) ** 2))
    return out


def glass_brain(ax, values, mask, view="coronal", cmap="RdBu_r", vmin=None,
                vmax=None, outline=True):
    values = np.asarray(values, dtype=float)
    mask = np.asarray(mask, dtype=bool)
    v = np.where(mask, values, np.nan)
    with np.errstate(invalid="ignore"):
        v = np.where(np.isnan(v), -np.inf, v)
    if view == "sagittal":
        proj = np.max(v, axis=2)
        m2 = np.any(mask, axis=2)
    elif view == "coronal":
        proj = np.max(v, axis=1)
        m2 = np.any(mask, axis=1)
    else:
        proj = np.max(v, axis=0)
        m2 = np.any(mask, axis=0)
    proj = np.ma.masked_where(~m2, proj)
    im = ax.imshow(proj.T, cmap=cmap, vmin=vmin, vmax=vmax,
                   interpolation="bilinear", origin="lower", aspect="equal")
    if outline:
        ax.contour(m2.astype(float).T, levels=[0.5], colors="#666666",
                   linewidths=0.8)
    ax.set_xticks([])
    ax.set_yticks([])
    return im


def eeg_montage():
    names = ["Fp1", "Fp2", "F3", "F4", "C3", "C4", "P3", "P4", "O1", "O2",
             "F7", "F8", "T3", "T4", "P7", "P8", "Fz", "Cz", "Pz"]
    angles = np.linspace(np.pi * 0.98, -np.pi * 0.98, 16)
    rad = 0.78
    xy = [[rad * np.cos(a), rad * np.sin(a)] for a in angles]
    xy.append([0.0, 0.16])
    xy.append([0.0, 0.0])
    xy.append([0.0, -0.16])
    return np.array(xy), names


def topomap(ax, field, cmap="RdBu_r", vmin=None, vmax=None, electrodes=None,
            outline=True):
    field = np.asarray(field, dtype=float)
    ny, nx = field.shape
    X, Y = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
    field = np.ma.masked_where(X ** 2 + Y ** 2 > 1.0, field)
    im = ax.imshow(field, cmap=cmap, vmin=vmin, vmax=vmax,
                   extent=(-1, 1, -1, 1), origin="lower",
                   interpolation="bilinear")
    if outline:
        th = np.linspace(0, 2 * np.pi, 120)
        ax.plot(np.cos(th), np.sin(th), color="#555555", lw=1.0)
        ax.plot([-1.05, 1.05], [0, 0], color="#888888", lw=0.5)
        ax.plot([0, 0], [-1.05, 1.05], color="#888888", lw=0.5)
    if electrodes is not None:
        ax.scatter(electrodes[:, 0], electrodes[:, 1], s=5, color="#222222",
                   zorder=4)
    ax.set_xlim(-1.15, 1.15)
    ax.set_ylim(-1.15, 1.15)
    ax.set_aspect("equal")
    ax.axis("off")
    return im


# ------------------------------------------------------------------ 弦图 / 环图
def chord_diagram(ax, mat, labels, colors, threshold=0.0, alpha=0.45,
                  r_in=0.82, label_size=6.5):
    n = len(labels)
    mat = np.asarray(mat, dtype=float)
    np.fill_diagonal(mat, 0.0)
    mat = np.where(mat < threshold, 0.0, mat)
    sector = mat.sum(axis=0) + mat.sum(axis=1)
    total = sector.sum()
    if total <= 0:
        return
    sector = sector / total * 2 * np.pi
    starts = np.zeros(n)
    acc = 0.0
    for i in range(n):
        starts[i] = acc
        acc += sector[i]
    r_out = 1.0
    for i in range(n):
        t0, t1 = starts[i], starts[i] + sector[i]
        mid = (t0 + t1) / 2
        w = Wedge((0, 0), r_out, math.degrees(t0), math.degrees(t1),
                  width=r_out - r_in, facecolor=colors[i % len(colors)],
                  alpha=0.85, edgecolor="white", lw=0.5)
        ax.add_patch(w)
        lx, ly = 1.12 * np.cos(mid), 1.12 * np.sin(mid)
        ha = "left" if np.cos(mid) >= 0 else "right"
        ax.text(lx, ly, labels[i], ha=ha, va="center", fontsize=label_size)
    mx = mat.sum(axis=0)
    for i in range(n):
        for j in range(i + 1, n):
            v = mat[i, j] + mat[j, i]
            if v <= 0:
                continue
            a0 = starts[i]
            a1 = starts[i] + sector[i]
            ang_i = a0 + (a1 - a0) * (mat[i, j] / (mat[i, j] + mat[j, i]))
            b0 = starts[j]
            b1 = starts[j] + sector[j]
            ang_j = b0 + (b1 - b0) * (mat[j, i] / (mat[i, j] + mat[j, i]))
            p0 = (r_in * np.cos(ang_i), r_in * np.sin(ang_i))
            p1 = (r_in * np.cos(ang_j), r_in * np.sin(ang_j))
            midp = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2)
            r_mid = max(np.hypot(*midp), 1e-9)
            ctrl_r = min(r_in ** 2 / r_mid, 3.0)
            ctrl = midp / r_mid * ctrl_r
            verts = [p0, ctrl, p1]
            codes = [MplPath.MOVETO, MplPath.CURVE3, MplPath.CURVE3]
            patch = PathPatch(MplPath(verts, codes), fc="none",
                              ec=colors[i % len(colors)],
                              lw=1.0 + 2.6 * v / total, alpha=alpha)
            ax.add_patch(patch)
    ax.set_xlim(-1.35, 1.35)
    ax.set_ylim(-1.35, 1.35)
    ax.set_aspect("equal")
    ax.axis("off")


# ------------------------------------------------------------------ UpSet
def upset_plot(fig, rect, set_sizes, intersections, set_colors=None,
               xlabel="交集", ylabel_sets="集合大小", ylabel_int="交集大小",
               title=""):
    L, B, W, H = rect
    intersections = sorted(intersections, key=lambda t: t[1], reverse=True)
    n_set = len(set_sizes)
    n_int = len(intersections)
    left_w = 0.12 * W
    mat_x = L + left_w
    mat_w = W - left_w
    axL = fig.add_axes([L, B, left_w * 0.8, 0.40 * H])
    axT = fig.add_axes([mat_x, B + 0.46 * H, mat_w, 0.42 * H])
    axM = fig.add_axes([mat_x, B, mat_w, 0.40 * H])
    sizes = [s for _, s in set_sizes]
    max_s = max(sizes)
    y = np.arange(n_set)[::-1]
    cols = set_colors or ["#222222"] * n_set
    axL.barh(y, sizes, color=cols, height=0.62)
    axL.set_yticks(y)
    axL.set_yticklabels([s for s, _ in set_sizes], fontsize=6.0)
    axL.set_xlabel(ylabel_sets, fontsize=6.5)
    axL.set_xlim(0, max_s * 1.15)
    axL.tick_params(labelsize=5.5)
    axL.spines["top"].set_visible(False)
    axL.spines["right"].set_visible(False)
    int_sizes = [s for _, s, _ in intersections]
    axT.bar(range(n_int), int_sizes, color=[c for _, _, c in intersections],
            width=0.62)
    axT.set_xticks([])
    axT.set_ylabel(ylabel_int, fontsize=6.5)
    axT.set_xlim(-0.6, n_int - 0.4)
    axT.tick_params(labelsize=5.5)
    axT.spines["top"].set_visible(False)
    axT.spines["right"].set_visible(False)
    axT.set_title(title, fontsize=7.0)
    if n_int:
        for i, (_, s, _) in enumerate(intersections):
            axT.text(i, s + max(int_sizes) * 0.03, str(s), ha="center",
                     fontsize=5.5)
    set_pos = {name: k for k, (name, _) in enumerate(set_sizes)}
    axM.set_xlim(-0.5, n_int - 0.5)
    axM.set_ylim(-0.5, n_set - 0.5)
    axM.invert_yaxis()
    axM.set_xticks([])
    axM.set_yticks([])
    for i, (members, _, c) in enumerate(intersections):
        idx = sorted(set_pos[m] for m in members)
        if len(idx) > 1:
            axM.plot([i, i], [idx[0], idx[-1]], color=c, lw=1.4, zorder=2)
        for k in idx:
            axM.scatter([i], [k], s=17, color=c, zorder=3,
                        edgecolor="white", lw=0.4)
        for k in range(n_set):
            if k not in idx:
                axM.scatter([i], [k], s=17, facecolor="none",
                            edgecolor="#BBBBBB", lw=0.6, zorder=2)
    axM.set_xlabel(xlabel, fontsize=6.5)
    axM.tick_params(labelsize=5.5)
    for sp in axM.spines.values():
        sp.set_visible(False)


# ------------------------------------------------------------------ 三元图
TERNARY_V = np.array([[0.5, 0.866], [0.0, 0.0], [1.0, 0.0]])


def ternary_to_xy(frac):
    f = np.asarray(frac, dtype=float)
    return f @ TERNARY_V


def draw_ternary_frame(ax, labels, step=0.2, tick=True, label_offsets=None):
    ax.plot([0, 1, 0.5, 0], [0, 0, 0.866, 0], color="#444444", lw=1.1)
    edges = [(1, 2), (0, 2), (0, 1)]
    edge_mid = [((TERNARY_V[e[0]] + TERNARY_V[e[1]]) / 2) for e in edges]
    default_off = [(0, -0.15), (-0.45, 0.05), (0.45, 0.05)]
    for k in range(3):
        if tick:
            for t in np.arange(step, 1.0, step):
                p = (1 - t) * TERNARY_V[edges[k][0]] + t * TERNARY_V[edges[k][1]]
                off = np.array([0.0, 0.028])
                ax.text(p[0] + off[0], p[1] + off[1], f"{int(t*100)}%",
                        ha="center", fontsize=5.0, color="#666666")
        m = edge_mid[k]
        off = label_offsets[k] if label_offsets else default_off[k]
        ax.text(m[0] + off[0], m[1] + off[1], labels[k], ha="center",
                fontsize=6.0)
    ax.set_xlim(-0.16, 1.16)
    ax.set_ylim(-0.16, 1.02)
    ax.set_aspect("equal")
    ax.axis("off")
    for t in np.arange(step, 1.0, step):
        p01 = t * TERNARY_V[0] + (1 - t) * TERNARY_V[1]
        p02 = t * TERNARY_V[0] + (1 - t) * TERNARY_V[2]
        ax.plot([p01[0], p02[0]], [p01[1], p02[1]], color="#DDDDDD", lw=0.5,
                zorder=0)
        p11 = t * TERNARY_V[1] + (1 - t) * TERNARY_V[0]
        p12 = t * TERNARY_V[1] + (1 - t) * TERNARY_V[2]
        ax.plot([p11[0], p12[0]], [p11[1], p12[1]], color="#DDDDDD", lw=0.5,
                zorder=0)


def ternary_scatter(ax, fracs, values=None, cmap="viridis", vmin=None,
                    vmax=None, s=12, alpha=0.85, edgecolors="none", **kw):
    fracs = np.asarray(fracs, dtype=float)
    xy = ternary_to_xy(fracs)
    sc = ax.scatter(xy[:, 0], xy[:, 1], c=values, cmap=cmap, vmin=vmin,
                    vmax=vmax, s=s, alpha=alpha, edgecolors=edgecolors,
                    rasterized=True, **kw)
    return sc


# ------------------------------------------------------------------ 复杂热图
def heatmap_block(ax, Z, col_anns=None, row_anns=None, cmap="RdBu_r",
                  vmin=None, vmax=None, nan_color="#C8C8C8", col_labels=None,
                  row_labels=None, col_rot=90, cbar=True, cbar_label="",
                  title="", tick_fs=6.0, col_cluster=False, row_cluster=False):
    Z = np.asarray(Z, dtype=float)
    nr, nc = Z.shape
    col_anns = col_anns or []
    row_anns = row_anns or []
    n_top, n_side = len(col_anns), len(row_anns)
    strip_h = min(0.035, 0.16 / max(n_top, 1))
    strip_w = min(0.035, 0.16 / max(n_side, 1))
    top_extra = n_top * strip_h + 0.045
    side_extra = n_side * strip_w + 0.045
    main = ax.inset_axes([side_extra, 0.045, 1 - side_extra - 0.01,
                          1 - 0.045 - top_extra - 0.02])
    Zp = np.ma.masked_invalid(Z)
    im = main.imshow(Zp, cmap=cmap, vmin=vmin, vmax=vmax, aspect="auto",
                     interpolation="nearest")
    im.cmap.set_bad(nan_color)
    main.set_xticks(range(nc))
    if col_labels is not None:
        main.set_xticklabels(col_labels, fontsize=tick_fs, rotation=col_rot,
                             ha="center", rotation_mode="anchor")
    else:
        main.set_xticks([])
    main.set_yticks(range(nr))
    if row_labels is not None:
        main.set_yticklabels(row_labels, fontsize=tick_fs)
    else:
        main.set_yticks([])
    if title:
        main.set_title(title, fontsize=7.0)
    for k, (vals, pal) in enumerate(col_anns):
        rect = [side_extra, 1 - 0.015 - (k + 1) * strip_h,
                1 - side_extra - 0.01, strip_h]
        sa = ax.inset_axes(rect)
        rgb = np.array([[to_rgb(pal.get(v, "#C8C8C8")) for v in vals]])
        sa.imshow(rgb, aspect="auto")
        sa.set_xticks([])
        sa.set_yticks([])
    for k, (vals, pal) in enumerate(row_anns):
        rect = [side_extra - (k + 1) * strip_w, 0.045, strip_w,
                1 - 0.045 - top_extra - 0.02]
        sa = ax.inset_axes(rect)
        rgb = np.array([[to_rgb(pal.get(v, "#C8C8C8"))] for v in vals])
        sa.imshow(rgb, aspect="auto")
        sa.set_xticks([])
        sa.set_yticks([])
    if cbar:
        colorbar(ax.figure, im, ax=ax, label=cbar_label)
    return im


def matrix_heatmap(ax, Z, cmap="RdBu_r", vmin=None, vmax=None,
                   row_labels=None, col_labels=None, tick_fs=6.0, rot=90,
                   cbar=False, cbar_label="", nan_color="#C8C8C8"):
    Z = np.asarray(Z, dtype=float)
    im = ax.imshow(np.ma.masked_invalid(Z), cmap=cmap, vmin=vmin, vmax=vmax,
                   aspect="auto", interpolation="nearest")
    im.cmap.set_bad(nan_color)
    if col_labels is not None:
        ax.set_xticks(range(len(col_labels)))
        ax.set_xticklabels(col_labels, fontsize=tick_fs, rotation=rot,
                           ha="center")
    else:
        ax.set_xticks([])
    if row_labels is not None:
        ax.set_yticks(range(len(row_labels)))
        ax.set_yticklabels(row_labels, fontsize=tick_fs)
    else:
        ax.set_yticks([])
    if cbar:
        colorbar(ax.figure, im, ax=ax, label=cbar_label)
    return im


# ------------------------------------------------------------------ 桑基 / 流程
def flow_box(ax, cx, cy, w, h, text, fc="#F2F4F8", ec="#5B6770", fs=6.0,
             bold=False):
    ax.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, fc=fc, ec=ec,
                           lw=0.9, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, zorder=3,
            fontweight="bold" if bold else "normal")


def flow_arrow(ax, x0, y0, x1, y1, color="#5B6770"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.0),
                zorder=1)


def _anti_overlap_labels(ys, min_gap=0.18):
    """Adjust label y-positions to ensure minimum vertical gap between them."""
    if len(ys) <= 1:
        return ys
    ys = list(ys)
    for _ in range(10):
        changed = False
        for i in range(1, len(ys)):
            diff = ys[i] - ys[i - 1]
            if abs(diff) < min_gap:
                shift = (min_gap - abs(diff)) / 2
                if diff >= 0:
                    ys[i - 1] -= shift
                    ys[i] += shift
                else:
                    ys[i - 1] += shift
                    ys[i] -= shift
                changed = True
        if not changed:
            break
    return ys


def alluvial(ax, transitions, labels, colors, xstep=2.0, node_w=0.7,
             ymax=6.0, alpha=0.45, stage_names=None, left_names=None,
             right_names=None, label_fontsize=6.5):
    n = len(labels)
    T = [np.asarray(t, dtype=float) for t in transitions]
    nstages = len(T) + 1
    xs = np.arange(nstages) * xstep
    totals = []
    for s in range(nstages):
        if s == 0:
            tot = T[0].sum(axis=1)
        elif s == nstages - 1:
            tot = T[-1].sum(axis=0)
        else:
            tot = (T[s].sum(axis=1) + T[s - 1].sum(axis=0)) / 2
        totals.append(tot)
    max_tot = max([t.sum() for t in totals]) or 1.0
    scale = ymax / max_tot
    bandlo, bandhi = [], []
    for s in range(nstages):
        cum = np.r_[0.0, np.cumsum(totals[s] * scale)]
        bandlo.append(cum[:-1])
        bandhi.append(cum[1:])
    for s in range(nstages):
        for i in range(n):
            if totals[s][i] <= 0:
                continue
            ax.add_patch(Rectangle((xs[s] - node_w / 2, bandlo[s][i]),
                                   node_w, bandhi[s][i] - bandlo[s][i],
                                   fc=colors[i % len(colors)], ec="white",
                                   lw=0.4, alpha=0.92))
        if s == 0 and left_names:
            label_ys = [(bandlo[s][i] + bandhi[s][i]) / 2 for i in range(n)]
            label_ys = _anti_overlap_labels(label_ys, min_gap=0.8)
            for i in range(n):
                ax.text(xs[s] - node_w / 2 - 0.12,
                        label_ys[i], left_names[i],
                        ha="right", va="center", fontsize=label_fontsize)
        if s == nstages - 1 and right_names:
            label_ys = [(bandlo[s][i] + bandhi[s][i]) / 2 for i in range(n)]
            label_ys = _anti_overlap_labels(label_ys, min_gap=0.8)
            for i in range(n):
                ax.text(xs[s] + node_w / 2 + 0.12,
                        label_ys[i], right_names[i],
                        ha="left", va="center", fontsize=label_fontsize)
    for s in range(len(T)):
        m = T[s] * scale
        off0 = np.zeros(n)
        off1 = np.zeros(n)
        for i in range(n):
            for j in range(n):
                w = m[i, j]
                if w <= 0:
                    continue
                h0 = bandhi[s][i] - bandlo[s][i]
                h1 = bandhi[s + 1][j] - bandlo[s + 1][j]
                y0b = bandlo[s][i] + off0[i] * h0 + w / 2
                off0[i] += w / h0 if h0 > 0 else 0
                y0a = y0b - w
                y1b = bandlo[s + 1][j] + off1[j] * h1 + w / 2
                off1[j] += w / h1 if h1 > 0 else 0
                y1a = y1b - w
                x0 = xs[s] + node_w / 2
                x1 = xs[s + 1] - node_w / 2
                mid = (x0 + x1) / 2
                verts = [(x0, y0b), (mid, y0b), (mid, y1a), (x1, y1a)]
                codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4,
                         MplPath.CURVE4]
                ax.add_patch(PathPatch(MplPath(verts, codes),
                                       fc=colors[i % len(colors)], alpha=alpha,
                                       lw=0))
    ax.set_xlim(xs[0] - 1.6, xs[-1] + 1.6)
    ax.set_ylim(-0.25, ymax + 0.25)
    ax.set_xticks(xs)
    ax.set_xticklabels(stage_names or [f"阶段 {s+1}" for s in range(nstages)],
                       fontsize=6.5)
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)


# ------------------------------------------------------------------ 网络
def network_layout(n_nodes, seed=7):
    import networkx as nx
    g = nx.random_geometric_graph(n_nodes, 0.25, seed=seed)
    pos = nx.spring_layout(g, seed=seed, k=0.8)
    return g, pos


def draw_network(ax, g, pos, node_colors, node_sizes, edge_list=None,
                 edge_colors=None, edge_widths=None, alpha=0.5,
                 label_nodes=None, label_fontsize=5.5):
    import networkx as nx
    if edge_list is None:
        edge_list = list(g.edges())
    if edge_colors is None:
        edge_colors = ["#B0B0B0"] * len(edge_list)
    if edge_widths is None:
        edge_widths = [1.0] * len(edge_list)
    for (u, v), c, w in zip(edge_list, edge_colors, edge_widths):
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=c,
                lw=w, alpha=alpha, zorder=1)
    for i in range(len(g.nodes())):
        ax.scatter([pos[i][0]], [pos[i][1]], s=node_sizes[i],
                   color=node_colors[i], zorder=3, edgecolor="white",
                   linewidth=0.4)
    if label_nodes:
        for i in label_nodes:
            ax.text(pos[i][0], pos[i][1], str(i), ha="center", va="center",
                    fontsize=label_fontsize, zorder=4)
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_aspect("equal")
    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.6, 1.6)


# ------------------------------------------------------------------ 其它
def beeswarm(ax, X, feature_names, order=None, cmap="RdBu_r", s=3,
             alpha=0.75):
    X = np.asarray(X, dtype=float)
    if order is not None:
        X = X[:, order]
        feature_names = [feature_names[i] for i in order]
    d = X.shape[1]
    for k in range(d):
        vals = X[:, k]
        jitter = np.random.default_rng(k).uniform(-0.35, 0.35, len(vals))
        im = ax.scatter(k + jitter, vals, c=vals, cmap=cmap, s=s, alpha=alpha,
                        rasterized=True)
    ax.set_xticks(range(d))
    ax.set_xticklabels(feature_names, fontsize=6.0, rotation=45, ha="right")
    ax.set_ylabel("SHAP 值", fontsize=7.0)
    return im


def format_axis_units(ax, unit_x="", unit_y=""):
    if unit_x and ax.get_xlabel():
        ax.set_xlabel(ax.get_xlabel() + f" ({unit_x})")
    if unit_y and ax.get_ylabel():
        ax.set_ylabel(ax.get_ylabel() + f" ({unit_y})")
