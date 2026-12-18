# ------------------------------------------------------------------ the simulation of this lab
import json
import math
import sys

_SETTINGS = {}     # maps, experiments and questions of the simulations, filled at the end of this file


def simulation(name, height=980, **more):
    """Open a simulation inside the notebook. It runs in your browser and needs no internet."""
    settings = json.dumps({**_SETTINGS.get(name, {}), **more}, ensure_ascii=False).replace("</", "<\\/")
    _frame(_page(name).replace(">CONFIG<", ">" + settings + "<", 1), f"Simulation: {name}", height)


def _nice(value):
    return f"{value:.0f}" if abs(value) >= 100 or value == int(value) else f"{value:.1f}" if abs(value) >= 10 else f"{value:.2g}" if abs(value) < .1 else f"{value:.2f}"


def chart(lines, title="", x="", y="", marks=(), note="", low=None, high=None, width=720, height=270, start=1):
    """A line chart. lines: {name: (values, colour)} or {name: (values, colour, "dashed")}. marks: [(x position, text)]."""
    left, right, top, bottom = 56, 18, 16, 44
    values = [v for line in lines.values() for v in line[0] if v is not None and math.isfinite(v)]
    low, high = min(values) if low is None else low, max(values) if high is None else high
    high = high if high > low else low + 1
    count = max(len(line[0]) for line in lines.values())
    px = lambda i: left + (width - left - right) * i / max(1, count - 1)
    py = lambda v: top + (height - top - bottom) * (1 - (min(max(v, low), high) - low) / (high - low))
    out = []
    for k in range(5):
        v = low + (high - low) * k / 4
        out.append(f"<path d='M{left} {py(v):.1f}H{width - right}' stroke='{RULE}'/><text x='{left - 8}' y='{py(v) + 4:.1f}' text-anchor='end' font-size='12' fill='{SOFT}'>{_nice(v)}</text>")
    for k in range(6):
        i = round((count - 1) * k / 5)
        out.append(f"<text x='{px(i):.1f}' y='{height - 26}' text-anchor='middle' font-size='12' fill='{SOFT}'>{i + start}</text>")
    out.append(f"<text x='{width - right}' y='{height - 8}' text-anchor='end' font-size='13' fill='{SOFT}'>{_esc(x)}</text>")
    for at, text in marks:
        out.append(f"<path d='M{px(at - start):.1f} {top}V{height - bottom}' stroke='{AMBER}' stroke-width='2' stroke-dasharray='4 4'/><text x='{px(at - start) + 6:.1f}' y='{top + 12}' font-size='12.5' font-weight='700' fill='{AMBER}'>{_esc(text)}</text>")
    legend = []
    for name, (points, colour, *style) in lines.items():
        d = "".join(f"{'M' if i == 0 or points[i - 1] is None else 'L'}{px(i):.1f} {py(v):.1f}" for i, v in enumerate(points) if v is not None)
        dash = " stroke-dasharray='6 5'" if style else ""
        out.append(f"<path d='{d}' fill='none' stroke='{colour}' stroke-width='2.6' stroke-linejoin='round'{dash}/>")
        legend.append(f"<span style='margin-right:18px;white-space:nowrap'><svg width='26' height='10' style='vertical-align:middle;margin-right:6px'><path d='M0 5H26' stroke='{colour}' stroke-width='3'{dash}/></svg>{_esc(name)}</span>")
    head = f"<div style='font-size:14px;color:{SOFT};margin:-4px 0 4px'>{''.join(legend)}</div>" + (f"<div style='font-size:13px;color:{SOFT}'>{_esc(y)}</div>" if y else "")
    _card(head + f"<svg width='{width}' height='{height}' viewBox='0 0 {width} {height}' style='max-width:100%;height:auto'>{''.join(out)}</svg>" + (f"<div style='color:{SOFT};font-size:14px'>{note}</div>" if note else ""), title, width + 40)


# ------------------------------------------------------------------ a loop that never ends must not fill the memory
class _Endless(Exception):
    """Raised when the student's code does not come to an end. where: the name of the function with the loop."""

    def __init__(self, text, where=""):
        super().__init__(text)
        self.where = where


def _guarded(work, lines=500_000):
    """Run work(), but stop it after this many lines of code. A normal run of a lab needs less than a tenth of them.

    Without this limit, one wrong line such as here = before[goal] adds to a list until the memory of the computer is full.
    """
    left, old = [lines], sys.gettrace()

    def count(frame, event, _):
        if event == "line":
            left[0] -= 1
            if left[0] < 0:
                name = frame.f_code.co_name
                raise _Endless(f"the loop in {name}() never ends, so it was stopped. Does every round bring it nearer to its end?", name)
        return count

    sys.settrace(count)
    try:
        return work()
    finally:
        sys.settrace(old)
