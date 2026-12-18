"""Chapter 4: one pen-and-paper classwork for every reasoning method, with a walkthrough.

The problem is on the slide, with an empty table to copy. The full solution is in the lecturer notes, in a block
that the lecturer opens only after the students have tried. The walkthrough under the tasks (Reset, Back, Next,
Play) redraws the figure after each step and reveals the rows of the solution tables one by one.

Every solution is computed with the engines of chapter4_steps.py and compared with the table written here, so a
changed number fails the build.
"""

from chapter2_deck import note
from chapter4_algorithms import (_net_nodes, _r, bayes_svg, bayes_table, clause_boxes_svg, fc_svg, frames_svg, inherit,
                                 net_svg, run_chain, sums_panel, unify_svg, worlds_svg, _depth, _wins)
from chapter4_steps import (BLUE, INK, NO, TF, UNK, YES, clauses, cnf_trace, cw_player, ev, formula_tree_svg,
                            forward_chain, frame, parse, resolution_chain_svg, sheet, show, subst, svg, t, term,
                            theta_show, tshow, unify_trace, worlds)


def _list_svg(head, lines, size=20, gap=40):
    """A plain list of problems, used as the first picture of some classworks."""
    h = 70 + gap * len(lines)
    out = [t(480, 32, head, 18, UNK, 700)]
    for i, text in enumerate(lines):
        out.append(t(140, 76 + gap * i, text, size, INK, 700, "start"))
    return svg(960, h, head, "".join(out))


# ================================================================ 1. truth-table entailment
CW_TT_NAMES = ["P", "Q", "R"]
CW_TT_KB = [("P → Q", parse("P → Q")), ("Q → R", parse("Q → R")), ("P ∨ R", parse("P ∨ R"))]
CW_TT_Q = [("R", parse("R")), ("Q", parse("Q"))]


def tt_classwork():
    names, kb, q = CW_TT_NAMES, CW_TT_KB, CW_TT_Q
    ws = list(worlds(names))
    rows = [[1, "T T T", "T", "T", "T", "T", "T", "T"], [2, "T T F", "T", "F", "T", "F", "–", "–"],
            [3, "T F T", "F", "T", "T", "F", "–", "–"], [4, "T F F", "F", "T", "T", "F", "–", "–"],
            [5, "F T T", "T", "T", "T", "T", "T", "T"], [6, "F T F", "T", "F", "F", "F", "–", "–"],
            [7, "F F T", "T", "T", "T", "T", "T", "F"], [8, "F F F", "T", "T", "F", "F", "–", "–"]]
    frames, states = [], [None] * 8
    for i, w in enumerate(ws):
        kbv = [TF[ev(f, w)] for _, f in kb]
        kb_true = all(ev(f, w) for _, f in kb)
        got = [i + 1, " ".join(TF[w[n]] for n in names), *kbv, TF[kb_true]] + ([TF[ev(f, w)] for _, f in q] if kb_true else ["–", "–"])
        assert got == rows[i], (got, rows[i])
        states[i] = True
        vals = ", ".join(f"{n} = {TF[w[n]]}" for n in names)
        if kb_true:
            qs = [(text, ev(f, w)) for text, f in q]
            say = f"Row {i + 1}: {vals}. All three sentences are true: a <b>possible</b> world. R is <b>{TF[qs[0][1]]}</b>, Q is <b>{TF[qs[1][1]]}</b>."
            if not qs[1][1]:
                say += " <b>A counterexample for Q</b>: the KB is true and Q is false. So the KB does not entail Q. R is still true here."
        else:
            bad = [text for text, f in kb if not ev(f, w)]
            say = f"Row {i + 1}: {vals}. <b>{' and '.join(bad)}</b> {'is' if len(bad) == 1 else 'are'} false, so the KB is false: <b>not possible</b>. Skip it; R and Q do not matter here."
        frames.append(frame(worlds_svg(names, kb, q, list(states), i), say, [i + 1], [0, i]))
    sol = [("table", ["Row", "P Q R", "P → Q", "Q → R", "P ∨ R", "KB", "R", "Q"], rows),
           ("p", "The KB is true in rows 1, 5 and 7. R is true in all three rows, so KB ⊨ R."),
           ("p", "Q is false in row 7 (P = F, Q = F, R = T), so the KB does not entail Q. Row 7 is the counterexample."),
           ("p", "With 5 letters the table has 2⁵ = 32 rows.")]
    body = sheet(10, worlds_svg(names, kb, q, [None] * 8), [
        "The knowledge base is <code>P → Q</code>, <code>Q → R</code> and <code>P ∨ R</code>. Write the truth table with all <strong>8 rows</strong> (P changes slowest).",
        "Evaluate the three sentences in every row. Mark the rows in which the <strong>whole KB</strong> is true.",
        "Does the KB entail <strong>R</strong>? Look only at the marked rows.",
        "Does the KB entail <strong>Q</strong>? If not, write down the counterexample.",
        "How many rows would a KB with 5 letters need?",
    ], ["Row", "P Q R", "P → Q", "Q → R", "P ∨ R", "KB", "R", "Q"]) + cw_player("tt", sol, frames)
    return ("Classwork • Truth-table entailment", body, note(
        "Give the class ten minutes. Draw the empty table on the board while they work. The order of the rows matters for comparing: P changes slowest, R fastest, as on the slide.\n\nWalk around and look at row 8. Many students mark it as possible, because P → Q and Q → R are true. P ∨ R is false there.\n\nThe interesting question is Q. Rules do not help with R here either: we never know P alone. But the table shows that R follows, and that Q does not. Row 7 is a world in which everything we know is true and Q is false.",
        "Configuration checkers for products, such as a laptop shop with options, test exactly this: is there an allowed configuration in which a requirement fails?",
        "Proving that a lock is safe: you try every combination of the switches.",
        "Which single sentence could you add to the KB so that Q follows?",
        "R → Q removes row 7, the only counterexample, and keeps rows 1 and 5, where Q is true. P also works: then only row 1 is possible.",
        "Students check R and Q in all 8 rows. Only the rows where the KB is true count.",
        "", moves=["5 minutes alone, 3 minutes with a neighbour, then play the walkthrough row by row."],
    ), sol)


# ================================================================ 2. unification
CW_UNI = [("a", "Teaches(x, AI)", "Teaches(Bibek, y)", "{x/Bibek, y/AI}"),
          ("b", "Teaches(x, Course(x))", "Teaches(Dipa, y)", "{x/Dipa, y/Course(Dipa)}"),
          ("c", "Sits(x, x)", "Sits(Asha, Bibek)", None),
          ("d", "Likes(x, Friend(x))", "Likes(y, y)", None),
          ("e", "Near(Lab(x), y)", "Near(Lab(Library), Gate)", "{x/Library, y/Gate}")]


def unify_classwork():
    steps_rows, result_rows, frames = [], [], []
    for name, a, b, want in CW_UNI:
        th, log = unify_trace(a, b)
        assert (theta_show(th) if th is not None else None) == want, (name, th, log)
        for i, e in enumerate(log):
            if e[0] < 0:
                continue
            steps_rows.append([f"({name})", f"{e[1]} · {e[2]}", e[3], e[4] if e[5] else "fail"])
            first = i == 1
            say = (f"<b>({name})</b> Both atoms use <b>{log[0][1]}</b> with {len(term(a)[1])} arguments. " if first else f"<b>({name})</b> ") + \
                f"Compare <b>{e[1]}</b> with <b>{e[2]}</b>: {e[3]}."
            if "occurs" in e[3]:
                say += " y would have to be equal to Friend(y), an endless term."
            if e[3].startswith("two different"):
                say += " x is already Asha, so the second pair asks Asha = Bibek."
            last = i == len(log) - 1
            if last:
                result_rows.append([f"({name})", theta_show(th) if th is not None else "fail"])
                if th is not None:
                    say += f" Done: <b>θ = {theta_show(th)}</b>, and both become <b>{tshow(subst(th, term(a)))}</b>."
            frames.append(frame(unify_svg(a, b, log, i + 1, (th is not None) if last else None), say,
                                [len(steps_rows), len(result_rows)], [0, len(steps_rows) - 1]))
    lines = [f"({n})   {a}    with    {b}" for n, a, b, _ in CW_UNI]
    sol = [("table", ["Pair", "Compare (θ applied)", "Action", "θ"], steps_rows),
           ("table", ["Pair", "Most general unifier"], result_rows),
           ("p", "(c) fails because x is bound to Asha in the first pair, and then Asha and Bibek are two different constants."),
           ("p", "(d) fails by the occurs check: after x/y, the second pair asks y = Friend(y)."),
           ("p", "(e) goes inside the function Lab: Lab(x) and Lab(Library) unify with x/Library.")]
    body = sheet(10, _list_svg("Unify each pair. Lower case letters are variables.", lines), [
        "For each pair, compare the arguments from left to right. Apply θ before each comparison.",
        "Write every binding that you make, and the θ after it.",
        "Give the most general unifier, or write <strong>fail</strong> and the reason.",
        "Which pair fails because of the <strong>occurs check</strong>?",
    ], ["Pair", "Compare", "Action", "θ"]) + cw_player("unify", sol, frames)
    return ("Classwork • Unification", body, note(
        "Ten minutes for five pairs. Pairs a and b are warm-ups. Pair c is the trap: many students write x/Asha and x/Bibek. Ask them: can x be two people at once?\n\nPair d needs the occurs check. After x becomes y, the second pair is Friend(y) and y. If you bind y to Friend(y), you get Friend(Friend(Friend(…))) without end.\n\nPair e goes one level deeper, into the function Lab.",
        "A compiler that reports “cannot construct the infinite type a = [a]” has just failed an occurs check.",
        "Two jigsaw pieces fit only if every bump meets a hole. One wrong place, and they do not fit at all.",
        "Rename the variables of the second atom in pair c: Sits(x, x) and Sits(Asha, Bibek). Does renaming help here?",
        "No. Renaming helps when both atoms have variables with the same name. Here the problem is that one atom says both seats are the same person.",
        "Students apply θ only at the end. Apply it before every comparison; otherwise pair c looks fine.",
        "", moves=["Let pairs of students do a–c and d–e, then swap and check each other."],
    ), sol)


# ================================================================ 3. forward chaining
CW_FC_FACTS = ["Parent(Hari, Sita)", "Parent(Sita, Ram)", "Parent(Sita, Gita)", "Parent(Ram, Mina)", "Female(Gita)", "Female(Mina)"]
CW_FC_RULES = [("R1", ["Parent(x, y)", "Parent(y, z)"], "Grandparent(x, z)"),
               ("R2", ["Grandparent(x, z)", "Female(z)"], "Granddaughter(z, x)"),
               ("R3", ["Parent(x, y)", "Grandparent(y, z)"], "GreatGrandparent(x, z)")]


def fc_classwork():
    rounds, known = forward_chain(CW_FC_FACTS, CW_FC_RULES)
    rows = [[1, "R1", "{x/Hari, y/Sita, z/Ram}", "Grandparent(Hari, Ram)"],
            [1, "R1", "{x/Hari, y/Sita, z/Gita}", "Grandparent(Hari, Gita)"],
            [1, "R1", "{x/Sita, y/Ram, z/Mina}", "Grandparent(Sita, Mina)"],
            [2, "R2", "{x/Hari, z/Gita}", "Granddaughter(Gita, Hari)"],
            [2, "R2", "{x/Sita, z/Mina}", "Granddaughter(Mina, Sita)"],
            [2, "R3", "{x/Hari, y/Sita, z/Mina}", "GreatGrandparent(Hari, Mina)"]]
    got = [[r + 1, n, th, f] for r, firing in enumerate(rounds) for n, th, f in firing]
    assert got == rows, got
    known_s = [tshow(f) for f in known]
    assert "GreatGrandparent(Hari, Mina)" in known_s and "Granddaughter(Ram, Hari)" not in known_s
    rows = rows + [[3, "–", "–", "nothing new: stop"]]
    frames = []
    says = ["Round 1, R1. Parent(Hari, Sita) and Parent(Sita, Ram): y must be the same person, Sita. New: <b>Grandparent(Hari, Ram)</b>.",
            "Round 1, R1 again, with Parent(Sita, Gita): <b>Grandparent(Hari, Gita)</b>.",
            "Round 1, R1 with Parent(Sita, Ram) and Parent(Ram, Mina): <b>Grandparent(Sita, Mina)</b>. R2 and R3 need Grandparent facts, and none was known at the start of round 1.",
            "Round 2, R2. Grandparent(Hari, Gita) and Female(Gita): <b>Granddaughter(Gita, Hari)</b>. Ram is not female, so Grandparent(Hari, Ram) gives nothing here.",
            "Round 2, R2 with Grandparent(Sita, Mina) and Female(Mina): <b>Granddaughter(Mina, Sita)</b>.",
            "Round 2, R3. Parent(Hari, Sita) and Grandparent(Sita, Mina): <b>GreatGrandparent(Hari, Mina)</b>. A fact of round 1 fed a rule in round 2."]
    for k in range(6):
        frames.append(frame(fc_svg(CW_FC_FACTS, CW_FC_RULES, rounds, k + 1), says[k], [k + 1], [0, k]))
    frames.append(frame(fc_svg(CW_FC_FACTS, CW_FC_RULES, rounds, 6, cur="none", foot="Round 3: nothing new. Stop."),
                        "Round 3. Every match gives a fact that is already known. Fixed point: <b>stop</b> after 6 new facts.", [7], [0, 6]))
    sol = [("table", ["Round", "Rule", "θ", "New fact"], rows),
           ("p", "GreatGrandparent(Hari, Mina): yes, derived in round 2 by R3 (proof: R1 with {x/Sita, y/Ram, z/Mina}, then R3)."),
           ("p", "Granddaughter(Ram, Hari): not derived, because Female(Ram) is not a fact. Open world: unknown. Closed world: no."),
           ("p", "If we add Female(Sita), nothing new appears: R2 would need Grandparent(x, Sita), and nobody is a grandparent of Sita in the facts.")]
    body = sheet(12, fc_svg(CW_FC_FACTS, CW_FC_RULES, rounds, 0), [
        "Run <strong>forward chaining</strong> in rounds. In each round use only the facts known at the start of the round.",
        "For each new fact write the round, the rule and the substitution θ.",
        "Stop when a round adds nothing. How many new facts did you get?",
        "Is <code>GreatGrandparent(Hari, Mina)</code> derived? Is <code>Granddaughter(Ram, Hari)</code>? What is the answer in an open world, and in a closed world?",
        "We add <code>Female(Sita)</code>. Does anything new appear?",
    ], ["Round", "Rule", "θ", "New fact"]) + cw_player("fc", sol, frames)
    return ("Classwork • Forward chaining", body, note(
        "Twelve minutes. Draw the family on the board as a small tree first: Hari, then Sita, then Ram and Gita, then Mina below Ram. It helps the students to check their answers.\n\nThe typical mistake is in R1: students join Parent(Hari, Sita) with Parent(Ram, Mina), although y must be the same person in both premises.\n\nThe second mistake is the order of the rounds. R3 needs a Grandparent fact, so it can only fire in round 2.",
        "Genealogy websites derive relations such as cousin or great-aunt from parent links with rules exactly like these.",
        "News that spreads in a village: every person who hears it tells the neighbours, until nobody new hears it.",
        "Write a rule for Sibling(y, z) with R1-style premises. What goes wrong?",
        "Parent(x, y) ∧ Parent(x, z) → Sibling(y, z) also gives Sibling(Ram, Ram). We need an extra condition y ≠ z.",
        "A missing fact means false. Here Granddaughter(Ram, Hari) is only not derived; the rules simply do not know whether Ram is female.",
        "", moves=["Draw the family tree on the board.", "Play the walkthrough and stop at round 2: ask which rule can fire now."],
    ), sol)


# ================================================================ 4. clause form
CW_CNF = [("a", "(P ∨ Q) → R", [["¬P", "R"], ["¬Q", "R"]]),
          ("b", "¬(P → (Q ∧ R))", [["P"], ["¬Q", "¬R"]]),
          ("c", "(P ∧ Q) ∨ (R → S)", [["P", "¬R", "S"], ["Q", "¬R", "S"]]),
          ("d", "A ↔ B", [["¬A", "B"], ["¬B", "A"]])]


def cnf_classwork():
    levels = max(max(_depth(parse(s)), *(_depth(g) for _, _, g, _ in cnf_trace(s)[1])) for _, s, _ in CW_CNF)
    height = 92 + 74 * (levels - 1) + 50
    rows, frames = [], []
    for name, text, want in CW_CNF:
        f0, trace = cnf_trace(text)
        skipped = []
        for k, (step, rule, g, changed) in enumerate(trace):
            if not changed:
                skipped.append(step.lower())
                continue
            rows.append([f"({name})", f"{k + 1}. {step}", show(g)])
            say = f"<b>({name}) Step {k + 1}: {step.lower()}.</b> {rule}."
            if skipped:
                say += f" (Nothing to do for: {', '.join(skipped)}.)"
                skipped = []
            frames.append(frame(formula_tree_svg(g, show(g), f"({name}) after step {k + 1}: {step.lower()}", levels=levels), say, [len(rows)], [0, len(rows) - 1]))
        cl = clauses(trace[-1][2])
        assert cl == want, (name, cl)
        rows.append([f"({name})", "clauses", "  ".join("{" + ", ".join(c) + "}" for c in cl)])
        tail = f" (Nothing to do for: {', '.join(skipped)}.)" if skipped else ""
        frames.append(frame(clause_boxes_svg(cl, f"({name})  {len(cl)} clause{'s' if len(cl) > 1 else ''}", height),
                            f"<b>({name}) Clauses:</b> " + ", ".join("{" + ", ".join(c) + "}" for c in cl) + "." + tail, [len(rows)], [0, len(rows) - 1]))
    sol = [("table", ["Sentence", "Step", "Result"], rows),
           ("p", "(a) needs no ↔ and gives two clauses: P → R and Q → R, each alone."),
           ("p", "(b) is a broken promise: P is true, and Q ∧ R is not. Two clauses, {P} and {¬Q, ¬R}."),
           ("p", "(c) needs only steps 2 and 4: there is no ¬ above a bracket."),
           ("p", "(d) gives the two halves of the double arrow: A → B and B → A.")]
    lines = [f"({n})   {s}" for n, s, _ in CW_CNF]
    body = sheet(12, _list_svg("Convert each sentence into clause form.", lines, 22, 46), [
        "Use the four steps in order: remove ↔, remove →, move ¬ inwards, distribute ∨ over ∧.",
        "Write the sentence after every step that changes something.",
        "Write the final clauses as sets of literals.",
        "Check (a) with one world: P = T, Q = F, R = F. Is the original false, and is one of your clauses false too?",
    ], ["Sentence", "Step", "Result"]) + cw_player("cnf", sol, frames)
    return ("Classwork • Clause form (CNF)", body, note(
        "Twelve minutes for four sentences. The steps are mechanical, so the errors are almost always in step 3. Look for ¬(A ∧ B) written as ¬A ∧ ¬B.\n\nTask 4 is a useful habit: one world in which the original is false must make at least one clause false. With P = T, Q = F, R = F, the original (P ∨ Q) → R is false, and the clause {¬P, R} is false too.\n\nThe walkthrough shows the tree after each step. Point at the colours: red arrows disappear, the amber not sinks down, and at the end every blue ∧ is above every green ∨.",
        "Tools that check software configurations translate every rule into clauses first, because their solvers read nothing else.",
        "Untangling a necklace: you follow a fixed order of moves, and at the end it hangs straight.",
        "How many clauses does (P ∧ Q) ∨ (R ∧ S) give?",
        "Four: P ∨ R, P ∨ S, Q ∨ R and Q ∨ S. Distribution can make the formula much longer.",
        "Students distribute before ¬ is on the letters. Always move ¬ inwards first.",
        "", moves=["Let four groups take one sentence each and present it.", "Play the walkthrough for the sentence with the most mistakes."],
    ), sol)


# ================================================================ 5. resolution (predicate logic)
CW_RES = ["¬Student(x) ∨ Person(x)", "¬Person(y) ∨ ¬HasCard(y) ∨ MayEnter(y)", "Student(Asha)", "HasCard(Asha)", "¬MayEnter(Asha)"]
CW_RES_PLAN = [(5, 2), (6, 4), (7, 1), (8, 3)]


def res_classwork():
    chain, rrows = run_chain(CW_RES, CW_RES_PLAN)
    want = [(6, "¬Person(Asha) ∨ ¬HasCard(Asha)", "5, 2  {y/Asha}"), (7, "¬Person(Asha)", "6, 4"),
            (8, "¬Student(Asha)", "7, 1  {x/Asha}"), (9, "□", "8, 3")]
    assert rrows == want, rrows
    rows = [[1, CW_RES[0], "(a): ∀ dropped, → removed"], [2, CW_RES[1], "(b): → removed, De Morgan; own variable y"],
            [3, CW_RES[2], "(c)"], [4, CW_RES[3], "(d)"], [5, CW_RES[4], "denied goal"]] + [list(r) for r in want]
    sentences = ["(a)  ∀x  Student(x) → Person(x)", "(b)  ∀y  Person(y) ∧ HasCard(y) → MayEnter(y)", "(c)  Student(Asha)", "(d)  HasCard(Asha)", "Goal:  MayEnter(Asha)"]
    frames = [
        frame(None, "<b>Clause form of (a) and (b).</b> Drop ∀: the variables stay. Remove →: ¬Student(x) ∨ Person(x). In (b), De Morgan gives ¬Person(y) ∨ ¬HasCard(y) ∨ MayEnter(y). Different variable names keep the two rules apart.", [2], [0, 1]),
        frame(None, "<b>The facts</b> (c) and (d) are clauses already.", [4], [0, 3]),
        frame(resolution_chain_svg(chain, 0), "<b>Deny the goal:</b> add ¬MayEnter(Asha) as clause 5. Now look for a contradiction.", [5], [0, 4]),
    ]
    says = ["Clauses 5 and 2: <b>¬MayEnter(Asha)</b> and <b>MayEnter(y)</b> unify with <b>{y/Asha}</b>. Cancel them and apply θ to the rest: <b>¬Person(Asha) ∨ ¬HasCard(Asha)</b>.",
            "Clauses 6 and 4: <b>¬HasCard(Asha)</b> and <b>HasCard(Asha)</b> cancel. Left: <b>¬Person(Asha)</b>.",
            "Clauses 7 and 1: <b>¬Person(Asha)</b> and <b>Person(x)</b> unify with <b>{x/Asha}</b>. Left: <b>¬Student(Asha)</b>.",
            "Clauses 8 and 3: <b>¬Student(Asha)</b> and <b>Student(Asha)</b> cancel. Nothing is left: <b>□</b>. So MayEnter(Asha) is proved."]
    for k in range(4):
        frames.append(frame(resolution_chain_svg(chain, k + 1, k), says[k], [6 + k], [0, 5 + k]))
    sol = [("table", ["No.", "Clause", "From"], rows),
           ("p", "The empty clause appears in step 9, so KB ∪ {¬MayEnter(Asha)} is contradictory and MayEnter(Asha) follows."),
           ("p", "MayEnter(Bibek) with Student(Bibek) added: the proof reaches ¬HasCard(Bibek) and stops. No clause contains HasCard(Bibek), so no empty clause appears and the goal does not follow. It is not disproved either: it is unknown.")]
    body = sheet(15, _list_svg("Knowledge base and goal", sentences, 20, 38), [
        "Write (a) to (d) as clauses. Give the two rules <strong>different variables</strong>.",
        "Add the <strong>denied goal</strong> as clause 5.",
        "Resolve until you reach the empty clause □. Write the parents and θ for every new clause.",
        "Draw the proof as a tree, as on the slide.",
        "We add <code>Student(Bibek)</code> and ask for <code>MayEnter(Bibek)</code>. Can you reach □? What is the answer?",
    ], ["No.", "Clause", "From"]) + cw_player("res", sol, frames)
    return ("Classwork • Resolution refutation", body, note(
        "Fifteen minutes. This is the size of a typical exam question: two rules, two facts, one goal, four resolution steps.\n\nThe three points to watch: first, the clause of (b) has three literals, because De Morgan turns ¬(Person ∧ HasCard) into ¬Person ∨ ¬HasCard. Second, θ must be applied to the whole resolvent, not only to the cancelled pair. Third, the tree: the denied goal at the top, and each step one row lower.\n\nThe Bibek question is the conceptual one. The search gets stuck at ¬HasCard(Bibek). That means: not provable. It does not mean that Bibek may not enter.",
        "Prolog would answer the query mayEnter(asha) with exactly these four steps, from the goal downwards.",
        "A chain of excuses: each answer raises a new question, until one question is answered by a plain fact.",
        "Could you start with clauses 3 and 1 instead? What would you get?",
        "Yes: Person(Asha), with {x/Asha}. Every order that reaches □ is a correct proof. Starting from the denied goal keeps the search short.",
        "Students cancel MayEnter(y) with ¬MayEnter(Asha) but forget to replace y in ¬Person(y) ∨ ¬HasCard(y).",
        "", moves=["Ask one student to dictate the clause form of (b) before anybody resolves.", "Play the walkthrough and pause at every θ."],
    ), sol)


# ================================================================ 6. Bayes' rule
def bayes_classwork():
    p, hit, fa = 0.1, 0.8, 0.2
    p2hit, p2fa = 0.9, 0.3
    j1, j0, pe, post = bayes_table(p, hit, fa)
    k1, k0, pe2, post2 = bayes_table(post, p2hit, p2fa)
    assert (_r(j1), _r(j0), _r(pe), _r(post)) == ("0.08", "0.18", "0.26", "0.308")
    assert (_r(k1), _r(k0), _r(pe2), _r(post2)) == ("0.277", "0.208", "0.485", "0.571")
    counts = [["Overloaded", 80, 20, 100], ["Not overloaded", 180, 720, 900], ["Total", 260, 740, 1000]]
    steps = [[1, "P(O), P(¬O)", "given; 1 − 0.1", "0.1, 0.9"],
             [2, "P(Slow | O), P(Slow | ¬O)", "given", "0.8, 0.2"],
             [3, "products", "0.8 × 0.1, 0.2 × 0.9", "0.08, 0.18"],
             [4, "P(Slow)", "0.08 + 0.18", "0.26"],
             [5, "P(O | Slow)", "0.08 ÷ 0.26", "0.308"],
             [6, "ping: products", "0.9 × 0.308, 0.3 × 0.692", "0.277, 0.208"],
             [6, "P(Ping)", "0.277 + 0.208", "0.485"],
             [6, "P(O | Slow, Ping)", "0.277 ÷ 0.485", "0.571"]]
    lab = dict(label_h="Overload", label_e="slow page", unit="hours")
    frames = [
        frame(bayes_svg(p, hit, fa, 1, **lab), "<b>1000 hours.</b> The router is overloaded in 10%: 100 hours. Not overloaded: 900 hours.", [1, 0], [0, 0]),
        frame(bayes_svg(p, hit, fa, 2, **lab), "<b>Slow pages.</b> Overloaded: 80% of 100 = <b>80</b> slow hours. Not overloaded: 20% of 900 = <b>180</b> slow hours. The second number is larger, because normal hours are so common.", [2, 0], [0, 1]),
        frame(bayes_svg(p, hit, fa, 3, **lab), "<b>Totals.</b> 260 slow hours, 740 normal ones. Keep only the 260 slow hours.", [3, 0], [0, 2]),
        frame(None, "<b>Steps 1 and 2 of the formula:</b> prior 0.1 and 0.9, likelihoods 0.8 and 0.2.", [3, 2], [1, 1]),
        frame(None, "<b>Step 3:</b> 0.8 × 0.1 = 0.08 and 0.2 × 0.9 = 0.18. The same as 80 and 180 of 1000 hours.", [3, 3], [1, 2]),
        frame(None, "<b>Step 4:</b> P(Slow) = 0.26.", [3, 4], [1, 3]),
        frame(bayes_svg(p, hit, fa, 4, post_text="80 of 260", **lab), "<b>Step 5:</b> P(O | Slow) = 0.08 ÷ 0.26 = <b>0.308</b>. A slow page alone makes an overload only about 31% likely.", [3, 5], [1, 4]),
        frame(bayes_svg(round(post, 3), p2hit, p2fa, 2, **lab), "<b>Second symptom: the ping is high.</b> The new prior is 0.308. Products: 0.9 × 0.308 = <b>0.277</b>, 0.3 × 0.692 = <b>0.208</b>.", [3, 6], [1, 5]),
        frame(None, "Add: P(Ping) = 0.277 + 0.208 = <b>0.485</b>.", [3, 7], [1, 6]),
        frame(bayes_svg(round(post, 3), p2hit, p2fa, 4, post_text="0.277 of 0.485", **lab), "Divide: 0.277 ÷ 0.485 = <b>0.571</b>. Both symptoms together: 57%.", [3, 8], [1, 7]),
    ]
    sol = [("table", ["1000 hours", "Slow", "Not slow", "Total"], counts),
           ("table", ["Step", "Quantity", "Calculation", "Value"], steps),
           ("p", "P(Overload | Slow) = 80 ÷ 260 = 0.308. After the high ping: 0.571 (exactly 4/7)."),
           ("p", "The slow page is the stronger evidence. Its ratio of hit rate to false alarm rate is 0.8 ÷ 0.2 = 4; for the ping it is 0.9 ÷ 0.3 = 3. A high hit rate alone is not enough: the false alarms count too.")]
    body = sheet(12, bayes_svg(p, hit, fa, 1, **lab), [
        "A router is <strong>overloaded</strong> in 10% of all hours. When it is overloaded, pages are slow 80% of the time. When it is not, pages are still slow 20% of the time.",
        "Fill in the table for 1000 hours: overloaded or not, slow or not.",
        "Compute P(Overloaded | Slow) with the five steps of Bayes' rule. Does it match the table?",
        "A second, independent symptom: the <strong>ping is high</strong>. P(Ping | O) = 0.9, P(Ping | ¬O) = 0.3. Update your belief.",
        "Which symptom is the stronger evidence, and why?",
    ], ["1000 hours", "Slow", "Not slow", "Total"]) + cw_player("bayes", sol, frames)
    return ("Classwork • Bayes' rule", body, note(
        "Twelve minutes. Insist on the table of 1000 hours first. Students who count get the answer right far more often than students who start with the formula.\n\nThe most common wrong answer is 80%, the hit rate. Ask: how many slow hours come from normal hours? 180, more than from overload.\n\nTask 5 is a good discussion: the ping has the higher hit rate, but also more false alarms. The ratio of the two decides how much a symptom moves the belief.",
        "Monitoring tools for servers raise an alarm after several symptoms, not after one, for exactly this reason.",
        "A smoke detector in a kitchen: it rings often, and usually because of toast, not fire.",
        "What would P(O | Slow) be if the router were overloaded in 50% of hours?",
        "0.4 ÷ (0.4 + 0.1) = 0.8. With a prior of one half, the posterior equals the hit rate divided by the sum of hit and false alarm rates.",
        "The second update starts again from 0.1. It starts from 0.308, the belief after the first symptom.",
        "", moves=["Let students fill the 1000-hour table before they see any formula.", "Play the walkthrough up to step 5, then let them do the ping update alone."],
    ), sol)


# ================================================================ 7. enumeration
CW_NET_P = {"O": 0.1, "N": 0.2, "Slow": {(True, True): 0.95, (True, False): 0.8, (False, True): 0.7, (False, False): 0.05},
            "Ping": {True: 0.9, False: 0.1}}


def _cw_nodes():
    return {
        "O": ("Overload", 210, 60, [("Over = T", "0.1"), ("Over = F", "0.9")], 20, 100),
        "N": ("Network", 520, 60, [("Net = T", "0.2"), ("Net = F", "0.8")], 600, 34),
        "Slow": ("Slow page", 320, 250, [("O T, N T: Slow T", "0.95"), ("O T, N F: Slow T", "0.80"), ("O F, N T: Slow T", "0.70"), ("O F, N F: Slow T", "0.05")], 130, 290),
        "Ping": ("High ping", 600, 250, [("Net T: Ping T", "0.9"), ("Net F: Ping T", "0.1")], 500, 290),
    }


CW_NET_EDGES = [("O", "Slow"), ("N", "Slow"), ("N", "Ping")]


def enum_classwork():
    nodes = _cw_nodes()
    tables, frames = [], []
    results = {}
    for qi, with_ping in enumerate((False, True)):
        terms = []
        for o in (True, False):
            for n in (True, False):
                po = CW_NET_P["O"] if o else 1 - CW_NET_P["O"]
                pn = CW_NET_P["N"] if n else 1 - CW_NET_P["N"]
                ps = CW_NET_P["Slow"][(o, n)]
                pp = CW_NET_P["Ping"][n] if with_ping else 1
                terms.append((o, n, po, pn, ps, pp, po * pn * ps * pp))
        st, sf = terms[0][6] + terms[1][6], terms[2][6] + terms[3][6]
        post = st / (st + sf)
        results[with_ping] = (st, sf, post)
        rows = []
        for o, n, po, pn, ps, pp, v in terms:
            prod = f"{po:g} × {pn:g} × {ps:g}" + (f" × {pp:g}" if with_ping else "")
            rows.append([TF[o], TF[n], prod, f"{v:.4f}"])
        rows.insert(2, ["T", "sum", "", f"{st:.4f}"])
        rows.append(["F", "sum", "", f"{sf:.4f}"])
        rows.append(["", "normalise", f"{st:.4f} ÷ {st + sf:.4f}", f"{post:.3f}"])
        tables.append(rows)
        faded = set() if with_ping else {"Ping"}
        title = "P(Overload, Slow" + (", Ping)" if with_ping else ")")
        items, r = [], 0
        lead = ("<b>Question 4:</b> now the ping is high too. Ping is evidence, so every product gets a fourth number from its table. " if with_ping else
                "<b>Question 2:</b> P(Overload | Slow). Network is hidden: try both values. High ping is hidden and below Network only: <b>leave it out</b>. ")
        for i, (o, n, po, pn, ps, pp, v) in enumerate(terms):
            items.append((f"O {TF[o]}, N {TF[n]}", f"{v:.4f}", BLUE if o else "#7a4a06"))
            hl = {("O", 0 if o else 1), ("N", 0 if n else 1), ("Slow", {(True, True): 0, (True, False): 1, (False, True): 2, (False, False): 3}[(o, n)])}
            if with_ping:
                hl.add(("Ping", 0 if n else 1))
            r = i if i < 2 else i + 1
            prod = f"{po:g} × {pn:g} × {ps:g}" + (f" × {pp:g}" if with_ping else "")
            say = (lead if i == 0 else "") + f"Overload = <b>{TF[o]}</b>, Network = <b>{TF[n]}</b>: {prod} = <b>{v:.4f}</b>."
            reveal = [len(tables[0]) if with_ping else r + 1, r + 1 if with_ping else 0]
            frames.append(frame(net_svg(nodes, CW_NET_EDGES, hl, faded, sums_panel(720, 140, title, list(items), w=230)), say, reveal, [qi, r]))
            if i == 1:
                reveal = [len(tables[0]) if with_ping else 3, 3 if with_ping else 0]
                frames.append(frame(net_svg(nodes, CW_NET_EDGES, (), faded, sums_panel(720, 140, title, list(items), w=230)),
                                    f"Add the products with Overload = T: <b>{st:.4f}</b>.", reveal, [qi, 2]))
        reveal = [len(tables[0]) if with_ping else 6, 6 if with_ping else 0]
        sums = [("O = T: sum", f"{st:.4f}", BLUE), ("O = F: sum", f"{sf:.4f}", "#7a4a06")]
        frames.append(frame(net_svg(nodes, CW_NET_EDGES, (), faded, sums_panel(720, 140, title, sums, w=230)),
                            f"Add the products with Overload = F: <b>{sf:.4f}</b>.", reveal, [qi, 5]))
        reveal = [len(tables[0]) if with_ping else 7, 7 if with_ping else 0]
        frames.append(frame(net_svg(nodes, CW_NET_EDGES, (), faded, sums_panel(720, 140, title, sums, ("total", f"{st + sf:.4f}"), ("P(Overload | …)", f"{post:.3f}"), w=230)),
                            f"Normalise: {st:.4f} ÷ {st + sf:.4f} = <b>{post:.3f}</b>." + (" The overload became <b>less</b> likely: the high ping points to the network, and the network already explains the slow page. This is explaining away." if with_ping else ""),
                            reveal, [qi, 6]))
    assert [f"{x:.4f}" for x in results[False][:2]] == ["0.0830", "0.1620"] and f"{results[False][2]:.3f}" == "0.339"
    assert [f"{x:.4f}" for x in results[True][:2]] == ["0.0235", "0.1170"] and f"{results[True][2]:.3f}" == "0.167"
    sol = [("table", ["Overload", "Network", "Product", "Value"], tables[0]),
           ("table", ["Overload", "Network", "Product (with ping)", "Value"], tables[1]),
           ("p", "The network needs 1 + 1 + 4 + 2 = 8 numbers. A full table of four yes/no events needs 2⁴ − 1 = 15."),
           ("p", "P(Overload | Slow) = 0.0830 ÷ 0.2450 = 0.339. High ping is left out, because it is not an ancestor of Overload or Slow."),
           ("p", "P(Overload | Slow, Ping) = 0.0235 ÷ 0.1405 = 0.167. The high ping makes a network problem likely, and the network problem explains the slow page, so the overload is less needed: explaining away.")]
    body = sheet(15, net_svg(nodes, CW_NET_EDGES), [
        "How many numbers does this network need? How many would a full table of the four events need?",
        "We see a <strong>slow page</strong>. Compute P(Overload | Slow). Which node is hidden, and which node can you leave out?",
        "Write the four products, the two sums, and normalise.",
        "Now the ping is also <strong>high</strong>. Compute P(Overload | Slow, Ping).",
        "The belief in Overload went down. Explain why in one sentence.",
    ], ["Overload", "Network", "Product", "Value"]) + cw_player("enum", sol, frames)
    return ("Classwork • A Bayesian network", body, note(
        "Fifteen minutes. This is the review question about the slow web page, now with numbers.\n\nQuestion 2 has a trap: High ping is hidden, but it can be left out, because nothing we ask or know depends on it. If a student keeps it, the result is still right, because its numbers add up to 1, but the work doubles.\n\nQuestion 4 is the point of the whole exercise. A new symptom lowers the belief in one cause, because it supports the other cause. Students have seen this in Simulation 8 with the sprinkler.",
        "Network monitoring tools do this kind of diagnosis: several possible causes, several symptoms, and the most likely cause first.",
        "Two suspects and a broken window. A neighbour saw the first suspect nearby, so the second one looks less guilty.",
        "Which result do you expect for P(Network | Slow, Ping)? Higher or lower than P(Network) = 0.2?",
        "Much higher: 0.1134 + 0.0171 = 0.1305 out of 0.1405, about 0.93.",
        "Students multiply all four tables also in question 2. Ping is not evidence there, so its table is not used.",
        "", moves=["Let half of the class do question 2 and the other half question 4, then compare.", "Play the walkthrough and pause at the last frame of each question."],
    ), sol)


# ================================================================ 8. inheritance
ANIMALS = {
    "Animal": (None, "", 480, [("alive", "yes"), ("legs", "4"), ("covering", "skin")]),
    "Bird": ("Animal", "is a", 480, [("legs", "2"), ("flies", "yes"), ("covering", "feathers")]),
    "Penguin": ("Bird", "is a", 250, [("flies", "no"), ("home", "Antarctica")]),
    "Danphe": ("Bird", "is a", 710, [("colour", "many colours"), ("home", "Himalaya")]),
    "Pingu": ("Penguin", "instance of", 250, [("home", "zoo")]),
    "Kanchha": ("Danphe", "instance of", 710, [("age", "3 years")]),
}
CW_INH = [("Pingu", "flies", ["Pingu", "Penguin"], "no"),
          ("Kanchha", "flies", ["Kanchha", "Danphe", "Bird"], "yes"),
          ("Pingu", "legs", ["Pingu", "Penguin", "Bird"], "2"),
          ("Pingu", "home", ["Pingu"], "zoo"),
          ("Kanchha", "alive", ["Kanchha", "Danphe", "Bird", "Animal"], "yes"),
          ("Kanchha", "eats", ["Kanchha", "Danphe", "Bird", "Animal"], None)]


def inherit_classwork():
    rows, frames = [], []

    def run(defs, qi, who, slot, label):
        path, (at, val) = inherit(defs, who, slot)
        for i, k in enumerate(path):
            here = k == at
            last = i == len(path) - 1
            if here:
                say = f"{label} <b>{slot}</b> of {who}? <b>{k}</b> has it: <b>{val}</b>. " + ("Stored at the frame itself." if i == 0 else _wins(defs, k, slot))
            elif last:
                say = f"{label} <b>{slot}</b> of {who}? <b>{k}</b> is the top frame and has no “{slot}”. The answer is <b>unknown</b>."
            else:
                say = f"{label} <b>{slot}</b> of {who}? <b>{k}</b> has no “{slot}”. Follow <b>{defs[k][1]}</b> one frame up."
            done = here or last
            foot = f"{who} · {slot}?" + (f"  →  {val or 'unknown'}" if done else "")
            frames.append(frame(frames_svg(defs, path[:i + 1], (k, slot) if here else None, k, foot=foot), say,
                                [qi + 1 if done else qi], [0, qi] if done else None))
        return path, at, val

    for qi, (who, slot, want_path, want) in enumerate(CW_INH):
        path, at, val = run(ANIMALS, qi, who, slot, f"Question {qi + 1}:")
        assert (path, val) == (want_path, want), (who, slot, path, val)
        rows.append([f"{slot} of {who}?", " → ".join(path), at or "nowhere", val or "unknown"])
    broken = {k: (v if k != "Penguin" else (v[0], v[1], v[2], [s for s in v[3] if s[0] != "flies"])) for k, v in ANIMALS.items()}
    path, at, val = run(broken, len(CW_INH), "Pingu", "flies", "Task 3, “flies: no” deleted from Penguin:")
    assert (path, val) == (["Pingu", "Penguin", "Bird"], "yes")
    rows.append(["flies of Pingu? (no exception)", " → ".join(path), at, "yes: wrong, and no error"])
    frames[-1]["say"] += " <b>Wrong for a penguin, and there is no error message.</b> The default of Bird was used, because the exception was missing."
    sol = [("table", ["Question", "Frames visited", "Found at", "Answer"], rows),
           ("p", "The value nearest to the asked frame wins: Pingu's home is zoo, not Antarctica; a penguin does not fly, although birds do."),
           ("p", "Kanchha eats: no frame has the slot, so the answer is unknown. It is not no."),
           ("p", "Without the exception, Pingu flies = yes. A default gives a normal-looking answer, so a forgotten exception is hard to notice.")]
    body = sheet(10, frames_svg(ANIMALS), [
        "Answer each question by inheritance. Write the frames that the search visits, in order: "
        "<strong>(1)</strong> Pingu flies? <strong>(2)</strong> Kanchha flies? <strong>(3)</strong> Pingu legs? <strong>(4)</strong> Pingu home? <strong>(5)</strong> Kanchha alive? <strong>(6)</strong> Kanchha eats?",
        "For each answer, say where it was found. Which answers overrode a default?",
        "Somebody deletes <code>flies: no</code> from Penguin. Ask question 1 again. What goes wrong, and would the system warn you?",
    ], ["Question", "Frames visited", "Found at", "Answer"]) + cw_player("inherit", sol, frames)
    return ("Classwork • Inheritance in frames", body, note(
        "Ten minutes. The Danphe, the Himalayan monal, is the national bird of Nepal, and it can fly. Pingu the penguin can not.\n\nQuestion 4 checks that students stop at the first value: Pingu's own frame says zoo, so Antarctica is never seen.\n\nQuestion 6 checks the difference between unknown and no. Question 3 of the tasks is the lesson of the whole slide: a missing exception gives a wrong answer that looks completely normal.",
        "Object-oriented programs work the same way: a method that a subclass does not override is taken from the parent class.",
        "Asking at home: first your own room, then the family, then the village custom.",
        "Where would you store “breathes: yes” so that it is written only once?",
        "At Animal, the most general frame where it is true for all.",
        "The search stops at the top frame. It stops at the first frame with a value.",
        "", moves=["Let students point at the frame where each search stops before you play it."],
    ), sol)


CLASSWORK = {"tt": tt_classwork, "unify": unify_classwork, "fc": fc_classwork, "cnf": cnf_classwork, "res": res_classwork,
             "bayes": bayes_classwork, "enum": enum_classwork, "inherit": inherit_classwork}
