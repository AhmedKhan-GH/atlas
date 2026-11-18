"""Concept maps: one for the whole book and one that opens each chapter, after Deisenroth, Faisal and Ong.

Reads outlines/arithmetic-to-tensors-concepts.yml (schema at its top) and the outline, and writes to figures/out:
  concepts-book         part map: parts as boxes, foundations above applications
  concepts-book-chapters  chapter-dependency map: all chapters grouped by part
  concepts-ch<N>        the map that opens chapter N

Graphviz is not available here, so the layered layout is done below and drawn with matplotlib. Backgrounds are
transparent and nodes carry their own light fill, so the maps read on the light and the dark page.

    python figures/concept-maps.py            # every map
    python figures/concept-maps.py 40 43      # only these chapter maps (and no book maps)
    ATLAS_CONCEPTS_PNG=dir python ...         # also write PNG previews
"""
from __future__ import annotations

import os
import sys
import textwrap
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/atlas-mpl")
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import yaml
from matplotlib import font_manager
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from atlas.figures import save

ROOT = Path(__file__).resolve().parent.parent
OUTLINE = ROOT / "outlines" / "arithmetic-to-tensors-proposed.yml"
CONCEPTS = ROOT / "outlines" / "arithmetic-to-tensors-concepts.yml"

PAPER, INK, GREY, BRONZE, TURQ, CINNABAR = "#f8f5ee", "#211d17", "#6f6a62", "#b8874f", "#469ea8", "#c0675c"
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


# ---------------------------------------------------------------- layered layout

class Node:
    def __init__(self, key, label, sub="", kind="concept", colour=None):
        self.key, self.label, self.sub, self.kind, self.colour = key, label, sub, kind, colour
        self.x = self.y = self.w = self.h = 0.0
        self.layer = 0


def measure(fig, node: Node, size: float, subsize: float) -> None:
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
    node.w, node.h = w + 0.28, h + 0.2


def layer_nodes(nodes: dict, edges: list) -> None:
    """Longest-path layering; edges that would close a cycle are ignored."""
    order, state = [], {}

    def visit(k):
        state[k] = 1
        for a, b in edges:
            if a == k and state.get(b) is None:
                visit(b)
        state[k] = 2
        order.append(k)

    for k in nodes:
        if k not in state:
            visit(k)
    topo = order[::-1]
    pos = {k: i for i, k in enumerate(topo)}
    fwd = [(a, b) for a, b in edges if pos[a] < pos[b]]
    for k in topo:
        nodes[k].layer = 0
    for k in topo:
        for a, b in fwd:
            if b == k:
                nodes[k].layer = max(nodes[k].layer, nodes[a].layer + 1)


def place(nodes: dict, edges: list, gapx=0.35, gapy=1.6) -> tuple[float, float, dict]:
    """Order nodes within layers by barycentre sweeps, then set x so that connected nodes line up.

    An edge that spans several layers gets an invisible dummy node in each layer it crosses, so that it is routed
    around the boxes instead of through them. Returns (width, height, chains) where chains[i] lists the node keys that
    edge i passes through, from its start to its end.
    """
    chains, segs = {}, []
    for i, (a, b) in enumerate(edges):
        lo, hi = (a, b) if nodes[a].layer < nodes[b].layer else (b, a)
        if nodes[a].layer == nodes[b].layer:
            chains[i] = [a, b]
            continue
        keys = [lo]
        for layer in range(nodes[lo].layer + 1, nodes[hi].layer):
            d = Node(("d", i, layer), "", kind="dummy")
            d.w, d.h, d.layer = 0.3, 0.05, layer
            nodes[d.key] = d
            keys.append(d.key)
        keys.append(hi)
        segs += list(zip(keys, keys[1:]))
        chains[i] = keys if lo == a else keys[::-1]
    layers: dict[int, list[Node]] = {}
    for n in nodes.values():
        layers.setdefault(n.layer, []).append(n)
    top = sorted(layers)
    nb = {k: [] for k in nodes}
    for a, b in segs:
        nb[a].append(b)
        nb[b].append(a)
    rank = {n.key: i for L in layers.values() for i, n in enumerate(L)}
    for sweep in range(10):
        for li in (top if sweep % 2 == 0 else top[::-1]):
            def bary(n):
                ps = [rank[m] for m in nb[n.key]] or [rank[n.key]]
                return sum(ps) / len(ps)
            layers[li].sort(key=bary)
            for i, n in enumerate(layers[li]):
                rank[n.key] = i
    for li in top:
        x = 0.0
        for n in layers[li]:
            n.x = x + n.w / 2
            x += n.w + gapx
    for it in range(40):
        for li in (top if it % 2 == 0 else top[::-1]):
            L = layers[li]
            want = []
            for n in L:
                ps = [nodes[m].x for m in nb[n.key]]
                want.append(sum(ps) / len(ps) if ps else n.x)
            for i in range(len(L)):
                n = L[i]
                n.x = want[i]
                if i and n.x - n.w / 2 < L[i - 1].x + L[i - 1].w / 2 + gapx:
                    n.x = L[i - 1].x + L[i - 1].w / 2 + gapx + n.w / 2
            shift = sum(want[i] - L[i].x for i in range(len(L))) / len(L)
            for n in L:
                n.x += shift
    minx = min(n.x - n.w / 2 for n in nodes.values())
    maxx = max(n.x + n.w / 2 for n in nodes.values())
    for n in nodes.values():
        n.x -= minx
        n.y = -n.layer * gapy
    return maxx - minx, top[-1] * gapy, chains


# ---------------------------------------------------------------- drawing

def rect(n: Node, pad=0.0):
    return (n.x - n.w / 2 - pad, n.y - n.h / 2 - pad, n.x + n.w / 2 + pad, n.y + n.h / 2 + pad)


def hit(seg_pts, r) -> bool:
    return any(r[0] <= x <= r[2] and r[1] <= y <= r[3] for x, y in seg_pts)


def curve(p, q, rad, t):
    mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    cx, cy = mx + rad * (q[1] - p[1]), my - rad * (q[0] - p[0])
    u = 1 - t
    return u * u * p[0] + 2 * u * t * cx + t * t * q[0], u * u * p[1] + 2 * u * t * cy + t * t * q[1]


def draw_node(ax, n: Node, size: float, subsize: float, z=3):
    colour = n.colour
    if n.kind == "concept":
        face, edge, txt = PAPER, colour or INK, INK
        lw = 1.1
    else:
        face, edge, txt = tint(colour, 0.38), colour, INK
        lw = 1.4
    n.patch = FancyBboxPatch((n.x - n.w / 2, n.y - n.h / 2), n.w, n.h, boxstyle="round,pad=0,rounding_size=0.07",
                             fc=face, ec=edge, lw=lw, zorder=z)
    ax.add_patch(n.patch)
    dy = subsize / 72 * 0.55 if n.sub else 0
    ax.text(n.x, n.y + dy, n.label, ha="center", va="center", fontsize=size, color=txt, zorder=z + 1, linespacing=1.05)
    if n.sub:
        ax.text(n.x, n.y - n.h / 2 + subsize / 72 * 0.95, n.sub, ha="center", va="center", fontsize=subsize,
                color=GREY, zorder=z + 1, style="italic")


def draw_edges(fig, ax, nodes: dict, edges: list, labelsize: float, colours: dict | None = None) -> None:
    """Draw labelled arrows, bending an edge or sliding its label when it would cross a box or another label."""
    placed = []  # label rectangles
    r = fig.canvas.get_renderer()
    for a, b, text in edges:
        na, nb_ = nodes[a], nodes[b]
        p, q = (na.x, na.y), (nb_.x, nb_.y)
        others = [rect(n, 0.04) for n in nodes.values() if n is not na and n is not nb_]
        best = None
        for rad in (0, 0.1, -0.1, 0.2, -0.2, 0.3, -0.3, 0.45, -0.45, 0.6, -0.6):
            pts = [curve(p, q, rad, i / 24) for i in range(1, 24)]
            crossing = sum(hit(pts, o) for o in others)
            cost = crossing * 10 + abs(rad) * 3
            if best is None or cost < best[0]:
                best = (cost, rad)
        rad = best[1]
        tt = fig.text(0, 0, text, fontsize=labelsize, style="italic")
        lw, lh = tt.get_window_extent(r).width / fig.dpi + 0.1, tt.get_window_extent(r).height / fig.dpi + 0.04
        tt.remove()
        choice = None
        for t in (0.5, 0.42, 0.58, 0.34, 0.66, 0.28, 0.72):
            x, y = curve(p, q, rad, t)
            box = (x - lw / 2, y - lh / 2, x + lw / 2, y + lh / 2)
            cost = sum(1 for o in others + [rect(na, 0.02), rect(nb_, 0.02)] if not (box[2] < o[0] or box[0] > o[2] or box[3] < o[1] or box[1] > o[3])) * 5
            cost += sum(1 for o in placed if not (box[2] < o[0] or box[0] > o[2] or box[3] < o[1] or box[1] > o[3])) * 8
            cost += abs(t - 0.5)
            if choice is None or cost < choice[0]:
                choice = (cost, box, x, y)
        _, box, x, y = choice
        placed.append(box)
        colour = (colours or {}).get(a, EDGE)
        ax.add_patch(FancyArrowPatch(p, q, connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>", mutation_scale=11,
                                     lw=1.1, color=colour, patchA=na.patch, patchB=nb_.patch, shrinkA=1, shrinkB=2,
                                     zorder=1))
        ax.text(x, y, text, ha="center", va="center", fontsize=labelsize, style="italic", color=GREY, zorder=5,
                bbox=dict(boxstyle="round,pad=0.12", fc=PAPER, ec="none", alpha=0.94))


def spline(pts, n=14):
    """Catmull-Rom curve through the points."""
    if len(pts) == 2:
        return [(pts[0][0] + (pts[1][0] - pts[0][0]) * k / 24, pts[0][1] + (pts[1][1] - pts[0][1]) * k / 24)
                for k in range(25)]
    P = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (p2[j] - p0[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (3 * p1[j] - p0[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
    out.append(pts[-1])
    return out


def inside(pt, r) -> bool:
    return r[0] <= pt[0] <= r[2] and r[1] <= pt[1] <= r[3]


def overlaps(a, b) -> bool:
    return not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])


def draw_routed(fig, ax, nodes: dict, edges: list, chains: dict, labelsize: float, colours: dict | None = None) -> None:
    """Draw each edge along its chain of waypoints, with its label slid along the edge to a free spot."""
    from matplotlib.path import Path as MPath

    real = [n for n in nodes.values() if n.kind != "dummy"]
    placed = []
    r = fig.canvas.get_renderer()
    paths = []
    for i, (a, b, text) in enumerate(edges):
        pts = spline([(nodes[k].x, nodes[k].y) for k in chains[i]])
        ra, rb = rect(nodes[a], 0.03), rect(nodes[b], 0.03)
        paths.append([p for p in pts if not inside(p, ra) and not inside(p, rb)] or pts)
    for i, (a, b, text) in enumerate(edges):
        na, nb_ = nodes[a], nodes[b]
        pts = paths[i]
        length = [0.0]
        for p, q in zip(pts, pts[1:]):
            length.append(length[-1] + ((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2) ** 0.5)
        tt = fig.text(0, 0, text, fontsize=labelsize, style="italic")
        bb = tt.get_window_extent(r)
        lw, lh = bb.width / fig.dpi + 0.12, bb.height / fig.dpi + 0.06
        tt.remove()
        best = None
        for f in (0.5, 0.45, 0.55, 0.4, 0.6, 0.35, 0.65, 0.3, 0.7, 0.25, 0.75, 0.2, 0.8):
            target = f * length[-1]
            k = min(range(len(pts)), key=lambda j: abs(length[j] - target))
            x, y = pts[k]
            box = (x - lw / 2, y - lh / 2, x + lw / 2, y + lh / 2)
            cost = 6 * sum(overlaps(box, rect(n, 0.02)) for n in real) + 8 * sum(overlaps(box, o) for o in placed)
            cost += 3 * sum(any(inside(p, box) for p in paths[j]) for j in range(len(paths)) if j != i)
            cost += abs(f - 0.5) * 2
            if best is None or cost < best[0]:
                best = (cost, box, x, y)
        _, box, x, y = best
        placed.append(box)
        colour = (colours or {}).get(a, EDGE)
        ax.add_patch(FancyArrowPatch(path=MPath(pts), arrowstyle="-|>", mutation_scale=11, lw=1.1, color=colour,
                                     shrinkA=0, shrinkB=1, zorder=1))
        ax.text(x, y, text, ha="center", va="center", fontsize=labelsize, style="italic", color=GREY, zorder=5,
                bbox=dict(boxstyle="round,pad=0.12", fc=PAPER, ec="none", alpha=0.94))


def canvas(w, h):
    fig = plt.figure(figsize=(max(w, 1), max(h, 1)), dpi=100)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.axis("off")
    return fig, ax


def finish(fig, ax, nodes, name, margin=0.35, extra=()):
    xs = [v for n in nodes.values() for v in (n.x - n.w / 2, n.x + n.w / 2)] + [e[0] for e in extra] + [e[2] for e in extra]
    ys = [v for n in nodes.values() for v in (n.y - n.h / 2, n.y + n.h / 2)] + [e[1] for e in extra] + [e[3] for e in extra]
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


# ---------------------------------------------------------------- outline lookups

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


# ---------------------------------------------------------------- chapter map

def chapter_map(n: int, spec: dict, chapters: dict, sections: dict) -> None:
    ch, part = chapters[n]
    SIZE, SUB, LAB = 12, 8.5, 9.5
    colours = group_colours()
    fig, ax = canvas(10, 10)
    nodes, internal = {}, []
    for c in spec["nodes"]:
        sec = sections[c["section"]]  # KeyError here means the section id is not in the outline
        assert sec["number"].split(".")[0] == str(n), f"{c['id']}: section {sec['number']} is not in chapter {n}"
        nodes[c["id"]] = Node(c["id"], c["label"], "§" + sec["number"])
    for a, b, _ in spec["edges"]:
        assert a in nodes and b in nodes, f"chapter {n}: bad edge {a}->{b}"
        internal.append((a, b))
    layer_nodes(nodes, internal)
    has_in = any(l["direction"] == "in" for l in spec.get("links", []))
    last = max(nd.layer for nd in nodes.values()) + has_in
    for nd in nodes.values():
        nd.layer += has_in
        measure(fig, nd, SIZE, SUB)
    edges = list(spec["edges"])
    for link in spec.get("links", []):
        assert link["node"] in nodes, f"chapter {n}: bad link {link['node']}"
        other, other_part = chapters[link["chapter"]]
        key = f"ch{link['chapter']}-{link['direction']}"
        if key not in nodes:
            nd = Node(key, textwrap.fill(f"Chapter {link['chapter']}  {other['title']}", 20), kind="chapter",
                      colour=colours[other_part])
            nd.layer = 0 if link["direction"] == "in" else last + 1
            measure(fig, nd, SIZE - 1, SUB)
            nodes[key] = nd
        edges.append((key, link["node"], link["label"]) if link["direction"] == "in"
                     else (link["node"], key, link["label"]))
    W, H, chains = place(nodes, [(a, b) for a, b, _ in edges], gapy=1.8)
    for nd in nodes.values():
        if nd.kind != "dummy":
            draw_node(ax, nd, SIZE - (1 if nd.kind == "chapter" else 0), SUB)
    draw_routed(fig, ax, nodes, edges, chains, LAB, {k: nd.colour for k, nd in nodes.items() if nd.kind == "chapter"})
    x0 = min(nd.x - nd.w / 2 for nd in nodes.values() if nd.kind != "dummy")
    title = f"Chapter {n}  {ch['title']}"
    ax.text(x0, 0.95, title, fontsize=16, color=INK, ha="left", va="center", weight="bold")
    finish(fig, ax, {k: v for k, v in nodes.items() if v.kind != "dummy"}, f"concepts-ch{n}",
           extra=[(x0, 0.6, x0 + 0.13 * len(title), 1.3)])


def group_colours() -> dict:
    book = yaml.safe_load(CONCEPTS.read_text())["book"]
    return {p: g["colour"] for g in book["groups"] for p in g["parts"]}


# ---------------------------------------------------------------- book maps

def part_map(parts: dict, chapters: dict) -> None:
    book = yaml.safe_load(CONCEPTS.read_text())["book"]
    colours = group_colours()
    fig, ax = canvas(10, 10)
    nodes = {}
    for k, p in parts.items():
        nums = [int(c["number"]) for c in p["chapters"]]
        nodes[k] = Node(k, f"{k}  {textwrap.fill(p['title'], 20)}", f"chapters {nums[0]}–{nums[-1]}", "chapter",
                        colours[k])
        measure(fig, nodes[k], 12.5, 9)
    cw = max(nd.w for nd in nodes.values())
    GX, GY = 1.7, 1.75
    width = max(len(r) for r in book["rows"]) * (cw + GX) - GX
    for y, row in enumerate(book["rows"]):
        x = (width - (len(row) * (cw + GX) - GX)) / 2
        for k in row:
            nodes[k].x, nodes[k].y = x + cw / 2, -y * GY
            nodes[k].w = cw
            x += cw + GX
    for nd in nodes.values():
        draw_node(ax, nd, 12.5, 9)
    edges = [tuple(e) for e in book["part_edges"]]
    draw_edges(fig, ax, nodes, edges, 9.5, colours)
    x0 = min(nd.x - nd.w / 2 for nd in nodes.values())
    x = x0
    for g in book["groups"]:
        ax.add_patch(FancyBboxPatch((x, 0.98 - 0.12), 0.32, 0.24, boxstyle="round,pad=0,rounding_size=0.05",
                                    fc=tint(g["colour"], 0.38), ec=g["colour"], lw=1.2))
        ax.text(x + 0.42, 0.98, g["name"], fontsize=11, va="center", color=INK)
        x += 0.42 + 0.085 * len(g["name"]) + 0.5
    ax.text(x0, 1.6, "Algebra from Arithmetic to Tensors", fontsize=17, weight="bold", color=INK, va="center")
    finish(fig, ax, nodes, "concepts-book", extra=[(x0, 0.7, x, 1.95)])


def chapter_dependency_map(parts: dict, chapters: dict) -> None:
    book = yaml.safe_load(CONCEPTS.read_text())["book"]
    colours = group_colours()
    COLS, CW, CH, GAPX, GAPY, HEAD = 6, 2.35, 0.34, 0.55, 0.45, 0.5
    fig, ax = canvas(10, 10)
    nodes, boxes, cursor = {}, [], {}
    keys = list(parts)
    rows = [keys[i : i + COLS] for i in range(0, len(keys), COLS)]
    y = 0.0
    for row in rows:
        height = max(len(parts[k]["chapters"]) for k in row) * CH + HEAD
        for c, k in enumerate(row):
            x = c * (CW + GAPX)
            p = parts[k]
            boxes.append((x - 0.1, y - HEAD - len(p["chapters"]) * CH - 0.05, x + CW + 0.1, y + 0.15, k))
            ax.add_patch(FancyBboxPatch((x - 0.1, y - HEAD - len(p["chapters"]) * CH - 0.05), CW + 0.2,
                                        HEAD + len(p["chapters"]) * CH + 0.2,
                                        boxstyle="round,pad=0,rounding_size=0.1", fc=tint(colours[k], 0.14),
                                        ec=colours[k], lw=1.2, zorder=0))
            ax.text(x, y - 0.1, f"{k}  {p['title']}", fontsize=10.5, weight="bold", color=INK, va="center", zorder=4)
            for i, ch in enumerate(p["chapters"]):
                num = int(ch["number"])
                title = ch["title"] if len(ch["title"]) <= 34 else ch["title"][:32].rstrip() + "…"
                nd = Node(num, f"{num}  {title}", kind="chapter", colour=colours[k])
                nd.w, nd.h = CW, CH - 0.06
                nd.x, nd.y = x + CW / 2, y - HEAD - i * CH - CH / 2 + 0.03
                nodes[num] = nd
        y -= height + GAPY
    for nd in nodes.values():
        nd.patch = FancyBboxPatch((nd.x - nd.w / 2, nd.y - nd.h / 2), nd.w, nd.h,
                                  boxstyle="round,pad=0,rounding_size=0.05", fc=PAPER, ec=nd.colour, lw=1.0, zorder=3)
        ax.add_patch(nd.patch)
        ax.text(nd.x - nd.w / 2 + 0.07, nd.y, nd.label, fontsize=8.6, va="center", ha="left", color=INK, zorder=4)
    for p in parts.values():  # order inside a part
        nums = [int(c["number"]) for c in p["chapters"]]
        for a, b in zip(nums, nums[1:]):
            ax.plot([nodes[a].x + 0.0] * 2, [nodes[a].y - nodes[a].h / 2, nodes[b].y + nodes[b].h / 2], color=EDGE,
                    lw=0.8, zorder=2)
    for a, b in book["chapter_edges"]:
        na, nb_ = nodes[a], nodes[b]
        same_col = abs(na.x - nb_.x) < 0.1
        rad = 0.0 if not same_col else -0.25
        # leave and enter at box sides facing the other box
        pa = (na.x + (na.w / 2 if nb_.x > na.x else -na.w / 2 if nb_.x < na.x else na.w / 2), na.y)
        pb = (nb_.x + (-nb_.w / 2 if nb_.x > na.x else nb_.w / 2 if nb_.x < na.x else nb_.w / 2), nb_.y)
        ax.add_patch(FancyArrowPatch(pa, pb, connectionstyle=f"arc3,rad={rad if same_col else 0.08}",
                                     arrowstyle="-|>", mutation_scale=8, lw=0.9, color=colours[parts_of(a, chapters)],
                                     alpha=0.75, zorder=1, shrinkA=0, shrinkB=0))
    ax.text(-0.1, 0.75, "Algebra from Arithmetic to Tensors: chapter dependencies", fontsize=16, weight="bold",
            color=INK, va="center")
    finish(fig, ax, nodes, "concepts-book-chapters", extra=[(-0.1, 1.0, 0, 0), (rows and 0, 0, COLS * (CW + GAPX), 0)])


def parts_of(num, chapters):
    return chapters[num][1]


def main(argv: list[str]) -> None:
    parts, chapters, sections = outline_index()
    spec = yaml.safe_load(CONCEPTS.read_text())
    want = [int(a) for a in argv]
    if not want:
        part_map(parts, chapters)
        chapter_dependency_map(parts, chapters)
    for n, s in spec["chapters"].items():
        if not want or n in want:
            print(f"concept map: chapter {n}")
            chapter_map(n, s, chapters, sections)


if __name__ == "__main__":
    main(sys.argv[1:])
