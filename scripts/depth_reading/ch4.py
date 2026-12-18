"""Depth reading for Chapter 4: Knowledge Representation and Reasoning. See depth_reading/__init__.py."""

READING = {
"Knowledge Representation and Reasoning": """
In Chapter 3 the robot searched a map it was given. Now it receives **facts and rules** and must work out the rest itself: what is certain, what is false, and what it simply does not know.

## Two central questions
- **Representation:** how do we write knowledge so that a machine cannot misunderstand it?
- **Reasoning:** how does the machine derive new knowledge that nobody wrote down?

## The parts of the chapter
1. **4.1 Logic:** propositional and predicate logic, their syntax and semantics, and inference (forward chaining, resolution). Answers are certain.
2. **4.2 Uncertainty:** probability, Bayes' rule and Bayesian networks, for situations where nothing can be proved.
3. **4.3 Structured representations:** semantic nets, frames and ontologies, which organise knowledge around things and their connections.

## Three colours, three answers
Throughout the chapter: **green** = true or proved, **red** = false, **grey** = unknown. The difference between red and grey is the most important idea of the first hour. "Not proved" does not mean "false".

?? A program says "not found" when asked whether Asha has paid. Does that mean Asha has not paid? || Not necessarily. It means the fact could not be derived; whether that means "false" depends on whether the system assumes its knowledge is complete (closed world) or not (open world).
""",

"Opening story • Sherlock AI and the missing laptop": """
Instead of treating logic, probability, semantic nets, frames and ontologies as disconnected tools, follow **Sherlock AI**, an intelligent university detective investigating a missing laptop from the computer laboratory.

## The seven initial clues
- **Entry logs:** Asha entered the lab; Ram entered the lab.
- **Policy:** the lab was locked after 5 PM, and only authorized students may access it.
- **Permissions:** Asha has access permission; Ram does not.
- **Sensor gap:** the security camera stopped working yesterday.

## Why Sherlock AI cannot jump to a conclusion
Entering a lab with permission proves opportunity or authorization — not theft. An intelligent system must keep apart what it **knows** (facts), what it **derives** (rules), what it **guesses** (probabilities), and what it **does not know** (missing camera footage).

## The four acts of the investigation
1. **Hour 1 — Memory & Logic:** give Sherlock AI a structured knowledge base and formal language (`TELL` / `ASK`).
2. **Hour 2 — Inference & Proof:** derive conclusions via chaining and prove claims by contradiction (resolution).
3. **Hour 3 — Uncertainty:** quantify doubt with Bayes' rule and Bayesian networks when sensors fail.
4. **Hour 4 — Knowledge Organisation:** structure entities, defaults and formal constraints with semantic nets, frames and ontologies.

?? Asha entered the lab and has access permission. Does that prove she stole the laptop? || No. `EnteredLab(Asha)` and `HasAccess(Asha)` only show she was authorized to enter; nothing in the clues entails `StoleLaptop(Asha)`.
""",

"Opening mission • Which square is safe?": """
On a monsoon night, some drain covers in the courtyard are open, and nobody can see them. The robot must bring a parcel from the gate (A1) to the library (E5). It cannot see an open drain, but it **hears water** when a drain next to it is open.

## Reasoning from percepts
At A1 the robot hears nothing. So no neighbour of A1 has an open drain: A2 and B1 are **proved safe**. When the robot later hears water on a square, at least one neighbour is open, but it does not know which. Combining several percepts can pin it down: if B2 is safe (proved from another quiet square), and A2 hears water, the drain must be at the remaining neighbour.

## Possible worlds
Before any percept, every arrangement of open drains is possible. Each percept removes the maps that do not fit. A square is:
- **proved safe** if it is closed in every map that is left;
- **proved open** if it is open in every map that is left;
- **unknown** if it is open in some maps and closed in others.
This is exactly the definition of entailment you will meet on the next slides.

## Why this matters
A robot that confuses "unknown" with "safe" falls in a drain. A robot that confuses "unknown" with "dangerous" may never move. Good reasoning keeps the three answers apart, and later (section 4.2) attaches a probability to the unknown ones.

?? The robot at A1 hears nothing. Which squares are proved safe, and why? || A2 and B1 (the neighbours of A1): if one of them had an open drain, the robot would hear water at A1.
""",

"Chapter route • Four lecture hours": """
Four hours, each with one question.

## The plan
1. **Syntax and semantics (4.1.1–4.1.2):** how do I write knowledge so that a machine cannot misunderstand it? (Courtyard, sentence trees, possible worlds, quantifiers.)
2. **Inference and resolution (4.1.3):** what follows from it, and how do I prove it? (The lab door, clause form, proof by contradiction.)
3. **Probabilistic reasoning and Bayesian networks (4.2):** what do I believe if nothing can be proved? (The courtyard again, 1000 days of rain, a network of four events.)
4. **Semantic nets, frames, ontologies (4.3):** which form fits which knowledge? (Inheritance with exceptions, a reasoner that finds mistakes.)

## What you should be able to do at the end
- Write facts and rules in propositional and predicate logic.
- Decide entailment with a truth table; apply modus ponens, unification, forward chaining and resolution refutation.
- Compute a posterior with Bayes' rule and answer a query on a small Bayesian network by enumeration.
- Answer questions by inheritance in frames, and explain what an ontology adds.
- Choose a suitable representation for a real task and defend the choice.

?? Which hour deals with questions where no answer can be proved true or false? || Hour 3, probabilistic reasoning and Bayesian networks.
""",

"§4.1 What is a knowledge base? • Tell and ask": """
A **knowledge-based agent** keeps what it knows apart from the program that reasons with it.

## The two parts
- **Knowledge base (KB):** a set of sentences in a formal language: facts ("A1 is quiet") and rules ("the neighbours of a quiet square are safe").
- **Inference engine:** a general procedure that derives new sentences from the KB.

## Two operations
- **TELL:** add a sentence to the KB (a new percept, a new rule).
- **ASK:** query whether a sentence follows from the KB.
The engine knows nothing about drains or libraries. Give it the rules of a library and the same engine works for the library. This is called the **declarative** approach: you state _what_ is true; the engine works out _how_ to use it.

## Rules in code vs a knowledge base
- **Changing a rule:** in code you find every `if`, edit, test and deploy; in a KB you replace one sentence.
- **Explaining "why?":** code must be read; a KB can show the facts and rules that were used.
- **A new question:** code needs a new function; a KB can often answer it from the existing facts.
- **The price:** code is faster but every case must be foreseen; a KB is slower and only as good as its facts and rules.

## Where you meet it again
Expert systems (Chapter 5) are knowledge-based agents with an explanation facility. Database integrity rules and business-rule engines use the same separation.

?? Why can a knowledge-based system explain its answers more easily than a program full of if-statements? || Because its knowledge is stored as explicit sentences, the engine can record and show exactly which facts and rules produced a conclusion.
""",

"§4.1.1 Syntax • Simulation 1: build a sentence": """
**Syntax** decides which strings of symbols are sentences. Propositional logic has letters for simple statements and five connectives.

## The building blocks
- **Atomic sentences:** single letters P, Q, R (each true or false), plus the constants True and False.
- **¬ (not), ∧ (and), ∨ (or), → (implies, if … then), ↔ (if and only if, exactly when).**
- **Complex sentences:** built by applying connectives to sentences, e.g. (P ∧ Q) → R.

## Precedence
From strongest to weakest binding: ¬, ∧, ∨, →, ↔. So ¬P ∧ Q ∨ R → S means (((¬P) ∧ Q) ∨ R) → S. When in doubt, write brackets.

## The sentence tree
Every sentence has a parse tree: letters at the leaves, each connective joining the parts below it. The computer evaluates it from the bottom up, like an arithmetic expression. Drawing the tree is the safest way to read a complicated sentence.

## Syntax is not meaning
Syntax only says whether a sentence is well formed. "P ∧ ∨ Q" is not a sentence; "P → Q" is a sentence, whether or not it is true. What a sentence means, and when it is true, is **semantics**.

?? Add brackets to show how ¬A ∨ B ∧ C → D is read. || ((¬A) ∨ (B ∧ C)) → D.
""",

"§4.1.2 Semantics • The arrow is a promise": """
**Semantics** says when a sentence is true. A **model** (possible world) assigns true or false to every letter; the connectives then decide the truth of every sentence in that model.

## The truth table of the connectives
- ¬P is true when P is false.
- P ∧ Q is true when both are true.
- P ∨ Q is true when at least one is true (inclusive or).
- P → Q is false **only** when P is true and Q is false.
- P ↔ Q is true when P and Q have the same value.

## The arrow as a promise
"If it rains, I carry an umbrella."
- Rain, umbrella: promise kept (true).
- Rain, no umbrella: the only broken promise (false).
- Dry, umbrella: true; nobody promised to leave it at home.
- Dry, no umbrella: true; the promise was not tested.
So **P → Q ≡ ¬P ∨ Q**. This equivalence is used in every conversion to clause form.

## The arrow is not a cause
P → Q does not say that P makes Q happen, or that P and Q are related at all. It only excludes one combination: P true and Q false. "If 2 + 2 = 5 then the moon is cheese" is true, because the left side is false.

## Useful equivalences
- ¬(P ∧ Q) ≡ ¬P ∨ ¬Q and ¬(P ∨ Q) ≡ ¬P ∧ ¬Q (De Morgan).
- P → Q ≡ ¬Q → ¬P (contraposition).
- P ↔ Q ≡ (P → Q) ∧ (Q → P).

?? Is "If the lab is closed, the robot stays outside" false on a day when the lab is open and the robot stays outside? || No. The left side is false, so the implication is true; the promise was not tested.
""",

"Simulation 2 • Possible worlds and entailment": """
Every sentence you tell the knowledge base removes worlds. A query **follows** (is entailed) if it is true in **all** worlds that are left.

## Entailment
KB ⊨ α (the KB entails α) means: in every model where all sentences of the KB are true, α is also true. Equivalently, the set of models of the KB is a subset of the models of α.

## The example
Three letters (rain R, wet ground W, match cancelled C): 2³ = 8 worlds. Tell "R", "R → W", "W → C". Only one world is left, and in it C is true, so KB ⊨ C.

## One counterexample is enough
Now tell "W" and "R → W" instead, without "R". Does R follow? There is a remaining world with a wet ground and no rain (perhaps a sprinkler). In that world R is false, so KB does not entail R. To show non-entailment you only need **one** model of the KB in which α is false.

## Three possible answers
- KB ⊨ α: α is true in every remaining world (proved).
- KB ⊨ ¬α: α is false in every remaining world (disproved).
- Neither: α is true in some remaining worlds and false in others (unknown).

?? KB = {P ∨ Q, ¬P}. Does it entail Q? || Yes. Worlds satisfying the KB need P false, and then P ∨ Q forces Q true. In every remaining world Q is true.
""",

"§4.1.2 Truth-table entailment • Algorithm and diagram": """
To decide KB ⊨ α, **check every possible world**: model checking with a truth table.

## The algorithm
1. List the letters of the KB and the query α. With n letters there are 2ⁿ worlds.
2. Take the next world (one row of the table).
3. Evaluate every KB sentence in it. If one is false, the world is not possible: skip it.
4. If the KB is true, evaluate α. If α is false, stop: the KB does **not** entail α, and this world is the counterexample.
5. When all rows are done without a counterexample, KB ⊨ α.

## The example
R = it rains, S = the sprinkler is on, W = the ground is wet. KB: R ∨ S, R → W, S → W. Query: W. Of the 8 worlds, only rows 1, 3 and 5 satisfy the KB, and W is true in all three, so KB ⊨ W.

## Why this needed a truth table
Modus ponens alone cannot derive W here: we know R ∨ S, but neither R nor S. The truth table handles this "reasoning by cases" automatically.

## Properties
- **Sound and complete** for propositional logic: it always gives the correct answer.
- **Cost:** O(2ⁿ) rows. 30 letters means more than a billion rows. That is why inference rules and clever solvers matter.

## Exam tips
Order the rows systematically (the first letter changes slowest). Write a KB column; evaluate α only in rows where the KB is true.

?? A KB uses 6 letters. How many rows does its truth table have? || 2⁶ = 64.
""",

"Classwork • Truth-table entailment": """
Decide entailment for a three-letter knowledge base by building its full truth table.

## How to work
1. Write all 8 rows; the first letter (P) changes slowest: TTT, TTF, TFT, TFF, FTT, FTF, FFT, FFF.
2. Add one column per KB sentence and evaluate it in every row. Remember: an arrow is false only when the left side is true and the right side false.
3. Add a KB column: T only if every KB sentence is T in that row. Mark those rows.
4. For each query, look **only at the marked rows**.
5. If the query is true in all marked rows, the KB entails it. If it is false in any marked row, that row is a counterexample; write it down.

## Common errors
- Evaluating the query in all rows instead of only the KB rows.
- Reading P → Q as "Q → P".
- Forgetting that P ∨ R is true when both are true.

?? Rows where the KB is false: do they matter for entailment? || No. Entailment only asks about worlds where the KB is true; other rows are skipped.
""",

"§4.1.2 True, false and unknown • Open vs closed world": """
The most common reasoning bug in software is treating **unknown** as **false**. When Sherlock AI asks `ASK(KB, StoleLaptop(Ram))` and finds no evidence, it has neither proved guilt nor proved innocence.

## Three distinct statuses
Green (True) :: The sentence is stored as a fact or logically entailed (`KB ⊨ α`).
Red (False) :: Its negation is entailed (`KB ⊨ ¬α`).
Grey (Unknown) :: Neither `α` nor `¬α` is entailed; both remain possible.

## Open World vs Closed World
- **Open World Assumption (OWA):** absence of evidence is *not* evidence of absence. Missing facts stay **unknown**. Essential for detective work, medical allergies, and distributed databases where a payment sync might be delayed.
- **Closed World Assumption (CWA):** anything not in the KB is assumed **false**. Useful for closed, complete records such as an airline flight schedule or an authorized keycard list.

> Mistake: Confusing "not proved" with "disproved". Only a closed-world rule turns missing proof into "no".

?? A university fee database returns no record for Ram. Under an Open World Assumption, what can we conclude? || Unknown — the payment may not have synced yet, or may be recorded elsewhere.
""",

"§4.1 Predicate logic • Objects, relations and “for all”": """
In propositional logic, 24 students need 24 copies of every rule. **Predicate logic** (first-order logic) looks inside sentences: objects, their properties and relations, and "for all" / "there exists".

## The vocabulary
- **Constant:** names one object: Asha, AI.
- **Variable:** stands for any object: x, y.
- **Predicate:** a property or relation; true or false: Passed(x, AI).
- **Function:** points to an object; not true or false: teacherOf(AI).
- **Quantifiers:** ∀x (for all x), ∃x (there exists at least one x).

## Translating English
- "Asha passed Programming." → Passed(Asha, Programming).
- "Every student has a card." → ∀x Student(x) → HasCard(x).
- "Some student has a robot." → ∃x Student(x) ∧ HasRobot(x).
- "No student may enter alone." → ¬∃x (Student(x) ∧ MayEnterAlone(x)), equivalently ∀x Student(x) → ¬MayEnterAlone(x).
- "Whoever passed Programming and is enrolled is eligible." → ∀x (Passed(x, Programming) ∧ Enrolled(x)) → Eligible(x).

## The rule to learn by heart
**∀ goes with →. ∃ goes with ∧.**
- ∀x Student(x) ∧ Passed(x) says that _everything_ is a student and passed: far too strong.
- ∃x Student(x) → Passed(x) is true as soon as one non-student exists: far too weak.

## Quantifier order matters
∀x ∃y Loves(x, y): everybody loves somebody (perhaps different people). ∃y ∀x Loves(x, y): there is one person whom everybody loves. Different meanings.

?? Translate "Every lab has some computer that is broken." || ∀x Lab(x) → ∃y (Computer(y) ∧ In(y, x) ∧ Broken(y)).
""",

"Simulation 3 • Every, some, and the order of words": """
Four people and six sentences. Change the world with a click and watch which sentences stay true.

## The two classic mistakes
- **∀ with ∧:** "∀x Student(x) ∧ Passed(x)" also claims that Dipa, a visitor, is a student. It is false as soon as one non-student exists.
- **∃ with →:** "∃x Student(x) → Passed(x)" is meant as "some student passed". But for Dipa, who is not a student, the implication is true (false left side). So the sentence stays true even if every student fails.

## Why ∀ with → works
"∀x Student(x) → Passed(x)": for Dipa the left side is false, so the implication is true. She cannot break the rule. Only students are tested, which is what "every student" means.

## The order of quantifiers
Swap ∀ and ∃ in a sentence like "every student has a mentor" and watch the meaning change from "each has their own" to "one mentor for all". Click the world to find a situation where one version is true and the other false.

?? Make a world where "∃x Student(x) → Passed(x)" is true but no student passed. || Include any non-student (such as Dipa); for that x the implication is true, so the ∃ sentence holds even though all students failed.
""",

"§4.1.3 Inference • From sentences to new sentences": """
A truth table with n letters has 2ⁿ rows. **Inference rules** take a shorter way: they look only at the **form** of sentences.

## The main rules
- **Modus ponens:** from P → Q and P, infer Q. (If it rains the ground is wet; it rains; so the ground is wet.)
- **Modus tollens:** from P → Q and ¬Q, infer ¬P. (The ground is not wet, so it does not rain.)
- **And-elimination:** from P ∧ Q, infer P.
- **Universal instantiation:** from ∀x P(x), infer P(Asha) for any object.
- **Resolution:** from P ∨ Q and ¬Q ∨ R, infer P ∨ R. On its own, resolution gives a complete proof method (with refutation).

## Not a rule!
From P → Q and Q you can infer **nothing** about P ("affirming the consequent"). The ground is wet; perhaps the sprinkler was on.

## Entails versus derives
- **KB ⊨ α (entails):** α is true in every model of the KB. This is about **meaning**.
- **KB ⊢ α (derives):** an inference procedure produces α step by step. This is about **symbol manipulation**.

## Sound and complete
- **Sound:** everything derived is entailed (the procedure never lies). If KB ⊢ α then KB ⊨ α.
- **Complete:** everything entailed can be derived (it misses nothing). If KB ⊨ α then KB ⊢ α.
Modus ponens alone is sound but not complete (it cannot handle "or"). Resolution refutation is sound and complete for propositional logic.

## Monotonicity
In logic, adding facts never removes a conclusion: if KB ⊨ α then KB ∪ {β} ⊨ α. This is a strength (proofs stay valid) and a weakness (logic cannot easily say "normally, unless…").

?? From "If the build passed, it was deployed" and "It was deployed", can you conclude that the build passed? || No. That is affirming the consequent; something else may have caused the deployment.
""",

"Simulation 4 • Who may start the lab?": """
Three students, three rules, one lab door. Each rule is written once for all students; it fires with a **substitution** such as {x / Asha}.

## How rules with variables fire
Rule 1: Passed(x, Programming) ∧ Enrolled(x) → Eligible(x). The engine finds that Asha passed and is enrolled, puts Asha in place of x (the substitution {x/Asha}), and adds Eligible(Asha). Finding a fitting substitution is called **unification**. One conclusion feeds the next rule: chaining.

## Three different answers
- **Derived:** the rules prove "Asha may start".
- **False:** for Chandra, the facts and rules prove the opposite.
- **Unknown:** for a third student, nothing proves either; the information is missing.

## Open world and closed world
- **Open-world assumption:** what is not derived is unknown. Typical of logic and the web.
- **Closed-world assumption:** what is not derived is false. Typical of databases ("no record of payment" means "not paid").
The choice must match the domain. Treating unknown as false can lock out a student whose form was simply not entered yet.

?? The KB has no fact about whether Bibek is enrolled. Under the closed-world assumption, what does the system conclude, and what is the risk? || It concludes Bibek is not enrolled (and not eligible). The risk: if the data is simply incomplete, it gives a confident wrong "no".
""",

"§4.1.3 Unification • Algorithm and diagram": """
**Unification** finds a substitution θ that makes two atomic sentences identical. Every rule with variables needs it.

## The algorithm
1. If the predicate names differ, or the number of arguments differs: **fail**.
2. Take the next pair of arguments, left to right.
3. **Apply θ found so far to both** before comparing.
4. If the two terms are equal, continue with the next pair.
5. If one is a variable v and the other a term t that does not contain v: add v/t to θ.
6. If both are the same function, e.g. Mother(…) and Mother(…): unify their arguments in the same way.
7. Otherwise **fail**: two different constants, different functions, or v occurs inside t (the **occurs check**).
8. When all pairs agree, return θ: the **most general unifier (MGU)**.

## The worked example
Unify Knows(Asha, x) with Knows(y, Mother(y)).
- Names and arity match.
- Pair 1: Asha and y → θ = {y/Asha}.
- Apply θ: the second atom is now Knows(Asha, Mother(Asha)).
- Pair 2: x and Mother(Asha) → θ = {y/Asha, x/Mother(Asha)}.
Both atoms become Knows(Asha, Mother(Asha)).

## Why the occurs check
Unifying x with Friend(x) would require x = Friend(Friend(Friend(…))), an infinite term. The occurs check rejects it.

## Most general
The MGU binds as little as possible. {x/Bibek} unifies Knows(x, AI) with Knows(Bibek, AI); there is no need to bind anything else. A less general unifier would restrict later inferences unnecessarily.

?? Unify Likes(x, x) with Likes(Asha, Bibek). || Pair 1 gives {x/Asha}; applying it, pair 2 compares Asha with Bibek, two different constants: fail.
""",

"Classwork • Unification": """
Find the most general unifier for several pairs of atoms, or show why they fail.

## How to work
Use a table with columns: Pair, Compare (with θ applied), Action, θ after it.
1. Check the predicate name and the number of arguments first.
2. Compare arguments left to right.
3. **Before each comparison, apply the current θ to both arguments.** This is the step most often forgotten.
4. Variable vs term: bind it (after the occurs check). Same function: go inside. Two different constants: fail.

## The reasons a pair can fail
- Different predicate names or numbers of arguments.
- Two different constants in the same position (possibly after substitution).
- Different function symbols.
- A variable would have to equal a term containing itself (occurs check).

## Check your answer
Apply your final θ to both atoms. They must become exactly the same string.

?? Unify P(x, f(y)) with P(a, f(b)). || {x/a, y/b}.
""",

"§4.1.3 Forward chaining • Algorithm and diagram": """
**Forward chaining** starts from the facts and fires every rule whose premises match, round after round, until nothing new appears. It is **data-driven**.

## The algorithm
1. Start with the given facts as the known set.
2. Start a round. For each rule, find every θ that makes all its premises equal to known facts (unification).
3. Apply θ to the conclusion. If the resulting fact is new, add it, and record the rule and θ (this is its proof).
4. If the round added at least one fact, start another round.
5. If a round adds nothing, stop: a **fixed point**. Everything that follows from the rules is now known.
6. Answer the question: found → yes. Not found → **not derived**: unknown in an open world, no only in a closed world.

## The library example
R1: Member(x) ∧ Paid(x) → Active(x). R2: Teacher(x) → Active(x). R3: Active(x) ∧ Available(b) → MayBorrow(x, b).
- Round 1: R1 with {x/Asha} (Bibek is a member but has not paid, so R1 does not fit him); R2 with {x/Dipa}.
- Round 2: R3 gives MayBorrow(Asha, Book1) and MayBorrow(Dipa, Book1).
- Round 3: nothing new; stop.

## Properties
- **Sound** and, for definite clauses (rules with only positive premises and one conclusion), **complete**.
- It derives **everything**, including facts irrelevant to the question. For one specific question, backward chaining (Chapter 5) is often cheaper.
- Same rounds discipline: in each round, use only the facts known at the **start** of the round (it makes traces reproducible).

?? Why might Bibek never be allowed to borrow, even though the rules contain nothing about him specifically? || R1 needs both Member(Bibek) and Paid(Bibek); without Paid(Bibek) no rule fires for him, so MayBorrow(Bibek, …) is never derived.
""",

"Classwork • Forward chaining": """
Run forward chaining in rounds on a family knowledge base and answer questions about the result.

## How to work
Columns: Round, Rule, θ, New fact.
1. In each round, use **only the facts known at the start of the round**. New facts become usable in the next round.
2. For every rule, look for all substitutions that match all premises. A rule can fire several times in one round with different θ.
3. Write each new fact with the rule and θ that produced it. Do not write facts that are already known.
4. Stop when a round adds nothing.

## Answering the questions
- A fact in your list: **derived**. Its proof is the chain of rules and θ that led to it.
- A fact not in your list: **not derived**. In an open world the answer is "unknown"; in a closed world it is "no".
- Adding a new fact (such as Female(…)) can make previously blocked rules fire; run the rounds again from the new fact.

## Common errors
- Using a fact in the same round in which it was derived.
- Binding the same variable to two different values inside one rule application.

?? A rule has premises Parent(x, y) ∧ Parent(y, z). Facts: Parent(Hari, Sita), Parent(Sita, Ram). Which θ fires it? || {x/Hari, y/Sita, z/Ram}.
""",

"§4.1.3 Backward chaining • Goal-driven reasoning": """
Forward chaining is **data-driven**: it starts from known facts and fires every rule until no new fact can be derived. **Backward chaining** is **goal-driven**: it starts from a specific query and works backwards to find supporting facts.

## How Sherlock AI answers a targeted query
Suppose the administrator asks: *Can Asha register for the library?*
1. Start with the goal `CanRegisterLibrary(Asha)`.
2. Find a rule whose conclusion matches: `HasIdentity(x) → CanRegisterLibrary(x)` with `{x/Asha}`.
3. Set `HasIdentity(Asha)` as a subgoal, which reduces via `Person(x) → HasIdentity(x)` to `Person(Asha)`.
4. Reduce `Person(Asha)` via `Student(x) → Person(x)` to `Student(Asha)` — which is in the KB!

## Comparing the two strategies
- **Forward chaining:** best when new sensor/log events arrive continuously and all consequences or alerts are needed (fraud detection, business rule engines).
- **Backward chaining:** best when answering one focused question without computing unrelated facts (Prolog queries, diagnostic interviews).

?? Which chaining strategy does Prolog use when answering a query? || Backward chaining: it starts from the goal query and searches rules in reverse until matching facts are found.
""",

"§4.1.3 Clause form • One shape for every sentence": """
Resolution reads only **clauses**: literals (letters with or without ¬) joined by ∨. Every sentence can be rewritten as a set of clauses.

## Conjunctive normal form (CNF)
A sentence in **CNF** is a conjunction (∧) of clauses, each clause a disjunction (∨) of literals. Example: (¬A ∨ B) ∧ (C ∨ ¬D ∨ E). We write each clause as a set: {¬A, B}, {C, ¬D, E}.

## Why one shape?
Resolution has a single rule that works on two clauses. If every sentence is in the same shape, one simple procedure handles everything. The price is a conversion step.

## Example 1: the lab rule
(Passed ∧ Enrolled) → Eligible
- Remove →: ¬(Passed ∧ Enrolled) ∨ Eligible.
- Move ¬ inwards (De Morgan): ¬Passed ∨ ¬Enrolled ∨ Eligible.
One clause: {¬Passed, ¬Enrolled, Eligible}.

A rule with premises P₁ ∧ … ∧ Pₙ → Q always becomes the single clause {¬P₁, …, ¬Pₙ, Q}. Memorise this shortcut.

## Example 2: a biconditional
A courtyard rule such as "B ↔ (P ∨ Q)" ("water is heard exactly when a neighbour is open") gives several clauses, because ↔ produces two implications.

?? Convert P → (Q ∨ R) to clause form. || ¬P ∨ Q ∨ R: one clause {¬P, Q, R}.
""",

"§4.1.3 Conversion to clause form • Algorithm and diagram": """
The conversion to CNF always uses the same four steps, in this order.

## The algorithm
1. **Remove ↔:** A ↔ B becomes (A → B) ∧ (B → A).
2. **Remove →:** A → B becomes ¬A ∨ B.
3. **Move ¬ inwards** until it stands directly on a letter: ¬(A ∧ B) = ¬A ∨ ¬B; ¬(A ∨ B) = ¬A ∧ ¬B; ¬¬A = A.
4. **Distribute ∨ over ∧:** A ∨ (B ∧ C) = (A ∨ B) ∧ (A ∨ C). Repeat until no ∧ is below an ∨.
Each part of the top-level ∧ is one clause.

## The worked example
(A ∧ B) ↔ C: "the lab is open (C) exactly when a teacher is in (A) and it is a weekday (B)".
1. ((A ∧ B) → C) ∧ (C → (A ∧ B)).
2. (¬(A ∧ B) ∨ C) ∧ (¬C ∨ (A ∧ B)).
3. (¬A ∨ ¬B ∨ C) ∧ (¬C ∨ (A ∧ B)).
4. (¬A ∨ ¬B ∨ C) ∧ (¬C ∨ A) ∧ (¬C ∨ B).
Clauses: {¬A, ¬B, C}, {¬C, A}, {¬C, B}.

## Reading the tree
In the diagram, red nodes are arrows (steps 1–2 remove them), an amber node is a ¬ above a bracket (step 3 pushes it down), and step 4 lifts every ∧ to the top.

## For predicate logic
Additional steps: standardise variables apart, eliminate ∃ by **Skolemisation** (replace it with a new constant or function), drop ∀. Each rule should get its own variable names.

## Check with one world
Pick values for the letters; the original sentence and the conjunction of your clauses must have the same truth value.

?? Convert ¬(P → Q) to CNF. || Remove →: ¬(¬P ∨ Q). Move ¬ inwards: P ∧ ¬Q. Clauses {P}, {¬Q}.
""",

"Classwork • Clause form (CNF)": """
Convert several sentences to clause form with the four steps, then check one with a test world.

## How to work
1. Apply the steps **in order**: remove ↔, remove →, move ¬ inwards, distribute ∨ over ∧.
2. Write the sentence after every step that changes something; skip steps that do nothing (say so).
3. Write the final clauses as sets of literals.
4. **Check:** choose a world (values for every letter). Evaluate the original sentence and each clause. If the original is false, at least one clause must be false; if it is true, all clauses must be true.

## Traps
- Moving ¬ inwards: ∧ and ∨ swap. ¬(P ∨ Q) is ¬P ∧ ¬Q, not ¬P ∨ ¬Q.
- Distributing the wrong way: you distribute ∨ **over** ∧, producing an ∧ of ∨s.
- ¬¬P: remove both negations.

?? Distribute: (P ∧ Q) ∨ R. || (P ∨ R) ∧ (Q ∨ R): clauses {P, R}, {Q, R}.
""",

"Simulation 5 • Prove it by contradiction": """
**Resolution refutation**: to prove a goal, assume its opposite and derive a contradiction.

## The idea
To prove "Asha is eligible", add "Asha is **not** eligible" to the KB. If this leads to a contradiction, the assumption was impossible, so the goal follows. Formally: KB ⊨ α exactly when KB ∧ ¬α is unsatisfiable.

## The single rule
Take two clauses where one contains a literal L and the other ¬L (a **complementary pair**). Cancel the pair and keep everything else from both clauses: that is the **resolvent**. Example: {¬Form, Eligible} and {Form} give {Eligible}.

## The empty clause
If two clauses {L} and {¬L} are resolved, nothing is left: the **empty clause □**. It is a contradiction (it can never be true). Reaching □ proves the goal.

## When there is no proof
For "may Asha start without the form?", try every pair: no □ appears, and eventually no new clauses can be produced. Then the goal does not follow.

?? Resolve {¬A, B, C} with {A, ¬C}. Is there a problem? || Two complementary pairs exist (A/¬A and C/¬C). Resolve on only one pair at a time: on A gives {B, C, ¬C}, which is always true (a tautology) and useless; resolving on both at once is not allowed.
""",

"§4.1.3 Resolution refutation • Algorithm and diagram": """
Resolution refutation proves a goal by contradiction, using one inference rule.

## The algorithm
1. Write every sentence of the KB in clause form.
2. **Deny the goal:** add ¬goal, also in clause form.
3. Choose two clauses with a complementary pair: L in one, ¬L in the other. (In predicate logic, L and L′ must unify; apply θ to the resolvent.)
4. The resolvent is everything left of both clauses. Add it, noting its two parents.
5. If the resolvent is the empty clause □: contradiction, the goal is proved. Stop.
6. If no new clause can be made, the goal does not follow.
7. Otherwise go to step 3.

## The worked example
KB: Rain → Wet, Wet ∧ Planned → Cancelled, Rain, Planned. Goal: Cancelled.
1. {¬Rain, Wet}
2. {¬Wet, ¬Planned, Cancelled}
3. {Rain}
4. {Planned}
5. {¬Cancelled} (denied goal)
6. 5 + 2 → {¬Wet, ¬Planned}
7. 6 + 4 → {¬Wet}
8. 7 + 1 → {¬Rain}
9. 8 + 3 → □. Proved.

## Strategy: set of support
Always resolve using the newest clause (starting from the denied goal). This keeps the proof focused on the goal instead of deriving irrelevant clauses.

## Drawing the proof tree
The exam expects the proof as a tree: the two parents of each resolvent above it, with θ on the edge in predicate logic, ending in □ at the bottom.

## Properties
Sound and complete for propositional logic; refutation-complete for first-order logic (if the goal follows, □ will be found; if not, the search may run forever).

?? Why do we add ¬goal instead of the goal? || Resolution derives contradictions. If KB ∧ ¬goal is contradictory, the goal must be true in every model of the KB, which is exactly entailment.
""",

"Classwork • Resolution refutation": """
Prove a goal in predicate logic by resolution refutation, then test a second query that cannot be proved.

## How to work
1. Convert each sentence to clauses. Drop ∀ (variables are implicitly universal), remove →, apply De Morgan.
2. **Give each rule its own variable names** (standardising apart): x in one rule, y in the other. Otherwise you may bind the same variable to two different objects.
3. Add the denied goal as the next clause.
4. Resolve, starting from the denied goal. For each new clause write its number, the clause, its parents and θ.
5. Continue until □, then draw the proof tree.

## The second query
Add the new fact and deny the new goal. Try every possible resolution. If you can never reach □ and no new clauses appear, the goal is **not derived**. State whether that means "no" or "unknown" in this setting.

?? Why must the two rules use different variables? || Variables in different rules are independent. If both used x, a binding made in one resolution (x/Asha) could wrongly restrict the other rule.
""",

"Checkpoint 4.1 • Logic and inference": """
Six questions on syntax, semantics and inference. Answer alone first, then compare with your neighbour.

## Revision summary
- Syntax: which strings are sentences. Semantics: in which worlds a sentence is true.
- P → Q is false only when P is true and Q false; P → Q ≡ ¬P ∨ Q.
- KB ⊨ α: α true in all worlds where the KB is true. One counterexample world disproves entailment.
- Inference rules: modus ponens, modus tollens; never infer P from P → Q and Q.
- Sound = never derives a falsehood; complete = derives everything entailed.
- Predicate logic: ∀ with →, ∃ with ∧. Unification with the occurs check.
- Forward chaining: rounds until a fixed point; not derived ≠ false.
- Resolution refutation: clauses, deny the goal, resolve to □.

## The most important question
Entailment: if it was difficult, go back to the possible worlds of Simulation 2. Picture the remaining worlds and check the query in each.

?? KB = {A → B, B → C, ¬C}. What does it entail about A? || ¬A. By modus tollens ¬C gives ¬B, then ¬B gives ¬A.
""",

"§4.2 When nothing can be proved • Simulation 6": """
In the second courtyard the robot has visited every square it could prove safe. Four squares are next to it, and logic gives the same answer for all four: **unknown**. Using only logic, the robot would stand still all night.

## Are the four squares really equal?
No. Count the maps that still fit the percepts, and give each map a weight: maps with many open drains are less likely if open drains are rare. Then sum the weights of the maps in which each square is open. One square has a 20% chance of being open, two have 31%, and one 86%.

## From possible worlds to probabilities
Logic asks whether a sentence is true in **all** remaining worlds. Probability asks in **what fraction** (weighted) of the remaining worlds it is true. It uses the same possible worlds, with a number on each.

## The rational choice
The robot should move to the square with the lowest probability of an open drain (20%), or decide whether even that risk is acceptable given the cost of waiting. This is the expected-utility reasoning of Chapter 2, now fed by probabilities.

?? Why do maps with many open drains get a smaller weight? || If each drain is open with a small probability (e.g. 0.2), a map with k open drains has probability proportional to 0.2^k · 0.8^(n−k), which falls as k grows.
""",

"§4.2 Reasoning under uncertainty • Why logic is not enough": """
Try to write a diagnosis rule: "If the page is slow, the database is overloaded." It is wrong at once: it may be the network, a large image, or an old laptop. Real rules have too many exceptions to list.

## Three reasons logic fails here
- **Laziness:** the complete list of conditions and exceptions would never end.
- **Theoretical ignorance:** for many domains nobody knows the exact laws (medicine, weather, human behaviour).
- **Practical ignorance:** even when the laws are known, we cannot measure everything in this case.
Probability summarises all of this in one number: a **degree of belief**.

## Logic versus probability
- **The world:** in both, a sentence is true or false.
- **The agent:** in logic it holds proved, disproved or unknown; in probability, a degree of belief between 0 and 1.
- **New evidence:** in logic it can only add conclusions (monotonic); in probability it can raise or lower any belief.
- **Good for:** logic for library rules, type systems, proofs; probability for sensors, diagnosis, spam, forecasts.

## What a probability means
"70% chance of rain" does not mean "a bit of rain" or "rain over 70% of the area". It means: in situations like this one, it rains on about 70 out of 100 days. Probability is about the agent's uncertainty, not about vague facts.

?? Give an example where new evidence lowers a belief. || The ground is wet, so rain is likely; then you learn the sprinkler was on, and the belief in rain falls (explaining away).
""",

"§4.2.1 Probabilistic reasoning • Bayes' rule": """
A sensor's data sheet tells us how often it signals **when it rains**. We want the other direction: how likely is rain **when it signals**? Bayes' rule turns the question round.

## Bayes' rule
P(H | E) = P(E | H) · P(H) / P(E)

- **Prior P(H):** the belief before the evidence. P(Rain) = 0.20.
- **Likelihood P(E | H):** how well the hypothesis explains the evidence. P(Signal | Rain) = 0.90.
- **Evidence P(E):** all the ways to get the evidence: P(E | H)P(H) + P(E | ¬H)P(¬H) = 0.9·0.2 + 0.1·0.8 = 0.18 + 0.08 = 0.26.
- **Posterior P(H | E):** the belief after the evidence: 0.18 / 0.26 = 0.69.

## Three rules you need
- **Not:** P(¬A) = 1 − P(A).
- **Product (and):** P(A ∧ B) = P(A | B) · P(B).
- **Total probability:** P(B) = P(B | A)P(A) + P(B | ¬A)P(¬A).
Bayes' rule follows from the product rule written both ways: P(H | E)P(E) = P(E | H)P(H).

## Independence
- A and B are **independent** if P(A | B) = P(A): one tells nothing about the other.
- They are **conditionally independent given C** if this holds once C is known. Two rain sensors: both depend on the weather, so one sensor's signal makes the other's more likely; but given the weather, they are independent. This idea makes Bayesian networks small.

> Mistake: Confusing P(Signal | Rain) = 0.9 with P(Rain | Signal). They are different numbers; Bayes' rule connects them through the prior.

?? A test has P(Positive | Disease) = 0.9, P(Positive | ¬Disease) = 0.1, P(Disease) = 0.1. Compute P(Disease | Positive). || P(Pos) = 0.9·0.1 + 0.1·0.9 = 0.09 + 0.09 = 0.18. Posterior = 0.09 / 0.18 = 0.5.
""",

"Simulation 7 • One thousand days": """
Each square is one day; blue days are rainy. Counting days makes Bayes' rule visible.

## The count
- 1000 days, 200 rainy, 800 dry (prior 20%).
- The sensor signals on 180 rainy days (90%) and on 80 dry days (10%): the 80 are **false alarms**.
- "Given the signal" means: keep only the 260 days with a signal. On 180 of them it rains: 180 / 260 = **69%**.

## The base-rate effect
In a dry month rain is rare: 1% of days. Same sensor. Of 1000 days, 10 are rainy (9 signals) and 990 dry (99 false alarms). After a signal: 9 / 108 ≈ **8%**. Nearly all signals are false alarms, because dry days are so many.

## The lesson
A good sensor is not enough. The **prior (base rate)** matters as much as the sensor quality. Ignoring it is the **base-rate fallacy**, a classic error made by doctors, engineers and juries.

## A practical method
When percentages confuse you, imagine 1000 cases and count. This is called the natural-frequency method, and it makes Bayes' rule hard to get wrong.

?? A fault occurs in 2% of builds; a test detects 95% of faults and gives 5% false alarms. Out of 1000 builds, how likely is a fault after an alarm? || 20 faulty builds give 19 alarms; 980 good builds give 49 false alarms. 19 / 68 ≈ 28%.
""",

"§4.2.1 Bayes' rule update • Algorithm and diagram": """
Bayes' rule as six steps you can apply with any numbers, and how to update with a second piece of evidence.

## The algorithm
1. Write the **prior** P(H) and P(¬H) = 1 − P(H).
2. Write the **likelihoods**: P(E | H) (hit rate) and P(E | ¬H) (false-alarm rate).
3. **Multiply:** P(E | H)·P(H) and P(E | ¬H)·P(¬H). These are the two ways to see E.
4. **Add** them: P(E).
5. **Divide:** P(H | E) = P(E | H)·P(H) / P(E). This is the posterior.
6. For another **independent** piece of evidence (conditionally independent given H), the posterior becomes the new prior; go to step 3.

## The rain sensor, twice
- Step 1–5: 0.9·0.2 = 0.18; 0.1·0.8 = 0.08; P(Signal) = 0.26; P(Rain | Signal) = 0.69.
- Second sensor signals: prior is now 0.69. 0.9·0.69 = 0.621; 0.1·0.31 = 0.031; sum 0.652; posterior 0.621 / 0.652 ≈ **0.95**.

## The area picture
Split a square's width by the prior (200 rainy, 800 dry). Inside each part, shade the fraction that gives the signal. The posterior is the shaded rainy area divided by all shaded area.

## The odds form (optional shortcut)
Posterior odds = prior odds × likelihood ratio. Prior odds 0.2/0.8 = 1/4; likelihood ratio 0.9/0.1 = 9; posterior odds 9/4, so probability 9/13 ≈ 0.69. Each independent piece of evidence multiplies the odds by its likelihood ratio.

?? Prior 0.5, hit rate 0.8, false-alarm rate 0.2. What is the posterior after one positive signal? || 0.8·0.5 = 0.4; 0.2·0.5 = 0.1; P(E) = 0.5; posterior 0.4/0.5 = 0.8.
""",

"Classwork • Bayes' rule": """
Diagnose an overloaded router from symptoms: first with a table of 1000 hours, then with the steps of Bayes' rule, then with a second symptom.

## How to work
1. **Table of 1000 hours:** rows Overloaded / Not overloaded, columns Slow / Not slow. Fill the row totals from the prior, then split each row with the likelihoods.
2. **Bayes steps:** prior, likelihoods, products, sum, divide. The result must equal (overloaded and slow) ÷ (all slow) from your table.
3. **Second symptom:** use the posterior from step 2 as the new prior, and repeat steps 3–5 with the new likelihoods.
4. **Which symptom is stronger?** Compare the likelihood ratios P(E | O) / P(E | ¬O). The larger ratio moves the belief more.

## Checks
- Every row of the table must add up to its total.
- A posterior must be between 0 and 1, and it should move towards H if the evidence is more likely under H than under ¬H.

?? Symptom A has P(A | O) = 0.8, P(A | ¬O) = 0.2; symptom B has 0.9 and 0.3. Which has the larger likelihood ratio? || A: 0.8/0.2 = 4; B: 0.9/0.3 = 3. A is the stronger evidence.
""",

"§4.2.1.1 Bayesian networks • A drawing with numbers": """
A **Bayesian network** is a drawing with numbers: one node per random variable, an arrow for each direct influence, and one small table per node.

## The rules of the drawing
- The arrows must not form a cycle: a **directed acyclic graph (DAG)**.
- Each node X has a **conditional probability table (CPT)** P(X | Parents(X)), with one row for every combination of its parents' values.
- A node without parents just has a prior.

## The joint distribution
The network defines the full joint distribution as a product of its tables:

P(R, S, Sensor, Wet) = P(R) · P(S) · P(Sensor | R) · P(Wet | R, S)

In general P(X₁, …, Xₙ) = Π P(Xᵢ | Parents(Xᵢ)).

## Why it saves numbers
A full joint table of four yes/no variables needs 2⁴ − 1 = 15 numbers. This network needs 1 (R) + 1 (S) + 2 (Sensor | R) + 4 (Wet | R, S) = **8**. With 20 variables the full table needs 1,048,575 numbers; a network where each node has at most 3 parents needs at most 20 · 8 = 160.

## A missing arrow is a statement
No arrow from Sensor to Wet means: once we know whether it rains, the sensor tells us nothing more about the ground. Each node is **conditionally independent of its non-descendants given its parents**.

## Arrows are not automatically causes
The network describes dependencies. Drawing arrows from causes to effects usually gives the smallest and most understandable network, but the mathematics does not prove causation.

?? A node has three yes/no parents. How many independent numbers does its CPT need? || 2³ = 8 (one probability per parent combination).
""",

"Simulation 8 • Ask a Bayesian network": """
Click a node to set what you observed; the other beliefs move, both along the arrows and against them.

## Reasoning patterns
- **No evidence:** P(Rain) = 20%, P(Sprinkler) = 30%.
- **Diagnostic (effect to cause):** the ground is wet. Both causes become more likely: rain 20% → 46%, sprinkler 30% → 62%.
- **Explaining away:** we also learn the sprinkler was on. Rain falls back to about 24%. Nobody said anything about rain, but the wet ground now has an explanation, so rain is needed less.
- **Causal (cause to effect):** set Rain = true and watch the probability of the sensor signal and wet ground rise.
- **Intercausal:** the explaining-away pattern links two causes that were independent before the shared effect was observed.

## Why explaining away matters
Rule-based systems struggle with it: a rule "wet → rain" cannot be weakened by learning about the sprinkler. A Bayesian network does it automatically, because it reasons with the joint distribution.

?? Rain and Sprinkler are independent before any observation. After observing Wet, are they still independent? || No. Given their common effect, they become dependent: evidence for one lowers belief in the other (explaining away).
""",

"§4.2.1.1 Inference by enumeration • Algorithm and diagram": """
**Inference by enumeration** answers any query about a Bayesian network: multiply along the tables, add, normalise.

## The algorithm
1. Write the query P(X | e): X is asked, e is observed. Every other node is **hidden**.
2. A hidden node that is not an ancestor of X or of the evidence can be **left out**: its table sums to 1.
3. For each value of X and each combination of the remaining hidden nodes, multiply one number from every table (the network's chain rule).
4. Add the products that have the same value of X (sum out the hidden nodes).
5. **Normalise:** divide each sum by the total of all sums (the factor α).

## The worked example: P(Rain | Wet = T)
- The Sprinkler is hidden and must be summed over.
- The Sensor is hidden too, but it hangs below Rain and does not influence Wet: its table sums to 1, so it is dropped. This halves the work.
- Four products, each P(Rain) · P(Sprinkler) · P(Wet = T | Rain, Sprinkler). For example, Rain = T, Sprinkler = T: 0.2 · 0.3 · 0.99 = 0.0594.
- Sum the two products with Rain = T, and the two with Rain = F; then normalise.

## Why normalising works
The unnormalised sums are P(Rain = T, Wet) and P(Rain = F, Wet). Their total is P(Wet). Dividing gives P(Rain | Wet), without computing P(Wet) separately.

## Cost
Enumeration is exponential in the number of hidden variables. Larger networks use variable elimination (reusing partial sums) or approximate methods such as sampling.

?? The unnormalised values for X = T and X = F are 0.03 and 0.09. What is P(X = T | e)? || 0.03 / (0.03 + 0.09) = 0.25.
""",

"Classwork • A Bayesian network": """
Answer diagnostic queries on a small network for a slow web page.

## How to work
1. **Count numbers:** for each node, 2^(number of parents) for yes/no variables; add them up. Compare with a full joint table of n yes/no variables: 2ⁿ − 1.
2. **Classify the nodes** for the query P(Overload | Slow): the query node, the evidence, the hidden nodes, and the hidden nodes you can drop (those that are not ancestors of the query or evidence).
3. **Products:** for each value of Overload and of each remaining hidden node, multiply one entry from each relevant table.
4. **Sum** the products per value of Overload; **normalise**.
5. **Second observation:** include the new evidence's table as one more factor in every product, then sum and normalise again.

## Interpreting the result
If a new symptom is more typical of another cause (for example a network fault), it can **lower** the belief in Overload, even though it is a symptom of trouble. Explain such a change in one sentence: which cause now explains the evidence better?

?? A network has nodes A (no parents), B (no parents), C (parents A, B) and D (parent C). How many numbers does it need, and how many does a full joint table need? || 1 + 1 + 4 + 2 = 8; full table 2⁴ − 1 = 15.
""",

"Checkpoint 4.2 • How sure are you?": """
Five questions on probability. Do the base-rate question on paper by counting 1000 cases.

## Revision summary
- Logic gives proved / disproved / unknown; probability gives a degree of belief.
- Bayes' rule: posterior = likelihood × prior ÷ evidence.
- Base rates matter: a good test for a rare event gives many false alarms.
- Sequential update: the posterior becomes the next prior (for conditionally independent evidence).
- Bayesian network: DAG + CPTs; joint = product of CPTs; far fewer numbers than a full table.
- Explaining away: observing a common effect makes its causes compete.
- Enumeration: multiply, sum out hidden nodes, normalise.

## The classic mistake
Answering P(Disease | Positive) with the hit rate P(Positive | Disease). The rare event and the many false alarms are forgotten.

?? A burglar alarm rings. Both a burglary and an earthquake can trigger it. You then hear about an earthquake. What happens to your belief in a burglary? || It decreases: the earthquake explains the alarm away.
""",

"§4.3.1 Semantic nets and frames • Things and connections": """
Logic writes knowledge as sentences. People often think in **things and their connections**. Semantic nets and frames store knowledge that way.

## Semantic nets
A graph: nodes are concepts or objects; every link has a name ("is a", "has part", "located in"). You see at once how things are connected. Example: Robo-1 —instance of→ Delivery robot —is a→ Robot —moves on→ wheels.

## Frames
A frame collects everything about one thing in **slots**, like a form with fields:
- Robo-1, instance of: Delivery robot
- battery: 80%
- is in: Library
- moves on: wheels (default inherited from Robot)
- range: if needed, battery × 5 km
A slot can hold a **value**, a **default**, or a small **procedure** (an "if-needed" demon that computes the value when asked). Frames resemble classes and objects in programming; a Java or Python class is their descendant.

## Inheritance and defaults
- **Inheritance:** if a value is missing, take it from the more general concept, one level up.
- **Default:** a value that is assumed until something more specific overrides it. Lower, more specific values win.

## The weak point: what does a link mean?
"Is a" can mean _subclass of_ (Drone is a Robot) or _member of_ (Robo-1 is a Delivery robot). Nets and frames often leave such meanings vague, so two programs may interpret the same net differently. Ontologies (4.3.2) fix this with precise semantics.

?? Why does storing "moves on wheels" once at Robot save effort? || All kinds of robot below it inherit the value; only exceptions (such as drones) need their own entry.
""",

"Simulation 9 • Inheritance with exceptions": """
Ask a question about a robot. If the answer is not stored at that frame, the search climbs one level and tries again.

## How the search runs
"What does Cheel-7 move on?" Cheel-7 has no such slot. One level up, Drone has "propellers". The search stops there and never reaches "wheels" at Robot. **The nearest value wins.**

## The danger of defaults
Remove the exception at Drone and ask again: the answer is "wheels". The system does not report an error; it uses the default, which is wrong for a drone. A forgotten exception looks exactly like a normal answer. Testing frame systems therefore means checking the exceptions explicitly.

## Procedures in slots
Some answers are computed, not stored: the range slot holds an if-needed procedure (battery × 5 km). It uses the battery value it finds by the same inheritance search.

## Non-monotonic reasoning
Defaults make reasoning **non-monotonic**: adding a fact (Cheel-7 is a drone) can remove a conclusion (moves on wheels). Classical logic cannot do this; it is the price and the power of defaults.

?? You add a new kind, Amphibious robot, under Robot, without any "moves on" slot. What will the system answer for it, and is that right? || Wheels (inherited from Robot). It may be wrong if amphibious robots also use propellers, and the system will not warn you.
""",

"§4.3.1 Inheritance in frames • Algorithm and diagram": """
Inheritance answers a question about a frame by climbing the hierarchy until a value is found.

## The algorithm
1. Start at the frame the question is about.
2. If this frame has the slot with a value, return it.
3. If the slot holds an if-needed procedure, run it and return the result.
4. Otherwise follow the instance-of or is-a link one level up and repeat.
5. The first value found wins: a value lower down overrides a default higher up.
6. If the top frame has no value either, the answer is **unknown**.

## Reading the trace
- Moves on of Cheel-7: Cheel-7 → Drone (found: propellers).
- Uses the lift, of Robo-1: Robo-1 → Delivery robot → Robot (found: yes). Three frames visited.
- Range of Cheel-7: nobody stored a number; the slot holds a procedure. It needs the battery, found at Cheel-7 itself (40%): 40% × 5 km = 2 km.

## How to write it in an exam
One row per question: Question, Frames visited (in order, with arrows), Found at, Answer. Mark which answers overrode a default.

## Multiple inheritance
If a frame has two parents with conflicting values (a robot that is both a Drone and a Ground vehicle), the simple algorithm is ambiguous. Systems need a rule, such as an order of parents, to decide. This is one reason many languages restrict multiple inheritance.

?? A question is asked about a slot that no frame in the chain has. What is the answer, and why not "no"? || Unknown. Absence of a value is not the value "no"; the system simply has no information.
""",

"Classwork • Inheritance in frames": """
Answer six questions about birds by inheritance, then see what happens when an exception is deleted.

## How to work
Columns: Question, Frames visited, Found at, Answer.
1. Start at the frame named in the question.
2. Climb one link at a time: instance-of, then is-a, up to the top frame.
3. Stop at the **first** frame that has the slot.
4. If no frame has it, write "unknown".
5. Mark every answer that came from an exception overriding a more general default.

## The deletion question
Remove the exception from the more specific frame and ask again. Follow the search: where does it stop now? Is the answer correct for the real animal? Does the system give any warning?

## What to learn from it
Defaults make a knowledge base compact, but each exception carries real knowledge. Losing one silently changes answers without any error message.

?? A frame for a particular penguin stores "home: zoo"; the Penguin frame stores "home: Antarctica". What is the penguin's home, and why? || Zoo: the value at the more specific frame (the individual) is found first and wins.
""",

"§4.3.2 Ontologies • A shared and exact vocabulary": """
An **ontology** is a shared and exact vocabulary for a domain: which kinds of things exist, how they can be related, and which rules always hold.

## The parts
- **Classes:** kinds of things, in a hierarchy. Student and Teacher are subclasses of Person.
- **Properties:** relations, with a **domain** and a **range**. enrolledIn goes from Student (domain) to Course (range).
- **Axioms:** rules that always hold. Nothing is both a Person and a Course (disjointness).
- **Individuals:** the real things, usually stored as **triples** (subject, property, object): Asha · enrolledIn · AI.

## The language stack
- **RDF:** facts as triples.
- **RDFS:** simple hierarchies, domains and ranges.
- **OWL:** rich axioms: disjoint classes, cardinality ("exactly one"), defined classes.
- **SPARQL:** a query language that searches triples by pattern.

## More than a net
OWL has a precise meaning in logic (a description logic), so a **reasoner** can infer new facts and find contradictions automatically. Two programs that use the same ontology agree on what "student" or "lab" means, which is the point of sharing it.

## A subtle point: domain and range infer, they do not check
If enrolledIn has domain Student, and the data says "Bibek enrolledIn AI", the reasoner **concludes** Bibek is a Student; it does not reject the triple. Errors only show up when an inferred fact contradicts an axiom (for example a disjointness).

?? The data contains "AI enrolledIn Asha" by mistake. With domain Student, range Course, and Person disjoint from Course, what does a reasoner infer? || AI is a Student (so a Person) and Asha is a Course. If Asha is also a Person, Person and Course are disjoint, so the reasoner reports an inconsistency.
""",

"Simulation 10 • A reasoner finds what nobody wrote": """
The data contains only names and arrows. Switch the reasoner off and on, then add a mistake.

## What the reasoner adds
- **Off:** searching for every Person returns nothing, because no triple says "Asha is a Person".
- **On:** Asha is enrolled in something → (domain of enrolledIn) Asha is a Student → (Student is a subclass of Person) Asha is a Person. The reasoner shows each step, so its conclusions are explainable.
- **Defined classes:** Bibek teaches a course and also enrols in one. The ontology defines Teaching assistant as "Teacher and Student", so the reasoner classifies Bibek as a teaching assistant. Nobody entered this.

## Finding mistakes
Someone writes the triple in the wrong order: AI enrolledIn Asha. The reasoner infers that AI is a Student (a Person) and Asha is a Course. Because Person and Course are disjoint, the data is now inconsistent, and the reasoner reports it. A plain database would store the wrong triple silently.

## Why this matters in practice
Large shared datasets (medical terms, product catalogues, knowledge graphs) are edited by many people. A reasoner catches contradictions and completes missing facts consistently for everyone.

?? Why could the plain search (reasoner off) not find Asha as a Person? || Because that fact was never stored; it only follows from the domain of enrolledIn and the class hierarchy, which only a reasoner applies.
""",

"Compare • Which form fits?": """
No form of knowledge is best for everything. Ask three questions: **what must I express, which questions will come in, and who must maintain it?**

## The forms, their strengths and weaknesses
- **Propositional logic:** simple, decidable, very fast solvers (SAT). No objects, so many copies of a rule. _Use for_ a fixed set of yes/no conditions (product configuration, package dependencies).
- **Predicate logic:** objects, relations, general rules, exact proofs. Proof search may never stop; no degrees of belief. _Use when_ rules about many objects must be exact.
- **Bayesian network:** handles noisy evidence and several possible causes. Needs numbers; exact inference can be slow in large networks. _Use when_ you diagnose or predict from uncertain signs.
- **Semantic net:** easy to draw and discuss. The meaning of links can be vague. _Use to_ explore and explain how things are connected.
- **Frames:** typical objects with defaults and procedures. Hard to express "or", "not" or "for all". _Use when_ you know the typical case and its exceptions.
- **Ontology:** exact shared vocabulary with automatic reasoning. People must agree on it first, and it takes effort to build. _Use when_ several systems or organisations must share the same meaning.

## Mixing forms
Real systems combine them: an ontology for the vocabulary, rules for policies, probabilities for diagnosis, and frames or classes in the code.

?? A hospital must exchange patient records between systems built by different vendors. Which form fits best, and why? || An ontology: it gives every system the same precise meaning for clinical terms, and a reasoner can check consistency.
""",

"Checkpoint 4.3 • Choose the representation": """
Four situations from practice and two questions on inheritance and ontologies.

## How to choose, not guess
Do not look for a key word. Ask:
1. **Is the knowledge certain?** Certain → logic. Uncertain → probability.
2. **Are there typical cases with exceptions?** → frames with defaults.
3. **Must several parties share it exactly?** → an ontology.
4. **Is it a fixed set of yes/no conditions?** → propositional logic and a SAT solver.
5. **Is it mainly for people to see connections?** → a semantic net.

## Defend and attack
Work in pairs: one defends an answer, the other attacks it with a case it handles badly. A good answer names the weakness of the chosen form and why it does not matter here.

?? A spam filter must decide from the words in an email. Which form fits? || A Bayesian network (e.g. naive Bayes): the evidence is noisy and the decision is a degree of belief.
""",

"Case closed? • Sherlock AI solves the investigation": """
Returning to the missing laptop case shows how every representation in Chapter 4 plays a distinct role — and why a trustworthy AI refuses to overclaim.

## The six stages on the missing laptop case
1. **Knowledge Base:** stores facts (`Student(Asha)`, `EnteredLab(Asha)`, `HasAccess(Asha)`, `LaptopMissing`).
2. **Logical Reasoning:** applies `HasAccess(x) → Authorized(x)` to prove `Authorized(Asha)`.
3. **Probabilistic Reasoning:** recognises that with a broken camera, suspicion is a belief, not a proof.
4. **Semantic Network:** links `Asha → Student → Person → UniversityMember`.
5. **Frame:** describes the laptop (`Owner: University`, `Location: ComputerLab`, `Status: Missing`).
6. **Ontology:** gives formal definitions and constraints over `Student`, `Laboratory`, `Authorization` and `Ownership`.

## Three core takeaways
- **Representation is not reasoning:** storing facts and drawing conclusions are separate problems.
- **Unknown is not false:** an intelligent agent must never invent guilt from missing evidence.
- **Explanation matters:** intelligence is not just producing answers, but justifying *why* they follow.

?? Why can Sherlock AI prove `Authorized(Asha)` yet still not accuse Asha of theft? || `HasAccess(Asha)` combined with `HasAccess(x) → Authorized(x)` entails `Authorized(Asha)`, whereas no rule or evidence entails `StoleLaptop(Asha)`.
""",

"In practice • Systems that you already use": """
You have used most of these ideas already, often without seeing them — and modern AI systems combine them with large language models.

## Software Engineering applications
- **Propositional logic & SAT:** boolean access-control rules and package dependency solvers (Conda, npm).
- **Predicate logic & Unification:** formal specifications, Prolog, and compiler type inference (Haskell, OCaml).
- **Forward chaining:** business rule engines and cybersecurity malware-behaviour detectors.
- **Probability & Bayesian networks:** spam filters, fault triage, medical/server diagnosis, and fraud scoring (mind the base rate!).
- **Semantic nets, Frames & Ontologies:** knowledge graphs (Google Search), domain/OOP models, and healthcare interoperability (SNOMED CT).

## Modern AI: LLM + Knowledge Base + Reasoner
A language model is fluent at parsing a user's question and explaining an answer, but it generates *likely* text rather than *proved* facts. Connecting an LLM to a structured **Knowledge Base** and **Reasoner** (RAG, Knowledge Graph RAG, or Prolog) grounds answers in verifiable rules — provided the facts and rules in the KB are accurate.

?? Why does an LLM + Knowledge Base architecture still fail if the Knowledge Base contains an outdated policy rule? || A sound reasoner faithfully derives conclusions from the KB it is given; wrong facts or outdated rules still produce wrong conclusions ("garbage in, valid proof out").
""",

"What to expect • The lab of Chapter 4": """
In the 75-minute guided lab (25 marks), you implement the core reasoning algorithms of Chapter 4 in **Python** or in **SWI-Prolog**.

## The two options in `labs/04_Knowledge_Representation_and_Reasoning/`
- **Python (`Lab_01_Logic_and_Bayesian_Reasoning.ipynb`):** implement `pl_true`, truth-table entailment, CNF conversion and resolution refutation, plus joint probability and `enumeration_ask` for a Bayesian network.
- **SWI-Prolog (`Lab_01_Logic_and_Bayesian_Reasoning_Prolog.ipynb`):** express release-pipeline rules as Horn clauses, write `needs/2` and `missing/3` using unification and recursion, and implement `joint/2` and `enumeration_ask/3`.

## How the lab works
- Each cell checks your function automatically against test cases and animates the proof trace (or Prolog `CALL/EXIT/FAIL/REDO` tree / Bayesian enumeration).
- Everything runs offline in Jupyter or VS Code, or directly in Google Colab via the course website.

?? Why can one question in a logic lab return "unknown" even when there is no bug in the program? || Under an open-world reading, if neither the query nor its negation is entailed by the facts and rules, "unknown" is the exact logical answer.
""",

"Chapter assessment • Mixed checkpoint": """
Ten questions on all four hours. Aim for at least 8 of 10; use paper for the clause question and the probability calculation.

## If you score below 8
Go back to the matching simulation:
- syntax, semantics, entailment → Simulations 1–2;
- quantifiers → Simulation 3;
- rules, unification, forward chaining → Simulation 4;
- clause form and resolution → Simulation 5;
- probability and Bayes → Simulations 6–8;
- frames and ontologies → Simulations 9–10.

## The chapter in ten lines
1. A knowledge base separates knowledge from the inference engine (TELL and ASK).
2. Semantics: a sentence is true or false in a world; P → Q is false only for T, F.
3. KB ⊨ α: α holds in every world where the KB holds.
4. Sound = never wrong; complete = misses nothing.
5. Predicate logic: ∀ with →, ∃ with ∧; unification with the occurs check.
6. Forward chaining reaches a fixed point; not derived ≠ false.
7. Resolution refutation: CNF, deny the goal, derive □.
8. Bayes: posterior = likelihood × prior ÷ evidence; never ignore the base rate.
9. Bayesian networks: DAG + CPTs, fewer numbers, explaining away.
10. Frames inherit with exceptions; ontologies give shared, exact meaning and a reasoner.

?? Name one representation that is monotonic and one that is not. || Classical logic is monotonic; frames with defaults (and probabilistic beliefs) are not.
""",

"Review questions and further reading": """
These questions have the style of the exam. Write the full answers by hand.

## How to approach the typical questions
- **Syntax vs semantics:** syntax = which strings are sentences (grammar); semantics = in which worlds they are true. Example: "P ∧ ∨ Q" is not a sentence; "P → Q" is a sentence that is false only when P is true and Q false.
- **P → Q ≡ ¬P ∨ Q:** write both truth tables and show the columns are identical.
- **"Every student who passed Programming may use some lab":** ∀x (Student(x) ∧ Passed(x, Programming)) → ∃y (Lab(y) ∧ MayUse(x, y)). ∀ goes with →, ∃ with ∧.
- **(P ∧ Q) → R to clauses, then prove R:** clause {¬P, ¬Q, R}; add {P}, {Q}, {¬R}; resolve to □.
- **"Not derived" vs "false":** closed world (databases) vs open world (logic, the web).
- **Fault in 2% of builds, 95% detection, 5% false alarms:** count 1000 builds: 19 true alarms, 49 false; 19 / 68 ≈ 28%.
- **Bayesian network for a slow page with two causes and two symptoms:** count the CPT entries per node.
- **A laptop as a semantic net and as a frame,** with one default and one exception.

## Further reading
Russell and Norvig, _Artificial Intelligence: A Modern Approach_: Chapters 7 (logical agents, including the wumpus world, which inspired our courtyard), 8–9 (first-order logic and inference), 12–13 (probability and Bayesian networks). Keep your rules from the logic questions: you can reuse them in the expert system of Chapter 5.

?? With 1000 builds, 2% faulty, 95% detection and 5% false alarms, how many alarms are there in total? || 19 true alarms + 49 false alarms = 68.
""",
}
