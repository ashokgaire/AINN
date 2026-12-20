"""Pokhara University past papers for CMP 342, de-duplicated, with model answers.

Source: the 19 scans in `old questions/`, transcribed in `old questions/EXTRACTED_OLD_QUESTIONS.md`.
Nine papers belong to this course (two scans are Data Science and Machine Learning and are left out).

Each entry of QUESTIONS is one distinct question. "asked" lists every paper and question number in
which it (or a close variant) appeared, so the site can show how often a topic is examined.
Answers are Markdown (rendered by generate_static_site.md_to_html). The numbers in them are checked
by scripts/check_exam_numbers.py.

ch: the CMP 342 chapter (1–7). ch 9 = a topic of the previous syllabus with no current chapter.
syllabus: "current" if the topic is in the current syllabus, "previous" if only older papers ask it.
"""

PAPERS = {
    "F25": ("Fall 2025", "new"),
    "S25": ("Spring 2025", "new"),
    "F24": ("Fall 2024", "new"),
    "S26p": ("Spring 2026", "previous"),
    "Xp": ("Year not visible", "previous"),
    "F24p": ("Fall 2024", "previous"),
    "S24p": ("Spring 2024", "previous"),
    "F23p": ("Fall 2023", "previous"),
    "S23p": ("Spring 2023", "previous"),
}

CHAPTER_NAMES = {
    1: "Introduction to AI",
    2: "Intelligent Agents",
    3: "Problem Solving and Search",
    4: "Knowledge Representation and Reasoning",
    5: "Expert Systems",
    6: "Artificial Neural Networks",
    7: "Deep Learning",
    9: "Older-syllabus topics (learning, NLP)",
}


def Q(id, ch, topic, question, asked, answer, syllabus="current", tags=""):
    return {"id": id, "ch": ch, "topic": topic, "q": question, "asked": asked,
            "answer": answer.strip("\n"), "syllabus": syllabus, "tags": tags}


QUESTIONS = [
# =============================================================================
# CHAPTER 1
# =============================================================================
Q("c1-ai-ethics", 1, "AI definition & ethics",
  "What is AI? Have you used a technology with AI (or: how can an AI system like DeepSeek help humans)? Why do you think it has intelligence? Discuss the ethical implications of AI in society, focusing on employment, privacy and security.",
  [("F25", "1a", 7), ("F24", "1a", 7)],
  """
**Definition.** Artificial Intelligence is the study and design of computer systems that perceive their environment, reason, learn and act to achieve goals — tasks that would need intelligence if a human did them. Russell & Norvig organise definitions into four views: thinking humanly, acting humanly, thinking rationally and **acting rationally** (the rational-agent view used in this course).

**A system I use: an AI assistant such as DeepSeek / ChatGPT (or Google Maps, a spam filter).**
- It understands questions in natural language, writes and explains code, summarises documents, translates and tutors.
- Why it counts as intelligent: it **perceives** (reads text), **represents knowledge** (learned from huge text corpora), **reasons** over the request, **learns** (trained, then fine-tuned with human feedback) and **acts** (produces a useful answer) — it performs tasks that need intelligence in people and adapts to new requests it was never explicitly programmed for.
- Limits (show balance): it can hallucinate, has no grounded understanding of the physical world and depends on its training data.

**How it helps humans.** Faster coding and debugging, personalised learning, health information, translation (including Nepali), accessibility for people with disabilities, productivity in offices.

**Ethical implications**

| Area | Risks | Responsible practice |
|---|---|---|
| Employment | Automation of routine jobs (data entry, call centres, basic coding); widening skill gap | Reskilling, AI as assistant not replacement, new jobs (AI engineering, data annotation, auditing) |
| Privacy | Collection of personal data, prompts stored and reused, face recognition and surveillance, inference of sensitive traits | Consent, data minimisation, anonymisation, data-protection law, do not paste confidential data |
| Security | Deepfakes, AI-written phishing, automated hacking, adversarial attacks on models, leaking secrets through prompts | Watermarking, detection, red-teaming, access control, human review of critical outputs |
| Also | Bias and unfair decisions, accountability ("who is responsible?"), misinformation | Diverse data, audits, explainability, clear liability |

**Conclusion.** AI is a powerful tool that augments human work; its benefits are realised only with transparency, fairness, privacy protection and human oversight.
""", tags="deepseek chatgpt llm employment privacy security ethics bias"),

Q("c1-turing", 1, "Turing test",
  "Define Artificial Intelligence. With reference to the Turing Test, can we infer that a machine possesses intelligence? Justify. (Also: state the criteria a machine must meet to pass the Turing Test.)",
  [("S25", "1a", 7), ("S24p", "2a", 8)],
  """
**AI** is the science of making machines that perform tasks requiring intelligence: perceiving, reasoning, learning, communicating and acting rationally.

**The Turing Test (1950).** A human interrogator chats through a text terminal with two hidden parties — a human and a machine. If, after questioning, the interrogator cannot reliably tell which is the machine, the machine is said to **pass** (to "act humanly").

```
 Interrogator ──text──> [ Room A: human ]
      └───────text──> [ Room B: machine ]   → "Which one is the machine?"
```

**Capabilities a machine needs to pass**
1. **Natural language processing** — to communicate.
2. **Knowledge representation** — to store what it knows and hears.
3. **Automated reasoning** — to answer questions and draw conclusions.
4. **Machine learning** — to adapt and detect patterns.
The **Total Turing Test** adds video and objects: 5. **computer vision** and 6. **robotics**.

**Can we infer intelligence? Both sides.**
- **Yes (behavioural view):** intelligence is judged from behaviour, as we judge other people; a machine that converses indistinguishably shows functional intelligence.
- **No (objections):** Searle's **Chinese Room** — symbol manipulation without understanding can pass; the test measures *imitation* (even deception) of humans, including human mistakes; it ignores perception and action; modern chatbots can pass short tests while still making basic reasoning errors.

**Justified conclusion.** Passing the Turing Test is evidence of human-like *conversational behaviour*, not proof of understanding or general intelligence. Modern AI is therefore evaluated on measurable task performance (the rational-agent view).
""", tags="turing test chinese room acting humanly total turing test"),

Q("c1-intelligence", 1, "Intelligence: types and components",
  "What is intelligence, and what are its types? Explain the fundamental components that make up intelligence.",
  [("S26p", "3a", 7), ("F24p", "1b", 8), ("F23p", "2a", 8), ("S23p", "1b", 8), ("S24p", "2a", 8)],
  """
**Intelligence** is the ability to learn from experience, adapt to new situations, understand and handle abstract concepts, and use knowledge to solve problems and achieve goals.

**Types of intelligence** (Gardner's multiple intelligences, commonly asked)
1. **Linguistic** — using language (writers, chatbots).
2. **Logical–mathematical** — reasoning, numbers, logic (scientists, theorem provers).
3. **Spatial** — visualising and manipulating images (architects, computer vision).
4. **Musical** — rhythm, pitch, composition.
5. **Bodily–kinaesthetic** — controlling body movement (athletes, robots).
6. **Interpersonal** — understanding others (teachers, social agents).
7. **Intrapersonal** — understanding oneself.
(8. Naturalist — recognising patterns in nature.)

**Components of intelligence** (what an AI system must implement)

| Component | Meaning | AI example |
|---|---|---|
| Reasoning | Drawing conclusions: deductive, inductive, abductive | Inference engine, theorem prover |
| Learning | Improving with experience | Neural networks, reinforcement learning |
| Problem solving | Finding a sequence of actions to a goal | Search: BFS, A*, planning |
| Perception | Acquiring and interpreting sensor data | Vision, speech recognition |
| Linguistic intelligence | Understanding and producing language | NLP, chatbots, translation |
| Knowledge representation & memory | Storing facts and relations to use later | Logic, semantic nets, frames |

**Conclusion.** An intelligent system combines these components: it perceives, represents what it knows, reasons and solves problems, learns, and communicates.
""", tags="gardner multiple intelligence components reasoning learning perception"),

Q("c1-human-vs-engineering", 1, "Short note",
  "Short note: Human intelligence vs engineering performance.",
  [("Xp", "7b", 5)],
  """
- **Human intelligence** is general and flexible: common sense, learning from very few examples, transfer between tasks, creativity, emotion and social understanding, at about 20 W of power.
- **Engineering (machine) performance** is narrow but superhuman on well-defined tasks: speed, precision, memory, tirelessness, exact repetition and scale (a chess engine, a calculator, an image classifier).
- **Comparison:** humans are better at open-ended, ambiguous and novel situations; machines at repetitive, data-heavy and rule-based ones. Machines fail outside their training distribution; humans make errors of attention and fatigue.
- **AI goal:** not necessarily to copy human thinking but to achieve good *performance* (rational behaviour); the best systems combine machine performance with human judgement (human-in-the-loop).
""", tags="human intelligence engineering performance comparison"),

# =============================================================================
# CHAPTER 2
# =============================================================================
Q("c2-peas", 2, "Agent, environment and PEAS",
  "What are an agent and an environment? Define the task environment and explain the PEAS components with an example (e.g. a self-driving car).",
  [("F25", "1b", 8), ("S25", "1b", 8)],
  """
**Agent:** anything that **perceives** its environment through **sensors** and **acts** on it through **actuators**. Its behaviour is the **agent function** that maps the percept sequence to an action; the **agent program** implements it.

**Environment:** everything outside the agent that it senses and acts upon.

```
          percepts
 Environment ─────> [ Sensors → Agent program → Actuators ] ──actions──> Environment
```

**Task environment** = the problem the agent must solve, specified by **PEAS**: Performance measure, Environment, Actuators, Sensors.

**PEAS for a self-driving car (taxi)**

| | Self-driving car |
|---|---|
| **P**erformance | Safety (no accidents), reach destination, minimum time and fuel, legal driving, passenger comfort, profit |
| **E**nvironment | Roads, other vehicles, pedestrians, traffic lights and signs, weather, road works |
| **A**ctuators | Steering, accelerator, brake, indicators, horn, display/speaker |
| **S**ensors | Cameras, LiDAR, radar, GPS, speedometer, odometer, IMU/accelerometer, engine sensors, microphone |

**Properties of this environment:** partially observable, multi-agent, stochastic, sequential, dynamic, continuous, (known).

Another quick example — **medical diagnosis system**: P = correct diagnosis, patient health, cost; E = patient, hospital, staff; A = display of questions, tests, diagnoses, treatments; S = keyboard input of symptoms, test results.
""", tags="peas performance environment actuators sensors self-driving car task environment"),

Q("c2-goal-utility", 2, "Goal-based vs utility-based agents",
  "Differentiate between a goal-based intelligent agent and a utility-based intelligent agent with appropriate examples.",
  [("F24", "1b", 8)],
  """
**Goal-based agent:** keeps a model of the world and a **goal** (a set of desirable states). It considers the future — "what will happen if I do action A?" — and uses **search or planning** to choose actions that reach the goal.

**Utility-based agent:** goals only say *happy / unhappy*. A **utility function** U(state) → real number measures *how* desirable a state is, so the agent chooses the action with the **highest expected utility**. Needed when goals conflict or outcomes are uncertain.

| Basis | Goal-based | Utility-based |
|---|---|---|
| Decision rule | Any action sequence that reaches the goal | Action that maximises expected utility |
| Measure | Binary: goal achieved or not | Degree of happiness (real number) |
| Trade-offs | Cannot weigh speed vs safety vs cost | Weighs conflicting objectives |
| Uncertainty | Weak | Handles probabilities: EU = Σ P(outcome)·U(outcome) |
| Complexity | Simpler | Needs a utility function, more computation |
| Example | Navigation app finding *a* route to Pokhara | Ride-hailing app choosing the *fastest, cheapest, safest* route |

**Diagrams (describe):** both have sensors → "what the world is like now" → "what it will be like if I do A" → decision → actuators; the goal-based agent compares with **Goals**, the utility-based agent asks "how happy will I be in that state?" using **Utility**.

**Example:** two routes reach the airport (goal satisfied by both). A goal-based taxi may take either; a utility-based taxi picks the one with lower expected time and risk.
""", tags="goal based utility based agent expected utility"),

Q("c2-agent-types", 2, "Intelligent agent and its types",
  "Describe an intelligent agent system. Also write about the various types of such systems.",
  [("Xp", "1b", 7)],
  """
An **intelligent agent** perceives its environment through sensors, acts through actuators, and is **rational**: for each percept sequence it chooses the action expected to maximise its performance measure. Agent = architecture + program.

**Types (in order of increasing capability)**
1. **Simple reflex agent** — acts only on the current percept with condition–action rules (IF dirty THEN suck). Works only in fully observable environments. Example: thermostat, vacuum agent.
2. **Model-based reflex agent** — keeps an internal **state** (model of how the world evolves and what actions do) to handle partial observability. Example: a car tracking vehicles it can no longer see.
3. **Goal-based agent** — adds goals and plans/searches action sequences that reach them. Example: route planner.
4. **Utility-based agent** — chooses among ways to reach goals by expected **utility**. Example: automated trading, ride-hailing dispatch.
5. **Learning agent** — has a **learning element**, **performance element**, **critic** (feedback against a performance standard) and **problem generator** (exploration); improves with experience. Example: spam filter, recommendation system.

(Also mention multi-agent systems: several agents cooperating or competing.)
""", tags="simple reflex model based goal based utility based learning agent types"),

# =============================================================================
# CHAPTER 3
# =============================================================================
Q("c3-water-jug", 3, "State space & production rules: water jug",
  "What is a well-defined / ill-defined problem and what is a state space? Represent the state space and the production-rule solution of the water-jug problem: a 4-litre and a 3-litre jug, a pump, no markings; get exactly 2 litres in the 4-litre jug.",
  [("F25", "2a", 7), ("F24", "2a", 7), ("S24p", "1b", 8), ("F23p", "1b", 8), ("S26p", "1b", 8)],
  """
**Well-defined problem:** initial state, actions (successor function), goal test and path cost are all precisely specified (8-puzzle, water jug). **Ill-defined problem:** the goal or the allowed actions are vague ("design a good website", "write a nice poem").

**State space:** the set of all states reachable from the initial state by any sequence of actions, usually drawn as a graph (nodes = states, edges = actions). A solution is a path from the initial state to a goal state.

**Formulation**
- **State:** (x, y), x = litres in the 4-L jug (0–4), y = litres in the 3-L jug (0–3).
- **Initial state:** (0, 0). **Goal:** (2, n) for any n.
- **Path cost:** 1 per action.

**Production rules**

| # | Condition | Result | Meaning |
|---|---|---|---|
| 1 | x < 4 | (4, y) | Fill the 4-L jug |
| 2 | y < 3 | (x, 3) | Fill the 3-L jug |
| 3 | x > 0 | (0, y) | Empty the 4-L jug |
| 4 | y > 0 | (x, 0) | Empty the 3-L jug |
| 5 | x + y ≥ 4, y > 0 | (4, y − (4 − x)) | Pour 3-L into 4-L until 4-L is full |
| 6 | x + y ≥ 3, x > 0 | (x − (3 − y), 3) | Pour 4-L into 3-L until 3-L is full |
| 7 | x + y ≤ 4, y > 0 | (x + y, 0) | Pour all of 3-L into 4-L |
| 8 | x + y ≤ 3, x > 0 | (0, x + y) | Pour all of 4-L into 3-L |

**Solution (6 steps)**

| State (4L, 3L) | Rule applied |
|---|---|
| (0, 0) | start |
| (4, 0) | 1 fill 4-L |
| (1, 3) | 6 pour 4-L into 3-L until full |
| (1, 0) | 4 empty 3-L |
| (0, 1) | 8 pour 4-L into 3-L |
| (4, 1) | 1 fill 4-L |
| (2, 3) | 6 pour 4-L into 3-L until full → **goal: 2 L in the 4-L jug** |

(Another solution: (0,0) → (0,3) → (3,0) → (3,3) → (4,2) → (0,2) → (2,0).)

**State-space sketch (part):** (0,0) branches to (4,0) and (0,3); (4,0) → (1,3), (4,3); (0,3) → (3,0), (4,3); … continue by breadth-first search to (2,3). A **production system** = set of rules + working memory (current state) + control strategy (e.g. BFS) that picks which applicable rule to fire.
""", tags="water jug state space production rules well defined ill defined"),

Q("c3-production-system", 3, "Production system",
  "What is a production system? Explain in detail.",
  [("F24p", "1a", 7)],
  """
A **production system** is a model of problem solving in which knowledge is a set of IF–THEN **production rules** and problems are solved by applying rules to a **working memory** until a goal condition holds.

**Components**
1. **Global database / working memory** — describes the current state (e.g. (x, y) in the water jug).
2. **Production rules** — condition → action pairs: IF the left side matches the database THEN apply the right side.
3. **Control strategy** — decides which applicable rule to fire and in which order (BFS, DFS, heuristic), resolves conflicts, and stops at the goal.

**Cycle (recognise–act):** match rules against working memory → select one rule (conflict resolution: first match, most specific, most recent) → apply it → repeat.

**Characteristics / classes:** monotonic (applying a rule never prevents another), non-monotonic, partially commutative, commutative.

**Advantages:** modular rules, natural expression of expert knowledge, easy to add rules, separation of knowledge and control. **Disadvantages:** inefficient matching with many rules, opaque control flow, conflict resolution difficulties.

**Example:** the water-jug rules (fill, empty, pour) with BFS as control strategy; expert systems such as MYCIN are production systems.
""", tags="production system rules working memory control strategy"),

Q("c3-tower-of-hanoi", 3, "Problem solving: Tower of Hanoi",
  "What is a well-defined problem? Describe the general problem-solving process with the example of the Tower of Hanoi.",
  [("Xp", "1a", 8)],
  """
A **well-defined problem** has five components: initial state, actions, transition model, goal test and path cost.

**General problem-solving process:** (1) define the problem precisely (goal formulation), (2) analyse the problem and represent it as a state space, (3) isolate and represent the knowledge needed, (4) choose the best problem-solving technique (search) and apply it, (5) execute the solution.

**Tower of Hanoi (3 discs A, B, C on pegs 1, 2, 3)**
- **State:** the peg of each disc, e.g. (1,1,1) = all on peg 1. 3³ = 27 states.
- **Initial state:** (1,1,1). **Goal:** (3,3,3).
- **Action:** move the top disc of one peg to another peg, never onto a smaller disc.
- **Path cost:** 1 per move.

**Optimal solution (2ⁿ − 1 = 7 moves):** 1) small 1→3, 2) medium 1→2, 3) small 3→2, 4) large 1→3, 5) small 2→1, 6) medium 2→3, 7) small 1→3.

**Recursive strategy:** move n−1 discs to the spare peg, move the largest to the target, move n−1 discs onto it. BFS on the 27-state graph also finds this 7-move path.
""", tags="tower of hanoi problem solving well defined"),

Q("c3-farmer", 3, "State space: farmer, wolf, goat, cabbage",
  "What is a state space? Represent the state space for the farmer–wolf–goat–cabbage river-crossing problem.",
  [("Xp", "3a", 8)],
  """
**State space:** all states reachable from the initial state; drawn as a graph whose nodes are states and edges are actions.

**Formulation**
- **State:** bank (L/R) of (Farmer, Wolf, Goat, Cabbage). Initial (L,L,L,L), goal (R,R,R,R).
- **Actions:** the farmer crosses alone or with one item.
- **Constraint (safe states):** wolf and goat not alone together; goat and cabbage not alone together (without the farmer).
- **Path cost:** 1 per crossing.

**Solution (7 crossings)**

| # | Action | State (F,W,G,C) |
|---|---|---|
| 0 | start | L L L L |
| 1 | take goat across | R L R L |
| 2 | return alone | L L R L |
| 3 | take wolf across | R R R L |
| 4 | bring goat back | L R L L |
| 5 | take cabbage across | R R L R |
| 6 | return alone | L R L R |
| 7 | take goat across | R R R R ✔ |

(Symmetric solution: take the cabbage at step 3 and the wolf at step 5.)

Of the 16 possible states, 6 are unsafe — for example (L, R, R, L): wolf and goat alone on the right bank while the farmer is on the left. The safe-state graph is a chain with one branch, and BFS finds the 7-step path.
""", tags="farmer wolf goat cabbage river crossing state space"),

Q("c3-hill-astar", 3, "Hill climbing vs A*",
  "Differentiate between the hill-climbing and A* search algorithms.",
  [("F25", "2b", 8)],
  """
**Hill climbing** is a local search: keep only the current state; move to the best neighbour if it is better (by an objective or h); stop when no neighbour is better.

**A*** is a complete best-first graph search: expand the node with smallest **f(n) = g(n) + h(n)** (cost so far + estimated cost to goal) from a priority queue (frontier), keeping the explored set.

| Basis | Hill climbing | A* search |
|---|---|---|
| Type | Local search, greedy | Informed (heuristic) best-first search |
| Evaluation | h(n) or objective only | f(n) = g(n) + h(n) |
| Memory | O(1): current state only | Keeps all generated nodes: exponential |
| Backtracking | None | Yes, via the frontier |
| Completeness | No (stuck at local maxima, plateaus, ridges) | Yes (finite branching, positive costs) |
| Optimality | No | Yes, if h is admissible (tree search) / consistent (graph search) |
| Returns | A good state | The optimal path |
| Use | Optimisation: 8-queens, TSP, scheduling | Path-finding: maps, games, robot navigation |

**Problems of hill climbing and remedies:** local maxima, plateaus, ridges → random restarts, sideways moves, stochastic hill climbing, simulated annealing.

**Small A* example:** S→A (1), S→B (4), A→B (2), A→G (12), B→G (5); h(S)=7, h(A)=6, h(B)=4, h(G)=0. A* expands S (f=7), A (f=1+6=7), B via A (f=3+4=7), G (f=8): path **S–A–B–G, cost 8** (optimal). Hill climbing / greedy on h would go S→B (h=4) → G: cost 9.
""", tags="hill climbing a star astar local search heuristic difference"),

Q("c3-ga", 3, "Genetic algorithm",
  "Explain the genetic algorithm (how it works, with an example). Apply it to maximise f(x) = x², x an integer from 0 to 31, with population size 4.",
  [("F25", "2b-or", 8), ("S26p", "2a", 7), ("F23p", "4b", 7), ("S23p", "4b", 8), ("F24", "7a", 5), ("S24p", "7b", 5)],
  """
A **genetic algorithm (GA)** is a population-based search inspired by natural selection: candidate solutions (**chromosomes**) are evaluated by a **fitness function**; fitter ones are more likely to be selected as parents; **crossover** and **mutation** create offspring; repeated over generations, the population improves.

**Algorithm**
1. Encode solutions as chromosomes (binary strings, permutations, real vectors).
2. Generate an initial random population.
3. Evaluate the fitness of each individual.
4. **Selection** (roulette wheel, tournament, rank).
5. **Crossover** (single-point, two-point, uniform) with probability p_c.
6. **Mutation** — flip bits with small probability p_m (keeps diversity).
7. Replace the population (optionally keep the best: elitism); repeat 3–7 until a stopping criterion.

**Worked example: maximise f(x) = x², x ∈ [0, 31], 5-bit encoding, population 4**

| String | x | f(x) = x² | P(select) = f/Σf | Expected count = 4·P | Actual |
|---|---|---|---|---|---|
| 01101 | 13 | 169 | 0.144 | 0.58 | 1 |
| 11000 | 24 | 576 | 0.492 | 1.97 | 2 |
| 01000 | 8 | 64 | 0.055 | 0.22 | 0 |
| 10011 | 19 | 361 | 0.309 | 1.23 | 1 |
| | | Σ = 1170, avg 292.5, max 576 | | | |

**Mating pool and crossover**

| Pair | Parents | Crossover point | Offspring | x | f(x) |
|---|---|---|---|---|---|
| 1 | 0110¦1 and 1100¦0 | 4 | 01100, 11001 | 12, 25 | 144, 625 |
| 2 | 11¦000 and 10¦011 | 2 | 11011, 10000 | 27, 16 | 729, 256 |

New population: Σf = 1754, average **438.5** (was 292.5), maximum **729** (was 576). Mutation (e.g. flipping a 0 bit of 11011) would eventually produce **11111 = 31, f = 961**, the global maximum.

**Applications:** scheduling and timetabling, travelling salesman, design optimisation, feature selection, neural-network weight/architecture search.
""", tags="genetic algorithm ga crossover mutation selection roulette fitness x squared"),

Q("c3-informed-astar", 3, "Informed search and A*",
  "How are informed search methods more efficient than uninformed search? What is an informed search technique? Explain A* search with a suitable example.",
  [("S25", "2a", 8), ("S23p", "3b", 8)],
  """
**Uninformed (blind) search** — BFS, DFS, uniform-cost, iterative deepening — uses only the problem definition; it expands nodes systematically without knowing which is closer to the goal, so it explores many useless nodes (time and memory O(b^d)).

**Informed (heuristic) search** uses a **heuristic function h(n)**: an estimate of the cost from n to the nearest goal (e.g. straight-line distance on a map). It expands the most promising nodes first, so it usually explores far fewer nodes — **more efficient**. Examples: greedy best-first (f = h), A* (f = g + h).

**A* search:** expand the frontier node with the smallest **f(n) = g(n) + h(n)**, where g(n) is the exact cost from the start.
- **Complete** (finite branching, step costs ≥ ε > 0).
- **Optimal** if h is **admissible** (never overestimates: h(n) ≤ h*(n)); for graph search, if h is **consistent** (h(n) ≤ c(n, n′) + h(n′)).

**Example.** Edges: S–A 1, S–B 4, A–B 2, A–G 12, B–G 5. h: S 7, A 6, B 4, G 0 (admissible).

| Step | Expand | Frontier after expansion (f = g + h) |
|---|---|---|
| 1 | S (g 0) | A: 1+6 = 7, B: 4+4 = 8 |
| 2 | A (g 1) | B: 3+4 = 7 (better path), B: 8 (old), G: 13+0 = 13 |
| 3 | B (g 3) | G: 8+0 = 8, G: 13 |
| 4 | G (f 8) | goal reached |

**Solution: S → A → B → G, cost 8.** Greedy best-first (f = h) would choose S → B → G (cost 9): informed but not optimal; uniform-cost search finds cost 8 too but expands more nodes because it ignores h.
""", tags="informed uninformed heuristic a star astar admissible consistent"),

Q("c3-sa", 3, "Simulated annealing",
  "Hill climbing never goes downhill to choose a worse neighbour. How does simulated annealing resolve this problem to achieve the global maximum?",
  [("S25", "2b", 7)],
  """
**Problem with hill climbing:** it only accepts better neighbours, so it stops at the first **local maximum**, plateau or ridge — it can never go downhill to escape.

**Simulated annealing (SA)** borrows from metallurgy: a metal cooled slowly reaches a low-energy crystal. SA sometimes accepts **worse** moves, with a probability that decreases over time.

**Algorithm**
1. current ← initial state; T ← high temperature.
2. Repeat: pick a **random** neighbour next; ΔE = value(next) − value(current).
3. If ΔE > 0: accept (move uphill).
4. Else accept with probability **P = e^(ΔE/T)** (ΔE negative).
5. Lower T by the cooling schedule (e.g. T ← 0.95·T); stop when T ≈ 0.

**Why it works**
- At high T, P is close to 1: the search wanders widely and can climb **out of local maxima**.
- At low T, P → 0: it behaves like hill climbing and settles on a peak.
- Small downhill steps (ΔE slightly negative) are accepted more often than large ones.
- If T is lowered slowly enough, SA reaches the **global maximum with probability approaching 1**.

**Example:** ΔE = −2: at T = 10, P = e^(−0.2) = 0.82; at T = 1, P = e^(−2) = 0.14; at T = 0.1, P = e^(−20) ≈ 0.

**Applications:** VLSI layout, scheduling, travelling salesman, neural-network training.
""", tags="simulated annealing hill climbing local maximum temperature"),

Q("c3-greedy-loop", 3, "Greedy best-first: incompleteness",
  "Greedy best-first search is not complete; it may get stuck in a loop. What is the reason, and how can you overcome it? Explain with an example.",
  [("F24", "2b", 8)],
  """
**Greedy best-first search** expands the node that *looks* closest to the goal: **f(n) = h(n)**. It ignores the cost already paid (g) and, in the tree-search version, keeps no record of visited states.

**Reason it is incomplete / loops**
1. The heuristic can lead into a **dead end** whose nearest neighbour again looks best, so the search oscillates between two states.
2. Without an explored (closed) set, repeated states are re-expanded forever in an infinite or cyclic state space.

**Example (Romania map):** from **Iasi** to **Fagaras**. h(Neamt) is smaller than h(Vaslui), so greedy goes Iasi → Neamt. Neamt is a dead end connected only to Iasi; back at Iasi, Neamt again looks best → **Iasi → Neamt → Iasi → Neamt …** forever. (Any small graph with a dead-end node that has a low h shows the same.)

**How to overcome**
1. **Graph search:** keep an explored set and never re-expand a visited state — greedy becomes complete in finite spaces.
2. Use **A*** (f = g + h): the growing g of the loop makes it less attractive; A* is complete and, with admissible h, optimal.
3. Better (more informed, consistent) heuristics; or depth limits with backtracking.

Greedy is still useful because it is fast and memory-light when the heuristic is good — but it is neither complete (tree version) nor optimal.
""", tags="greedy best first search incomplete loop explored set"),

Q("c3-alphabeta", 3, "Minimax & alpha–beta",
  "What is a multi-agent environment? Explain the role of alpha (α) and beta (β) in optimising the minimax algorithm with an example. / Complete the 14-leaf min–max tree and determine the nodes pruned (alpha and beta cutoffs).",
  [("F24", "2b-or", 8), ("S26p", "3b", 8), ("S23p", "3b", 8)],
  """
**Multi-agent environment:** more than one agent acts, and each agent's outcome depends on the others — cooperative (robot team) or **competitive** (games: chess, tic-tac-toe). Two-player zero-sum games are solved with adversarial search.

**Minimax:** MAX picks the child with the highest value, MIN the lowest; leaf values are utilities for MAX. It explores the whole tree: O(b^m).

**Alpha–beta pruning** returns the same value but skips branches that cannot affect the decision.
- **α** = best (highest) value MAX can guarantee so far on the path — updated at MAX nodes.
- **β** = best (lowest) value MIN can guarantee so far — updated at MIN nodes.
- **Prune when α ≥ β.** At a MIN node this is an **alpha cutoff**; at a MAX node a **beta cutoff**.
- With perfect move ordering the cost drops to O(b^(m/2)) — twice the depth in the same time.

**The past-paper tree.** Root MAX; MIN nodes B, C, I; MAX nodes D(5,2), E(7,2) under B; F(2,1), G(8,2), H(6,3) under C; J(5,1), K(4,3) under I.

**Minimax values:** D = 5, E = 7 → B = min = 5; F = 2, G = 8, H = 6 → C = 2; J = 5, K = 4 → I = 4; **Root = max(5, 2, 4) = 5** (MAX moves to B).

**Alpha–beta, left to right**

| Step | Node | What happens | α, β |
|---|---|---|---|
| 1 | D | leaves 5, 2 → D = 5; B's β = 5 | B: (−∞, 5) |
| 2 | E | first leaf 7 → E ≥ 7 ≥ β = 5 → **beta cutoff: second leaf (2) of E pruned**; B = 5 | |
| 3 | Root | α = 5 | Root: (5, ∞) |
| 4 | F | leaves 2, 1 → F = 2; C's β = 2 ≤ α = 5 | C: (5, 2) |
| 5 | C | **alpha cutoff: G (8, 2) and H (6, 3) pruned**; C ≤ 2 | |
| 6 | J | leaves 5, 1 → J = 5; I's β = 5 ≤ α = 5 | I: (5, 5) |
| 7 | I | **alpha cutoff: K (4, 3) pruned** (α ≥ β) | |

**Result:** Root = 5, best move to B. Leaves evaluated: 5, 2, 7, 2, 1, 5, 1 — **7 of 14**; pruned: E's second leaf, G, H and K (7 leaves).
""", tags="minimax alpha beta pruning cutoff game tree multi agent adversarial"),

Q("c3-astar-bestfirst", 3, "A* vs best-first search",
  "How does A* search differ from (greedy) best-first search? Explain in detail.",
  [("F23p", "3a", 8)],
  """
Both are best-first searches: they keep a priority queue and expand the node with the lowest evaluation f(n). They differ in **f**.

| Basis | Greedy best-first | A* |
|---|---|---|
| f(n) | h(n) only | g(n) + h(n) |
| Considers path cost so far | No | Yes |
| Complete | No (tree version can loop) | Yes |
| Optimal | No | Yes, with admissible / consistent h |
| Time / space | Often fast, O(b^m) worst | O(b^d) worst; usually fewer nodes than UCS |
| Behaviour | Rushes toward what looks closest | Balances progress and cost |

**Example** (S–A 1, S–B 4, A–B 2, A–G 12, B–G 5; h: S 7, A 6, B 4, G 0):
- **Greedy:** S → B (h 4 < 6) → G: path S–B–G, **cost 9**.
- **A*:** expands S (7), A (7), B via A (7), G (8): path S–A–B–G, **cost 8 (optimal)**.

**Key point:** greedy trusts the heuristic alone; A* adds the real cost g so a cheap-looking but expensive path is corrected. A* with h = 0 is uniform-cost search; greedy with a perfect h goes straight to the goal.
""", tags="a star best first greedy difference"),

Q("c3-bfs-dfs", 3, "BFS and DFS",
  "Explain BFS and DFS search algorithms with suitable examples.",
  [("F25", "6b", 7)],
  """
**Breadth-first search (BFS)** expands the shallowest node first using a **FIFO queue**: all nodes at depth 1, then depth 2, …

**Depth-first search (DFS)** expands the deepest node first using a **LIFO stack** (or recursion), backtracking at dead ends.

**Example tree:** A → B, C; B → D, E; C → F, G. Goal G.
- **BFS order:** A, B, C, D, E, F, G — finds G at depth 2 via the shortest path A–C–G.
- **DFS order:** A, B, D, E, C, F, G.

| Property | BFS | DFS |
|---|---|---|
| Data structure | Queue (FIFO) | Stack (LIFO) |
| Complete | Yes (finite b) | No in infinite/cyclic spaces (yes with visited set in finite graphs) |
| Optimal | Yes if all step costs are equal | No |
| Time | O(b^d) | O(b^m) |
| Space | O(b^d) — large | O(b·m) — small |
| Use | Shortest path in unweighted graphs, social-network degrees | Maze solving, topological sort, cycle detection, puzzles |

(b = branching factor, d = depth of shallowest goal, m = maximum depth.) **Iterative deepening** combines BFS's completeness and optimality with DFS's small memory.
""", tags="bfs dfs breadth first depth first queue stack"),

Q("c3-means-end", 3, "Means–end analysis",
  "What is means–end analysis? Explain with an appropriate example. How is it used in AI planning systems?",
  [("S26p", "1a", 7), ("S24p", "1a", 7), ("F23p", "1a", 7), ("S23p", "1a", 7), ("S23p", "7a", 5), ("Xp", "4b", 7)],
  """
**Means–end analysis (MEA)** is a problem-solving strategy (used in GPS, Newell & Simon 1959) that repeatedly **reduces the difference** between the current state and the goal state.

**Algorithm**
1. Compare the current state with the goal; find the most important **difference**.
2. Select an **operator** that reduces that difference (from a difference–operator table).
3. If the operator's **preconditions** are not satisfied, set them up as a **sub-goal** and apply MEA recursively (operator subgoaling).
4. Apply the operator; repeat until there is no difference.
It mixes **forward** (apply operators) and **backward** (work from preconditions) reasoning.

**Example — robot moving a desk with two objects on it to another room**
- Differences: desk location, objects on desk, robot location.
- Operators: PUSH(desk) [pre: robot at desk, desk clear], CARRY(obj), WALK(place), PICKUP, PUTDOWN, PLACE.
- Main difference: desk not in room B → PUSH. Preconditions fail (desk not clear, robot not at desk) → sub-goals: WALK to desk, PICKUP and PUTDOWN the objects (clear desk), then PUSH, then WALK back, CARRY objects and PLACE them on the desk.

**Everyday example:** goal "be at Pokhara", current "Kathmandu". Difference: distance > 100 km → operator *take bus*; precondition *have ticket* → sub-goal *buy ticket*; precondition *at bus park* → *take taxi*.

**Use in planning:** STRIPS-style planners select operators whose effects remove differences and add unmet preconditions as sub-goals; MEA underlies goal-stack planning.
""", syllabus="previous", tags="means end analysis gps difference operator subgoal planning"),

Q("c3-csp", 3, "Constraint satisfaction problems",
  "What do you mean by a constraint satisfaction problem? How are such problems solved? Explain with an example.",
  [("F24p", "3b", 8)],
  """
A **constraint satisfaction problem (CSP)** is defined by
- **Variables** X₁ … Xₙ,
- **Domains** D₁ … Dₙ (allowed values),
- **Constraints** C that restrict combinations of values.
A **solution** assigns every variable a value from its domain so that all constraints hold.

**Example: map colouring of Australia.** Variables WA, NT, SA, Q, NSW, V, T; domain {red, green, blue}; constraint: adjacent regions differ (WA≠NT, WA≠SA, NT≠SA, NT≠Q, SA≠Q, SA≠NSW, SA≠V, Q≠NSW, NSW≠V). One solution: WA = red, NT = green, SA = blue, Q = red, NSW = green, V = red, T = red. (Other examples: Sudoku, 8-queens, exam timetabling, cryptarithmetic SEND + MORE = MONEY.)

**Solving methods**
1. **Backtracking search:** assign one variable at a time (DFS); undo when a constraint is violated.
2. **Heuristics:** MRV (choose the variable with the fewest legal values), degree heuristic (most constraints on others), least-constraining value.
3. **Constraint propagation:** forward checking (remove inconsistent values from neighbours' domains), **arc consistency (AC-3)**.
4. **Local search:** min-conflicts (start with a full assignment, repair the most conflicting variable).

**Constraint graph:** nodes = variables, edges = constraints — its structure (e.g. a tree) can make the problem easy.
""", tags="csp constraint satisfaction backtracking map colouring arc consistency"),

Q("c3-state-space-note", 3, "Short note",
  "Short note: state-space representation.",
  [("S26p", "7a", 5), ("F23p", "7b", 5)],
  """
**State-space representation** formulates a problem as a graph search.
- **State:** a description of the situation (e.g. (x, y) jug contents; a board configuration).
- **Initial state** and **goal state(s) / goal test**.
- **Operators (actions)** with a transition model: state → successor state.
- **Path cost:** sum of step costs.
- **State space:** all states reachable from the initial state; a **solution** is a path from initial to goal; an optimal solution has the lowest cost.

**Example:** 8-puzzle — state = arrangement of tiles; actions = move blank up/down/left/right; goal = ordered tiles; cost 1 per move; 9!/2 = 181,440 reachable states.

**Why useful:** it turns a problem into a search that algorithms such as BFS, DFS and A* can solve, and makes clear the size of the problem.
""", tags="state space representation 8 puzzle"),
# =============================================================================
# CHAPTER 4
# =============================================================================
Q("c4-socrates", 4, "Inference & resolution",
  "Define inference and resolution. Given 'All humans are mortal' and 'Socrates is a human', use the resolution principle to prove 'Socrates is mortal'.",
  [("F25", "3a", 7)],
  """
**Inference:** deriving new sentences (conclusions) from known sentences (knowledge base) using valid rules — modus ponens, modus tollens, resolution, etc. A procedure is **sound** if it derives only entailed sentences and **complete** if it can derive all of them.

**Resolution:** a single inference rule for clauses. From (A ∨ B) and (¬B ∨ C) infer (A ∨ C) — the complementary literals B and ¬B cancel. In first-order logic the literals are first **unified**. **Resolution refutation:** add the **negation of the goal** to the KB in clause form; if resolution derives the **empty clause □** (a contradiction), the goal is proved.

**Step 1 — FOL**
1. ∀x Human(x) → Mortal(x)
2. Human(Socrates)
Goal: Mortal(Socrates)

**Step 2 — clause form (CNF)**
1. ¬Human(x) ∨ Mortal(x)
2. Human(Socrates)
3. ¬Mortal(Socrates) (negated goal)

**Step 3 — resolution**

| Resolve | Unifier | Resolvent |
|---|---|---|
| 3 with 1 | {x / Socrates} | ¬Human(Socrates) |
| ¬Human(Socrates) with 2 | — | □ (empty clause) |

The contradiction shows the negated goal is inconsistent with the KB, so **Mortal(Socrates)** is proved.

```
 ¬Mortal(Socrates)     ¬Human(x) ∨ Mortal(x)
           \\           /  {x/Socrates}
          ¬Human(Socrates)     Human(Socrates)
                   \\          /
                        □
```
""", tags="resolution refutation inference unification socrates mortal"),

Q("c4-kiran", 4, "Drawbacks of propositional logic & resolution proof",
  "What are the drawbacks of propositional logic? Given Mother(Kiran, Sachin), Alive(Kiran), Alive(Sachin), Mother(x, y) → Parent(x, y), Parent(x, y) ∧ Alive(x) → Older(x, y), prove Older(Kiran, Sachin) by resolution.",
  [("S25", "3a", 7)],
  """
**Drawbacks of propositional logic**
1. **No objects or relations:** "Kiran is Sachin's mother" is one atomic symbol; its internal structure is lost.
2. **No quantifiers:** "all humans are mortal" needs one sentence per human.
3. **Explosion of symbols:** large domains need huge numbers of propositions and rules.
4. **No generalisation / reuse:** cannot express patterns such as Parent(x, y).
5. Limited expressiveness for real-world knowledge; FOL fixes this with predicates, variables and ∀/∃.

**Clauses (CNF)**
1. Mother(Kiran, Sachin)
2. Alive(Kiran)
3. Alive(Sachin)
4. ¬Mother(x, y) ∨ Parent(x, y)
5. ¬Parent(x, y) ∨ ¬Alive(x) ∨ Older(x, y)
6. ¬Older(Kiran, Sachin) (negated goal)

**Resolution**

| Step | Resolve | Unifier | Resolvent |
|---|---|---|---|
| 7 | 6 + 5 | {x/Kiran, y/Sachin} | ¬Parent(Kiran, Sachin) ∨ ¬Alive(Kiran) |
| 8 | 7 + 2 | — | ¬Parent(Kiran, Sachin) |
| 9 | 8 + 4 | {x/Kiran, y/Sachin} | ¬Mother(Kiran, Sachin) |
| 10 | 9 + 1 | — | **□** |

The empty clause is derived, so **Older(Kiran, Sachin)** follows from the premises. (Alive(Sachin) is not needed.)
""", tags="propositional logic drawbacks resolution older kiran sachin"),

Q("c4-bayesnet", 4, "Bayesian network",
  "What is a Bayesian (belief) network? Why do we need to reason under uncertainty, and how does a Bayesian network help in modelling and reasoning under uncertainty / decision making? Explain with an example and the mathematical formulation.",
  [("S25", "3a-or", 7), ("S26p", "4a", 8), ("S24p", "3b", 8), ("F23p", "3b", 7), ("F24p", "7b", 5), ("F24", "3a", 7)],
  """
**Why uncertainty?** Real agents face **partial observability**, noisy sensors, incomplete knowledge (laziness — too many rules; ignorance — no complete theory) and non-deterministic outcomes. Pure logic says only true/false; probability expresses **degrees of belief** and lets an agent choose actions by expected utility.

**Bayesian network:** a **directed acyclic graph** in which
- each node is a random variable,
- an arrow X → Y means X directly influences Y,
- each node has a **conditional probability table (CPT)** P(X | Parents(X)).

**Mathematical formulation (chain rule for BNs):**
P(X₁, …, Xₙ) = Π P(Xᵢ | Parents(Xᵢ))
Each variable is conditionally independent of its non-descendants given its parents — this makes the representation compact (n·2^k numbers instead of 2^n).

**Example (alarm network):** Burglary (B) and Earthquake (E) → Alarm (A) → JohnCalls (J), MaryCalls (M).
P(B) = 0.001, P(E) = 0.002, P(A | ¬B, ¬E) = 0.001, P(J | A) = 0.90, P(M | A) = 0.70.

Probability that the alarm sounds with no burglary or earthquake and both call:
P(j, m, a, ¬b, ¬e) = P(j|a)·P(m|a)·P(a|¬b,¬e)·P(¬b)·P(¬e) = 0.90 × 0.70 × 0.001 × 0.999 × 0.998 ≈ **0.000628**.

**Reasoning (inference):** compute P(Query | Evidence), e.g. P(Burglary | JohnCalls, MaryCalls), by **enumeration** (sum the joint over hidden variables), variable elimination or sampling. Inference can be causal (cause → effect), diagnostic (effect → cause), or intercausal (explaining away).

**Bayes' rule** underlies diagnosis: P(Cause | Effect) = P(Effect | Cause)·P(Cause) / P(Effect).

**Decision making:** combine the posterior probabilities with utilities (influence/decision networks) and choose the action with maximum expected utility.

**Applications:** medical diagnosis, spam filtering, fault diagnosis, risk assessment, speech recognition.
""", tags="bayesian network belief network uncertainty cpt conditional probability joint distribution"),

Q("c4-bayes-janakpur", 4, "Bayes' rule numerical",
  "How does probabilistic reasoning (Bayesian networks) help under uncertainty? At an NPL match you see someone supporting Janakpur Bolts. P(born within 30 miles of Janakpur) = 1/29; P(supports | born near) = 7/19; P(supports | not born near) = 1/19. Find P(born near | supports).",
  [("F24", "3a", 7)],
  """
Probabilistic reasoning updates beliefs with evidence: a prior P(H) becomes a posterior P(H | E) by **Bayes' rule**, and a Bayesian network organises many such dependencies compactly (see the Bayesian network answer).

**Let** B = born within 30 miles of Janakpur, S = supports Janakpur Bolts.
- P(B) = 1/29, so P(¬B) = 28/29
- P(S | B) = 7/19, P(S | ¬B) = 1/19

**Total probability**
P(S) = P(S|B)·P(B) + P(S|¬B)·P(¬B) = (7/19)(1/29) + (1/19)(28/29) = (7 + 28)/(19 × 29) = 35/551

**Bayes' rule**
P(B | S) = P(S|B)·P(B) / P(S) = (7/551) / (35/551) = 7/35 = **1/5 = 0.20**

**Interpretation:** seeing someone support Janakpur Bolts raises the probability that they were born near Janakpur from 1/29 ≈ 3.4 % to **20 %** — a sixfold increase, but still most supporters (80 %) were born elsewhere, because people not born near Janakpur are far more numerous (base-rate effect).
""", tags="bayes rule janakpur bolts posterior prior probability numerical"),

Q("c4-frames", 4, "Semantic net vs frames: construction",
  "How does a semantic net differ from frames (which do you prefer and why)? Construct a semantic net / frame system for: 'Mitthu is a cat. Jerry is a rat. Pukke is a penguin. Penguin is a bird. Cat and rat are mammals. Both birds and mammals are animals. Birds have legs and fly. Mammals have limbs and legs. Some animals fly and some do not. Mitthu and Pukke are friends.' (Variants: Luna/Max/Coco; Ruby/Tommy/Coco.)",
  [("S26p", "2b", 8), ("Xp", "2a", 8), ("F24p", "2b", 8), ("F25", "7c", 5), ("F24", "7b", 5), ("F23p", "7a", 5), ("S23p", "7b", 5)],
  """
**Semantic network:** a graph of **nodes** (objects, classes) and labelled **arcs** (relations: is-a, instance-of, has, friend-of). Inheritance follows is-a arcs.

**Frame:** a record-like structure for a stereotyped object or class, with **slots** and **fillers** (values, defaults, procedures such as if-needed), linked by is-a / instance-of slots so properties are inherited.

| Basis | Semantic net | Frames |
|---|---|---|
| Structure | Graph of nodes and arcs | Slot–filler records |
| Knowledge per object | Spread over arcs | Grouped in one frame |
| Defaults / exceptions | Awkward | Natural (default values, overriding) |
| Procedures | None | Attached procedures (if-added, if-needed) |
| Readability | Visual, good for small domains | Organised, scales better, close to OOP classes |

**Preference:** frames for larger systems (grouped attributes, defaults, exceptions such as "penguins do not fly"); semantic nets for quick visual explanation.

**Semantic net (arcs)**
```
Animal ──can── fly? (some do, some don't)
  ▲ is-a                 ▲ is-a
Mammal (has: limbs, legs)    Bird (has: legs, can: fly)
  ▲ is-a     ▲ is-a              ▲ is-a
 Cat        Rat               Penguin (can fly: NO — exception)
  ▲ inst.    ▲ inst.             ▲ inst.
 Mitthu     Jerry              Pukke
 Mitthu ──friend-of── Pukke
```

**Frame system**
```
(Animal)               (Mammal)              (Bird)
 is-a: —                is-a: Animal          is-a: Animal
 flies: some yes/some no has: limbs, legs     has: legs
                                              flies: yes (default)
(Cat) is-a: Mammal     (Rat) is-a: Mammal    (Penguin) is-a: Bird
                                              flies: no (overrides default)
(Mitthu)               (Jerry)               (Pukke)
 instance-of: Cat       instance-of: Rat      instance-of: Penguin
 friend: Pukke                                friend: Mitthu
```
Inheritance answers queries: Mitthu has legs (Cat → Mammal); Pukke does not fly (Penguin overrides Bird's default).

**Variants:** for Luna/Max/Coco (dog, rabbit, parrot) or Ruby/Tommy/Coco (dog, tiger, parrot) build exactly the same hierarchy with the given class properties (birds: wings/feathers, fly; mammals: legs/fur, walk) and the friend/neighbour relation between the two named individuals.
""", tags="semantic net network frames slots inheritance knowledge representation mitthu penguin"),

Q("c4-kr-methods-tom", 4, "KR methods; semantic net for a paragraph",
  "What are the different methods of knowledge representation in AI? Write the semantic net for: 'Tom is an instance of a dog. Tom caught a cat. Tom is owned by Roshan. Tom is brown in colour. Dogs like bones. The dog sat on the mat. A dog is a mammal. A cat is an instance of animal. All mammals are animals. Mammals have fur.'",
  [("S23p", "2a", 8)],
  """
**Methods of knowledge representation**
1. **Logical:** propositional and first-order predicate logic (precise, supports inference).
2. **Semantic networks:** graphs of concepts and relations.
3. **Frames:** slot–filler structures with inheritance and defaults.
4. **Production rules:** IF–THEN rules (expert systems).
5. **Scripts:** stereotyped event sequences (restaurant script).
6. **Ontologies / description logics; probabilistic models** (Bayesian networks) for uncertainty.

**Semantic net**
```
              Animal
            ▲is-a   ▲instance-of
         Mammal       Cat ◄──caught── Tom
   has: fur ▲is-a                      │
           Dog ──likes──► Bone         ├─instance-of──► Dog
            ▲ (sat-on: Mat)            ├─owned-by────► Roshan
                                       ├─colour──────► Brown
                                       └─sat-on──────► Mat
```

**Arcs listed:** Tom –instance-of→ Dog; Tom –caught→ Cat; Tom –owned-by→ Roshan; Tom –colour→ Brown; Dog –likes→ Bone; Dog (Tom) –sat-on→ Mat; Dog –is-a→ Mammal; Cat –instance-of→ Animal; Mammal –is-a→ Animal; Mammal –has→ Fur.

By inheritance: Tom is a mammal and an animal, and has fur.
""", tags="knowledge representation methods semantic net tom dog"),

Q("c4-fol-isla", 4, "FOL translation",
  "Represent in predicate logic: (i) Isla is not a chef. (ii) Paras is secretary of CAN. (iii) Some players are lazy. (iv) Everyone is younger than his coach. (v) Issac loves green apple. (vi) Players getting high scores get selected in the team. (vii) Every trained player is short-listed.",
  [("F24p", "2a", 7)],
  """
| # | Sentence | FOL |
|---|---|---|
| i | Isla is not a chef | ¬Chef(Isla) |
| ii | Paras is secretary of CAN | Secretary(Paras, CAN) |
| iii | Some players are lazy | ∃x Player(x) ∧ Lazy(x) |
| iv | Everyone is younger than his coach | ∀x ∀y Coach(y, x) → Younger(x, y) |
| v | Issac loves green apple(s) | ∀x Apple(x) ∧ Green(x) → Loves(Issac, x) |
| vi | Players getting high scores get selected | ∀x Player(x) ∧ HighScore(x) → Selected(x, Team) |
| vii | Every trained player is short-listed | ∀x Player(x) ∧ Trained(x) → ShortListed(x) |

**Rules of thumb:** ∀ goes with **→** ("all P are Q": ∀x P(x) → Q(x)); ∃ goes with **∧** ("some P are Q": ∃x P(x) ∧ Q(x)). Writing ∃x Player(x) → Lazy(x) is a common mistake (it is true as soon as anything is not a player).
""", tags="first order logic fol predicate translation quantifiers"),

Q("c4-fol-prolog", 4, "FOL and Prolog",
  "Represent using FOPL and rewrite as Prolog: (i) Apples are food. (ii) Alice likes all kinds of food. (iii) Bob eats peanuts and is still alive. (iv) Some kids are stubborn. (v) Everyone is younger than his father. (vi) You can fool all of the people all of the time. (vii) All black mushrooms are poisonous.",
  [("S24p", "2b", 7), ("S23p", "2b", 7)],
  """
| # | FOPL | Prolog |
|---|---|---|
| i | ∀x Apple(x) → Food(x) | `food(X) :- apple(X).` |
| ii | ∀x Food(x) → Likes(Alice, x) | `likes(alice, X) :- food(X).` |
| iii | Eats(Bob, Peanuts) ∧ Alive(Bob) | `eats(bob, peanuts).` `alive(bob).` |
| iv | ∃x Kid(x) ∧ Stubborn(x) | `kid(k1).` `stubborn(k1).` (Skolem constant: Prolog has no ∃) |
| v | ∀x ∀y Father(y, x) → Younger(x, y) | `younger(X, Y) :- father(Y, X).` |
| vi | ∀x ∀t Person(x) ∧ Time(t) → CanFool(You, x, t) | `canfool(you, X, T) :- person(X), time(T).` |
| vii | ∀x Mushroom(x) ∧ Black(x) → Poisonous(x) | `poisonous(X) :- mushroom(X), black(X).` |

**Notes:** Prolog clauses are Horn clauses: `head :- body.` means body → head; variables start with capitals and are universally quantified; constants are lower-case. Existentials are replaced by Skolem constants (k1).
""", tags="fopl prolog horn clause translation alice food mushrooms"),

Q("c4-fol-students", 4, "FOL translation",
  "Represent in predicate logic: (i) All students are programmers. (ii) No student buys an expensive book. (iii) Not all students like every lecture. (iv) Everyone is a friend of someone. (v) Ram is the father of Luv and Kush. (vi) Nima has at least one sister. (vii) Not all black mushrooms are poisonous.",
  [("F23p", "2b", 7)],
  """
| # | Sentence | FOL |
|---|---|---|
| i | All students are programmers | ∀x Student(x) → Programmer(x) |
| ii | No student buys an expensive book | ¬∃x ∃y Student(x) ∧ Book(y) ∧ Expensive(y) ∧ Buys(x, y) ≡ ∀x ∀y Student(x) ∧ Book(y) ∧ Expensive(y) → ¬Buys(x, y) |
| iii | Not all students like every lecture | ¬∀x [Student(x) → ∀y (Lecture(y) → Likes(x, y))] ≡ ∃x ∃y Student(x) ∧ Lecture(y) ∧ ¬Likes(x, y) |
| iv | Everyone is a friend of someone | ∀x ∃y Friend(x, y) |
| v | Ram is the father of Luv and Kush | Father(Ram, Luv) ∧ Father(Ram, Kush) |
| vi | Nima has at least one sister | ∃x Sister(x, Nima) |
| vii | Not all black mushrooms are poisonous | ¬∀x [Mushroom(x) ∧ Black(x) → Poisonous(x)] ≡ ∃x Mushroom(x) ∧ Black(x) ∧ ¬Poisonous(x) |

**Watch the order of quantifiers:** ∀x ∃y Friend(x, y) (each person has some friend) differs from ∃y ∀x Friend(x, y) (one person is everyone's friend).
""", tags="fol predicate logic students programmers quantifier negation"),

Q("c4-restaurant", 4, "Propositional logic: equivalence",
  "Two restaurants advertise: 'Good food is not cheap' and 'Cheap food is not good'. Use propositional logic to check whether they say the same thing.",
  [("F24p", "3a", 7)],
  """
Let **G** = the food is good, **C** = the food is cheap.
- Restaurant 1: "Good food is not cheap": **G → ¬C**
- Restaurant 2: "Cheap food is not good": **C → ¬G**

**Algebraically**
G → ¬C ≡ ¬G ∨ ¬C (implication elimination)
C → ¬G ≡ ¬C ∨ ¬G ≡ ¬G ∨ ¬C (commutativity)
Both reduce to ¬(G ∧ C): "food is never both good and cheap". (C → ¬G is also the **contrapositive** of G → ¬C.)

**Truth table**

| G | C | ¬C | ¬G | G → ¬C | C → ¬G |
|---|---|---|---|---|---|
| T | T | F | F | F | F |
| T | F | T | F | T | T |
| F | T | F | T | T | T |
| F | F | T | T | T | T |

The last two columns are identical in every row, so the statements are **logically equivalent — both restaurants are saying the same thing**.
""", tags="propositional logic equivalence truth table contrapositive good food cheap"),

Q("c4-email", 4, "Propositional logic: derivation",
  "'If you send me an e-mail message then I will finish writing the program', 'If you do not send me an e-mail message then I will go to sleep early', 'If I go to sleep early then I will wake up feeling refreshed'. Using propositional logic, derive 'If I do not finish writing the program then I will wake up feeling refreshed'.",
  [("S24p", "3a", 7), ("S23p", "3a", 7)],
  """
**Propositions:** E = you send me an e-mail; P = I finish writing the program; S = I go to sleep early; R = I wake up refreshed.

**Premises:** (1) E → P, (2) ¬E → S, (3) S → R. **Goal:** ¬P → R.

**Derivation (rules of inference)**

| Step | Statement | Reason |
|---|---|---|
| 1 | E → P | premise |
| 2 | ¬P → ¬E | contrapositive of 1 |
| 3 | ¬E → S | premise |
| 4 | ¬P → S | hypothetical syllogism (2, 3) |
| 5 | S → R | premise |
| 6 | **¬P → R** | hypothetical syllogism (4, 5) |

**By resolution:** clauses ¬E ∨ P, E ∨ S, ¬S ∨ R; negated goal ¬(¬P → R) ≡ ¬P ∧ ¬R gives clauses ¬P and ¬R.
¬E ∨ P with ¬P → ¬E; with E ∨ S → S; with ¬S ∨ R → R; with ¬R → **□**. The conclusion is valid.
""", tags="propositional logic hypothetical syllogism email program sleep refreshed"),

Q("c4-procedural-declarative", 4, "Procedural vs declarative knowledge",
  "Differentiate between procedural and declarative knowledge with examples. List some knowledge elicitation techniques.",
  [("S26p", "5b", 7), ("F23p", "6a", 7)],
  """
| Basis | Declarative knowledge | Procedural knowledge |
|---|---|---|
| Meaning | Knowing **what** — facts and relations | Knowing **how** — methods and procedures |
| Form | Facts, rules, logic sentences, semantic nets | Algorithms, programs, production sequences |
| Example | "Kathmandu is the capital of Nepal"; ∀x Human(x) → Mortal(x) | How to ride a bicycle; steps to compute a square root; how to debug a laptop that will not boot |
| Use | Easy to state, inspect, reason about and change | Efficient to execute, hard to explain or inspect |
| Representation in AI | Knowledge base + general inference engine | Code / procedures attached to frames |

**Knowledge elicitation techniques** (getting knowledge from experts)
1. Structured and unstructured **interviews**.
2. **Protocol analysis** — the expert thinks aloud while solving a case.
3. **Observation** of the expert at work.
4. **Case studies / critical incidents** — discuss past cases.
5. **Questionnaires and surveys.**
6. **Repertory grid, card sorting, concept mapping.**
7. **Document analysis** — manuals, reports, logs.
8. **Machine learning / induction** from example data.
""", tags="procedural declarative knowledge elicitation techniques"),

Q("c4-resolution-note", 4, "Short note",
  "Short note: resolution in predicate logic.",
  [("F24", "7c", 5)],
  """
**Resolution** proves a goal by refutation.
1. Convert all sentences to FOL.
2. Convert to **clause form (CNF):** eliminate →, move ¬ inwards, standardise variables, **Skolemise** existentials, drop ∀, distribute ∨ over ∧.
3. Add the **negated goal** as a clause.
4. Repeatedly resolve pairs of clauses that contain complementary literals after **unification** (most general unifier, e.g. {x/Socrates}).
5. If the **empty clause □** is derived, the goal is proved.

**Example:** ¬Human(x) ∨ Mortal(x), Human(Socrates), ¬Mortal(Socrates) → ¬Human(Socrates) → □.

**Properties:** sound and refutation-complete; used in theorem provers and Prolog (SLD resolution with Horn clauses).
""", tags="resolution predicate logic cnf unification skolem"),

Q("c4-predicate-note", 4, "Short note",
  "Short note: predicate logic.",
  [("Xp", "7a", 5)],
  """
**First-order predicate logic (FOL)** extends propositional logic with
- **Constants** (Ram, Kathmandu), **variables** (x, y), **functions** (FatherOf(x)),
- **Predicates** expressing properties and relations (Student(x), Loves(x, y)),
- **Quantifiers:** universal ∀ ("for all") and existential ∃ ("there exists"),
- **Connectives** ¬, ∧, ∨, →, ↔ and equality.

**Example:** "Every student who studies passes": ∀x Student(x) ∧ Studies(x) → Passes(x).

**Advantages over propositional logic:** represents objects and relations, generalises with variables, compact. **Inference:** universal/existential instantiation, generalised modus ponens, forward and backward chaining, resolution. **Limits:** semi-decidable; poor at uncertainty and defaults.
""", tags="predicate logic fol quantifiers"),

# =============================================================================
# CHAPTER 5
# =============================================================================
Q("c5-architecture", 5, "Expert system architecture",
  "Explain the architecture of an expert system and discuss its applications (also: explain knowledge acquisition and the inference mechanism used).",
  [("F25", "3b", 8), ("Xp", "6a", 8)],
  """
An **expert system** is a program that solves problems in a narrow domain at the level of a human expert, using a knowledge base of expert knowledge and an inference engine.

**Architecture**
```
 User ⇄ User interface ⇄ Inference engine ⇄ Knowledge base (rules, facts)
                      │          │
              Explanation    Working memory (case facts)
              facility           ▲
                         Knowledge-acquisition facility ⇄ Knowledge engineer ⇄ Domain expert
```

| Component | Role |
|---|---|
| **Knowledge base** | Domain knowledge: facts and IF–THEN rules (often with certainty factors) |
| **Working memory** | Facts of the current case (symptoms entered, conclusions so far) |
| **Inference engine** | Applies rules to facts: **forward chaining** (data-driven) or **backward chaining** (goal-driven); conflict resolution |
| **User interface** | Asks questions, shows conclusions in natural language or menus |
| **Explanation facility** | Answers **WHY** (a question is asked) and **HOW** (a conclusion was reached) |
| **Knowledge-acquisition facility** | Tools for the knowledge engineer to add and edit rules |

**Knowledge acquisition:** the knowledge engineer elicits knowledge from experts (interviews, protocol analysis, case studies), structures it and encodes it as rules — the main bottleneck of expert-system development.

**Applications:** medical diagnosis (**MYCIN** — blood infections), configuration (**XCON/R1** — DEC computers), geology (**PROSPECTOR**), chemistry (**DENDRAL**), loan approval and fraud detection, IT help desks and troubleshooting, agriculture (crop-disease advice), legal advice, equipment fault diagnosis.

**Advantages:** consistent, available 24/7, preserves expertise, explains its reasoning. **Limitations:** narrow domain, no common sense, costly knowledge acquisition and maintenance.
""", tags="expert system architecture knowledge base inference engine explanation facility applications mycin"),

Q("c5-chaining", 5, "Forward and backward chaining",
  "Explain the two inference mechanisms, forward chaining and backward chaining, with suitable examples (compare their working principles with diagrams).",
  [("S25", "3b", 8), ("Xp", "4b", 7), ("S24p", "7a", 5), ("F23p", "7c", 5)],
  """
**Knowledge base (example: identify an animal)**
- R1: IF croaks AND eats flies THEN frog
- R2: IF chirps AND sings THEN canary
- R3: IF frog THEN green
- R4: IF canary THEN yellow
Facts: Fritz **croaks** and **eats flies**.

**Forward chaining (data-driven):** start from known facts; fire every rule whose conditions are satisfied; add conclusions to working memory; repeat until the goal appears or nothing new can be added.
Facts {croaks, eats flies} → R1 fires → **frog** → R3 fires → **green**. Conclusion: Fritz is green.

**Backward chaining (goal-driven):** start from a hypothesis (goal); find rules that conclude it; their conditions become sub-goals; prove them recursively from facts or by asking the user.
Goal "Fritz is green?" → R3 needs *frog* → R1 needs *croaks* ✓ and *eats flies* ✓ → frog proved → green proved.

```
Forward:  facts ──► rules ──► new facts ──► … ──► goal
Backward: goal ──► rules that conclude it ──► sub-goals ──► … ──► facts
```

| Basis | Forward chaining | Backward chaining |
|---|---|---|
| Direction | Facts → conclusions (bottom-up) | Goal → facts (top-down) |
| Driven by | Data | Goal / hypothesis |
| Search | Breadth-first-like | Depth-first-like |
| Efficiency | May derive many irrelevant facts | Explores only rules relevant to the goal |
| Best when | Many possible conclusions from few facts; monitoring, planning, configuration | Few hypotheses to check; diagnosis |
| Examples | XCON/R1, CLIPS production systems | MYCIN, Prolog |

**Explanation:** backward chaining naturally answers WHY (which goal needs this fact); forward chaining answers HOW (which rules fired).
""", tags="forward chaining backward chaining inference data driven goal driven"),

Q("c5-knowledge-acquisition", 5, "Knowledge acquisition & the knowledge engineer",
  "Define knowledge acquisition. What is the role of the knowledge engineer in knowledge acquisition for an expert system? Explain the knowledge-elicitation process. (Also: why is an expert system needed? Explain any two knowledge-acquisition methods.)",
  [("F24", "3b", 8), ("F24p", "6a", 7), ("S23p", "6a", 7), ("S24p", "6b", 8)],
  """
**Knowledge acquisition (KA)** is the process of extracting, structuring and organising knowledge from human experts and other sources (books, databases, cases) and transferring it into the knowledge base. It is the **bottleneck** of expert-system development.

**Why expert systems are needed:** experts are scarce, expensive and retire; their knowledge can be preserved and distributed; decisions become consistent, fast and available 24/7; non-experts and trainees get explained advice.

**Role of the knowledge engineer** — the bridge between the domain expert and the system:
1. **Identify** the problem, scope and sources of knowledge; choose the experts.
2. **Elicit** knowledge through interviews, observation, protocols and cases.
3. **Conceptualise** — find key concepts, relations, rules and strategies.
4. **Formalise / represent** — choose the representation (rules, frames, certainty factors) and tools/shells.
5. **Implement** the knowledge base and test it with the expert on real cases.
6. **Validate and refine** — correct missing or conflicting rules; maintain the system.

**Knowledge-elicitation process (stages):** identification → conceptualisation → formalisation → implementation → testing (Buchanan's model), iterated with the expert.

**Knowledge-acquisition methods**
1. **Interviews** — unstructured (free discussion) and structured (planned questions); simple and flexible but slow and depend on the expert's ability to verbalise.
2. **Protocol analysis** — the expert solves real cases while **thinking aloud**; recordings are analysed into rules; captures actual reasoning.
3. **Observation** of the expert on the job.
4. **Case-based / critical incident** analysis.
5. **Repertory grid and card sorting** — reveal how the expert distinguishes concepts.
6. **Automated / machine learning** — induce rules from examples (decision trees).

**Difficulties:** experts find it hard to articulate tacit knowledge, may disagree, have limited time; knowledge changes over time.
""", tags="knowledge acquisition knowledge engineer elicitation interview protocol analysis expert system"),

Q("c5-cbr", 5, "Case-based reasoning",
  "Explain the concept of case-based reasoning (CBR). How is it different from rule-based reasoning?",
  [("Xp", "2b", 7), ("S23p", "7c", 5)],
  """
**Case-based reasoning** solves a new problem by recalling a **similar past case** and adapting its solution — the way a doctor recalls a similar patient or a lawyer cites precedent.

**The 4R cycle**
1. **Retrieve** the most similar case(s) from the case library (similarity / nearest neighbour on features).
2. **Reuse** — apply or **adapt** its solution to the new problem.
3. **Revise** — test the solution; repair it if it fails.
4. **Retain** — store the new case with its outcome so the system learns.

**Example:** a help desk receives "laptop shuts down when gaming". The most similar stored case ("shuts down under load — fan clogged, cleaned fan") is retrieved and reused; the outcome is stored.

| Basis | Case-based reasoning | Rule-based reasoning |
|---|---|---|
| Knowledge | Concrete past cases | General IF–THEN rules |
| Acquisition | Easier: record cases | Hard: experts must state rules |
| Learning | Automatic — retain new cases | Manual rule editing |
| Weak-theory domains | Works well | Struggles |
| Explanation | "Because it resembles case X" | Rule trace (WHY / HOW) |
| Problems | Similarity measure, adaptation, large case base | Brittle outside rules, rule conflicts |
| Examples | Help desks, legal, design, medicine | MYCIN, XCON |
""", tags="case based reasoning cbr retrieve reuse revise retain rule based"),

Q("c5-mycin", 5, "Short note",
  "Short note: MYCIN.",
  [("F24p", "7a", 5)],
  """
**MYCIN** (Stanford, 1970s; Shortliffe) is a classic **rule-based expert system** for diagnosing **bacterial blood infections** (bacteraemia, meningitis) and recommending **antibiotics** and doses.

- About **450–600 IF–THEN rules**, e.g. IF the stain is gram-positive AND the morphology is coccus AND growth is in chains THEN the organism is streptococcus (CF 0.7).
- **Backward chaining** (goal-driven) from hypotheses about the organism; asks the physician for missing data.
- **Certainty factors** (−1 to +1) handle uncertainty; combined e.g. CF = CF₁ + CF₂(1 − CF₁) for two positive rules.
- **Explanation facility:** answers WHY and HOW questions.
- Performance about as good as infectious-disease specialists in evaluations, but never used clinically (legal/ethical issues, integration).
- Its domain-independent part became **EMYCIN**, an early **expert-system shell**.
""", tags="mycin expert system certainty factor backward chaining emycin"),

# =============================================================================
# CHAPTER 6
# =============================================================================
Q("c6-ml-types", 6, "Machine learning and its types",
  "What is machine learning (how do machines learn)? Compare and contrast supervised, unsupervised and reinforcement learning with key characteristics, use cases and examples.",
  [("F25", "4a", 7), ("F24", "4a", 7), ("S24p", "4a", 8)],
  """
**Machine learning** is the field of AI in which systems **learn from data/experience** instead of being explicitly programmed. Mitchell: a program learns from experience E for tasks T and performance measure P if its performance at T, measured by P, improves with E.

**How machines learn:** collect data → choose features and a model with parameters → define a loss → **optimise** the parameters to reduce the loss on training data (e.g. gradient descent) → evaluate on unseen data → deploy and monitor.

| Characteristic | Supervised | Unsupervised | Reinforcement |
|---|---|---|---|
| Data | Labelled (x, y) pairs | Unlabelled x | Interaction: states, actions, rewards |
| Goal | Learn mapping x → y | Discover structure / groups | Learn a policy maximising cumulative reward |
| Feedback | Correct answer for every example | None | Delayed scalar reward |
| Tasks | Classification, regression | Clustering, dimensionality reduction, association, anomaly detection | Control, games, robotics |
| Algorithms | Linear/logistic regression, decision trees, SVM, k-NN, neural networks | k-means, hierarchical clustering, PCA, Apriori, autoencoders | Q-learning, SARSA, DQN, policy gradients |
| Evaluation | Accuracy, precision/recall, MSE on test data | Cohesion/separation, silhouette | Average return |
| Examples | Spam filter, house-price prediction, disease diagnosis | Customer segmentation, news grouping, fraud anomalies | AlphaGo, self-driving policies, robot walking, recommendation |

**Contrast:** supervised needs costly labels but is precise; unsupervised needs no labels but results are harder to evaluate; reinforcement needs no labelled data but needs an environment, explores by trial and error and must solve the credit-assignment problem (which action earned the reward). Semi-supervised and self-supervised learning lie between supervised and unsupervised.
""", tags="machine learning supervised unsupervised reinforcement learning comparison"),

Q("c6-unsupervised", 6, "Unsupervised learning: how it is trained",
  "What is an unsupervised machine-learning model? How is it trained with data? Explain in detail.",
  [("F24p", "4b", 8)],
  """
An **unsupervised model** learns from **unlabelled** data: it finds structure — groups, low-dimensional representations, density, associations — without being told correct outputs.

**How it is trained:** define an **objective computed from the data alone** and optimise it iteratively.
- **Clustering (k-means):** minimise Σ ‖x − μ_cluster(x)‖².
  1. Choose k and initial centroids.
  2. **Assign** each point to the nearest centroid.
  3. **Update** each centroid to the mean of its points.
  4. Repeat until assignments stop changing.
- **Dimensionality reduction (PCA):** find directions of maximum variance (eigenvectors of the covariance matrix); keep the top ones.
- **Autoencoders:** a neural network trained to reconstruct its input through a narrow bottleneck; loss = reconstruction error.
- **Association rules (Apriori):** find frequent item sets with support ≥ threshold, then rules with confidence ≥ threshold.

**Worked k-means (k = 2):** points T1(1,1), T2(2,1), T3(1,3), T4(5,4), T5(6,5), T6(4,6); start C1 = (1,1), C2 = (2,1).
- Iteration 1: C1 ← {T1, T3}, C2 ← {T2, T4, T5, T6}; new centres (1, 2) and (4.25, 4).
- Iteration 2: C1 ← {T1, T2, T3}, C2 ← {T4, T5, T6}; centres (1.33, 1.67) and (5, 5).
- Iteration 3: no change → converged.

**Applications:** customer segmentation, topic discovery in documents, anomaly/fraud detection, image compression, recommendation, pre-training (self-supervised) of deep networks.
""", tags="unsupervised learning k-means clustering pca autoencoder training"),

Q("c6-architectures", 6, "Neural network architectures",
  "Briefly discuss neural network architectures: feedforward, convolutional and recurrent.",
  [("F25", "4b", 8)],
  """
**Feedforward neural network (MLP)**
- Layers: input → one or more hidden → output; every neuron connects to all neurons of the next layer; **no cycles** — information flows one way.
- Each neuron: a = φ(Σwx + b). Trained with backpropagation.
- Use: tabular data, classification and regression (credit scoring, bug prediction).

**Convolutional neural network (CNN)**
- Designed for **grid data** (images). Layers: convolution (learned k×k filters slide over the input, sharing weights) → ReLU → pooling (downsampling) → … → flatten → fully connected → softmax.
- Local connectivity + weight sharing → few parameters, translation invariance, feature hierarchy (edges → shapes → objects).
- Use: image classification, object detection, face recognition, medical imaging.

**Recurrent neural network (RNN)**
- For **sequences**: a hidden state carries memory: hₜ = tanh(W_xh·xₜ + W_hh·hₜ₋₁ + b); the same weights are reused at every time step; trained by backpropagation through time.
- Plain RNNs suffer vanishing gradients; **LSTM** and **GRU** add gates for long-term memory.
- Use: language modelling, speech, translation, time-series forecasting.

| | Feedforward | Convolutional | Recurrent |
|---|---|---|---|
| Data | Fixed-size vectors | Grids (images) | Sequences |
| Connections | Dense, one direction | Local, shared filters | Loops through time |
| Memory | None | None (receptive field) | Hidden state |
| Example | MLP classifier | ResNet, YOLO | LSTM, GRU |
""", tags="feedforward convolutional recurrent neural network architectures mlp cnn rnn"),

Q("c6-confusion-3class", 6, "Confusion matrix numerical",
  "A three-class classifier (A, B, C) tested on '600' samples gives the confusion matrix (rows actual, columns predicted): A: 150, 25, 15; B: 20, 130, 30; C: 10, 35, 155. (i) Overall accuracy. (ii) Precision, recall and F1 for each class. (iii) Which class is worst, with justification?",
  [("F25", "5a", 8)],
  """
**Totals:** row (actual) totals A 190, B 180, C 200; column (predicted) totals A 180, B 190, C 200. The cells sum to **570** (not 600 as printed) — state this and use 570.

**(i) Accuracy** = (150 + 130 + 155)/570 = 435/570 = **0.763 (76.3 %)**

**(ii) Per-class metrics** (precision = TP / column total, recall = TP / row total)

| Class | TP | FP | FN | Precision | Recall | F1 = 2PR/(P+R) |
|---|---|---|---|---|---|---|
| A | 150 | 30 | 40 | 150/180 = 0.833 | 150/190 = 0.789 | 0.811 |
| B | 130 | 60 | 50 | 130/190 = 0.684 | 130/180 = 0.722 | 0.703 |
| C | 155 | 45 | 45 | 155/200 = 0.775 | 155/200 = 0.775 | 0.775 |

Macro-average: precision 0.764, recall 0.762, F1 0.763.

**(iii) Worst class: B** — lowest precision (0.684), lowest recall (0.722) and lowest F1 (0.703). 60 images of other classes were wrongly labelled B (25 A, 35 C) and 50 B images were missed (20 → A, 30 → C). The main confusion is between **B and C** (35 + 30 = 65 errors).
""", tags="confusion matrix precision recall f1 accuracy multiclass numerical"),

Q("c6-overfitting", 6, "Overfitting, underfitting and regularisation",
  "Discuss overfitting and underfitting. Explain how regularisation techniques like L1, L2, dropout and batch normalisation help. (Older variant: explain the use of the elastic-net model to reduce overfitting.)",
  [("F25", "5a-or", 8), ("S26p", "5a", 8)],
  """
**Overfitting:** the model learns the training data **including its noise**; training error is very low but validation/test error is high (high variance). Causes: too complex a model, too little data, too many epochs. Sign: training loss ↓ while validation loss ↑.

**Underfitting:** the model is too simple to capture the pattern; both training and test errors are high (high bias). Causes: too few parameters, too few epochs, poor features, too much regularisation.

```
error │\\  validation
      │ \\        ____/
      │  \\______/   ← best capacity (sweet spot)
      │   \\_______ training
      └──────────────── model complexity / epochs
        underfit        overfit
```

**Regularisation techniques**
1. **L1 (lasso):** L = L₀ + λΣ|wᵢ|. Constant pull toward zero → many weights exactly 0 → sparse model, feature selection.
2. **L2 (ridge / weight decay):** L = L₀ + λΣwᵢ². Shrinks large weights → smoother function; update w ← w(1 − 2ηλ) − η∂L₀/∂w.
3. **Elastic net:** L = L₀ + λ₁Σ|wᵢ| + λ₂Σwᵢ² — combines L1's sparsity with L2's stability; good with many correlated features, reduces overfitting while selecting features.
4. **Dropout:** during training randomly switch off neurons with probability p (scale the rest by 1/(1 − p)); no neuron can rely on others → robust, redundant features; like averaging many sub-networks. All neurons used at test time.
5. **Batch normalisation:** normalise each layer's inputs over the mini-batch, x̂ = (x − μ)/√(σ² + ε), then y = γx̂ + β. Stabilises and speeds training, allows higher learning rates; mini-batch noise gives a mild regularising effect.
6. Others: **early stopping**, data augmentation, more data, smaller model, cross-validation for choosing λ.

**Fixing underfitting:** larger model, more features, longer training, less regularisation.
""", tags="overfitting underfitting regularisation l1 l2 dropout batch normalization elastic net bias variance"),

Q("c6-bnn-ann", 6, "Biological inspiration: BNN vs ANN",
  "How is an artificial neuron inspired by the biological neuron? Explain how ANNs are inspired by biological neural networks, highlighting key similarities and differences. (Short note: synapse.)",
  [("F24", "4b", 8), ("S24p", "5a", 7), ("F23p", "5a", 7), ("F25", "7b", 5)],
  """
**Biological neuron:** **dendrites** receive signals from other neurons; the **soma** (cell body) integrates them; if the combined potential exceeds a **threshold**, the neuron **fires** an impulse along the **axon**; axon terminals pass the signal through **synapses** to other neurons.

**Synapse (short note):** the junction between the axon terminal of one neuron and the dendrite of another. An electrical impulse releases **neurotransmitters** across the synaptic gap; synapses are **excitatory** or **inhibitory**, and their **strength changes with use** (synaptic plasticity, Hebb's rule "cells that fire together wire together") — the biological basis of learning and memory, modelled by weights in an ANN.

**Artificial neuron (McCulloch–Pitts / perceptron):** inputs x₁…xₙ, weights w₁…wₙ, bias b; output a = φ(Σwᵢxᵢ + b).

| Biological | Artificial |
|---|---|
| Dendrites | Inputs xᵢ |
| Synaptic strength | Weights wᵢ |
| Soma (summation) | Weighted sum Σwᵢxᵢ + b |
| Threshold / firing | Activation function φ |
| Axon | Output |
| Plasticity | Learning: weight updates |

**Similarities:** many simple units connected in networks; weighted connections (excitatory/inhibitory ≈ positive/negative weights); threshold-like activation; learning by changing connection strengths; parallel distributed processing; fault tolerance.

**Differences**

| | BNN | ANN |
|---|---|---|
| Size | ~86 billion neurons, ~10¹⁴–10¹⁵ synapses | Thousands to billions of parameters |
| Speed | Milliseconds per spike | Nanoseconds per operation |
| Processing | Massively parallel, asynchronous | Mostly layer-by-layer on GPUs |
| Signal | Spikes over time | Real numbers |
| Learning | Local plasticity (Hebbian), lifelong | Backpropagation, mostly offline training |
| Energy | About 20 W | Kilowatts to megawatts |
| Fault tolerance | Very high | Limited |
""", tags="biological neuron artificial neuron synapse dendrite axon bnn ann similarities differences"),

Q("c6-backprop", 6, "Feedforward network & backpropagation",
  "What is a feedforward neural network? Explain backpropagation in training a neural network in detail with an example. (Also: what is the use of the backpropagation algorithm; explain its steps. / Explain the architecture and working of a neural network: the role of perceptrons and backpropagation.)",
  [("F24", "5a", 7), ("S24p", "6a", 7), ("Xp", "3b", 7)],
  """
**Feedforward neural network:** neurons arranged in layers (input → hidden → output), every connection pointing forward, no cycles. Each neuron computes a = φ(Σwx + b). A single **perceptron** draws one linear boundary; stacking layers (MLP) lets the network learn non-linear functions such as XOR.

**Use of backpropagation:** efficiently compute the gradient ∂L/∂w of the loss for **every weight** using the chain rule, so gradient descent can train multi-layer networks.

**Steps**
1. Initialise weights with small random values.
2. **Forward pass:** compute every layer's z and activation up to the output y.
3. **Loss:** e.g. L = ½(t − y)².
4. **Output error:** δ_o = (y − t)·φ′(z_o) (sigmoid: φ′ = y(1 − y)).
5. **Backward pass:** hidden errors δ_h = (Σ δ_next·w)·φ′(z_h).
6. **Gradients:** ∂L/∂w = δ(receiving neuron) × activation(sending neuron).
7. **Update:** w ← w − η·∂L/∂w (after all δ are computed).
8. Repeat for all examples over many epochs until the loss is small.

**Worked example** — 2–2–1 network, sigmoid, x = (1, 0), t = 1, η = 0.5; hidden weights w₁₁ = 0.2, w₂₁ = 0.4, b₁ = 0.1; w₁₂ = −0.3, w₂₂ = 0.1, b₂ = 0.1; output v₁ = 0.5, v₂ = −0.4, c = 0.2.
- Forward: z₁ = 0.3 → h₁ = 0.5744; z₂ = −0.2 → h₂ = 0.4502; z_o = 0.3072 → **y = 0.5762**; L = 0.0898.
- δ_o = (0.5762 − 1)(0.5762)(0.4238) = −0.1035.
- δ₁ = −0.1035 × 0.5 × 0.5744 × 0.4256 = −0.0126; δ₂ = −0.1035 × (−0.4) × 0.4502 × 0.5498 = +0.0102.
- Updates: v₁ = 0.5 − 0.5(−0.1035 × 0.5744) = 0.5297; v₂ = −0.3767; c = 0.2517; w₁₁ = 0.2063; b₁ = 0.1063; w₁₂ = −0.3051; b₂ = 0.0949 (w₂₁, w₂₂ unchanged because x₂ = 0).
- New forward pass: y = 0.5961, L = 0.0816 — the error decreased.
""", tags="feedforward backpropagation chain rule gradient descent training worked example delta"),

Q("c6-evaluation", 6, "Model evaluation methods",
  "How is the performance of a machine-learning model evaluated? Describe any two evaluation methods in detail.",
  [("F24", "5b", 8)],
  """
Performance is measured on data **not used for training** with metrics that match the task.

**Method 1 — Hold-out and k-fold cross-validation (how data is split)**
- **Hold-out:** split into training (≈ 70 %), validation (≈ 15 %) and test (≈ 15 %); train, tune on validation, report on test once.
- **k-fold cross-validation:** split into k folds; train k times, each time testing on a different fold; report mean ± standard deviation. Uses all data for both training and testing, reduces the luck of a single split. Stratified k-fold keeps class proportions; leave-one-out uses k = N.

**Method 2 — Confusion matrix and derived metrics (classification)**

| | Predicted + | Predicted − |
|---|---|---|
| Actual + | TP | FN |
| Actual − | FP | TN |

- Accuracy = (TP + TN)/N — misleading for imbalanced classes.
- Precision = TP/(TP + FP) — how many predicted positives are correct.
- Recall (sensitivity) = TP/(TP + FN) — how many actual positives are found.
- F1 = 2PR/(P + R); specificity = TN/(TN + FP); ROC curve and AUC across thresholds.
- Example: TP 18, FN 6, FP 10, TN 166 → accuracy 0.92, precision 0.643, recall 0.75, F1 0.692.

**Regression metrics:** MAE, MSE, RMSE, R².

Always compare with a simple baseline and check for overfitting (training vs validation score).
""", tags="evaluation cross validation k-fold confusion matrix precision recall f1 accuracy roc"),

Q("c6-loss", 6, "Purpose of the loss function",
  "What is the purpose of a loss function in training a neural network? How does it influence the optimisation process during backpropagation? Explain with an example.",
  [("F24", "5b-or", 8)],
  """
A **loss function** L(ŷ, y) measures how far the network's prediction ŷ is from the target y as a single non-negative number. Training = finding weights that **minimise the average loss**.

**Purpose**
1. **Measures error** on each example and over the dataset (monitored as training/validation curves).
2. **Defines the objective** — what "good" means (squared error, probability of the correct class, costs of different errors).
3. **Provides the gradient:** backpropagation starts from ∂L/∂ŷ; every weight's gradient is this seed multiplied through the chain rule. The optimiser then updates w ← w − η∂L/∂w.

**Common losses**
- **MSE** = (1/n)Σ(y − ŷ)² — regression; large errors penalised quadratically.
- **Binary cross-entropy** = −[y log ŷ + (1 − y) log(1 − ŷ)] — binary classification with sigmoid.
- **Categorical cross-entropy** = −Σ yₖ log ŷₖ — multi-class with softmax.

**Influence on optimisation — example:** target y = 1, sigmoid output ŷ = 0.01 (confidently wrong).
- MSE ½(y − ŷ)²: loss 0.49; gradient w.r.t. z = (ŷ − y)·ŷ(1 − ŷ) = −0.0098 → **tiny update**: the sigmoid is saturated.
- Cross-entropy: loss −ln 0.01 = 4.61; gradient w.r.t. z = ŷ − y = −0.99 → **strong update**.
So the choice of loss changes how fast and how well the network learns; for classification, cross-entropy avoids the vanishing gradient of MSE + sigmoid.

**Also:** the loss surface's shape (convex or not, flat regions) determines whether gradient descent converges; regularisation terms (λΣw²) added to the loss shape the solution.
""", tags="loss function mse cross entropy gradient backpropagation optimisation purpose"),

Q("c6-learning-process", 6, "Learning process in ANN",
  "Describe the learning process in artificial neural networks with an example.",
  [("S25", "4a", 7)],
  """
Learning in an ANN = **adjusting weights and biases** so that the network's outputs match the desired outputs, using experience (training data).

**The learning cycle (supervised)**
1. **Initialise** weights and biases randomly (small values).
2. **Forward propagation:** present an input, compute each neuron's output a = φ(Σwx + b) layer by layer.
3. **Compute the error / loss** between output and target (MSE, cross-entropy).
4. **Backward propagation:** compute the gradient of the loss for each weight (chain rule).
5. **Update weights** with a learning rule: w ← w − η∂L/∂w (gradient descent; or Adam).
6. **Repeat** for all training examples (one epoch) and for many epochs, until the error is acceptable; check validation data to avoid overfitting.

**Learning rules:** perceptron rule w ← w + η(t − y)x; delta (LMS) rule; backpropagation for multi-layer networks; Hebbian rule Δw = η·xᵢ·y (unsupervised); competitive learning (self-organising maps).

**Paradigms:** supervised (with targets), unsupervised (structure), reinforcement (reward).

**Example — perceptron learning AND** (w = (0.3, −0.1), b = −0.2, η = 0.1, ŷ = 1 if z ≥ 0): input (1, 0) gives z = 0.1 → ŷ = 1 but t = 0 → error −1 → w₁ = 0.2, b = −0.3; input (1, 1) gives z = −0.2 → ŷ = 0, t = 1 → w = (0.3, 0.0), b = −0.2; after three epochs the weights w = (0.2, 0.1), b = −0.3 classify all four inputs correctly — the network has **learned** AND.
""", tags="learning process ann weights training epochs learning rule"),

Q("c6-perceptron-and", 6, "Perceptron learning on AND",
  "What is a perceptron? Discuss and demonstrate the perceptron learning algorithm with the example of logical AND. (Short note: perceptron.)",
  [("S24p", "5b", 8), ("F23p", "5b", 8), ("S23p", "5b", 8), ("F25", "7a", 5)],
  """
A **perceptron** (Rosenblatt, 1958) is a single artificial neuron with a step activation: ŷ = 1 if Σwᵢxᵢ + b ≥ 0 else 0. It is a **linear binary classifier**: the decision boundary w₁x₁ + w₂x₂ + b = 0 is a straight line (hyperplane). It can learn any **linearly separable** function (AND, OR) but not XOR.

**Learning algorithm**
1. Initialise weights and bias (small values); choose learning rate η.
2. For each training example: compute z and ŷ.
3. Error e = t − ŷ.
4. Update: wᵢ ← wᵢ + η·e·xᵢ; b ← b + η·e (no change when e = 0).
5. Repeat epochs until an epoch has no errors (convergence theorem: guaranteed for separable data).

**AND example:** w₁ = 0.3, w₂ = −0.1, b = −0.2, η = 0.1.

| Epoch | x₁ x₂ | t | z | ŷ | e | w₁, w₂, b after |
|---|---|---|---|---|---|---|
| 1 | 0 0 | 0 | −0.2 | 0 | 0 | 0.3, −0.1, −0.2 |
| 1 | 0 1 | 0 | −0.3 | 0 | 0 | 0.3, −0.1, −0.2 |
| 1 | 1 0 | 0 | 0.1 | 1 | −1 | 0.2, −0.1, −0.3 |
| 1 | 1 1 | 1 | −0.2 | 0 | +1 | 0.3, 0.0, −0.2 |
| 2 | 0 0 | 0 | −0.2 | 0 | 0 | 0.3, 0.0, −0.2 |
| 2 | 0 1 | 0 | −0.2 | 0 | 0 | 0.3, 0.0, −0.2 |
| 2 | 1 0 | 0 | 0.1 | 1 | −1 | 0.2, 0.0, −0.3 |
| 2 | 1 1 | 1 | −0.1 | 0 | +1 | 0.3, 0.1, −0.2 |
| 3 | 0 0 | 0 | −0.2 | 0 | 0 | 0.3, 0.1, −0.2 |
| 3 | 0 1 | 0 | −0.1 | 0 | 0 | 0.3, 0.1, −0.2 |
| 3 | 1 0 | 0 | 0.1 | 1 | −1 | 0.2, 0.1, −0.3 |
| 3 | 1 1 | 1 | 0.0 | 1 | 0 | 0.2, 0.1, −0.3 |
| 4 | all | | −0.3, −0.2, −0.1, 0.0 | 0, 0, 0, 1 | 0 | **converged** |

**Final perceptron:** w₁ = 0.2, w₂ = 0.1, b = −0.3, i.e. output 1 only when 0.2x₁ + 0.1x₂ ≥ 0.3 → only (1, 1). Equivalent threshold form: θ = 0.3.

**Limitation:** XOR is not linearly separable — a single perceptron cannot learn it (Minsky & Papert, 1969); a multilayer perceptron with backpropagation can.
""", tags="perceptron learning algorithm and gate truth table linearly separable rosenblatt"),

Q("c6-neuron-output", 6, "Structure of an ANN; computing a neuron's output",
  "Describe the basic structure of an artificial neural network. Show how a neuron computes an output given its inputs, bias and activation function. (Also: how a simple network with input, weights, activation function and threshold works, with a diagram.)",
  [("F24p", "5a", 8), ("S23p", "5a", 7)],
  """
**Structure of an ANN**
- **Input layer:** receives the features (no computation).
- **Hidden layer(s):** neurons compute weighted sums and activations; they learn intermediate features.
- **Output layer:** produces the prediction (sigmoid for binary, softmax for multi-class, linear for regression).
- **Weights** on connections, a **bias** per neuron, and an **activation function**.

**A single neuron**
```
x₁ ──w₁──┐
x₂ ──w₂──┼──► Σ (+ b) ──► z ──► φ(z) ──► output a
x₃ ──w₃──┘
```
z = w₁x₁ + w₂x₂ + … + wₙxₙ + b, then a = φ(z).

**Worked example:** x = (1.0, 0.5), w = (0.8, −0.4), b = 0.1.
- z = 0.8 × 1.0 + (−0.4) × 0.5 + 0.1 = **0.7**
- Sigmoid: a = 1/(1 + e^(−0.7)) = 1/1.497 = **0.668**
- ReLU: a = max(0, 0.7) = **0.7**
- Step with threshold θ = 0.5: Σwx = 0.6 ≥ 0.5 → **1** (the bias is the negative threshold: b = −θ).

**Common activation functions:** step (0/1), sigmoid 1/(1 + e^(−z)) in (0, 1), tanh in (−1, 1), ReLU max(0, z), softmax for class probabilities.

**Role of bias:** shifts the decision boundary so the neuron can fire even when inputs are zero (or not fire when they are large).
""", tags="ann structure neuron output weighted sum bias activation threshold sigmoid"),

Q("c6-slp-mlp", 6, "Single-layer vs multi-layer feedforward network",
  "Compare a multi-layer feedforward neural network with a single-layer feedforward network. Describe the learning process in each with an example.",
  [("Xp", "5b", 7)],
  """
| Basis | Single-layer feedforward (perceptron) | Multi-layer feedforward (MLP) |
|---|---|---|
| Structure | Input layer connected directly to output layer | One or more hidden layers between input and output |
| Decision boundary | Linear only | Non-linear (any continuous function, universal approximation) |
| Problems solved | Linearly separable: AND, OR | Non-separable: XOR, image and speech recognition |
| Activation | Step / linear | Non-linear: sigmoid, tanh, ReLU |
| Learning rule | Perceptron rule or delta (LMS) rule: w ← w + η(t − y)x | Backpropagation + gradient descent |
| Training cost | Low | Higher; needs more data |

**Learning in a single-layer network:** compare output with target at the output neuron; update each weight in proportion to the error and its input. Example: learning AND (see the perceptron trace) — converges in a few epochs.

**Learning in an MLP:** forward pass through all layers → loss → backpropagate errors from the output layer to hidden layers with the chain rule (hidden neurons have no targets, so their error is derived from the next layer) → gradient-descent updates. Example: learning XOR with 2 inputs, 2 hidden neurons and 1 output — hidden neurons learn OR and NAND, the output combines them with AND.
""", tags="single layer multilayer perceptron comparison xor backpropagation"),

Q("c6-hopfield", 6, "Hopfield network",
  "What is a Hopfield network? Describe its architecture and functioning. How does it use content-addressable memory, and what are its applications?",
  [("Xp", "5a", 8), ("F24p", "5b", 7), ("S26p", "7b", 5)],
  """
A **Hopfield network** (John Hopfield, 1982) is a **recurrent, fully connected, single-layer** network of binary (+1/−1) neurons used as an **associative (content-addressable) memory**.

**Architecture**
- n neurons, each connected to every other; **no self-connections** (wᵢᵢ = 0).
- **Symmetric weights:** wᵢⱼ = wⱼᵢ.
- Every neuron is both input and output.

**Storing patterns (Hebbian learning):** for patterns x^p, wᵢⱼ = Σₚ xᵢᵖ xⱼᵖ (i ≠ j).

**Recall (functioning)**
1. Set the neurons to a noisy or partial pattern.
2. Update neurons (asynchronously): sᵢ ← sign(Σⱼ wᵢⱼ sⱼ).
3. Repeat until no neuron changes — the network settles in a **stable state**, the stored pattern closest to the input.

**Energy function:** E = −½ ΣᵢΣⱼ wᵢⱼ sᵢ sⱼ never increases with an update, so the network always converges to a local minimum of energy; stored patterns are these minima (**attractors**).

**Content-addressable memory:** memory is retrieved by **content**, not address — a part of a pattern (a corrupted image, a few letters of a word) recalls the whole.

**Capacity and limits:** about **0.14 n** patterns; spurious states (mixtures) and local minima.

**Applications:** pattern completion and noise removal (character or image restoration), associative memory, optimisation problems (travelling salesman), image segmentation.
""", syllabus="previous", tags="hopfield network associative content addressable memory energy recurrent"),

Q("c6-rbf", 6, "Radial basis function network",
  "What is a radial basis function (network)? Where is it used? Explain with an example.",
  [("S26p", "6b", 8), ("S24p", "7c", 5)],
  """
A **radial basis function (RBF)** is a function whose value depends only on the distance from a centre: the Gaussian φ(x) = exp(−‖x − c‖² / (2σ²)) is 1 at the centre and falls toward 0 far away.

**RBF network** — three layers:
1. **Input layer** passes x.
2. **Hidden layer** of RBF units, each with a centre cⱼ and width σⱼ: hⱼ = exp(−‖x − cⱼ‖²/2σⱼ²) — each unit responds to inputs **near its centre** (local).
3. **Output layer:** linear combination y = Σ wⱼhⱼ + b.

**Training (fast, two stages):** choose centres (k-means clustering of the inputs or random samples) and widths; then solve the output weights by linear least squares (or gradient descent).

**Example — XOR:** centres c₁ = (0, 0), c₂ = (1, 1). Inputs (0,0) and (1,1) give one high hidden activation each; (0,1) and (1,0) give medium values for both. In the hidden space the classes become **linearly separable**, so one linear output neuron computes XOR.

**Uses:** function approximation and interpolation, time-series prediction, classification, control systems, face and speech recognition.

**RBF vs MLP:** RBF hidden units are local and the network trains faster; MLP units are global and need fewer units in high dimensions.
""", syllabus="previous", tags="radial basis function rbf network gaussian centres xor"),

Q("c6-adaline", 6, "Short note",
  "Short note: Adaline network.",
  [("Xp", "7c", 5)],
  """
**ADALINE** (Adaptive Linear Neuron; Widrow & Hoff, 1960) is a single-layer neural network similar to the perceptron.

- Structure: inputs xᵢ, weights wᵢ, bias b, linear output z = Σwᵢxᵢ + b, followed by a threshold for the final class.
- **Learning uses the linear output z before the threshold** — the **delta / LMS (least mean squares) rule**: wᵢ ← wᵢ + η(t − z)xᵢ, minimising the mean squared error by gradient descent.
- Because the error is continuous, ADALINE keeps adjusting even when the class is correct, giving a better-placed boundary than the perceptron and converging even when data are not perfectly separable (to the minimum-MSE solution).
- **MADALINE** = many ADALINEs in layers.
- Applications: adaptive filters, echo and noise cancellation in telephone lines, signal prediction.
""", syllabus="previous", tags="adaline delta rule lms widrow hoff"),

# =============================================================================
# CHAPTER 7
# =============================================================================
Q("c7-cnn", 7, "CNN structure and components",
  "Explain the structure of a convolutional neural network (CNN) and describe the function of its key components: convolution, pooling and fully connected layers. Discuss applications of CNNs in image processing and computer vision with real-world examples.",
  [("F25", "5b", 7), ("F24", "6a", 5)],
  """
A **CNN** is a neural network for grid-like data (images) that replaces full connections with **convolutions**: local filters with **shared weights**.

**Structure**
```
Input 32×32×3 → [Conv 3×3×16 + ReLU] → [MaxPool 2×2] → [Conv 3×3×32 + ReLU] → [MaxPool 2×2]
             → Flatten (8×8×32 = 2048) → FC 128 + ReLU → FC 10 + Softmax → class probabilities
```
(feature extraction ← convolution/pooling blocks | classification ← fully connected layers)

**Convolution layer**
- k × k filters (kernels) slide over the input; at each position the dot product of filter and patch gives one output value → a **feature map** per filter.
- **Local connectivity** and **weight sharing** → few parameters and the same feature is detected anywhere (translation equivariance).
- Hyper-parameters: number of filters, size, **stride**, **padding**. Output size = ⌊(I + 2P − K)/S⌋ + 1. Parameters = filters × (K × K × C_in + 1).
- Early layers detect edges, later layers textures, parts and objects.
- Followed by a non-linear **activation (ReLU)**.

**Pooling layer**
- Downsamples each feature map: **max pooling** (keep the largest value of each 2×2 window) or average pooling.
- Reduces size and computation, gives tolerance to small shifts, **no learnable parameters**.

**Fully connected layer**
- Flattens the final feature maps and combines all features to classify; ends with **softmax** (multi-class) trained with cross-entropy.
- Dropout is often used here to limit overfitting.

**Applications (with examples)**
- **Image classification:** ImageNet (ResNet), plant-disease detection from leaf photos.
- **Object detection:** YOLO / Faster R-CNN in self-driving cars, traffic monitoring, surveillance.
- **Segmentation:** U-Net for tumours in MRI/CT; satellite land-use mapping.
- **Face recognition:** phone unlocking, attendance systems.
- **OCR:** reading number plates, handwritten digits (LeNet for cheques), Devanagari text.
- **Medical imaging:** diabetic retinopathy, pneumonia from chest X-rays.
- **Image processing:** denoising, super-resolution, style transfer.
""", tags="cnn convolutional neural network convolution pooling fully connected applications computer vision"),

Q("c7-rnn-lstm-gru", 7, "RNN, LSTM and GRU",
  "What is a recurrent neural network (RNN)? Describe its basic structure and functioning. How do LSTM networks and GRUs address the limitations of traditional RNNs?",
  [("F25", "6a", 8), ("F24", "6b", 10)],
  """
**RNN:** a neural network for **sequential data** (text, speech, time series) with a **loop**: the hidden state at time t depends on the current input and the previous hidden state, giving the network **memory**.

**Structure and functioning**
- hₜ = tanh(W_xh·xₜ + W_hh·hₜ₋₁ + b_h), ŷₜ = W_hy·hₜ + b_y.
- The **same weights** are used at every time step (parameter sharing over time).
- **Unrolled** over T steps it becomes a deep feedforward network; trained by **backpropagation through time (BPTT)**.
```
 x₁      x₂      x₃
 ↓       ↓       ↓
[h₁] → [h₂] → [h₃] → …
 ↓       ↓       ↓
 y₁      y₂      y₃
```
- Mappings: one-to-many (captioning), many-to-one (sentiment), many-to-many (translation, tagging).

**Limitations of plain RNNs**
1. **Vanishing gradients:** BPTT multiplies by W_hh and tanh′ (≤ 1) at every step; over many steps the gradient → 0, so long-range dependencies are not learned (short memory).
2. **Exploding gradients** when the factors exceed 1.
3. Every step overwrites the hidden state; slow sequential training.

**LSTM (Hochreiter & Schmidhuber, 1997)** adds a **cell state** cₜ and three **gates** (sigmoid, 0–1):
- forget fₜ = σ(W_f[hₜ₋₁, xₜ] + b_f) — what to erase;
- input iₜ = σ(W_i[hₜ₋₁, xₜ] + b_i) and candidate c̃ₜ = tanh(W_c[hₜ₋₁, xₜ] + b_c) — what to write;
- cₜ = fₜ ⊙ cₜ₋₁ + iₜ ⊙ c̃ₜ (**additive update**);
- output oₜ = σ(W_o[hₜ₋₁, xₜ] + b_o), hₜ = oₜ ⊙ tanh(cₜ).

**GRU (Cho et al., 2014)** — simpler: 2 gates, no separate cell state:
- update zₜ = σ(W_z[hₜ₋₁, xₜ]), reset rₜ = σ(W_r[hₜ₋₁, xₜ]);
- h̃ₜ = tanh(W[rₜ ⊙ hₜ₋₁, xₜ]); hₜ = (1 − zₜ) ⊙ hₜ₋₁ + zₜ ⊙ h̃ₜ.

**How they fix the limitations**
- The additive cell (or (1 − z)·hₜ₋₁) path lets gradients flow through many steps almost unchanged when f ≈ 1 (z ≈ 0) — the **constant error carousel** → no vanishing gradient, long-term memory.
- Gates **learn when to remember, update or forget**, so relevant information is kept for hundreds of steps.
- (Exploding gradients are handled by **gradient clipping**.)

| | RNN | LSTM | GRU |
|---|---|---|---|
| Gates | 0 | 3 (forget, input, output) | 2 (update, reset) |
| States | h | h and c | h |
| Long-term memory | Poor | Good | Good |
| Parameters (same size) | 1× | 4× | 3× |

**Applications:** language modelling, machine translation, speech recognition, time-series forecasting (load, weather, stocks), music generation.
""", tags="rnn recurrent neural network lstm gru vanishing gradient gates bptt"),

Q("c7-transfer", 7, "Transfer learning vs pretrained models",
  "Differentiate between transfer learning and pretrained models.",
  [("F25", "6b", 7)],
  """
**Pretrained model:** a network (architecture + learned weights) that has already been trained on a large dataset for some task — e.g. ResNet-50 and VGG on ImageNet, BERT and GPT on large text corpora, YOLO on COCO, Qwen2.5 for language. It can be used directly for that task or as a starting point.

**Transfer learning:** the **technique** of reusing knowledge learned on a source task/domain to improve learning on a different but related target task, usually by starting from a pretrained model and adapting it.

| Basis | Pretrained model | Transfer learning |
|---|---|---|
| Nature | An artefact (trained weights) | A method / process |
| Purpose | Solve the original task, or provide initial weights | Adapt knowledge to a new task with less data and compute |
| Training needed | None to use it as-is | Train a new head and/or fine-tune layers |
| Output | Predictions for the source task (e.g. 1000 ImageNet classes) | A new model for the target task (e.g. 4 leaf diseases) |
| Example | ResNet-50 classifying ImageNet objects | ResNet-50 → classify cracked vs intact laptop screens; Qwen2.5 → Nepali assistant with LoRA |

**Transfer-learning strategies:** feature extraction (freeze the pretrained layers, train a new classifier head), fine-tuning (unfreeze some/all layers, small learning rate), parameter-efficient fine-tuning (LoRA, adapters).

**Benefits:** less labelled data, faster training, better accuracy on small datasets. **Risk:** negative transfer when source and target domains are very different.
""", tags="transfer learning pretrained model fine tuning feature extraction lora"),

# =============================================================================
# OLDER-SYLLABUS TOPICS (no current chapter)
# =============================================================================
Q("c9-analogy", 9, "Learning by analogy",
  "Explain learning by analogy with examples. How can machines use this type of learning to improve their problem-solving?",
  [("S26p", "4b", 7), ("Xp", "4a", 8), ("F23p", "4a", 8), ("S24p", "4b-or", 7), ("F24p", "7c", 5)],
  """
**Learning by analogy** solves a new (target) problem by transferring knowledge from a **similar, already-solved (source) problem**, mapping the corresponding parts.

**Process**
1. **Retrieve** a source situation similar to the target.
2. **Map** elements and relations of the source onto the target (structure mapping).
3. **Transfer** the solution or inference.
4. **Evaluate / adapt** it to the target; **store** the result.

**Examples**
- **Atom ≈ solar system** (Rutherford): electrons orbit the nucleus as planets orbit the sun — the relation "smaller body revolves around a central mass held by an attractive force" is transferred.
- **Water flow ≈ electric current:** pressure ↔ voltage, flow rate ↔ current, pipe width ↔ resistance.
- A student who can solve one water-jug problem solves a new one with different capacities.

**Types:** *transformational analogy* (transform the old solution into a new one) and *derivational analogy* (replay the reasoning steps that produced the old solution).

**How machines use it:** case-based reasoning systems (help desks, legal reasoning), analogical problem solvers, and modern **transfer learning** (a model trained on one task adapted to a related task) — all reduce search effort by reusing past solutions instead of solving from scratch.
""", syllabus="previous", tags="learning by analogy structure mapping transformational derivational"),

Q("c9-ebl", 9, "Explanation-based learning",
  "Describe explanation-based learning (EBL) with the example of the object 'cup'. (Also: what is machine learning? Explain EBL in brief.)",
  [("F24p", "4a", 7), ("S24p", "4b", 7), ("S26p", "7c", 5), ("S23p", "4a", 7)],
  """
**Explanation-based learning** learns a **general, operational concept from a single example** by using **domain knowledge** to explain why the example is an instance of the concept, then generalising the explanation.

**Inputs**
1. **Training example** — one cup: Obj1 is small, light, has a handle, has a flat bottom, an upward concavity, is made of porcelain, is red.
2. **Goal concept** — Cup(x) ⇔ LiftableContainer(x) ∧ Stable(x) ∧ OpenVessel(x) (functional definition).
3. **Domain theory** — Liftable(x) ← Light(x) ∧ HasHandle(x); Stable(x) ← HasFlatBottom(x); OpenVessel(x) ← HasUpwardConcavity(x).
4. **Operationality criterion** — the learned definition must use easily observable features.

**Process**
1. **Explain:** build a proof tree showing that Obj1 satisfies Cup using the domain theory: Light + Handle → Liftable; FlatBottom → Stable; Concavity → OpenVessel → Cup.
2. **Generalise:** replace constants by variables, keep only the features used in the proof.

**Learned rule:** Cup(x) ← Light(x) ∧ HasHandle(x) ∧ HasFlatBottom(x) ∧ HasUpwardConcavity(x).
Irrelevant features (red colour, porcelain) are dropped because they play no part in the explanation.

**Machine learning (brief):** improving performance at a task through experience; EBL is a knowledge-intensive (analytical) form, in contrast to data-intensive inductive learning that needs many examples.
""", syllabus="previous", tags="explanation based learning ebl cup domain theory operational"),

Q("c9-nlp-phases", 9, "NLP phases and levels",
  "Explain the steps (phases / levels) involved in natural language processing: lexical, syntactic, semantic, discourse integration and pragmatic analysis, with examples. (Also: define NLU and NLG; challenges in NLU.)",
  [("S26p", "6a", 7), ("F23p", "6b", 8), ("F24p", "6b", 8), ("Xp", "6b", 7), ("S24p", "6b-or", 8), ("S23p", "6b", 8)],
  """
**NLP** enables computers to understand and generate human language. **NLU** (understanding) maps text to meaning; **NLG** (generation) produces text from meaning/data (e.g. reports, chatbot replies).

**Phases**
1. **Lexical / morphological analysis:** split text into tokens and analyse word structure (roots, affixes). "unhappiness" → un + happy + ness.
2. **Syntactic analysis (parsing):** check grammar and build a parse tree. "The dog crossed the road" is valid; "Road the crossed dog the" is rejected.
3. **Semantic analysis:** assign meaning to words and the sentence, reject meaningless ones. "Colourless green ideas sleep furiously" is syntactically fine but semantically odd.
4. **Discourse integration:** meaning depends on previous sentences. "Ram bought a phone. **It** was expensive." — *It* = the phone.
5. **Pragmatic analysis:** intended meaning in context and real-world knowledge. "Can you pass the salt?" is a request, not a question about ability.

**Challenges in NLU:** lexical ambiguity ("bank"), syntactic ambiguity ("I saw the man with the telescope"), referential ambiguity (pronouns), idioms and sarcasm, context and world knowledge, multiple languages and code-mixing (Nepali–English), spelling variation, low-resource languages.
""", syllabus="previous", tags="nlp phases lexical syntactic semantic discourse pragmatic nlu nlg"),

Q("c9-parse-trees", 9, "Parse trees",
  "Construct parse trees for: 'The white dog crossed the road.' / 'The quick brown fox jumps over the lazy dog.' / 'The bird is flying above the clouds.'",
  [("S26p", "6a", 7), ("F23p", "6b", 8), ("S24p", "6b-or", 8), ("S23p", "6b", 8)],
  """
**Grammar used:** S → NP VP; NP → Det N | Det Adj N | Det Adj Adj N; VP → V NP | V PP | Aux V PP; PP → P NP.

**1. The white dog crossed the road.**
```
                S
         _______|________
        NP               VP
    ____|____         ___|____
  Det  Adj   N       V        NP
   |    |    |       |      ___|___
  The white dog  crossed  Det     N
                           |      |
                          the    road
```

**2. The quick brown fox jumps over the lazy dog.**
```
                   S
          _________|_________
         NP                  VP
   ______|______          ___|____
 Det  Adj  Adj   N        V       PP
  |    |    |    |        |    ___|___
 The quick brown fox    jumps  P      NP
                               |    ___|___
                             over  Det Adj N
                                    |   |  |
                                   the lazy dog
```

**3. The bird is flying above the clouds.**
```
              S
        ______|______
       NP            VP
     __|__     ______|______
   Det    N   Aux    V      PP
    |     |    |     |    ___|___
   The  bird   is  flying P      NP
                          |    ___|___
                        above Det     N
                               |      |
                              the   clouds
```
Rules applied are written top-down; each leaf is a word, each internal node a grammatical category.
""", syllabus="previous", tags="parse tree syntax grammar cfg sentence nlp"),
]
