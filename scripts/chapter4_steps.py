"""Chapter 4: shared parts of the worked examples and classworks.

* small SVG helpers in the colours of the chapter (green = true or derived, red = false, grey = unknown,
  amber = in use now);
* the frames of the step-by-step players (chapter4/js/80_steps.js plays them);
* the reasoning engines that compute every example: formulas and truth tables, clause form, unification,
  forward chaining, resolution, Bayes' rule, enumeration in a Bayesian network and inheritance in frames.

Each slide and classwork computes its trace with these engines and compares it with the table that is printed,
so a wrong number fails the build instead of reaching the class.
"""

import itertools
import json
import math
import re
from html import escape

INK = "#21374e"
YES, YES_BG = "#11785a", "#e3f6ee"
NO, NO_BG = "#b53a25", "#fdece8"
UNK, UNK_BG = "#5c6f83", "#eef2f6"
NOW, NOW_BG = "#b46a08", "#fff4dc"
BLUE, BLUE_BG = "#1f63ad", "#e6f0fb"
LINE = "#9fb6cb"
SOFT = "#c9d6e2"


# ---------------------------------------------------------------- SVG helpers
def tw(text, size=16):
    """A rough width of a text line in pixels."""
    return len(str(text)) * size * 0.56


def t(x, y, text, size=16, fill=INK, weight=600, anchor="middle", raw=False, extra=""):
    body = text if raw else escape(str(text))
    return (f'<text x="{x:g}" y="{y:g}" style="font-size:{size}px;font-weight:{weight};fill:{fill};'
            f'text-anchor:{anchor}"{extra}>{body}</text>')


def rect(x, y, w, h, fill="#fff", stroke=LINE, rx=10, sw=2.5, dash="", cls="", opacity=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    c = f' class="{cls}"' if cls else ""
    o = f' fill-opacity="{opacity}"' if opacity is not None else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}" fill="{fill}" stroke="{stroke}" stroke-width="{sw:g}"{d}{c}{o}/>'


def line(x1, y1, x2, y2, colour=LINE, width=3, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{colour}" stroke-width="{width:g}" stroke-linecap="round"{d}/>'


def arrow(x1, y1, x2, y2, colour="#5b7088", width=3, head=11, dash=""):
    """A line with a drawn arrow head (no <marker>, so it works in every slide)."""
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - head * math.cos(a), y2 - head * math.sin(a)
    p1 = (bx + head * 0.5 * math.sin(a), by - head * 0.5 * math.cos(a))
    p2 = (bx - head * 0.5 * math.sin(a), by + head * 0.5 * math.cos(a))
    return (line(x1, y1, bx, by, colour, width, dash)
            + f'<path d="M{x2:g} {y2:g}L{p1[0]:.1f} {p1[1]:.1f}L{p2[0]:.1f} {p2[1]:.1f}Z" fill="{colour}"/>')


def pulse(x, y, w, h, rx=12):
    return f'<rect x="{x - 6:g}" y="{y - 6:g}" width="{w + 12:g}" height="{h + 12:g}" rx="{rx + 4:g}" fill="none" stroke="{NOW}" stroke-width="4" class="k4s-pulse"/>'


def chip(x, y, text, fill="#fff", stroke=LINE, colour=INK, size=16, h=32, weight=700, w=None):
    """A rounded label centred at (x, y). Returns (svg, width)."""
    w = w or tw(text, size) + 24
    return rect(x - w / 2, y - h / 2, w, h, fill, stroke, h / 2, 2.5) + t(x, y + size * 0.36, text, size, colour, weight), w


def svg(w, h, label, inner):
    return (f'<div class="k4s-scroll"><svg class="k4s-fig" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{escape(label)}">{inner}</svg></div>')


# ---------------------------------------------------------------- slides, frames and players
def body(lead, figure, player_html, steps, trace_head, trace_rows, extra="", steps_title="Algorithm"):
    """An "Algorithm and diagram" slide: lead, figure, player, numbered steps and the trace."""
    items = "".join(f"<li>{s}</li>" for s in steps)
    head = "".join(f"<th>{h}</th>" for h in trace_head)
    rows = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in trace_rows)
    return (f'<p class="c2-lead">{lead}</p><div class="k4-step-fig">{figure}</div>{player_html}'
            f'<div class="c2-split"><div><h3>{steps_title}</h3><ol class="k4-num k4-algo">{items}</ol></div>'
            f'<div><h3>Trace</h3><div class="table-wrap k4-fit"><table class="k4-roomy k4-trace"><thead><tr>{head}</tr></thead>'
            f'<tbody>{rows}</tbody></table></div></div></div>{extra}')


def sheet(minutes, figure, tasks, copy_head=None, extra=""):
    """A classwork slide: bar, figure, tasks and an empty table to copy."""
    items = "".join(f"<li>{x}</li>" for x in tasks)
    table = ""
    if copy_head:
        head = "".join(f"<th>{h}</th>" for h in copy_head)
        blank = "<tr>" + "".join("<td>&nbsp;</td>" for _ in copy_head) + "</tr>"
        table = (f'<div><h3>Copy this table</h3><div class="table-wrap k4-fit"><table class="k4-roomy k4-blank"><thead><tr>{head}</tr></thead>'
                 f'<tbody>{blank * 3}<tr><td colspan="{len(copy_head)}">…</td></tr></tbody></table></div></div>')
    return (f'<div class="k4-cw-bar"><span>✎ Classwork</span><span>pen and paper</span><span>about {minutes} minutes</span><span>then compare with your neighbour</span></div>'
            f'<div class="k4-step-fig">{figure}</div>'
            + (f'<div class="c2-split"><div><h3>Your tasks</h3><ol class="k4-num">{items}</ol></div>{table}</div>' if table
               else f'<h3>Your tasks</h3><ol class="k4-num">{items}</ol>') + extra)


def solution_html(blocks):
    """The solution in the lecturer notes. blocks: ("p", text) or ("table", head, rows). Everything is escaped."""
    out = []
    for b in blocks:
        if b[0] == "p":
            out.append(f"<p>{escape(b[1])}</p>")
        else:
            head = "".join(f"<th>{escape(h)}</th>" for h in b[1])
            rows = "".join("<tr>" + "".join(f"<td>{escape(str(c))}</td>" for c in r) + "</tr>" for r in b[2])
            out.append(f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{rows}</tbody></table></div>')
    return ('<div class="k4-solution"><h6>Solution of the classwork: open it only after the students have tried</h6>'
            + "".join(out) + "</div>")


def frame(svg_html=None, say="", reveal=None, hl=None, step=None, trace=None):
    """One state of a player. svg None keeps the last drawing; step and trace (0-based) light up a line of the
    numbered algorithm and a row of the printed trace; reveal and hl belong to the tables of a classwork."""
    return {"svg": svg_html, "say": say, "reveal": reveal or [], "hl": hl, "step": step, "trace": trace}


def algo_player(key, frames, start="Press <b>Next step</b> to run the algorithm on the example, one step at a time."):
    data = {"title": "Run it step by step", "sub": "the numbered step and the row of the trace light up",
            "tables": [], "frames": [frame(None, start), *frames]}
    return _player(f"k4-alg-{key}", data)


def cw_player(key, sol, frames):
    """The walkthrough of a classwork. The tables are the solution tables, so the two can never disagree."""
    tables = [{"head": [escape(h) for h in b[1]], "rows": [[escape(str(c)) for c in r] for r in b[2]]}
              for b in sol if b[0] == "table"]
    summary = " ".join(f"<p>{escape(b[1])}</p>" for b in sol if b[0] == "p")
    first = frame(None, "The problem as the students see it. Let them work first. Then press <b>Next step</b> to reveal one step at a time.",
                  [0] * len(tables))
    last = frame(None, "<b>Summary.</b> " + summary, [len(x["rows"]) for x in tables])
    data = {"title": "Walk through the solution", "sub": "after the students have tried",
            "tables": tables, "frames": [first, *frames, last]}
    return _player(f"k4-cw-{key}", data)


def _player(demo, data):
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return (f'<div class="demo c2-sim k4s-player" data-demo="{demo}"><script type="application/json" data-k4s>{payload}</script>'
            '<p class="c2-small">The step-by-step player needs JavaScript. The full trace is in the table below and in the lecturer notes.</p></div>')


def tables_of(sol):
    return [b[2] for b in sol if b[0] == "table"]


# ---------------------------------------------------------------- propositional formulas
_TOKENS = re.compile(r"\s*(¬|∧|∨|→|↔|\(|\)|[A-Za-z][A-Za-z0-9]*)")
PREC = {"↔": 1, "→": 2, "∨": 3, "∧": 4, "¬": 5}


def parse(text):
    """Parse a sentence: ¬ binds strongest, then ∧, ∨, → (to the right) and ↔. Returns nested tuples."""
    toks, pos = [], 0
    text = text.strip()
    while pos < len(text):
        m = _TOKENS.match(text, pos)
        assert m and m.end() > pos, f"bad symbol at {text[pos:]!r}"
        toks.append(m.group(1))
        pos = m.end()
    at = [0]

    def peek():
        return toks[at[0]] if at[0] < len(toks) else None

    def eat(want=None):
        tok = toks[at[0]]
        assert want is None or tok == want, (want, tok, text)
        at[0] += 1
        return tok

    def iff():
        a = imp()
        while peek() == "↔":
            eat()
            a = ("↔", a, imp())
        return a

    def imp():
        a = orr()
        if peek() == "→":
            eat()
            return ("→", a, imp())
        return a

    def orr():
        a = andd()
        while peek() == "∨":
            eat()
            a = ("∨", a, andd())
        return a

    def andd():
        a = neg()
        while peek() == "∧":
            eat()
            a = ("∧", a, neg())
        return a

    def neg():
        if peek() == "¬":
            eat()
            return ("¬", neg())
        if peek() == "(":
            eat("(")
            a = iff()
            eat(")")
            return a
        return ("v", eat())

    f = iff()
    assert at[0] == len(toks), f"unused symbols in {text!r}"
    return f


def show(f, parent=None):
    """Print with brackets around every mixed part, so that students never need the precedence rules.
    A chain of the same ∧ or ∨ is printed without inner brackets."""
    op = f[0]
    if op == "v":
        return f[1]
    if op == "¬":
        return "¬" + show(f[1], "¬")
    if op in "∧∨":
        parts = [show(side) if side[0] == op else show(side, op) for side in f[1:]]
        s = f" {op} ".join(parts)
    else:
        s = f"{show(f[1], op)} {op} {show(f[2], op)}"
    return f"({s})" if parent is not None else s


def letters(*fs):
    out = []

    def go(f):
        if f[0] == "v":
            if f[1] not in out:
                out.append(f[1])
        else:
            for g in f[1:]:
                go(g)
    for f in fs:
        go(f)
    return out


def ev(f, w):
    op = f[0]
    if op == "v":
        return w[f[1]]
    if op == "¬":
        return not ev(f[1], w)
    a, b = ev(f[1], w), ev(f[2], w)
    return {"∧": a and b, "∨": a or b, "→": (not a) or b, "↔": a == b}[op]


def worlds(names):
    """All worlds, in the order of a truth table: T before F, the first letter changes slowest."""
    for vals in itertools.product([True, False], repeat=len(names)):
        yield dict(zip(names, vals))


TF = {True: "T", False: "F"}


# ---------------------------------------------------------------- clause form, step by step
def elim_iff(f):
    if f[0] == "v":
        return f
    if f[0] == "¬":
        return ("¬", elim_iff(f[1]))
    a, b = elim_iff(f[1]), elim_iff(f[2])
    return ("∧", ("→", a, b), ("→", b, a)) if f[0] == "↔" else (f[0], a, b)


def elim_imp(f):
    if f[0] == "v":
        return f
    if f[0] == "¬":
        return ("¬", elim_imp(f[1]))
    a, b = elim_imp(f[1]), elim_imp(f[2])
    return ("∨", ("¬", a), b) if f[0] == "→" else (f[0], a, b)


def push_not(f):
    if f[0] == "v":
        return f
    if f[0] == "¬":
        g = f[1]
        if g[0] == "v":
            return f
        if g[0] == "¬":
            return push_not(g[1])
        flip = {"∧": "∨", "∨": "∧"}[g[0]]
        return (flip, push_not(("¬", g[1])), push_not(("¬", g[2])))
    return (f[0], push_not(f[1]), push_not(f[2]))


def distribute(f):
    if f[0] == "∧":
        return ("∧", distribute(f[1]), distribute(f[2]))
    if f[0] == "∨":
        a, b = distribute(f[1]), distribute(f[2])
        if a[0] == "∧":
            return distribute(("∧", ("∨", a[1], b), ("∨", a[2], b)))
        if b[0] == "∧":
            return distribute(("∧", ("∨", a, b[1]), ("∨", a, b[2])))
        return ("∨", a, b)
    return f


def flat(f, op):
    return [x for g in f[1:] for x in flat(g, op)] if f[0] == op else [f]


def clauses(f):
    return [[show(lit) for lit in flat(c, "∨")] for c in flat(f, "∧")]


CNF_STEPS = [("Remove ↔", "A ↔ B becomes (A → B) ∧ (B → A)", elim_iff),
             ("Remove →", "A → B becomes ¬A ∨ B", elim_imp),
             ("Move ¬ inwards", "¬(A ∧ B) becomes ¬A ∨ ¬B, ¬(A ∨ B) becomes ¬A ∧ ¬B, ¬¬A becomes A", push_not),
             ("Distribute ∨ over ∧", "A ∨ (B ∧ C) becomes (A ∨ B) ∧ (A ∨ C)", distribute)]


def cnf_trace(text):
    """[(step name, rule, formula after the step, changed?)], checked with the truth table after every step."""
    f0 = parse(text)
    f, out = f0, []
    names = letters(f0)
    for name, rule, fn in CNF_STEPS:
        g = fn(f)
        assert all(ev(g, w) == ev(f0, w) for w in worlds(names)), (text, name)
        out.append((name, rule, g, g != f))
        f = g
    return f0, out


# ---------------------------------------------------------------- formula trees (the drawing of clause form)
OP_STYLE = {"↔": (NO_BG, NO, NO), "→": (NO_BG, NO, NO), "¬": (NOW_BG, NOW, NOW), "∧": (BLUE_BG, BLUE, BLUE), "∨": (YES_BG, YES, YES)}


def _tree(f):
    if f[0] == "v":
        return {"label": f[1], "kids": []}
    if f[0] == "¬" and f[1][0] == "v":
        return {"label": "¬" + f[1][1], "kids": []}
    if f[0] == "¬":
        return {"label": "¬", "op": "¬", "kids": [_tree(f[1])]}
    if f[0] in "∧∨":
        return {"label": f[0], "op": f[0], "kids": [_tree(g) for g in flat(f, f[0])]}
    return {"label": f[0], "op": f[0], "kids": [_tree(f[1]), _tree(f[2])]}


def formula_tree_svg(f, head, sub="", width=960, levels=None):
    """The formula as a tree. Red: arrows that must go. Amber: a ¬ that is not yet on a letter.
    Blue ∧ and green ∨. In clause form every ∧ is above every ∨, and ¬ only sits on letters."""
    root = _tree(f)
    leaves = []

    def depth(n):
        return 1 + max((depth(k) for k in n["kids"]), default=0)

    def place(n, d):
        n["d"] = d
        if not n["kids"]:
            n["w"] = max(64, tw(n["label"], 18) + 26)
            leaves.append(n)
        for k in n["kids"]:
            place(k, d + 1)

    place(root, 0)
    total = sum(n["w"] for n in leaves) + 14 * (len(leaves) - 1)
    scale = min(1.0, (width - 40) / total)
    x = (width - total * scale) / 2
    for n in leaves:
        n["x"] = x + n["w"] * scale / 2
        x += (n["w"] + 14) * scale

    def setx(n):
        if n["kids"]:
            for k in n["kids"]:
                setx(k)
            n["x"] = (n["kids"][0]["x"] + n["kids"][-1]["x"]) / 2

    setx(root)
    levels = max(depth(root), levels or 0)
    gap = 74
    top = 92
    h = top + gap * (levels - 1) + 50
    out = [t(width / 2, 30, head, 21, INK, 800)]
    if sub:
        out.append(t(width / 2, 58, sub, 15, UNK, 600))

    def y(n):
        return top + gap * n["d"]

    def edges(n):
        for k in n["kids"]:
            out.append(line(n["x"], y(n), k["x"], y(k), SOFT, 3))
            edges(k)

    def nodes(n):
        if n["kids"]:
            fill, stroke, colour = OP_STYLE[n["op"]]
            out.append(f'<circle cx="{n["x"]:.1f}" cy="{y(n)}" r="22" fill="{fill}" stroke="{stroke}" stroke-width="3"/>')
            out.append(t(n["x"], y(n) + 8, n["label"], 22, colour, 800))
        else:
            w = n["w"] * scale
            out.append(rect(n["x"] - w / 2, y(n) - 17, w, 34, "#fff", "#7d93a8", 8, 2.5))
            out.append(t(n["x"], y(n) + 6, n["label"], 18, INK, 800))
        for k in n["kids"]:
            nodes(k)

    edges(root)
    nodes(root)
    return svg(width, h, f"The tree of the sentence {show(f)}.", "".join(out))


# ---------------------------------------------------------------- terms and unification
def term(text):
    """Parse a term or atom such as Knows(Asha, Mother(y)). Lower case names are variables."""
    text = text.strip()
    m = re.fullmatch(r"([A-Za-z][A-Za-z0-9_-]*)\s*(\((.*)\))?", text)
    assert m, text
    name, inner = m.group(1), m.group(3)
    if inner is None:
        return name
    args, depth, cur = [], 0, ""
    for ch in inner:
        if ch == "," and depth == 0:
            args.append(cur)
            cur = ""
            continue
        depth += (ch == "(") - (ch == ")")
        cur += ch
    args.append(cur)
    return (name, tuple(term(a) for a in args))


def is_var(x):
    return isinstance(x, str) and x[0].islower()


def tshow(x):
    return x if isinstance(x, str) else f"{x[0]}({', '.join(tshow(a) for a in x[1])})"


def subst(th, x):
    if isinstance(x, str):
        return subst(th, th[x]) if x in th else x
    return (x[0], tuple(subst(th, a) for a in x[1]))


def occurs(v, x):
    return x == v if isinstance(x, str) else any(occurs(v, a) for a in x[1])


def theta_show(th, keys=None):
    keys = keys or list(th)
    return "{" + ", ".join(f"{k}/{tshow(subst(th, th[k]))}" for k in keys if k in th) + "}" if th else "{ }"


def unify_trace(a, b):
    """Unify two atoms and record every comparison: [(column, left, right, action, θ, ok)].
    column is the argument number (0-based); -1 is the predicate name. Returns (θ or None, log)."""
    a, b = term(a), term(b)
    log = []
    th = {}
    if isinstance(a, str) or isinstance(b, str) or a[0] != b[0] or len(a[1]) != len(b[1]):
        log.append((-1, tshow(a), tshow(b), "different predicate or number of arguments: fail", "", False))
        return None, log
    log.append((-1, a[0], b[0], f"same predicate, {len(a[1])} arguments each: compare them pair by pair", "{ }", True))

    def uni(x, y, col):
        nonlocal th
        x2, y2 = subst(th, x), subst(th, y)
        if x2 == y2:
            log.append((col, tshow(x2), tshow(y2), "already equal: nothing to do", theta_show(th), True))
            return True
        for v, other in ((x2, y2), (y2, x2)):
            if is_var(v):
                if occurs(v, other):
                    log.append((col, tshow(x2), tshow(y2), f"{v} occurs inside {tshow(other)}: fail (occurs check)", theta_show(th), False))
                    return False
                th = {k: subst({v: other}, val) for k, val in th.items()}
                th[v] = other
                log.append((col, tshow(x2), tshow(y2), f"bind {v} to {tshow(other)}", theta_show(th), True))
                return True
        if not isinstance(x2, str) and not isinstance(y2, str) and x2[0] == y2[0] and len(x2[1]) == len(y2[1]):
            log.append((col, tshow(x2), tshow(y2), f"same function {x2[0]}: go inside", theta_show(th), True))
            return all(uni(p, q, col) for p, q in zip(x2[1], y2[1]))
        log.append((col, tshow(x2), tshow(y2), "two different constants or names: fail", theta_show(th), False))
        return False

    for i, (x, y) in enumerate(zip(a[1], b[1])):
        if not uni(x, y, i):
            return None, log
    return th, log


def unify(x, y, th):
    """Plain unification (no log), used by forward chaining and resolution."""
    if th is None:
        return None
    x, y = subst(th, x), subst(th, y)
    if x == y:
        return th
    for v, other in ((x, y), (y, x)):
        if is_var(v):
            if occurs(v, other):
                return None
            new = {k: subst({v: other}, val) for k, val in th.items()}
            new[v] = other
            return new
    if isinstance(x, str) or isinstance(y, str) or x[0] != y[0] or len(x[1]) != len(y[1]):
        return None
    for p, q in zip(x[1], y[1]):
        th = unify(p, q, th)
    return th


def term_vars(x, out=None):
    out = [] if out is None else out
    if isinstance(x, str):
        if is_var(x) and x not in out:
            out.append(x)
    else:
        for a in x[1]:
            term_vars(a, out)
    return out


# ---------------------------------------------------------------- forward chaining
def forward_chain(facts, rules):
    """Rounds of forward chaining. A rule fires with every substitution that matches all its premises against the
    facts known at the start of the round. Returns [[(rule name, θ text, new fact), ...] per round]."""
    known = [term(f) for f in facts]
    rules = [(name, [term(p) for p in prem], term(concl)) for name, prem, concl in rules]
    rounds = []
    while True:
        firing = []
        for name, prem, concl in rules:
            keys = []
            for p in prem:
                term_vars(p, keys)
            for th in _match(prem, known, {}):
                new = subst(th, concl)
                if new not in known and all(new != f[2] for f in firing):
                    firing.append((name, theta_show(th, keys), new))
        if not firing:
            return rounds, known
        known += [f[2] for f in firing]
        rounds.append([(n, th, tshow(f)) for n, th, f in firing])


def _match(prem, known, th):
    if not prem:
        yield th
        return
    for f in known:
        th2 = unify(prem[0], f, dict(th))
        if th2 is not None:
            yield from _match(prem[1:], known, th2)


# ---------------------------------------------------------------- resolution
def lit(text):
    text = text.strip()
    return (text.startswith("¬"), term(text.lstrip("¬")))


def lshow(l):
    return ("¬" if l[0] else "") + tshow(l[1])


def clause(text):
    return [lit(x) for x in text.split("∨")]


def cshow(c):
    return " ∨ ".join(lshow(l) for l in c) if c else "□"


def resolve(c1, c2):
    """Resolve two clauses on the first complementary pair. Returns (resolvent, θ, the literal of c1, of c2)."""
    for i, (n1, a1) in enumerate(c1):
        for j, (n2, a2) in enumerate(c2):
            if n1 != n2:
                th = unify(a1, a2, {})
                if th is not None:
                    rest = [(n, subst(th, a)) for k, (n, a) in enumerate(c1) if k != i]
                    rest += [(n, subst(th, a)) for k, (n, a) in enumerate(c2) if k != j and (n, subst(th, a)) not in rest]
                    return rest, th, c1[i], c2[j]
    return None


def resolution_chain_svg(steps, shown, cur=None, width=960, top_note=""):
    """The usual drawing of a linear proof: the denied goal at the top left, each step resolves the last result
    (left) with a clause of the knowledge base (right), and the result goes one row down.
    steps: [(left text, right text, result text, θ text, cancelled literal)]; shown = number of steps drawn."""
    row = 84
    size = 17
    out = []
    if top_note:
        out.append(t(width / 2, 26, top_note, 15, UNK, 600))
    y0 = 58 if top_note else 34
    boxes = []
    # x of the left box of each row: the result sits between its two parents.
    lx = 30 + max(80, tw(steps[0][0], size) + 26) / 2
    for k, (left, right, res, th, cut) in enumerate(steps):
        wl = max(80, tw(left, size) + 26)
        wr = max(80, tw(right, size) + 26)
        rx = lx + wl / 2 + 70 + wr / 2
        if rx + wr / 2 > width - 10:
            rx = width - 10 - wr / 2
        boxes.append((lx, rx, wl, wr))
        nxt = (lx + rx) / 2
        wres = max(80, tw(res, size) + 26)
        lx = max(nxt, 10 + wres / 2)
    h = y0 + row * len(steps) + 70

    def clause_box(x, y, text, w, kind, cut=None):
        fill, stroke = {"goal": (NO_BG, NO), "kb": ("#fff", "#7d93a8"), "res": (NOW_BG, NOW), "done": (YES_BG, YES), "empty": (YES_BG, YES)}[kind]
        s = rect(x - w / 2, y - 18, w, 36, fill, stroke, 9, 2.5)
        if cut:
            parts = text.split(" ∨ ")
            spans = []
            for i, p in enumerate(parts):
                sep = " ∨ " if i else ""
                if p == cut[0] or p == cut[1]:
                    spans.append(f'{sep}<tspan style="fill:{NO};text-decoration:line-through">{escape(p)}</tspan>')
                else:
                    spans.append(escape(sep + p))
            s += t(x, y + 6, "".join(spans), size, INK, 700, raw=True)
        else:
            s += t(x, y + 6, text, size if text != "□" else 26, YES if text == "□" else INK, 800 if text == "□" else 700)
        return s

    for k in range(min(shown, len(steps))):
        left, right, res, th, cut = steps[k]
        lx, rx, wl, wr = boxes[k]
        y = y0 + row * k
        ny = y + row
        nx = (lx + rx) / 2
        wres = max(80, tw(res, size) + 26)
        nxc = max(nx, 10 + wres / 2)
        out.append(line(lx, y + 18, nxc - 6, ny - 18, "#7d93a8", 3))
        out.append(line(rx, y + 18, nxc + 6, ny - 18, "#7d93a8", 3))
        if th and th != "{ }":
            out.append(t((nxc + rx) / 2 + 16, (y + ny) / 2 + 6, th, 15, BLUE, 800, "start"))
        is_cur = cur == k
        out.append(clause_box(lx, y, left, wl, "goal" if k == 0 else "res", cut if is_cur else None))
        out.append(clause_box(rx, y, right, wr, "kb", cut if is_cur else None))
        kind = "empty" if res == "□" else ("res" if is_cur else "res")
        out.append(clause_box(nxc, ny, res, wres, kind))
        if is_cur:
            out.append(pulse(nxc - wres / 2, ny - 18, wres, 36, 9))
    if shown == 0:
        lx, rx, wl, wr = boxes[0]
        out.append(clause_box(lx, y0, steps[0][0], wl, "goal"))
        out.append(t(lx + wl / 2 + 16, y0 + 6, "← the denied goal starts the proof", 15, NO, 700, "start"))
    return svg(width, h, "A resolution proof drawn as a tree. Each step joins two clauses into a new one, until the empty clause appears.", "".join(out))
