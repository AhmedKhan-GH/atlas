"""Concept maps: one for the whole book and one that opens each chapter, after Deisenroth, Faisal and Ong.

Reads outlines/arithmetic-to-tensors-concepts.yml (schema at its top) and the outline, and writes to figures/out:
  concepts-book         part map: parts as boxes, foundations supporting applications
  concepts-ch<N>        the map that opens chapter N

Positions are solved algorithmically in Python and NumPy (network-simplex DAG layering with virtual waypoints,
combinatorial crossing minimisation via multi-start exact per-layer subset DP, sparse-chain folding, continuous
x-coordinate quadratic programming via weighted PAVA, sorted-port C1 cubic Bezier routing, and global collision-free
edge-label placement). Backgrounds are transparent and nodes carry their own light fill, so the maps read on both
the light and the dark page.

    python figures/concept-maps.py            # book map + every chapter map
    python figures/concept-maps.py book       # only the whole-book map
    python figures/concept-maps.py 40 43      # only these chapter maps (and no book map)
    ATLAS_CONCEPTS_PNG=dir python ...         # also write PNG previews
"""
from __future__ import annotations

import math
import os
import sys
import textwrap
from itertools import combinations
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/atlas-mpl")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import yaml
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from matplotlib.path import Path as MPath

from atlas.figures import save

ROOT = Path(__file__).resolve().parent.parent
OUTLINE = ROOT / "outlines" / "arithmetic-to-tensors-proposed.yml"
CONCEPTS = ROOT / "outlines" / "arithmetic-to-tensors-concepts.yml"

PAPER, INK, GREY = "#f8f5ee", "#211d17", "#6f6a62"
EDGE = "#8a8378"

for f in font_manager.findSystemFonts(fontext="otf") + [
    str(p) for p in Path("/usr/local/texlive").glob("*/texmf-dist/fonts/opentype/public/ebgaramond/EBGaramond-*.otf")
]:
    if "EBGaramond-" in f:
        font_manager.fontManager.addfont(f)
FONT = "EB Garamond" if any(f.name == "EB Garamond" for f in font_manager.fontManager.ttflist) else "serif"
plt.rcParams.update({"font.family": FONT, "svg.fonttype": "path", "savefig.transparent": True, "pdf.fonttype": 42})


def tint(colour: str, amount: float) -> str:
    """Blend colour toward the paper: amount 0 is paper, 1 is the colour."""
    c = [int(colour[i : i + 2], 16) for i in (1, 3, 5)]
    p = [int(PAPER[i : i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(p[k] + (c[k] - p[k]) * amount):02x}" for k in range(3))


class Node:
    def __init__(self, key, label: str, sub: str = "", kind: str = "concept", colour: str | None = None):
        self.key = key
        self.label = label
        self.sub = sub
        self.kind = kind
        self.colour = colour
        self.x = self.y = self.w = self.h = 0.0
        self.layer = 0
        self.patch = None


def smart_wrap(text: str, width: int = 22) -> str:
    """Wrap text into at most two balanced lines when it exceeds width."""
    if len(text) <= width or "\n" in text:
        return text
    words = text.split()
    if len(words) <= 1:
        return text
    best, best_score = text, 10**9
    for i in range(1, len(words)):
        a, b = " ".join(words[:i]), " ".join(words[i:])
        score = abs(len(a) - len(b)) + max(0, max(len(a), len(b)) - width) * 5
        if score < best_score:
            best_score = score
            best = a + "\n" + b
    return best


def measure(fig, node: Node, size: float, subsize: float, pad_x: float = 0.28, pad_y: float = 0.18) -> None:
    r = fig.canvas.get_renderer()
    t = fig.text(0, 0, node.label, fontsize=size, ha="center", va="center", linespacing=1.05)
    bb = t.get_window_extent(r)
    w, h = bb.width / fig.dpi, bb.height / fig.dpi
    t.remove()
    if node.sub:
        s = fig.text(0, 0, node.sub, fontsize=subsize)
        w = max(w, s.get_window_extent(r).width / fig.dpi)
        h += subsize / 72 * 1.1
        s.remove()
    node.w, node.h = w + pad_x, h + pad_y


def measure_label(fig, text: str, labelsize: float) -> tuple[float, float]:
    r = fig.canvas.get_renderer()
    t = fig.text(0, 0, text, fontsize=labelsize, style="italic", ha="center", va="center", linespacing=0.95)
    bb = t.get_window_extent(r)
    w, h = bb.width / fig.dpi + 0.14, bb.height / fig.dpi + 0.08
    t.remove()
    return w, h


# ---------------------------------------------------------------- 1. DAG ranking & combinatorial crossing minimisation

def dag_edges(V: list, edges: list[tuple]) -> list[tuple]:
    """Filter edges via DFS topological order so the graph is a strict DAG."""
    state, order = {}, []

    def dfs(u):
        state[u] = 1
        for a, b in edges:
            if a == u and state.get(b) is None:
                dfs(b)
        state[u] = 2
        order.append(u)

    for v in V:
        if v not in state:
            dfs(v)
    pos = {v: i for i, v in enumerate(order[::-1])}
    return [(a, b) for a, b in edges if pos[a] < pos[b]]


def min_span_layers(V: list, E: list[tuple]) -> dict:
    """Minimum-span integer DAG layering via tight-closure shifts (network-simplex equivalent)."""
    L = {v: 0 for v in V}
    for _ in range(len(V)):
        for u, v in E:
            if L[v] < L[u] + 1:
                L[v] = L[u] + 1
    while True:
        imp = False
        bal = {v: 0 for v in V}
        for a, b in E:
            bal[a] -= 1
            bal[b] += 1
        for seed in V:
            for sgn in (1, -1):
                S = {seed}
                q = [seed]
                while q:
                    x = q.pop()
                    for a, b in E:
                        if sgn == 1 and a == x and L[b] == L[a] + 1 and b not in S:
                            S.add(b)
                            q.append(b)
                        if sgn == -1 and b == x and L[b] == L[a] + 1 and a not in S:
                            S.add(a)
                            q.append(a)
                if sgn * sum(bal[x] for x in S) < 0:
                    cuts = [
                        L[b] - L[a] - 1
                        for a, b in E
                        if (a in S and b not in S if sgn == 1 else a not in S and b in S)
                    ]
                    if cuts:
                        sl = min(cuts)
                        if sl > 0:
                            for x in S:
                                L[x] += sgn * sl
                            imp = True
                            break
            if imp:
                break
        if not imp:
            break
    used = sorted(set(L.values()))
    remap = {old: idx for idx, old in enumerate(used)}
    return {v: remap[L[v]] for v in V}


def expand_layers(V: list, E: list[tuple], L: dict):
    """Insert virtual waypoint nodes on multi-layer edges and record intra-layer horizontal edges."""
    all_nodes = list(V)
    L_full = dict(L)
    segs, horiz, chains = [], [], {}
    for idx, (u, v) in enumerate(E):
        if L[v] < L[u]:
            return None
        if L[u] == L[v]:
            horiz.append((u, v, idx))
            chains[idx] = [u, v]
            continue
        pts = [u]
        prev = u
        for ly in range(L[u] + 1, L[v]):
            d = ("d", idx, ly)
            L_full[d] = ly
            all_nodes.append(d)
            segs.append((prev, d))
            pts.append(d)
            prev = d
        segs.append((prev, v))
        pts.append(v)
        chains[idx] = pts
    return all_nodes, L_full, segs, horiz, chains


def count_combinatorial_crossings(cur: dict, L_full: dict, segs: list, horiz: list) -> int:
    pos = {v: i for L_ in cur.values() for i, v in enumerate(L_)}
    cr = 0
    for u, v, _ in horiz:
        if pos[v] != pos[u] + 1:
            cr += 1000 + abs(pos[v] - pos[u] - 1) * 100
    by_l = {l: [] for l in cur}
    for a, b in segs:
        by_l[L_full[a]].append((a, b))
    for es in by_l.values():
        for i in range(len(es)):
            u1, v1 = es[i]
            for j in range(i + 1, len(es)):
                u2, v2 = es[j]
                if u1 != u2 and v1 != v2 and (pos[u1] - pos[u2]) * (pos[v1] - pos[v2]) < 0:
                    cr += 1
    return cr


def optimise_layer_orders(V: list, E: list[tuple], L: dict, trials: int = 48):
    """Multi-start barycentre + exact per-layer subset-DP permutation solver + dummy-chain moves."""
    exp = expand_layers(V, E, L)
    if exp is None:
        return 10**9, None, None
    all_nodes, L_full, segs, horiz, chains = exp
    h_next, h_prev = {}, {}
    for u, v, _ in horiz:
        if u in h_next or v in h_prev:
            return 10**9, None, None
        h_next[u] = v
        h_prev[v] = u

    layers_raw = {}
    for v in all_nodes:
        layers_raw.setdefault(L_full[v], []).append(v)
    top = sorted(layers_raw)
    blocks_by_l = {}
    for l in top:
        seen, blks = set(), []
        for v in layers_raw[l]:
            if v in seen or v in h_prev:
                continue
            blk = [v]
            seen.add(v)
            cur_v = v
            while cur_v in h_next:
                nxt_v = h_next[cur_v]
                if nxt_v in seen:
                    return 10**9, None, None
                blk.append(nxt_v)
                seen.add(nxt_v)
                cur_v = nxt_v
            blks.append(tuple(blk))
        if len(seen) != len(layers_raw[l]):
            return 10**9, None, None
        blocks_by_l[l] = blks

    adj_up = {v: [] for v in all_nodes}
    adj_dn = {v: [] for v in all_nodes}
    for a, b in segs:
        adj_dn[a].append(b)
        adj_up[b].append(a)

    def solve_blocks(blks, l, cur_nodes):
        k = len(blks)
        if k <= 1:
            return blks
        pup = {v: i for i, v in enumerate(cur_nodes.get(l - 1, []))}
        pdn = {v: i for i, v in enumerate(cur_nodes.get(l + 1, []))}
        ups = [[pup[p] for u in blk for p in adj_up[u]] for blk in blks]
        dns = [[pdn[p] for u in blk for p in adj_dn[u]] for blk in blks]
        barys = [float(np.mean(ups[i] + dns[i])) if (ups[i] or dns[i]) else 0.0 for i in range(k)]
        if k > 12:
            return [blks[i] for i in sorted(range(k), key=lambda i: barys[i])]
        C = [[0.0] * k for _ in range(k)]
        for i in range(k):
            ui_up, ui_dn = ups[i], dns[i]
            for j in range(i + 1, k):
                uj_up, uj_dn = ups[j], dns[j]
                cij = sum(pu > qu for pu in ui_up for qu in uj_up) + sum(pd > qd for pd in ui_dn for qd in uj_dn)
                cji = sum(qu > pu for pu in ui_up for qu in uj_up) + sum(qd > pd for pd in ui_dn for qd in uj_dn)
                C[i][j] = cij + (1e-4 if barys[i] > barys[j] else 0.0)
                C[j][i] = cji + (1e-4 if barys[j] > barys[i] else 0.0)
        N = 1 << k
        dp = [1e18] * N
        par = [-1] * N
        dp[0] = 0.0
        for mask in range(N - 1):
            b0 = dp[mask]
            for nxt in range(k):
                if not (mask & (1 << nxt)):
                    m, add = mask, 0.0
                    while m:
                        lsb = m & -m
                        add += C[lsb.bit_length() - 1][nxt]
                        m ^= lsb
                    nm = mask | (1 << nxt)
                    if b0 + add < dp[nm]:
                        dp[nm] = b0 + add
                        par[nm] = nxt
        order, mask = [], N - 1
        while mask:
            nxt = par[mask]
            order.append(blks[nxt])
            mask ^= 1 << nxt
        return order[::-1]

    rng = np.random.default_rng(17)
    multi_chains = [pts[1:-1] for pts in chains.values() if len(pts) > 3]
    best_key = (10**9, 1e18)
    best_cur = None

    for tr in range(trials):
        bcur = {l: list(blocks_by_l[l]) for l in top}
        if tr == 1:
            for l in top:
                bcur[l] = bcur[l][::-1]
        elif tr > 1:
            for l in top:
                rng.shuffle(bcur[l])
            if multi_chains and tr % 2 == 0:
                ch = multi_chains[(tr // 2) % len(multi_chains)]
                side = (tr // 4) % 2
                for d in ch:
                    ly = L_full[d]
                    bcur[ly].remove((d,))
                    if side == 0:
                        bcur[ly].insert(0, (d,))
                    else:
                        bcur[ly].append((d,))
        cur_nodes = {l: [v for blk in bcur[l] for v in blk] for l in top}
        for sw in range(6):
            for l in (top if sw % 2 == 0 else top[::-1]):
                bcur[l] = solve_blocks(bcur[l], l, cur_nodes)
                cur_nodes[l] = [v for blk in bcur[l] for v in blk]
        cr = count_combinatorial_crossings(cur_nodes, L_full, segs, horiz)
        norm_p = {
            v: (i / max(1, len(L_) - 1) if len(L_) > 1 else 0.5)
            for L_ in cur_nodes.values()
            for i, v in enumerate(L_)
        }
        disp = sum(abs(norm_p[a] - norm_p[b]) for a, b in segs)
        if (cr, disp) < best_key:
            best_key = (cr, disp)
            best_cur = cur_nodes
    return best_key[0], best_cur, exp


# ---------------------------------------------------------------- 2. Continuous x-coordinate QP & full DAG solver

def pava(weights: np.ndarray, targets: np.ndarray) -> np.ndarray:
    """Exact weighted Pool-Adjacent-Violators isotonic regression: min sum w_i (z_i - t_i)^2 s.t. z_0 <= ... <= z_{m-1}."""
    blocks: list[list] = []
    for w, t in zip(weights, targets):
        blocks.append([float(w), float(w * t), 1])
        while len(blocks) >= 2 and blocks[-2][1] / blocks[-2][0] > blocks[-1][1] / blocks[-1][0]:
            b2 = blocks.pop()
            blocks[-1][0] += b2[0]
            blocks[-1][1] += b2[1]
            blocks[-1][2] += b2[2]
    out = np.empty(len(weights), dtype=float)
    idx = 0
    for ws, wts, cnt in blocks:
        out[idx : idx + cnt] = wts / ws
        idx += cnt
    return out


def solve_x_coordinates(
    nodes: dict[object, Node], cur: dict, segs: list, horiz: list, h_labels: dict, gapx: float = 0.42
) -> None:
    """Convex QP via alternating exact PAVA sweeps so connected nodes align smoothly without a rigid grid."""
    top = sorted(cur)
    adj_up = {v: [] for L_ in cur.values() for v in L_}
    adj_dn = {v: [] for L_ in cur.values() for v in L_}
    for a, b in segs:
        adj_dn[a].append(b)
        adj_up[b].append(a)
    h_map = {(u, v): idx for u, v, idx in horiz}

    seps_by_l = {}
    for l in top:
        L_ = cur[l]
        seps = [0.0]
        for i in range(1, len(L_)):
            u, v = L_[i - 1], L_[i]
            nu, nv = nodes[u], nodes[v]
            if (u, v) in h_map:
                lw = h_labels[h_map[(u, v)]][0]
                sep = nu.w / 2 + nv.w / 2 + max(0.75, lw + 0.56)
            elif nu.kind == "dummy" and nv.kind == "dummy":
                sep = 0.78
            elif nu.kind == "dummy" or nv.kind == "dummy":
                sep = nu.w / 2 + nv.w / 2 + 0.54
            else:
                sep = nu.w / 2 + nv.w / 2 + gapx
            seps.append(seps[-1] + sep)
        seps_by_l[l] = np.array(seps, dtype=float)
        mid = seps[-1] / 2
        for i, v in enumerate(L_):
            nodes[v].x = seps[i] - mid

    def seg_weight(a, b):
        da, db = nodes[a].kind == "dummy", nodes[b].kind == "dummy"
        return 9.0 if (da and db) else (4.5 if (da or db) else 2.0)

    for it in range(120):
        for l in (top if it % 2 == 0 else top[::-1]):
            L_ = cur[l]
            d = seps_by_l[l]
            ws = np.empty(len(L_), dtype=float)
            ts = np.empty(len(L_), dtype=float)
            for i, u in enumerate(L_):
                w_tot = 0.002 if nodes[u].kind != "dummy" else 1e-5
                wx_tot = 0.0
                for p in adj_up[u]:
                    w = seg_weight(p, u)
                    w_tot += w
                    wx_tot += w * nodes[p].x
                for p in adj_dn[u]:
                    w = seg_weight(u, p)
                    w_tot += w
                    wx_tot += w * nodes[p].x
                ws[i] = w_tot
                ts[i] = (wx_tot / w_tot) - d[i]
            xs = pava(ws, ts) + d
            for i, u in enumerate(L_):
                nodes[u].x = float(xs[i])

    real_xs = [v for n in nodes.values() if n.kind != "dummy" for v in (n.x - n.w / 2, n.x + n.w / 2)]
    shift = 0.5 * (min(real_xs) + max(real_xs))
    for n in nodes.values():
        n.x -= shift


def layout_dag(
    fig,
    nodes: dict[object, Node],
    edges: list[tuple[object, object, str]],
    labelsize: float,
    target_max_layers: int = 8,
    max_row_nodes: int = 4,
    max_row_width: float = 11.0,
    gapx: float = 0.42,
    chan_h: float = 1.08,
):
    """Full algorithmic DAG layout: rank -> crossing-eliminating rank shifts -> sparse-layer folding -> continuous x QP."""
    V = list(nodes.keys())
    E = dag_edges(V, [(a, b) for a, b, _ in edges])
    assert len(E) == len(edges), "Concept map contains a cycle"
    label_dims = {idx: measure_label(fig, text, labelsize) for idx, (_, _, text) in enumerate(edges)}

    L = min_span_layers(V, E)
    best_cr, best_cur, best_exp = optimise_layer_orders(V, E, L, trials=48)
    best_L = dict(L)

    in_deg = {v: 0 for v in V}
    out_adj = {v: [] for v in V}
    in_adj = {v: [] for v in V}
    for a, b in E:
        in_deg[b] += 1
        out_adj[a].append(b)
        in_adj[b].append(a)

    def shift_and_tighten(base_L, v, sh, shifted_set):
        L2 = dict(base_L)
        L2[v] += sh
        for _ in range(len(V)):
            for a, b in E:
                if L2[b] < L2[a] + 1:
                    L2[b] = L2[a] + 1
        for u in V:
            if in_deg[u] == 0 and out_adj[u] and u not in shifted_set:
                L2[u] = min(L2[w] - 1 for w in out_adj[u])
        used = sorted(set(L2.values()))
        remap = {old: idx for idx, old in enumerate(used)}
        return {k: remap[val] for k, val in L2.items()}

    shifted: set = set()
    cap_layers = max(best_L.values()) + 1 + 4
    for _ in range(5):
        if best_cr == 0:
            break
        cand_best = None
        for v in V:
            for sh in (1, 2, 3, 4):
                pin_try = shifted | {v}
                L_try = shift_and_tighten(best_L, v, sh, pin_try)
                if max(L_try.values()) + 1 > cap_layers:
                    continue
                cr2, cur2, exp2 = optimise_layer_orders(V, E, L_try, trials=16)
                if cr2 < best_cr:
                    span2 = sum(L_try[b] - L_try[a] for a, b in E)
                    nl2 = max(L_try.values()) + 1
                    score = (cr2, nl2, span2)
                    if cand_best is None or score < cand_best[0]:
                        cand_best = (score, L_try, cr2, cur2, exp2, pin_try)
        if cand_best is None:
            break
        _, best_L, best_cr, best_cur, best_exp, shifted = cand_best

    if shifted:
        best_cr, best_cur, best_exp = optimise_layer_orders(V, E, best_L, trials=48)

    def row_est_width(L_cand: dict, layer_idx: int) -> float:
        reals = [v for v in V if L_cand[v] == layer_idx]
        w = sum(nodes[v].w for v in reals) + gapx * max(0, len(reals) - 1)
        for idx, (a, b) in enumerate(E):
            if L_cand[a] == layer_idx and L_cand[b] == layer_idx:
                w += max(0.65, label_dims[idx][0] + 0.46) - gapx
        return w

    while max(best_L.values()) + 1 > target_max_layers:
        num_l = max(best_L.values()) + 1
        fold_cand = None
        for l in range(num_l - 1):
            merged_real = [v for v in V if best_L[v] in (l, l + 1)]
            if len(merged_real) <= max_row_nodes:
                L2 = {v: (val if val <= l else val - 1) for v, val in best_L.items()}
                est_w = row_est_width(L2, l)
                if est_w <= max_row_width:
                    cr2, cur2, exp2 = optimise_layer_orders(V, E, L2, trials=32)
                    if cr2 <= best_cr:
                        key = (cr2, len(merged_real), est_w)
                        if fold_cand is None or key < fold_cand[0]:
                            fold_cand = (key, L2, cr2, cur2, exp2)
        if fold_cand is None:
            # Try moving one flexible node to another feasible layer to enable a bounded merge
            for v in V:
                lo_l = max([best_L[p] for p in in_adj[v]], default=0)
                hi_l = min([best_L[c] for c in out_adj[v]], default=num_l - 1)
                for dest in range(lo_l, hi_l + 1):
                    if dest == best_L[v]:
                        continue
                    L_mv = dict(best_L)
                    L_mv[v] = dest
                    used = sorted(set(L_mv.values()))
                    remap = {old: idx for idx, old in enumerate(used)}
                    L_mv = {k: remap[val] for k, val in L_mv.items()}
                    nl_mv = max(L_mv.values()) + 1
                    if any(sum(1 for u in V if L_mv[u] == li) > max_row_nodes for li in range(nl_mv)):
                        continue
                    if any(row_est_width(L_mv, li) > max_row_width for li in range(nl_mv)):
                        continue
                    if nl_mv < num_l:
                        cr2, cur2, exp2 = optimise_layer_orders(V, E, L_mv, trials=24)
                        if cr2 <= best_cr:
                            key = (cr2, sum(1 for u in V if L_mv[u] == L_mv[v]), row_est_width(L_mv, L_mv[v]))
                            if fold_cand is None or key < fold_cand[0]:
                                fold_cand = (key, L_mv, cr2, cur2, exp2)
                    else:
                        for l in range(nl_mv - 1):
                            merged_real = [u for u in V if L_mv[u] in (l, l + 1)]
                            if len(merged_real) > max_row_nodes:
                                continue
                            L2 = {u: (val if val <= l else val - 1) for u, val in L_mv.items()}
                            est_w = row_est_width(L2, l)
                            if est_w > max_row_width:
                                continue
                            cr2, cur2, exp2 = optimise_layer_orders(V, E, L2, trials=24)
                            if cr2 <= best_cr:
                                key = (cr2, len(merged_real), est_w)
                                if fold_cand is None or key < fold_cand[0]:
                                    fold_cand = (key, L2, cr2, cur2, exp2)
        if fold_cand is None:
            break
        _, best_L, best_cr, best_cur, best_exp = fold_cand

    best_cr, best_cur, best_exp = optimise_layer_orders(V, E, best_L, trials=48)
    all_nodes, L_full, segs, horiz, chains = best_exp
    for k in all_nodes:
        if k not in nodes:
            d = Node(k, "", kind="dummy")
            d.w, d.h = 0.22, 0.04
            nodes[k] = d
        nodes[k].layer = L_full[k]

    solve_x_coordinates(nodes, best_cur, segs, horiz, label_dims, gapx=gapx)

    top = sorted(best_cur)
    max_h = {}
    for l in top:
        reals = [nodes[v].h for v in best_cur[l] if nodes[v].kind != "dummy"]
        max_h[l] = max(reals) if reals else 0.30
    y_layer = {top[0]: 0.0}
    chan_bounds = {}
    for idx_l in range(len(top) - 1):
        l, lnxt = top[idx_l], top[idx_l + 1]
        y_top_c = y_layer[l] - max_h[l] / 2 - 0.04
        y_bot_c = y_top_c - chan_h
        chan_bounds[l] = (y_top_c, y_bot_c)
        y_layer[lnxt] = y_bot_c - 0.04 - max_h[lnxt] / 2
    for l in top:
        for v in best_cur[l]:
            nodes[v].y = y_layer[l]

    return chains, chan_bounds, label_dims


# ---------------------------------------------------------------- 3. Spline routing, collision-free labels & drawing

def build_edge_polylines(nodes: dict, edges: list, chains: dict, chan_bounds: dict) -> list[list[tuple[float, float]]]:
    """Construct smooth C1 channel-routed cubic Bezier polylines with sorted node ports."""
    out_ports = {k: [] for k, n in nodes.items() if n.kind != "dummy"}
    in_ports = {k: [] for k, n in nodes.items() if n.kind != "dummy"}
    for idx, (a, b, _) in enumerate(edges):
        pts = chains[idx]
        if nodes[a].layer == nodes[b].layer:
            continue
        out_ports[a].append((idx, pts[1]))
        in_ports[b].append((idx, pts[-2]))

    dx_out, dx_in = {}, {}
    for k, lst in out_ports.items():
        if len(lst) == 1:
            dx_out[lst[0][0]] = 0.0
        elif lst:
            lst.sort(key=lambda item: (nodes[item[1]].x, nodes[edges[item[0]][1]].x))
            span = min(0.30 * nodes[k].w, 0.38)
            for (eidx, _), off in zip(lst, np.linspace(-span, span, len(lst))):
                dx_out[eidx] = float(off)
    for k, lst in in_ports.items():
        if len(lst) == 1:
            dx_in[lst[0][0]] = 0.0
        elif lst:
            lst.sort(key=lambda item: (nodes[item[1]].x, nodes[edges[item[0]][0]].x))
            span = min(0.30 * nodes[k].w, 0.38)
            for (eidx, _), off in zip(lst, np.linspace(-span, span, len(lst))):
                dx_in[eidx] = float(off)

    polylines = []
    ts = np.linspace(0.0, 1.0, 29)
    for idx, (a, b, _) in enumerate(edges):
        na, nb = nodes[a], nodes[b]
        if na.layer == nb.layer:
            x0 = na.x + na.w / 2 + 0.02
            x1 = nb.x - nb.w / 2 - 0.03
            polylines.append([(float(x), float(na.y)) for x in np.linspace(x0, x1, 17)])
            continue
        chain = chains[idx]
        pts = []
        for s in range(len(chain) - 1):
            u, v = chain[s], chain[s + 1]
            nu, nv = nodes[u], nodes[v]
            x0 = nu.x + (dx_out[idx] if s == 0 else 0.0)
            x3 = nv.x + (dx_in[idx] if s == len(chain) - 2 else 0.0)
            y_start = (nu.y - nu.h / 2 - 0.01) if s == 0 else chan_bounds[nu.layer - 1][1]
            y_end = (nv.y + nv.h / 2 + 0.02) if s == len(chain) - 2 else chan_bounds[nv.layer][0]
            y_ctop, y_cbot = chan_bounds[nu.layer]
            y_mid = 0.5 * (y_ctop + y_cbot)
            if y_start > y_ctop + 1e-6:
                if not pts:
                    pts.append((x0, y_start))
                pts.append((x0, y_ctop))
            elif not pts:
                pts.append((x0, y_ctop))
            for t in ts[1:]:
                mt = 1.0 - t
                bx = (mt**3 + 3 * mt**2 * t) * x0 + (3 * mt * t**2 + t**3) * x3
                by = mt**3 * y_ctop + 3 * mt**2 * t * y_mid + 3 * mt * t**2 * y_mid + t**3 * y_cbot
                pts.append((float(bx), float(by)))
            if y_cbot > y_end + 1e-6:
                pts.append((x3, y_end))
        polylines.append(pts)
    return polylines


def rect_of(n: Node, pad: float = 0.0):
    return (n.x - n.w / 2 - pad, n.y - n.h / 2 - pad, n.x + n.w / 2 + pad, n.y + n.h / 2 + pad)


def boxes_overlap(a, b) -> bool:
    return not (a[2] <= b[0] or a[0] >= b[2] or a[3] <= b[1] or a[1] >= b[3])


def seg_hits_box(p1, p2, r) -> bool:
    if max(p1[0], p2[0]) < r[0] or min(p1[0], p2[0]) > r[2] or max(p1[1], p2[1]) < r[1] or min(p1[1], p2[1]) > r[3]:
        return False
    if (r[0] <= p1[0] <= r[2] and r[1] <= p1[1] <= r[3]) or (r[0] <= p2[0] <= r[2] and r[1] <= p2[1] <= r[3]):
        return True
    corners = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    return any(seg_proper_intersect(p1, p2, corners[c], corners[(c + 1) % 4]) for c in range(4))


def poly_hits_box(pts: list[tuple[float, float]], r) -> bool:
    return any(seg_hits_box(pts[s], pts[s + 1], r) for s in range(len(pts) - 1))


def place_labels_globally(
    nodes: dict, edges: list, polylines: list, label_dims: dict, extra_rects: list | None = None
) -> list[tuple[float, float, tuple]]:
    """Place all edge labels via coordinate-descent refinement with hard box, arrowhead, and other-edge clearance."""
    real_rects = [rect_of(n, 0.14) for n in nodes.values() if n.kind != "dummy"] + list(extra_rects or [])
    cands_per_edge = []
    for idx, (a, b, _) in enumerate(edges):
        lw, lh = label_dims[idx]
        pts = polylines[idx]
        if nodes[a].layer == nodes[b].layer:
            mx = 0.5 * (pts[0][0] + pts[-1][0])
            my = pts[0][1]
            cands_per_edge.append([(0.0, mx, my, (mx - lw / 2, my - lh / 2, mx + lw / 2, my + lh / 2))])
            continue
        dists = [0.0]
        for p, q in zip(pts, pts[1:]):
            dists.append(dists[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
        tot = dists[-1]
        p_start, p_end = pts[0], pts[-1]
        cands = []
        offsets = (
            (0.0, 0.0),
            (-0.16, 0.0),
            (0.16, 0.0),
            (-0.32, 0.0),
            (0.32, 0.0),
            (0.0, 0.14),
            (0.0, -0.14),
            (-0.48, 0.0),
            (0.48, 0.0),
        )
        for f in np.linspace(0.12, 0.88, 39):
            target = f * tot
            k = min(range(len(pts)), key=lambda j: abs(dists[j] - target))
            px, py = pts[k]
            for dx, dy in offsets:
                x, y = px + dx, py + dy
                box = (x - lw / 2, y - lh / 2, x + lw / 2, y + lh / 2)
                if any(boxes_overlap(box, r) for r in real_rects):
                    continue
                # Clearance from exit port and entry arrowhead
                end_pad = (box[0] - 0.16, box[1] - 0.16, box[2] + 0.16, box[3] + 0.16)
                end_hit = (
                    (end_pad[0] <= p_start[0] <= end_pad[2] and end_pad[1] <= p_start[1] <= end_pad[3])
                    or (end_pad[0] <= p_end[0] <= end_pad[2] and end_pad[1] <= p_end[1] <= end_pad[3])
                )
                # Clearance from all OTHER edge polylines
                edge_pad = (box[0] - 0.08, box[1] - 0.06, box[2] + 0.08, box[3] + 0.06)
                other_hits = sum(poly_hits_box(polylines[j], edge_pad) for j in range(len(edges)) if j != idx)
                cost = other_hits * 5000.0 + (2000.0 if end_hit else 0.0) + abs(f - 0.5) * 3.0 + (abs(dx) + abs(dy)) * 14.0
                cands.append((cost, x, y, box))
        if not cands:
            mx, my = pts[len(pts) // 2]
            cands.append((100000.0, mx, my, (mx - lw / 2, my - lh / 2, mx + lw / 2, my + lh / 2)))
        cands_per_edge.append(cands)

    order = sorted(range(len(edges)), key=lambda i: min(c[0] for c in cands_per_edge[i]) + len(cands_per_edge[i]) * 0.01)
    chosen: list = [None] * len(edges)
    for idx in order:
        best = None
        for base_cost, x, y, box in cands_per_edge[idx]:
            ov = sum(boxes_overlap(box, chosen[j][2]) for j in range(len(edges)) if chosen[j] is not None)
            cost = ov * 100000.0 + base_cost
            if best is None or cost < best[0]:
                best = (cost, (x, y, box))
        chosen[idx] = best[1]

    for _ in range(8):
        changed = False
        for idx in order:
            best = None
            for base_cost, x, y, box in cands_per_edge[idx]:
                ov = sum(boxes_overlap(box, chosen[j][2]) for j in range(len(edges)) if j != idx)
                pad_box = (box[0] - 0.06, box[1] - 0.05, box[2] + 0.06, box[3] + 0.05)
                near = sum(boxes_overlap(pad_box, chosen[j][2]) for j in range(len(edges)) if j != idx)
                cost = ov * 100000.0 + near * 40.0 + base_cost
                if best is None or cost < best[0]:
                    best = (cost, (x, y, box))
            if best[1] != chosen[idx]:
                chosen[idx] = best[1]
                changed = True
        if not changed:
            break
    return chosen


def seg_proper_intersect(p1, p2, p3, p4) -> bool:
    def ccw(A, B, C):
        return (C[1] - A[1]) * (B[0] - A[0]) - (B[1] - A[1]) * (C[0] - A[0])

    d1, d2 = ccw(p3, p4, p1), ccw(p3, p4, p2)
    d3, d4 = ccw(p1, p2, p3), ccw(p1, p2, p4)
    return ((d1 > 1e-9 and d2 < -1e-9) or (d1 < -1e-9 and d2 > 1e-9)) and (
        (d3 > 1e-9 and d4 < -1e-9) or (d3 < -1e-9 and d4 > 1e-9)
    )


def count_geometry(nodes: dict, edges: list, polylines: list, labels: list) -> dict[str, int]:
    """Count exact geometric edge-edge crossings, edge-box intersections, and label collisions."""
    real = {k: n for k, n in nodes.items() if n.kind != "dummy"}
    edge_crossings = 0
    for i in range(len(edges)):
        pi = polylines[i]
        for j in range(i + 1, len(edges)):
            pj = polylines[j]
            if any(
                seg_proper_intersect(pi[s1], pi[s1 + 1], pj[s2], pj[s2 + 1])
                for s1 in range(len(pi) - 1)
                for s2 in range(len(pj) - 1)
            ):
                edge_crossings += 1
    edge_box = 0
    for i, (a, b, _) in enumerate(edges):
        pi = polylines[i]
        for k, n in real.items():
            if k != a and k != b and poly_hits_box(pi, rect_of(n, 0.0)):
                edge_box += 1
    label_box = sum(boxes_overlap(labels[i][2], rect_of(n, 0.0)) for i in range(len(edges)) for n in real.values())
    label_label = sum(boxes_overlap(labels[i][2], labels[j][2]) for i, j in combinations(range(len(edges)), 2))
    label_other_edge = sum(
        poly_hits_box(polylines[j], labels[i][2])
        for i in range(len(edges))
        for j in range(len(edges))
        if i != j
    )
    return dict(
        edge_crossings=edge_crossings,
        edge_box=edge_box,
        label_box=label_box,
        label_label=label_label,
        label_other_edge=label_other_edge,
    )


def draw_node(ax, n: Node, size: float, subsize: float, z: int = 3) -> None:
    colour = n.colour
    if n.kind == "concept":
        face, edge, txt, lw = PAPER, colour or INK, INK, 1.1
    else:
        face, edge, txt, lw = tint(colour, 0.38), colour, INK, 1.4
    n.patch = FancyBboxPatch(
        (n.x - n.w / 2, n.y - n.h / 2),
        n.w,
        n.h,
        boxstyle="round,pad=0,rounding_size=0.07",
        fc=face,
        ec=edge,
        lw=lw,
        zorder=z,
    )
    ax.add_patch(n.patch)
    dy = subsize / 72 * 0.55 if n.sub else 0
    ax.text(n.x, n.y + dy, n.label, ha="center", va="center", fontsize=size, color=txt, zorder=z + 1, linespacing=1.05)
    if n.sub:
        ax.text(
            n.x,
            n.y - n.h / 2 + subsize / 72 * 0.95,
            n.sub,
            ha="center",
            va="center",
            fontsize=subsize,
            color=GREY,
            zorder=z + 1,
            style="italic",
        )


def draw_graph_edges(ax, edges: list, polylines: list, labels: list, labelsize: float, colours: dict | None = None) -> None:
    for idx, (a, _, text) in enumerate(edges):
        pts = polylines[idx]
        x, y, _ = labels[idx]
        colour = (colours or {}).get(a, EDGE)
        ax.add_patch(
            FancyArrowPatch(
                path=MPath(pts),
                arrowstyle="-|>",
                mutation_scale=11,
                lw=1.1,
                color=colour,
                shrinkA=0,
                shrinkB=0,
                zorder=1,
            )
        )
        ax.text(
            x,
            y,
            text,
            ha="center",
            va="center",
            fontsize=labelsize,
            style="italic",
            color=GREY,
            linespacing=0.95,
            zorder=5,
            bbox=dict(boxstyle="round,pad=0.14", fc=PAPER, ec="none", alpha=0.98),
        )


def canvas(w: float, h: float):
    fig = plt.figure(figsize=(max(w, 1), max(h, 1)), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.axis("off")
    return fig, ax


def finish(fig, ax, nodes: dict, labels: list, name: str, margin: float = 0.35, extra=()) -> None:
    reals = [n for n in nodes.values() if n.kind != "dummy"]
    xs = (
        [v for n in reals for v in (n.x - n.w / 2, n.x + n.w / 2)]
        + [b[0] for _, _, b in labels]
        + [b[2] for _, _, b in labels]
        + [e[0] for e in extra]
        + [e[2] for e in extra]
    )
    ys = (
        [v for n in reals for v in (n.y - n.h / 2, n.y + n.h / 2)]
        + [b[1] for _, _, b in labels]
        + [b[3] for _, _, b in labels]
        + [e[1] for e in extra]
        + [e[3] for e in extra]
    )
    x0, x1, y0, y1 = min(xs) - margin, max(xs) + margin, min(ys) - margin, max(ys) + margin
    fig.set_size_inches(x1 - x0, y1 - y0)
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    save(fig, name)
    png = os.environ.get("ATLAS_CONCEPTS_PNG")
    if png:
        Path(png).mkdir(parents=True, exist_ok=True)
        fig.savefig(Path(png) / f"{name}.png", dpi=110, transparent=False, facecolor=PAPER)
    plt.close(fig)


# ---------------------------------------------------------------- 4. Outline lookups & map builders

def outline_index():
    data = yaml.safe_load(OUTLINE.read_text())
    parts, chapters, sections = {}, {}, {}
    for p in data["parts"]:
        parts[str(p["number"])] = p
        for c in p["chapters"]:
            chapters[int(c["number"])] = (c, str(p["number"]))
            for s in c["sections"]:
                sections[s["id"]] = s
    return parts, chapters, sections


def group_colours() -> dict:
    book = yaml.safe_load(CONCEPTS.read_text())["book"]
    return {p: g["colour"] for g in book["groups"] for p in g["parts"]}


def chapter_map(n: int, spec: dict, chapters: dict, sections: dict) -> dict[str, int]:
    ch, _ = chapters[n]
    SIZE, SUB, LAB = 12, 8.5, 9.5
    colours = group_colours()
    fig, ax = canvas(10, 10)
    nodes: dict[object, Node] = {}
    for c in spec["nodes"]:
        sec = sections[c["section"]]
        assert sec["number"].split(".")[0] == str(n), f"{c['id']}: section {sec['number']} is not in chapter {n}"
        nodes[c["id"]] = Node(c["id"], c["label"], "§" + sec["number"])
        measure(fig, nodes[c["id"]], SIZE, SUB)
    edges = []
    for a, b, text in spec["edges"]:
        assert a in nodes and b in nodes, f"chapter {n}: bad edge {a}->{b}"
        edges.append((a, b, text))
    for link in spec.get("links", []):
        assert link["node"] in nodes, f"chapter {n}: bad link {link['node']}"
        other, other_part = chapters[link["chapter"]]
        key = f"ch{link['chapter']}-{link['direction']}"
        if key not in nodes:
            nd = Node(
                key,
                textwrap.fill(f"Chapter {link['chapter']}  {other['title']}", 20),
                kind="chapter",
                colour=colours[other_part],
            )
            measure(fig, nd, SIZE - 1, SUB)
            nodes[key] = nd
        edges.append((key, link["node"], link["label"]) if link["direction"] == "in" else (link["node"], key, link["label"]))

    chains, chan_bounds, label_dims = layout_dag(
        fig, nodes, edges, LAB, target_max_layers=8, max_row_width=11.0, gapx=0.42, chan_h=1.08
    )
    polylines = build_edge_polylines(nodes, edges, chains, chan_bounds)
    labels = place_labels_globally(nodes, edges, polylines, label_dims)
    stats = count_geometry(nodes, edges, polylines, labels)

    for nd in nodes.values():
        if nd.kind != "dummy":
            draw_node(ax, nd, SIZE - (1 if nd.kind == "chapter" else 0), SUB)
    edge_cols = {k: nd.colour for k, nd in nodes.items() if nd.kind == "chapter"}
    draw_graph_edges(ax, edges, polylines, labels, LAB, edge_cols)

    reals = [nd for nd in nodes.values() if nd.kind != "dummy"]
    x0 = min(nd.x - nd.w / 2 for nd in reals)
    y_top = max(nd.y + nd.h / 2 for nd in reals)
    title = f"Chapter {n}  {ch['title']}"
    ax.text(x0, y_top + 0.55, title, fontsize=16, color=INK, ha="left", va="center", weight="bold")
    finish(fig, ax, nodes, labels, f"concepts-ch{n}", extra=[(x0, y_top + 0.3, x0 + 0.13 * len(title), y_top + 0.85)])
    return stats


def part_map(parts: dict) -> dict[str, int]:
    book = yaml.safe_load(CONCEPTS.read_text())["book"]
    colours = group_colours()
    SIZE, SUB, LAB = 24.5, 17.0, 18.0
    fig, ax = canvas(10, 10)
    nodes: dict[object, Node] = {}
    for k, p in parts.items():
        nums = [int(c["number"]) for c in p["chapters"]]
        nodes[k] = Node(
            k, smart_wrap(f"{k}  {p['title']}", 21), f"chapters {nums[0]}–{nums[-1]}", "chapter", colours[k]
        )
        measure(fig, nodes[k], SIZE, SUB, pad_x=0.26, pad_y=0.14)
    edges = [tuple(e) for e in book["part_edges"]]

    chains, chan_bounds, label_dims = layout_dag(
        fig,
        nodes,
        edges,
        LAB,
        target_max_layers=9,
        max_row_nodes=3,
        max_row_width=15.5,
        gapx=0.46,
        chan_h=0.84,
    )
    polylines = build_edge_polylines(nodes, edges, chains, chan_bounds)

    reals = [nd for nd in nodes.values() if nd.kind != "dummy"]
    x_right = max(nd.x + nd.w / 2 for nd in reals)
    y_top = max(nd.y + nd.h / 2 for nd in reals)
    # Tuck the 4-item legend as a compact vertical stack in the open upper-right corner
    leg_fs = 17.0
    leg_sw, leg_sh, leg_gap, leg_dy = 0.42, 0.30, 0.16, 0.46
    r = fig.canvas.get_renderer()
    max_lw = 0.0
    for g in book["groups"]:
        t = fig.text(0, 0, g["name"], fontsize=leg_fs)
        max_lw = max(max_lw, t.get_window_extent(r).width / fig.dpi)
        t.remove()
    leg_w = leg_sw + leg_gap + max_lw + 0.36
    leg_h = len(book["groups"]) * leg_dy + 0.14
    leg_x0, leg_y1 = x_right - leg_w, y_top
    leg_y0 = leg_y1 - leg_h
    leg_rect = (leg_x0 - 0.12, leg_y0 - 0.12, x_right + 0.12, leg_y1 + 0.12)

    labels = place_labels_globally(nodes, edges, polylines, label_dims, extra_rects=[leg_rect])
    stats = count_geometry(nodes, edges, polylines, labels)

    for nd in nodes.values():
        if nd.kind != "dummy":
            draw_node(ax, nd, SIZE, SUB)
    draw_graph_edges(ax, edges, polylines, labels, LAB, colours)

    ax.add_patch(
        FancyBboxPatch(
            (leg_x0, leg_y0),
            leg_w,
            leg_h,
            boxstyle="round,pad=0,rounding_size=0.10",
            fc=PAPER,
            ec="#cdc3b1",
            lw=1.0,
            zorder=2,
        )
    )
    ly = leg_y1 - 0.30
    for g in book["groups"]:
        ax.add_patch(
            FancyBboxPatch(
                (leg_x0 + 0.18, ly - leg_sh / 2),
                leg_sw,
                leg_sh,
                boxstyle="round,pad=0,rounding_size=0.06",
                fc=tint(g["colour"], 0.38),
                ec=g["colour"],
                lw=1.3,
                zorder=3,
            )
        )
        ax.text(leg_x0 + 0.18 + leg_sw + leg_gap, ly, g["name"], fontsize=leg_fs, va="center", color=INK, zorder=3)
        ly -= leg_dy

    finish(fig, ax, nodes, labels, "concepts-book", margin=0.22, extra=[leg_rect])
    return stats


def main(argv: list[str]) -> None:
    parts, chapters, sections = outline_index()
    spec = yaml.safe_load(CONCEPTS.read_text())
    do_book = not argv or "book" in argv
    want = [int(a) for a in argv if a != "book"]
    if do_book:
        st = part_map(parts)
        print(
            f"concept map: book ({st['edge_crossings']} crossings, {st['edge_box']} box hits, "
            f"{st['label_other_edge']} label-edge hits, {st['label_box']} label-box hits, {st['label_label']} label-label hits)"
        )
    if not argv or want:
        for n, s in spec["chapters"].items():
            if not want or n in want:
                st = chapter_map(n, s, chapters, sections)
                print(f"concept map: chapter {n} ({st['edge_crossings']} crossings, {st['edge_box']} box hits)")


if __name__ == "__main__":
    main(sys.argv[1:])
