# -*- coding: utf-8 -*-
import sys
from pathlib import Path
sys.path.insert(0, r"F:\github装饰\math-paper-cn\演示图片\scripts")
import fig_common as fc
fc.apply_style()

import numpy as np
import matplotlib.pyplot as plt
import networkx as nx
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

rng = np.random.default_rng(7207)
OUT = Path(r"F:\github装饰\math-paper-cn\演示图片")

# ------------------------------------------------------------------ 网络构建
seed = 7207
n = 60
g = nx.random_geometric_graph(n, 0.24, seed=seed)
g = g.subgraph(max(nx.connected_components(g), key=len)).copy()
nodes = list(g.nodes())
n = len(nodes)

try:
    comm = nx.community.louvain_communities(g, seed=seed, weight=None)
except Exception:
    comm = nx.community.greedy_modularity_communities(g, weight=None)
comm = sorted(comm, key=len, reverse=True)
while len(comm) > 5:
    smallest = comm.pop()
    comm[0] |= smallest
module_of = {}
for k, s in enumerate(comm):
    for v in s:
        module_of[v] = k
n_mod = len(comm)

pos = nx.spring_layout(g, seed=seed, k=0.55, iterations=150)
pos_arr = np.array([pos[v] for v in nodes])
pos_arr = pos_arr / np.max(np.abs(pos_arr)) * 1.25
pos = dict(zip(nodes, pos_arr))

deg = dict(g.degree())
deg_arr = np.array([deg[v] for v in nodes])
degmax = max(deg_arr)
size_arr = 8 + 70 * deg_arr / degmax

edges = list(g.edges())
w = {}
for u, v in edges:
    d = np.linalg.norm(pos[u] - pos[v])
    w[(u, v)] = 1.0 / max(d, 1e-6)
w_arr = np.array([w[e] for e in edges])
thr = np.quantile(w_arr, 0.50)
kept = [e for e in edges if w[e] >= thr]

node_cols = [fc.CB[module_of[v] % len(fc.CB)] for v in nodes]
e_cols = [fc.CB[module_of[u] % len(fc.CB)] for u, v in kept]
e_w = [0.3 + 1.6 * w[(u, v)] / w_arr.max() for u, v in kept]
top_deg = sorted(nodes, key=lambda v: deg[v], reverse=True)[:6]

# 模块互作矩阵
mat = np.zeros((n_mod, n_mod))
for u, v in edges:
    i, j = module_of[u], module_of[v]
    if i != j:
        mat[i, j] += w[(u, v)]
        mat[j, i] += w[(u, v)]

# 超图
n_he = 18
sizes_he = rng.integers(2, 7, n_he)
inc = np.zeros((n, n_he))
members = []
for h in range(n_he):
    mem = rng.choice(nodes, sizes_he[h], replace=False)
    members.append(set(mem))
    inc[mem, h] = 1
pure = sum(1 for mem in members if len({module_of[v] for v in mem}) == 1)
rng_null = np.random.default_rng(42)
null_pure = np.array([
    sum(1 for mem in members if len({rng_null.choice(list(range(n_mod))) for _ in mem}) == 1)
    for _ in range(1000)])
p_emp = (null_pure >= pure).mean()
q_emp = np.mean(null_pure <= pure)

# 度分布与 null
degs = np.array([deg[v] for v in nodes])
km = np.unique(degs)
ccdf_obs = np.array([np.mean(degs >= k) for k in km])
p_null = degs.mean() / (n - 1)
null_cc = np.zeros(len(km))
for _ in range(60):
    gg = nx.gnp_random_graph(n, p_null, seed=seed + _)
    dg = np.array([d for _, d in gg.degree()])
    if dg.size:
        null_cc += np.array([np.mean(dg >= k) for k in km])
null_cc /= 60

# 动态演化转移矩阵
T1 = np.array([[14, 3, 2, 1, 0],
               [2, 10, 1, 1, 0],
               [1, 2, 8, 1, 0],
               [0, 1, 1, 8, 0],
               [0, 0, 0, 0, 6]], dtype=float)
T2 = np.array([[12, 3, 1, 0, 0],
               [3, 11, 1, 1, 0],
               [0, 2, 8, 1, 1],
               [0, 1, 1, 7, 1],
               [1, 1, 0, 1, 3]], dtype=float)

# 鲁棒性
fracs = np.linspace(0.02, 0.6, 24)


def largest_frac(gg):
    return len(max(nx.connected_components(gg), key=len)) / len(gg)


rand_curves = np.empty((30, len(fracs)))
for rep in range(30):
    for k, f in enumerate(fracs):
        rm = set(rng.choice(nodes, int(f * n), replace=False))
        rand_curves[rep, k] = largest_frac(g.subgraph(set(nodes) - rm))
rand_m = rand_curves.mean(0)
rand_lo, rand_hi = np.percentile(rand_curves, [2.5, 97.5], axis=0)


def attack_by(metric):
    out = np.empty(len(fracs))
    gg = g.copy()
    rem = set()
    allnodes = list(gg.nodes())
    for k, f in enumerate(fracs):
        target = int(f * n) - len(rem)
        if target > 0:
            c = metric(gg)
            order = sorted(allnodes, key=lambda v: c[v], reverse=True)
            for v in order:
                if v in rem:
                    continue
                rem.add(v)
                target -= 1
                if target <= 0:
                    break
        out[k] = largest_frac(gg.subgraph(set(allnodes) - rem))
    return out


deg_curve = attack_by(nx.degree_centrality)
bet_curve = attack_by(nx.betweenness_centrality)
crit = fracs[np.argmax(deg_curve < 0.5)]

# ------------------------------------------------------------------ 画布
fig, axs = fc.make_canvas(180, 160, 3, 2)
for r, c, lab in [(0, 0, "A"), (0, 1, "B"), (1, 0, "C"), (1, 1, "D"), (2, 0, "E"), (2, 1, "F")]:
    fc.add_panel_label(axs[r, c], lab)

# ---- A 模块化网络总览
ax = axs[0, 0]
fc.draw_network(ax, g, pos, node_cols, list(size_arr), edge_list=kept,
                edge_colors=e_cols, edge_widths=e_w, alpha=0.35)
for k in range(n_mod):
    ax.scatter([], [], s=16, color=fc.CB[k % len(fc.CB)], label=f"模块 {k+1}")
leg = ax.legend(fontsize=5.8, loc="lower right", frameon=False)
ax.set_xlim(-1.45, 1.45)
ax.set_ylim(-1.45, 1.45)
note = ax.text(0.03, 0.03, "边：强度阈值（上 50%）\n点大小 ∝ 度", transform=ax.transAxes,
               fontsize=6.0, color="#555555")
from adjustText import adjust_text
labs = [ax.text(pos[i][0], pos[i][1], str(i), ha="center", va="center",
                fontsize=5.5, zorder=4) for i in top_deg]
adjust_text(labs, ax=ax, objects=list(leg.get_texts()) + [note],
            arrowprops=dict(arrowstyle="-", color="#555555", lw=0.5),
            expand=(1.4, 1.8), force=1.2)

# ---- B 环形模块互作图
ax = axs[0, 1]
fc.chord_diagram(ax, mat, [f"模块 {k+1}" for k in range(n_mod)], fc.CB, alpha=0.40)
ax.set_title("弦宽 ∝ 模块间总权重", fontsize=6.5)

# ---- C 网络拓扑分布
ax = axs[1, 0]
ax.loglog(km, ccdf_obs, color=fc.PALETTE["blue2"], lw=1.4, marker="o", ms=3,
          label="观测网络")
ax.loglog(km, null_cc, color="#9AA0A6", lw=1.2, ls="--", label="泊松 null")
ax.set_xlabel("度 k")
ax.set_ylabel("P (度 ≥ k)")
ax.set_title(f"平均度 ⟨k⟩ = {degs.mean():.2f}", fontsize=6.5)
ax.legend(fontsize=6.0, loc="lower left")

# ---- D 群落与超图结构
ax = axs[1, 1]
L = ax.inset_axes([0.03, 0.14, 0.40, 0.82])
inc_r = inc[np.argsort([module_of[v] for v in nodes])]
cmap = ListedColormap(["#EDEDED", "#0F4D92"])
fc.matrix_heatmap(L, inc_r, cmap=cmap, cbar=False)
L.set_title("节点–超边关联矩阵", fontsize=6.5)
R = ax.inset_axes([0.50, 0.14, 0.47, 0.82])
bins = np.arange(1.5, 7.5, 1.0)
R.hist(sizes_he, bins=bins, color="#C6C6C6", edgecolor="white", lw=0.5)
null_sizes = np.array([rng_null.choice(sizes_he, n_he, replace=True) for _ in range(500)])
for b0, b1 in zip(bins[:-1], bins[1:]):
    mu = np.mean((null_sizes >= b0) & (null_sizes < b1), axis=1)
    R.errorbar((b0 + b1) / 2, mu.mean() * n_he, yerr=mu.std() * n_he * 1.96,
               fmt="o", ms=3, color=fc.PALETTE["coral"], capsize=1.5,
               elinewidth=0.6, lw=0)
R.set_xlabel("超边规模（成员节点数）")
R.set_ylabel("超边数")
R.set_xticks([2, 3, 4, 5, 6])
R.set_title(f"纯超边 {pure}/{n_he}（null 均值 {null_pure.mean():.1f}，P$_{{{'emp'}}}$ = {p_emp:.3f}）",
            fontsize=6.2)
ax.text(0.50, 0.04, f"实际值位于 null 分布第 {q_emp * 100:.0f} 百分位",
        fontsize=5.8, color="#555555")
ax.set_xticks([]); ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)

# ---- E 动态网络演化
ax = axs[2, 0]
labels = [f"模块 {k+1}" for k in range(4)] + ["其他"]
fc.alluvial(ax, [T1, T2], labels, fc.CB[:4] + ["#B8B8B8"], xstep=2.2,
            stage_names=["t1", "t2", "t3"], left_names=labels,
            right_names=labels, ymax=5.5, alpha=0.42)
ax.text(0.5, 1.04, "流宽 ∝ 节点数", transform=ax.transAxes, ha="center", fontsize=6.0)

# ---- F 攻击与鲁棒性曲线
ax = axs[2, 1]
ax.fill_between(fracs, rand_lo, rand_hi, color=fc.PALETTE["blue2"], alpha=0.18, lw=0)
ax.plot(fracs, rand_m, color=fc.PALETTE["blue2"], lw=1.4, label="随机移除")
ax.plot(fracs, deg_curve, color=fc.PALETTE["orange"], lw=1.4, label="按度移除")
ax.plot(fracs, bet_curve, color=fc.PALETTE["green"], lw=1.4, label="按介数移除")
ax.axvline(crit, color="#8A8A8A", lw=0.8, ls="--")
ax.text(crit + 0.01, 0.6, f"临界崩溃点 f ≈ {crit:.2f}\n（按度移除）", fontsize=6.0,
        color="#555555")
ax.set_xlabel("移除节点比例 f")
ax.set_ylabel("最大连通分量占比")
ax.set_xlim(0, 0.6)
ax.legend(fontsize=6.0, loc="upper right")
ax.text(0.985, 0.03, "带：随机策略 30 次重复 95% CI", transform=ax.transAxes,
        ha="right", fontsize=6.0, color="#555555")

saved = fc.save_fig(fig, OUT / "fig07_动态网络鲁棒性")
print("saved:", [str(p) for p in saved])
