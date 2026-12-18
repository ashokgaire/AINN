"""Chapter 4, Lab 1, the Prolog option: the same knowledge and the same questions as the Python lab, in SWI-Prolog."""
import re
from pathlib import Path

from parts import CONTEXT, code, header, hints, md, question, submission

NAME = "Lab_01_Logic_and_Bayesian_Reasoning_Prolog"
YOURS = "% ---- your rules"


def reference(part):
    """One section of reference_prolog.pl: the model rules of one file."""
    text = (Path(CONTEXT["dir"]) / "reference_prolog.pl").read_text()
    found = dict((m.group(1), m.group(2).strip()) for m in
                 re.finditer(r"^% =+ (\w+) =+\n(.*?)(?=^% =+ \w+ =+\n|\Z)", text, re.S | re.M))
    return found[part]


def prolog_task(solution, file, part, given, todo, questions):
    """A Prolog cell: the given facts, the student's rules (or the model rules), then the questions ?- ..."""
    body = reference(part) if solution else todo.strip("\n")
    return code(f"%%prolog {file}\n{given.strip()}\n\n{YOURS} (below this line) ----\n{body}\n\n\n{questions.strip()}")


RELEASE = """% Part 1: the release pipeline.   Given: the facts. They are dynamic, so that the check can add and remove them.
:- dynamic lint/0, unit/0, review/0, freeze/0.
lint.          % the linter passed
unit.          % the unit tests passed
review.        % the review is approved
% freeze is NOT a fact: nobody has said that there is a code freeze."""

COURSES = """% Part 2: course prerequisites.   Given: requires(Course, Pre): Course requires Pre directly.
requires(programming_2, programming_1).
requires(data_structures, programming_2).
requires(data_structures, discrete_math).
requires(ai, data_structures).
requires(ai, probability).
requires(probability, calculus).
requires(neural_networks, ai).
requires(neural_networks, linear_algebra).
requires(linear_algebra, calculus).

% passed(Student, Course)
passed(asha, programming_1).
passed(asha, programming_2).
passed(asha, discrete_math).
passed(asha, calculus).
passed(bibek, programming_1).
passed(bibek, calculus)."""

ALARM = """% Part 3: the burglar alarm network.   Given: the network, the tables and two helpers. Values are t and f.
variables([burglary, earthquake, alarm, john_calls, mary_calls]).     % parents before children

parents(burglary, []).
parents(earthquake, []).
parents(alarm, [burglary, earthquake]).
parents(john_calls, [alarm]).
parents(mary_calls, [alarm]).

% cpt(Var, ValuesOfTheParents, P):  P(Var = t | the parents have these values)
cpt(burglary, [], 0.001).
cpt(earthquake, [], 0.002).
cpt(alarm, [t, t], 0.95).
cpt(alarm, [t, f], 0.94).
cpt(alarm, [f, t], 0.29).
cpt(alarm, [f, f], 0.001).
cpt(john_calls, [t], 0.90).
cpt(john_calls, [f], 0.05).
cpt(mary_calls, [t], 0.70).
cpt(mary_calls, [f], 0.01).

% An assignment is a list of pairs Var-Value, for example [burglary-f, alarm-t, john_calls-t].
% prob(Var, X, A, P):  P = P(Var = X | the values of the parents of Var in the assignment A)
prob(Var, X, A, P) :-
    parents(Var, Ps),
    findall(V, (member(Q, Ps), member(Q-V, A)), Vs),
    cpt(Var, Vs, PTrue),
    ( X == t -> P = PTrue ; P is 1 - PTrue ).

% assign(Vars, A):  A gives t or f to every variable in Vars. Backtracking gives all 2^n assignments.
assign([], []).
assign([V|Vs], [V-X|A]) :- member(X, [t, f]), assign(Vs, A)."""

HOW = """### How this lab works

1. Read the **steps**. They are the steps of the lecture and the exam; here Prolog carries them out, and you write the knowledge.
2. Every task cell is a **Prolog file**. Its first line, for example `%%prolog release.pl`, saves the cell as `release.pl` and loads it into **SWI-Prolog**, the real Prolog system. Do not change that line.
3. The facts are given. Write **your rules below the line** `% ---- your rules`.
4. Lines that begin with `?-` are **questions**. Prolog answers them under the cell, as at its prompt: every answer, separated by `;`, or **false.** Add your own questions whenever you want to try something.
5. Then comes the **check**: **Done**, **Not yet** (the first thing that is wrong, in plain words) or **TODO**. Below it is an **animation of the proof Prolog made with your rules**: every goal with the ports **CALL, EXIT, FAIL, REDO**, the same ports that `trace` shows in SWI-Prolog. Press **Play**, or step with **▶|**.
6. Answer the question under the cell. Marks are for working rules and for your answers, not for running cells.

Stuck for five minutes? Open **Hint 1**, then **Hint 2**. You must be able to explain every clause that you hand in.

> **Prolog outside the notebook.** The cells write the files `release.pl`, `courses.pl`, `alarm.pl` next to this notebook. Open one in SWI-Prolog (`swipl courses.pl`, then type `?- needs(ai, P).` and press `;` for the next answer, or `?- trace, deploy.` to step through a proof), or paste it into SWISH, the online Prolog at https://swish.swi-prolog.org."""


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header("1 · Prolog option", "Logic and Bayesian reasoning in Prolog: rules, unification, enumeration",
                "This is the **Prolog option** of Lab 1: the same knowledge as the Python lab, but now you do not write the "
                "proof procedure. **Prolog is one.** You write facts and rules, and Prolog proves your questions by "
                "resolution, from the denied goal, as in the lecture. A release pipeline (*if lint and unit tests pass, the "
                "tests pass; …*), the prerequisites of courses, and the burglar alarm network: you write them as Prolog "
                "programs and watch Prolog reason with them.",
                [("0–10 min", "Facts, rules and questions", "nothing: run, read, try"),
                 ("10–28 min", "**Part 1** Horn clauses and backward chaining", "`tests`, `merge`, `deploy`"),
                 ("28–52 min", "**Part 2** Unification and recursion", "`needs/2`, `missing/3`"),
                 ("52–72 min", "**Part 3** Bayesian network: inference by enumeration", "`joint/2`, `enumeration_ask/3`"),
                 ("72–75 min", "Finish", "your comparison")],
                colab_note=" In Colab the cell also installs SWI-Prolog, once per session (about 30 seconds). On your own "
                           "computer install SWI-Prolog first: see `ch4_lab1_prolog_requirements.txt`.",
                how=HOW),

        md("""---
## Facts, rules and questions (0–10 min)

A Prolog program is a knowledge base of **Horn clauses**. Prolog reads `:-` as ⇐ (*if*) and the comma as ∧.

| Logic | Prolog | Read it as |
|---|---|---|
| Person(Asha) | `person(asha).` | a **fact** |
| ∀y Person(y) ∧ HasCard(y) ⇒ MayEnter(y) | `may_enter(Y) :- person(Y), has_card(Y).` | a **rule**: head `:-` body |
| ∃w MayEnter(w)? | `?- may_enter(W).` | a **question**: find a W |
| ¬HasCard(x)? | `\\+ has_card(X)` | **not provable** (see Part 1) |

Names of things and predicates begin with a **small** letter (`asha`, `may_enter`); **variables** begin with a **capital** letter (`Y`, `Who`). Every clause ends with a **full stop**.

The lab door of the lecture's classwork: run the cell. Then add a question of your own, for example *who has a card?*"""),
        code("""%%prolog lab_door.pl
person(asha).
person(bibek).
has_card(asha).
may_enter(Y) :- person(Y), has_card(Y).

?- may_enter(asha).
?- may_enter(bibek).
?- may_enter(Who).
?- person(X), \\+ has_card(X)."""),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Horn clauses and backward chaining (10–28 min)

The release rules: *if lint passes and the unit tests pass, the tests pass. If the tests pass and the review is approved, we may merge. If we may merge and there is no freeze, we deploy.* In Prolog each rule is one clause; *there is no freeze* is `\\+ freeze`.

**The steps** (how Prolog answers `?- G.`: backward chaining, SLD resolution)

1. The **goal list** is the question: [G]. (In resolution: we add ¬G and look for the empty clause.)
2. Take the **first** goal of the list. Find the **first** clause, from the top of the file, whose **head unifies** with it.
3. Replace the goal by the **body** of that clause, its goals from left to right, with the unifier θ applied. A fact has no body, so the goal just disappears.
4. A goal `\\+ A` succeeds if `A` **cannot** be proved (a proof of A is tried and fails).
5. If no clause matches, **backtrack**: go back to the last goal that still has an untried clause, and try the next one.
6. The goal list is **empty**: the question is proved (the empty clause □). Nothing left to try: the answer is **false**.

**Your task**: write the three rules `tests`, `merge` and `deploy`. The check asks them in four situations, for example with the fact `freeze` added."""),
        prolog_task(solution, "release.pl", "release", RELEASE,
                    "% tests : the tests pass if lint passes and the unit tests pass\n"
                    "% merge : ...\n% deploy: ...",
                    "?- tests.\n?- merge.\n?- deploy."),
        hints("""A rule with two conditions: `head :- condition1, condition2.` For example `tests :- lint, unit.`""",
              """`deploy :- merge, \\+ freeze.` Here `\\+ freeze` means *freeze cannot be proved*. Because `freeze` is declared dynamic but has no clauses, Prolog finds no proof and `\\+ freeze` succeeds."""),
        q("Q1 · predict.", "In the lecture, the truth table showed that this KB does **not** entail Deploy: the model with Freeze true and Deploy false is a counterexample. What will Prolog answer to `?- deploy.`? Write your guess before you run the cell.",
          "Prolog answers **true**. It does not look at models: it tries to prove `freeze`, finds no clause, and so `\\+ freeze` succeeds."),
        q("Q2 · explain.", "Play the animation. In which order did Prolog prove the goals? Why does Prolog say *true* for deploy, when logic says *not entailed*? When is this reasonable for a release pipeline, and when is it dangerous?",
          "deploy → merge → tests → lint, unit → review → \\+ freeze (freeze fails, so \\+ freeze exits) → deploy exits. Prolog uses **negation as failure** under the **closed-world assumption**: what cannot be proved is taken as false. Logic leaves Freeze open: it is neither true nor false in the KB, so Deploy does not follow. The assumption is reasonable when the KB is complete (every freeze is always entered as a fact), and dangerous when facts may be missing: a freeze that nobody entered would let Prolog deploy."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: Unification and recursion (28–52 min)

Now predicate logic: rules with **variables**. To match a goal with the head of a clause, Prolog **unifies** them.

**The steps** of unification (as in the lecture)

1. If the predicate names differ, or the number of arguments differs: **fail**.
2. Take the next pair of arguments, from left to right. **Apply θ** (found so far) to both.
3. If the two terms are equal, go on with the next pair.
4. If one is a **variable** v and the other a term t: add **v/t** to θ.
5. Otherwise **fail**: two different constants.
6. When all pairs agree, θ is the **most general unifier**.

(Prolog leaves out the occurs check of the lecture, to be fast. Try `?- X = f(X).` at the end.)

**Recursion.** *A course needs every course that it requires directly, and everything that those courses need.* That is two clauses:

1. **Base case**: C needs P if C requires P.
2. **Recursive case**: C needs P if C requires some M, and M needs P.
3. In the recursive clause put the **fact first** (`requires`) and the **recursive call last**. Prolog proves the body from left to right: a rule that calls itself first never gets to anything else.

**Your task**: write `needs(Course, Pre)`, and `missing(Student, Course, Pre)`: Pre is needed for Course and the student has not passed it."""),
        prolog_task(solution, "courses.pl", "courses", COURSES,
                    "% needs(C, P)     : C needs P, directly or through other courses (two clauses)\n"
                    "% missing(S, C, P): P is needed for C, and S has not passed P",
                    "?- needs(ai, P).\n?- needs(neural_networks, calculus).\n?- missing(bibek, ai, P)."),
        hints("""The base case is one line: `needs(C, P) :- requires(C, P).` The recursive case has two goals in its body, the first one is `requires(C, M)`.""",
              """`missing(S, C, P) :- needs(C, P), \\+ passed(S, P).` The order matters: first find a P with needs, then test it. `\\+` with a variable that has no value yet does not do what you want."""),
        q("Q3 · predict.", "Prolog asks `?- needs(neural_networks, P).` and tries your recursive clause `needs(C, P1) :- requires(C, M), needs(M, P1).` (variables renamed apart). What is θ? Which goals form the new goal list? What is the first answer for P?",
          "θ = {C/neural_networks, P1/P}. New goals: `requires(neural_networks, M), needs(M, P)`. But the base clause comes first, so the very first answer is P = ai (neural_networks requires ai directly), then P = linear_algebra; the recursive clause only runs on backtracking."),
        q("Q4 · explain.", "Play the animation of `?- needs(neural_networks, calculus).` Where does Prolog backtrack, and why? Then make clause 2 **left-recursive**: `needs(C, P) :- needs(M, P), requires(C, M).` Run the cell. What happens and why? Put it back. Why does `?- needs(neural_networks, P).` give calculus twice?",
          "It goes down neural_networks → ai → data_structures → programming_2 → programming_1, finds no way to calculus there, and backtracks (REDO) to the next choice: discrete_math, then probability → calculus succeeds. Left-recursive: `needs(M, P)` calls needs again with a fresh variable before any requires is tested, so it calls itself forever until the stack is full (stack overflow); logically the clause is the same, but Prolog's left-to-right, depth-first search never ends. calculus is found twice because there are two proofs: through ai → probability and through linear_algebra. Prolog gives one answer per proof."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: Bayesian network, inference by enumeration (52–72 min)

Logic says *true* or *false*. Often we only know *how likely*. The network of the lecture: a **burglary** or an **earthquake** can set off the **alarm**; then **John** or **Mary** may call. The tables are given as `cpt/3` facts, and `prob/4` looks up P(Var = X | its parents) in an assignment.

**The full joint distribution** is the product of the tables: P(b, e, a, j, m) = P(b) · P(e) · P(a | b, e) · P(j | a) · P(m | a)

**The steps** (ENUMERATION-ASK) for P(X | e)

1. The **hidden** variables are all variables that are neither X nor in the evidence e.
2. For x = t and x = f: sum P(x, e, h) over every assignment h of the hidden variables.
3. **Normalise**: divide both sums by their total, so that they add up to 1.

**Prolog tools for it**: recursion over a list (`[V|Vs]`), arithmetic with `is` (`P is PV * Rest`), and **all answers by backtracking**: `findall(P, Goal, Ps)` collects P for every proof of Goal, `sum_list(Ps, S)` adds them. `assign(Hidden, H)` is given: on backtracking it gives every assignment.

**Your task**: write `joint(A, P)`, P = the joint probability of a full assignment A, and `enumeration_ask(X, E, D)` with D = `[t-PTrue, f-PFalse]`. You may write helper predicates."""),
        prolog_task(solution, "alarm.pl", "alarm", ALARM,
                    "% joint(A, P)            : P = the product of prob(V, X, A, PV) over all variables V\n"
                    "% enumeration_ask(X, E, D): D = [t-PTrue, f-PFalse], P(X | evidence E)",
                    "?- assign([burglary, alarm], H).\n"
                    "?- joint([burglary-f, earthquake-f, alarm-t, john_calls-t, mary_calls-t], P).\n"
                    "?- enumeration_ask(burglary, [john_calls-t, mary_calls-t], D)."),
        hints("""`joint(A, P) :- variables(Vs), product(Vs, A, P).` Then write `product/3` with two clauses: the empty list gives `1.0`; for `[V|Vs]` find the value with `member(V-X, A)`, get `prob(V, X, A, PV)`, recurse on `Vs`, and multiply with `is`.""",
              """Hidden: `findall(V, (member(V, Vs), V \\== X, \\+ member(V-_, E)), Hidden)`. One sum: `findall(P, (assign(Hidden, H), append([X-t|E], H, A), joint(A, P)), Ps), sum_list(Ps, St)`. The same with `X-f`, then `PT is St / (St + Sf)`."""),
        q("Q5 · predict.", "Both John and Mary call. Is a burglary now likely (more than 50 %)? Write your guess as a percentage.",
          "No: P(burglary | j, m) is only about 28 %. Burglaries are very rare (0.1 %), and the alarm also rings for earthquakes and by itself, so even two calls leave a burglary less likely than not."),
        q("Q6 · explain.", "Play the animation. How many times was your `joint/2` called for P(burglary | j, m), and why that many? Which part of your program produced the different assignments: where is the loop?",
          "8 calls: 2 values of burglary times 2 × 2 values of the hidden variables earthquake and alarm. There is no loop in the program: `findall` asks for every proof of `assign(Hidden, H), …, joint(A, P)`, and Prolog's **backtracking** into `member(X, [t, f])` inside `assign/2` produces the next assignment each time. P(burglary | j, m) = 0.284."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (72–75 min)"),
        q("Q7 · conclude.", "Compare Prolog with the algorithms of the lecture. First try `?- X = f(X).` and `?- unify_with_occurs_check(X, f(X)).` in any cell.\n\n| | Lecture | Prolog |\n|---|---|---|\n| proof | resolution refutation | |\n| not | ¬ | |\n| unification | with the occurs check | |",
          "Proof: the lecture resolves any pair of clauses; Prolog uses only Horn clauses and always resolves the **first goal** with the **first matching clause**, depth-first with backtracking (SLD resolution): fast and goal-directed, but it can loop (left recursion) where resolution would not. Not: ¬ is classical negation; `\\+` is negation as failure (*not provable*), correct only under the closed-world assumption. Unification: Prolog skips the occurs check, so `X = f(X)` succeeds with an infinite (cyclic) term; `unify_with_occurs_check` fails as in the lecture."),
        submission([("Part 1: tests, merge and deploy work (Done), Q1, Q2", 7),
                    ("Part 2: needs and missing work (Done), Q3, Q4", 9),
                    ("Part 3: joint and enumeration_ask work (Done), Q5, Q6", 6),
                    ("Q7: comparison", 3)],
                   extra=" Also hand in the three files `release.pl`, `courses.pl` and `alarm.pl` that the cells wrote."),
    ]
