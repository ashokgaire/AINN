"""Chapter 4: one "Algorithm and diagram" slide for every reasoning method.

Each slide has a drawing of a small worked example, the method as numbered steps (the form students write in
the exam), a trace table and a player (Reset, Back, Next, Play) that redraws the example after every step and
lights up the step and the row of the trace. Every trace is computed with chapter4_steps.py and compared with the
printed table, so the slide and the calculation can not disagree.
"""

from html import escape

from chapter2_deck import note
from chapter4_steps import (BLUE, BLUE_BG, INK, LINE, NO, NO_BG, NOW, NOW_BG, SOFT, TF, UNK, UNK_BG, YES, YES_BG,
                            algo_player, arrow, body, chip, clause, clauses, cnf_trace, cshow, ev, formula_tree_svg,
                            forward_chain, frame, letters, line, lshow, parse, pulse, rect, resolution_chain_svg, resolve,
                            show, svg, t, theta_show, tshow, tw, unify_trace, worlds)


def _r(x, d=3):
    """Round for the slide: 0.18 stays 0.18, 0.69230 becomes 0.692."""
    return f"{round(x, d):.{d}f}".rstrip("0").rstrip(".") if x else "0"


# ================================================================ 1. truth-table entailment
def worlds_svg(names, kb, queries, states, cur=None, cols=4, note_text=""):
    """Every world as a card. states[i] is None (not checked yet) or True (checked).
    kb and queries: [(text, formula)]."""
    w, gap = 222, 12
    lines_n = len(kb) + 1 + len(queries)
    h = 70 + 22 * lines_n + 26
    rows = (2 ** len(names) + cols - 1) // cols
    top = 34 if note_text else 8
    out = [t(480, 22, note_text, 16, INK, 700)] if note_text else []
    for i, world in enumerate(worlds(names)):
        x = 18 + (i % cols) * (w + gap)
        y = top + (i // cols) * (h + gap)
        checked = states[i] is not None
        kb_true = all(ev(f, world) for _, f in kb)
        if not checked:
            fill, stroke, dash = "#fff", SOFT, "6 5"
        elif not kb_true:
            fill, stroke, dash = UNK_BG, "#b9c6d2", ""
        elif all(ev(f, world) for _, f in queries):
            fill, stroke, dash = YES_BG, YES, ""
        else:
            fill, stroke, dash = NO_BG, NO, ""
        out.append(rect(x, y, w, h, fill, stroke, 12, 2.5, dash))
        out.append(t(x + 12, y + 24, f"World {i + 1}", 16, INK, 800, "start"))
        for j, n in enumerate(names):
            cx = x + 106 + j * 40
            v = world[n]
            out.append(rect(cx - 18, y + 8, 38, 24, YES_BG if v else NO_BG, YES if v else NO, 6, 1.5))
            out.append(t(cx + 1, y + 25, f"{n} {TF[v]}", 14, YES if v else NO, 800))
        yy = y + 58
        if checked:
            for text, f in kb:
                v = ev(f, world)
                out.append(t(x + 14, yy, text, 15, INK if kb_true else (UNK if v else NO), 600 if v else 800, "start"))
                out.append(t(x + w - 16, yy, TF[v], 15, YES if v else NO, 800, "end"))
                yy += 22
            out.append(line(x + 10, yy - 14, x + w - 10, yy - 14, "#c5d0da", 1.5))
            out.append(t(x + 14, yy + 2, "KB", 15, INK, 800, "start"))
            out.append(t(x + w - 16, yy + 2, "true" if kb_true else "false: skip", 15, YES if kb_true else UNK, 800, "end"))
            yy += 24
            if kb_true:
                for text, f in queries:
                    v = ev(f, world)
                    out.append(t(x + 14, yy, f"query {text}", 15, INK if v else NO, 700, "start"))
                    out.append(t(x + w - 16, yy, TF[v], 15, YES if v else NO, 800, "end"))
                    yy += 22
                    if not v:
                        out.append(t(x + w / 2, y + h - 10, f"counterexample for {text}", 14, NO, 800))
        else:
            out.append(t(x + w / 2, y + h / 2 + 18, "not checked yet", 15, "#9aa8b5", 600))
        if cur == i:
            out.append(pulse(x, y, w, h))
    total_h = top + rows * (h + gap) + 4
    return svg(960, total_h, "Every possible world as a card. A card turns grey when the knowledge base is false in it, green when the query is true, red for a counterexample.", "".join(out))


TT_NAMES = ["R", "S", "W"]
TT_KB = [("R ∨ S", parse("R ∨ S")), ("R → W", parse("R → W")), ("S → W", parse("S → W"))]
TT_Q = [("W", parse("W"))]


def tt_slide():
    names, kb, q = TT_NAMES, TT_KB, TT_Q
    ws = list(worlds(names))
    rows, frames, states = [], [], [None] * len(ws)
    for i, w in enumerate(ws):
        vals = [TF[ev(f, w)] for _, f in kb]
        kb_true = all(ev(f, w) for _, f in kb)
        qv = ev(q[0][1], w)
        rows.append([str(i + 1), " ".join(TF[w[n]] for n in names), *vals,
                     "<strong>T</strong>" if kb_true else "F", (TF[qv] if kb_true else "–")])
        states[i] = True
        if kb_true:
            say = (f"World {i + 1}: R = {TF[w['R']]}, S = {TF[w['S']]}, W = {TF[w['W']]}. All three sentences are true, so this world is "
                   f"<b>possible</b>. Now check the query: W is <b>{TF[qv]}</b>. " + ("Good, no counterexample." if qv else "A counterexample!"))
            step = 3
        else:
            bad = next(text for text, f in kb if not ev(f, w))
            say = f"World {i + 1}: R = {TF[w['R']]}, S = {TF[w['S']]}, W = {TF[w['W']]}. The sentence <b>{bad}</b> is false here, so the knowledge base is false. This world is <b>not possible</b>: skip it. The query does not matter."
            step = 2
        frames.append(frame(worlds_svg(names, kb, q, list(states), i), say, step=step, trace=i))
    possible = [i + 1 for i, w in enumerate(ws) if all(ev(f, w) for _, f in kb)]
    assert possible == [1, 3, 5] and all(ws[i - 1]["W"] for i in possible)
    frames.append(frame(worlds_svg(names, kb, q, list(states), None, note_text="KB ⊨ W: W is true in all 3 possible worlds"),
                        "All 8 worlds are checked. The knowledge base is true in worlds 1, 3 and 5, and W is true in all of them. "
                        "<b>KB ⊨ W.</b> No inference rule could fire here, because we never knew R or S alone. The table does not need that.", step=4))
    fig = worlds_svg(names, kb, q, [None] * 8)
    steps = [
        "List the letters of the knowledge base and of the query α. With n letters there are 2<sup>n</sup> worlds.",
        "Take the next world: one row of the truth table.",
        "Evaluate every sentence of the KB in this world. If one of them is false, the world is <strong>not possible</strong>: skip it.",
        "If the KB is true in it, evaluate α. If α is false, stop: <strong>KB does not entail α</strong>, and this world is the counterexample.",
        "If no world is left, return <strong>KB ⊨ α</strong>: α is true in every world in which the KB is true.",
    ]
    b = body(
        "Does the knowledge base <strong>entail</strong> the query? Check every possible world. Here R = it rains, S = the sprinkler is on, W = the ground is wet. "
        "KB: <code>R ∨ S</code>, <code>R → W</code>, <code>S → W</code>. Query: <code>W</code>.",
        fig, algo_player("tt", frames), steps, ["World", "R S W", "R ∨ S", "R → W", "S → W", "KB", "W"], rows,
        '<div class="c2-callout tip"><strong>Sound and complete, but slow.</strong> Model checking never gives a wrong answer and never misses one. '
        'The price is 2<sup>n</sup> worlds: 3 letters give 8 rows, 30 letters more than a billion.</div>')
    return ("§4.1.2 Truth-table entailment • Algorithm and diagram", b, note(
        "This is the method of Simulation 2, written as an algorithm. We want to know whether the knowledge base entails W. So we look at every world, one by one.\n\nThe first world: everything true. All three sentences are true, so the world is possible, and W is true. Good. The second world: R and S true, W false. R arrow W is broken. This world is impossible, and we skip it. We do not even look at W.\n\nAt the end three worlds are possible: 1, 3 and 5. W is true in all three. So the knowledge base entails W.\n\nPlease notice one thing. Modus ponens could not do this. We never knew that it rains, and we never knew that the sprinkler is on. We only knew that one of them is true. The truth table does not care. It is a complete method.",
        "Hardware engineers check small circuits exactly like this. For large ones they use SAT solvers, which skip most rows in a clever way, but the question is the same.",
        "Checking every door of a corridor: slow, but you can be sure that you did not miss one.",
        "We stop at the first counterexample. Why can we stop there?",
        "One possible world in which α is false is enough to show that α does not follow. To show that it follows, we must check all possible worlds.",
        "The query must be true in every row of the table. No: only in the rows where the KB is true. The other rows are not possible worlds.",
        "Now it is your turn, with pen and paper.",
        moves=["Press Next for worlds 1 and 2, and let the class call “possible” or “skip” before each click.", "Before world 8, ask: why is R ∨ S the sentence that breaks?"],
    ), "k4-alg-tt")


# ================================================================ 2. unification
def unify_svg(a, b, log, upto, verdict=None):
    """The two atoms in two rows of boxes, one column per argument. upto = number of log entries done."""
    from chapter4_steps import term
    ta, tb = term(a), term(b)
    cols = [(ta[0], tb[0])] + [(tshow(x), tshow(y)) for x, y in zip(ta[1], tb[1])]
    widths = [max(tw(l, 19), tw(r, 19)) + 34 for l, r in cols]
    gap = 46
    total = sum(widths) + gap * (len(cols) - 1)
    x = (960 - total) / 2
    xs = []
    for w in widths:
        xs.append(x + w / 2)
        x += w + gap
    y1, y2 = 70, 190
    done = log[:upto]
    cur = log[upto - 1] if upto else None
    state = {}
    for e in done:
        state[e[0] + 1] = e[5]
    out = [t(xs[0] - widths[0] / 2 - 18, y1 + 6, "atom 1", 15, UNK, 700, "end"), t(xs[0] - widths[0] / 2 - 18, y2 + 6, "atom 2", 15, UNK, 700, "end")]
    for k, ((l, r), cx, w) in enumerate(zip(cols, xs, widths)):
        st = state.get(k)
        fill, stroke = ("#fff", "#7d93a8") if st is None else ((YES_BG, YES) if st else (NO_BG, NO))
        if k == 0:
            fill = fill if st is not None else BLUE_BG
            stroke = stroke if st is not None else BLUE
        for y, text in ((y1, l), (y2, r)):
            out.append(rect(cx - w / 2, y - 22, w, 44, fill, stroke, 10, 2.5))
            out.append(t(cx, y + 7, text, 19, INK, 800))
        if k == 0:
            for y in (y1, y2):
                out.append(t(cx + w / 2 + gap / 2, y + 8, "(", 24, UNK, 600))
        elif k < len(cols) - 1:
            for y in (y1, y2):
                out.append(t(cx + w / 2 + gap / 2, y + 8, ",", 24, UNK, 600))
        else:
            for y in (y1, y2):
                out.append(t(cx + w / 2 + 14, y + 8, ")", 24, UNK, 600))
        mark = "" if st is None else ("✓" if st else "✗")
        out.append(line(cx, y1 + 24, cx, y2 - 24, YES if st else (NO if st is False else SOFT), 3, "" if st is not None else "5 5"))
        if mark:
            out.append(f'<circle cx="{cx:g}" cy="{(y1 + y2) / 2:g}" r="15" fill="#fff" stroke="{YES if st else NO}" stroke-width="2.5"/>')
            out.append(t(cx, (y1 + y2) / 2 + 7, mark, 18, YES if st else NO, 800))
        if cur and cur[0] + 1 == k:
            out.append(pulse(cx - w / 2, y1 - 22, w, y2 - y1 + 44))
    yb = 262
    if cur:
        out.append(t(480, yb, f"compare  {cur[1]}  with  {cur[2]}  →  {cur[3]}", 17, NOW if cur[5] else NO, 800))
    th = cur[4] if cur else "{ }"
    out.append(rect(230, yb + 18, 500, 44, NOW_BG if verdict is None else (YES_BG if verdict else NO_BG),
                    NOW if verdict is None else (YES if verdict else NO), 12, 2.5))
    out.append(t(480, yb + 47, ("θ = " + th) if verdict is not False else "failure: no unifier", 19, INK, 800))
    return svg(960, 340, f"Unify {a} with {b}: one column per argument.", "".join(out))


def unify_step_of(action):
    if action.startswith("same predicate") or action.startswith("different predicate"):
        return 0
    if action.startswith("already"):
        return 2
    if action.startswith("bind"):
        return 3
    if action.startswith("same function"):
        return 4
    return 5


UNI_A, UNI_B = "Knows(Asha, x)", "Knows(y, Mother(y))"


def unify_slide():
    th, log = unify_trace(UNI_A, UNI_B)
    assert theta_show(th) == "{y/Asha, x/Mother(Asha)}"
    rows, frames = [], []
    for i, e in enumerate(log):
        pair = "names: Knows, Knows" if e[0] < 0 else f"{e[1]}  ·  {e[2]}"
        rows.append([str(i + 1), pair, e[3], e[4]])
        say = {0: "Both atoms use the predicate <b>Knows</b> with 2 arguments. So we may compare them argument by argument.",
               1: "Pair 1: <b>Asha</b> and <b>y</b>. y is a variable, Asha a constant. Bind <b>y/Asha</b>.",
               2: "Pair 2: apply θ first. Mother(y) becomes <b>Mother(Asha)</b>. Now x is a variable and does not occur inside Mother(Asha). Bind <b>x/Mother(Asha)</b>."}[i]
        frames.append(frame(unify_svg(UNI_A, UNI_B, log, i + 1), say, step=unify_step_of(e[3]), trace=i))
    frames.append(frame(unify_svg(UNI_A, UNI_B, log, len(log), True),
                        "All pairs agree. <b>θ = {y/Asha, x/Mother(Asha)}</b>. With θ both atoms become the same sentence: <b>Knows(Asha, Mother(Asha))</b>. Asha knows her mother.", step=6))
    more = []
    for a, bb, note_text in [("Knows(Asha, x)", "Knows(x, Bibek)", "x can not be Asha and Bibek. Rename the variable of the second sentence first:"),
                             ("Knows(Asha, x)", "Knows(z, Bibek)", "after renaming (standardising apart)"),
                             ("Knows(x, Mother(x))", "Knows(y, y)", "y would have to contain itself")]:
        th2, _ = unify_trace(a, bb)
        theta_cell = escape(theta_show(th2)) if th2 is not None else '<span class="c2-bad">fail</span>'
        more.append(f"<tr><td><code>{a}</code></td><td><code>{bb}</code></td><td>{theta_cell}</td><td>{note_text}</td></tr>")
    steps = [
        "If the predicate names differ, or the number of arguments differs: <strong>fail</strong>.",
        "Take the next pair of arguments, from left to right. <strong>Apply θ</strong> (found so far) to both.",
        "If the two terms are equal, go on with the next pair.",
        "If one is a <strong>variable</strong> v and the other a term t without v inside: add <strong>v/t</strong> to θ.",
        "If both are the same <strong>function</strong>, such as Mother(…) and Mother(…): unify their arguments in the same way.",
        "Otherwise <strong>fail</strong>: two different constants, or v occurs inside t (the occurs check).",
        "When all pairs agree, return θ: the <strong>most general unifier</strong>.",
    ]
    extra = ('<h3>Three more pairs</h3><div class="table-wrap k4-fit"><table class="k4-roomy"><thead><tr><th>Atom 1</th><th>Atom 2</th><th>Unifier</th><th>Why</th></tr></thead><tbody>'
             + "".join(more) + "</tbody></table></div>")
    b = body(
        "<strong>Unification</strong> finds a substitution θ that makes two atoms equal. Every rule with variables needs it: the lab door used it for {x / Asha}. "
        f"Unify <code>{UNI_A}</code> with <code>{UNI_B}</code>.",
        unify_svg(UNI_A, UNI_B, log, 0), algo_player("unify", frames), steps, ["Step", "Pair (θ applied)", "Action", "θ after it"], rows, extra)
    return ("§4.1.3 Unification • Algorithm and diagram", b, note(
        "At the lab door the rule said: if x passed and x is enrolled. The machine had to find out that x is Asha. This search for a substitution is called unification, and here is the algorithm.\n\nWe write the two atoms one above the other. First the names: both are Knows, both have two arguments. Then we go pair by pair. Asha and y: y is a variable, so y becomes Asha. Now the important part: before we compare the second pair, we apply what we found. Mother of y is now Mother of Asha. x is a variable, so x becomes Mother of Asha. Done.\n\nLook at the table below. Knows(Asha, x) and Knows(x, Bibek) do not unify, because x would have to be Asha and Bibek. But these are two different sentences, and their x has nothing to do with each other. So we rename first. This is called standardising apart.\n\nThe last line is the occurs check. y would have to be equal to Mother of y. That is an infinite term, so we fail.",
        "Type inference in Haskell and OCaml is unification of types: a list of a must be equal to a list of Int, so a is Int.",
        "Filling a form from a template: the fixed words must match, and the empty fields take whatever stands there.",
        "Unify P(x, f(x)) with P(f(y), z). What is θ?",
        "{x/f(y), z/f(f(y))}. First x becomes f(y). Then f(x) becomes f(f(y)), and z takes it.",
        "Two variables with the same name in two sentences must be the same object. They are not: each sentence has its own variables, so rename them first.",
        "Now it is your turn, with pen and paper.",
        moves=["Cover the θ column. Let the class say each binding before you press Next.", "Do the three extra pairs on the board."],
    ), "k4-alg-unify")


# ================================================================ 3. forward chaining
def fc_svg(facts, rules, rounds, upto, cur=None, foot="", query=None):
    """Known facts on the left (given = white, derived = green, the newest = amber); rules on the right."""
    shown = [f for r in rounds for f in r][:upto]
    derived = {f[2]: i for i, f in enumerate(shown)}
    all_facts = list(facts) + [f[2] for f in shown]
    out = [t(240, 28, "Known facts", 18, INK, 800), t(730, 28, "Rules", 18, INK, 800)]
    colw, rowh = 228, 40
    rows_n = (len(facts) + sum(len(r) for r in rounds) + 1) // 2
    for i, f in enumerate(all_facts):
        x = 18 + (i % 2) * (colw + 8) + colw / 2
        y = 62 + (i // 2) * rowh
        if f in derived:
            k = derived[f]
            newest = k == upto - 1
            fill, stroke = (NOW_BG, NOW) if newest else (YES_BG, YES)
        else:
            fill, stroke = "#fff", "#7d93a8"
        if query and f == query:
            fill, stroke = YES_BG, YES
        out.append(rect(x - colw / 2, y - 16, colw, 32, fill, stroke, 16, 2.5))
        out.append(t(x, y + 6, f, min(15, (colw - 18) / (len(f) * 0.56)), INK, 700))
        if f in derived:
            rn = next(r for r, rr in enumerate(rounds) if any(z[2] == f for z in rr)) + 1
            out.append(f'<circle cx="{x + colw / 2 - 4:g}" cy="{y - 14:g}" r="11" fill="{YES}"/>')
            out.append(t(x + colw / 2 - 4, y - 9, f"r{rn}", 11, "#fff", 800))
    cur_rule = shown[-1][0] if (upto and cur is None) else cur
    ry = 50
    for name, prem, concl in rules:
        w, hh = 468, 80
        firing = name == cur_rule and upto > 0
        out.append(rect(492, ry, w, hh, NOW_BG if firing else "#fff", NOW if firing else "#7d93a8", 12, 2.5))
        out.append(t(506, ry + 26, name, 16, NOW if firing else BLUE, 800, "start"))
        for j, (word, text) in enumerate((("IF", " ∧ ".join(prem)), ("THEN", concl))):
            out.append(t(546, ry + 24 + 22 * j, word, 12, UNK, 800, "start"))
            out.append(t(588, ry + 26 + 22 * j, text, min(15, (w - 106) / (len(text) * 0.56)), INK, 700, "start"))
        if firing and upto:
            out.append(t(588, ry + 70, f"fires with {shown[-1][1]}", 14, NOW, 800, "start"))
        ry += hh + 10
    h = max(62 + rows_n * rowh, ry) + 40
    if foot:
        out.append(t(480, h - 14, foot, 16, INK, 800))
    return svg(960, h, "Forward chaining: the known facts on the left, the rules on the right.", "".join(out))


FC_FACTS = ["Member(Asha)", "Member(Bibek)", "Paid(Asha)", "Teacher(Dipa)", "Available(Book1)"]
FC_RULES = [("R1", ["Member(x)", "Paid(x)"], "Active(x)"),
            ("R2", ["Teacher(x)"], "Active(x)"),
            ("R3", ["Active(x)", "Available(b)"], "MayBorrow(x, b)")]


def fc_slide():
    rounds, known = forward_chain(FC_FACTS, FC_RULES)
    expect = [[("R1", "{x/Asha}", "Active(Asha)"), ("R2", "{x/Dipa}", "Active(Dipa)")],
              [("R3", "{x/Asha, b/Book1}", "MayBorrow(Asha, Book1)"), ("R3", "{x/Dipa, b/Book1}", "MayBorrow(Dipa, Book1)")]]
    assert rounds == expect, rounds
    rows, frames, k = [], [], 0
    says = ["Round 1. R1 needs Member(x) and Paid(x) with the <b>same</b> x. Asha has both: θ = {x/Asha}. New fact <b>Active(Asha)</b>. Bibek is a member, but has not paid: no match.",
            "Still round 1. R2 needs Teacher(x). Dipa: θ = {x/Dipa}. New fact <b>Active(Dipa)</b>. R3 can not fire yet: in this round, Active facts were not known at the start.",
            "Round 2. R3 needs Active(x) and Available(b). Active(Asha) and Available(Book1): θ = {x/Asha, b/Book1}. New fact <b>MayBorrow(Asha, Book1)</b>.",
            "Still round 2. The same rule with Active(Dipa): <b>MayBorrow(Dipa, Book1)</b>. One conclusion fed the next rule: this is a chain."]
    for r, firing in enumerate(rounds):
        for name, th, new in firing:
            rows.append([str(r + 1), name, th, new])
            k += 1
            frames.append(frame(fc_svg(FC_FACTS, FC_RULES, rounds, k), says[k - 1], step=2, trace=k - 1))
    rows.append(["3", "–", "–", "nothing new: stop"])
    frames.append(frame(fc_svg(FC_FACTS, FC_RULES, rounds, k, cur="none", foot="Round 3: no rule adds a new fact. Fixed point: stop."),
                        "Round 3. Every rule is tried again, but each match gives a fact that is already known. Nothing is new, so we <b>stop</b>. Everything that follows from these rules is now on the left.", step=4, trace=k))
    assert "MayBorrow(Bibek, Book1)" not in [tshow(f) for f in known]
    frames.append(frame(fc_svg(FC_FACTS, FC_RULES, rounds, k, cur="none", foot="MayBorrow(Asha, Book1): yes · MayBorrow(Bibek, Book1): not derived = unknown"),
                        "Now we answer questions. <b>MayBorrow(Asha, Book1)</b> is on the list: yes, and the trace is the proof. <b>MayBorrow(Bibek, Book1)</b> is not there. Under the open world this means <b>unknown</b>, not no: perhaps Bibek paid and nobody told us.", step=5))
    steps = [
        "Start with the given facts as the <strong>known</strong> set.",
        "Start a <strong>round</strong>. For each rule, find every θ that makes <strong>all</strong> its premises equal to known facts (unification).",
        "Apply θ to the conclusion. If this fact is <strong>new</strong>, add it, and write down the rule and θ: this is the proof.",
        "If the round added at least one fact, start the next round (step 2).",
        "If a round adds nothing, <strong>stop</strong>: a fixed point. Every fact that follows from the rules is now known.",
        "Answer the question: found means <strong>yes</strong>. Not found means <strong>not derived</strong>: unknown in an open world, no only in a closed world.",
    ]
    b = body(
        "<strong>Forward chaining</strong> starts from the facts and fires every rule that matches, round after round, until nothing new appears. "
        "A small library: who may borrow Book1?",
        fc_svg(FC_FACTS, FC_RULES, rounds, 0), algo_player("fc", frames), steps, ["Round", "Rule", "θ", "New fact"], rows,
        '<div class="c2-callout tip"><strong>Sound, and complete for rules of this form</strong> (definite clauses: a list of conditions joined by ∧, and one conclusion). '
        'It derives everything that follows, also facts that nobody asked for. Chapter 5 adds <em>backward</em> chaining, which starts from the question.</div>')
    return ("§4.1.3 Forward chaining • Algorithm and diagram", b, note(
        "Simulation 4 fired rules at the lab door. Here is the algorithm behind it, on a new example: a small library.\n\nWe work in rounds. In each round, every rule looks at the facts that are known at the start of the round. R1 needs a member who has paid, and both premises need the same x. Asha fits. Bibek is a member, but there is no Paid(Bibek), so he does not fit. R2 makes Dipa active, because she is a teacher.\n\nIn round 2 the new facts are used. Active(Asha) and an available book: Asha may borrow it. The same for Dipa. In round 3 nothing new appears, and we stop.\n\nNow the question about Bibek. It is not on the list. In an open world we say: not derived, unknown. Perhaps he paid, and the cashier did not tell the system.",
        "Business rule engines in banks and insurance companies run like this. A new fact, such as a payment, triggers all rules that can use it.",
        "Dominoes: each falling stone can push the next ones, until no stone moves any more.",
        "We add the fact Paid(Bibek). How many rounds do we need now, and which new facts appear?",
        "Still two rounds with new facts. Round 1 adds Active(Bibek) as well, and round 2 adds MayBorrow(Bibek, Book1).",
        "Forward chaining only answers the question that was asked. It derives everything it can, also facts that nobody needs.",
        "Now it is your turn, with pen and paper.",
        moves=["Before each Next, let the class find the next θ.", "At the end ask about Bibek: yes, no or unknown?"],
    ), "k4-alg-fc")


# ================================================================ 4. clause form
CNF_EXAMPLE = "(A ∧ B) ↔ C"


def clause_boxes_svg(cl, head, height):
    out = [t(480, 30, head, 21, INK, 800), t(480, 58, "each clause is a set of literals joined by ∨", 15, UNK, 600)]
    texts = ["{" + ", ".join(c) + "}" for c in cl]
    widths = [tw(x, 20) + 34 for x in texts]
    total = sum(widths) + 24 * (len(texts) - 1)
    x = (960 - total) / 2
    for i, (txt, w) in enumerate(zip(texts, widths)):
        out.append(rect(x, 110, w, 52, YES_BG, YES, 12, 2.5))
        out.append(t(x + w / 2, 144, txt, 20, INK, 800))
        out.append(t(x + w / 2, 190, f"clause {i + 1}", 15, UNK, 700))
        x += w + 24
    return svg(960, height, "The clauses.", "".join(out))


def cnf_slide():
    f0, trace = cnf_trace(CNF_EXAMPLE)
    expect = ["((A ∧ B) → C) ∧ (C → (A ∧ B))", "(¬(A ∧ B) ∨ C) ∧ (¬C ∨ (A ∧ B))", "(¬A ∨ ¬B ∨ C) ∧ (¬C ∨ (A ∧ B))", "(¬A ∨ ¬B ∨ C) ∧ (¬C ∨ A) ∧ (¬C ∨ B)"]
    assert [show(g) for _, _, g, _ in trace] == expect
    cl = clauses(trace[-1][2])
    assert cl == [["¬A", "¬B", "C"], ["¬C", "A"], ["¬C", "B"]]
    levels = max(_depth(f0), *(_depth(g) for _, _, g, _ in trace))
    from chapter4_steps import formula_tree_svg as fts
    height = 92 + 74 * (levels - 1) + 50
    rows = [["0", "the sentence", show(f0)]]
    frames = []
    says = ["<b>Remove ↔.</b> A ↔ B means: A → B and B → A. The red ↔ at the top becomes ∧ with two red arrows below it.",
            "<b>Remove →.</b> Each A → B becomes ¬A ∨ B. Now there are no red nodes. The amber ¬ still stands above a whole part, ¬(A ∧ B).",
            "<b>Move ¬ inwards.</b> De Morgan: ¬(A ∧ B) becomes ¬A ∨ ¬B. Now ¬ stands only on letters. The left part ∨ joins with the ∨ above it into one clause: ¬A ∨ ¬B ∨ C.",
            "<b>Distribute ∨ over ∧.</b> On the right, a blue ∧ is still below a green ∨: ¬C ∨ (A ∧ B) becomes (¬C ∨ A) ∧ (¬C ∨ B). Now every ∧ is above every ∨: this is CNF."]
    for k, (name, rule, g, changed) in enumerate(trace):
        rows.append([str(k + 1), name, show(g)])
        frames.append(frame(fts(g, show(g), f"after step {k + 1}: {name.lower()}", levels=levels), says[k], step=k, trace=k + 1))
    rows.append(["5", "write the clauses", "  ".join("{" + ", ".join(c) + "}" for c in cl)])
    frames.append(frame(clause_boxes_svg(cl, "3 clauses", height),
                        "<b>Write the clauses.</b> Each part of the top ∧ is one clause: {¬A, ¬B, C}, {¬C, A} and {¬C, B}. The program checked all 8 worlds after every step: the meaning never changed.", step=4, trace=5))
    steps = [
        "<strong>Remove ↔</strong>: A ↔ B becomes (A → B) ∧ (B → A).",
        "<strong>Remove →</strong>: A → B becomes ¬A ∨ B.",
        "<strong>Move ¬ inwards</strong> until it stands on a letter: ¬(A ∧ B) = ¬A ∨ ¬B, ¬(A ∨ B) = ¬A ∧ ¬B, ¬¬A = A.",
        "<strong>Distribute ∨ over ∧</strong>: A ∨ (B ∧ C) = (A ∨ B) ∧ (A ∨ C). Repeat until no ∧ stands below an ∨.",
        "Each part of the top-level ∧ is one <strong>clause</strong>. Write it as a set of literals.",
    ]
    b = body(
        "Resolution needs every sentence in <strong>conjunctive normal form</strong> (CNF): clauses joined by ∧. Convert <code>(A ∧ B) ↔ C</code>: "
        "“the lab is open (C) exactly when a teacher is in (A) and it is a weekday (B)”.",
        fts(f0, show(f0), "the sentence as a tree", levels=levels), algo_player("cnf", frames,
            "Press <b>Next step</b>. Watch the colours: <b style='color:#b53a25'>red</b> arrows must go, an <b style='color:#b46a08'>amber</b> ¬ must sink to a letter, and at the end every <b style='color:#1f63ad'>blue ∧</b> is above every <b style='color:#11785a'>green ∨</b>."),
        steps, ["Step", "Rule", "The sentence after it"], rows,
        '<div class="c2-callout tip"><strong>The shape of CNF in the tree:</strong> ∧ at the top, ∨ in the middle, letters with or without ¬ at the bottom. In predicate logic two steps come before step 3 and 4: rename the variables apart, and remove ∃ with a new name (Skolem). ∀ is then simply dropped.</div>')
    return ("§4.1.3 Conversion to clause form • Algorithm and diagram", b, note(
        "This slide is the clause form simulation written as an exam algorithm. Always the same four steps, always in this order.\n\nThe tree helps you to see what each step does. The red nodes are the arrows. Steps 1 and 2 remove them. The amber node is a not that stands above a bracket. Step 3 pushes it down until it sits on a letter. And step 4 lifts every and to the top.\n\nLet's go. Step 1: the double arrow becomes two arrows. Step 2: each arrow becomes not-or. Step 3: De Morgan inside the left part. Step 4: the right part has an and below an or, so we distribute.\n\nThree clauses. Read the second one aloud: not C or A. In words: if the lab is open, a teacher is in. That is exactly half of the original promise.",
        "SAT solvers and the clause files of package managers use exactly this form. Every check of a configuration starts with this conversion.",
        "Sorting the washing before the machine: different shapes go in, but everything must leave in the same form.",
        "Convert ¬(A ∨ B) → C. How many clauses?",
        "One: A ∨ B ∨ C. Remove the arrow: ¬¬(A ∨ B) ∨ C. The double not disappears.",
        "In step 3, ¬(A ∧ B) becomes ¬A ∧ ¬B. No: and turns into or. De Morgan always switches the connective.",
        "Now it is your turn, with pen and paper.",
        moves=["Before each step, let a student say which rule will be used.", "Ask a student to translate clause 2 back into words."],
    ), "k4-alg-cnf")


def _depth(f):
    from chapter4_steps import _tree

    def d(n):
        return 1 + max((d(k) for k in n["kids"]), default=0)
    return d(_tree(f))


# ================================================================ 5. resolution refutation
RES_KB = [("¬Rain ∨ Wet", "Rain → Wet"), ("¬Wet ∨ ¬Planned ∨ Cancelled", "Wet ∧ Planned → Cancelled"), ("Rain", "Rain"), ("Planned", "Planned")]
RES_GOAL = "Cancelled"
RES_PLAN = [(5, 2), (6, 4), (7, 1), (8, 3)]   # each step: the last result with a clause of the KB


def run_chain(clause_texts, plan):
    """Run a linear resolution proof. clause_texts are numbered from 1. Returns the chain for the drawing
    and the rows of the trace: (number, clause, from)."""
    cl = {i + 1: clause(c) for i, c in enumerate(clause_texts)}
    chain, rows = [], []
    n = len(clause_texts)
    for a, b in plan:
        res, th, la, lb = resolve(cl[a], cl[b])
        n += 1
        cl[n] = res
        th_text = theta_show(th) if th else ""
        chain.append((cshow(cl[a]), cshow(cl[b]), cshow(res), th_text, (lshow(la), lshow(lb))))
        rows.append((n, cshow(res), f"{a}, {b}" + (f"  {th_text}" if th_text else "")))
    return chain, rows


def res_slide():
    texts = [c for c, _ in RES_KB] + ["¬" + RES_GOAL]
    chain, rrows = run_chain(texts, RES_PLAN)
    assert [r[1] for r in rrows] == ["¬Wet ∨ ¬Planned", "¬Wet", "¬Rain", "□"], rrows
    rows = [[str(i + 1), c, f"KB: {s}"] for i, (c, s) in enumerate(RES_KB)] + [["5", "¬Cancelled", "denied goal"]]
    rows += [[str(n), c, f] for n, c, f in rrows]
    frames = [frame(resolution_chain_svg(chain, 0), "Steps 1 and 2. The four sentences of the KB are already in clause form: clauses 1 to 4. We <b>deny the goal</b> and add clause 5: <b>¬Cancelled</b>. If this leads to a contradiction, Cancelled must be true.", step=1, trace=4)]
    says = ["Clauses 5 and 2: <b>¬Cancelled</b> and <b>Cancelled</b> are a complementary pair. Cancel them; the rest of both clauses stays: <b>¬Wet ∨ ¬Planned</b> (clause 6).",
            "Clauses 6 and 4: <b>¬Planned</b> and <b>Planned</b> cancel. Left: <b>¬Wet</b> (clause 7).",
            "Clauses 7 and 1: <b>¬Wet</b> and <b>Wet</b> cancel. Left: <b>¬Rain</b> (clause 8).",
            "Clauses 8 and 3: <b>¬Rain</b> and <b>Rain</b> cancel, and nothing is left: the <b>empty clause □</b>. A contradiction, so the denied goal is impossible: <b>Cancelled is proved</b>."]
    for k in range(len(chain)):
        frames.append(frame(resolution_chain_svg(chain, k + 1, k), says[k], step=4 if k == len(chain) - 1 else 3, trace=5 + k))
    steps = [
        "Write every sentence of the KB in <strong>clause form</strong>.",
        "<strong>Deny the goal</strong>: add ¬goal, also in clause form.",
        "Choose two clauses with a <strong>complementary pair</strong>: L in one, ¬L in the other. In predicate logic, L and L′ must unify; apply θ.",
        "The <strong>resolvent</strong> is everything that is left of both clauses. Add it as a new clause, with its two parents.",
        "If the resolvent is the <strong>empty clause □</strong>: contradiction, so the goal is proved. Stop.",
        "If no new clause can be made any more, the goal does <strong>not</strong> follow. Otherwise go to step 3.",
    ]
    b = body(
        "<strong>Resolution refutation</strong> proves a goal by contradiction, with one rule only. KB: <code>Rain → Wet</code>, <code>Wet ∧ Planned → Cancelled</code>, "
        "<code>Rain</code>, <code>Planned</code>. Goal: <code>Cancelled</code>.",
        resolution_chain_svg(chain, len(chain)), algo_player("res", frames), steps, ["No.", "Clause", "From"], rows,
        '<div class="c2-callout warn"><strong>One pair per step.</strong> If two clauses have two complementary pairs, such as P ∨ Q and ¬P ∨ ¬Q, do not cancel both. Each single resolvent (Q ∨ ¬Q or P ∨ ¬P) is always true and does not help.</div>')
    return ("§4.1.3 Resolution refutation • Algorithm and diagram", b, note(
        "This is Simulation 5 as an exam algorithm, and the drawing on the slide is the drawing that the exam expects: the proof as a tree.\n\nFirst everything in clause form. The rule with two conditions becomes one clause with three literals. Then the trick: we add the opposite of what we want, not Cancelled.\n\nNow we always take the newest clause and look for a partner with the opposite literal. Not Cancelled meets Cancelled. They cancel, and the rest stays: not Wet or not Planned. With Planned we lose not Planned. With rule 1 we lose not Wet, and we keep not Rain. And not Rain against Rain leaves nothing. The empty box. The assumption that the game is not cancelled is impossible.\n\nRead the tree from the bottom to the top, and you get a normal proof: it rains, so the ground is wet; it is wet and planned, so it is cancelled.",
        "Prolog answers every question in this way: it denies the question and searches for the empty clause.",
        "A detective says: suppose the butler is innocent. Then the butler was not in the kitchen. But the butler was in the kitchen. Contradiction.",
        "Which clauses would you resolve first if you started from Rain instead of from the denied goal?",
        "Rain with clause 1 gives Wet. Also correct, but without a goal you may produce many clauses that never reach the empty one. Starting from the denied goal keeps the search focused.",
        "The empty clause means that the knowledge base is empty. It means a contradiction: the clauses can not all be true together.",
        "Now it is your turn, with pen and paper.",
        moves=["Let the class find the partner of each new clause before you press Next.", "Read the finished tree from the bottom to the top as an ordinary proof."],
    ), "k4-alg-res")


# ================================================================ 6. Bayes' rule
def bayes_svg(prior, hit, false_alarm, show_stage, label_h="Rain", label_e="signal", unit="days", n=1000, prior2=None, post_text=""):
    """An area picture of n cases: the width is split by the prior, the height by the likelihoods.
    stage 1 prior, 2 likelihoods, 3 keep only the evidence, 4 posterior bar."""
    x0, y0, W, H = 40, 60, 560, 260
    wh = W * prior
    out = []
    out.append(t(x0 + W / 2, 30, f"{n} {unit}", 18, INK, 800))
    a = prior * n
    b = (1 - prior) * n
    if show_stage >= 1:
        out.append(rect(x0, y0, wh, H, BLUE_BG, BLUE, 4, 2))
        out.append(rect(x0 + wh, y0, W - wh, H, "#f6f8fa", "#9aa8b5", 4, 2))
        out.append(t(x0 + wh / 2, y0 + H + 24, f"{label_h}: {round(a)}", 16, BLUE, 800))
        out.append(t(x0 + wh + (W - wh) / 2, y0 + H + 24, f"not {label_h.lower()}: {round(b)}", 16, UNK, 800))
    if show_stage >= 2:
        hh = H * hit
        fh = H * false_alarm
        fade = show_stage >= 3
        out.append(rect(x0, y0 + H - hh, wh, hh, "#2f6fab", "#1f4f80", 3, 2))
        out.append(rect(x0 + wh, y0 + H - fh, W - wh, fh, "#e3a544", "#a96b0c", 3, 2))
        if fade:
            out.append(rect(x0, y0, wh, H - hh, "#ffffff", "none", 0, 0, opacity=.78))
            out.append(rect(x0 + wh, y0, W - wh, H - fh, "#ffffff", "none", 0, 0, opacity=.78))
        out.append(t(x0 + wh / 2, y0 + H - hh / 2 + 6, f"{round(a * hit)}", 18, "#fff", 800))
        out.append(t(x0 + wh + (W - wh) / 2, y0 + H - max(fh, 30) / 2 + 6 - (0 if fh > 30 else 22), f"{round(b * false_alarm)} false alarms", 16, "#7a4a06" if fh < 30 else "#fff", 800))
    if show_stage >= 4:
        bx, by, bw, bh = 680, y0, 70, H
        p = (prior * hit) / (prior * hit + (1 - prior) * false_alarm)
        out.append(t(bx + bw / 2, 30, f"only the {label_e}s", 16, INK, 800))
        out.append(rect(bx, by, bw, bh, "#e3a544", "#a96b0c", 4, 2))
        out.append(rect(bx, by + bh * (1 - p), bw, bh * p, "#2f6fab", "#1f4f80", 4, 2))
        out.append(t(bx + bw + 14, by + bh * (1 - p) + 22, f"{label_h}: {p * 100:.1f}%", 18, BLUE, 800, "start"))
        out.append(t(bx + bw + 14, by + 24, f"not: {(1 - p) * 100:.1f}%", 16, "#7a4a06", 800, "start"))
        if post_text:
            out.append(t(bx + bw / 2 + 60, by + bh + 24, post_text, 15, INK, 700))
    return svg(960, 360, "An area picture for Bayes' rule.", "".join(out))


def bayes_table(prior, hit, fa, h="Rain", e="Signal"):
    """The numbers of one update: (joint with H, joint without H, P(E), posterior)."""
    j1, j0 = hit * prior, fa * (1 - prior)
    pe = j1 + j0
    return j1, j0, pe, j1 / pe


def bayes_slide():
    p, hit, fa = 0.2, 0.9, 0.1
    j1, j0, pe, post = bayes_table(p, hit, fa)
    k1, k0, pe2, post2 = bayes_table(post, hit, fa)
    assert (_r(j1), _r(j0), _r(pe), _r(post)) == ("0.18", "0.08", "0.26", "0.692")
    assert (_r(k1), _r(k0), _r(pe2), _r(post2)) == ("0.623", "0.031", "0.654", "0.953")
    rows = [["1", "P(Rain), P(¬Rain)", "given; 1 − 0.2", "0.2, 0.8"],
            ["2", "P(Sig | Rain), P(Sig | ¬Rain)", "given (hit, false alarm)", "0.9, 0.1"],
            ["3", "P(Sig | Rain) · P(Rain)", "0.9 × 0.2", "0.18"],
            ["3", "P(Sig | ¬Rain) · P(¬Rain)", "0.1 × 0.8", "0.08"],
            ["4", "P(Sig)", "0.18 + 0.08", "0.26"],
            ["5", "P(Rain | Sig)", "0.18 ÷ 0.26", "<strong>0.692</strong>"],
            ["6", "second signal: new prior", "0.692", "0.692"],
            ["6", "products", "0.9 × 0.692, 0.1 × 0.308", "0.623, 0.031"],
            ["6", "P(Rain | Sig, Sig)", "0.623 ÷ 0.654", "<strong>0.953</strong>"]]
    fr = [
        (bayes_svg(p, hit, fa, 1), "<b>Step 1: the prior.</b> Of 1000 days, 200 are rainy (P(Rain) = 0.2) and 800 are dry (0.8). This is the belief before the sensor says anything.", 0, 0),
        (bayes_svg(p, hit, fa, 2), "<b>Step 2: the likelihoods.</b> On rainy days the sensor signals 90% of the time (dark blue). On dry days it still signals 10% of the time: the false alarms (orange).", 1, 1),
        (bayes_svg(p, hit, fa, 2), "<b>Step 3: multiply.</b> Rain and a signal: 0.9 × 0.2 = <b>0.18</b> (180 days). Dry and a signal: 0.1 × 0.8 = <b>0.08</b> (80 days). These are the only two ways to get a signal.", 2, 3),
        (bayes_svg(p, hit, fa, 3), "<b>Step 4: add.</b> P(Signal) = 0.18 + 0.08 = <b>0.26</b>. We keep only the 260 days with a signal; the rest fades out.", 3, 4),
        (bayes_svg(p, hit, fa, 4, post_text="180 of 260"), "<b>Step 5: divide.</b> P(Rain | Signal) = 0.18 ÷ 0.26 = <b>0.692</b>. Not 0.9: the 80 false alarms are a large part of all signals.", 4, 5),
        (bayes_svg(round(post, 3), hit, fa, 1, n=1000), "<b>Step 6: a second, independent signal.</b> The belief after the first signal is the new prior: 0.692. Draw the picture again with 692 rainy days.", 5, 6),
        (bayes_svg(round(post, 3), hit, fa, 4, post_text="623 of 654"), "Multiply: 0.9 × 0.692 = 0.623 and 0.1 × 0.308 = 0.031. Add: 0.654. Divide: <b>0.953</b>. Two independent signals make rain very likely.", 5, 8),
    ]
    frames = [frame(s, say, step=st, trace=tr) for s, say, st, tr in fr]
    steps = [
        "Write the <strong>prior</strong> P(H), and P(¬H) = 1 − P(H).",
        "Write the <strong>likelihoods</strong>: P(E | H), the hit rate, and P(E | ¬H), the false alarm rate.",
        "<strong>Multiply</strong>: P(E | H) · P(H) and P(E | ¬H) · P(¬H). These are the two ways to see E.",
        "<strong>Add</strong> them: P(E), the total probability of the evidence.",
        "<strong>Divide</strong>: P(H | E) = P(E | H) · P(H) ÷ P(E). This is the posterior.",
        "For another <strong>independent</strong> piece of evidence, the posterior becomes the new prior. Go to step 3.",
    ]
    b = body(
        "<strong>Bayes' rule</strong> updates a belief when evidence arrives. The rain sensor of Simulation 7: P(Rain) = 0.2, it signals on 90% of rainy days and on 10% of dry days. "
        "How likely is rain after one signal, and after two?",
        bayes_svg(p, hit, fa, 2), algo_player("bayes", frames), steps, ["Step", "Quantity", "Calculation", "Value"], rows,
        '<div class="c2-callout tip"><strong>Exam tip:</strong> write the counts for 1000 cases next to the formula: 180 rainy days with a signal, 80 dry days with a signal, so 180 of 260. The examiner sees that you understood, and you find your own mistakes.</div>')
    return ("§4.2.1 Bayes' rule update • Algorithm and diagram", b, note(
        "Simulation 7 showed this with 1000 squares. Now the same calculation as six steps, so that you can do it in the exam with any numbers.\n\nThe area picture is the key. The width is split by the prior: 200 rainy days, 800 dry ones. Inside each part, the sensor signals on some days. 180 rainy days with a signal, and 80 dry days with a signal. Now we look only at the days with a signal. 260 days. On 180 of them it rains: 69 percent.\n\nThen a second sensor signals. We do not start from 20 percent again. What we believe now, 69 percent, is the new prior. The same three operations give 95 percent. This works only if the second sensor makes its own mistakes, independent of the first one.",
        "A spam filter updates its belief word by word in exactly this way. Each word is one more piece of evidence.",
        "A detective who hears a second witness starts from what the first witness already made likely.",
        "The second sensor is broken and signals every day, rain or not. What is the belief after its signal?",
        "Still 0.692. Its hit rate and its false alarm rate are both 1, so multiplying changes nothing. A signal that comes always tells nothing.",
        "The posterior is the hit rate, 0.9. That forgets the false alarms and the prior. Here it is 0.692.",
        "Now it is your turn, with pen and paper.",
        moves=["Collect guesses before step 5.", "After step 5, ask for a guess for two signals, then play step 6."],
    ), "k4-alg-bayes")


# ================================================================ 7. enumeration in a Bayesian network
def net_svg(nodes, edges, hl=(), faded=(), panel=None, height=410):
    """nodes: {key: (label, x, y, [(row label, value text)], table x, table y)}. hl: {(node, row)} cells to light up."""
    out = []
    for a, b in edges:
        _, xa, ya, *_ = nodes[a]
        _, xb, yb, *_ = nodes[b]
        out.append(arrow(xa, ya + 24, xb + (xa - xb) * 0.12, yb - 26, "#5b7088", 3))
    for key, (label, x, y, rows, tx, ty) in nodes.items():
        fade = key in faded
        w = tw(label, 18) + 40
        out.append(rect(x - w / 2, y - 24, w, 48, UNK_BG if fade else "#fff", "#b9c6d2" if fade else "#4b6b8a", 24, 3, "6 5" if fade else ""))
        out.append(t(x, y + 7, label, 18, UNK if fade else INK, 800))
        rw = max(tw(r[0], 14) for r in rows) + 16
        vw = 62
        out.append(rect(tx, ty, rw + vw, 26 * len(rows), "#fff", "#c5d0da", 6, 1.5))
        for i, (rl, val) in enumerate(rows):
            yy = ty + 26 * i
            lit = (key, i) in hl
            if lit:
                out.append(rect(tx + 1, yy + 1, rw + vw - 2, 24, NOW_BG, NOW, 5, 2))
            out.append(t(tx + 8, yy + 18, rl, 14, UNK if fade else INK, 600, "start"))
            out.append(t(tx + rw + vw - 8, yy + 18, val, 15, NOW if lit else (UNK if fade else INK), 800, "end"))
    if panel:
        out.append(panel)
    return svg(960, height, "A Bayesian network with a small table at every node.", "".join(out))


def sums_panel(x, y, title, items, total=None, result=None, w=250):
    """A box with running sums: items = [(label, value text, colour)]."""
    h = 40 + 30 * len(items) + (34 if total else 0) + (34 if result else 0)
    out = [rect(x, y, w, h, "#fbfcfd", "#c5d0da", 10, 1.5), t(x + 12, y + 26, title, 16, INK, 800, "start")]
    yy = y + 56
    for label, val, colour in items:
        out.append(t(x + 12, yy, label, 15, colour, 700, "start"))
        out.append(t(x + w - 12, yy, val, 16, colour, 800, "end"))
        yy += 30
    if total:
        out.append(line(x + 10, yy - 20, x + w - 10, yy - 20, "#c5d0da", 1.5))
        out.append(t(x + 12, yy + 2, total[0], 15, INK, 700, "start"))
        out.append(t(x + w - 12, yy + 2, total[1], 16, INK, 800, "end"))
        yy += 34
    if result:
        out.append(t(x + 12, yy + 2, result[0], 16, YES, 800, "start"))
        out.append(t(x + w - 12, yy + 2, result[1], 18, YES, 800, "end"))
    return "".join(out)


NET_P = {"R": 0.2, "S": 0.3, "Sensor": {True: 0.9, False: 0.1}, "W": {(True, True): 0.99, (True, False): 0.9, (False, True): 0.8, (False, False): 0.05}}


def _net_nodes():
    return {
        "R": ("Rain", 230, 60, [("Rain = T", "0.2"), ("Rain = F", "0.8")], 30, 100),
        "S": ("Sprinkler", 560, 60, [("Spr = T", "0.3"), ("Spr = F", "0.7")], 640, 34),
        "Sensor": ("Sensor", 110, 250, [("Rain T: Sensor T", "0.9"), ("Rain F: Sensor T", "0.1")], 30, 292),
        "W": ("Wet ground", 440, 250, [("R T, S T: Wet T", "0.99"), ("R T, S F: Wet T", "0.90"), ("R F, S T: Wet T", "0.80"), ("R F, S F: Wet T", "0.05")], 260, 290),
    }


NET_EDGES = [("R", "Sensor"), ("R", "W"), ("S", "W")]


def enum_slide():
    terms = []
    for r in (True, False):
        for s in (True, False):
            pr = NET_P["R"] if r else 1 - NET_P["R"]
            ps = NET_P["S"] if s else 1 - NET_P["S"]
            pw = NET_P["W"][(r, s)]
            terms.append((r, s, pr, ps, pw, pr * ps * pw))
    sum_t = terms[0][5] + terms[1][5]
    sum_f = terms[2][5] + terms[3][5]
    post = sum_t / (sum_t + sum_f)
    assert [f"{x[5]:.4f}" for x in terms] == ["0.0594", "0.1260", "0.1920", "0.0280"]
    assert (f"{sum_t:.4f}", f"{sum_f:.4f}", f"{post:.3f}") == ("0.1854", "0.2200", "0.457")
    rows = []
    for r, s, pr, ps, pw, v in terms:
        rows.append([TF[r], TF[s], f"{pr:g} × {ps:g} × {pw:g}", f"{v:.4f}"])
    rows.insert(2, ["T", "sum", "0.0594 + 0.1260", "<strong>0.1854</strong>"])
    rows.append(["F", "sum", "0.1920 + 0.0280", "<strong>0.2200</strong>"])
    rows.append(["", "normalise", "0.1854 ÷ (0.1854 + 0.2200)", "<strong>P(Rain | Wet) = 0.457</strong>"])
    nodes = _net_nodes()
    items = []
    frames = [frame(net_svg(nodes, NET_EDGES, faded={"Sensor"}, panel=sums_panel(690, 150, "P(Rain, Wet = T)", [])),
                    "<b>Steps 1 and 2.</b> Query: Rain. Evidence: Wet = T. Hidden: Sprinkler and Sensor. The Sensor is not an ancestor of Rain or of Wet: its table sums to 1, so we <b>leave it out</b> (grey).", step=1)]
    labels = {(True, True): "R T, S T", (True, False): "R T, S F", (False, True): "R F, S T", (False, False): "R F, S F"}
    wrow = {(True, True): 0, (True, False): 1, (False, True): 2, (False, False): 3}
    k = 0
    for i, (r, s, pr, ps, pw, v) in enumerate(terms):
        items.append((labels[(r, s)], f"{v:.4f}", BLUE if r else "#7a4a06"))
        hl = {("R", 0 if r else 1), ("S", 0 if s else 1), ("W", wrow[(r, s)])}
        trace_row = i if i < 2 else i + 1
        frames.append(frame(net_svg(nodes, NET_EDGES, hl, {"Sensor"}, sums_panel(690, 150, "P(Rain, Wet = T)", list(items))),
                            f"Rain = <b>{TF[r]}</b>, Sprinkler = <b>{TF[s]}</b>: one number from each table, P(Rain) × P(Spr) × P(Wet | Rain, Spr) = {pr:g} × {ps:g} × {pw:g} = <b>{v:.4f}</b>.",
                            step=2, trace=trace_row))
        if i == 1:
            frames.append(frame(net_svg(nodes, NET_EDGES, (), {"Sensor"}, sums_panel(690, 150, "P(Rain, Wet = T)", list(items) + [("Rain = T: sum", f"{sum_t:.4f}", BLUE)])),
                                f"Add the two products with Rain = T: 0.0594 + 0.1260 = <b>{sum_t:.4f}</b>. The sprinkler has been summed out.", step=3, trace=2))
    final_items = [("Rain = T: sum", f"{sum_t:.4f}", BLUE), ("Rain = F: sum", f"{sum_f:.4f}", "#7a4a06")]
    frames.append(frame(net_svg(nodes, NET_EDGES, (), {"Sensor"}, sums_panel(690, 150, "P(Rain, Wet = T)", final_items)),
                        f"Add the products with Rain = F: 0.1920 + 0.0280 = <b>{sum_f:.4f}</b>. These two sums are not yet probabilities: they add up to P(Wet) = 0.4054.", step=3, trace=5))
    frames.append(frame(net_svg(nodes, NET_EDGES, (), {"Sensor"}, sums_panel(690, 150, "P(Rain, Wet = T)", final_items, ("total = P(Wet)", f"{sum_t + sum_f:.4f}"), ("P(Rain | Wet)", f"{post:.3f}"))),
                        f"<b>Normalise:</b> divide each sum by the total. P(Rain | Wet) = 0.1854 ÷ 0.4054 = <b>{post:.3f}</b>. The wet ground raised the belief in rain from 0.2 to 0.46, the same value as in Simulation 8.", step=4, trace=6))
    steps = [
        "Write the query P(X | e): X is asked, e is observed. Every other node is <strong>hidden</strong>.",
        "A hidden node that is not an ancestor of X or of e can be <strong>left out</strong>: its table sums to 1.",
        "For each value of X and each combination of the hidden nodes: <strong>multiply</strong> one number from every table (the chain rule of the network).",
        "<strong>Add</strong> the products that have the same value of X. This sums the hidden nodes out.",
        "<strong>Normalise</strong>: divide each sum by the total of all sums (the factor α).",
    ]
    b = body(
        "<strong>Inference by enumeration</strong> answers any question about a Bayesian network: multiply along the tables, add, normalise. "
        "The network of Simulation 8. The ground is wet. How likely is rain? <code>P(Rain | Wet = T)</code>",
        frames[0]["svg"], algo_player("enum", frames), steps, ["Rain", "Spr", "Product", "Value"], rows,
        '<div class="k4-math">P(Rain | Wet) = α · Σ<sub>Spr</sub> P(Rain) · P(Spr) · P(Wet | Rain, Spr)</div>'
        '<div class="c2-callout tip"><strong>The cost grows fast.</strong> With k hidden yes/no nodes there are 2<sup>k</sup> products for each value of X. Real systems reuse partial sums (variable elimination) or sample.</div>')
    return ("§4.2.1.1 Inference by enumeration • Algorithm and diagram", b, note(
        "In Simulation 8 the numbers moved when we clicked. Here is how the computer found them, by hand.\n\nWe ask for rain, and we know that the ground is wet. The sprinkler is hidden: we do not know it, so we must try both values. The sensor is also hidden, but it hangs below rain and has no influence on the ground. Its table adds up to one, so we drop it. This saves half of the work.\n\nNow four products. Each product takes exactly one number from each table: the probability of rain or no rain, of the sprinkler or not, and of a wet ground in this case. Then we add the products for rain, and the products for no rain.\n\nThe two sums are 0.1854 and 0.22. They do not add up to one, so we divide by their total. 46 percent. Exactly the number that the simulation showed.",
        "Medical decision systems compute the probability of a disease from symptoms in this way. Large systems use faster methods, but the result is the same.",
        "A family budget: for each possible case you multiply the chances along the way, and in the end you compare the totals.",
        "What would change if we also knew that the sensor signals?",
        "Then the sensor is evidence and can not be dropped. Each product gets a fourth factor: 0.9 if Rain = T, 0.1 if Rain = F. Rain becomes much more likely.",
        "The two sums are already the answer. They are P(Rain, Wet), not P(Rain | Wet). Without the division they do not add up to 1.",
        "Now it is your turn, with pen and paper.",
        moves=["Before each product, ask which three cells will light up.", "Ask why the sensor can be left out."],
    ), "k4-alg-enum")


# ================================================================ 8. inheritance in frames
ROBOTS = {
    "Robot": (None, "", 480, [("moves on", "wheels"), ("uses the lift", "yes"), ("max load", "10 kg")]),
    "Delivery robot": ("Robot", "is a", 250, [("max load", "20 kg")]),
    "Drone": ("Robot", "is a", 710, [("moves on", "propellers"), ("uses the lift", "no")]),
    "Robo-1": ("Delivery robot", "instance of", 250, [("battery", "80%"), ("range", "if needed: battery × 5 km")]),
    "Cheel-7": ("Drone", "instance of", 710, [("battery", "40%"), ("range", "if needed: battery × 5 km")]),
}


def frames_layout(defs):
    """y of each frame from its depth in the hierarchy."""
    depth = {}
    for k in defs:
        d, p = 0, defs[k][0]
        while p:
            d += 1
            p = defs[p][0]
        depth[k] = d
    return depth


def frames_svg(defs, visited=(), found=None, cur=None, w=300, foot="", answer_slot=None):
    depth = frames_layout(defs)
    levels = max(depth.values()) + 1
    row_h = 24
    heights = {k: 40 + row_h * len(v[3]) for k, v in defs.items()}
    level_h = [max(heights[k] for k in defs if depth[k] == d) for d in range(levels)]
    ys, y = [], 14
    for d in range(levels):
        ys.append(y)
        y += level_h[d] + 46
    total = y + (24 if foot else 0)
    pos = {k: (defs[k][2], ys[depth[k]]) for k in defs}
    out = []
    for k, (parent, link, x, slots) in defs.items():
        if parent:
            px, py = pos[parent]
            px2 = px + (x - px) * 0.35
            out.append(arrow(x, pos[k][1], px2, py + heights[parent] + 2, "#5b7088", 2.5))
            if x == px:
                out.append(t(x + 14, (pos[k][1] + py + heights[parent]) / 2 + 6, link, 14, UNK, 700, "start"))
            else:
                out.append(t(x + (14 if x > px else -14), pos[k][1] - 8, link, 14, UNK, 700, "start" if x > px else "end"))
    for k, (parent, link, x, slots) in defs.items():
        X, Y = x - w / 2, pos[k][1]
        H = heights[k]
        on = k in visited
        fill, stroke = ("#fff", "#7d93a8")
        if on:
            fill, stroke = (UNK_BG, "#8fa3b6")
        if k == cur:
            fill, stroke = (NOW_BG, NOW)
        out.append(rect(X, Y, w, H, fill, stroke, 10, 2.5))
        out.append(rect(X, Y, w, 32, "#21374e" if not parent or defs[k][1] == "is a" else "#3a5a7a", "none", 10, 0))
        out.append(rect(X, Y + 20, w, 12, "#21374e" if not parent or defs[k][1] == "is a" else "#3a5a7a", "none", 0, 0))
        out.append(t(x, Y + 22, k, 16, "#fff", 800))
        for i, (s, v) in enumerate(slots):
            yy = Y + 32 + row_h * i
            hit = found == (k, s)
            if hit:
                out.append(rect(X + 4, yy + 3, w - 8, row_h - 2, YES_BG, YES, 6, 2))
            out.append(t(X + 12, yy + 18, s, 14, INK, 600, "start"))
            out.append(t(X + w - 12, yy + 18, v, 14, YES if hit else INK, 800, "end"))
        if on:
            n = visited.index(k) + 1
            out.append(f'<circle cx="{X + w - 2:g}" cy="{Y + 2:g}" r="13" fill="{NOW}"/>')
            out.append(t(X + w - 2, Y + 7, str(n), 14, "#fff", 800))
        if k == cur:
            out.append(pulse(X, Y, w, H))
    if foot:
        out.append(t(480, total - 10, foot, 17, INK, 800))
    return svg(960, total, "Frames connected by is-a and instance-of links. The search climbs from the asked frame upwards.", "".join(out))


def _wins(defs, k, slot):
    """The sentence for a value that was found above the asked frame."""
    up = defs[k][0]
    while up:
        for s, v in defs[up][3]:
            if s == slot:
                return f"The first value found wins: the search stops here and never sees “{v}” at {up}."
        up = defs[up][0]
    return "The first value found wins, and the search stops."


def inherit(defs, who, slot):
    """The frames that the search visits, and (frame, value) of the first value found, or (None, None)."""
    path, k = [], who
    while k:
        path.append(k)
        for s, v in defs[k][3]:
            if s == slot:
                return path, (k, v)
        k = defs[k][0]
    return path, (None, None)


INHERIT_QUESTIONS = [("Cheel-7", "moves on"), ("Robo-1", "uses the lift"), ("Robo-1", "max load"), ("Cheel-7", "range"), ("Cheel-7", "colour")]


def inherit_slide():
    expect = {("Cheel-7", "moves on"): (["Cheel-7", "Drone"], "propellers"),
              ("Robo-1", "uses the lift"): (["Robo-1", "Delivery robot", "Robot"], "yes"),
              ("Robo-1", "max load"): (["Robo-1", "Delivery robot"], "20 kg"),
              ("Cheel-7", "range"): (["Cheel-7"], "if needed: battery × 5 km"),
              ("Cheel-7", "colour"): (["Cheel-7", "Drone", "Robot"], None)}
    rows, frames = [], []
    for qi, (who, slot) in enumerate(INHERIT_QUESTIONS):
        path, (at, val) = inherit(ROBOTS, who, slot)
        assert (path, val) == expect[(who, slot)], (who, slot, path, val)
        answer = val
        if val and val.startswith("if needed"):
            _, (bat_at, bat) = inherit(ROBOTS, who, "battery")
            answer = f"{int(bat.rstrip('%')) / 100 * 5:g} km"
            assert answer == "2 km"
        for i, k in enumerate(path):
            here = k == at
            last = i == len(path) - 1
            if here:
                say = f"Question {qi + 1}: <b>{slot}</b> of {who}? Frame {i + 1}: <b>{k}</b> has the slot: <b>{val}</b>. " + (
                    f"It is a procedure, so run it: battery of Cheel-7 = 40%, and 0.4 × 5 = <b>{answer}</b>." if answer != val else
                    ("Stored at the frame itself." if i == 0 else _wins(ROBOTS, k, slot)))
                step = 1
            elif last:
                say = f"Question {qi + 1}: <b>{slot}</b> of {who}? Frame {i + 1}: <b>{k}</b> has no “{slot}” either, and it is the top frame. The answer is <b>unknown</b>."
                step = 4
            else:
                say = f"Question {qi + 1}: <b>{slot}</b> of {who}? Frame {i + 1}: <b>{k}</b> has no slot “{slot}”. Follow the <b>{ROBOTS[k][1]}</b> link one frame up."
                step = 2
            foot = f"{who} · {slot}?" + (f"  →  {answer}" if here else ("  →  unknown" if last and not at else ""))
            frames.append(frame(frames_svg(ROBOTS, path[:i + 1], (k, slot) if here else None, k, foot=foot), say, step=step, trace=qi))
        rows.append([f"{slot} of {who}?", " → ".join(path), at or "nowhere", answer or "unknown"])
    steps = [
        "Start at the frame that the question is about.",
        "If this frame has the slot, return its value. If the slot holds an <strong>if-needed procedure</strong>, run it and return the result.",
        "Otherwise follow the <strong>instance-of</strong> or <strong>is-a</strong> link to the frame one level up.",
        "Repeat step 2. The <strong>first</strong> value found wins: a value lower down overrides the default above it.",
        "If the top frame has no value either, the answer is <strong>unknown</strong>.",
    ]
    b = body(
        "<strong>Inheritance</strong> answers a question about a frame by climbing the hierarchy until a value is found. The robots of Simulation 9: five questions.",
        frames_svg(ROBOTS), algo_player("inherit", frames), steps, ["Question", "Frames visited", "Found at", "Answer"], rows,
        '<div class="c2-callout warn"><strong>A default is not a fact.</strong> If somebody deletes “moves on: propellers” from Drone, the search reaches Robot and answers “wheels” for Cheel-7, without any error message.</div>')
    return ("§4.3.1 Inheritance in frames • Algorithm and diagram", b, note(
        "This is the search that Simulation 9 did when we clicked a question. Five steps, and the trace is the path that the search takes.\n\nWhat does Cheel-7 move on? Cheel-7 itself has no such slot. One level up, Drone has propellers. Stop. The wheels of Robot are never seen.\n\nDoes Robo-1 use the lift? Robo-1 no, Delivery robot no, Robot yes. Three frames.\n\nThe range is special. Nobody stored a number. The slot holds a small procedure. We run it, and it needs the battery, which it finds at Cheel-7 itself: 40 percent times 5 kilometres is 2 kilometres.\n\nAnd the colour: no frame has it. We reach the top, and the honest answer is unknown.",
        "Cascading style sheets on the web: a colour that is not set on the element is inherited from its parent, and the nearest value wins.",
        "A family rule: you ask your mother first. Only if she has no rule, you ask your grandmother.",
        "Robo-1: what is its range?",
        "4 km. The procedure runs at Robo-1 and finds its battery of 80 percent: 0.8 × 5.",
        "Inheritance always reaches the top frame. It stops at the first frame that has a value.",
        "Now it is your turn, with pen and paper.",
        moves=["For each question, let the class point at the frame where the search stops before you press Next."],
    ), "k4-alg-inherit")


SLIDES = {"tt": tt_slide, "unify": unify_slide, "fc": fc_slide, "cnf": cnf_slide, "res": res_slide,
          "bayes": bayes_slide, "enum": enum_slide, "inherit": inherit_slide}
