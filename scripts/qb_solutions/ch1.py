"""Chapter 1 · Introduction to AI — full solutions to the long questions."""

from figures import diagram, plot

FOUR_APPROACHES = diagram(
    {
        "th": (250, 70, "Thinking humanly\nCognitive modelling\n(GPS, ACT-R, cognitive science)", {"kind": "mem", "w": 250, "h": 78}),
        "tr": (530, 70, "Thinking rationally\nLaws of thought\n(logic, Prolog, theorem provers)", {"kind": "goal", "w": 250, "h": 78}),
        "ah": (250, 175, "Acting humanly\nTuring test approach\n(chatbots, NLP, speech, vision)", {"kind": "env", "w": 250, "h": 78}),
        "ar": (530, 175, "Acting rationally\nRational agent approach\n(self-driving, recommenders)", {"kind": "agent", "w": 250, "h": 78}),
        "c1": (250, 18, "Human-like (fidelity to people)", {"shape": "text", "size": 12, "color": "#5e6f80"}),
        "c2": (530, 18, "Rational (ideal performance)", {"shape": "text", "size": 12, "color": "#5e6f80"}),
        "r1": (62, 70, "THOUGHT /\nreasoning", {"shape": "text", "size": 12, "color": "#5e6f80"}),
        "r2": (62, 175, "BEHAVIOUR /\nacting", {"shape": "text", "size": 12, "color": "#5e6f80"}),
    },
    [], 680, 220,
    "The four approaches to AI (Russell & Norvig): rows = thought vs behaviour, columns = human vs rational. "
    "Modern AI is mostly in the bottom-right cell.",
)

TURING = diagram(
    {
        "i": (110, 110, "Interrogator\n(human judge)", {"kind": "goal", "w": 130}),
        "wall": (300, 110, "text-only\nchannel", {"shape": "text", "size": 11, "color": "#5e6f80"}),
        "h": (500, 55, "Human\nrespondent", {"kind": "env", "w": 130}),
        "m": (500, 165, "Machine\nrespondent", {"kind": "agent", "w": 130}),
    },
    [("i", "h", "questions / answers", {"both": True, "bend": -12}), ("i", "m", "questions / answers", {"both": True, "bend": 12})],
    620, 220,
    "The imitation game: if the judge cannot reliably tell machine from human (Turing suggested ~30% after 5 minutes), "
    "the machine passes.",
)

TIMELINE = plot(
    680, 300, x=(1940, 2026), y=(0, 10), xlabel="Year", ylabel="Funding & expectations (qualitative)",
    series=[("", [(1943, 2), (1956, 6), (1966, 7.5), (1974, 3), (1980, 5), (1987, 7.5), (1993, 2.6), (2000, 4),
                  (2006, 5), (2012, 7), (2017, 8), (2022, 9.5), (2025, 9.8)])],
    points=[(1950, 4.6, "Turing test 1950"), (1956, 6, "Dartmouth 1956"), (1974, 3, "1st winter", {"color": "#b8323e"}),
            (1987, 7.5, "Expert systems", {"color": "#c0612b"}), (1993, 2.6, "2nd winter", {"color": "#b8323e"}),
            (2012, 7, "AlexNet 2012", {"color": "#3a5fb0", "dx": -20}), (2017, 8, "Transformer", {"color": "#3a5fb0", "dx": -18}),
            (2022, 9.5, "ChatGPT", {"color": "#9a3d8f", "dx": -10})],
    xticks=[1950, 1960, 1970, 1980, 1990, 2000, 2010, 2020], yticks=[],
    caption="Booms and winters of AI: each boom over-promised, funding collapsed, and a new technique (knowledge, "
            "statistics, deep learning, foundation models) started the next rise.",
)

VENDOR = diagram(
    {
        "claim": (90, 60, "Claim:\n'99% smart'", {"kind": "out", "w": 120}),
        "metric": (250, 60, "Define task\n& metric", {"kind": "mem"}),
        "bench": (410, 60, "Benchmark on\nOUR code", {"kind": "mem"}),
        "pilot": (570, 60, "Pilot with\nhuman review", {"kind": "agent"}),
        "risk": (330, 170, "Risk review: security, licences,\nprivacy, hallucinated APIs", {"kind": "env", "w": 300}),
        "policy": (570, 170, "Responsible-use\npolicy", {"kind": "goal"}),
    },
    [("claim", "metric"), ("metric", "bench"), ("bench", "pilot"), ("bench", "risk"), ("risk", "policy"), ("pilot", "policy")],
    660, 220, "Evaluate the vendor claim with evidence, not adjectives.",
)

NEPAL = diagram(
    {
        "top": (330, 40, "National AI framework for Nepal", {"kind": "dark", "w": 300, "bold": True}),
        "edu": (120, 140, "Education & skills\nAI literacy in schools,\nreskilling, Nepali NLP", {"kind": "agent", "w": 190, "h": 84}),
        "data": (330, 140, "Data protection\nconsent, localisation,\nbreach reporting", {"kind": "mem", "w": 190, "h": 84}),
        "gov": (540, 140, "Safe public use\nrisk tiers, audits,\nhuman appeal", {"kind": "goal", "w": 190, "h": 84}),
        "base": (330, 240, "Foundation: compute, connectivity, open datasets, local research", {"kind": "env", "w": 560}),
    },
    [("top", "edu"), ("top", "data"), ("top", "gov"), ("edu", "base", "", {"none": True, "dashed": True}),
     ("data", "base", "", {"none": True, "dashed": True}), ("gov", "base", "", {"none": True, "dashed": True})],
    660, 280, "Three pillars on a shared foundation.",
)

LONG = {
    0: f"""### 1. What is AI?
**Artificial Intelligence** is the study and engineering of agents that perceive their environment and act to achieve goals — systems that perform tasks that would need intelligence if a human did them (learning, reasoning, perception, language). Russell & Norvig organise definitions into four approaches: thinking humanly, thinking rationally, acting humanly and acting rationally. Modern AI mostly follows the **rational agent** view: *do the right thing given what you know*.

### 2. Does a modern AI system (coding assistant / LLM such as DeepSeek) truly possess intelligence?
| Evidence that it is intelligent | Evidence against "true" intelligence |
|---|---|
| Understands and produces natural language, explains code, translates | Predicts the next token from patterns; no grounded model of the physical world |
| Solves new programming tasks, reasons step by step, uses tools | Hallucinates APIs, citations and facts with full confidence |
| Generalises across domains (code, maths, writing) | Knowledge frozen at training time; cannot verify by itself |
| Learns in context from examples in the prompt | No goals, intentions or consciousness of its own; no lifelong learning |

**Judgement.** By the *acting humanly / acting rationally* definitions, an LLM shows a narrow but broad-looking form of intelligence: it passes many behavioural tests. By the *thinking* definitions it does not: there is no evidence of understanding, self-awareness or common-sense grounding (Searle's Chinese Room argument). So it is **weak (narrow) AI with impressive general capabilities**, not strong AI. Engineers should treat it as a powerful assistant whose output must be checked.

### 3. Ethical implications
**Employment.**
- Automates routine tasks (boilerplate code, first-line support, documentation) → fewer entry-level tasks.
- Creates new roles (AI integration, evaluation, prompt/agent engineering, data work) and raises productivity.
- Response: reskilling, using AI to augment rather than replace, fair transition policies.

**Privacy.**
- Prompts may contain personal data, source code or secrets that are stored or used for training.
- Models can memorise and leak personal information (PII) from training data.
- Response: data minimisation, consent, on-premise/enterprise deployments, no secrets in prompts, compliance with data-protection law.

**Security.**
- Misuse: convincing phishing, malware help, deepfakes, automated vulnerability discovery.
- Insecure generated code (SQL injection, outdated libraries), prompt-injection attacks on AI agents.
- Response: code review and security scanning of AI output, access control for tool-using agents, red-teaming, watermarking/detection of synthetic media.

**Conclusion.** Modern AI is useful but not intelligent in the human sense; its benefits are real only when deployed with human oversight, privacy protection and security controls.
""",
    1: f"""Russell & Norvig classify definitions of AI along two dimensions: **thought vs behaviour** and **human-like vs rational** performance. This gives four approaches.

{FOUR_APPROACHES}

### 1. Thinking humanly — the cognitive modelling approach
- Goal: build programs whose internal *thinking process* matches human thinking.
- Method: psychology experiments, brain imaging and introspection, then a computational model (cognitive science).
- Milestones: Newell & Simon's **General Problem Solver** (1957) compared its reasoning traces with humans; cognitive architectures **SOAR** and **ACT-R**.
- Example: intelligent tutoring systems that model how a student solves algebra in order to spot misconceptions.

### 2. Thinking rationally — the laws of thought approach
- Goal: reason *correctly* using formal logic (Aristotle's syllogisms: "Socrates is a man; all men are mortal → Socrates is mortal").
- Milestones: Boole's algebra (1847), Frege's predicate logic, logic programming and **Prolog** (1972), automated theorem provers.
- Problems: hard to state informal, uncertain knowledge in logic; reasoning can be computationally intractable.
- Example: hardware/software **formal verification** tools that prove a chip design or protocol correct.

### 3. Acting humanly — the Turing test approach
- Goal: behave so that people cannot tell the machine from a human (Turing, 1950).
- Needs natural language processing, knowledge representation, automated reasoning, machine learning (+ computer vision and robotics for the *total* Turing test).
- Milestones: ELIZA (1966), Loebner prize chatbots, modern LLM chat assistants.
- Example: a customer-service chatbot that answers in natural Nepali or English.

### 4. Acting rationally — the rational agent approach
- Goal: an agent that **acts to achieve the best expected outcome** given its percepts and knowledge.
- More general than "laws of thought" (correct inference is only one way to act well — a reflex like pulling a hand from fire is also rational) and more measurable than human imitation.
- Milestones: decision theory, reinforcement learning, Deep Blue (1997), AlphaGo (2016), autonomous vehicles.
- Example: a navigation app that chooses the route with the lowest expected travel time.

### Comparison
| | Human-like | Rational |
|---|---|---|
| **Thinking** | Cognitive science; validated against people | Logic; validated by correctness of proofs |
| **Acting** | Turing test; validated by indistinguishability | Rational agents; validated by a performance measure |

**Conclusion.** This course (and most modern AI) takes the **acting rationally** view, because rationality is mathematically defined and can be engineered and tested.
""",
    2: f"""### 1. Definition
**Intelligence** is the ability to **learn from experience, adapt to new situations, understand and reason about the world, and use knowledge to solve problems and achieve goals**. For machines we judge intelligence by behaviour: does the system choose good actions in situations it was not explicitly programmed for?

### 2. Major types of intelligence (Gardner's multiple intelligences, with AI counterparts)
| Type | Human ability | AI counterpart |
|---|---|---|
| Linguistic | Read, write, speak, understand meaning | NLP, machine translation, LLMs |
| Logical–mathematical | Reason, calculate, prove | Theorem provers, search, symbolic maths |
| Spatial | Visualise, navigate, recognise shapes | Computer vision, path planning, SLAM |
| Bodily–kinesthetic | Coordinate movement | Robotics, motor control |
| Musical | Recognise and compose rhythm and pitch | Music generation, audio models |
| Interpersonal | Understand others' intentions | Dialogue systems, recommender systems, multi-agent AI |
| Intrapersonal | Understand oneself | Self-monitoring, uncertainty estimation (very limited in AI) |
| Naturalist | Classify things in nature | Classification models (species, crop disease) |

### 3. Fundamental components needed to build intelligent machines
1. **Perception** — acquire and interpret data through sensors (camera, microphone, text input).
2. **Knowledge representation** — store facts, rules and relationships (logic, semantic nets, frames, embeddings).
3. **Reasoning / inference** — draw new conclusions from known facts (deduction, probabilistic reasoning).
4. **Learning** — improve with experience (supervised, unsupervised, reinforcement learning).
5. **Problem solving and planning** — search for action sequences that reach a goal.
6. **Language understanding** — communicate with humans in natural language.
7. **Action / actuation** — act on the environment (motors, messages, API calls).

These form the perceive → think → act cycle of an intelligent agent: perception feeds the knowledge base, reasoning and learning choose an action, actuators carry it out, and the result is perceived again.

**Conclusion.** Human intelligence is multi-dimensional; AI systems today are strong in some dimensions (linguistic, logical, spatial recognition) and weak in others (common sense, self-awareness), so "intelligent machine" usually means *intelligent in a specific domain*.
""",
    3: f"""### 1. The Turing Test (Alan Turing, 1950 — "Computing Machinery and Intelligence")
Turing replaced the vague question "Can machines think?" with an operational test, the **imitation game**.

{TURING}

- A human **interrogator** chats through a text-only channel with two hidden respondents: a human and a machine.
- The interrogator asks anything for a fixed time and must decide which is the machine.
- If the interrogator cannot reliably tell them apart, the machine is said to exhibit intelligent behaviour.

**Capabilities needed to pass the (standard) Turing test:**
1. Natural language processing — to communicate.
2. Knowledge representation — to store what it knows or hears.
3. Automated reasoning — to answer questions and draw conclusions.
4. Machine learning — to adapt to new circumstances and detect patterns.

**Total Turing Test** adds a video signal and physical objects, so the machine also needs:
5. Computer vision (and speech) — to perceive objects.
6. Robotics — to manipulate objects and move.

### 2. Can we infer that a machine that passes is intelligent?
**Arguments for (behavioural view).**
- We judge other people's intelligence only from their behaviour; applying a stricter rule to machines is inconsistent.
- The test is objective, repeatable and avoids arguing about the definition of "thinking".
- Passing requires broad abilities — language, knowledge, reasoning, learning.

**Arguments against.**
- **Searle's Chinese Room:** a person following rules to manipulate Chinese symbols can produce correct answers without understanding Chinese — symbol manipulation (syntax) is not understanding (semantics).
- The test rewards **deception and imitation** (ELIZA fooled users with simple pattern matching; chatbots use typos and evasions).
- It is **anthropocentric**: it tests human-likeness, not intelligence — a very intelligent system that answers too fast or too well would fail; it ignores non-verbal intelligence.
- Modern LLMs often pass short conversations yet still hallucinate and lack grounded understanding.

### 3. Conclusion
Passing the Turing test shows that a machine can **behave** intelligently in conversation — sufficient evidence for *weak AI* — but it does **not prove** understanding, consciousness or general intelligence (*strong AI*). That is why AI research mostly evaluates systems with task-specific performance measures (the rational agent approach) instead of the Turing test.
""",
    4: f"""{TIMELINE}

### 1. Foundations (1943–1955)
- **1943** McCulloch & Pitts: model of artificial neurons; **1949** Hebb's learning rule.
- **1950** Turing's paper and the Turing test; **1951** first neural network computer (SNARC).

### 2. Birth and early enthusiasm (1956–1974)
- **1956 Dartmouth workshop** (McCarthy, Minsky, Shannon, Rochester): the term *Artificial Intelligence* is coined.
- Logic Theorist, General Problem Solver, Lisp (1958), Perceptron (Rosenblatt, 1958), ELIZA (1966), Shakey robot.
- Over-optimistic predictions ("machines will do any work a man can do within 20 years").

### 3. First AI winter (1974–1980)
- Programs worked only on toy problems; **combinatorial explosion** on real ones; limited computing power.
- Minsky & Papert (1969) showed single-layer perceptrons cannot learn XOR; the Lighthill report (UK, 1973) and DARPA cuts ended funding.

### 4. Expert systems boom (1980–1987)
- Knowledge-based systems with IF–THEN rules: **MYCIN** (medicine), **DENDRAL** (chemistry), **XCON/R1** (saved DEC about $40M a year).
- Japan's Fifth Generation project; backpropagation rediscovered (1986).

### 5. Second AI winter (1987–1993)
- Expert systems were brittle, costly to maintain, could not learn; Lisp-machine market collapsed.

### 6. Statistical / machine learning era (1993–2011)
- Probabilistic reasoning (Bayesian networks, Pearl 1988), SVMs, decision trees, hidden Markov models for speech.
- **1997 Deep Blue** beats Kasparov; large datasets from the web; 2011 IBM Watson wins Jeopardy!

### 7. Deep learning (2012–2019)
- **2012 AlexNet** wins ImageNet with GPUs + big data + CNNs; speech and vision error rates fall sharply.
- **2016 AlphaGo** beats Lee Sedol; **2017 Transformer** ("Attention Is All You Need").

### 8. Foundation models and generative AI (2018–today)
- BERT, GPT-3 (2020), **ChatGPT (2022)**, GPT-4, Gemini, Claude, LLaMA, DeepSeek: models pretrained on huge data and adapted to many tasks.
- Multimodal and agentic systems (tools, code execution); focus on alignment, safety and regulation (EU AI Act).

### Pattern
Each boom was driven by a new idea (search → knowledge → statistics → deep learning → foundation models) and each winter by **over-promising** compared with what the computing power and data of the time could deliver.
""",
    5: f"""{VENDOR}

### 1. Problem with the claim
"99% smart" is not measurable: 99% of *what*, on *which* tasks, compared with *whom*? "Replaces all junior developers" ignores that junior developers also learn, communicate, review and take responsibility. An engineer must turn the claim into testable statements.

### 2. Evidence needed
| Question | Evidence to request or collect |
|---|---|
| Which tasks? | List of tasks (bug fixes, unit tests, CRUD features, documentation) |
| How good? | Pass rate on **our** repository: tests pass, review accepted, time saved — not a vendor demo |
| Compared with what? | Baseline: same tasks by junior developers, with and without the tool |
| How reliable? | Results on edge cases, legacy code, unfamiliar frameworks; variance across runs |
| What does it cost? | Licence, compute, review time, rework caused by wrong code |
| Independent? | Public benchmarks (e.g. SWE-bench style), references, third-party audits |

### 3. Risks
- **Correctness:** hallucinated APIs, subtle logic errors, code that passes tests but not requirements.
- **Security:** injection flaws, hard-coded secrets, vulnerable dependencies.
- **Legal:** licence contamination (copied GPL code), ownership of generated code.
- **Privacy/confidentiality:** proprietary code sent to an external service.
- **People:** loss of the junior-to-senior pipeline; over-reliance and skill loss; unclear accountability.
- **Vendor lock-in** and changing model behaviour after updates.

### 4. Responsible-use policy (summary)
1. AI is an **assistant**: a named human is accountable for every merged change.
2. All AI-generated code goes through code review, tests, static analysis and security scanning.
3. No secrets, personal data or confidential code in prompts unless the deployment is approved (enterprise or on-premise).
4. Record which changes were AI-assisted; check licences of suggested snippets.
5. Pilot first on low-risk tasks; measure; expand only with evidence; review the policy every 6 months.
6. Invest in training juniors to use AI well rather than replacing them.

**Conclusion.** Accept the tool for measured, supervised productivity gains; reject the claim that it replaces developers until evidence on our own tasks shows otherwise.
""",
    6: """### 1. The two traditions
- **Symbolic AI (GOFAI — "Good Old-Fashioned AI")** represents knowledge explicitly as symbols, logic and rules that humans can read, and reasons by manipulating them (search, inference). Examples: expert systems, Prolog, planners.
- **Connectionist / statistical AI** learns patterns from data: knowledge is stored implicitly as numeric parameters (weights, probabilities). Examples: neural networks, Bayesian models, deep learning.

### 2. Comparison
| Criterion | Symbolic AI (GOFAI) | Connectionist / Statistical AI |
|---|---|---|
| Representation | Explicit symbols, rules, logic (`IF fever AND rash THEN measles`) | Distributed numeric weights, vectors, probabilities |
| Knowledge source | Hand-coded by experts / knowledge engineers | Learned automatically from examples |
| Data needs | Little data, much expert effort | Large labelled or unlabelled datasets, much compute |
| Explainability | High — the chain of rules is the explanation | Low — "black box"; needs XAI tools (SHAP, saliency) |
| Robustness to noise | Brittle: a missing or noisy fact breaks the inference | Robust: degrades gracefully, generalises from noisy data |
| Handling uncertainty | Needs extensions (certainty factors, fuzzy logic) | Natural (probabilities, soft outputs) |
| Learning / adapting | Manual rule updates | Retrain or fine-tune |
| Reasoning | Strong at exact, multi-step logical reasoning | Strong at perception and pattern recognition; weaker at guaranteed logic |
| Ideal use cases | Tax/legal rules, configuration, verification, planning, safety-critical decisions needing audit | Vision, speech, language, recommendation, fraud detection |

### 3. Why modern systems combine them (neuro-symbolic / hybrid AI)
- A neural model perceives and interprets messy input (image, natural-language request).
- A symbolic layer applies hard rules, constraints and checks (business rules, units, safety limits) and explains the decision.
- Examples: AlphaGo (neural evaluation + tree search), LLM agents that call a calculator or a rules engine, RAG systems that ground answers in a knowledge base.

**Conclusion.** Symbolic AI gives precision and explainability; connectionist AI gives learning and robustness. Each covers the other's weakness, so the best engineering choice is often a hybrid.
""",
    7: """For each domain: the task, the AI method, a tangible benefit, a risk, and the safeguard that should accompany it.

| Domain | Task & AI method | Tangible benefit | Risk | Safeguard |
|---|---|---|---|---|
| **Healthcare** | CNNs read X-rays, retinal scans; triage chatbots | Faster screening where radiologists are scarce (e.g. rural Nepal teleradiology) | Misdiagnosis on populations not in training data; privacy of medical records | Clinician confirms every result; local validation; encrypted records |
| **Software engineering** | LLM code assistants, automated test generation, log anomaly detection | 20–50% faster routine coding and test writing | Insecure or wrong code, licence issues, secrets leaked in prompts | Mandatory code review, security scanning, approved tools only |
| **Finance** | Fraud detection (anomaly detection), credit scoring (gradient boosting) | Blocks fraudulent transactions in milliseconds; credit for people without history | Biased credit decisions; unexplained rejections | Fairness testing, explanations to applicants, human appeal |
| **Agriculture** | Crop-disease detection from phone photos (CNN), yield and weather prediction | Farmers detect disease early, reduce pesticide use and loss | Wrong advice in local conditions; small farmers excluded by cost or literacy | Field validation, Nepali-language voice interfaces, extension officers in the loop |
| **Education** | Intelligent tutoring, automatic feedback, LLM study assistants | Personalised practice and instant feedback at scale | Cheating, over-reliance, wrong explanations, student data misuse | Clear academic-integrity policy, AI-aware assessment (vivas, in-class work), data protection |

### Discussion
1. **Healthcare** — AI is a second reader, not the doctor: benefit is speed and coverage; risk is harm from errors, so accountability stays with clinicians.
2. **Software engineering** — productivity gains are real for routine tasks, but correctness and security still depend on human review.
3. **Finance** — high volume and speed make AI essential, but decisions affect people's lives, so fairness and explainability are legal requirements.
4. **Agriculture** — the largest social impact in Nepal, provided tools work offline, in Nepali, on cheap phones.
5. **Education** — AI can act as a tutor for every student, but assessment must change so learning, not AI output, is graded.

**Conclusion.** In every domain the pattern is the same: AI brings speed, scale and personalisation; the risks come from errors, bias and misuse; the safeguard is human oversight with clear accountability.
""",
    8: """AI is built on ideas from several older disciplines. Each contributed concrete tools that are still used.

### 1. Philosophy — logic, reasoning and ethics
- Questions: Can formal rules draw valid conclusions? Where does knowledge come from? How does knowledge lead to action?
- Tools: Aristotle's syllogisms → **formal logic**; rationalism/empiricism → learning from experience (induction); ethics → value alignment and responsible AI.
- **AI concept: logical inference** — `∀x Human(x) → Mortal(x)`, `Human(Socrates)` ⊢ `Mortal(Socrates)` is exactly how a Prolog program or rule engine reasons.

### 2. Mathematics — formal representation, computation and probability
- **Logic** (Boole, Frege), **computation** (Turing machines; what is computable; NP-completeness shows which problems are intractable), **probability and statistics** (Bayes).
- Calculus and linear algebra power learning: gradients, matrix multiplication.
- **AI concept: Bayes' rule** `P(H|E) = P(E|H)P(H)/P(E)` — the basis of spam filters and Bayesian networks; **gradient descent / backpropagation** is calculus (chain rule).

### 3. Neuroscience — how brains process information
- Neurons, synapses whose strength changes with experience (Hebb, 1949), layered processing in the visual cortex (Hubel & Wiesel).
- **AI concept: artificial neural networks** — weighted inputs, activation, layered networks; CNNs mimic local receptive fields of the visual cortex.

### 4. Economics — decisions and utility
- How to make decisions to maximise payoff, under uncertainty, with other agents.
- Tools: **utility theory**, **decision theory** (probability + utility), **game theory** (von Neumann & Morgenstern), Markov decision processes from operations research.
- **AI concept: utility-based agents and reinforcement learning** — choose the action with maximum expected utility; minimax search in games comes from game theory.

### Others (brief)
Psychology (cognitive models, how humans learn), computer engineering (fast hardware, GPUs), control theory (feedback, cybernetics) and linguistics (grammar, NLP).

| Field | Contribution | AI concept |
|---|---|---|
| Philosophy | Logic, rationality, ethics | Rule-based inference |
| Mathematics | Logic, computability, probability, calculus | Bayes' rule, backpropagation |
| Neuroscience | Neurons and synapses | Neural networks, CNNs |
| Economics | Utility, decisions, games | Utility agents, minimax, RL |
""",
    9: f"""### 1. Opportunities for Nepal
- **Health:** AI-assisted teleradiology and triage for districts without specialists.
- **Agriculture:** crop-disease detection and weather/market advice for smallholder farmers.
- **Language:** Nepali speech and text technology (machine translation, voice assistants) brings digital services to people with low literacy.
- **Fintech and government services:** digital payments, fraud detection, faster processing of citizenship, tax and land records.
- **IT exports:** Nepali engineers building and maintaining AI-enabled software for international clients.
- **Disaster management:** landslide and flood prediction, damage assessment from satellite images.

### 2. Challenges and risks
- **Jobs:** automation of routine clerical, call-centre and outsourcing work, which employs many young graduates.
- **Skill gap and brain drain:** few AI specialists; many leave the country.
- **Data:** little labelled Nepali data; models trained abroad may not fit local languages and conditions.
- **Digital divide:** rural areas lack connectivity and devices; benefits concentrate in cities.
- **Weak data protection:** personal data collected by apps and government systems can be misused.
- **Public-sector harm:** an automated decision (welfare, tax, policing) that is wrong or biased can hurt citizens who cannot appeal.

### 3. Proposed national framework
{NEPAL}

**Pillar 1 — Education and workforce**
- AI and data literacy in school and university curricula; practical AI courses in engineering programmes.
- Reskilling programmes for workers in automatable jobs (with industry and CTEVT).
- Fund Nepali-language datasets and open models; incentives for researchers to stay.

**Pillar 2 — Data protection**
- Implement and strengthen privacy law (building on the Individual Privacy Act 2018): consent, purpose limitation, right to access and correct data.
- Data-protection authority, mandatory breach reporting, rules for cross-border transfer of sensitive data.

**Pillar 3 — Safe public-sector deployment**
- **Risk tiers:** low (chatbots for information), high (benefits, health, policing).
- High-risk systems need an impact assessment, bias testing, human review of every adverse decision and a right to appeal.
- Transparency register of government AI systems; procurement rules requiring explainability and local data hosting.

**Foundation:** reliable internet, shared government compute and cloud, open data portals and university research centres.

### 4. Conclusion
AI can raise productivity and extend services to rural Nepal, but without skills, data protection and accountable public use it can widen inequality. A balanced framework should **enable innovation while protecting citizens**, starting with low-risk, high-impact applications.
""",
}
