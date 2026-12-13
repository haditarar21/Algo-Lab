"""2.5-D node/edge renderer for trees and graphs (nodes drawn as raised discs)."""
from __future__ import annotations

import html
import math

from .iso import _shade, color_of


def render(nodes: dict, edges: list, directed: bool = False, node_labels: dict | None = None,
           width: int = 760, height: int = 400, edge_labels: bool = True, r: int = 22) -> str:
    """nodes: id -> (x, y, label, state) with x, y in 0..1.
    edges: (a, b, state, label) tuples. node_labels: id -> small text under the node."""
    node_labels = node_labels or {}
    pad = 40
    pos = {k: (pad + v[0] * (width - 2 * pad), pad + v[1] * (height - 2 * pad)) for k, v in nodes.items()}
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height + 20}" '
           f'style="width:100%;max-height:{height + 20}px;font-family:Inter,Segoe UI,Arial,sans-serif">',
           '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#64748b"/></marker>'
           '<marker id="arrH" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           'orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#f59e0b"/></marker></defs>']
    for e in edges:
        a, b = e[0], e[1]
        state = e[2] if len(e) > 2 else "default"
        label = e[3] if len(e) > 3 else ""
        if a not in pos or b not in pos:
            continue
        (x1, y1), (x2, y2) = pos[a], pos[b]
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1
        ux, uy = dx / dist, dy / dist
        sx, sy, ex, ey = x1 + ux * r, y1 + uy * r, x2 - ux * (r + 3), y2 - uy * (r + 3)
        col = {"default": "#cbd5e1", "active": "#f59e0b", "tree": "#6366f1", "path": "#10b981",
               "dim": "#e2e8f0", "relax": "#f59e0b"}.get(state, state)
        wdt = 4 if state in ("active", "tree", "path", "relax") else 2.5
        mk = ' marker-end="url(#arrH)"' if directed and state in ("active", "relax") else (' marker-end="url(#arr)"' if directed else "")
        out.append(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{col}" '
                   f'stroke-width="{wdt}" stroke-linecap="round"{mk}/>')
        if label != "" and edge_labels:
            mx, my = (x1 + x2) / 2 - uy * 12, (y1 + y2) / 2 + ux * 12
            out.append(f'<rect x="{mx - 12:.1f}" y="{my - 10:.1f}" width="24" height="18" rx="5" fill="white" '
                       f'stroke="#e2e8f0"/><text x="{mx:.1f}" y="{my + 4:.1f}" text-anchor="middle" font-size="12" '
                       f'font-weight="600" fill="#475569">{html.escape(str(label))}</text>')
    for k, (x, y) in pos.items():
        _, _, label, state = nodes[k]
        base = color_of(state)
        out.append(f'<ellipse cx="{x:.1f}" cy="{y + 7:.1f}" rx="{r:.1f}" ry="{r * 0.55:.1f}" fill="{_shade(base, 0.6)}"/>')
        out.append(f'<rect x="{x - r:.1f}" y="{y:.1f}" width="{2 * r}" height="7" fill="{_shade(base, 0.6)}"/>')
        out.append(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r:.1f}" ry="{r * 0.55:.1f}" fill="{_shade(base, 1.2)}" '
                   f'stroke="{_shade(base, 0.55)}" stroke-width="1.2"/>')
        out.append(f'<text x="{x:.1f}" y="{y + 5:.1f}" text-anchor="middle" font-size="14" font-weight="700" '
                   f'fill="#ffffff" style="paint-order:stroke" stroke="{_shade(base, 0.5)}" stroke-width="2.5">'
                   f'{html.escape(str(label))}</text>')
        if k in node_labels and node_labels[k] != "":
            out.append(f'<text x="{x:.1f}" y="{y + r + 14:.1f}" text-anchor="middle" font-size="12" '
                       f'font-weight="600" fill="#475569">{html.escape(str(node_labels[k]))}</text>')
    out.append("</svg>")
    return "".join(out)
