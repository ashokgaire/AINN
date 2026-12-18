from pathlib import Path

import nbformat as nbf

from chapter2_lab04 import chapter_2_colab_lab
from chapter2_lab90 import chapter_2_ninety_minute_lab
from chapter2_robot_labs import main as chapter_2_robot_labs
from chapters3to7_labs import main as chapters_3_to_7_robot_labs


SCRIPT_DIR = Path(__file__).resolve().parent
COURSE_DIR = (
    SCRIPT_DIR.parent
    if SCRIPT_DIR.name == "scripts"
    else SCRIPT_DIR / "CMP342_AI_Neural_Network"
)

CHAPTER_DIRS = {
    1: "01_Introduction_to_AI",
    2: "02_Intelligent_Agents",
    3: "03_Problem_Solving_and_Search",
    4: "04_Knowledge_Representation_and_Reasoning",
    5: "05_Expert_Systems",
    6: "06_Artificial_Neural_Networks",
    7: "07_Deep_Learning",
}


def markdown(text):
    return nbf.v4.new_markdown_cell(text.strip())


def code(text):
    return nbf.v4.new_code_cell(text.strip())


def make_notebook(path, title, chapter, activity_type, purpose, cells):
    notebook = nbf.v4.new_notebook()
    notebook.cells = [
        markdown(
            f"""# CMP 342 — Chapter {chapter}: {title}

**Activity type:** {activity_type}  
**Course:** Artificial Intelligence and Neural Network • BE Software Engineering • NCIT

## Purpose

{purpose}

## Working expectations

- Read the task and state assumptions before coding.
- Run cells in order and keep a record of actual results.
- Test normal cases and edge cases; explain what a result does and does not show.
- Cite any external material and disclose assistance according to instructor directions.
"""
        ),
        *cells,
    ]
    notebook.metadata = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python"},
        "course": {"code": "CMP 342", "chapter": chapter},
    }
    nbf.validate(notebook)
    path.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(notebook, path)
    print(f"Created: {path} ({len(notebook.cells)} cells)")
    return path


def chapter_1():
    cells = [
        markdown(
            """## Activity brief — analyze an AI system and its social context

This guided tutorial supports the syllabus discussion topics: AI history, benefits and risks, employment, privacy, security, ethics, and governance.

Work in a small group. Choose the hypothetical campus-support recommender below, or substitute a real system only when you can cite reliable public information. Do not infer hidden system details as facts.

### Questions

1. What task does the system perform, and who uses or is affected by it?
2. Which of the four AI approaches could be used to analyze its behavior?
3. What is one plausible benefit and one plausible harm?
4. What evidence and safeguards would you require before deployment?
"""
        ),
        code(
            """case = {
    "system": "A hypothetical campus-support recommender",
    "purpose": "Suggest support resources from a student's stated question",
    "users": ["student", "support staff"],
    "possible_data": ["question text", "chosen resource", "optional feedback"],
}

for field, value in case.items():
    print(f"{field}: {value}")
"""
        ),
        markdown(
            """## Four approaches worksheet

Complete the table for the chosen system. A system may be discussed through more than one approach; avoid treating these as product labels.
"""
        ),
        code(
            """approaches = {
    "acting_humanly": "What behavior would be compared with a human, and why?",
    "thinking_humanly": "What evidence would be needed about human thought?",
    "thinking_rationally": "Which conclusions should follow from explicit rules?",
    "acting_rationally": "What goal and performance measure define a suitable action?",
}

for name, prompt in approaches.items():
    print(f"{name}: {prompt}")
"""
        ),
        markdown(
            """## Risk and benefit register

Fill in at least two rows. Use a specific stakeholder and a checkable safeguard.
"""
        ),
        code(
            """review = [
    {
        "stakeholder": "",
        "possible_benefit": "",
        "possible_risk": "",
        "evidence_to_check": "",
        "proposed_safeguard": "",
    }
]

review
"""
        ),
        markdown(
            """## Submission and reflection

Submit a one-page analysis containing the system boundary, stakeholders, approach comparison, risk/benefit register, sources, assumptions, and one unresolved question.

**Reflection:** What additional evidence would change your recommendation? Which impacts cannot be resolved by a model-accuracy score alone?
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR / "labs" / CHAPTER_DIRS[1] / "Tutorial_01_AI_and_Society.ipynb",
        "AI and Society Case Analysis",
        1,
        "Guided discussion tutorial",
        "Evaluate an AI example using the chapter's approaches and a structured social-impact review.",
        cells,
    )


def chapter_2():
    cells = [
        markdown(
            """## Activity brief — a two-room vacuum world

This guided activity develops Chapter 2 concepts. The agent has a local sensor: it observes its current room and whether that room is dirty. It can `CLEAN`, move between rooms `A` and `B`, or `STOP`.

**Suggested measure:** clean both rooms while avoiding unnecessary actions. State whether time, energy, or safety is also part of your measure.

Start by writing PEAS and classifying the environment. Then compare a simple-reflex policy with a policy that remembers which rooms it has visited.
"""
        ),
        code(
            """peas = {
    "performance_measure": ["clean both rooms", "minimize actions", "avoid unsafe behavior"],
    "environment": ["rooms A and B", "dirt state of each room"],
    "actuators": ["CLEAN", "LEFT", "RIGHT", "STOP"],
    "sensors": ["current room", "current room dirt state"],
}

for component, items in peas.items():
    print(f"{component}: {', '.join(items)}")
"""
        ),
        markdown(
            """## Implement the environment

The transition model is deterministic. Moving past an edge leaves the agent in the same room. Dirt does not reappear during one run.
"""
        ),
        code(
            """class VacuumWorld:
    rooms = ("A", "B")

    def __init__(self, dirty_rooms=("A", "B"), start="A"):
        if start not in self.rooms:
            raise ValueError(f"Unknown starting room: {start}")
        if not set(dirty_rooms).issubset(self.rooms):
            raise ValueError("dirty_rooms must contain only A and/or B")
        self.dirty = set(dirty_rooms)
        self.location = start

    def perceive(self):
        return self.location, self.location in self.dirty

    def step(self, action):
        if action == "CLEAN":
            self.dirty.discard(self.location)
        elif action == "LEFT":
            self.location = "A"
        elif action == "RIGHT":
            self.location = "B"
        elif action == "STOP":
            return
        else:
            raise ValueError(f"Unknown action: {action}")


def simulate(agent, max_steps=8, dirty_rooms=("A", "B")):
    world = VacuumWorld(dirty_rooms=dirty_rooms)
    memory = {"visited": set()}
    trace = []

    for step_number in range(max_steps):
        percept = world.perceive()
        action = agent(percept, memory)
        trace.append((step_number, percept, action, sorted(world.dirty)))
        if action == "STOP":
            break
        world.step(action)

    return world, trace
"""
        ),
        markdown(
            """## Implement two agent programs

The simple-reflex agent uses only its current percept. The model-based agent also keeps a small internal record of visited rooms.
"""
        ),
        code(
            """def simple_reflex_agent(percept, memory):
    location, is_dirty = percept
    if is_dirty:
        return "CLEAN"
    return "RIGHT" if location == "A" else "LEFT"


def model_based_agent(percept, memory):
    location, is_dirty = percept
    memory["visited"].add(location)

    if is_dirty:
        return "CLEAN"
    if len(memory["visited"]) < len(VacuumWorld.rooms):
        return "RIGHT" if location == "A" else "LEFT"
    return "STOP"


def show_trace(trace):
    for step_number, percept, action, dirt_before_action in trace:
        print(
            f"{step_number:>2}: percept={percept}, "
            f"action={action:<5}, dirty_before_action={dirt_before_action}"
        )
"""
        ),
        code(
            """reflex_world, reflex_trace = simulate(simple_reflex_agent, max_steps=6)
model_world, model_trace = simulate(model_based_agent, max_steps=8)

print("Simple-reflex trace (bounded to show repeated movement):")
show_trace(reflex_trace)
print("\\nModel-based trace:")
show_trace(model_trace)
print("\\nFinal model-based dirt:", sorted(model_world.dirty))
"""
        ),
        code(
            """assert not model_world.dirty
assert model_trace[-1][2] == "STOP"
assert len(reflex_trace) == 6 and reflex_trace[-1][2] != "STOP"
print("Checks passed: the model-based agent cleans both rooms and stops.")
"""
        ),
        markdown(
            """## Your TODO list

You see **TODO** wherever you have to write something. Double-click this kind of text cell, type your answer, and run the cell with **Shift + Enter**.

**TODO 1. Classify the world.** Use only the model in this notebook. Choose one word per row and give one reason.

| Question | Your choice | Your reason |
|---|---|---|
| observable or partially observable? | | |
| deterministic or stochastic? | | |
| episodic or sequential? | | |
| static or dynamic? | | |
| discrete or continuous? | | |
| single-agent or multi-agent? | | |
"""
        ),
        markdown(
            """**TODO 2. Find the limits.** Identify one limitation of each policy. What changes if dirt can reappear? Look at the two traces above before you answer.

- *Simple-reflex agent:*
- *Model-based agent:*
- *If dirt can reappear:*

**TODO 3. Include energy.** Revise the performance measure so that energy counts. Which policy decisions might change?

- *My new measure:*
- *What changes:*

**TODO 4. Draw the loop.** Draw the agent–environment loop on paper and label percept, action, sensor, and actuator. Add a photo, or draw it with text.

**TODO 5. Hand in.** PEAS table, environment-property classification, both policies, traces, test results, and a short rationality argument: is the model-based agent rational for this measure, and why?

- *My rationality argument:*
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR / "labs" / CHAPTER_DIRS[2] / "Tutorial_01_Intelligent_Agent_Design.ipynb",
        "Intelligent Agent Design",
        2,
        "Guided problem-solving tutorial",
        "Specify, implement, trace, and compare agent programs in a small deterministic environment.",
        cells,
    )


def chapter_2_notebook_file_agent():
    cells = [
        markdown(
            """## Beginner build — a small agent for notebook files

Build a simple, local agent that can create a Jupyter notebook, inspect its cells, and append a note. The agent follows a small loop: observe the available task, choose one of three supported actions, perform it, and report the result.

This is a beginner coding exercise, not a deep AI or machine-learning project. It uses Python and `nbformat`; it does not call an online service or execute generated notebook code. For safety, it only works inside the workspace folder you provide and refuses to overwrite a notebook.

**Learning goals:** describe a simple agent loop; create and read a notebook file; make a small, testable change to that file.
"""
        ),
        markdown(
            "### Start\n\nRun the next cell first. It loads the tests from the file `notebook_file_agent_tools.py`."
        ),
        code(
            """# given: loads the tests from the file notebook_file_agent_tools.py
try:
    from notebook_file_agent_tools import *

    print("Ready. The tests are loaded.")
except ModuleNotFoundError as error:
    if error.name != "notebook_file_agent_tools":
        raise
    print("Put the file notebook_file_agent_tools.py into the same folder as this notebook, then run this cell again.")
    print("In Colab: click the folder symbol on the left and upload the file there.")"""
        ),
        markdown(
            """### 1. Create a small notebook workspace

The agent will only manage `.ipynb` files directly inside this folder. You can change the folder name, but keep it dedicated to this activity."""
        ),
        code(
            """from pathlib import Path
import re

import nbformat as nbf


class NotebookFileAgent:
    \"\"\"Create, inspect, and annotate notebooks in one dedicated folder.\"\"\"

    def __init__(self, workspace):
        self.workspace = Path(workspace).expanduser().resolve()
        self.workspace.mkdir(parents=True, exist_ok=True)

    def observe(self):
        \"\"\"Return the notebook filenames currently in the workspace.\"\"\"
        return sorted(
            path.name
            for path in self.workspace.glob(\"*.ipynb\")
            if path.is_file() and not path.is_symlink()
        )

    def _path_for(self, name, must_exist=False):
        if not isinstance(name, str) or not re.fullmatch(
            r\"[A-Za-z0-9][A-Za-z0-9_-]{0,59}\", name
        ):
            raise ValueError(\"Use a simple notebook name without a path or extension.\")

        path = self.workspace / f\"{name}.ipynb\"
        if path.is_symlink():
            raise ValueError(\"The agent does not follow notebook symlinks.\")
        if must_exist and not path.is_file():
            raise FileNotFoundError(path)
        if not must_exist and path.exists():
            raise FileExistsError(f\"Refusing to overwrite {path}\")
        return path

    def create_notebook(self, name, title, learning_goal):
        path = self._path_for(name)
        if (
            not isinstance(title, str)
            or not title.strip()
            or not isinstance(learning_goal, str)
            or not learning_goal.strip()
        ):
            raise ValueError(\"A title and learning goal are required.\")

        notebook = nbf.v4.new_notebook(
            cells=[
                nbf.v4.new_markdown_cell(f\"# {title.strip()}\"),
                nbf.v4.new_markdown_cell(
                    f\"## Learning goal\\n\\n{learning_goal.strip()}\"
                ),
                nbf.v4.new_code_cell('print(\"Start experimenting here.\")'),
            ]
        )
        nbf.validate(notebook)
        nbf.write(notebook, path)
        return {\"action\": \"created\", \"file\": path.name, \"cells\": len(notebook.cells)}

    def inspect_notebook(self, name):
        path = self._path_for(name, must_exist=True)
        notebook = nbf.read(path, as_version=4)
        nbf.validate(notebook)
        return {
            \"action\": \"inspected\",
            \"file\": path.name,
            \"cells\": len(notebook.cells),
            \"code_cells\": sum(cell.cell_type == \"code\" for cell in notebook.cells),
        }

    def add_note(self, name, note):
        path = self._path_for(name, must_exist=True)
        if not isinstance(note, str) or not note.strip():
            raise ValueError(\"The note cannot be empty.\")

        notebook = nbf.read(path, as_version=4)
        nbf.validate(notebook)
        notebook.cells.append(
            nbf.v4.new_markdown_cell(f\"## Agent note\\n\\n{note.strip()}\")
        )
        nbf.validate(notebook)
        nbf.write(notebook, path)
        return {\"action\": \"note_added\", \"file\": path.name, \"cells\": len(notebook.cells)}

    def run(self, request):
        \"\"\"Choose an action from a small, explicit task request.\"\"\"
        if not isinstance(request, dict):
            raise TypeError(\"A task request must be a dictionary.\")
        action = request.get(\"action\")
        if action == \"create\":
            return self.create_notebook(
                request.get(\"name\"),
                request.get(\"title\", \"\"),
                request.get(\"learning_goal\", \"\"),
            )
        if action == \"inspect\":
            return self.inspect_notebook(request.get(\"name\"))
        if action == \"add_note\":
            return self.add_note(request.get(\"name\"), request.get(\"note\", \"\"))
        raise ValueError(\"Choose one action: create, inspect, or add_note.\")
"""
        ),
        markdown(
            """### 2. Ask the agent to create a notebook

The task is a small Python dictionary. The agent's decision is explicit, so it is easy to understand what the program will do."""
        ),
        code(
            """agent = NotebookFileAgent(Path(\"notebook_agent_workspace\"))

create_result = agent.run(
    {
        \"action\": \"create\",
        \"name\": \"first_agent_notebook\",
        \"title\": \"My First Agent-Created Notebook\",
        \"learning_goal\": \"Use code to organize a short learning activity.\",
    }
)
print(create_result)
print(\"Workspace files:\", agent.observe())
"""
        ),
        markdown(
            """### 3. Inspect the notebook and ask the agent to add a note"""
        ),
        code(
            """print(agent.run({\"action\": \"inspect\", \"name\": \"first_agent_notebook\"}))

note_result = agent.run(
    {
        \"action\": \"add_note\",
        \"name\": \"first_agent_notebook\",
        \"note\": \"Next time, add one example and explain what it demonstrates.\",
    }
)
print(note_result)
print(agent.run({\"action\": \"inspect\", \"name\": \"first_agent_notebook\"}))
"""
        ),
        markdown(
            """### 4. Check the agent's boundaries

The next cell runs small tests from `notebook_file_agent_tools.py`. They show that the agent validates its output, avoids overwriting a file, and rejects a path-like name. The temporary test folder is cleaned up automatically."""
        ),
        code(
            "check_boundaries(NotebookFileAgent)"
        ),
        markdown(
            """## Try it yourself

You see **TODO** wherever you have to do something. In a code cell, read the instruction and replace the three dots `...` **below it** with your code. Leave the lines marked `# given` as they are.

**TODO 1.** Add a `list` action that reports how many notebooks the agent can see (line 1 below).

**TODO 2.** Add a `rename` action, but make sure it refuses to replace an existing notebook (lines 2 and 3 below).

`StudyAgent(NotebookFileAgent)` means: the new agent can do everything the old one can, and you only add what is new.
"""
        ),
        code(
            """# TODO 1 and 2: replace the three dots ... in lines 1, 2 and 3. Then run this cell.

class StudyAgent(NotebookFileAgent):

    def list_notebooks(self):
        # TODO line 1: count the notebooks. Use len( ) and self.observe()
        return {"action": "listed", "notebooks": ...}

    def rename_notebook(self, name, new_name):
        old_path = self._path_for(name, must_exist=True)     # given: stops when the old notebook does not exist

        # TODO line 2: ask for the new path. Use self._path_for(new_name) without must_exist:
        #              then it refuses a name that is already taken.
        new_path = ...

        # TODO line 3: rename the file. Use old_path.rename( )
        ...

        return {"action": "renamed", "from": name, "to": new_name}

    def run(self, request):                                  # given: the new actions first, then the old ones
        if isinstance(request, dict) and request.get("action") == "list":
            return self.list_notebooks()
        if isinstance(request, dict) and request.get("action") == "rename":
            return self.rename_notebook(request.get("name"), request.get("new_name"))
        return super().run(request)


print("StudyAgent is ready to be tested.")
"""
        ),
        markdown(
            """**Done when** the next cell prints `PASS` three times. It works in a temporary folder, so your own files are safe."""
        ),
        code(
            "check_study_agent(StudyAgent)                    # given: the test of your new agent"
        ),
        markdown(
            """**TODO 3.** Change the starter code cell. Go back to `create_notebook` in part 1 and replace `print("Start experimenting here.")` with a small example from your own studies. Run part 1 again and create a new notebook with a **new name**: the agent refuses to overwrite the old one.

**TODO 4.** Draw the simple loop: task request → action choice → notebook change → result. Use paper and add a photo, or draw it with text.

**TODO 5, write.** Double-click this cell and answer. Keep it simple: the agent follows explicit rules; it does not understand arbitrary requests or run code in notebooks.

- *One limitation:*
- *One improvement I would make:*

**TODO 6, hand in:** the completed notebook, a screenshot or listing of the generated notebook file, and a short explanation of the agent's actions and safety checks.
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR
        / "labs"
        / CHAPTER_DIRS[2]
        / "extensions"
        / "Extension_Notebook_File_Agent.ipynb",
        "A Simple Agent for Notebook Files",
        2,
        "Beginner guided coding lab",
        "Create a small rule-based Python agent that safely creates, inspects, and annotates Jupyter notebook files.",
        cells,
    )


def chapter_3():
    cells = [
        markdown(
            """## Prescribed practical — search in Python

Implement breadth-first search (BFS), depth-first search (DFS), and A* on the same weighted graph. Define the state, legal transitions, start, goal, and path cost before comparing algorithms.

**Record:** path, cost, nodes expanded, and whether the search terminates. BFS is shortest by number of edges on unit-cost graphs; DFS is not generally optimal. A* uses `f(n) = g(n) + h(n)`.
"""
        ),
        code(
            """from collections import deque
from heapq import heappop, heappush

graph = {
    "A": [("B", 2), ("C", 3)],
    "B": [("D", 2), ("E", 4)],
    "C": [("D", 2)],
    "D": [("G", 2)],
    "E": [("G", 2)],
    "G": [],
}
heuristic = {"A": 5, "B": 4, "C": 4, "D": 2, "E": 2, "G": 0}
START, GOAL = "A", "G"
"""
        ),
        code(
            """def reconstruct_path(parent, goal):
    if goal not in parent:
        return None
    path = []
    node = goal
    while node is not None:
        path.append(node)
        node = parent[node]
    return list(reversed(path))


def breadth_first_search(graph, start, goal):
    frontier = deque([start])
    parent = {start: None}
    expanded = 0

    while frontier:
        node = frontier.popleft()
        expanded += 1
        if node == goal:
            return reconstruct_path(parent, goal), expanded
        for neighbor, _cost in graph.get(node, []):
            if neighbor not in parent:
                parent[neighbor] = node
                frontier.append(neighbor)
    return None, expanded
"""
        ),
        code(
            """def depth_first_search(graph, start, goal):
    frontier = [start]
    parent = {start: None}
    expanded = 0

    while frontier:
        node = frontier.pop()
        expanded += 1
        if node == goal:
            return reconstruct_path(parent, goal), expanded
        for neighbor, _cost in graph.get(node, []):
            if neighbor not in parent:
                parent[neighbor] = node
                frontier.append(neighbor)
    return None, expanded
"""
        ),
        code(
            """def a_star_search(graph, heuristic, start, goal):
    frontier = [(heuristic[start], 0, start)]
    best_cost = {start: 0}
    parent = {start: None}
    expanded = 0

    while frontier:
        _estimated_total, cost_so_far, node = heappop(frontier)
        if cost_so_far != best_cost.get(node):
            continue
        expanded += 1
        if node == goal:
            return reconstruct_path(parent, goal), expanded
        for neighbor, edge_cost in graph.get(node, []):
            new_cost = cost_so_far + edge_cost
            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                parent[neighbor] = node
                heappush(
                    frontier,
                    (new_cost + heuristic[neighbor], new_cost, neighbor),
                )
    return None, expanded


def path_cost(graph, path):
    if path is None:
        return None
    total = 0
    for left, right in zip(path, path[1:]):
        total += dict(graph[left])[right]
    return total
"""
        ),
        code(
            """results = {
    "BFS": breadth_first_search(graph, START, GOAL),
    "DFS": depth_first_search(graph, START, GOAL),
    "A*": a_star_search(graph, heuristic, START, GOAL),
}

for name, (path, expanded) in results.items():
    print(
        f"{name:>3}: path={path}, "
        f"cost={path_cost(graph, path)}, expanded={expanded}"
    )
"""
        ),
        code(
            """assert results["BFS"][0][0] == START and results["BFS"][0][-1] == GOAL
assert results["A*"][0] == ["A", "B", "D", "G"]
assert path_cost(graph, results["A*"][0]) == 6
assert path_cost(graph, results["DFS"][0]) == 7
assert breadth_first_search(graph, "G", "G")[0] == ["G"]

disconnected = {"S": [("A", 1)], "A": [], "G": []}
assert breadth_first_search(disconnected, "S", "G")[0] is None
print("Search checks passed.")
"""
        ),
        markdown(
            """## Analysis and extension

- Why can BFS return a shortest-edge path without returning a least-cost path on a weighted graph?
- Compare the paths and expansion counts. Here DFS finds a more expensive route; explain why one graph cannot establish general runtime.
- Check the heuristic values against true remaining costs. What property supports A* optimality?
- **Extension:** implement iterative deepening or greedy best-first search and compare its guarantees.

**Submission:** documented Python code, test cases, comparison table, heuristic rationale, and a brief limitations section.
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR / "labs" / CHAPTER_DIRS[3] / "extensions" / "Extension_Search_on_a_Small_Graph.ipynb",
        "BFS, DFS and A* Search",
        3,
        "Extension of the prescribed practical: complete code to read and to change",
        "Formulate a search problem, implement three search algorithms, and compare paths, costs, and search effort.",
        cells,
    )


def chapter_4():
    cells = [
        markdown(
            """## Tutorial practical — knowledge and inference

Represent a small course-prerequisite domain using facts and rules. Demonstrate a conclusion with a trace. Then calculate a simple Bayesian update to see how reasoning under uncertainty differs from deductive inference.
"""
        ),
        code(
            """facts = {"passed_programming", "enrolled_ai"}
rules = [
    ("R1", {"passed_programming", "enrolled_ai"}, "eligible_for_ai_lab"),
    ("R2", {"eligible_for_ai_lab", "submitted_safety_form"}, "may_start_lab"),
]


def forward_chain(initial_facts, rules):
    known = set(initial_facts)
    trace = []
    changed = True
    while changed:
        changed = False
        for rule_name, premises, conclusion in rules:
            if premises.issubset(known) and conclusion not in known:
                known.add(conclusion)
                trace.append((rule_name, sorted(premises), conclusion))
                changed = True
    return known, trace


known, trace = forward_chain(facts, rules)
print("Derived facts:", sorted(known))
for rule_name, premises, conclusion in trace:
    print(f"{rule_name}: {premises} -> {conclusion}")
"""
        ),
        code(
            """assert "eligible_for_ai_lab" in known
assert "may_start_lab" not in known
assert not any(item[2] == "may_start_lab" for item in trace)
print("No conclusion is derived without submitted_safety_form.")
"""
        ),
        markdown(
            """## Exercise — extend the knowledge base

Add the fact `submitted_safety_form` and run the inference again. Then remove `passed_programming`. Explain the difference between:

- a conclusion being derived;
- a proposition being false; and
- the knowledge base not containing enough information.

Document the vocabulary, rule assumptions and proof trace.
"""
        ),
        code(
            """facts_with_form = facts | {"submitted_safety_form"}
known_with_form, trace_with_form = forward_chain(facts_with_form, rules)
assert "may_start_lab" in known_with_form
print("With the form recorded:", "may_start_lab" in known_with_form)
"""
        ),
        markdown(
            """## Reasoning under uncertainty — Bayes' rule

Suppose a non-diagnostic weather sensor is positive. Let `Rain` be the event of rain:

- `P(Rain) = 0.20`
- `P(Positive | Rain) = 0.90`
- `P(Positive | not Rain) = 0.10`

These are teaching values, not real sensor specifications.
"""
        ),
        code(
            """prior_rain = 0.20
p_positive_given_rain = 0.90
p_positive_given_no_rain = 0.10

p_positive = (
    p_positive_given_rain * prior_rain
    + p_positive_given_no_rain * (1 - prior_rain)
)
p_rain_given_positive = p_positive_given_rain * prior_rain / p_positive

print(f"P(Positive) = {p_positive:.3f}")
print(f"P(Rain | Positive) = {p_rain_given_positive:.3f}")
assert round(p_rain_given_positive, 3) == 0.692
"""
        ),
        markdown(
            """## Reflection and submission

1. Which conclusion came from a logical rule, and which result depended on probabilities?
2. What assumptions are hidden in the rule base and probability values?
3. Sketch a semantic net, frame or ontology for one concept in the domain.

**Submission:** facts, rules, queries, inference trace, Bayes calculation, representation sketch, and assumptions.
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR / "labs" / CHAPTER_DIRS[4] / "Tutorial_01_Knowledge_and_Reasoning.ipynb",
        "Knowledge Representation and Reasoning",
        4,
        "Guided problem-solving tutorial",
        "Represent domain knowledge, trace a valid inference, and calculate a simple probabilistic update.",
        cells,
    )


def chapter_5():
    cells = [
        markdown(
            """## Prescribed practical — a small rule-based expert system

Build a bounded troubleshooting assistant for a fictional office printer. It provides low-risk checks and refers uncertain or safety-related cases to support staff. It does not repair hardware or make claims beyond its rules.

Your system must keep a trace of rules used and return “insufficient information” when it cannot justify advice.
"""
        ),
        code(
            """RULES = [
    ("R1", {"paper_jam"}, "follow_manufacturer_paper_jam_steps"),
    ("R2", {"printer_offline", "network_available"}, "check_printer_queue"),
    ("R3", {"low_toner"}, "request_toner_replacement"),
    ("R4", {"electrical_damage"}, "stop_use_and_contact_support"),
]


def infer_forward(observations, rules):
    known = set(observations)
    trace = []
    changed = True
    while changed:
        changed = False
        for rule_name, premises, conclusion in rules:
            if premises.issubset(known) and conclusion not in known:
                known.add(conclusion)
                trace.append((rule_name, tuple(sorted(premises)), conclusion))
                changed = True
    return known, trace


def recommend(observations):
    known, trace = infer_forward(observations, RULES)
    conclusions = [rule[2] for rule in trace]
    if not conclusions:
        conclusions = ["insufficient_information_contact_support"]
    return conclusions, trace
"""
        ),
        code(
            """observations = {"printer_offline", "network_available"}
conclusions, trace = recommend(observations)
print("Recommendations:", conclusions)
print("Explanation:")
for rule_name, premises, conclusion in trace:
    print(f"  {rule_name}: {premises} -> {conclusion}")
"""
        ),
        markdown(
            """## Tests — normal, incomplete and safety-sensitive cases

Add at least two rules of your own. Keep the system's scope narrow and cite the source of each rule in your report.
"""
        ),
        code(
            """normal, normal_trace = recommend({"paper_jam"})
unknown, unknown_trace = recommend({"printer_makes_noise"})
safety, safety_trace = recommend({"electrical_damage"})
combined, combined_trace = recommend(
    {"printer_offline", "network_available", "low_toner"}
)

assert "follow_manufacturer_paper_jam_steps" in normal
assert "insufficient_information_contact_support" in unknown
assert "stop_use_and_contact_support" in safety
assert "check_printer_queue" in combined and "request_toner_replacement" in combined
print("Normal, unknown, safety and multiple-rule tests passed.")
"""
        ),
        markdown(
            """## Design and evaluation tasks

1. Draw the system architecture: user interface, knowledge base, working memory, inference engine and explanation trace.
2. Implement backward chaining for one selected goal, or explain why forward chaining suits this rule set.
3. Add a test where multiple rules match and explain the conflict-resolution policy.
4. Identify missing knowledge, contradictory rules and a knowledge-maintenance process.

**Submission:** source code, rule table with sources, architecture diagram, trace examples, test table and limitations.
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR / "labs" / CHAPTER_DIRS[5] / "Lab_01_Rule_Based_Expert_System.ipynb",
        "Rule-Based Expert System",
        5,
        "Prescribed practical lab",
        "Represent domain knowledge as rules, run an inference process, explain conclusions, and test the system's limits.",
        cells,
    )


def chapter_6():
    cells = [
        markdown(
            """## Prescribed practical — neural network for a software-engineering task

This exercise uses a **synthetic** defect-proneness dataset to demonstrate a classification workflow. The data are not from a real codebase and results must not be presented as evidence about real software.

**Environment:** Python with PyTorch, scikit-learn and NumPy. Install the optional lab dependencies listed in `ch6_lab1_requirements.txt` if needed.

Workflow: define task → split data → fit preprocessing on training data → compare a baseline and MLP → evaluate with a confusion matrix, precision, recall and F1 → discuss limitations.
"""
        ),
        code(
            """import random

import numpy as np
import torch
from sklearn.datasets import make_classification
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

random.seed(7)
np.random.seed(7)
torch.manual_seed(7)
print("PyTorch:", torch.__version__)
print("Device: CPU (portable default)")
"""
        ),
        markdown(
            """## Create and split a synthetic dataset

Features stand in for code metrics. The label is an artificial binary target. In a real project, document label definitions, provenance, permissions and how records are grouped to prevent leakage.
"""
        ),
        code(
            """X, y = make_classification(
    n_samples=1600,
    n_features=8,
    n_informative=5,
    n_redundant=1,
    weights=[0.78, 0.22],
    class_sep=0.9,
    random_state=7,
)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=7
)
scaler = StandardScaler().fit(X_train)
X_train = scaler.transform(X_train).astype(np.float32)
X_test = scaler.transform(X_test).astype(np.float32)

print("Train/test:", X_train.shape, X_test.shape)
print("Positive rate (train/test):", y_train.mean().round(3), y_test.mean().round(3))
"""
        ),
        markdown(
            """## Build a baseline and a small multilayer perceptron

The majority-class baseline is a necessary reference for this imbalanced dataset. The MLP's output is a logit; `BCEWithLogitsLoss` combines sigmoid and binary cross-entropy stably.
"""
        ),
        code(
            """train_data = TensorDataset(
    torch.from_numpy(X_train),
    torch.tensor(y_train, dtype=torch.float32),
)
train_loader = DataLoader(train_data, batch_size=64, shuffle=True)
X_test_tensor = torch.from_numpy(X_test)


class DefectMLP(nn.Module):
    def __init__(self, input_size):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(input_size, 16),
            nn.ReLU(),
            nn.Linear(16, 8),
            nn.ReLU(),
            nn.Linear(8, 1),
        )

    def forward(self, features):
        return self.layers(features).squeeze(1)


model = DefectMLP(X_train.shape[1])
positive_weight = torch.tensor(
    [(y_train == 0).sum() / (y_train == 1).sum()],
    dtype=torch.float32,
)
loss_fn = nn.BCEWithLogitsLoss(pos_weight=positive_weight)
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
"""
        ),
        code(
            """for epoch in range(20):
    model.train()
    total_loss = 0.0
    for features, labels in train_loader:
        optimizer.zero_grad()
        logits = model(features)
        loss = loss_fn(logits, labels)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * len(labels)
    if (epoch + 1) % 5 == 0:
        print(f"epoch={epoch + 1:02d}, loss={total_loss / len(train_data):.4f}")
"""
        ),
        code(
            """model.eval()
with torch.no_grad():
    probabilities = torch.sigmoid(model(X_test_tensor)).numpy()

predictions = (probabilities >= 0.5).astype(int)
matrix = confusion_matrix(y_test, predictions, labels=[0, 1])
tn, fp, fn, tp = matrix.ravel()
precision = tp / (tp + fp) if tp + fp else 0.0
recall = tp / (tp + fn) if tp + fn else 0.0
f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
baseline_accuracy = max(np.mean(y_test == 0), np.mean(y_test == 1))

print("Confusion matrix [ [TN, FP], [FN, TP] ]:")
print(matrix)
print(f"Precision={precision:.3f}, Recall={recall:.3f}, F1={f1:.3f}")
print(f"Majority baseline accuracy={baseline_accuracy:.3f}")
"""
        ),
        markdown(
            """## Analysis and extension

1. Why can accuracy be misleading for this class distribution?
2. Change the decision threshold and describe the precision/recall trade-off.
3. Identify at least two forms of leakage that could inflate results in a real repository dataset.
4. What should happen when the model is uncertain or predicts a potentially serious defect?
5. Replace synthetic data only with a documented, authorized dataset; split by project or time when appropriate.

**Submission:** task/data card, split and preprocessing details, baseline, architecture/training configuration, metrics, error analysis, limitations and responsible-use recommendation.
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR / "labs" / CHAPTER_DIRS[6] / "Lab_01_Neural_Network_for_Software_Engineering.ipynb",
        "Neural Network for a Software-Engineering Task",
        6,
        "Prescribed practical lab",
        "Train and evaluate a small neural network on a synthetic defect-proneness task, then explain its limitations.",
        cells,
    )


def chapter_7_cnn():
    cells = [
        markdown(
            """## Prescribed practical — CNN image classification

Train a small convolutional neural network on scikit-learn's built-in handwritten-digits dataset (8×8 grayscale images). The dataset is small and intended for teaching; it is not a benchmark for deployment.

**Environment:** PyTorch, scikit-learn and NumPy. See `ch7_lab1_requirements.txt`.

Keep a stratified train/validation/test split. Use the validation set for training choices; report final results on the held-out test set.
"""
        ),
        code(
            """import numpy as np
import torch
from sklearn.datasets import load_digits
from sklearn.model_selection import train_test_split
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

torch.manual_seed(11)
np.random.seed(11)

digits = load_digits()
images = (digits.images / 16.0).astype(np.float32)[:, None, :, :]
labels = digits.target.astype(np.int64)

X_train, X_holdout, y_train, y_holdout = train_test_split(
    images, labels, test_size=0.30, stratify=labels, random_state=11
)
X_val, X_test, y_val, y_test = train_test_split(
    X_holdout, y_holdout, test_size=0.50, stratify=y_holdout, random_state=11
)
print("Train / validation / test:", len(X_train), len(X_val), len(X_test))
"""
        ),
        code(
            """def make_loader(images, labels, shuffle=False):
    dataset = TensorDataset(
        torch.from_numpy(images),
        torch.from_numpy(labels),
    )
    return DataLoader(dataset, batch_size=64, shuffle=shuffle)


train_loader = make_loader(X_train, y_train, shuffle=True)
val_loader = make_loader(X_val, y_val)
test_loader = make_loader(X_test, y_test)


class SmallCNN(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 16, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            nn.Conv2d(16, 32, kernel_size=3, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(),
            nn.Linear(32 * 2 * 2, 64),
            nn.ReLU(),
            nn.Linear(64, 10),
        )

    def forward(self, images):
        return self.classifier(self.features(images))


model = SmallCNN()
loss_fn = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.003)
"""
        ),
        code(
            """def evaluate_accuracy(model, loader):
    model.eval()
    correct = total = 0
    with torch.no_grad():
        for batch_images, batch_labels in loader:
            predictions = model(batch_images).argmax(dim=1)
            correct += (predictions == batch_labels).sum().item()
            total += len(batch_labels)
    return correct / total


baseline_label = int(np.bincount(y_train).argmax())
baseline_accuracy = float(np.mean(y_test == baseline_label))
print(f"Majority-class baseline test accuracy: {baseline_accuracy:.3f}")


for epoch in range(8):
    model.train()
    for batch_images, batch_labels in train_loader:
        optimizer.zero_grad()
        loss = loss_fn(model(batch_images), batch_labels)
        loss.backward()
        optimizer.step()
    if (epoch + 1) % 2 == 0:
        print(
            f"epoch={epoch + 1:02d}, "
            f"validation_accuracy={evaluate_accuracy(model, val_loader):.3f}"
        )
"""
        ),
        code(
            """test_accuracy = evaluate_accuracy(model, test_loader)
print(f"Held-out test accuracy: {test_accuracy:.3f}")
print(f"Majority baseline accuracy: {baseline_accuracy:.3f}")
assert 0.0 <= test_accuracy <= 1.0
"""
        ),
        markdown(
            """## Analysis and extension

1. Draw the network and calculate the feature-map dimensions after each convolution and pooling layer.
2. Compare against a simple baseline (for example, most frequent class or a small fully connected model).
3. Inspect misclassified test images. Which digit pairs are confused and why might image resolution matter?
4. Change one design choice at a time; do not use test accuracy to tune the model.

**Submission:** dataset/split description, architecture diagram, training record, test result, baseline comparison, examples of errors and limitations.
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR / "labs" / CHAPTER_DIRS[7] / "Lab_01_CNN_Image_Classification.ipynb",
        "CNN Image Classification",
        7,
        "Prescribed practical lab",
        "Build, train and evaluate a CNN for image classification using a small reproducible dataset.",
        cells,
    )


def chapter_7_rnn():
    cells = [
        markdown(
            """## Prescribed practical — RNN sequence prediction

Generate a deterministic synthetic time series and train a recurrent neural network to predict its next value from a fixed-length window. Compare against a persistence baseline (predict the last observed value).

**Environment:** PyTorch and NumPy. See `ch7_lab2_requirements.txt`.

The evaluation is rolling one-step-ahead: each test prediction may use the preceding observed values. It is not a recursive long-horizon forecast.
"""
        ),
        code(
            """import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

np.random.seed(17)
torch.manual_seed(17)

time = np.arange(600, dtype=np.float32)
series = (
    np.sin(2 * np.pi * time / 36)
    + 0.35 * np.sin(2 * np.pi * time / 11)
).astype(np.float32)
window = 24
train_end = 360
validation_end = 420


def make_windows(values, first_target, last_target, window):
    features, targets = [], []
    for target_index in range(first_target, last_target):
        features.append(values[target_index - window:target_index])
        targets.append(values[target_index])
    x = np.asarray(features, dtype=np.float32)[:, :, None]
    y = np.asarray(targets, dtype=np.float32)[:, None]
    return x, y


X_train, y_train = make_windows(series, window, train_end, window)
X_val, y_val = make_windows(series, train_end, validation_end, window)
X_test, y_test = make_windows(series, validation_end, len(series), window)
print("Train/validation/test windows:", X_train.shape, X_val.shape, X_test.shape)
"""
        ),
        code(
            """train_data = TensorDataset(
    torch.from_numpy(X_train),
    torch.from_numpy(y_train),
)
train_loader = DataLoader(train_data, batch_size=32, shuffle=True)
val_data = TensorDataset(torch.from_numpy(X_val), torch.from_numpy(y_val))
val_loader = DataLoader(val_data, batch_size=32)
X_test_tensor = torch.from_numpy(X_test)


class SequenceRNN(nn.Module):
    def __init__(self, hidden_size=32):
        super().__init__()
        self.rnn = nn.RNN(
            input_size=1,
            hidden_size=hidden_size,
            batch_first=True,
        )
        self.output = nn.Linear(hidden_size, 1)

    def forward(self, sequence):
        _all_steps, hidden = self.rnn(sequence)
        return self.output(hidden[-1])


model = SequenceRNN()
loss_fn = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
"""
        ),
        code(
            """def evaluate_mse(model, loader):
    model.eval()
    total_loss = 0.0
    with torch.no_grad():
        for batch_x, batch_y in loader:
            total_loss += loss_fn(model(batch_x), batch_y).item() * len(batch_x)
    return total_loss / len(loader.dataset)


best_validation_mse = float("inf")
best_state = None
for epoch in range(20):
    model.train()
    total_loss = 0.0
    for batch_x, batch_y in train_loader:
        optimizer.zero_grad()
        predictions = model(batch_x)
        loss = loss_fn(predictions, batch_y)
        loss.backward()
        optimizer.step()
        total_loss += loss.item() * len(batch_x)
    if (epoch + 1) % 5 == 0:
        validation_mse = evaluate_mse(model, val_loader)
        print(
            f"epoch={epoch + 1:02d}, "
            f"train_mse={total_loss / len(train_data):.4f}, "
            f"validation_mse={validation_mse:.4f}"
        )
        if validation_mse < best_validation_mse:
            best_validation_mse = validation_mse
            best_state = {
                name: tensor.detach().clone()
                for name, tensor in model.state_dict().items()
            }

assert best_state is not None
model.load_state_dict(best_state)
"""
        ),
        code(
            """model.eval()
with torch.no_grad():
    predictions = model(X_test_tensor).numpy().ravel()

actual = y_test.ravel()
baseline = X_test[:, -1, 0]
model_mae = np.mean(np.abs(predictions - actual))
baseline_mae = np.mean(np.abs(baseline - actual))

print(f"RNN test MAE: {model_mae:.4f}")
print(f"Persistence baseline MAE: {baseline_mae:.4f}")
assert np.isfinite(model_mae) and np.isfinite(baseline_mae)
"""
        ),
        markdown(
            """## Analysis and extension

1. Why is a chronological split more appropriate than shuffling overlapping windows?
2. Does the RNN outperform persistence? If not, what does that say about this task/model?
3. Change the window length or hidden size, select using validation results, and consult the test period only for the final comparison.
4. Compare the basic RNN with an LSTM or GRU as an extension.
5. Explain how this rolling one-step evaluation differs from recursive multi-step forecasting.

**Submission:** sequence definition, split strategy, model diagram/configuration, baseline and RNN MAE, experiment notes and limitations.
"""
        ),
    ]
    return make_notebook(
        COURSE_DIR / "labs" / CHAPTER_DIRS[7] / "Lab_02_RNN_Sequence_Prediction.ipynb",
        "RNN Sequence Prediction",
        7,
        "Prescribed practical lab",
        "Build and evaluate an RNN for one-step-ahead time-series prediction, comparing it with a simple baseline.",
        cells,
    )


def generate_chapter2_notebook():
    return chapter_2()


def generate_notebook_file_agent():
    return chapter_2_notebook_file_agent()


def main():
    creators = [
        chapter_1,
        chapter_2,
        chapter_2_robot_labs,
        chapter_2_notebook_file_agent,
        chapter_2_ninety_minute_lab,
        chapter_2_colab_lab,
        chapter_3,
        chapter_4,
        chapter_5,
        chapter_6,
        chapter_7_cnn,
        chapter_7_rnn,
        chapters_3_to_7_robot_labs,
    ]
    for create in creators:
        create()


if __name__ == "__main__":
    main()
