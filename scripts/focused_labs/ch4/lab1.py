from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_01_Logic_and_Bayesian_Reasoning"
REF = "reference_logic.py"


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(1, "Logic and Bayesian reasoning: truth tables, resolution, enumeration",
                "A release pipeline has rules: *if lint and unit tests pass, the tests pass; if the tests pass and the review "
                "is approved, we may merge; if we may merge and there is no freeze, we deploy.* Can the computer **prove** "
                "that we may merge? You write two ways to prove it, and then one way to reason when things are only "
                "**probable**.",
                [("0–8 min", "Sentences in Python", "nothing: look and try"),
                 ("8–30 min", "**Part 1** Truth-table entailment", "`pl_true`, `tt_entails`"),
                 ("30–55 min", "**Part 2** Resolution", "`resolve`, `pl_resolution`"),
                 ("55–72 min", "**Part 3** Bayesian network: inference by enumeration", "`joint_probability`, `enumeration_ask`"),
                 ("72–75 min", "Finish", "your comparison")]),

        md("""---
## Sentences in Python (0–8 min)

A **symbol** is a string, `"Merge"`. A longer sentence is a tuple: the operator first, then its parts.

| Logic | Python tuple | Typed with `expr` |
|---|---|---|
| ¬A | `("not", "A")` | `expr("~A")` |
| A ∧ B ∧ C | `("and", "A", "B", "C")` | `expr("A & B & C")` |
| A ∨ B | `("or", "A", "B")` | `expr("A | B")` |
| A ⇒ B | `("implies", "A", "B")` | `expr("A => B")` |
| A ⇔ B | `("iff", "A", "B")` | `expr("A <=> B")` |

A **model** is a dict that gives every symbol a value: `{"A": True, "B": False}`. Helpers: `show(sentence)` writes it in the usual notation, `symbols_in(s1, s2)` lists the symbols, `release_kb()` is the KB of the pipeline as one sentence."""),
        code('''kb = release_kb()
print(show(kb))
print(kb)
print(symbols_in(kb, expr("Deploy")))'''),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Truth-table entailment (8–30 min)

**KB ⊨ α** (KB entails α) means: α is true in **every** model in which KB is true.

**The steps** (TT-ENTAILS)

1. List the symbols of KB and α.
2. Go through every model: every combination of True and False for these symbols, 2<sup>n</sup> in all.
3. If KB is true in the model and α is false, return **False**: this model is a counterexample.
4. After all models, return **True**.

`pl_true(sentence, model)` computes the value of a sentence in one model. It calls itself for the parts: a symbol is looked up in `model`; `not` negates; `and` needs all parts true (use `all(...)`); `or` needs one (`any(...)`); A ⇒ B is false only when A is true and B is false; A ⇔ B is true when both have the same value.

**Rules for your code**: in `tt_entails`, call `pl_true(kb, model)` and `pl_true(alpha, model)`. `itertools.product([True, False], repeat=n)` gives all 2<sup>n</sup> rows."""),
        task(solution, "# Part 1a: write pl_true. Then run this cell.",
             stub("pl_true", "sentence, model", "True if sentence is true in model, else False."),
             REF, ["pl_true"], "check_pl_true(pl_true)"),
        hints("""`if isinstance(sentence, str): return model[sentence]`. Otherwise `op, *args = sentence` gives the operator and the list of parts.""",
              """For `and`: `return all(pl_true(a, model) for a in args)`. For `implies`: `return (not pl_true(args[0], model)) or pl_true(args[1], model)`."""),
        q("Q1 · predict.", "The KB has 7 symbols: Deploy, Freeze, Lint, Merge, Review, Tests, Unit. How many rows has the truth table? In how many of them is the KB true?",
          "2<sup>7</sup> = 128 rows. The KB is true in only 3 of them. Lint, Unit and Review are facts, so Tests and Merge must be true. If Freeze is false, Deploy must be true; if Freeze is true, Deploy can be true or false. The animation shows these rows in green or red."),
        task(solution, "# Part 1b: write tt_entails. Then run this cell.\nimport itertools",
             stub("tt_entails", "kb, alpha", "True if kb entails alpha: alpha is true in every model of kb."),
             REF, ["tt_entails"], "check_tt_entails(tt_entails)"),
        hints("""`symbols = symbols_in(kb, alpha)`, then `for values in itertools.product([True, False], repeat=len(symbols)):` and `model = dict(zip(symbols, values))`.""",
              """Inside the loop only one test: `if pl_true(kb, model) and not pl_true(alpha, model): return False`. After the loop `return True`."""),
        q("Q2 · explain.", "Play the animation. In how many rows is the KB true? Why is *KB ⊨ Deploy* false, although Deploy is true in some of these rows? What would you add to the KB to make it true?",
          "In 3 of the 128 rows. Deploy depends on Freeze, and the KB says nothing about Freeze: in the model with Freeze true and Deploy false the KB is true and α false, so it is a counterexample. Adding the fact ¬Freeze makes KB ⊨ Deploy true."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: Resolution (30–55 min)

A truth table has 2<sup>n</sup> rows: with 50 symbols, too many. **Resolution** proves by **contradiction**: add ¬α to the KB and derive the empty clause □.

A **clause** is a set of literals joined by ∨: `frozenset({"~Tests", "~Review", "Merge"})` is ¬Tests ∨ ¬Review ∨ Merge. Helpers: `clause("~A | B")`, `negate("A")` is `"~A"`, `show_clause(c)`.

**Resolution rule**: from A ∨ B and ¬B ∨ C follows A ∨ C. One complementary pair (B, ¬B) is cancelled.

**The steps** (PL-RESOLUTION)

1. clauses = the clauses of KB, plus the clause {¬α}.
2. new = an empty set.
3. For every pair of clauses (ci, cj): compute all resolvents. If one of them is the **empty clause**, return **True**. Add the resolvents to new.
4. If new contains no clause that is not already in clauses, return **False**.
5. Add new to clauses and go to step 3.

**Rules for your code**: `resolve(ci, cj)` returns a **list** of frozensets, one for each literal of ci whose negation is in cj. `pl_resolution` calls `resolve`. `itertools.combinations(list(clauses), 2)` gives every pair once."""),
        code('''for c in [clause("~Lint | ~Unit | Tests"), clause("~Tests | ~Review | Merge"), clause("Lint")]:
    print(show_clause(c), "   ", c)'''),
        task(solution, "# Part 2a: write resolve. Then run this cell.",
             stub("resolve", "ci, cj", "A list of all resolvents of the clauses ci and cj (frozensets of literals)."),
             REF, ["resolve"], "check_resolve(resolve)"),
        hints("""`for literal in ci: if negate(literal) in cj:` then build `(ci - {literal}) | (cj - {negate(literal)})`.""",
              """Wrap the result in `frozenset(...)`, so that it can be put into a set of clauses later."""),
        q("Q3 · predict.", "The KB has the clauses ¬Lint ∨ ¬Unit ∨ Tests, ¬Tests ∨ ¬Review ∨ Merge, Lint, Unit, Review. Write a proof of Merge by hand: which clauses do you resolve, in which order, to reach □?",
          "Add ¬Merge. Resolve ¬Merge with ¬Tests ∨ ¬Review ∨ Merge: ¬Tests ∨ ¬Review. With Review: ¬Tests. With ¬Lint ∨ ¬Unit ∨ Tests: ¬Lint ∨ ¬Unit. With Lint: ¬Unit. With Unit: □. Five steps (other orders are also right)."),
        task(solution, "# Part 2b: write pl_resolution. Then run this cell.\nimport itertools",
             stub("pl_resolution", "clauses, query", "True if the clauses entail the literal query, by refutation."),
             REF, ["pl_resolution"], "check_resolution(pl_resolution)"),
        hints("""Begin with `clauses = set(clauses) | {frozenset([negate(query)])}` and `new = set()`. Then a `while True:` loop.""",
              """In the loop: a `for ci, cj in itertools.combinations(list(clauses), 2):` with the test for `frozenset()`. After it: `if new <= clauses: return False`, then `clauses |= new`."""),
        q("Q4 · explain.", "Play the animation. Compare it with your proof by hand. How many pairs did your search try, and how many of the resolvents were needed for the proof? Why does resolution prove Merge but not Deploy?",
          "The proof uses five resolvents, but the search tried far more pairs (the check shows the number) because it resolves every pair in every round. Deploy needs ¬Freeze, which is not in the KB, so no combination of clauses leads to □: a round brings nothing new and the search returns False."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: Bayesian network, inference by enumeration (55–72 min)

Logic says *true* or *false*. Often we only know *how likely*. The network: a **burglary** or an **earthquake** can set off the **alarm**; then **John** or **Mary** may call. Each variable has a table: its probability given its parents."""),
        code("network()"),
        md("""**The full joint distribution** is the product of the tables:

P(b, e, a, j, m) = P(b) · P(e) · P(a | b, e) · P(j | a) · P(m | a)

**The steps** (ENUMERATION-ASK) for P(X | e)

1. The **hidden** variables are all variables that are neither X nor in the evidence e.
2. For x = True and x = False: sum P(x, e, h) over every combination h of the hidden variables.
3. **Normalise**: divide both sums by their total, so that they add up to 1.

**Rules for your code**

- `joint_probability(bn, assignment)` multiplies `bn.p(var, assignment[var], assignment)` over all `bn.variables`. `assignment` gives every variable a value.
- `enumeration_ask(bn, X, evidence)` calls `joint_probability` for every term and returns `{True: ..., False: ...}`."""),
        task(solution, "# Part 3a: write joint_probability. Then run this cell.",
             stub("joint_probability", "bn, assignment", "P(all variables have the values in assignment)."),
             REF, ["joint_probability"], "check_joint(joint_probability)"),
        hints("""`p = 1.0`, then `for var in bn.variables: p *= bn.p(var, assignment[var], assignment)`.""",
              """`bn.p` looks up the values of the parents in `assignment` itself, so pass the whole assignment."""),
        q("Q5 · predict.", "Both John and Mary call. Is a burglary now likely (more than 50 %)? Write your guess as a percentage.",
          "No: P(Burglary | j, m) is only about 28 %. Burglaries are very rare (0.1 %), and the alarm also rings for earthquakes and by itself, so even two calls leave a burglary less likely than not."),
        task(solution, "# Part 3b: write enumeration_ask. Then run this cell.\nimport itertools",
             stub("enumeration_ask", "bn, X, evidence", "P(X | evidence) as a dict {True: p, False: 1 - p}."),
             REF, ["enumeration_ask"], "check_enumeration(enumeration_ask)"),
        hints("""`hidden = [v for v in bn.variables if v != X and v not in evidence]`. For every `values` in `itertools.product([True, False], repeat=len(hidden))`: `assignment = {**evidence, X: x, **dict(zip(hidden, values))}`.""",
              """Keep two sums, one for x = True and one for x = False. At the end `alpha = 1 / (sum_true + sum_false)`."""),
        q("Q6 · explain.", "Play the animation. How many terms were summed for P(Burglary | j, m), and why that many? What is P(Burglary | j, m)? With 30 Boolean variables and one query, how many terms would enumeration need?",
          "8 terms: 2 values of Burglary times 2 × 2 values of the hidden variables Earthquake and Alarm. P(Burglary | j, m) = 0.284. With 30 variables, about 2 × 2<sup>28</sup>, roughly half a billion terms, each a product of 30 numbers: enumeration is exponential, like the truth table."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (72–75 min)"),
        q("Q7 · conclude.", "Compare the three methods.\n\n| | answers | work grows with | good for |\n|---|---|---|---|\n| Truth table | | | |\n| Resolution | | | |\n| Enumeration | | | |",
          "Truth table: true/false, grows with 2<sup>n</sup> models, good for small KBs and to check by hand. Resolution: true/false, needs only the clauses that lead to □ but may try many pairs; good for larger KBs, it is the basis of logic programming. Enumeration: a probability, grows with 2<sup>hidden</sup>; good for small networks, larger ones need variable elimination or sampling."),
        submission([("Part 1: pl_true and tt_entails work (Done), Q1, Q2", 8),
                    ("Part 2: resolve and pl_resolution work (Done), Q3, Q4", 8),
                    ("Part 3: joint probability and enumeration work (Done), Q5, Q6", 6),
                    ("Q7: comparison", 3)]),
    ]
