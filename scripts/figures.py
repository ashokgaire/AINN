"""Small SVG figure helpers for worked answers (question bank, past papers).

Every helper returns ONE line of HTML, '<figure class="qa-fig">…</figure>', which md_to_html passes
through unchanged when it stands on its own line in an answer. Figures are plain inline SVG: crisp at
any size, searchable text, no external files.

    diagram(nodes, edges, w, h, caption)   boxes and arrows: architectures, networks, state spaces, trees
    plot(w, h, x, y, series, points, lines, caption)   curves, scatter points and decision lines
    matrices(items, caption)               number grids side by side, e.g. image ∗ kernel = feature map
"""

from __future__ import annotations

import math
from html import escape

INK, MUTED, TEAL = "#17263a", "#5e6f80", "#206962"
FILLS = {  # kind -> (fill, stroke)
    "box": ("#ffffff", "#9fb4c3"),
    "agent": ("#e5f3f0", "#5fa79c"),
    "env": ("#fff4e0", "#e0b35c"),
    "mem": ("#e9f0fb", "#8aa7d6"),
    "out": ("#fdecef", "#e39aa8"),
    "goal": ("#eef0ff", "#9aa2e6"),
    "dark": ("#17263a", "#17263a"),
    "plain": ("none", "none"),
}
SERIES = ["#206962", "#c0612b", "#3a5fb0", "#9a3d8f", "#6b7d10", "#b8323e"]

def _head(x: float, y: float, fx: float, fy: float, color: str) -> str:
    """A filled arrowhead with its tip at (x, y), pointing away from (fx, fy). Drawn as a polygon (not an SVG
    marker): markers are found by id, which breaks when a copy of the figure sits in a closed <details>."""
    d = math.hypot(x - fx, y - fy) or 1
    ux, uy = (x - fx) / d, (y - fy) / d
    bx, by = x - ux * 9, y - uy * 9
    px, py = -uy * 4.5, ux * 4.5
    return f'<polygon points="{x:.1f},{y:.1f} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" fill="{color}"/>'


def _figure(svg: str, caption: str = "") -> str:
    cap = f"<figcaption>{caption}</figcaption>" if caption else ""
    return f'<figure class="qa-fig">{svg}{cap}</figure>'


def _text(x: float, y: float, label: str, size: float = 13, weight: int = 600, color: str = INK,
          anchor: str = "middle", halo: bool = False) -> str:
    lines = str(label).split("\n")
    lh = size * 1.25
    y0 = y - (len(lines) - 1) * lh / 2 + size * 0.35
    halo_attr = ' paint-order="stroke" stroke="#fff" stroke-width="4" stroke-linejoin="round"' if halo else ""
    spans = "".join(
        f'<tspan x="{x:.1f}" y="{y0 + i * lh:.1f}">{escape(line)}</tspan>' for i, line in enumerate(lines)
    )
    return (f'<text font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}"'
            f'{halo_attr}>{spans}</text>')


def _edge_point(n: dict, tx: float, ty: float) -> tuple[float, float]:
    """Where the line from the centre of node n towards (tx, ty) leaves its outline."""
    cx, cy = n["x"], n["y"]
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    if n["shape"] == "circle":
        r = n["w"] / 2 + 2
        d = math.hypot(dx, dy)
        return cx + dx / d * r, cy + dy / d * r
    hw, hh = n["w"] / 2 + 2, n["h"] / 2 + 2
    if n["shape"] == "diamond":
        t = 1 / (abs(dx) / hw + abs(dy) / hh)
    else:
        t = min(hw / abs(dx) if dx else math.inf, hh / abs(dy) if dy else math.inf)
    return cx + dx * t, cy + dy * t


def diagram(nodes: dict, edges: list, w: int = 640, h: int = 320, caption: str = "", title: str = "") -> str:
    """nodes: id -> (x, y, label) or (x, y, label, opts) with opts keys
         w, h (size), kind (see FILLS), fill/stroke (override colours), shape (box | round | circle | diamond | text),
         size (font), bold, color (text)
       edges: (a, b) or (a, b, label) or (a, b, label, opts) with opts keys
         dashed, bend (curve offset in px), both (arrow both ends), none (no arrow), color, lx/ly (label shift)
    """
    ns = {}
    for key, spec in nodes.items():
        x, y, label, *rest = spec
        o = rest[0] if rest else {}
        shape = o.get("shape", "round")
        lines = str(label).split("\n")
        fs = o.get("size", 13)
        auto_w = max(len(s) for s in lines) * fs * 0.6 + 24
        nw = o.get("w", 44 if shape == "circle" else max(70, auto_w))
        nh = o.get("h", nw if shape == "circle" else len(lines) * fs * 1.25 + 16)
        ns[key] = {"x": x, "y": y, "w": nw, "h": nh, "label": label, "shape": shape, "o": o}

    parts = []
    if title:
        parts.append(_text(w / 2, 16, title, 14, 800, INK))
    for e in edges:
        a, b, *rest = e
        label = rest[0] if rest else ""
        o = rest[1] if len(rest) > 1 else {}
        na, nb = ns[a], ns[b]
        bend = o.get("bend", 0)
        mx, my = (na["x"] + nb["x"]) / 2, (na["y"] + nb["y"]) / 2
        if bend:
            dx, dy = nb["x"] - na["x"], nb["y"] - na["y"]
            d = math.hypot(dx, dy) or 1
            cx, cy = mx - dy / d * bend, my + dx / d * bend
            x1, y1 = _edge_point(na, cx, cy)
            x2, y2 = _edge_point(nb, cx, cy)
            path = f"M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}"
            lx, ly = (x1 + 2 * cx + x2) / 4, (y1 + 2 * cy + y2) / 4
            from_end, from_start = (cx, cy), (cx, cy)
        else:
            x1, y1 = _edge_point(na, nb["x"], nb["y"])
            x2, y2 = _edge_point(nb, na["x"], na["y"])
            path = f"M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}"
            lx, ly = (x1 + x2) / 2, (y1 + y2) / 2
            from_end, from_start = (x1, y1), (x2, y2)
        color = o.get("color", "#4d6275")
        dash = ' stroke-dasharray="6 4"' if o.get("dashed") else ""
        parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="1.8"{dash}/>')
        if not o.get("none"):
            parts.append(_head(x2, y2, *from_end, color))
        if o.get("both"):
            parts.append(_head(x1, y1, *from_start, color))
        if label:
            tx, ty = lx + o.get("lx", 0), ly + o.get("ly", 0)
            lines = str(label).split("\n")
            bw = max(len(s) for s in lines) * 6.9 + 8
            bh = len(lines) * 14.4 + 4
            parts.append(f'<rect x="{tx - bw / 2:.1f}" y="{ty - bh / 2:.1f}" width="{bw:.1f}" height="{bh:.1f}" '
                         f'rx="3" fill="#fff" fill-opacity=".92"/>')
            parts.append(_text(tx, ty, label, 11.5, 650, "#3c5368"))
    for n in ns.values():
        o = n["o"]
        fill, stroke = FILLS[o.get("kind", "box")]
        fill, stroke = o.get("fill", fill), o.get("stroke", stroke)
        x, y, nw, nh = n["x"], n["y"], n["w"], n["h"]
        color = "#fff" if o.get("kind") == "dark" else INK
        if n["shape"] == "circle":
            parts.append(f'<circle cx="{x}" cy="{y}" r="{nw / 2:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        elif n["shape"] == "diamond":
            pts = f"{x},{y - nh / 2} {x + nw / 2},{y} {x},{y + nh / 2} {x - nw / 2},{y}"
            parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        elif n["shape"] != "text":
            r = 10 if n["shape"] == "round" else 3
            parts.append(f'<rect x="{x - nw / 2:.1f}" y="{y - nh / 2:.1f}" width="{nw:.1f}" height="{nh:.1f}" '
                         f'rx="{r}" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        parts.append(_text(x, y, n["label"], o.get("size", 13), 800 if o.get("bold") else 650,
                           o.get("color", color)))
    svg = (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{escape(caption or title)}" '
           f'font-family="Inter,system-ui,sans-serif">{"".join(parts)}</svg>')
    return _figure(svg, caption)


def plot(w: int = 560, h: int = 300, x: tuple = (0, 1), y: tuple = (0, 1), xlabel: str = "", ylabel: str = "",
         series: list | None = None, points: list | None = None, lines: list | None = None,
         notes: list | None = None, caption: str = "", xticks: list | None = None, yticks: list | None = None,
         legend: bool = True) -> str:
    """series: (label, [(x, y), …], opts{color, dashed});  points: (x, y, label, opts{color, shape: o|x|s, size})
       lines: (x1, y1, x2, y2, opts{color, dashed, label});  notes: (x, y, text, opts{color, anchor})"""
    L, R, T, B = 56, 18, 20, 46
    pw, ph = w - L - R, h - T - B
    sx = lambda v: L + (v - x[0]) / (x[1] - x[0]) * pw
    sy = lambda v: T + ph - (v - y[0]) / (y[1] - y[0]) * ph
    parts = [f'<rect x="{L}" y="{T}" width="{pw}" height="{ph}" fill="#fbfdfd" stroke="#d6e2e8"/>']
    for t in xticks or []:
        parts.append(f'<line x1="{sx(t):.1f}" y1="{T}" x2="{sx(t):.1f}" y2="{T + ph}" stroke="#edf2f5"/>')
        parts.append(_text(sx(t), T + ph + 15, f"{t:g}", 11, 500, MUTED))
    for t in yticks or []:
        parts.append(f'<line x1="{L}" y1="{sy(t):.1f}" x2="{L + pw}" y2="{sy(t):.1f}" stroke="#edf2f5"/>')
        parts.append(_text(L - 8, sy(t), f"{t:g}", 11, 500, MUTED, anchor="end"))
    if xlabel:
        parts.append(_text(L + pw / 2, h - 8, xlabel, 12, 650, "#3c5368"))
    if ylabel:
        parts.append(f'<g transform="translate(14 {T + ph / 2}) rotate(-90)">{_text(0, 0, ylabel, 12, 650, "#3c5368")}</g>')
    for i, (x1, y1, x2, y2, *o) in enumerate(lines or []):
        o = o[0] if o else {}
        dash = ' stroke-dasharray="6 4"' if o.get("dashed") else ""
        parts.append(f'<line x1="{sx(x1):.1f}" y1="{sy(y1):.1f}" x2="{sx(x2):.1f}" y2="{sy(y2):.1f}" '
                     f'stroke="{o.get("color", "#b8323e")}" stroke-width="2"{dash}/>')
        if o.get("label"):
            ax, ay = (sx(o["at"][0]), sy(o["at"][1])) if "at" in o else (sx(x2) - 4, sy(y2) - 8)
            parts.append(_text(ax, ay, o["label"], 11.5, 700, o.get("color", "#b8323e"),
                               anchor=o.get("anchor", "end"), halo=True))
    legend_items = []
    for i, (label, pts, *o) in enumerate(series or []):
        o = o[0] if o else {}
        color = o.get("color", SERIES[i % len(SERIES)])
        dash = ' stroke-dasharray="7 5"' if o.get("dashed") else ""
        pts = [(px, py) for px, py in pts if y[0] <= py <= y[1]]
        d = " ".join(f"{'M' if j == 0 else 'L'}{sx(px):.1f},{sy(py):.1f}" for j, (px, py) in enumerate(pts))
        parts.append(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.4"{dash}/>')
        if label:
            legend_items.append((label, color, bool(o.get("dashed"))))
    for px, py, label, *o in points or []:
        o = o[0] if o else {}
        color, size = o.get("color", TEAL), o.get("size", 6)
        cx, cy = sx(px), sy(py)
        if o.get("shape") == "x":
            parts.append(f'<path d="M{cx - size},{cy - size} L{cx + size},{cy + size} M{cx - size},{cy + size} '
                         f'L{cx + size},{cy - size}" stroke="{color}" stroke-width="2.6"/>')
        elif o.get("shape") == "s":
            parts.append(f'<rect x="{cx - size}" y="{cy - size}" width="{2 * size}" height="{2 * size}" fill="{color}"/>')
        else:
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size}" fill="{color}" stroke="#fff" stroke-width="1.5"/>')
        if label:
            parts.append(_text(cx + o.get("dx", 0), cy - size - 9 + o.get("dy", 0), label, 11.5, 700, INK, halo=True))
    for nx, ny, text, *o in notes or []:
        o = o[0] if o else {}
        parts.append(_text(sx(nx), sy(ny), text, 11.5, 700, o.get("color", "#3c5368"), anchor=o.get("anchor", "middle"),
                           halo=True))
    if legend and legend_items:
        lx = L + 10
        for label, color, dashed in legend_items:
            dash = ' stroke-dasharray="7 5"' if dashed else ""
            parts.append(f'<line x1="{lx}" y1="{T + 12}" x2="{lx + 22}" y2="{T + 12}" stroke="{color}" stroke-width="2.6"{dash}/>')
            parts.append(_text(lx + 27, T + 12, label, 11.5, 650, INK, anchor="start", halo=True))
            lx += 40 + len(label) * 6.6
    svg = (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{escape(caption)}" '
           f'font-family="Inter,system-ui,sans-serif">{"".join(parts)}</svg>')
    return _figure(svg, caption)


def matrices(items: list, caption: str = "", cell: int = 34) -> str:
    """items: ("title", [[…], …], {"hi": {(r, c), …}, "heat": True}) or a str operator such as "∗", "=", "→"."""
    x, parts, height = 10, [], 0
    for it in items:
        if isinstance(it, str):
            parts.append(("op", x, it))
            x += 34
            continue
        title, m, *o = it
        o = o[0] if o else {}
        rows, cols = len(m), len(m[0])
        span = max(cols * cell, len(title) * 7.4)
        parts.append(("m", x + (span - cols * cell) / 2, title, m, o))
        x += span + 16
        height = max(height, rows * cell)
    w, h = x, height + 46
    out = []
    flat = [v for it in items if not isinstance(it, str) for row in it[1] for v in row if isinstance(v, (int, float))]
    vmax = max([abs(v) for v in flat] or [1]) or 1
    for p in parts:
        if p[0] == "op":
            out.append(_text(p[1] + 12, 26 + height / 2, p[2], 22, 700, MUTED))
            continue
        _, x0, title, m, o = p
        out.append(_text(x0 + len(m[0]) * cell / 2, 12, title, 12, 750, "#3c5368"))
        y0 = 24 + (height - len(m) * cell) / 2
        for r, row in enumerate(m):
            for c, v in enumerate(row):
                hi = (r, c) in o.get("hi", set())
                fill = "#ffe8b3" if hi else "#ffffff"
                if o.get("heat") and isinstance(v, (int, float)):
                    a = 0.12 + 0.6 * abs(v) / vmax
                    fill = f"rgba(32,105,98,{a:.2f})"
                out.append(f'<rect x="{x0 + c * cell}" y="{y0 + r * cell:.1f}" width="{cell}" height="{cell}" '
                           f'fill="{fill}" stroke="#b9cad6"/>')
                out.append(_text(x0 + c * cell + cell / 2, y0 + r * cell + cell / 2, f"{v:g}" if isinstance(v, float) else v,
                                 12.5, 700, INK))
    svg = (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{escape(caption)}" style="max-width:{w * 1.25:.0f}px" '
           f'font-family="Inter,system-ui,sans-serif">{"".join(out)}</svg>')
    return _figure(svg, caption)


CSS = """
.qa-fig{margin:14px 0;padding:12px 12px 8px;background:#fff;border:1px solid #dce5e8;border-radius:12px;text-align:center}
.qa-fig svg{width:100%;height:auto;max-width:720px;display:block;margin:0 auto}
.qa-fig figcaption{font-size:.84rem;color:#5e6f80;margin-top:6px}
.md-body .table-wrap{overflow-x:auto;margin:10px 0}
.md-body .md-table{width:100%;border-collapse:collapse;font-size:.92rem;background:#fff}
.md-body .md-table th,.md-body .md-table td{border:1px solid #dce5e8;padding:7px 10px;text-align:left;vertical-align:top}
.md-body .md-table th{background:#eef4f7}
.md-body .md-code{background:#f0f4f8;border:1px solid #dce5e8;border-radius:9px;padding:10px 14px;overflow-x:auto;font-size:.86rem;text-align:left}
.md-body h3{font-size:1.06rem;margin:16px 0 6px}
"""
