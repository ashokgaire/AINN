"""Full solutions of the Chapter 2 notebooks, for the lecturer.

Writes one copy of every notebook into lab_solutions/02_Intelligent_Agents/, named ..._full_solution.ipynb.
Each copy has the text of the student notebook, with the gaps filled, the hidden answers open and the written
questions answered. Build the student notebooks first, because the copies start from those files.

    python chapter2_solutions.py             writes the copies without outputs
    python chapter2_solutions.py run         also runs them, so that the outputs are saved (needs nbclient and, for
                                             Lab 4, gymnasium and matplotlib; for the restaurant extension also
                                             langchain, transformers and torch)
    python chapter2_solutions.py run Lab_0   only the notebooks with this text in their name

The answers of the five robot labs are in scripts/chapter2/robot_labs/lab1.py to lab5.py, next to their questions.
The answers of the tutorial and of the extension labs are in this file.
"""
import base64
import re
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

import nbformat as nbf

from chapter2.robot_labs import lab1, lab2, lab3, lab4, lab5
from chapter2.robot_labs.parts import solution_setup

COURSE = Path(__file__).resolve().parent.parent
LABS = COURSE / "labs" / "02_Intelligent_Agents"
OUT = COURSE / "lab_solutions" / "02_Intelligent_Agents"      # never inside labs/, because students get that folder

# ---------------------------------------------------------------- the missing code, gap by gap
GAPS = {
    "Tutorial_01_Intelligent_Agent_Design": {},
    "Extension_Notebook_File_Agent": {
        "# TODO 1 and 2": ["len(self.observe())", "self._path_for(new_name)", "old_path.rename(new_path)"],
    },
    "Extension_Vacuum_Agents_90_Minutes": {
        "# TODO practice": ['"Full solution"'],
        "# TODO Task 1": ["world.percept()", "agent(percept)", "world.do(action)"],
        "# TODO Task 2": ["percept.dirty", '"SUCK"', "random.choice(percept.free)"],
        "# TODO Task 3": ["self.visited.add(percept.place)", "next_place(percept.place, d) not in self.visited", '"STOP"'],
        "# TODO Task 4": ["10 * world.cleaned", "1 * world.steps", "points - cost"],
        "# TODO Task 5": ["p * value", "expected(routes[name]) > expected(routes[best])"],
        "# TODO Bonus": ["self.visited = {percept.place}"],
    },
    "Extension_Restaurant_Agents_Colab": {
        "# TODO practice": ['"Full solution"'],
        "# TODO Task 1": ['"table" in text', "number_in(text)", '"order" in text', 'order_food, {"dish": dish_in(text), "quantity": number_in(text)}'],
        "# TODO Task 2": ["waiter(message)", "action(**details)"],
        "# TODO Task 3": ["model", "tools", "JOB"],
        "# TODO Task 4": ["Tell today's special dish. Use it when the customer asks for a recommendation.",
                          '"Today\'s special is jhol momo, momo in a hot sesame soup."', "tools.append(tool(today_special))"],
        "# TODO Task 5": ["random.randrange(4)", "np.argmax(Q[state])"],
        "# TODO Task 6": ["got - guess", "guess + 0.5 * surprise"],
        "# TODO Bonus": ["Send the robot to bring the food. Use it when the customer asks where the food is.",
                         'f"The robot brought the food to the {end} in {len(states) - 1} moves."'],
    },
}

# ---------------------------------------------------------------- other changes in code cells: (old, new)
CODE = {
    "Extension_Notebook_File_Agent": [
        solution_setup("notebook_file_agent_tools", "02_Intelligent_Agents/extensions"),
        ("nbf.v4.new_code_cell('print(\"Start experimenting here.\")')",
         "# TODO 3 solved: a small example from a student's own studies\n"
         "                nbf.v4.new_code_cell('scores = [72, 85, 64, 90]\\nprint(\"average:\", sum(scores) / len(scores))')"),
    ],
    "Extension_Vacuum_Agents_90_Minutes": [
        ("import random\n\ntry:", "import random\nimport sys\n\nsys.path.append(\"../../labs/02_Intelligent_Agents/extensions\")      # only in this copy: vacuum_tools.py is there\n\ntry:"),
    ],
    "Extension_Restaurant_Agents_Colab": [
        solution_setup("restaurant_tools", "02_Intelligent_Agents/extensions"),
        ("# TODO (1 min): make a second move. Write print(env.step(1)) below this line and run the cell again.",
         "# the second move: 1 means down\nprint(env.step(1))"),
        ("# TODO: keep step=-6, because the manager wants it. Add ONE more setting inside the brackets,\n"
         "#       either table= or puddle= with a number of your choice. Then run this cell.\n"
         "env = new_restaurant(step=-6)",
         "# a puddle must hurt more than the long way to the table\nenv = new_restaurant(step=-6, puddle=-50)"),
    ],
}

# ---------------------------------------------------------------- answers to the written questions: (text in the cell, answer)
LOOP = """```text
              percept: (room A, dirty)
   +-------------------------------------------+
   |                                           v
+--+-----------------+              +----------+---------+
|  ENVIRONMENT       |              |  AGENT             |
|  rooms A and B,    |              |  sensor: reads the |
|  dirt              |              |  room and the dirt |
|                    |              |  program: chooses  |
|                    |              |  actuator: wheels  |
|                    |              |  and suction       |
+--+-----------------+              +----------+---------+
   ^                                           |
   +-------------------------------------------+
              action: CLEAN, LEFT, RIGHT, STOP
```"""

TEXT = {
    "Tutorial_01_Intelligent_Agent_Design": [
        ("**TODO 1. Classify the world.**", """
| Question | Answer | Reason |
|---|---|---|
| observable or partially observable? | **partially observable** | The sensor reads only the current room. The agent cannot see the dirt in the other room. |
| deterministic or stochastic? | **deterministic** | The same action in the same state always has the same result. `CLEAN` never fails. |
| episodic or sequential? | **sequential** | A move decides which room the agent can clean next. |
| static or dynamic? | **static** | Nothing changes while the agent decides, and dirt does not come back during a run. |
| discrete or continuous? | **discrete** | Two rooms, four actions, and counted steps. |
| single-agent or multi-agent? | **single-agent** | Nobody else acts in this world. |
"""),
        ("**TODO 2. Find the limits.**", """
**TODO 2.**

- *Simple-reflex agent:* it never stops. It sees one room and has no memory, so it cannot know that both rooms are clean. The trace shows that it keeps moving between clean rooms.
- *Model-based agent:* it trusts its memory. A room counts as finished as soon as it was visited, so the agent never looks again.
- *If dirt can reappear:* the model-based agent stops too early and leaves the new dirt. The reflex agent finds it, because it never stops, but it wastes many moves. A better agent remembers **when** it saw each room and goes back after some time. The first code cell below runs both agents in such a world.

**TODO 3.**

- *My new measure:* 10 points for each room that is clean at the end, minus 1 point for every action except `STOP`.
- *What changes:* every useless move now costs points, so stopping at the right moment becomes important. The second code cell below counts it. If every action costs more than a clean room is worth, for example 12 points, the rational choice is to do nothing.

**TODO 4.**

""" + LOOP + """

**TODO 5, the rationality argument.** For this measure and this world the model-based agent is rational. It cleans the room it stands in, makes the one move that it needs to see the other room, cleans it and stops. No shorter plan can clean both rooms when both are dirty. It stays rational only while dirt does not come back: with a different world, the same program can be a bad choice.
"""),
    ],
    "Extension_Notebook_File_Agent": [
        ("**TODO 3.** Change the starter code cell.", """
**TODO 3.** The change is in part 1 of this copy: the new starter cell calculates an average. If you run part 2 a second time, the agent stops with `FileExistsError`. That is correct, because it refuses to overwrite. Use a new name, or delete the folder `notebook_agent_workspace`.

**TODO 4.**

```text
task request  -->  action choice  -->  notebook change  -->  result
(a dictionary)     (run: if ...)       (a file on disk)      (a dictionary)
     ^                                                          |
     +------------ the user reads it and asks again ------------+
```

**TODO 5.**

- *One limitation:* it knows only the exact words `create`, `inspect`, `add_note`, `list` and `rename`. "Please make a notebook" is an error for it.
- *One improvement:* a language model could turn a sentence into the task dictionary. The safety checks stay in the Python code, so a wrong request still cannot overwrite a file. The restaurant extension lab works in this way.

**TODO 6, the explanation.** The agent observes its folder, chooses one action by comparing words, changes one file and reports the result. Three checks keep it safe: it accepts only simple names, so it cannot leave its folder. It does not follow links. It never replaces a notebook that already exists.
"""),
    ],
    "Extension_Vacuum_Agents_90_Minutes": [
        ("**TODO, predict.** Which agent wins", "The **memory** agent wins with 33 points. *Go right* gets −80. The reflex agent moves at random, so its score changes a little in every run: usually it is between −12 and −20. Both are below zero, because they use all 80 steps. The memory agent cleans everything in about 47 steps and stops."),
        ("**TODO, predict.** Which route will the agent take now", "**A, the main road.** The expected scores are now A 64.7, B 61.1 and C 55.9. For the parcel it was C with 77.9."),
        ("**Think further.**", "No. The memory agent has the higher score (about 56 against 48), although it leaves about 10 dirty squares and the patrol agent only 2. The measure pays once for each cleaned square and charges for every step, so patrolling all day is expensive. If a clean flat matters more, subtract points for dust that is left, for example `10 * world.cleaned - world.steps - 5 * len(world.dust)`."),
    ],
    "Extension_Restaurant_Agents_Colab": [
        ("**TODO, predict.** How many of the eight", "**4 of 8.** The rules catch the four sentences with *menu*, *table*, *order* and *bill*. The other four customers use different words."),
        ("**TODO, predict.** Will it be better or worse", "**Better: 8 of 8** in our run. The model understands the four sentences that no rule fits. It is also much slower than the rules."),
        ("**TODO, check the bill yourself:**", "2 × 180 + 1 × 40 = **Rs 400**. With two wishes in one sentence, look at the tickets: a small model sometimes writes only one of the two."),
        ("**TODO, look at your second move.**", "The robot is on square **6** and gets **−10** points. It slipped in a puddle, so the third value is `True`: this try is over."),
        ("**TODO, run** the cell a few times.", "Almost never. A random walk from the kitchen reaches the table in about 4 of 1000 tries. All other tries end in a puddle."),
        ("**TODO, predict.** What will the robot do?", "It jumps into the nearest puddle, after 2 moves. The next text explains why this is the better plan for these points."),
    ],
}

# ---------------------------------------------------------------- extra cells at the end: solutions that need code
EXTRA = {
    "Tutorial_01_Intelligent_Agent_Design": [
        ("markdown", "### Code for TODO 2: the dirt comes back\n\nRoom A gets dirty again after the third action. Both agents start in the same world."),
        ("code", '''class DirtyAgainWorld(VacuumWorld):
    """The same two rooms, but room A gets dirty again after the third action."""

    def __init__(self):
        super().__init__()
        self.actions = 0

    def step(self, action):
        super().step(action)
        self.actions += 1
        if self.actions == 3:
            self.dirty.add("A")


def run_in(world, agent, max_steps=8):
    memory, actions = {"visited": set()}, []
    for _ in range(max_steps):
        action = agent(world.perceive(), memory)
        actions.append(action)
        if action == "STOP":
            break
        world.step(action)
    return actions, sorted(world.dirty)


for name, agent in (("simple reflex", simple_reflex_agent), ("model-based", model_based_agent)):
    actions, dirt_left = run_in(DirtyAgainWorld(), agent)
    print(f"{name:<14} {' '.join(actions)}")
    print(f"{'':<14} dirt left: {dirt_left}")'''),
        ("markdown", "### Code for TODO 3: a measure with energy"),
        ("code", '''def score(trace, world, cost_per_action=1):
    """10 points for each clean room at the end, minus the energy of every action except STOP."""
    clean_rooms = len(VacuumWorld.rooms) - len(world.dirty)
    used = sum(action != "STOP" for _step, _percept, action, _dirt in trace)
    return 10 * clean_rooms - cost_per_action * used


for name, agent in (("simple reflex", simple_reflex_agent), ("model-based", model_based_agent)):
    world, trace = simulate(agent, max_steps=8)
    print(f"{name:<14} score {score(trace, world)}")

# When every action costs 12 points, even one clean room (10 points) is not worth the work.
both, both_trace = simulate(model_based_agent)
print("cost 12, clean both rooms:", score(both_trace, both, cost_per_action=12))
print("cost 12, do nothing:      ", 0)'''),
    ],
}

# ---------------------------------------------------------------- the five robot labs bring their own answers
for _number, _lab in enumerate((lab1, lab2, lab3, lab4, lab5), 1):
    GAPS[_lab.NAME] = {key: answers for key, (_, answers) in _lab.TASKS.items() if answers}
    TEXT[_lab.NAME], CODE[_lab.NAME] = list(_lab.TEXT), [solution_setup(f"ch2_lab{_number}_tools", "02_Intelligent_Agents"), *_lab.CODE]

NOTE = """**Full solution, for the lecturer.** This is the student notebook with every gap filled, all hidden answers open and the written questions answered. In the code, the comment `# line 1` stands where students see `# TODO line 1`. Model answers start with **Answer**. The outputs are saved. A saved animation plays only once: run the cell to play it again with a click."""


def fill(source, answers):
    """Put the answers into the gaps (the three dots outside comments), in order."""
    left, lines = list(answers), []
    for line in source.split("\n"):
        if re.match(r"\s*# TODO (Task|Bonus|practice|poster|1 and 2)", line):
            continue  # the instruction for the whole cell
        if not line.lstrip().startswith("#"):
            while left and "..." in line:
                line = line.replace("...", left.pop(0), 1)
        if lines and re.match(r"\s*# line \d", lines[-1]) and re.match(r"\s*#      +\S", line):
            line = line.replace("#     ", "#", 1)  # the second line of an instruction moves left with the first
        lines.append(line.replace("# TODO line", "# line"))
    if left:
        raise ValueError(f"Too many answers: {left}")
    return "\n".join(lines).strip("\n")


def solve(name):
    """The full solution of one notebook, without outputs."""
    folder = LABS / "extensions" if name.startswith("Extension") else LABS
    notebook = nbf.read(folder / f"{name}.ipynb", as_version=4)
    gaps, texts, changes = dict(GAPS[name]), list(TEXT[name]), list(CODE.get(name, []))
    cells = []
    for cell in notebook.cells:
        if cell.cell_type == "code":
            for key in [k for k in gaps if re.search(rf"^{re.escape(k)}\b", cell.source, re.M)]:
                cell.source = fill(cell.source, gaps.pop(key))
            for change in [c for c in changes if c[0] in cell.source]:
                cell.source = cell.source.replace(*change)
                changes.remove(change)
            # without the word TODO, the second line of an instruction moves five places to the left
            cell.source = re.sub(r"(# TODO (?:lines?|Challenge)\b[^\n]*\n\s*#) {5}( {9,}\S)", r"\1\2", cell.source)
            cell.source = re.sub(r"# TODO (lines?|Challenge)\b", r"# \1", cell.source)
            cell.outputs, cell.execution_count = [], None
            cells.append(cell)
            continue
        cell.source = cell.source.replace("<details>", "<details open>")
        found = [item for item in texts if item[0] in cell.source]
        cells.append(cell)
        for item in found:
            texts.remove(item)
            answer = item[1].strip()
            block = nbf.v4.new_markdown_cell(f"**Answer**\n\n{answer}" if "\n" in answer else f"**Answer.** {answer}")
            block.id = f"answer-{len(cells):02d}"
            cells.append(block)
    if gaps or texts or changes:
        raise ValueError(f"{name}: no place found for {list(gaps) + [x[0] for x in texts] + [x[0] for x in changes]}")
    for n, (kind, source) in enumerate(EXTRA.get(name, [])):
        cell = nbf.v4.new_markdown_cell(source) if kind == "markdown" else nbf.v4.new_code_cell(source)
        cell.id = f"extra-{n:02d}"
        cells.append(cell)
    cells[0].source = re.sub(r"\A(# [^\n]+)", r"\1 (full solution)", cells[0].source)
    note = nbf.v4.new_markdown_cell(NOTE)
    note.id = "solution-note"
    cells.insert(1, note)
    notebook.cells = cells
    if "colab" in notebook.metadata:
        notebook.metadata["colab"]["name"] = f"{name}_full_solution.ipynb"
    nbf.validate(notebook)
    return notebook


def picture(match):
    """One inline drawing as an <img>. JupyterLab removes inline SVG from saved outputs until the cell is run again."""
    svg = match.group(0)
    head = svg[: svg.index(">")]
    style = re.search(r"style='([^']*)'", head)
    width = re.search(r"\bwidth='(\d+)'", head)
    svg = svg.replace("<svg ", "<svg xmlns='http://www.w3.org/2000/svg' font-family='Lato, Segoe UI, Roboto, Noto Sans, sans-serif' ", 1)
    ET.fromstring(svg)  # an image must be well-formed XML, so stop here if it is not
    data = base64.b64encode(svg.encode()).decode()
    return (f"<img alt='drawing from this run' src='data:image/svg+xml;base64,{data}'"
            + (f" width='{width.group(1)}'" if width else "")
            + (f" style='{style.group(1).replace('cursor:pointer', '').strip(';')}'" if style else "") + ">")


def run(notebook, name):
    """Run every cell and keep the outputs. The libraries must be installed already."""
    from nbclient import NotebookClient

    for cell in notebook.cells:
        if cell.cell_type == "code":
            cell.source = cell.source.replace("\n%pip install", "\n# %pip install")
    with tempfile.TemporaryDirectory() as folder:
        place = Path(folder) / "lab_solutions" / "02_Intelligent_Agents"  # the file agent writes files, so nothing runs in the real folder
        place.mkdir(parents=True)
        (Path(folder) / "labs").symlink_to(COURSE / "labs", target_is_directory=True)  # ../../labs holds the tools files
        NotebookClient(notebook, timeout=900, kernel_name="python3", resources={"metadata": {"path": str(place)}}).execute()
    for cell in notebook.cells:
        cell.metadata.pop("execution", None)
        if cell.cell_type == "code":
            cell.source = cell.source.replace("\n# %pip install", "\n%pip install")
            for output in cell.outputs:
                if "text/html" in output.get("data", {}):
                    output.data["text/html"] = re.sub(r"<svg .*?</svg>", picture, output.data["text/html"], flags=re.S)
    notebook.metadata["language_info"] = {"name": "python"}


def main(execute=False, only=""):
    OUT.mkdir(parents=True, exist_ok=True)
    for name in [n for n in GAPS if only in n]:
        notebook = solve(name)
        if execute:
            run(notebook, name)
        path = OUT / f"{name}_full_solution.ipynb"
        nbf.write(notebook, path)
        print(f"Created: {path} ({len(notebook.cells)} cells{', with outputs' if execute else ''})")


if __name__ == "__main__":
    words = [word for word in sys.argv[1:] if word != "run"]
    main(execute="run" in sys.argv[1:], only=words[0] if words else "")
