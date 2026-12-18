# ------------------------------------------------------------------ propositional logic: sentences as Python tuples
import itertools
import re

_OPS = {"not": "¬", "and": " ∧ ", "or": " ∨ ", "implies": " ⇒ ", "iff": " ⇔ "}


def expr(text):
    """Read a sentence: expr("(A & B) => ~C"). Operators: ~ not, & and, | or, => implies, <=> iff.

    The result is a tuple: ("implies", ("and", "A", "B"), ("not", "C")). A symbol is a string."""
    tokens = re.findall(r"<=>|=>|[~&|()]|[A-Za-z_][A-Za-z_0-9]*", text)
    pos = [0]

    def peek():
        return tokens[pos[0]] if pos[0] < len(tokens) else None

    def take(t=None):
        tok = peek()
        if t and tok != t:
            raise SyntaxError(f"expected {t} in {text!r}")
        pos[0] += 1
        return tok

    def iff():
        left = implies()
        while peek() == "<=>":
            take()
            left = ("iff", left, implies())
        return left

    def implies():
        left = disj()
        if peek() == "=>":
            take()
            return ("implies", left, implies())
        return left

    def disj():
        parts = [conj()]
        while peek() == "|":
            take()
            parts.append(conj())
        return parts[0] if len(parts) == 1 else ("or", *parts)

    def conj():
        parts = [unary()]
        while peek() == "&":
            take()
            parts.append(unary())
        return parts[0] if len(parts) == 1 else ("and", *parts)

    def unary():
        if peek() == "~":
            take()
            return ("not", unary())
        if peek() == "(":
            take()
            inside = iff()
            take(")")
            return inside
        tok = take()
        if tok is None or not re.match(r"[A-Za-z_]", tok):
            raise SyntaxError(f"a symbol is missing in {text!r}")
        return tok

    out = iff()
    if peek() is not None:
        raise SyntaxError(f"unexpected {peek()!r} in {text!r}")
    return out


def conjoin(*sentences):
    """One sentence that says all of them: the KB."""
    return sentences[0] if len(sentences) == 1 else ("and", *sentences)


def symbols_in(*sentences):
    """The symbols in these sentences, sorted: symbols_in(kb, alpha)."""
    out = set()

    def walk(s):
        if isinstance(s, str):
            out.add(s)
        else:
            for a in s[1:]:
                walk(a)
    for s in sentences:
        walk(s)
    return sorted(out)


def show(sentence):
    """The sentence in the usual notation."""
    if isinstance(sentence, str):
        return sentence
    op, *args = sentence
    if op == "not":
        inner = show(args[0])
        return "¬" + (inner if isinstance(args[0], str) or args[0][0] == "not" else f"({inner})")
    return _OPS[op].join(show(a) if isinstance(a, str) or a[0] == "not" else f"({show(a)})" for a in args)


def negate(literal):
    """'P' -> '~P' and '~P' -> 'P'."""
    return literal[1:] if literal.startswith("~") else "~" + literal


def clause(text):
    """A clause from text: clause("~A | B") -> frozenset({'~A', 'B'})."""
    return frozenset(t.replace(" ", "") for t in text.split("|") if t.strip()) if text.strip() else frozenset()


def show_clause(c):
    return "□ (empty clause)" if not c else " ∨ ".join(l.replace("~", "¬") for l in sorted(c, key=lambda l: (l.lstrip("~"), l)))


def to_cnf(sentence):
    """The clauses (a set of frozensets of literals) of a sentence."""
    def elim(s):
        if isinstance(s, str):
            return s
        op, *a = s
        a = [elim(x) for x in a]
        if op == "implies":
            return ("or", ("not", a[0]), a[1])
        if op == "iff":
            return ("and", ("or", ("not", a[0]), a[1]), ("or", a[0], ("not", a[1])))
        return (op, *a)

    def nnf(s, neg=False):
        if isinstance(s, str):
            return ("not", s) if neg else s
        op, *a = s
        if op == "not":
            return nnf(a[0], not neg)
        if op in ("and", "or"):
            op2 = {"and": "or", "or": "and"}[op] if neg else op
            return (op2, *[nnf(x, neg) for x in a])
        raise ValueError(op)

    def clauses(s):
        if isinstance(s, str):
            return {frozenset([s])}
        op, *a = s
        if op == "not":
            return {frozenset(["~" + a[0]])}
        if op == "and":
            return set().union(*[clauses(x) for x in a])
        out = {frozenset()}
        for x in a:
            out = {c | d for c in out for d in clauses(x)}
        return out
    return {c for c in clauses(nnf(elim(sentence))) if not any(negate(l) in c for l in c)}


# ------------------------------------------------------------------ the knowledge bases of the lab
_RULES = ["Lint & Unit => Tests", "Tests & Review => Merge", "Merge & ~Freeze => Deploy"]
KB_FACTS = {"release": ["Lint", "Unit", "Review"], "frozen": ["Lint", "Unit", "Review", "Freeze"]}


def release_kb(name="release"):
    """The KB of the release pipeline: the three rules and the facts of this situation, as one sentence."""
    return conjoin(*[expr(r) for r in _RULES], *KB_FACTS[name])


_REF_SOURCE = "REF_SOURCE"
_REF = {"symbols_in": symbols_in, "negate": negate}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: truth tables
_PL_TESTS = [("A & B", {"A": True, "B": False}), ("A | B", {"A": False, "B": True}), ("~A", {"A": True}),
             ("A => B", {"A": False, "B": False}), ("A => B", {"A": True, "B": False}), ("A <=> B", {"A": False, "B": False}),
             ("A <=> B", {"A": True, "B": False}), ("A & B & C", {"A": True, "B": True, "C": True}),
             ("(A | B) & ~(C => A)", {"A": False, "B": True, "C": True}), ("~~A", {"A": False})]


@_quiet
def check_pl_true(pl_true):
    report = _Report("pl_true")
    for text, model in _PL_TESTS:
        s = expr(text)
        ok, got = _run(report, lambda: pl_true(s, model))
        if not ok:
            return report.show()
        want = _REF["pl_true"](s, model)
        if got is not want and got != want:
            where = ", ".join(f"{k} = {v}" for k, v in model.items())
            hint = {"implies": "A ⇒ B is false only when A is true and B is false.",
                    "iff": "A ⇔ B is true when both have the same value.",
                    "and": "With more than two parts, all of them must be true: use all(...) over args.",
                    "or": "With more than two parts, one true part is enough: any(...) over args.",
                    "not": "Look at the operator 'not'."}.get(s[0] if isinstance(s, tuple) else "", "")
            report.fail(f"<code>{_esc(show(s))}</code> with {where}: you returned {_esc(got)}, but it is {want}. {hint}")
            return report.show()
    report.ok(f"All {len(_PL_TESTS)} sentences, also ⇒, ⇔ and three parts of ∧, have the right value.")
    report.show()


def _truth_table(kb, alpha, calls):
    """Frames: one row of the truth table after the other, in the order in which your code evaluated them."""
    symbols = symbols_in(kb, alpha)
    rows, order = {}, []
    for (sentence, model), value in calls:
        key = tuple(model.get(s) for s in symbols)
        if key not in rows:
            rows[key] = {}
            order.append(key)
        rows[key]["kb" if sentence == kb else "alpha" if sentence == alpha else "other"] = value
    head = "".join(f"<th>{s}</th>" for s in symbols) + f"<th>KB</th><th>α = {_esc(show(alpha))}</th>"
    tf = lambda v: "" if v is None else ("T" if v else "F")
    body, infos = [], ["Press <b>Play</b>: every row is one model, in the order your code tried them."]
    for key in order:
        r = rows[key]
        cls = "no" if r.get("kb") and r.get("alpha") is False else "yes" if r.get("kb") else "dim"
        body.append(f"<tr class='{cls}'>" + "".join(f"<td>{tf(v)}</td>" for v in key) +
                    f"<td><b>{tf(r.get('kb'))}</b></td><td><b>{tf(r.get('alpha'))}</b></td></tr>")
        infos.append(f"Model {len(infos)}: " + ", ".join(f"{s} = {tf(v)}" for s, v in zip(symbols, key)) +
                     (" · KB is true here" if r.get("kb") else " · KB is false here, α does not matter"))
    return {"pre": f"<table class='c3t'><tr>{head}</tr>", "rows": body, "mid": "</table>", "post": "", "infos": infos}


_ENTAIL_TESTS = [("release", "Merge"), ("release", "Deploy"), ("frozen", "Deploy"), ("frozen", "~Deploy"),
                 ("release", "Freeze"), ("frozen", "Tests & Review")]


@_quiet
def check_tt_entails(tt_entails):
    """Runs your tt_entails on six questions about the release pipeline and animates the truth table of the first."""
    report = _Report("Truth-table entailment")
    shown = None
    for name, query in _ENTAIL_TESTS:
        kb, alpha = release_kb(name), expr(query)
        calls = []
        original = _with_spy(tt_entails, "pl_true", calls)
        if original is None:
            report.missing("Write and run <code>pl_true</code> first: tt_entails calls it.")
            return report.show()
        try:
            ok, got = _run(report, lambda: tt_entails(kb, alpha))
        finally:
            _restore(tt_entails, "pl_true", original)
        if not ok:
            return report.show()
        want = _REF["tt_entails"](kb, alpha)
        top = [c for c in calls if c[0][0] in (kb, alpha)]
        if shown is None:
            shown = (kb, alpha, top)
        if not top:
            report.fail("Your tt_entails never called <code>pl_true(kb, model)</code> or <code>pl_true(alpha, model)</code>.")
            return report.show()
        if got != want:
            if want:
                report.fail(f"KB '{name}' and α = {_esc(show(alpha))}: you returned {got}, but α is true in every model in which KB is true. "
                            "Return False only for a model with KB true and α false. Did you look at all 2<sup>n</sup> models?")
            else:
                bad = next(m for m in (dict(zip(symbols_in(kb, alpha), v)) for v in itertools.product([True, False], repeat=len(symbols_in(kb, alpha))))
                           if _REF["pl_true"](kb, m) and not _REF["pl_true"](alpha, m))
                report.fail(f"KB '{name}' and α = {_esc(show(alpha))}: you returned {got}, but in the model " +
                            ", ".join(f"{k} = {'T' if v else 'F'}" for k, v in bad.items()) + " KB is true and α is false.")
            shown = (kb, alpha, top)
            break
        models = len({tuple(sorted(m.items())) for (s, m), _ in top})
        report.ok(f"KB '{name}' ⊨ {_esc(show(alpha))}? {got}. You looked at {models} of {2 ** len(symbols_in(kb, alpha))} models.")
    report.show()
    if shown:
        kb, alpha, calls = shown
        _player({"view": "frames", "title": f"Truth table: does KB entail {show(alpha)}? What your code did",
                 **_truth_table(kb, alpha, calls), "speed": "fast",
                 "legend": "Green row: KB true and α true · red row: KB true and α false (a counterexample) · grey: KB false"})


# ------------------------------------------------------------------ Part 2: resolution
_RES_KB = [clause("~Lint | ~Unit | Tests"), clause("~Tests | ~Review | Merge"), clause("Lint"), clause("Unit"), clause("Review")]


@_quiet
def check_resolve(resolve):
    report = _Report("resolve")
    tests = [("~A | B", "A", ["B"]), ("A | B", "~B | C", ["A | C"]), ("A | B", "C | D", []),
             ("A | ~B", "~A | B", ["~B | B", "A | ~A"]), ("~A", "A", [""])]
    for a, b, want in tests:
        ci, cj = clause(a), clause(b)
        ok, got = _run(report, lambda: resolve(ci, cj))
        if not ok:
            return report.show()
        try:
            got_set = {frozenset(c) for c in got}
        except TypeError:
            report.fail(f"resolve({show_clause(ci)}, {show_clause(cj)}) must return a list of clauses (frozensets). You returned {_esc(repr(got))}.")
            return report.show()
        want_set = {clause(w) for w in want}
        if got_set != want_set:
            report.fail(f"resolve({_esc(show_clause(ci))}, {_esc(show_clause(cj))}) gave " +
                        (", ".join(_esc(show_clause(c)) for c in got_set) or "nothing") + ", but it should give " +
                        (", ".join(_esc(show_clause(c)) for c in want_set) or "nothing") +
                        ". For every literal of ci whose negation is in cj: (ci without it) ∪ (cj without its negation).")
            return report.show()
    report.ok("Five pairs, also one without a resolvent, one with two, and ¬A with A giving the empty clause □.")
    report.show()


def _proof(log, start):
    """The derivation of □ that the search found: each clause with its two parents."""
    parent = {}
    for (ci, cj), out in log:
        for c in out:
            c = frozenset(c)
            if c not in parent and c not in start:
                parent[c] = (frozenset(ci), frozenset(cj))
    if frozenset() not in parent:
        return []
    steps, todo, seen = [], [frozenset()], set()
    while todo:
        c = todo.pop()
        if c in seen or c in start:
            continue
        seen.add(c)
        steps.append((c, parent[c]))
        todo += list(parent[c])
    return steps[::-1]


@_quiet
def check_resolution(pl_resolution):
    """Runs your resolution on five questions and animates the proof it found."""
    report = _Report("Resolution")
    shown = None
    for query in ["Merge", "Tests", "Deploy", "~Review", "~Merge"]:
        log = []
        original = _with_spy(pl_resolution, "resolve", log)
        if original is None:
            report.missing("Write and run <code>resolve</code> first: pl_resolution calls it.")
            return report.show()
        try:
            ok, got = _run(report, lambda: pl_resolution(set(_RES_KB), query))
        finally:
            _restore(pl_resolution, "resolve", original)
        if not ok:
            return report.show()
        want = _REF["pl_resolution"](set(_RES_KB), query)
        if not log:
            report.fail("Your pl_resolution never called <code>resolve(ci, cj)</code>.")
            return report.show()
        if got != want:
            if want:
                report.fail(f"KB ⊨ {query}? You returned {got}, but it is entailed. Did you add the clause ¬{query} "
                            "(<code>frozenset([negate(query)])</code>) and return True when resolve gives the empty clause?")
            else:
                report.fail(f"KB ⊨ {query}? You returned {got}, but it is not entailed. Return False when a round brings no new clause.")
            break
        derived = len({frozenset(c) for _, out in log for c in out})
        report.ok(f"KB ⊨ {_esc(query.replace('~', '¬'))}? {got}, after {len(log)} pairs and {derived} different resolvents.")
        if got and shown is None:
            shown = (query, log)
    report.show()
    if shown:
        query, log = shown
        start = set(_RES_KB) | {frozenset([negate(query)])}
        steps = _proof(log, start)
        names = {c: f"C{i + 1}" for i, c in enumerate(sorted(start, key=show_clause))}
        base = "".join(f"<tr><td>{names[c]}</td><td>{_esc(show_clause(c))}</td><td class='dim'>{'¬ query' if c == frozenset([negate(query)]) else 'KB'}</td></tr>"
                       for c in sorted(start, key=lambda c: names[c]))
        frames = []
        for k in range(len(steps) + 1):
            rows = []
            for i, (c, (a, b)) in enumerate(steps[:k]):
                names.setdefault(c, f"R{i + 1}")
                cls = "now" if i == k - 1 else ("yes" if not c else "")
                rows.append(f"<tr class='{cls}'><td>{names[c]}</td><td><b>{_esc(show_clause(c))}</b></td><td>from {names.get(a, '?')} and {names.get(b, '?')}</td></tr>")
            info = (f"Start: the KB and the negated query ¬{query}. Your search tried {len(log)} pairs; here is the proof it found." if k == 0 else
                    f"Resolve {names.get(steps[k - 1][1][0])} and {names.get(steps[k - 1][1][1])}" +
                    (": the <b>empty clause</b>. KB ∧ ¬query is impossible, so KB ⊨ " + query + "." if not steps[k - 1][0] else "."))
            frames.append({"html": f"<table class='c3t'><tr><th>name</th><th>clause</th><th>where from</th></tr>{base}{''.join(rows)}</table>", "info": info})
        _player({"view": "frames", "title": f"Resolution proof of {query}: what your code found", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 3: a Bayesian network
class BayesNet:
    """The burglar alarm network of the lecture.

    bn.variables                  ['Burglary', 'Earthquake', 'Alarm', 'JohnCalls', 'MaryCalls'], parents before children
    bn.parents(var)               the parents of var
    bn.p(var, value, assignment)  P(var = value | the values of its parents in assignment)
    """
    _CPT = {"Burglary": ((), {(): 0.001}), "Earthquake": ((), {(): 0.002}),
            "Alarm": (("Burglary", "Earthquake"), {(True, True): 0.95, (True, False): 0.94, (False, True): 0.29, (False, False): 0.001}),
            "JohnCalls": (("Alarm",), {(True,): 0.90, (False,): 0.05}),
            "MaryCalls": (("Alarm",), {(True,): 0.70, (False,): 0.01})}

    def __init__(self):
        self.variables = list(self._CPT)
        self._budget = _Budget(100_000)

    def parents(self, var):
        return list(self._CPT[var][0])

    def p(self, var, value, assignment):
        self._budget.tick()
        parents, table = self._CPT[var]
        p_true = table[tuple(assignment[q] for q in parents)]
        return p_true if value else 1 - p_true


def network():
    """Show the network and its tables."""
    bn = BayesNet()
    rows = []
    for v in bn.variables:
        parents, table = bn._CPT[v]
        cells = "".join(f"<tr><td>{', '.join(('' if b else '¬') + p[0] for p, b in zip(parents, k)) or '—'}</td><td>{t}</td></tr>" for k, t in table.items())
        rows.append(f"<div style='display:inline-block;vertical-align:top;margin:0 14px 10px 0'><b>{v}</b>"
                    f"<table class='c3t'><tr><th>parents</th><th>P({v} = true)</th></tr>{cells}</table></div>")
    graph = ("<svg width='420' height='190' style='font:13px system-ui'>" +
             "".join(f"<line x1='{a[0]}' y1='{a[1]}' x2='{b[0]}' y2='{b[1]}' stroke='#9fb3c4' stroke-width='2'/>" for a, b in
                     [((90, 30), (210, 95)), ((330, 30), (210, 95)), ((210, 95), (100, 160)), ((210, 95), (320, 160))]) +
             "".join(f"<rect x='{x - 55}' y='{y - 15}' width='110' height='30' rx='14' fill='#fff' stroke='#21374e'/><text x='{x}' y='{y + 5}' text-anchor='middle'>{t}</text>"
                     for x, y, t in [(90, 30, "Burglary"), (330, 30, "Earthquake"), (210, 95, "Alarm"), (100, 160, "JohnCalls"), (320, 160, "MaryCalls")]) + "</svg>")
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'>{graph}<br>{''.join(rows)}</div></div>", "the burglar alarm network")


@_quiet
def check_joint(joint_probability):
    report = _Report("Joint probability")
    tests = [{"Burglary": False, "Earthquake": False, "Alarm": True, "JohnCalls": True, "MaryCalls": True},
             {"Burglary": True, "Earthquake": False, "Alarm": True, "JohnCalls": False, "MaryCalls": True}]
    for a in tests:
        ok, got = _run(report, lambda: joint_probability(BayesNet(), a))
        if not ok:
            return report.show()
        want = _REF["joint_probability"](BayesNet(), a)
        text = ", ".join(("" if v else "¬") + k[0].lower() for k, v in a.items())
        if not isinstance(got, (int, float)) or abs(got - want) > 1e-12:
            report.fail(f"P({text}) should be {want:.8f}, you got {_esc(got)}. Multiply P(xi | parents) for <b>every</b> variable, "
                        "with <code>bn.p(var, assignment[var], assignment)</code>.")
            return report.show()
        report.ok(f"P({text}) = {got:.8f}")
    report.show()


@_quiet
def check_enumeration(enumeration_ask):
    """Three questions to the network. Animates the sum of your first answer term by term."""
    report = _Report("Inference by enumeration")
    tests = [("Burglary", {"JohnCalls": True, "MaryCalls": True}), ("Alarm", {"Earthquake": True}),
             ("Earthquake", {"Burglary": True, "Alarm": True})]
    shown = None
    for X, e in tests:
        log = []
        original = _with_spy(enumeration_ask, "joint_probability", log)
        if original is None:
            report.missing("Write and run <code>joint_probability</code> first: enumeration_ask calls it.")
            return report.show()
        try:
            ok, got = _run(report, lambda: enumeration_ask(BayesNet(), X, e))
        finally:
            _restore(enumeration_ask, "joint_probability", original)
        if not ok:
            return report.show()
        want = _REF["enumeration_ask"](BayesNet(), X, e)
        text = f"P({X} | " + ", ".join(f"{k} = {v}" for k, v in e.items()) + ")"
        if shown is None:
            shown = (X, e, log, got)
        if not isinstance(got, dict) or set(got) != {True, False}:
            report.fail(f"{text}: return a dict with the keys True and False. You returned {_esc(repr(got)[:60])}.")
            break
        if abs(got[True] - want[True]) > 1e-6:
            total = got[True] + got[False]
            if abs(total - 1) > 1e-6:
                why = f"Your two numbers add up to {total:.6f}, not 1: normalise, divide both by their sum."
            elif len(log) < 2 ** (len(BayesNet().variables) - len(e)):
                why = "Sum the joint probability over <b>all</b> values of the hidden variables, for X = True and for X = False."
            else:
                why = "Each term must contain the evidence, the value of X and one combination of the hidden variables."
            report.fail(f"{text}: you got {got[True]:.4f} for True, but it is {want[True]:.4f}. {why}")
            shown = (X, e, log, got)
            break
        report.ok(f"{text} = {got[True]:.4f}, from {len(log)} terms of the joint distribution.")
    report.show()
    if shown:
        X, e, log, got = shown
        hidden = [v for v in BayesNet().variables if v != X and v not in e]
        cols = "".join(f"<th>{h}</th>" for h in hidden)
        frames, sums = [], {True: 0.0, False: 0.0}
        for k in range(len(log) + 2):
            rows = []
            sums = {True: 0.0, False: 0.0}
            for i, ((bn, a), p) in enumerate(log[:k]):
                sums[a[X]] += p
                rows.append(f"<tr class='{'now' if i == k - 1 else ''}'><td><b>{'T' if a[X] else 'F'}</b></td>" +
                            "".join(f"<td>{'T' if a[h] else 'F'}</td>" for h in hidden) + f"<td>{p:.6f}</td></tr>")
            table = f"<table class='c3t'><tr><th>{X}</th>{cols}<th>P(all variables)</th></tr>{''.join(rows)}</table>"
            s = (f"<p>Σ for {X} = T: <b>{sums[True]:.6f}</b> · Σ for {X} = F: <b>{sums[False]:.6f}</b></p>")
            if k == len(log) + 1 and sums[True] + sums[False] > 0:
                t = sums[True] + sums[False]
                s += f"<p>α = 1 / {t:.6f} → P({X} = T | e) = <b>{sums[True] / t:.4f}</b>, P({X} = F | e) = <b>{sums[False] / t:.4f}</b></p>"
                info = "Normalise: divide both sums by their total."
            elif k == 0:
                info = "Press <b>Play</b>. Every row is one call of your joint_probability."
            else:
                info = f"Term {min(k, len(log))} of {len(log)}"
            frames.append({"html": table + s, "info": info})
        _player({"view": "frames", "title": f"P({X} | {', '.join(e)}): what your code summed", "frames": frames, "speed": "normal"})
