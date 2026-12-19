"""Depth reading for Chapter 5: Expert Systems (DocByte — NCIT Laptop Help Desk)."""

READING = {
"Expert Systems": """
In Chapter 4 we learned how an agent represents knowledge and reasons logically or probabilistically. In Chapter 5 we turn those pieces into a complete, practical **Expert System** called **DocByte** for NCIT's laptop help desk.

## Why expert systems matter
- They preserve rare specialist knowledge in clear, editable form.
- They keep **domain knowledge** separate from the **inference program**.
- They justify every recommendation with traceable rules (**How?** and **Why?**).

?? What is the core architectural idea of an expert system? || Separating declarative domain knowledge (Knowledge Base) from the reasoning program (Inference Engine), paired with an explanation facility.
""",

"Opening story • Bikram Dai is leaving NCIT!": """
When senior technician **Bikram Dai** leaves NCIT, years of practical laptop troubleshooting leave in his head unless our Software Engineering team captures them.

## Why hard-coded scripts fail
Embedding troubleshooting logic inside nested `if/else` statements makes updates risky, prevents reuse, and cannot automatically explain which rule triggered a piece of advice.

## DocByte's mission
1. Store laptop fault knowledge cleanly in a Knowledge Base.
2. Reason from observed symptoms (**forward**) and from fault hypotheses (**backward**).
3. Handle uncertain clues transparently (MYCIN-style Certainty Factors).
4. Explain every question and every final recommendation.

?? Name one real-world software team situation where institutional knowledge is lost like Bikram Dai's. || On-call incident triage when a senior engineer leaves without runbooks or rule-based diagnostic guides.
""",

"Chapter route • Four lecture hours (5.1–5.6)": """
Chapter 5 covers all six official Pokhara University syllabus topics across four lecture hours and six interactive experiments.

- **Hour 1:** 5.1 Definition & History (DENDRAL, MYCIN, XCON) and 5.2 Architecture (the 6 boxes).
- **Hour 2:** 5.3 Knowledge Representation — all five syllabus forms (5.3.1–5.3.5).
- **Hour 3:** 5.4 Inference Mechanisms — Forward Chaining (5.4.1) and Backward Chaining (5.4.2).
- **Hour 4:** 5.5 Knowledge Acquisition & Learning (CBR, EBL, Analogy) and 5.6 Applications + modern LLM hybrids.

?? Which syllabus hour covers the difference between forward and backward chaining? || Hour 3 (Section 5.4 Inference Mechanisms).
""",

"§5.1 What is an expert system? • Code vs rules vs ML": """
An **expert system** solves narrow, knowledge-intensive problems at specialist level using explicit rules and logical inference.

## Three ways to build smart software
Conventional program :: Logic is embedded in procedural code; fast and exact, hard to explain.
Expert system :: Declarative rules live in a separate Knowledge Base; easy to update and audit with **Why/How** traces.
Machine learning model :: Learns numerical weights from large datasets; great for noisy images, speech, and patterns, harder to audit rule-by-rule.

?? Which approach fits best when a regulated domain has clear rules, little training data, and mandatory audit trails? || An expert system.
""",

"§5.1 History • DENDRAL, MYCIN, XCON to modern hybrids": """
Expert systems powered the first wave of commercial AI applications and established ideas still used in rule engines and hybrid AI today.

## Key milestones for exams
- **DENDRAL (1965):** First famous expert system (Stanford); inferred molecular structures from mass spectrometry.
- **MYCIN (1972–76):** Diagnosed bacterial blood infections using backward chaining, **Certainty Factors (−1 to +1)**, and interactive **Why/How** explanations.
- **XCON / R1 (1980):** DEC's forward-chaining VAX server configurator that saved millions of dollars annually.
- **Late 1980s slowdown:** High maintenance cost, brittleness outside narrow domains, and the **knowledge acquisition bottleneck**.
- **2000s–Present:** Embedded business rule engines (Drools, tax/IAM policies) and modern **LLM + Rule Engine** hybrids.

?? Why wasn't MYCIN deployed widely in real hospitals despite matching specialist accuracy? || Legal liability, slow manual data entry, and hospital workflow integration challenges.
""",

"Experiment 1 • Meet MYCIN: Certainty Factors & “How?”": """
Early expert systems needed a pragmatic way to combine incomplete, noisy clues without full Bayesian probability tables. **MYCIN** introduced **Certainty Factors (CF)** in `[−1, +1]`.

## Core CF rules
- **AND rule:** `CF(A ∧ B) = min(CF(A), CF(B))`
- **OR rule:** `CF(A ∨ B) = max(CF(A), CF(B))`
- **Rule propagation:** `CF(conclusion) = CF(rule) × max(0, CF(evidence))`
- **Combining two positive supports:** `CF_total = CF1 + CF2 × (1 − CF1)`

> Formula: Two clues of `0.50` each give `0.50 + 0.50 × 0.50 = 0.75` — confidence approaches `1.0` smoothly without exceeding it.

?? What is the combined CF of two independent positive evidences with CF1 = 0.60 and CF2 = 0.50? || 0.60 + 0.50 × (1 − 0.60) = 0.60 + 0.20 = 0.80.
""",

"Checkpoint 5.1 • Definition and history": """
Use this quick check to confirm you can contrast expert systems with conventional programs and ML, and recall the core historical milestones (DENDRAL, MYCIN, XCON).

?? What three ideas made MYCIN famous? || Backward chaining, Certainty Factors, and Why/How explanations.
""",

"§5.2 Architecture • The 6 boxes inside DocByte": """
Every Pokhara University exam paper frequently asks for the **labeled architecture diagram** of an expert system. Practice drawing all **6 core boxes**:

1. **User Interface:** Translates user questions/symptoms into internal symbols and displays advice cleanly.
2. **Working Memory:** Temporary scratchpad storing facts for the *current* case only.
3. **Inference Engine:** Domain-independent reasoning engine that matches rules against facts (forward or backward).
4. **Knowledge Base (KB):** Permanent store of domain rules, facts, frames, and ontologies.
5. **Explanation Facility:** Explains **How?** a conclusion was reached and **Why?** a question is asked.
6. **Knowledge Acquisition Module:** Interface used by the Knowledge Engineer and Domain Expert to add, test, and maintain rules.

?? Which box is cleared when a new student brings a different laptop to the help desk? || Working Memory — the permanent Knowledge Base remains unchanged.
""",

"§5.2 Component roles • HOW vs WHY": """
Understanding **How?** vs **Why?** explanations separates a strong exam answer from a vague one.

## HOW? vs WHY?
- **HOW?** looks *backward* along the proof trace to show which rules and facts produced a conclusion.
- **WHY?** looks *upward* at the active goal stack to explain why the system is asking the user for a specific missing fact.

> Mistake: Treating Knowledge Base and Working Memory as the same store. Always explain that KB holds long-term rules while Working Memory holds current-ticket facts.

?? If DocByte asks "Is the fan spinning?", what does a student learn by clicking "Why?"? || Which rule (R3) and which goal hypothesis (`display_fault` / `replace_screen_cable`) depend on that answer.
""",

"Experiment 2 • Architecture X-Ray: follow a ticket": """
Trace one black-screen ticket step by step from the student's mouth through every box inside DocByte.

- **Steps 1–3:** Capture plain-English symptoms → structured symbols in **Working Memory**.
- **Steps 4–5:** **Inference Engine** matches **KB** rules (`R3`, then `R4`) and writes derived facts back into Working Memory.
- **Step 6:** **Explanation Facility** records the full chain for auditability.
- **Step 7:** **Knowledge Acquisition** lets Bikram Dai add new rules later with zero changes to the Inference Engine.

?? When a new laptop dock fault rule is added, which component is updated and which stays unchanged? || The Knowledge Base is updated via Knowledge Acquisition; the Inference Engine stays unchanged.
""",

"Checkpoint 5.2 • Architecture": """
Confirm you can draw and label all 6 boxes from memory and distinguish Working Memory, KB, HOW, and WHY.

?? Which component turns natural-language inputs into structured facts? || The User Interface.
""",

"§5.3 Knowledge representation • All 5 syllabus forms": """
Section 5.3 covers **five** ways expert systems store knowledge:

1. **5.3.1 Logic-based:** Formal sentences (`∀`, `∃`, `→`) with exact proof semantics.
2. **5.3.2 Rule-based:** Modular `IF condition THEN conclusion` production rules.
3. **5.3.3 Semantic networks:** Graphs of concepts and labeled links (`is-a`, `has-a`).
4. **5.3.4 Ontology-based:** Formal classes, typed properties, and axioms (RDF/RDFS/OWL) checked by reasoners.
5. **5.3.5 Frame-based:** Structured objects with slots, defaults, and exception overrides.

?? Why do real expert systems often combine more than one representation? || Different knowledge types fit different forms: e.g., frames for typical devices, rules for troubleshooting steps, and ontologies for shared terminology.
""",

"§5.3.1 Logic-based & §5.3.2 Rule-based systems": """
Both logic and rules support deduction, but **production rules** (`IF ... THEN ...`) are easier for domain experts to read and attach Certainty Factors to.

## Declarative vs Procedural Knowledge (exam classic!)
Declarative knowledge :: States **what** is true as data (facts and rules stored outside code), making it easy to inspect, reuse, and explain.
Procedural knowledge :: States **how** to perform steps directly inside code/procedures; faster to run, harder to modify or ask "Why?".

?? Give one example each of declarative and procedural knowledge in software engineering. || Declarative: SQL query or `IF disk_full THEN clean_disk` rule. Procedural: a Python `for`-loop implementing bubble sort.
""",

"§5.3.3 Semantic nets & §5.3.5 Frame-based systems": """
**Semantic networks** visualize concepts and labeled connections (`is-a`, `instance-of`, `has-a`). **Frames** organize everything about one concept or object into named **slots** supporting **default inheritance and exceptions**.

## Nearest-Value-Wins Inheritance
To look up a slot on `Ram's laptop`, check `Ram's laptop` first. If missing, climb to `Chromebook`, then `Laptop`, then `Device`. Here `Chromebook` overrides `can_install_apps = False`, while `has_battery = True` is inherited from `Laptop`.

?? Why is informal "is-a" considered a weakness of plain semantic networks? || It can ambiguously mean either "subset of" (Chromebook → Laptop) or "member of" (Ram's laptop → Chromebook).
""",

"§5.3.4 Ontology-based systems • Exact shared meaning": """
An **ontology** formally defines the classes, typed relationships (`domain → range`), and strict axioms (such as `Disjoint(Device, Person)`) for a domain so multiple systems share exact meaning.

## Semantic Web Stack
- **RDF:** Facts as triples `(subject, predicate, object)`.
- **RDFS:** Subclass hierarchies, domain, and range.
- **OWL:** Rich logic axioms (disjoint classes, cardinality constraints).
- **SPARQL:** Query language over triples.

> Mistake: Thinking domain and range work like form validation. An OWL reasoner *infers* types from domain/range first, and flags an error only when another axiom (like disjointness) creates a contradiction.

?? What enables an ontology reasoner to catch `Ram ownedBy DellLaptop` when `ownedBy : Device → Person`? || The `DisjointClasses(Device, Person)` axiom — Ram is inferred to be both Device and Person, causing an inconsistency.
""",

"Experiment 3 • Same laptop fact in all 5 representations": """
Flip through all five tabs (`5.3.1` to `5.3.5`) to see the exact same NCIT laptop knowledge encoded in Logic, Production Rules, Semantic Net, OWL Ontology, and Frame Cards.

?? Which of the 5 formats is usually easiest for a non-programmer technician to review directly? || Rule-based (`IF–THEN`) or Semantic Network.
""",

"Checkpoint 5.3 • Five representations": """
Review your understanding of logic, rules, semantic nets, ontologies, frames, and declarative vs procedural knowledge.

?? Which representation handles "most laptops can install apps, except Chromebooks cannot" most naturally? || Frame-based systems with default inheritance and overrides.
""",

"§5.4.1 Forward chaining • Match, Resolve, Fire": """
**Forward chaining** is **data-driven**: begin with all observed facts in Working Memory, match rules whose `IF` conditions are satisfied, pick one rule via **conflict resolution**, add its `THEN` conclusion to Working Memory, and repeat until no new fact can be added (**fixed point**).

## Conflict Resolution Strategies
Specificity :: Prefer the rule with the most conditions (most tailored match).
Recency :: Prefer the rule matching the newest fact added to Working Memory.
Priority / Salience :: Prefer the rule with the highest expert-assigned importance (e.g., safety alerts first).

?? What happens if two rules both match Working Memory at the same time? || The inference engine applies a conflict-resolution strategy (specificity, recency, priority, or rule order) to pick one deterministically.
""",

"Experiment 4 • Forward Chaining Lab (Laptop Help Desk)": """
Test the exact laptop help-desk rules used in **Chapter 5 Lab 1**. Toggle symptoms, switch Conflict Resolution strategies, and watch derived facts propagate across passes.

> Try this: Load **Slow after update**. Notice `R8` cannot fire on pass 1 because it depends on the intermediate conclusions of `R6` (`storage_bottleneck`) and `R7` (`update_loop`).

?? Why does switching Conflict Resolution from Rule Order to Specificity change which advice appears first? || Specificity fires `R8` (2 conditions) ahead of `R9` (1 condition) once both `storage_bottleneck` and `update_loop` exist.
""",

"§5.4.2 Backward chaining • Goal-driven & “Why?”": """
**Backward chaining** is **goal-driven**: start from a target hypothesis (e.g., `replace_screen_cable?`), find rules whose `THEN` part matches it, and recursively verify their `IF` conditions — asking the user **only** facts needed for the active goal.

## Short-circuit benefit
If `R3` requires `fan_spins ∧ black_screen` and the user answers **NO** to `fan_spins`, backward chaining immediately rules out `R3` without wasting time asking about `black_screen` or `external_ok`.

?? Which real-world systems rely heavily on backward chaining? || Diagnostic wizards, medical advisors like MYCIN, and the Prolog language interpreter.
""",

"Experiment 5 • Backward Chaining & “Why are you asking?”": """
Play the role of a student at the help desk while DocByte tests one fault hypothesis at a time. Click **"Why are you asking?"** at any prompt to inspect the active goal stack.

?? How does backward chaining save user effort compared to forward chaining? || It requests only facts relevant to proving the current hypothesis and stops early as soon as a required condition fails.
""",

"Checkpoint 5.4 • Inference mechanisms": """
Verify you can distinguish forward vs backward chaining, name conflict-resolution strategies, and recognize the stopping condition of forward chaining (fixed point).

?? When does a forward-chaining loop terminate? || When a full pass over the rules adds no new facts to Working Memory.
""",

"§5.5 Knowledge acquisition • The bottleneck & 5 techniques": """
**Knowledge acquisition** is often the slowest, hardest step in building an expert system — known as the **knowledge acquisition bottleneck**. Experts rely on intuition and frequently skip "obvious" steps when speaking.

## Five key elicitation techniques
- **Structured Interview:** Planned questions covering common cases and edge cases.
- **Protocol Analysis (Think-Aloud):** Watching the expert solve a real case while narrating every step.
- **Case / Log Review:** Mining past solved tickets to reveal frequent patterns.
- **Card Sorting / Repertory Grid:** Organizing symptoms and faults into clean hierarchies.
- **Rapid Prototyping:** Demonstrating a small working KB early so experts spot missing rules quickly.

?? Why is think-aloud protocol analysis often more revealing than a standard interview alone? || It captures subtle heuristic checks that experts perform automatically and forget to describe out loud.
""",

"§5.5 Rule anomalies • Four bugs to catch before launch": """
Even when every rule is syntactically valid, interacting rules can introduce silent logical bugs:

1. **Contradiction (Conflict):** Identical symptoms yield opposite conclusions (`screen_ok` and `¬screen_ok`).
2. **Redundancy:** Duplicate rules produce the same result, creating maintenance drift.
3. **Subsumption:** A broader rule (`A → C`) always fires before a narrower rule (`A ∧ B → C`).
4. **Circular / Infinite Cycle:** Rules form a loop (`A → B` and `B → A`), requiring duplicate-fact guards.

?? How should software engineers prevent rule regressions when adding new rules? || Maintain a regression test suite of past verified tickets and re-run it after every rule-base change.
""",

"§5.5 Learning in expert systems • CBR, EBL & Analogy": """
Three classic learning approaches allow knowledge-based systems to improve over time:

- **Case-Based Reasoning (CBR):** Solves new problems by adapting past solved cases using the **4 R's cycle**: **Retrieve → Reuse → Revise → Retain**.
- **Explanation-Based Learning (EBL):** Generalizes a reusable rule from a *single* explained example (e.g., understanding why a specific `Cup` can hold liquid and be lifted).
- **Learning by Analogy:** Transfers relational structure from a familiar domain (e.g., water pipes) to solve problems in a new domain (e.g., electrical circuits).

?? How does CBR differ from a pure rule-based expert system? || CBR stores specific past cases rather than general IF–THEN rules, making it easier to retain new exceptions without rewriting interacting rules.
""",

"Experiment 6 • CBR Matcher & Rule Bug Detective": """
Explore both sides of Section 5.5:
- **Tab A (CBR):** Toggle ticket symptoms to retrieve the highest-similarity past ticket using Jaccard overlap, then click **Retain** to add your new case permanently to the live case base.
- **Tab B (Bug Detective):** Diagnose contradiction, cycle, and subsumption bugs in sample rule pairs.

?? If a ticket shares 1 tag out of 4 unique tags with a past case, what is its Jaccard match score? || 1 / 4 = 25%.
""",

"Checkpoint 5.5 • Knowledge acquisition and learning": """
Check your recall of the knowledge acquisition bottleneck, protocol analysis, the CBR 4 R's cycle, and the four rule-base anomalies.

?? Put the 4 R's of CBR in exact order. || Retrieve, Reuse, Revise, Retain.
""",

"§5.6 Applications • Where expert systems shine today": """
Expert systems remain vital wherever **explicit policies, safety checks, and auditability** matter: healthcare alerts, CI/CD linters, IAM access policies, tax & loan eligibility engines, hardware configuration (XCON), help desks, and offline agricultural diagnostics.

## Honest limitations
They are brittle outside their narrow domain, lack commonsense reasoning, hit the knowledge acquisition bottleneck, and struggle with raw unstructured inputs like photos or audio — motivating **Neural Networks** in Chapter 6.

?? Give one task suited to a rule-based expert system and one suited to a neural network. || Expert system: loan/tax compliance check. Neural network: detecting defects in raw camera photos.
""",

"Modern AI • Expert System + LLM (Hybrid Architecture)": """
Modern **neuro-symbolic** AI systems combine the fluency of Large Language Models with the reliability of deterministic rule engines.

1. **LLM Parser** converts messy user text into validated structured symbols.
2. **Expert System / Rule Engine** checks exact rules and produces a proof trace.
3. **LLM Explainer** presents the verified conclusion in clear natural language.

> Careful: If the LLM misreads a symptom from the user's message, a sound rule engine will still produce a wrong conclusion. Always validate extracted inputs!

?? What does the Rule Engine guarantee that a standalone LLM cannot? || Deterministic, repeatable, and auditable policy verification with a complete rule trace.
""",

"What to expect • Chapter 5 Lab 1 (Python)": """
In `labs/05_Expert_Systems/Lab_01_Expert_System_Forward_Backward_Chaining_Frames.ipynb`, you implement DocByte's core engine in **pure Python** (no external libraries, **75 minutes · 25 marks**):

- **Part 1:** `forward_chain(rules, memory)` — match, fire, repeat until fixed point.
- **Part 2:** `backward_chain(rules, memory, goal)` — recursive goal proving.
- **Part 3:** Frame inheritance across `Ram's laptop → Chromebook → Laptop → Device`.

?? Why must you place `ch5_lab1_tools.py` in the same folder as the notebook? || The notebook imports the laptop rules, test cases, checks, and trace animations from that companion file.
""",

"Chapter summary • One-page cheat sheet (5.1–5.6)": """
Use this page as your concise pre-exam map covering every single syllabus item in Chapter 5:
- **5.1:** Definition, vs code & ML, DENDRAL / MYCIN / XCON.
- **5.2:** 6-box architecture, Working Memory vs KB, HOW vs WHY.
- **5.3:** Logic, Rules, Semantic Nets, Ontologies, Frames.
- **5.4:** Forward chaining + conflict resolution, Backward chaining + goal stack.
- **5.5:** Acquisition bottleneck, 5 elicitation techniques, 4 anomalies, CBR / EBL / Analogy.
- **5.6:** Real-world domains, limitations, and LLM + Rule Engine hybrids.

?? What core limitation of expert systems leads directly into Chapter 6 (Neural Networks)? || Many real-world tasks (images, speech, complex bug patterns) have rules too messy or implicit to write down manually — requiring learning from data.
""",

"Chapter 5 assessment • Mixed checkpoint": """
Eight mixed questions across all six syllabus sections (5.1–5.6). Aim for at least 6/8 before moving to Lab 1 and Chapter 6.

?? Which two diagrams should you be able to draw cleanly by hand for the Pokhara University exam? || The 6-component Expert System Architecture diagram and a Forward vs Backward Chaining rule trace.
""",

"Review questions and transition to Chapter 6": """
These seven prompts mirror Pokhara University Chapter 5 long and short exam questions. Pair them with the **Chapter 5 Question Bank** (`12` short + `10` long questions with full outlines) for thorough revision before starting **Chapter 6: Artificial Neural Networks**.

?? Which syllabus topic bridges Chapter 5 into Chapter 6? || Learning from data when experts cannot explicitly articulate IF–THEN rules.
""",
}
