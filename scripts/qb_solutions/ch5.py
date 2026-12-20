"""Chapter 5 · Expert Systems — full solutions to the long questions."""

import re

from figures import diagram
from past_papers_data import QUESTIONS

PP = {q["id"]: q["answer"] for q in QUESTIONS}

# ---------------------------------------------------------------- figures
ARCHITECTURE = diagram(
    {
        "user": (60, 60, "User", {"kind": "env", "w": 80}),
        "ui": (200, 60, "User interface", {"kind": "mem", "w": 130}),
        "ie": (390, 60, "Inference engine\n(forward / backward\nchaining, conflict res.)", {"kind": "agent", "w": 180, "h": 74}),
        "kb": (600, 60, "Knowledge base\nrules + facts", {"kind": "goal", "w": 150}),
        "wm": (390, 175, "Working memory\n(facts of this case)", {"kind": "mem", "w": 170}),
        "ex": (200, 175, "Explanation facility\nWHY? HOW?", {"kind": "out", "w": 170}),
        "ka": (600, 175, "Knowledge-acquisition\nfacility", {"kind": "goal", "w": 170}),
        "ke": (600, 265, "Knowledge engineer", {"kind": "env", "w": 160}),
        "de": (330, 265, "Domain expert", {"kind": "env", "w": 130}),
    },
    [("user", "ui", "", {"both": True}), ("ui", "ie", "", {"both": True}), ("ie", "kb", "", {"both": True}),
     ("ie", "wm", "", {"both": True}), ("ie", "ex"), ("ex", "ui"), ("ka", "kb"), ("ke", "ka"),
     ("de", "ke", "interviews,\ncases", {"both": True})],
    700, 295, "Architecture of an expert system: the inference engine applies the knowledge base to the facts in "
              "working memory; the explanation facility justifies its reasoning to the user.",
)

KA_WORKFLOW = diagram(
    {
        "id": (75, 50, "1. Identify\nscope, experts", {"kind": "mem", "w": 130}),
        "el": (245, 50, "2. Elicit\ninterviews, think-aloud", {"kind": "mem", "w": 186}),
        "co": (430, 50, "3. Conceptualise\nconcepts, relations", {"kind": "mem", "w": 160}),
        "fo": (600, 50, "4. Formalise\nrules, frames, CFs", {"kind": "mem", "w": 160}),
        "im": (600, 160, "5. Implement\nshell / code", {"kind": "agent", "w": 150}),
        "te": (400, 160, "6. Test & validate\nwith expert on cases", {"kind": "out", "w": 180}),
        "ma": (180, 160, "7. Deploy & maintain", {"kind": "goal", "w": 170}),
    },
    [("id", "el"), ("el", "co"), ("co", "fo"), ("fo", "im"), ("im", "te"), ("te", "ma"),
     ("te", "el", "missing / wrong rules", {"dashed": True, "bend": 18})],
    690, 215, "The knowledge engineer's workflow — iterative: testing sends the engineer back to the expert.",
)

CBR_CYCLE = diagram(
    {
        "new": (90, 40, "New problem", {"kind": "out", "w": 120}),
        "lib": (330, 150, "Case library\n(past cases +\noutcomes)", {"kind": "goal", "w": 150, "h": 74}),
        "ret": (330, 40, "1. RETRIEVE\nmost similar case", {"kind": "mem", "w": 160}),
        "reu": (560, 150, "2. REUSE\nadapt its solution", {"kind": "mem", "w": 160}),
        "rev": (330, 260, "3. REVISE\ntest, repair", {"kind": "mem", "w": 150}),
        "ret2": (100, 150, "4. RETAIN\nstore new case", {"kind": "mem", "w": 150}),
    },
    [("new", "ret"), ("ret", "reu", "", {"bend": -20}), ("reu", "rev", "", {"bend": -20}), ("rev", "ret2", "", {"bend": -20}),
     ("ret2", "ret", "", {"bend": -20}), ("lib", "ret", "", {"dashed": True}), ("ret2", "lib", "", {"dashed": True})],
    680, 290, "The 4R cycle of case-based reasoning (Aamodt & Plaza).",
)

LAPTOP_FC = diagram(
    {
        "f1": (80, 40, "no_power", {"kind": "env"}), "f2": (80, 110, "led_off", {"kind": "env"}),
        "f3": (80, 180, "adapter_warm", {"kind": "env", "w": 120}),
        "r1": (260, 75, "R1 → adapter_fault?\n(conditions met)", {"kind": "mem", "w": 170}),
        "r3": (260, 180, "R3: adapter_warm →\nadapter_has_power", {"kind": "mem", "w": 170}),
        "r2": (460, 120, "R2: adapter_fault ∧\nadapter_has_power →\ndc_jack_or_board", {"kind": "agent", "w": 180, "h": 70}),
        "d": (630, 120, "Diagnosis:\nDC jack /\nmainboard", {"kind": "out", "w": 120, "h": 70, "bold": True}),
    },
    [("f1", "r1"), ("f2", "r1"), ("f3", "r3"), ("r1", "r2"), ("r3", "r2"), ("r2", "d")],
    700, 220, "Forward-chaining trace for the laptop rule base (see the table).",
)

CF_FLOW = diagram(
    {
        "e1": (80, 40, "fever\nCF 0.8", {"kind": "env", "w": 100}), "e2": (80, 110, "stiff neck\nCF 0.6", {"kind": "env", "w": 100}),
        "e3": (80, 185, "headache\nCF 0.9", {"kind": "env", "w": 100}), "e4": (80, 255, "vaccinated\nCF 1.0", {"kind": "env", "w": 100}),
        "and": (230, 75, "AND → min\n= 0.6", {"kind": "mem", "w": 110}),
        "r1": (380, 75, "R1 (CF 0.7)\n0.7 × 0.6 = 0.42", {"kind": "goal", "w": 150}),
        "r2": (380, 185, "R2 (CF 0.5)\n0.5 × 0.9 = 0.45", {"kind": "goal", "w": 150}),
        "r3": (380, 255, "R3 (CF −0.4)\n−0.4 × 1 = −0.4", {"kind": "out", "w": 150}),
        "c12": (560, 130, "combine +,+\n0.42 + 0.45(1−0.42)\n= 0.681", {"kind": "mem", "w": 170, "h": 64}),
        "h": (590, 250, "meningitis\nCF = 0.468", {"kind": "agent", "w": 140, "bold": True}),
    },
    [("e1", "and"), ("e2", "and"), ("and", "r1"), ("e3", "r2"), ("e4", "r3"), ("r1", "c12"), ("r2", "c12"),
     ("c12", "h", "(0.681 − 0.4)\n÷ (1 − 0.4)", {"lx": 52}), ("r3", "h")],
    700, 290, "Certainty-factor propagation: AND takes the minimum, a rule multiplies, parallel evidence combines.",
)

ANOMALIES = diagram(
    {
        "a": (80, 50, "A", {"shape": "circle", "w": 46, "kind": "mem"}), "b": (230, 50, "B", {"shape": "circle", "w": 46, "kind": "mem"}),
        "nb": (230, 140, "¬B", {"shape": "circle", "w": 46, "kind": "out"}),
        "c": (380, 50, "C", {"shape": "circle", "w": 46, "kind": "mem"}),
        "lab1": (335, 140, "contradiction:\nA → B and A → ¬B", {"shape": "text", "size": 11, "color": "#b8323e", "w": 120}),
        "lab2": (520, 50, "cycle: B → C → B", {"shape": "text", "size": 11, "color": "#b8323e", "w": 120}),
    },
    [("a", "b", "R1"), ("a", "nb", "R2"), ("b", "c", "R3", {"bend": 14}), ("c", "b", "R4", {"bend": 14})],
    620, 180, "A rule-dependency graph makes anomalies visible: two arcs from A reach B and ¬B (contradiction), "
              "B and C point at each other (cycle).",
)

HYBRID = diagram(
    {
        "user": (60, 70, "User\nquestion", {"kind": "env", "w": 90}),
        "llm": (220, 70, "LLM: parse intent,\nextract facts (JSON)", {"kind": "goal", "w": 170}),
        "rag": (220, 180, "Retriever: policies,\nmanuals (RAG)", {"kind": "mem", "w": 170}),
        "rules": (450, 70, "Rule engine:\ndeterministic decision\n+ HOW trace", {"kind": "agent", "w": 180, "h": 70}),
        "ver": (450, 180, "Validator: schema,\nlimits, policy checks", {"kind": "out", "w": 170}),
        "ans": (680, 120, "LLM: explain the\ndecision in plain\nlanguage + sources", {"kind": "goal", "w": 160, "h": 70}),
    },
    [("user", "llm"), ("llm", "rules", "facts"), ("rag", "llm", "context"), ("rules", "ver"), ("ver", "ans"),
     ("rules", "ans", "decision\n+ trace", {"ly": -16})],
    770, 230, "Hybrid pipeline: the LLM handles language, the rule engine makes the auditable decision.",
)

LIFECYCLE = diagram(
    {
        "p": (80, 50, "1. Problem\nidentification", {"kind": "mem", "w": 130}),
        "c": (250, 50, "2. Conceptual-\nisation", {"kind": "mem", "w": 130}),
        "f": (420, 50, "3. Formalisation", {"kind": "mem", "w": 140}),
        "i": (590, 50, "4. Implementation", {"kind": "agent", "w": 150}),
        "t": (500, 150, "5. Testing &\nvalidation", {"kind": "out", "w": 140}),
        "d": (280, 150, "6. Deployment &\nmaintenance", {"kind": "goal", "w": 150}),
    },
    [("p", "c"), ("c", "f"), ("f", "i"), ("i", "t"), ("t", "d"), ("t", "f", "reformulate", {"dashed": True, "bend": 16}),
     ("t", "c", "new concepts", {"dashed": True, "bend": 28})],
    680, 200, "Expert-system development life cycle (Buchanan et al.): iterative, with feedback from testing.",
)

_arch_text = re.sub(r"\*\*Architecture\*\*\n```.*?```\n", "", PP["c5-architecture"], flags=re.S)

LONG = {
    0: ARCHITECTURE + "\n\n" + _arch_text + """

### How the components work together (one consultation)
1. The user describes the case through the **user interface** ("printer shows error 50.4").
2. The facts go into **working memory**.
3. The **inference engine** matches rules in the **knowledge base** against working memory, resolves conflicts and fires a rule, adding a new fact or asking a question.
4. When the user asks *why* a question is needed or *how* a conclusion was reached, the **explanation facility** shows the rule chain.
5. New or corrected knowledge enters through the **knowledge-acquisition facility**, maintained by the knowledge engineer with the domain expert.
""",
    1: KA_WORKFLOW + "\n\n" + PP["c5-knowledge-acquisition"] + """

### Validation techniques the knowledge engineer uses
- **Case testing:** run the system on solved historical cases and compare with the expert's decisions (accuracy, agreement rate).
- **Blind (Turing-style) test:** other experts rate the system's and the expert's answers without knowing which is which.
- **Consistency checks:** automatic detection of redundant, conflicting, circular or unreachable rules.
- **Regression suite:** every corrected error becomes a test case so it never returns.
""",
    2: """### 1. Rule base (laptop power / network troubleshooting)
| Rule | IF | THEN |
|---|---|---|
| R1 | no_power ∧ led_off | adapter_fault_suspected |
| R2 | adapter_fault_suspected ∧ adapter_has_power | dc_jack_or_mainboard_fault |
| R3 | adapter_warm | adapter_has_power |
| R4 | battery_led_blinking_amber | battery_fault |
| R5 | wifi_connected ∧ no_internet ∧ other_devices_ok | dns_or_ip_config_problem |
| R6 | dns_or_ip_config_problem | advise: renew IP / flush DNS |
| R7 | dc_jack_or_mainboard_fault | advise: send to service centre |

Observed facts (working memory): **no_power, led_off, adapter_warm**.

### 2. Forward chaining (data-driven)
""" + LAPTOP_FC + """
| Cycle | Rules whose IF part matches | Fired | Working memory after |
|---|---|---|---|
| 1 | R1 (no_power ∧ led_off), R3 (adapter_warm) | R1 | + adapter_fault_suspected |
| 2 | R3 | R3 | + adapter_has_power |
| 3 | R2 | R2 | + dc_jack_or_mainboard_fault |
| 4 | R7 | R7 | + advise: send to service centre |
| 5 | none new | — | stop |
The system reaches the diagnosis without being asked for it — useful when the user only reports symptoms.

### 3. Backward chaining (goal-driven)
Hypothesis to check: **dc_jack_or_mainboard_fault**.
```
dc_jack_or_mainboard_fault ?                   (R2)
├── adapter_fault_suspected ?                  (R1)
│     ├── no_power ?   → in working memory ✓
│     └── led_off ?    → ASK user: "Is the power LED off?"  yes ✓
└── adapter_has_power ?                        (R3)
      └── adapter_warm ? → ASK user: "Is the adapter warm?"  yes ✓
⇒ proved: dc_jack_or_mainboard_fault  → R7: send to service centre
```
Only R1, R2, R3 (and R7) are examined; R4–R6 about the battery and network are never touched, and the user is asked only the questions that matter — with a WHY answer available: "I ask about the LED because R1 needs it to suspect the adapter".

### 4. Comparison
| Criterion | Forward chaining | Backward chaining |
|---|---|---|
| Starts from | Symptoms (facts) | A fault hypothesis (goal) |
| Strategy | Fire all applicable rules | Prove sub-goals recursively (depth-first) |
| Questions to user | Needs all facts up front | Asks only for facts it needs |
| Efficiency | May derive irrelevant facts | Focused on one hypothesis at a time |
| Best for | Monitoring, many possible outcomes | Diagnosis with a few likely faults |
| Explanation | HOW: list of fired rules | WHY: the goal that needs the asked fact |
| Examples | CLIPS/Drools production systems, XCON | MYCIN, Prolog, help-desk diagnosis |

**Design choice:** a help desk usually uses **backward chaining** for diagnosis (focused questions) and forward chaining for alerts (e.g. a battery-health monitor that reacts to sensor data).
""",
    3: CBR_CYCLE + "\n\n" + PP["c5-cbr"] + """

### Worked retrieval (nearest neighbour)
New ticket: {OS = Windows, symptom = shutdown, under_load = yes, age = 4 years}. Similarity = weighted fraction of matching features (weights: symptom 0.4, under_load 0.3, OS 0.2, age band 0.1).
| Stored case | Matches | Similarity |
|---|---|---|
| C12 "shutdown when gaming → clean fan" (Windows, yes, 3–5 y) | all four | 1.0 |
| C07 "random shutdown → faulty RAM" (Windows, no, 3–5 y) | symptom, OS, age | 0.7 |
| C31 "no boot → adapter" (Linux, no, 0–2 y) | none | 0.0 |
C12 is retrieved and reused; after the technician confirms the fix, the ticket is retained as a new case.
""",
    4: """### 1. Facts (symptoms) in working memory
`response_time_high`, `cpu_usage > 90%`, `db_query_time > 2 s`, `cache_hit_rate < 50%`, `packet_loss > 2%`, `recent_deploy` — set by monitoring (Prometheus/APM) for the current incident.

### 2. Rule base (with salience = priority)
| Rule | Salience | IF | THEN |
|---|---|---|---|
| R1 | 10 | response_time_high ∧ db_query_time > 2 s | suspect(database) |
| R2 | 10 | response_time_high ∧ cpu_usage > 90% | suspect(app_server_cpu) |
| R3 | 20 | suspect(database) ∧ missing_index_detected | diagnose(missing_index) |
| R4 | 15 | suspect(database) ∧ cache_hit_rate < 50% | diagnose(cache_misses_overloading_db) |
| R5 | 10 | response_time_high ∧ packet_loss > 2% | diagnose(network_problem) |
| R6 | 25 | response_time_high ∧ recent_deploy ∧ error_rate_up | diagnose(bad_release) → advise rollback |
| R7 | 5 | suspect(app_server_cpu) ∧ ¬suspect(database) | diagnose(scale_out_app_servers) |
| R8 | 30 | diagnose(X) | create_ticket(X), notify(on-call) |

### 3. Inference (forward chaining) for one incident
Facts: response_time_high, cpu_usage = 95%, db_query_time = 3.1 s, cache_hit_rate = 35%.
| Cycle | Conflict set (matching rules) | Resolution | Fired | New fact |
|---|---|---|---|---|
| 1 | R1, R2 | equal salience → recency/order | R1 | suspect(database) |
| 2 | R2, R4 | R4 has higher salience (15) | R4 | diagnose(cache_misses_overloading_db) |
| 3 | R2, R8 | R8 (30) | R8 | ticket + notify |
| 4 | R2 | only rule | R2 | suspect(app_server_cpu) |
| 5 | R7? no (database is suspected) | — | — | stop |

### 4. Conflict resolution strategies
- **Salience / priority:** expert-assigned importance (rollback checks before tuning advice).
- **Specificity:** prefer the rule with more conditions (R4 is more specific than R1).
- **Recency:** prefer rules matching the newest facts (keeps reasoning focused on the current line of thought).
- **Refractoriness:** a rule fires only once for the same facts (prevents loops).

### 5. Explanation facility
- **WHY** (during backward chaining, when the system asks "What is the cache hit rate?"): *"Because I am trying to establish diagnose(cache_misses_overloading_db) using R4, and suspect(database) is already true."*
- **HOW** (after the conclusion): *"diagnose(cache_misses_overloading_db) was concluded by R4 from suspect(database) and cache_hit_rate = 35% < 50%; suspect(database) was concluded by R1 from response_time_high and db_query_time = 3.1 s > 2 s."*

### 6. Implementation sketch (Python-style rules)
```
rules = [
  Rule("R1", 10, lambda f: f["response_time_high"] and f["db_query_time"] > 2, add="suspect_database"),
  Rule("R4", 15, lambda f: f.get("suspect_database") and f["cache_hit_rate"] < 0.5,
       add="diagnose_cache_misses"),
  ...]
while (conflict_set := [r for r in rules if r.matches(wm) and not r.fired]):
    rule = max(conflict_set, key=lambda r: (r.salience, r.specificity))
    rule.fire(wm); trace.append(rule.name)        # trace answers HOW
```
""",
    5: CF_FLOW + """

### 1. Certainty factors
MYCIN attached a **certainty factor** CF ∈ [−1, +1] to facts and rules: +1 = definitely true, −1 = definitely false, 0 = unknown. CF = MB − MD (measure of belief minus measure of disbelief). It is a practical, non-probabilistic way to reason with uncertain expert rules.

### 2. Formulas
| Situation | Formula |
|---|---|
| Conjunction (AND) of evidence | CF(A ∧ B) = min(CF(A), CF(B)) |
| Disjunction (OR) of evidence | CF(A ∨ B) = max(CF(A), CF(B)) |
| Rule propagation IF E THEN H (CF_rule) | CF(H) = CF_rule × max(0, CF(E)) — a rule fires only on positive evidence |
| Combine two positive CFs for H | CF = CF₁ + CF₂ (1 − CF₁) |
| Combine two negative CFs | CF = CF₁ + CF₂ (1 + CF₁) |
| Combine mixed signs | CF = (CF₁ + CF₂) / (1 − min(¦CF₁¦, ¦CF₂¦)) |

### 3. Numerical example
Rules:
- R1: IF fever AND stiff_neck THEN meningitis (CF 0.7)
- R2: IF headache THEN meningitis (CF 0.5)
- R3: IF vaccinated THEN meningitis (CF −0.4)

Evidence: CF(fever) = 0.8, CF(stiff_neck) = 0.6, CF(headache) = 0.9, CF(vaccinated) = 1.0.

1. R1 premise: CF(fever ∧ stiff_neck) = min(0.8, 0.6) = **0.6** → CF₁ = 0.7 × 0.6 = **0.42**
2. R2: CF₂ = 0.5 × 0.9 = **0.45**
3. Combine R1 and R2 (both positive): 0.42 + 0.45 × (1 − 0.42) = 0.42 + 0.261 = **0.681**
4. R3: CF₃ = −0.4 × 1.0 = **−0.4**
5. Combine 0.681 with −0.4 (mixed): (0.681 − 0.4) / (1 − min(0.681, 0.4)) = 0.281 / 0.6 = **0.468**

**Conclusion:** meningitis with CF ≈ 0.47 — "suggestive evidence". MYCIN typically reported hypotheses with CF > 0.2.

### 4. Properties and limitations
- Combination is **commutative** and stays within [−1, 1]; more agreeing evidence raises the CF but never past 1.
- Easy for experts to give ("I'm about 70% sure").
- Not grounded in probability theory: CFs assume independent evidence and can give inconsistent results when rules overlap; modern systems use Bayesian networks instead.
""",
    6: """### 1. Declarative vs procedural knowledge
| Basis | Declarative knowledge ("knowing that") | Procedural knowledge ("knowing how") |
|---|---|---|
| Content | Facts, concepts, relationships | Steps, methods, skills, strategies |
| Form | Facts, rules, semantic nets, frames, ontologies | Algorithms, scripts, procedures, production rules with control |
| Example (medicine) | "Penicillin treats streptococcal infection" | "How to examine a patient: check temperature, then …" |
| Example (software) | "Port 443 is used by HTTPS" | "How to roll back a deployment step by step" |
| Expressibility | Easy to state and verify | Often tacit, hard to verbalise |
| Modification | Add or change a fact independently | Change the whole procedure |
| Use | Any procedure can reason over it | Efficient, but only for its task |

Expert systems store mostly **declarative** rules and leave the procedure (control) to the inference engine — which makes the knowledge easier to inspect and change.

### 2. Four knowledge-elicitation techniques
| Technique | How it works | Most effective when | Weakness |
|---|---|---|---|
| **Interviews** (unstructured → structured) | The knowledge engineer asks open questions, then focused questions ("What do you check first? Why?") | Early stages: scoping, main concepts and vocabulary | Experts cannot always verbalise tacit knowledge; slow |
| **Protocol analysis (think-aloud)** | The expert solves a real case while saying everything they think; the transcript is coded into rules | Capturing **procedural** knowledge and real problem-solving order | Talking may change behaviour; analysis is time-consuming |
| **Repertory grid / card sorting** | The expert compares and groups items (e.g. fault types) by attributes they choose | Uncovering how the expert **distinguishes** concepts and which attributes matter | Gives classifications, not procedures |
| **Case analysis / critical incidents** | Walk through past solved and unusual cases | Finding exceptions and rare but critical knowledge | Biased towards memorable cases |

Other techniques: observation on the job, questionnaires, **decision-table extraction** from documents, and machine learning (induce rules from logged cases).

### 3. Choosing a technique
Start with **interviews** to map the domain, use **protocol analysis** for the step-by-step expertise, **repertory grids** to separate similar categories, and **case analysis** to test the rule base on real and tricky situations. Combining techniques reduces the "knowledge acquisition bottleneck".
""",
    7: ANOMALIES + """

### 1. Definitions
- **Verification** — "are we building the system right?": the knowledge base is internally correct (consistent, complete, no structural errors).
- **Validation** — "are we building the right system?": its advice matches what real experts would conclude on real cases.
- **Maintenance** — keeping thousands of rules correct as the domain, policies and products change.

### 2. Rule anomalies with examples
| Anomaly | Example | Why it is a problem |
|---|---|---|
| **Redundancy** | R1: IF fever THEN flu; R2: IF fever THEN flu (duplicate) | Wasted effort; double counting with certainty factors |
| **Subsumption** | R1: IF fever ∧ cough THEN flu; R2: IF fever THEN flu | R1 is never needed (R2 fires whenever R1 does); hidden inconsistency if their CFs differ |
| **Contradiction (conflict)** | R1: IF A THEN B; R2: IF A THEN ¬B | Same evidence, opposite conclusions |
| **Circularity (cycle)** | R3: IF B THEN C; R4: IF C THEN B | Backward chaining loops forever |
| **Unreachable / dead-end rule** | IF X THEN Y, but X is never asked or derived | Dead knowledge; signals a gap |
| **Missing rule (incompleteness)** | No rule covers "printer offline + network ok" | System gives no answer |
| **Unnecessary condition** | IF A ∧ B THEN C and IF A ∧ ¬B THEN C | B is irrelevant: simplify to IF A THEN C |

### 3. Challenges at scale (thousands of rules)
- Interactions between rules are hard to foresee; adding one rule can break distant conclusions.
- Several experts disagree, producing conflicts.
- Knowledge changes (new products, regulations), so rules become outdated.
- Original authors leave; rule rationale is lost.

### 4. Remedies
1. **Automated checkers** build the rule-dependency graph (as in the figure) to detect cycles, contradictions, redundancy and unreachable rules.
2. **Regression test suites** of solved cases run after every change (like unit tests).
3. **Modular rule bases** (rule groups per sub-domain) with documented owners and rationale.
4. **Version control** and review of rule changes; metadata (author, date, source).
5. Periodic **validation** against new cases and expert review; monitor live accuracy.
""",
    8: HYBRID + """

### 1. Comparison
| Criterion | Rule-based expert system | LLM-powered RAG / agentic system |
|---|---|---|
| Knowledge | Explicit IF–THEN rules written by experts | Patterns learned from huge text + documents retrieved at query time |
| Determinism | Same input → same output | Stochastic; may vary between runs |
| Auditability / explanation | Exact rule trace (WHY / HOW) | Plausible explanation, not guaranteed to reflect the computation |
| Natural language | Rigid menus / forms | Excellent understanding and generation |
| Coverage | Only what rules cover; brittle outside | Broad; handles unforeseen phrasing and topics |
| Hallucination risk | None (cannot invent rules) | Can invent facts, citations, APIs |
| Maintenance | Manual rule editing; knowledge-acquisition bottleneck | Update the document store; little hand-coding |
| Arithmetic and constraints | Exact | Error-prone without tools |
| Cost | Cheap to run | GPU/API cost per query |

### 2. Hybrid architecture (combining strengths)
1. **LLM front-end** understands the user's free-text request and extracts structured facts (JSON).
2. **Retriever (RAG)** supplies relevant policies or manuals as context.
3. **Rule engine** makes the decision deterministically and records the rule trace (compliance, eligibility, safety limits).
4. **Validator** checks the LLM output against a schema and business constraints; anything uncertain goes to a human.
5. **LLM back-end** explains the decision in plain language, citing the rules and documents used.

### 3. Example — loan pre-check chatbot
User: "I earn 80k a month, have a 2-year job and want a 15 lakh bike loan." The LLM extracts {income: 80000, tenure: 2, amount: 1500000}; the rule engine applies "EMI ≤ 40% of income" and "tenure ≥ 1 year" → eligible up to 12 lakh; the LLM explains the result and which rule limited the amount. No hallucinated policy, full audit trail, natural conversation.

### 4. Conclusion
Rules provide **correctness, consistency and accountability**; LLMs provide **language understanding and flexibility**. The hybrid uses each for what it does best — the pattern behind modern "neuro-symbolic" and tool-using AI agents.
""",
    9: LIFECYCLE + """

**Case study:** an expert system that advises NCIT students which courses they may register for next semester.

### 1. Problem identification
- **Problem:** advisers spend hours checking prerequisites, credit limits and backlogs; mistakes delay graduation.
- **Scope:** BE Software Engineering curriculum; prerequisite and co-requisite checks, credit load limits, backlog rules, elective choices. Out of scope: timetable clashes, fee issues.
- **Experts and sources:** academic coordinator, senior advisers, Pokhara University curriculum and regulations.
- **Success criteria:** ≥ 95% agreement with advisers on historical cases; answer in < 2 s.

### 2. Conceptualisation
Key concepts and relations: Student, Course, Semester, Credits, Grade, Prerequisite(course, course), Backlog, MaxCredits, Elective group. Typical reasoning: "a course is eligible if every prerequisite is passed and the semester load stays within limits; backlogs must be registered first".

### 3. Formalisation
Representation as rules (with a small frame for each course):
```
R1: eligible(S, C) :- offered(C, Sem), forall(prereq(C, P), passed(S, P)), \\+ passed(S, C).
R2: must_register(S, C) :- failed(S, C), offered(C, _).            % backlog first
R3: overload(S) :- planned_credits(S, X), max_credits(S, M), X > M.
R4: max_credits(S, 24) :- cgpa(S, G), G >= 3.0.
R5: max_credits(S, 20) :- cgpa(S, G), G < 3.0.
```
Data: course frames {code, credits, prerequisites, semester}; student transcript facts.

### 4. Implementation
- Tool: Prolog (or a Python rule engine such as `experta`/Drools) behind a web form that loads the transcript.
- Explanation facility: for each rejected course show the failed condition ("CMP 342 needs MTH 112, not yet passed").

### 5. Testing and validation
- Verification: check for cycles in prerequisites, unreachable courses, conflicting credit rules.
- Validation: run on 200 anonymised past registrations; compare with advisers' decisions; every disagreement is reviewed — either a rule is fixed or the adviser's error is noted.
- Edge cases: repeated failures, transfer students, credit exemptions.

### 6. Deployment and maintenance
- Pilot with one batch; advisers approve the suggestions before registration (human in the loop).
- Maintenance when the curriculum changes: update course frames and rules, rerun the regression suite of past cases.
- Measure: time saved per adviser, registration errors avoided, student satisfaction.

The life cycle is **iterative**: testing usually reveals missing concepts (e.g. "co-requisite") and sends the team back to conceptualisation and formalisation.
""",
}
