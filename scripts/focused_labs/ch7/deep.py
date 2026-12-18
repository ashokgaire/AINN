# ------------------------------------------------------------------ shared by the deep learning labs: grids, small charts, a loader
import numpy as np


def _cells(m, low=None, high=None, mark=(), wrong=(), fmt="{:.0f}", size=30, colour=(31, 99, 173)):
    """A matrix as coloured squares with numbers. mark: cells with a yellow frame; wrong: cells in red. Compact markup."""
    m = np.asarray(m, float)
    low = float(np.nanmin(m)) if low is None else low
    high = float(np.nanmax(m)) if high is None else high
    span = (high - low) or 1.0
    out = [f"<span class='c3g s{size}'>"]
    for r in range(m.shape[0]):
        if r:
            out.append("<b></b>")
        for c in range(m.shape[1]):
            v = m[r, c]
            cls = ("w" if (r, c) in wrong else "") + (" m" if (r, c) in mark else "")
            if np.isnan(v):
                out.append(f"<i class='{cls}' style='background:#f4f6f8'></i>" if cls else "<i style='background:#f4f6f8'></i>")
                continue
            t = min(1.0, max(0.0, (v - low) / span))
            a = 0.08 + 0.85 * t
            bg = "#%02x%02x%02x" % tuple(round(255 + (k - 255) * a) for k in colour)
            if t > 0.55:
                cls = (cls + " d").strip()
            attr = f" class='{cls.strip()}'" if cls.strip() else ""
            out.append(f"<i{attr} style='background:{bg}'>{fmt.format(v)}</i>")
    out.append("</span>")
    return "".join(out)


def _svg_lines(series, width=560, height=220, low=None, high=None, xlabel=""):
    """A small line chart for a frame: series = [(name, values, colour), ...]."""
    vals = [v for _, vs, _ in series for v in vs if v is not None]
    low = min(vals) if low is None else low
    high = max(vals) if high is None else high
    high = high if high > low else low + 1
    n = max(len(vs) for _, vs, _ in series)
    X = lambda i: 40 + (width - 50) * i / max(1, n - 1)
    Y = lambda v: 15 + (height - 40) * (1 - (v - low) / (high - low))
    out = [f"<svg width='{width}' height='{height}' style='font:11px system-ui'>"]
    for k in range(5):
        v = low + (high - low) * k / 4
        out.append(f"<line x1='40' x2='{width - 10}' y1='{Y(v):.1f}' y2='{Y(v):.1f}' stroke='#dfe6ec'/><text x='35' y='{Y(v) + 4:.1f}' text-anchor='end' fill='#5b6b7b'>{v:.2g}</text>")
    for j, (name, vs, colour) in enumerate(series):
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vs) if v is not None)
        out.append(f"<polyline points='{pts}' fill='none' stroke='{colour}' stroke-width='2'/>"
                   f"<text x='{45 + 150 * j}' y='11' fill='{colour}'>— {name}</text>")
    out.append(f"<text x='{width / 2}' y='{height - 4}' text-anchor='middle' fill='#5b6b7b'>{xlabel}</text></svg>")
    return "".join(out)


class _Loader:
    """Batches (inputs, labels) as torch tensors. Calls on_epoch() each time a new pass over the data begins."""

    def __init__(self, X, y, batch=64, shuffle=True, seed=0, on_epoch=None):
        self.X, self.y, self.batch, self.shuffle, self.on_epoch = X, y, batch, shuffle, on_epoch
        self.gen = np.random.default_rng(seed)

    def __iter__(self):
        if self.on_epoch:
            self.on_epoch()
        order = self.gen.permutation(len(self.X)) if self.shuffle else np.arange(len(self.X))
        for s in range(0, len(order), self.batch):
            i = order[s:s + self.batch]
            yield self.X[i], self.y[i]

    def __len__(self):
        return (len(self.X) + self.batch - 1) // self.batch
