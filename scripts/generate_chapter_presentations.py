from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Inches, Pt


SCRIPT_DIR = Path(__file__).resolve().parent
COURSE_DIR = (
    SCRIPT_DIR.parent
    if SCRIPT_DIR.name == "scripts"
    else SCRIPT_DIR / "CMP342_AI_Neural_Network"
)
OUTPUTS = [
    "CMP342_Chapter1_Introduction_to_AI.pptx",
    "CMP342_Chapter2_Intelligent_Agents.pptx",
    "CMP342_Chapter3_Problem_Solving_and_Search.pptx",
    "CMP342_Chapter4_Knowledge_Representation_and_Reasoning.pptx",
    "CMP342_Chapter5_Expert_Systems.pptx",
    "CMP342_Chapter6_Artificial_Neural_Networks.pptx",
    "CMP342_Chapter7_Deep_Learning.pptx",
]
CHAPTER_FOLDERS = [
    "01_Introduction_to_AI",
    "02_Intelligent_Agents",
    "03_Problem_Solving_and_Search",
    "04_Knowledge_Representation_and_Reasoning",
    "05_Expert_Systems",
    "06_Artificial_Neural_Networks",
    "07_Deep_Learning",
]

BG = RGBColor(248, 247, 242)
PANEL = RGBColor(255, 255, 255)
TEAL = RGBColor(32, 105, 98)
CYAN = RGBColor(43, 102, 140)
ORANGE = RGBColor(164, 91, 39)
WHITE = RGBColor(35, 48, 60)
MUTED = RGBColor(91, 104, 115)
GREEN = RGBColor(59, 112, 73)
ACCENTS = [TEAL, CYAN, ORANGE, GREEN]


CHAPTERS = [
    {
        "number": 1,
        "title": "Introduction to Artificial Intelligence",
        "hours": 4,
        "lab_kind": "Guided tutorial / practical activity",
        "lab_title": "AI approaches and responsible-use case study",
        "lab_goal": "Analyze one everyday AI application through the four AI approaches and a stakeholder-impact lens.",
        "lab_setup": [
            "Work in teams of 3–4; choose a familiar system such as navigation, a recommender or an automated help service.",
            "Describe the task, users, inputs, outputs and the system's success measure.",
            "Separate verified facts from assumptions; use a supplied case brief or public documentation.",
        ],
        "lab_steps": [
            "Map the example to acting humanly, thinking humanly, thinking rationally and acting rationally; explain which are useful lenses rather than product labels.",
            "Identify one potential benefit and one failure mode involving work, privacy, security, access or fairness.",
            "Propose a practical safeguard and state how you would check whether it helps.",
        ],
        "lab_outputs": [
            "One-page system and stakeholder map, including a stated performance measure.",
            "Four-approach comparison and a short risk / benefit table.",
            "Two-minute report with evidence, assumptions and one open question.",
        ],
        "slides": [
            ("Intelligence and AI", [
                "Intelligence can involve perception, learning, reasoning, language and goal-directed action.",
                "AI is a field of methods for building systems that perform tasks associated with intelligent behavior.",
                "A system can be useful without reproducing human thought; define the task before judging it.",
                "Distinguish a capability claim from evidence measured on a specified task.",
            ]),
            ("Four approaches to AI", [
                "Acting humanly: behavior resembles human behavior; the Turing Test is a historical framing.",
                "Thinking humanly: model human cognitive processes and compare with evidence from psychology.",
                "Thinking rationally: derive conclusions using formal rules of reasoning.",
                "Acting rationally: choose actions that best meet goals given percepts, knowledge and constraints.",
            ]),
            ("Foundations and history", [
                "AI draws on philosophy, mathematics, economics, neuroscience, psychology, computer engineering and control theory.",
                "The field includes symbolic reasoning, search, probabilistic methods and learning from data.",
                "AI's history includes periods of progress and reduced expectations; claims should be judged in context.",
                "Methods differ in the knowledge they require, the problems they solve and how their outputs are evaluated.",
            ]),
            ("Benefits, risks and society", [
                "Potential benefits include assistance, consistency, improved access and automation of repetitive work.",
                "Risks include errors, bias, privacy loss, security threats, over-reliance and unequal effects on employment.",
                "Governance asks who is responsible, what is monitored and how people can contest consequential decisions.",
                "Assess both intended use and plausible misuse; identify affected groups, not only system owners.",
            ]),
            ("Worked discussion: evaluate an AI claim", [
                "Claim: “The system is intelligent because it gives a convincing answer.” What evidence is missing?",
                "Specify the task and environment, comparison baseline, representative test cases and failure costs.",
                "Separate fluency or appearance from correctness, robustness, safety and usefulness to the intended user.",
                "State what additional evidence would change your conclusion.",
            ]),
        ],
        "applications": [
            "Navigation apps estimate routes from road networks and changing traffic conditions; route quality depends on time, distance and safety goals.",
            "Email services classify likely spam using patterns in messages; false positives can hide legitimate mail.",
            "Image-analysis tools can help clinicians prioritize scans, but require validation and professional review.",
            "Speech recognition and translation support communication, with accuracy varying across languages, accents and contexts.",
        ],
        "follow_up": [
            "Choose one application and define its task, intended users, inputs and outputs.",
            "Name a suitable baseline and one measurable success criterion; explain a meaningful failure case.",
            "Identify one affected group, one risk and a practical safeguard or human-review step.",
        ],
        "review": [
            "How do the four approaches differ? Give a system that can be analyzed using more than one.",
            "Why is a performance measure needed before calling an agent or AI system successful?",
            "Name one benefit and one risk of an AI application, and identify who is affected.",
            "What governance or human-review measure could reduce a specific risk?",
        ],
        "reading": "Syllabus §1; Russell & Norvig, Artificial Intelligence: A Modern Approach; course discussions on AI and society.",
    },
    {
        "number": 2,
        "title": "Intelligent Agents",
        "hours": 5,
        "lab_kind": "Guided problem-solving tutorial / practical activity",
        "lab_title": "Design a two-room vacuum agent",
        "lab_goal": "Specify a small task environment, implement a simple agent policy, and evaluate its behavior against an explicit performance measure.",
        "lab_setup": [
            "Use two rooms, A and B. Each may be clean or dirty; the agent starts in one room.",
            "Assume the agent senses its current location and whether that room is dirty; it can move left/right or clean.",
            "Specify a measure that rewards clean rooms while accounting for actions or time. Write assumptions about movement and dirt changes.",
        ],
        "lab_steps": [
            "Complete PEAS and classify the environment properties; justify each classification from the stated assumptions.",
            "Write a simple-reflex policy, then add a small amount of internal state so the agent can remember visited rooms.",
            "Trace both policies on at least two initial dirt configurations; record actions, rooms cleaned and total actions.",
            "Test edge cases such as starting in a clean room and encountering a room that remains dirty after cleaning.",
        ],
        "lab_outputs": [
            "PEAS table, state description, transition assumptions and environment-property classification.",
            "Pseudocode or a small implementation for both policies, plus trace tables for the test cases.",
            "A comparison against the declared performance measure, one limitation and one justified improvement.",
        ],
        "outcomes": [
            "Distinguish an agent, its environment, percepts, actions, agent function, program and architecture.",
            "Define rationality using a stated performance measure, percept history, prior knowledge and available actions.",
            "Specify a task environment using PEAS and classify its relevant properties.",
            "Compare simple-reflex, model-based, goal-based, utility-based and learning-agent designs.",
            "Trace and evaluate a simple agent in a bounded environment.",
        ],
        "slides": [
            ("The agent–environment loop", [
                "An agent receives percepts from its environment through sensors and affects the environment through actions and actuators.",
                "At time t, the agent selects an action from its percept sequence and available knowledge; the environment then changes.",
                "A percept is the input at one time step; a percept sequence is the history available to the agent.",
                "The same agent program may behave differently in a different environment; state the setting before evaluating it.",
            ]),
            ("Agent function, program and architecture", [
                "The agent function is an abstract mapping from percept sequences to actions.",
                "The agent program is the implementation of that mapping; the architecture supplies computation and connections to sensors and actuators.",
                "An agent is commonly described as an architecture running an agent program.",
                "A lookup table is a conceptual model; practical programs need compact rules, state or computation rather than storing every possible history.",
            ]),
            ("Rationality is defined relative to a task", [
                "A rational agent chooses the action expected to maximize its performance measure, given its percept sequence, prior knowledge and available actions.",
                "Rationality depends on the measure of success, what the agent has perceived, what it knows and what it can do.",
                "A rational choice is not a guarantee of success: the environment may be uncertain or partly unobserved.",
                "Do not judge a decision using information that was unavailable to the agent at decision time.",
            ]),
            ("Performance measures shape behavior", [
                "A performance measure states what outcomes matter; it should describe consequences, not merely reward a preferred action.",
                "For a vacuum agent, consider rooms cleaned, time or actions used, energy, and any safety constraints.",
                "A measure that rewards cleaning alone may encourage endless movement or unnecessary repeated cleaning.",
                "Choose the measure before designing the policy; inspect trade-offs and unintended incentives.",
            ]),
            ("Specify a task environment with PEAS", [
                "Performance measure: clean both rooms, minimize unnecessary actions, and avoid unsafe behavior.",
                "Environment: two connected rooms, A and B; each can be clean or dirty; state any assumptions about how dirt changes.",
                "Actuators: move left, move right, and clean. Sensors: current location and the cleanliness of the current room.",
                "PEAS makes the task boundary explicit; changing sensors, actions or success criteria changes the design problem.",
            ]),
            ("Classify the environment", [
                "Observability: fully observable or partially observable, depending on whether all relevant state is available to the agent.",
                "Dynamics: deterministic or stochastic; episodic or sequential; static or changing while the agent deliberates.",
                "Representation: discrete or continuous states, time and actions; interaction: single-agent or multi-agent.",
                "These are independent dimensions. A two-room vacuum world is discrete and sequential; with only local sensing, it is partially observable.",
                "Classification guides memory, planning, uncertainty handling and the tests the agent needs.",
            ]),
            ("Types of agent programs", [
                "Simple-reflex agents choose actions from the current percept using condition–action rules.",
                "Model-based agents maintain internal state to reason about aspects of the world they cannot currently observe.",
                "Goal-based agents consider future states; utility-based agents compare outcomes when goals or trade-offs are involved.",
                "Each design has assumptions and costs; added state or planning is useful only when it improves task performance.",
            ]),
            ("Learning agents", [
                "The performance element selects actions; the learning element changes it using experience.",
                "A critic provides feedback about performance relative to a standard or objective.",
                "A problem generator proposes exploratory actions that may produce useful experience.",
                "Learning can improve an agent over time, but requires appropriate feedback, data and evaluation; it does not remove the need for a performance measure.",
            ]),
            ("Worked trace: two-room vacuum world", [
                "Initial state: agent in A; A is dirty; B is dirty. Percept: (A, dirty). A simple reflex rule selects CLEAN.",
                "Next percept: (A, clean). A memory-enabled policy records A and selects RIGHT; the agent observes B.",
                "At (B, dirty), the agent cleans; it then has evidence that both rooms have been visited and cleaned.",
                "Compare total actions and final state. A policy that moves forever or repeatedly cleans clean rooms reveals a design or measure problem.",
            ]),
        ],
        "applications": [
            "A delivery robot senses people and obstacles, updates its view of the environment and chooses safe movements toward a destination.",
            "A navigation service observes location and traffic updates, then selects route actions under a travel-time objective.",
            "A thermostat senses temperature and controls heating or cooling to maintain a target while limiting energy use.",
            "In each case, sensors, actions, environment assumptions and the performance measure shape what counts as rational behavior.",
        ],
        "follow_up": [
            "Select one application and write its PEAS description.",
            "Classify its observability, dynamics and action space; state assumptions behind each classification.",
            "Propose one edge case, predict how the agent should respond and define how you would evaluate that response.",
        ],
        "review": [
            "Distinguish an agent function from an agent program and its architecture.",
            "Why is rationality not the same as guaranteed success or omniscience?",
            "Write PEAS for the two-room vacuum world and justify its environment classification.",
            "When would a model-based or learning agent be preferable to a simple-reflex agent?",
            "Give an example of a poorly chosen performance measure and the behavior it might encourage.",
        ],
        "reading": "Syllabus §2; Russell & Norvig, Artificial Intelligence: A Modern Approach, agent chapters.",
    },
    {
        "number": 3,
        "title": "Problem Solving and Search Algorithms",
        "hours": 8,
        "lab_kind": "Prescribed practical lab",
        "lab_title": "Implement and compare BFS, DFS and A* in Python",
        "lab_goal": "Formulate a search problem precisely, implement the prescribed algorithms and compare their solution quality and search effort.",
        "lab_setup": [
            "Create a small graph or grid with a start, goal, legal actions and (for weighted search) step costs.",
            "Represent states and neighbors consistently; include a visited/explored set to avoid repeated expansion.",
            "Use the same problem instances for all algorithms and record nodes expanded, path cost and whether a solution was found.",
        ],
        "lab_steps": [
            "Implement BFS with a FIFO frontier and DFS with a stack; use a parent map to reconstruct a path.",
            "Add a priority queue for A*: f(n) = g(n) + h(n); implement and document a heuristic for the test map.",
            "Test start-is-goal, unreachable goal, cycles, multiple paths and a weighted case; compare results.",
            "Explain why BFS is shortest by number of edges for unit-cost edges, while DFS is not generally optimal.",
        ],
        "lab_outputs": [
            "Runnable Python source with state, actions, goal test and path-cost definitions documented.",
            "Test table comparing found path, path cost and expanded nodes for BFS, DFS and A*.",
            "Heuristic description and a brief discussion of A* optimality assumptions, limitations and observed performance.",
        ],
        "slides": [
            ("From task to search problem", [
                "A problem-solving agent formulates a goal and searches for a sequence of actions to reach it.",
                "Specify initial state, actions, transition model, goal test and path-cost function.",
                "A state space represents reachable configurations; a search tree represents paths explored from the initial state.",
                "Problem formulation determines what the algorithm can find and what “best” means.",
            ]),
            ("Uninformed search", [
                "Breadth-first search expands the shallowest frontier node first; with unit step costs it finds a shallowest solution.",
                "Depth-first search follows a branch deeply before backtracking; it can use less frontier memory but may not be complete in unbounded spaces.",
                "Iterative deepening repeats depth-limited DFS with increasing limits, combining low memory with shallow-solution discovery.",
                "Track frontier, explored states, completeness, optimality and space—not only runtime on one input.",
            ]),
            ("Heuristics and informed search", [
                "A heuristic h(n) estimates remaining cost from node n to a goal.",
                "Greedy best-first search prioritizes h(n); it can be fast but is not generally optimal.",
                "A* prioritizes f(n) = g(n) + h(n), combining cost so far and estimated remaining cost.",
                "For tree-search optimality, admissible heuristics do not overestimate; graph-search guarantees also depend on implementation/consistency assumptions.",
            ]),
            ("Local search and optimization", [
                "Hill climbing moves to an improving neighbor; local maxima, plateaus and ridges can trap it.",
                "Simulated annealing sometimes accepts worse moves to escape local traps; the schedule controls this behavior.",
                "Genetic algorithms evolve a population using selection, crossover and mutation.",
                "These methods search for good states when a path to the state is not the main output.",
            ]),
            ("Adversarial search and game playing", [
                "Minimax chooses a move assuming an optimal opponent in a two-player, zero-sum setting.",
                "A game tree alternates maximizing and minimizing levels; terminal utility represents outcome value.",
                "Alpha–beta pruning removes branches that cannot change the final minimax choice.",
                "Depth limits and evaluation functions make larger game trees computationally manageable, but approximate decisions.",
            ]),
            ("Worked example: route planning", [
                "State: current intersection; actions: legal outgoing roads; transition: follow a road; goal: destination.",
                "Let g(n) be distance travelled; choose h(n) as straight-line distance when appropriate.",
                "Compare BFS on equal-cost roads with A* on weighted roads; inspect path cost and nodes expanded.",
                "Test whether the heuristic is admissible for the map and discuss what happens if it overestimates.",
            ]),
        ],
        "applications": [
            "Route planners search road networks for paths that balance travel time, distance, tolls or accessibility constraints.",
            "Warehouse and delivery scheduling can search for feasible sequences of locations or tasks while accounting for costs and constraints.",
            "Game-playing programs explore possible moves with minimax and prune branches using alpha–beta search.",
            "Staffing or timetable planning can use local search to improve a candidate schedule when the path to the final schedule is not important.",
        ],
        "follow_up": [
            "Model a familiar route or scheduling task using states, actions, a transition model, a goal test and path cost.",
            "Choose BFS, DFS, A* or local search and justify the choice using costs, guarantees and resource limits.",
            "Test a normal and an edge case; record solution quality and one limitation of the chosen method.",
        ],
        "review": [
            "Which five components make a well-defined search problem?",
            "When is BFS optimal? Why is DFS not generally optimal?",
            "How does A* combine g(n) and h(n); what property of h(n) supports optimality?",
            "Give a case where local search is more suitable than path search.",
        ],
        "reading": "Syllabus §3; Russell & Norvig, Artificial Intelligence: A Modern Approach, problem-solving and search chapters.",
    },
    {
        "number": 4,
        "title": "Knowledge Representation and Reasoning",
        "hours": 4,
        "lab_kind": "Guided problem-solving tutorial / practical activity",
        "lab_title": "Represent a small domain and derive conclusions",
        "lab_goal": "Encode domain facts and rules, then show how an inference procedure derives or fails to derive a conclusion.",
        "lab_setup": [
            "Choose a small, unambiguous domain (for example, course prerequisites or access rules) and define its vocabulary.",
            "Separate facts from rules; state the assumptions and scope of the model.",
            "Prepare at least one query that should succeed and one that should not be provable from the given facts.",
        ],
        "lab_steps": [
            "Write a few propositional or predicate-logic statements and explain their syntax and intended semantics.",
            "Apply a valid inference step or resolution refutation, showing which premises support the conclusion.",
            "Extend one uncertain fact using simple probabilities or a small Bayesian-network diagram; state conditional dependencies.",
            "Compare a logic representation with a frame, semantic net or ontology-style representation for the same domain.",
        ],
        "lab_outputs": [
            "Domain vocabulary, facts, rules and two clearly stated queries.",
            "A trace of an inference/resolution step and a brief explanation of what cannot be concluded.",
            "A representation comparison and a short note on uncertainty or missing knowledge.",
        ],
        "slides": [
            ("Why represent knowledge?", [
                "Knowledge representation makes domain assumptions explicit so a system can draw conclusions or answer queries.",
                "A representation needs syntax (well-formed expressions) and semantics (what those expressions mean).",
                "A useful representation supports the inferences required by the task while remaining understandable and maintainable.",
                "The knowledge base is only as reliable as its facts, rules and domain assumptions.",
            ]),
            ("Propositional and predicate logic", [
                "Propositional logic represents whole statements using connectives such as NOT, AND, OR and implication.",
                "Predicate logic adds predicates, objects, variables and quantifiers to represent relations and general statements.",
                "Distinguish a formula's syntax from whether it is true in a particular interpretation (semantics).",
                "Use explicit names and quantifier scope to avoid ambiguity.",
            ]),
            ("Inference and resolution", [
                "Inference derives conclusions that follow from a knowledge base under its semantics.",
                "Modus ponens: from P and P → Q, infer Q; the rule does not justify conclusions beyond its premises.",
                "Resolution refutation converts formulas to clause form and derives contradiction to test entailment.",
                "A proof trace helps check which facts and rules support a conclusion.",
            ]),
            ("Reasoning under uncertainty", [
                "Classical logic represents truth-valued statements; uncertain evidence needs a model of uncertainty.",
                "Bayesian reasoning updates beliefs with evidence using prior and conditional probabilities.",
                "A Bayesian network encodes variables and conditional dependencies as a directed acyclic graph.",
                "Dependencies and probabilities are assumptions; do not treat graph connections as causal claims without justification.",
            ]),
            ("Other representations", [
                "Semantic networks represent concepts and relations as nodes and links.",
                "Frames group attributes and values for stereotyped objects or situations.",
                "Ontologies define concepts and relationships in a domain to support shared interpretation.",
                "Choose a representation based on expressiveness, inference needs, available knowledge and maintainability.",
            ]),
            ("Worked example: prerequisite reasoning", [
                "Facts: enrolled(Ada, AI); passed(Ada, programming). Rule: passed(x, programming) ∧ enrolled(x, AI) → eligible(x, lab).",
                "Ask whether eligible(Ada, lab) follows; show the matching substitutions and inference.",
                "Ask whether eligible(Bo, lab) follows if Bo has no stated facts; absence of proof is not always proof of falsity.",
                "Identify the assumptions and facts that would need updating when the domain changes.",
            ]),
        ],
        "applications": [
            "Course-registration systems can represent prerequisites and derive whether a student is eligible for a course.",
            "Knowledge graphs connect people, places, products or documents so search systems can answer relationship queries.",
            "Clinical decision-support tools can combine recorded facts with guidelines to surface considerations for a professional.",
            "Bayesian networks can represent uncertain dependencies, such as evidence that changes the estimated likelihood of an equipment fault.",
        ],
        "follow_up": [
            "Choose one domain and list a small vocabulary, three facts and two rules or relationships.",
            "Write one query that should be supported and one that should remain unknown; show the inference path.",
            "Identify an assumption that could make the conclusion wrong and explain how uncertainty or updated knowledge should be handled.",
        ],
        "review": [
            "What is the difference between syntax and semantics?",
            "Trace an inference from two premises and identify its assumptions.",
            "What does a Bayesian network represent, and what does it not automatically prove?",
            "When might a frame or ontology be preferable to a set of logic statements?",
        ],
        "reading": "Syllabus §4; Russell & Norvig, Artificial Intelligence: A Modern Approach, knowledge and reasoning chapters.",
    },
    {
        "number": 5,
        "title": "Expert Systems",
        "hours": 4,
        "lab_kind": "Prescribed practical lab",
        "lab_title": "Develop a rule-based expert system",
        "lab_goal": "Build a small knowledge-based system that applies explicit rules to a bounded real-world problem and explains its result.",
        "lab_setup": [
            "Choose a bounded, low-risk task with domain rules that can be stated and checked (for example, a simple troubleshooting guide).",
            "Interview a subject-matter source or use clearly cited course material; record the source and limits of each rule.",
            "Represent facts and rules consistently, and decide how the system handles missing or conflicting evidence.",
        ],
        "lab_steps": [
            "Define the problem, input facts, output labels/advice and conditions for a referral or “insufficient information” result.",
            "Write at least 8–10 small IF–THEN rules; inspect for gaps, contradictions, duplicated rules and unsupported conclusions.",
            "Implement forward chaining, backward chaining or both; record the rules fired and facts added at each step.",
            "Test expected, boundary, conflicting and incomplete cases; revise the knowledge base based on failures.",
        ],
        "lab_outputs": [
            "Problem statement, cited knowledge sources, rule set and system architecture diagram.",
            "Runnable prototype with an inference trace or explanation for each result.",
            "Test table with expected/actual results, limitations and a plan for knowledge maintenance.",
        ],
        "slides": [
            ("What is an expert system?", [
                "An expert system applies encoded domain knowledge and an inference mechanism to a bounded problem.",
                "It aims to make useful, inspectable recommendations; it does not automatically replace human expertise.",
                "The knowledge base stores domain facts/rules; the inference engine applies them to case-specific facts.",
                "Scope and knowledge quality strongly affect reliability.",
            ]),
            ("Architecture", [
                "Knowledge base: domain facts, rules, relationships or frames.",
                "Working memory: facts about the current case and intermediate conclusions.",
                "Inference engine: selects and applies rules using forward or backward chaining.",
                "User interface, explanation facility and knowledge-acquisition process support interaction and maintenance.",
            ]),
            ("Knowledge representation choices", [
                "Logic-based representation encodes statements and relations with formal semantics.",
                "Rule-based representation uses IF conditions THEN conclusions or actions.",
                "Semantic networks, ontologies and frames represent relationships, domain concepts and structured attributes.",
                "Choose the representation that supports the problem's needed inference and explanation.",
            ]),
            ("Forward and backward chaining", [
                "Forward chaining starts from known facts and fires rules whose conditions match, adding conclusions.",
                "Backward chaining starts with a query and searches for rules and facts that could support it.",
                "Conflict resolution is needed when several rules match; the strategy should be explicit and tested.",
                "An explanation trace should show supporting facts and rules, not merely the final label.",
            ]),
            ("Knowledge acquisition and evaluation", [
                "Knowledge acquisition gathers, checks and encodes knowledge from appropriate domain sources.",
                "Experts may disagree; record provenance, assumptions, exceptions and review dates.",
                "Evaluate with representative cases, edge cases, conflicting evidence and an independent reviewer where possible.",
                "Monitor changes in the domain and provide a safe response when evidence is incomplete.",
            ]),
            ("Worked example: rule trace", [
                "Fact: device does not power on. Rule R1: if power absent and cable disconnected, suggest checking the cable.",
                "Forward chain: match facts to R1; produce a suggestion and retain the rule ID as explanation.",
                "If the cable is connected but there is still no power, do not force the earlier conclusion; seek another rule or escalate.",
                "The example illustrates why rule coverage, conflict handling and safe fallback behavior matter.",
            ]),
        ],
        "applications": [
            "IT help desks use bounded troubleshooting rules to guide users through common connectivity or configuration problems.",
            "Product configurators apply compatibility rules to identify valid combinations of components.",
            "Agricultural advisory tools can organize locally reviewed rules about crop symptoms and conditions, while referring uncertain cases to specialists.",
            "These systems are most appropriate when rules are explicit, scope is bounded and unsupported cases are escalated.",
        ],
        "follow_up": [
            "Pick a low-risk advice or troubleshooting task and define the system's scope and intended users.",
            "Draft three IF–THEN rules, including a rule for missing or conflicting evidence.",
            "Trace the rules on one normal and one boundary case; state when the system must defer to a person.",
        ],
        "review": [
            "Name the main components of an expert system and explain their roles.",
            "Contrast forward and backward chaining using the same small rule base.",
            "How should the system respond when rules conflict or evidence is missing?",
            "What evidence would demonstrate that a rule system is useful and safe within its stated scope?",
        ],
        "reading": "Syllabus §5; Russell & Norvig, Artificial Intelligence: A Modern Approach, knowledge-based systems material.",
    },
    {
        "number": 6,
        "title": "Artificial Neural Networks",
        "hours": 12,
        "lab_kind": "Prescribed practical lab",
        "lab_title": "Design and evaluate a neural-network software tool",
        "lab_goal": "Train and evaluate a neural network for a bounded software-engineering task, with a reproducible baseline and honest error analysis.",
        "lab_setup": [
            "Select a specific task such as test-failure classification or bug-proneness prediction; use public, synthetic or appropriately authorized data.",
            "Define the target, features, unit of prediction and intended use before modeling; remove identifiers not needed for the task.",
            "Split data before fitting preprocessing; preserve a held-out test set and document class balance.",
        ],
        "lab_steps": [
            "Build a simple baseline and a single-layer perceptron or small multilayer perceptron; record architecture and random seed.",
            "Train with a stated loss and optimizer; plot training/validation loss and inspect overfitting or underfitting.",
            "Compare an appropriate metric set: confusion matrix, precision, recall and F1; use cross-validation on training data when appropriate.",
            "Check for leakage, class imbalance and subgroup or time-related failure patterns; discuss whether the model is appropriate for its intended use.",
        ],
        "lab_outputs": [
            "Problem/data card, preprocessing and split procedure, baseline, network configuration and training record.",
            "Evaluation results with confusion matrix, precision, recall and F1; include a clear comparison to the baseline.",
            "Error analysis, limitations, reproducibility notes and a short software-engineering use/safeguard proposal.",
        ],
        "slides": [
            ("Machine learning foundations", [
                "Supervised learning uses labeled examples; unsupervised learning looks for structure without target labels.",
                "Reinforcement learning learns behavior from interaction and reward signals.",
                "A neural network is one family of models; choose it only when appropriate data and evaluation support it.",
                "Separate training, validation and test roles to avoid measuring performance on data used for fitting decisions.",
            ]),
            ("Artificial neuron and network", [
                "A simple neuron combines inputs with weights and a bias, then applies an activation function.",
                "Layers connect neurons; architecture determines how information is transformed.",
                "Feedforward networks pass information from input toward output without recurrent state.",
                "Convolutional and recurrent architectures encode different structural assumptions about input data.",
            ]),
            ("Perceptrons and backpropagation", [
                "A single-layer perceptron learns a linear decision boundary for suitable problems.",
                "A multilayer perceptron composes layers and nonlinear activations to represent richer functions.",
                "Forward propagation computes predictions; a loss measures disagreement with target values.",
                "Backpropagation applies the chain rule to compute gradients; gradient descent updates parameters to reduce loss.",
            ]),
            ("Loss, optimization and regularization", [
                "Mean squared error is common for regression; cross-entropy is common for classification.",
                "Gradient descent and Adam use gradients to update parameters; learning rate and data affect training.",
                "Overfitting occurs when training performance improves but generalization does not; underfitting reflects inadequate fit.",
                "L1/L2 regularization, dropout and batch normalization are techniques with different assumptions and effects.",
            ]),
            ("Model evaluation", [
                "Use a confusion matrix to see true/false positives and negatives, not only aggregate accuracy.",
                "Precision measures correctness among predicted positives; recall measures coverage of actual positives.",
                "F1 combines precision and recall; choose metrics based on error costs and class balance.",
                "Cross-validation estimates variability on training data; preserve a final test set for a last unbiased evaluation.",
            ]),
            ("Neural networks in software engineering", [
                "Possible applications include software testing, debugging support, code generation/optimization and maintenance.",
                "Specify the unit of prediction and the decision a person or tool will make from the result.",
                "Check for data leakage across projects, users or time; a high score can reflect a flawed split.",
                "Treat model output as evidence to assess, not as a substitute for testing, code review or engineering judgment.",
            ]),
        ],
        "applications": [
            "A neural classifier can rank software changes for additional testing using features from code and historical test results.",
            "A support tool can estimate which bug reports are duplicates or should be assigned for review.",
            "Handwriting recognition maps image features to character labels; performance depends on representative training and test data.",
            "For consequential engineering decisions, predictions should support—not replace—testing, review and accountable judgment.",
        ],
        "follow_up": [
            "Define a software-engineering prediction task, its unit of analysis, label and intended user.",
            "Propose a simple baseline, a neural-network approach and metrics that reflect the costs of both error types.",
            "Describe a leakage risk and a test split that would provide a more credible estimate of future performance.",
        ],
        "review": [
            "How do supervised, unsupervised and reinforcement learning differ?",
            "Explain the roles of weights, biases, activation functions, loss and gradients.",
            "How can validation loss reveal overfitting? What can regularization change?",
            "Why report precision, recall and F1 in addition to accuracy for an imbalanced task?",
        ],
        "reading": "Syllabus §6; Bishop, Pattern Recognition and Machine Learning; Goodfellow, Bengio & Courville, Deep Learning; Aggarwal, Neural Networks and Deep Learning.",
    },
    {
        "number": 7,
        "title": "Deep Learning",
        "hours": 8,
        "lab_kind": "Prescribed practical labs",
        "lab_title": "Build CNN and RNN experiments",
        "lab_goal": "Implement the syllabus image-classification and sequence-prediction tasks, then evaluate each against a simple baseline.",
        "lab_setup": [
            "Use a small, documented image dataset for classification and a separate ordered sequence dataset for prediction.",
            "Create train/validation/test splits before tuning; prevent near-duplicate images or overlapping sequence windows from leaking across splits.",
            "Start with a simple baseline and record preprocessing, model configuration, compute limits and random seed.",
        ],
        "lab_steps": [
            "CNN track: preprocess images; build convolution and pooling stages followed by a classifier; train and inspect validation behavior.",
            "Sequence track: define input window and prediction target; compare a simple baseline with an RNN and, where feasible, LSTM or GRU.",
            "Evaluate with task-appropriate metrics and inspect representative errors; compare models under the same split.",
            "Discuss transfer learning/pretrained models as an extension; identify what changes when data or compute are limited.",
        ],
        "lab_outputs": [
            "Two small experiment reports: CNN image classification and RNN sequence prediction.",
            "For each: dataset/split description, baseline, model diagram/configuration, training curves and test results.",
            "Error examples, reproducibility notes and a short comparison of CNN versus recurrent sequence modeling.",
        ],
        "slides": [
            ("From neural networks to deep learning", [
                "Deep learning uses multi-layer neural networks to learn hierarchical representations.",
                "Depth and model size alone do not ensure good performance; data, optimization and evaluation remain essential.",
                "The syllabus focuses on CNNs, RNNs and selected advanced topics.",
                "Compare methods on the same task and data split before drawing conclusions.",
            ]),
            ("Convolutional neural networks", [
                "Convolution applies learned filters across local regions to detect spatial patterns.",
                "Pooling or other downsampling can reduce spatial dimensions; fully connected layers can map representations to classes.",
                "CNNs are commonly applied to image processing and computer vision tasks.",
                "Inspect input normalization, class balance, augmentation choices and train/test separation.",
            ]),
            ("Recurrent neural networks", [
                "RNNs process ordered sequences while carrying a hidden state between steps.",
                "They can model temporal or sequential patterns, including time-series prediction.",
                "Long Short-Term Memory (LSTM) and Gated Recurrent Unit (GRU) architectures use gates to manage information flow.",
                "Sequence order, window length, target horizon and temporal split strategy affect the experiment.",
            ]),
            ("Training and evaluation practice", [
                "Establish a simple baseline before training a more complex network.",
                "Track training and validation behavior; stop or revise when validation results worsen or overfit.",
                "Use held-out test data only after model and hyperparameter choices are complete.",
                "Report task-relevant metrics and representative errors, not only a selected best score.",
            ]),
            ("Advanced topics in the syllabus", [
                "Transfer learning adapts a pretrained model to a related task; document the source model and adaptation.",
                "Generative adversarial networks train a generator and discriminator in competition to model data generation.",
                "Reinforcement learning combines an agent, environment, actions, observations and reward; neural networks can approximate policies or values.",
                "These topics extend the fundamentals; they are not substitutes for understanding the model, data and evaluation.",
            ]),
            ("Worked comparison: image vs sequence", [
                "Image classification input has spatial structure; convolution shares local filters across image locations.",
                "Sequence prediction input has order; recurrent state summarizes information across earlier steps.",
                "For both, define the target, baseline, split, metric and error costs before comparing architectures.",
                "Ask what structure the architecture assumes and whether that assumption fits the data.",
            ]),
        ],
        "applications": [
            "CNNs support visual inspection tasks such as identifying surface defects in manufactured parts.",
            "Medical-image models can help flag regions for clinician review, subject to careful validation and oversight.",
            "RNN, LSTM and GRU models can forecast ordered data such as sensor readings or demand over time.",
            "Speech and text systems use deep sequence models to process ordered signals; quality must be checked across relevant users and conditions.",
        ],
        "follow_up": [
            "Choose an image or sequence task and define its input, target, baseline and intended use.",
            "Explain why a CNN or recurrent model fits the structure of that input; name a simpler alternative for comparison.",
            "Design a leakage-resistant split and identify one error that needs human inspection before deployment.",
        ],
        "review": [
            "What do convolution and pooling contribute to a CNN?",
            "Why does sequence order matter for an RNN, LSTM or GRU?",
            "How should data be split for a time-series prediction task?",
            "What does transfer learning reuse, and what evidence is still needed to evaluate it?",
        ],
        "reading": "Syllabus §7; Goodfellow, Bengio & Courville, Deep Learning; Géron, Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow.",
    },
]


def add_text(slide, text, x, y, w, h, size=17, color=WHITE, bold=False, font="Aptos"):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.06)
    frame.margin_right = Inches(0.06)
    frame.margin_top = Inches(0.04)
    frame.margin_bottom = Inches(0.04)
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    for run in paragraph.runs:
        run.font.name = font
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def add_panel(slide, x, y, w, h, fill=PANEL, accent=None):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(w),
        Inches(h),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = RGBColor(224, 227, 224)
    shape.line.width = Pt(0.7)
    if accent is not None:
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.07), Inches(h)
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()
    return shape


def new_slide(prs, chapter, heading, subtitle, slide_number):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    add_text(slide, f"CMP 342 • CHAPTER {chapter['number']}", 0.65, 0.30, 11.8, 0.25, 10, TEAL, True)
    add_text(slide, heading, 0.65, 0.68, 12.0, 0.62, 27, WHITE, True, "Georgia")
    add_text(slide, subtitle, 0.68, 1.34, 12.0, 0.42, 12, MUTED)
    add_text(
        slide,
        f"NCIT • BE Software Engineering • CMP 342                                      CH {chapter['number']:02d} • {slide_number:02d}",
        0.65,
        7.10,
        12.0,
        0.20,
        8,
        MUTED,
        True,
    )
    return slide


def add_bullets(slide, items, x=0.95, y=1.95, w=11.45, h=4.75, size=17, gap=11):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.1)
    frame.margin_right = Inches(0.08)
    frame.margin_top = Inches(0.08)
    frame.margin_bottom = Inches(0.04)
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = f"•  {item}"
        paragraph.space_after = Pt(gap)
        for run in paragraph.runs:
            run.font.name = "Aptos"
            run.font.size = Pt(size)
            run.font.color.rgb = WHITE
    return box


def add_lab_intro(prs, chapter, slide_number):
    slide = new_slide(
        prs,
        chapter,
        "Lab kickoff • " + chapter["lab_title"],
        chapter["lab_kind"] + " • Suggested activity block: 90 minutes",
        slide_number,
    )
    add_panel(slide, 0.85, 1.95, 11.65, 0.85, accent=TEAL)
    add_text(slide, "PURPOSE", 1.10, 2.10, 1.15, 0.25, 11, TEAL, True)
    add_text(slide, chapter["lab_goal"], 2.35, 2.07, 9.75, 0.45, 15, WHITE)
    add_panel(slide, 0.85, 3.05, 5.55, 3.45, accent=CYAN)
    add_text(slide, "SETUP & ASSUMPTIONS", 1.10, 3.25, 4.9, 0.32, 15, CYAN, True)
    add_bullets(slide, chapter["lab_setup"], 1.05, 3.72, 5.05, 2.55, 12, 6)
    add_panel(slide, 6.65, 3.05, 5.85, 3.45, accent=ORANGE)
    add_text(slide, "PROCEDURE", 6.92, 3.25, 5.2, 0.32, 15, ORANGE, True)
    add_bullets(slide, chapter["lab_steps"], 6.85, 3.72, 5.3, 2.55, 12, 6)


def add_lab_evidence(prs, chapter, slide_number):
    slide = new_slide(
        prs,
        chapter,
        "Lab deliverables & quality checks",
        "Submit reproducible evidence, not just a successful demonstration.",
        slide_number,
    )
    add_panel(slide, 0.85, 1.95, 5.6, 4.55, accent=GREEN)
    add_text(slide, "DELIVERABLES", 1.12, 2.18, 5.0, 0.32, 16, GREEN, True)
    add_bullets(slide, chapter["lab_outputs"], 1.08, 2.75, 5.05, 3.35, 15)
    add_panel(slide, 6.75, 1.95, 5.75, 4.55, accent=TEAL)
    add_text(slide, "CHECK BEFORE SUBMISSION", 7.02, 2.18, 5.0, 0.32, 16, TEAL, True)
    add_bullets(
        slide,
        [
            "Can another student reproduce the setup and follow the reasoning?",
            "Are expected and observed results compared on both normal and edge cases?",
            "Are sources, assumptions, limitations and any data-handling choices stated?",
            "Does the conclusion match the evidence, including failures and uncertainty?",
        ],
        6.98,
        2.75,
        5.15,
        3.35,
        15,
    )


def create_chapter_deck(chapter, output_name):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Cover
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    add_panel(slide, 0.72, 0.75, 11.9, 5.95, accent=TEAL)
    add_text(slide, f"CMP 342 • CHAPTER {chapter['number']:02d}", 1.15, 1.20, 10.8, 0.35, 14, TEAL, True)
    add_text(slide, chapter["title"], 1.15, 2.0, 10.9, 1.35, 34, WHITE, True, "Georgia")
    add_text(slide, f"{chapter['hours']} syllabus lecture hours • Pokhara University • NCIT", 1.18, 3.75, 10.7, 0.45, 17, CYAN)
    add_text(slide, "BE Software Engineering • Artificial Intelligence and Neural Network", 1.18, 4.5, 10.7, 0.4, 15, MUTED)
    add_text(slide, f"CHAPTER {chapter['number']:02d} / 07", 1.18, 5.75, 4.5, 0.3, 12, GREEN, True)

    # Lab is intentionally at the start of each chapter deck.
    add_lab_intro(prs, chapter, 2)
    add_lab_evidence(prs, chapter, 3)

    slide = new_slide(
        prs,
        chapter,
        "Chapter outcomes",
        f"Official course chapter • {chapter['hours']} of 45 theory lecture hours",
        4,
    )
    add_bullets(
        slide,
        chapter.get(
            "outcomes",
            [
                f"Explain key concepts and methods in {chapter['title']}.",
                f"Connect the chapter to its {chapter['hours']}-hour syllabus allocation and course objectives.",
                "Apply a suitable method in the chapter activity and report reproducible evidence.",
                "Evaluate assumptions, edge cases, limitations and responsible-use considerations.",
            ],
        ),
    )

    for index, (heading, bullets) in enumerate(chapter["slides"], start=5):
        slide = new_slide(prs, chapter, heading, chapter["title"], index)
        add_bullets(slide, bullets, size=17)

    slide_number = 5 + len(chapter["slides"])
    slide = new_slide(prs, chapter, "Real-world applications", "Examples show where the chapter's methods can be useful—and what must be evaluated.", slide_number)
    add_bullets(slide, chapter["applications"], size=16, gap=13)

    slide = new_slide(prs, chapter, "Follow-up • Apply and evaluate", "Use this short activity after the lecture or as preparation for the related tutorial.", slide_number + 1)
    add_bullets(slide, chapter["follow_up"], size=17, gap=15)

    slide = new_slide(prs, chapter, "Review & discussion", "Use these questions for a tutorial, short quiz or exam preparation.", slide_number + 2)
    add_bullets(slide, chapter["review"], size=17)

    slide = new_slide(prs, chapter, "Syllabus alignment & reading", "Prescribed scope first; extensions should support, not replace, it.", slide_number + 3)
    add_bullets(
        slide,
        [
            f"Official scope: Chapter {chapter['number']} — {chapter['title']} ({chapter['hours']} lecture hours).",
            f"Reading: {chapter['reading']}",
            "Use the current department instructions for submission dates, file formats and assessment logistics.",
            "When a topic is outside this chapter's stated scope, label it as an extension rather than a syllabus requirement.",
        ],
        size=16,
    )

    destination = COURSE_DIR / "lectures" / CHAPTER_FOLDERS[chapter["number"] - 1] / output_name
    destination.parent.mkdir(parents=True, exist_ok=True)
    prs.save(destination)
    return destination, len(prs.slides)


def main():
    if len(CHAPTERS) != len(OUTPUTS):
        raise ValueError(f"Expected one output name per chapter: {len(CHAPTERS)} != {len(OUTPUTS)}")
    for chapter, output_name in zip(CHAPTERS, OUTPUTS):
        destination, slide_count = create_chapter_deck(chapter, output_name)
        print(f"Created: {destination} ({slide_count} slides)")


if __name__ == "__main__":
    main()
