"""Isometric SVG renderer.

The scene is described in 3-D "world" units (x to the lower-right, y to the
lower-left, z up) and projected to 2-D with a classic 30-degree isometric
projection. Boxes are drawn back-to-front (painter's algorithm) with three
shaded faces, which gives the stacked-cube look of the original Algo Lab.
"""
from __future__ import annotations

import html
import math
from dataclasses import dataclass, field

COS30 = math.cos(math.radians(30))
SIN30 = 0.5

# state colour -> base hex
PALETTE = {
    "default": "#6366f1",   # indigo
    "compare": "#f59e0b",   # amber
    "swap": "#ef4444",      # red
    "sorted": "#10b981",    # emerald
    "found": "#22c55e",     # green
    "active": "#ec4899",    # pink
    "visited": "#94a3b8",   # slate
    "pivot": "#8b5cf6",     # violet
    "dim": "#cbd5e1",       # light slate
    "new": "#06b6d4",       # cyan
    "floor": "#e2e8f0",
}


def _shade(hex_color: str, factor: float) -> str:
    """factor > 1 lightens, < 1 darkens."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if factor >= 1:
        r, g, b = (int(c + (255 - c) * (factor - 1)) for c in (r, g, b))
    else:
        r, g, b = (int(c * factor) for c in (r, g, b))
    return f"#{max(0, min(255, r)):02x}{max(0, min(255, g)):02x}{max(0, min(255, b)):02x}"


def color_of(state: str) -> str:
    return PALETTE.get(state, state if state.startswith("#") else PALETTE["default"])


@dataclass
class Box:
    x: float
    y: float
    z: float = 0.0
    w: float = 0.8
    d: float = 0.8
    h: float = 0.8
    state: str = "default"
    label: str = ""
    label_on: str = "top"     # "top" or "front"
    opacity: float = 1.0


@dataclass
class Text:
    x: float
    y: float
    z: float
    text: str
    size: int = 13
    color: str = "#334155"
    dy: float = 0.0           # extra screen offset in px
    weight: str = "600"
    pill: str | None = None   # background colour -> draws a pointer tag


@dataclass
class Arrow:
    p1: tuple[float, float, float]
    p2: tuple[float, float, float]
    color: str = "#475569"
    width: float = 2.0
    dashed: bool = False


@dataclass
class Scene:
    boxes: list[Box] = field(default_factory=list)
    texts: list[Text] = field(default_factory=list)
    arrows: list[Arrow] = field(default_factory=list)
    floor: tuple[float, float, float, float] | None = None  # x0, y0, x1, y1
    scale: float = 46.0


def project(x: float, y: float, z: float, s: float) -> tuple[float, float]:
    return (x - y) * COS30 * s, (x + y) * SIN30 * s - z * s


def render(scene: Scene, max_height: int = 430) -> str:
    s = scene.scale
    elems: list[tuple[float, str]] = []
    pts_all: list[tuple[float, float]] = []

    def P(x, y, z):
        p = project(x, y, z, s)
        pts_all.append(p)
        return p

    def poly(points, fill, stroke, opacity=1.0):
        d = " ".join(f"{px:.1f},{py:.1f}" for px, py in points)
        return (f'<polygon points="{d}" fill="{fill}" stroke="{stroke}" stroke-width="1" '
                f'stroke-linejoin="round" opacity="{opacity}"/>')

    if scene.floor:
        x0, y0, x1, y1 = scene.floor
        pts = [P(x0, y0, 0), P(x1, y0, 0), P(x1, y1, 0), P(x0, y1, 0)]
        elems.append((-1e9, poly(pts, "#f1f5f9", "#e2e8f0")))
        # grid lines
        for gx in range(int(math.ceil(x0)), int(x1) + 1):
            a, b = P(gx, y0, 0), P(gx, y1, 0)
            elems.append((-1e9 + 1, f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="#e2e8f0"/>'))

    for b in scene.boxes:
        base = color_of(b.state)
        top = [P(b.x, b.y, b.z + b.h), P(b.x + b.w, b.y, b.z + b.h), P(b.x + b.w, b.y + b.d, b.z + b.h), P(b.x, b.y + b.d, b.z + b.h)]
        right = [P(b.x + b.w, b.y, b.z), P(b.x + b.w, b.y + b.d, b.z), P(b.x + b.w, b.y + b.d, b.z + b.h), P(b.x + b.w, b.y, b.z + b.h)]
        left = [P(b.x, b.y + b.d, b.z), P(b.x + b.w, b.y + b.d, b.z), P(b.x + b.w, b.y + b.d, b.z + b.h), P(b.x, b.y + b.d, b.z + b.h)]
        stroke = _shade(base, 0.6)
        parts = [poly(left, _shade(base, 0.85), stroke, b.opacity), poly(right, _shade(base, 0.68), stroke, b.opacity),
                 poly(top, _shade(base, 1.25), stroke, b.opacity)]
        if b.label != "":
            if b.label_on == "top":
                cx, cy = project(b.x + b.w / 2, b.y + b.d / 2, b.z + b.h, s)
            else:  # centre of the left (front) face
                cx, cy = project(b.x + b.w / 2, b.y + b.d, b.z + b.h / 2, s)
            fs = max(11, int(s * 0.32))
            parts.append(f'<text x="{cx:.1f}" y="{cy + fs * 0.35:.1f}" text-anchor="middle" font-size="{fs}" '
                         f'font-weight="700" fill="#ffffff" style="paint-order:stroke" stroke="{stroke}" '
                         f'stroke-width="2.5">{html.escape(str(b.label))}</text>')
        depth = b.x + b.w / 2 + b.y + b.d / 2 + b.z * 0.01
        elems.append((depth, "".join(parts)))

    marker_ids = {}
    defs = []
    for a in scene.arrows:
        if a.color not in marker_ids:
            mid = f"ah{len(marker_ids)}"
            marker_ids[a.color] = mid
            defs.append(f'<marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
                        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{a.color}"/></marker>')
        p1, p2 = P(*a.p1), P(*a.p2)
        dash = ' stroke-dasharray="5,4"' if a.dashed else ""
        depth = max(a.p1[0] + a.p1[1], a.p2[0] + a.p2[1]) + 0.5
        elems.append((depth, f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" '
                             f'stroke="{a.color}" stroke-width="{a.width}"{dash} marker-end="url(#{marker_ids[a.color]})"/>'))

    for t in scene.texts:
        px_, py_ = P(t.x, t.y, t.z)
        py_ += t.dy
        pts_all.append((px_ - 40, py_ - 18))
        pts_all.append((px_ + 40, py_ + 10))
        txt = html.escape(t.text)
        if t.pill:
            wpx = 9 + 7.6 * len(t.text)
            body = (f'<rect x="{px_ - wpx / 2:.1f}" y="{py_ - 14:.1f}" width="{wpx:.1f}" height="20" rx="10" fill="{t.pill}"/>'
                    f'<text x="{px_:.1f}" y="{py_ + 0.5:.1f}" text-anchor="middle" font-size="{t.size}" font-weight="700" '
                    f'fill="#ffffff">{txt}</text>'
                    f'<path d="M{px_ - 5:.1f},{py_ + 6:.1f} L{px_ + 5:.1f},{py_ + 6:.1f} L{px_:.1f},{py_ + 12:.1f} z" fill="{t.pill}"/>')
        else:
            body = (f'<text x="{px_:.1f}" y="{py_:.1f}" text-anchor="middle" font-size="{t.size}" '
                    f'font-weight="{t.weight}" fill="{t.color}">{txt}</text>')
        elems.append((1e9, body))

    if not pts_all:
        return "<svg/>"
    xs = [p[0] for p in pts_all]
    ys = [p[1] for p in pts_all]
    pad = 30
    minx, maxx, miny, maxy = min(xs) - pad, max(xs) + pad, min(ys) - pad, max(ys) + pad
    w, h = maxx - minx, maxy - miny
    elems.sort(key=lambda e: e[0])
    body = "".join(e[1] for e in elems)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{minx:.1f} {miny:.1f} {w:.1f} {h:.1f}" '
            f'style="width:100%;max-height:{max_height}px;font-family:Inter,Segoe UI,Arial,sans-serif">'
            f'<defs>{"".join(defs)}</defs>{body}</svg>')


# ------------------------------------------------------------------ helpers
def array_scene(values, states=None, pointers=None, heights=True, labels=None, gap=1.05,
                show_index=True, max_h=3.0, scale=None, lift=None) -> Scene:
    """A row of cubes. `pointers` maps index -> list of pointer names (drawn as tags)."""
    states = states or {}
    pointers = pointers or {}
    lift = lift or {}
    sc = Scene(scale=scale or (46 if len(values) <= 10 else max(26, 46 - 2 * (len(values) - 10))))
    vmax = max([abs(v) for v in values if isinstance(v, (int, float))] or [1]) or 1
    for i, v in enumerate(values):
        if v is None:
            sc.boxes.append(Box(i * gap, 0, 0, 0.8, 0.8, 0.06, "dim", ""))
            continue
        h = 0.5 + (max_h - 0.5) * (abs(v) / vmax) if heights and isinstance(v, (int, float)) else 0.8
        lab = labels[i] if labels else v
        sc.boxes.append(Box(i * gap, 0, lift.get(i, 0), 0.8, 0.8, h, states.get(i, "default"), str(lab)))
        if show_index:
            sc.texts.append(Text(i * gap + 0.4, 0.8, 0, str(i), size=11, color="#94a3b8", dy=20, weight="500"))
    for i, names in pointers.items():
        if i is None or i < 0 or i >= len(values):
            continue
        v = values[i]
        h = 0.5 + (max_h - 0.5) * (abs(v) / vmax) if heights and isinstance(v, (int, float)) else 0.8
        for k, (name, col) in enumerate(names):
            sc.texts.append(Text(i * gap + 0.4, 0.4, h + lift.get(i, 0), name, pill=col, dy=-34 - 24 * k))
    sc.floor = (-0.3, -0.3, len(values) * gap + 0.05, 1.1)
    return sc
