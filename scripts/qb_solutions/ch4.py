"""Chapter 4 · Knowledge Representation and Reasoning — full solutions to the long questions."""

from itertools import product

from figures import diagram
from past_papers_data import QUESTIONS

PP = {q["id"]: q["answer"] for q in QUESTIONS}

# ---------------------------------------------------------------- figures
RESOLUTION_SOCRATES = diagram(
    {
        "g": (110, 30, "¬Mortal(Socrates)", {"kind": "out", "w": 160}),
        "r": (340, 30, "¬Human(x) ∨ Mortal(x)", {"w": 190}),
        "a": (225, 105, "¬Human(Socrates)", {"kind": "mem", "w": 160}),
        "f": (440, 105, "Human(Socrates)", {"w": 150}),
        "e": (330, 180, "□  (contradiction)", {"kind": "agent", "w": 170, "bold": True}),
    },
    [("g", "a"), ("r", "a", "{x/Socrates}", {"lx": 40}), ("a", "e"), ("f", "e")],
    560, 210, "Resolution refutation: the negated goal resolves to the empty clause, so Mortal(Socrates) is proved.",
)

RESOLUTION_KIRAN = diagram(
    {
        "g": (90, 30, "¬Older(Kiran,Sachin)", {"kind": "out", "w": 170}),
        "r5": (330, 30, "¬Parent(x,y) ∨ ¬Alive(x) ∨ Older(x,y)", {"w": 280}),
        "s7": (210, 100, "¬Parent(Kiran,Sachin) ∨ ¬Alive(Kiran)", {"kind": "mem", "w": 300}),
        "f2": (500, 100, "Alive(Kiran)", {"w": 120}),
        "s8": (300, 170, "¬Parent(Kiran,Sachin)", {"kind": "mem", "w": 190}),
        "r4": (540, 170, "¬Mother(x,y) ∨ Parent(x,y)", {"w": 220}),
        "s9": (370, 240, "¬Mother(Kiran,Sachin)", {"kind": "mem", "w": 190}),
        "f1": (590, 240, "Mother(Kiran,Sachin)", {"w": 180}),
        "e": (470, 305, "□", {"kind": "agent", "w": 70, "bold": True}),
    },
    [("g", "s7"), ("r5", "s7", "{x/Kiran, y/Sachin}", {"lx": 70}), ("s7", "s8"), ("f2", "s8"), ("s8", "s9"),
     ("r4", "s9", "{x/Kiran, y/Sachin}", {"lx": 60}), ("s9", "e"), ("f1", "e")],
    690, 330, "Resolution tree for Older(Kiran, Sachin).",
)

JANAKPUR_TREE = diagram(
    {
        "root": (60, 120, "Fan", {"kind": "goal", "w": 70}),
        "b": (230, 60, "Born near\nP = 1/29", {"kind": "mem", "w": 120}),
        "nb": (230, 185, "Not born near\nP = 28/29", {"w": 130}),
        "bs": (450, 30, "supports: 7/19\nP = 7/551", {"kind": "agent", "w": 150}),
        "bn": (450, 90, "does not: 12/19", {"w": 150}),
        "ns": (450, 160, "supports: 1/19\nP = 28/551", {"kind": "agent", "w": 150}),
        "nn": (450, 215, "does not: 18/19", {"w": 150}),
    },
    [("root", "b"), ("root", "nb"), ("b", "bs"), ("b", "bn"), ("nb", "ns"), ("nb", "nn")],
    560, 245, "Probability tree. Supporters = 7/551 + 28/551 = 35/551; of these, 7/35 = 1/5 were born near Janakpur.",
)

BUILD_TREE = diagram(
    {
        "all": (70, 120, "1,000\nbuilds", {"kind": "goal", "w": 90}),
        "f": (240, 55, "20 faulty (2%)", {"kind": "out", "w": 140}),
        "c": (240, 185, "980 clean (98%)", {"kind": "agent", "w": 150}),
        "fa": (470, 25, "19 alarms (95%)", {"kind": "out", "w": 150}),
        "fm": (470, 85, "1 missed", {"w": 110}),
        "ca": (470, 155, "49 false alarms (5%)", {"kind": "env", "w": 180}),
        "cq": (470, 215, "931 quiet", {"w": 110}),
    },
    [("all", "f"), ("all", "c"), ("f", "fa"), ("f", "fm"), ("c", "ca"), ("c", "cq")],
    600, 245, "Natural frequencies: 19 + 49 = 68 alarms, of which only 19 are real faults → P(Fault | Alarm) = 19/68 ≈ 28%.",
)

EMAIL_CHAIN = diagram(
    {"np": (50, 50, "¬P", {"kind": "out", "w": 60}), "ne": (260, 50, "¬E", {"w": 60}), "s": (420, 50, "S", {"w": 60}),
     "r": (580, 50, "R", {"kind": "agent", "w": 60})},
    [("np", "ne", "contrapositive\nof E → P"), ("ne", "s", "¬E → S"), ("s", "r", "S → R")],
    630, 95, "Chaining the implications: ¬P → ¬E → S → R, hence ¬P → R.",
)

SEMANTIC_NET = diagram(
    {
        "animal": (330, 30, "Animal", {"kind": "goal", "bold": True}),
        "bird": (170, 105, "Bird\nhas: wings · can: fly", {"kind": "mem", "w": 170}),
        "mammal": (490, 105, "Mammal\nhas: limbs, fur", {"kind": "mem", "w": 160}),
        "penguin": (170, 190, "Penguin\ncan fly: NO", {"kind": "out", "w": 130}),
        "cat": (420, 190, "Cat", {"w": 80}), "rat": (570, 190, "Rat", {"w": 80}),
        "pukke": (170, 275, "Pukke", {"kind": "agent"}), "mitthu": (420, 275, "Mitthu", {"kind": "agent"}),
        "jerry": (570, 275, "Jerry", {"kind": "agent"}),
    },
    [("bird", "animal", "is-a"), ("mammal", "animal", "is-a"), ("penguin", "bird", "is-a"), ("cat", "mammal", "is-a"),
     ("rat", "mammal", "is-a"), ("pukke", "penguin", "instance-of", {"lx": 44}), ("mitthu", "cat", "instance-of", {"lx": 44}),
     ("jerry", "rat", "instance-of", {"lx": 44}), ("mitthu", "pukke", "friend-of", {"both": True})],
    660, 305, "Semantic net: is-a / instance-of arcs carry inheritance; the Penguin node overrides Bird's 'can fly'.",
)

BAYES_NET = diagram(
    {
        "cpu": (140, 40, "High CPU (C)\nP(c) = 0.1", {"kind": "out", "w": 150}),
        "db": (400, 40, "DB overload (D)\nP(d) = 0.2", {"kind": "out", "w": 160}),
        "api": (270, 140, "Slow API (S)", {"kind": "mem", "w": 140}),
        "to": (270, 235, "Request timeout (T)", {"kind": "env", "w": 180}),
        "cpt1": (520, 140, "P(s | C, D)\nc,d: 0.95  c,¬d: 0.80\n¬c,d: 0.70  ¬c,¬d: 0.05", {"shape": "box", "w": 200, "size": 11.5}),
        "cpt2": (520, 235, "P(t | S)\ns: 0.60   ¬s: 0.02", {"shape": "box", "w": 170, "size": 11.5}),
    },
    [("cpu", "api"), ("db", "api"), ("api", "to"), ("cpt1", "api", "", {"dashed": True, "none": True}),
     ("cpt2", "to", "", {"dashed": True, "none": True})],
    640, 270, "Bayesian network for a slow web application: two causes, two symptoms, one CPT per node.",
)

CHAINING = diagram(
    {
        "s": (80, 40, "Student(Asha)\n(fact)", {"kind": "env", "w": 130}),
        "fee": (80, 200, "FeePaid(Asha)\n(fact)", {"kind": "env", "w": 130}),
        "p": (270, 40, "Person(Asha)", {"kind": "mem", "w": 120}),
        "lab": (270, 120, "CanUseLab(Asha)", {"w": 140, "color": "#9aa7b3"}),
        "h": (460, 40, "HasIdentity(Asha)", {"kind": "mem", "w": 150}),
        "ec": (460, 120, "NeedsEmergency-\nContact(Asha)", {"w": 150, "color": "#9aa7b3"}),
        "g": (460, 200, "CanRegister-\nLibrary(Asha)", {"kind": "agent", "w": 150, "bold": True}),
    },
    [("s", "p", "R1"), ("s", "lab", "R4", {"dashed": True}), ("p", "h", "R2"), ("p", "ec", "R5", {"dashed": True}),
     ("h", "g", "R3", {"lx": 16}), ("fee", "g", "R3")],
    560, 240, "Forward chaining fires every rule (dashed = facts derived but irrelevant to the goal); backward chaining "
              "starts at CanRegisterLibrary(Asha) and follows only R3 → R2 → R1.",
)

ONTOLOGY = diagram(
    {
        "thing": (320, 30, "owl:Thing", {"kind": "goal"}),
        "person": (170, 100, "Person", {"kind": "mem"}), "course": (470, 100, "Course", {"kind": "mem"}),
        "student": (90, 180, "Student", {"kind": "mem"}), "teacher": (250, 180, "Teacher", {"kind": "mem"}),
        "asha": (90, 260, "Asha", {"kind": "agent"}), "ai": (470, 260, "AI (CMP 342)", {"kind": "agent", "w": 120}),
        "dis": (320, 145, "disjoint", {"shape": "text", "size": 11, "color": "#b8323e"}),
    },
    [("person", "thing", "subClassOf", {"lx": -30}), ("course", "thing", "subClassOf", {"lx": 30}),
     ("student", "person", "subClassOf", {"lx": -38}), ("teacher", "person", "subClassOf", {"lx": 38}),
     ("asha", "student", "rdf:type", {"lx": 30}), ("ai", "course", "rdf:type", {"lx": 30}),
     ("asha", "ai", "enrolledIn (domain Student, range Course)", {"ly": -12}),
     ("person", "course", "", {"dashed": True, "none": True, "color": "#b8323e"})],
    640, 290, "A small university ontology: classes, subclass axioms, a property with domain and range, and a "
              "disjointness axiom between Person and Course.",
)


# ---------------------------------------------------------------- computed tables
def _cnf_table() -> str:
    t = lambda v: "T" if v else "F"
    rows = ["| P | Q | R | (P∨Q)→R | (¬P∨R)∧(¬Q∨R) | R↔(P∧Q) | (¬R∨P)∧(¬R∨Q)∧(¬P∨¬Q∨R) |",
            "|---|---|---|---|---|---|---|"]
    for p, q, r in product([True, False], repeat=3):
        f1 = (not (p or q)) or r
        c1 = ((not p) or r) and ((not q) or r)
        f2 = r == (p and q)
        c2 = ((not r) or p) and ((not r) or q) and ((not p) or (not q) or r)
        assert f1 == c1 and f2 == c2
        rows.append(f"| {t(p)} | {t(q)} | {t(r)} | {t(f1)} | {t(c1)} | {t(f2)} | {t(c2)} |")
    return "\n".join(rows)


def _bayes_numbers():
    pc, pd = 0.1, 0.2
    ps = {(1, 1): 0.95, (1, 0): 0.80, (0, 1): 0.70, (0, 0): 0.05}
    pt = {1: 0.60, 0: 0.02}
    def p_t_given(var, val):
        tot = 0.0
        for c in (1, 0):
            for d in (1, 0):
                if (var == "c" and c != val) or (var == "d" and d != val):
                    continue
                w = (pc if c else 1 - pc) if var != "c" else 1
                w *= (pd if d else 1 - pd) if var != "d" else 1
                s1 = ps[(c, d)]
                tot += w * (s1 * pt[1] + (1 - s1) * pt[0])
        return tot
    td, tnd = p_t_given("d", 1), p_t_given("d", 0)
    tc, tnc = p_t_given("c", 1), p_t_given("c", 0)
    pt_all = pd * td + (1 - pd) * tnd
    return {"td": td, "tnd": tnd, "tc": tc, "tnc": tnc, "pt": pt_all,
            "pdt": pd * td / pt_all, "pct": pc * tc / pt_all}


B = _bayes_numbers()

LONG = {
    0: RESOLUTION_SOCRATES + "\n\n" + PP["c4-socrates"] + "\n\n### Part 2 — Older(Kiran, Sachin)\n\n" + RESOLUTION_KIRAN
       + "\n\n**Clauses (CNF)**" + PP["c4-kiran"].split("**Clauses (CNF)**", 1)[1],
    1: JANAKPUR_TREE + "\n\n" + PP["c4-bayes-janakpur"],
    2: BUILD_TREE + """

### 1. Define the events
- F = the build is faulty, A = the test raises an alarm.
- P(F) = 0.02, P(¬F) = 0.98
- P(A | F) = 0.95 (detection rate / sensitivity)
- P(A | ¬F) = 0.05 (false-alarm rate)

### 2. Total probability of an alarm
P(A) = P(A|F)·P(F) + P(A|¬F)·P(¬F) = 0.95 × 0.02 + 0.05 × 0.98 = 0.019 + 0.049 = **0.068**

### 3. Bayes' rule
P(F | A) = P(A|F)·P(F) / P(A) = 0.019 / 0.068 = **0.2794 ≈ 27.9%**

### 4. The 1,000-build frequency table
| | Alarm | No alarm | Total |
|---|---|---|---|
| Faulty | 19 | 1 | 20 |
| Clean | 49 | 931 | 980 |
| Total | **68** | 932 | 1,000 |

Of the 68 alarms, only 19 are real faults: 19/68 = **27.9%**.

### 5. Why it is far below 95%
- 95% is P(Alarm | Fault) — how often a fault is caught. The engineer needs the *reverse*, P(Fault | Alarm).
- Faults are **rare** (base rate 2%). The 5% false-alarm rate applies to the huge number of clean builds (980), producing 49 false alarms — more than twice the 19 true alarms.
- Ignoring the base rate is the **base-rate fallacy**.

### 6. Engineering consequences
- Treat a single alarm as "investigate", not "broken": re-run once (two independent alarms give P(F | A, A) = 0.95² × 0.02 / (0.95² × 0.02 + 0.05² × 0.98) ≈ 88%).
- Reduce the false-alarm rate (fix flaky tests) — this improves precision far more than raising detection from 95% to 99%.
""",
    3: """### Conventions
- **FOPL:** ∀ goes with → ("all P are Q"), ∃ goes with ∧ ("some P are Q"); constants are capitalised (Alice), variables lower-case (x).
- **Prolog:** Horn clauses `head :- body.` (body → head), variables start with a capital letter, constants and predicates are lower-case; every variable in a rule is universally quantified. Prolog has no ∃ and no classical negation in facts, so existentials become **Skolem constants** and negative rules are written as constraints (`:- …` or `\\+`).

| # | Sentence | FOPL | Prolog |
|---|---|---|---|
| i | Apples are food | ∀x Apple(x) → Food(x) | `food(X) :- apple(X).` |
| ii | Alice likes all kinds of food | ∀x Food(x) → Likes(Alice, x) | `likes(alice, X) :- food(X).` |
| iii | Bob eats peanuts and is still alive | Eats(Bob, Peanuts) ∧ Alive(Bob) | `eats(bob, peanuts).` `alive(bob).` |
| iv | Some kids are stubborn | ∃x Kid(x) ∧ Stubborn(x) | `kid(k1).` `stubborn(k1).` (k1 = Skolem constant) |
| v | Everyone is younger than his father | ∀x ∀y Father(y, x) → Younger(x, y) | `younger(X, Y) :- father(Y, X).` |
| vi | All black mushrooms are poisonous | ∀x Mushroom(x) ∧ Black(x) → Poisonous(x) | `poisonous(X) :- mushroom(X), black(X).` |
| vii | No student buys an expensive book | ¬∃x ∃y Student(x) ∧ Book(y) ∧ Expensive(y) ∧ Buys(x, y) ≡ ∀x ∀y Student(x) ∧ Book(y) ∧ Expensive(y) → ¬Buys(x, y) | `:- student(X), book(Y), expensive(Y), buys(X, Y).` (integrity constraint) or a check `violates(X, Y) :- student(X), book(Y), expensive(Y), buys(X, Y).` |

### Notes on the tricky ones
- **(ii)** "all kinds of food" quantifies over foods, not over Alice: ∀x Food(x) → Likes(Alice, x).
- **(iv)** ∃x Kid(x) → Stubborn(x) would be wrong: it is true as soon as any object is not a kid.
- **(v)** "his father": Father(y, x) means y is the father of x; the sentence talks about every person x and his father y. With a function: ∀x Younger(x, father(x)).
- **(vii)** Push the negation inward: ¬∃ becomes ∀ … → ¬. Prolog cannot state a negative fact, so we use an integrity constraint that fails if any student buys an expensive book.

### Using the Prolog program
```
food(X) :- apple(X).
likes(alice, X) :- food(X).
apple(fuji).
?- likes(alice, fuji).      % true: fuji is an apple → food → Alice likes it
```
""",
    4: PP["c4-restaurant"] + "\n\n### Part 2 — the e-mail syllogism\n\n" + EMAIL_CHAIN + "\n\n" + PP["c4-email"] + """

**Truth-table check (8 rows over E, S, R with P free):** the only way ¬P → R can be false is ¬P true and R false. Then E must be false (else E → P forces P), so S must be true (¬E → S), so R must be true (S → R) — contradiction. Hence the premises entail ¬P → R.
""",
    5: SEMANTIC_NET + """

### 1. Semantic net vs frames
| Basis | Semantic net | Frame |
|---|---|---|
| Structure | Graph: nodes (objects/classes) and labelled arcs (is-a, instance-of, has, friend-of) | Record-like structure: a frame per object/class with **slots** and **fillers** |
| Where knowledge sits | Spread over the arcs around a node | Grouped together in one frame |
| Defaults and exceptions | Awkward (needs special exception links) | Natural: default slot values, overridden lower in the hierarchy |
| Procedures | None | Attached procedures (if-needed, if-added demons) |
| Inheritance | Follow is-a arcs | Follow the is-a / instance-of slot |
| Best for | Visual explanation, small domains, linguistic relations | Large structured domains; close to classes in object-oriented programming |

### 2. Semantic net
See the figure: Mitthu → Cat → Mammal → Animal; Jerry → Rat → Mammal; Pukke → Penguin → Bird → Animal; a two-way friend-of arc between Mitthu and Pukke. Bird carries `has: wings, can: fly`; Penguin carries the exception `can fly: NO`; Mammal carries `has: limbs, fur`.

### 3. Frame representation
```
Frame: Animal                Frame: Bird                 Frame: Mammal
  is-a:   —                    is-a:   Animal              is-a:   Animal
  alive:  yes                  has:    wings, legs         has:    limbs, fur
                               flies:  yes (default)

Frame: Penguin               Frame: Cat                  Frame: Rat
  is-a:   Bird                 is-a:   Mammal              is-a:   Mammal
  flies:  no (overrides Bird)

Frame: Pukke                 Frame: Mitthu               Frame: Jerry
  instance-of: Penguin         instance-of: Cat            instance-of: Rat
  friend-of:   Mitthu          friend-of:   Pukke
```

### 4. Inference by inheritance
- *Does Mitthu have fur?* Mitthu → Cat → Mammal (has: fur) → **yes**.
- *Does Pukke fly?* Pukke → Penguin (flies: no) — the most specific value wins, so the Bird default is not used → **no**.
- *Is Jerry an animal?* Jerry → Rat → Mammal → Animal → **yes**.
- *Who is Pukke's friend?* the friend-of slot → **Mitthu**.

**Preference:** frames, because they group each object's properties, support defaults and exceptions (penguins) cleanly, and map directly to classes and objects in code; the semantic net is the better *picture* for explaining the hierarchy.
""",
    6: BAYES_NET + f"""

### 1. Bayesian networks
A **Bayesian network** is a **directed acyclic graph (DAG)** whose nodes are random variables and whose arrows mean "directly influences". Each node X has a **conditional probability table (CPT)** P(X | Parents(X)). The joint distribution factorises:
**P(X₁, …, Xₙ) = Π P(Xᵢ | Parents(Xᵢ))**
because each variable is conditionally independent of its non-descendants given its parents.

### 2. The slow web application network
- Causes: **C** = high CPU, **D** = database overload (independent root nodes).
- Symptoms: **S** = slow API (depends on C and D), **T** = request timeout (depends on S).
- Joint: P(C, D, S, T) = P(C) · P(D) · P(S | C, D) · P(T | S).

### 3. Parameter count
| Representation | Independent numbers |
|---|---|
| Bayesian network | P(C): 1 + P(D): 1 + P(S¦C,D): 4 + P(T¦S): 2 = **8** |
| Full joint table over 4 Boolean variables | 2⁴ − 1 = **15** |

The saving grows exponentially: with n Boolean variables and at most k parents each, a network needs about n·2^k numbers instead of 2ⁿ − 1 (e.g. 30 variables, k = 3: 240 vs ≈ 10⁹).

### 4. Inference by enumeration — "we saw a timeout: is the database to blame?"
P(D | t) = α Σ_c Σ_s P(c) P(D) P(s | c, D) P(t | s).
1. P(s | d) = P(c)·0.95 + P(¬c)·0.70 = 0.1 × 0.95 + 0.9 × 0.70 = 0.725 → P(t | d) = 0.725 × 0.60 + 0.275 × 0.02 = **{B["td"]:.4f}**
2. P(s | ¬d) = 0.1 × 0.80 + 0.9 × 0.05 = 0.125 → P(t | ¬d) = 0.125 × 0.60 + 0.875 × 0.02 = **{B["tnd"]:.4f}**
3. P(t) = 0.2 × {B["td"]:.4f} + 0.8 × {B["tnd"]:.4f} = **{B["pt"]:.4f}**
4. **P(D | t) = 0.2 × {B["td"]:.4f} / {B["pt"]:.4f} = {B["pdt"]:.3f}** (prior 0.20)
5. The same method gives **P(C | t) = 0.1 × {B["tc"]:.4f} / {B["pt"]:.4f} = {B["pct"]:.3f}** (prior 0.10).

**Diagnosis:** after a timeout, DB overload ({B["pdt"]:.0%}) is the more likely cause than high CPU ({B["pct"]:.0%}) — check the database first. Observing a cause would also **explain away** the other: if we confirm high CPU, the probability of DB overload drops back towards its prior.
""",
    7: CHAINING + """

### 1. Rule base (university lab and library access)
- Facts: `Student(Asha)`, `FeePaid(Asha)`
- R1: Student(x) → Person(x)
- R2: Person(x) → HasIdentity(x)
- R3: HasIdentity(x) ∧ FeePaid(x) → CanRegisterLibrary(x)
- R4: Student(x) → CanUseLab(x)
- R5: Person(x) → NeedsEmergencyContact(x)

### 2. Forward chaining (data-driven)
Start from the facts; repeatedly fire every rule whose conditions match working memory until nothing new is added.
| Cycle | Working memory (new facts in bold) | Rule fired |
|---|---|---|
| 0 | Student(Asha), FeePaid(Asha) | — |
| 1 | + **Person(Asha)**, **CanUseLab(Asha)** | R1, R4 |
| 2 | + **HasIdentity(Asha)**, **NeedsEmergencyContact(Asha)** | R2, R5 |
| 3 | + **CanRegisterLibrary(Asha)** | R3 |
| 4 | no rule adds anything → stop | — |
Five facts derived, two of them irrelevant to the library question.

### 3. Backward chaining (goal-driven)
Start from the query and work back to known facts (this is how Prolog answers `?- canRegisterLibrary(asha).`):
```
CanRegisterLibrary(Asha)?            via R3 needs:
├── HasIdentity(Asha)?               via R2 needs:
│     └── Person(Asha)?              via R1 needs:
│           └── Student(Asha)?       FACT ✓
└── FeePaid(Asha)?                   FACT ✓
⇒ CanRegisterLibrary(Asha) = TRUE   (R4 and R5 never touched)
```

### 4. Comparison
| Criterion | Forward chaining | Backward chaining |
|---|---|---|
| Direction | Facts → conclusions (bottom-up) | Goal → sub-goals → facts (top-down) |
| Driven by | Data (new events) | A query / hypothesis |
| Work done | Derives everything derivable, much of it irrelevant | Only rules relevant to the goal |
| Good when | Many goals possible, few facts change at a time; monitoring | A specific question; many facts, few relevant |
| Explanation | "What can I conclude from this?" | Natural "why?" questions (asks only what it needs) |
| Typical systems | Production systems (OPS5, CLIPS, Drools), XCON | Prolog, MYCIN diagnosis |
| Risk | Combinatorial growth of facts | Repeated sub-goals and loops (need memoisation) |

### 5. Software engineering use cases
- **Forward:** business-rule engines reacting to events (a payment arrives → update balance → trigger receipt); CI pipelines (file changed → rebuild affected targets); intrusion detection; access-control propagation when a role is granted.
- **Backward:** answering "is user X allowed to do Y?" in an authorisation service; build tools such as Make resolve a target by recursively checking its dependencies; diagnosis ("why is the service down?") and Prolog-style query answering.
""",
    8: f"""### 1. Conversion rules used
1. **Biconditional elimination:** α ↔ β ≡ (α → β) ∧ (β → α)
2. **Implication elimination:** α → β ≡ ¬α ∨ β
3. **De Morgan:** ¬(α ∨ β) ≡ ¬α ∧ ¬β; ¬(α ∧ β) ≡ ¬α ∨ ¬β (move ¬ inwards)
4. **Distributivity:** α ∨ (β ∧ γ) ≡ (α ∨ β) ∧ (α ∨ γ)

### 2. (P ∨ Q) → R
| Step | Formula | Rule |
|---|---|---|
| 1 | (P ∨ Q) → R | given |
| 2 | ¬(P ∨ Q) ∨ R | implication elimination |
| 3 | (¬P ∧ ¬Q) ∨ R | De Morgan |
| 4 | **(¬P ∨ R) ∧ (¬Q ∨ R)** | distribute ∨ over ∧ |
CNF: two clauses {{¬P, R}}, {{¬Q, R}}.

### 3. R ↔ (P ∧ Q)
| Step | Formula | Rule |
|---|---|---|
| 1 | R ↔ (P ∧ Q) | given |
| 2 | (R → (P ∧ Q)) ∧ ((P ∧ Q) → R) | biconditional elimination |
| 3 | (¬R ∨ (P ∧ Q)) ∧ (¬(P ∧ Q) ∨ R) | implication elimination |
| 4 | (¬R ∨ (P ∧ Q)) ∧ (¬P ∨ ¬Q ∨ R) | De Morgan |
| 5 | **(¬R ∨ P) ∧ (¬R ∨ Q) ∧ (¬P ∨ ¬Q ∨ R)** | distribute ¬R ∨ over P ∧ Q |
CNF: three clauses {{¬R, P}}, {{¬R, Q}}, {{¬P, ¬Q, R}}.

### 4. Verification by truth table
{_cnf_table()}

Each original formula has the same truth value as its CNF in all 8 rows, so the conversions are correct.

### 5. Resolution check (optional)
From the second CNF, resolve {{¬R, P}} with {{¬P, ¬Q, R}} on P → {{¬R, ¬Q, R}}, a tautology (contains R and ¬R) — consistent; adding the fact R and resolving with {{¬R, P}} gives P, and with {{¬R, Q}} gives Q, as expected from R ↔ (P ∧ Q).
""",
    9: ONTOLOGY + """

### 1. From semantic networks to ontologies
A semantic network is a graph of concepts and relations, but its arcs have **no agreed formal meaning** (does "is-a" mean subclass or instance?) and there is no standard way to share it or check it automatically. An **ontology** is a formal, shared specification of a domain's concepts: classes, properties, individuals and **axioms**, written in a standard language so machines can exchange it and **reason** over it.

| Layer | Adds |
|---|---|
| **RDF** | Data as triples *subject – predicate – object* with global URIs: `:Asha :enrolledIn :AI .` |
| **RDFS** | Vocabulary for schemas: `rdfs:Class`, `rdfs:subClassOf`, `rdfs:subPropertyOf`, `rdfs:domain`, `rdfs:range` |
| **OWL** | Rich logic (description logic): `owl:disjointWith`, cardinality, inverse/transitive properties, equivalent classes |
| **SPARQL** | Query language for RDF graphs (like SQL for triples) |

### 2. A small university ontology (Turtle syntax)
```
@prefix : <http://ncit.edu.np/uni#> .
:Person  a owl:Class .
:Course  a owl:Class ;  owl:disjointWith :Person .   # nothing is both a person and a course
:Student a owl:Class ;  rdfs:subClassOf :Person .
:Teacher a owl:Class ;  rdfs:subClassOf :Person .

:enrolledIn a owl:ObjectProperty ;
    rdfs:domain :Student ;      # the subject of enrolledIn is a Student
    rdfs:range  :Course .       # the object of enrolledIn is a Course
:teaches a owl:ObjectProperty ;  rdfs:domain :Teacher ;  rdfs:range :Course .

:Asha a :Student .
:AI   a :Course .
:Asha :enrolledIn :AI .         # correct
```

### 3. How a reasoner catches the swapped triple `:AI :enrolledIn :Asha`
1. Domain rule: the subject of `enrolledIn` is a Student → infer `:AI a :Student`.
2. Subclass rule: Student ⊑ Person → infer `:AI a :Person`.
3. Range rule: the object of `enrolledIn` is a Course → infer `:Asha a :Course`.
4. But `:AI a :Course` (asserted) and Course is **disjoint** with Person, while step 2 says `:AI a :Person` → **inconsistency**. Likewise `:Asha` is both Student ⊑ Person and Course.
5. The reasoner (HermiT, Pellet, Protégé) reports the ontology as **inconsistent** and points to the triple — a data-entry bug caught automatically. A plain semantic net would simply store the wrong arc.

### 4. Querying with SPARQL
```
SELECT ?student WHERE { ?student :enrolledIn :AI . }
```
Because of RDFS inference, a query for all `:Person` instances also returns Asha, even though she was only declared a Student.

### 5. Why it matters
Ontologies give shared, machine-checkable meaning: they power the Semantic Web and knowledge graphs (Google Knowledge Graph, Wikidata), biomedical vocabularies (SNOMED CT, Gene Ontology), data integration between systems, and grounding of LLM answers in curated facts.
""",
}
