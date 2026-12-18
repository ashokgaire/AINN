"""Pieces that all five lab notebooks share."""
import base64
import re
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
SETUP = "SETUP"          # the builder puts the import of the tools file here


def tools_file(lab, code):
    """The text of the Python file that a lab and its solution import: the campus, the pictures, the simulation and the checks."""
    return (f'"""Tools for the notebook {lab}: the campus, the pictures, the simulation and the checks.\n\n'
            f"Keep this file in the same folder as the notebook. You do not need to read it or to change it.\n"
            f'It is written by a script of the course, so changes are lost when the labs are built again.\n"""\n{code}\n')


def setup_cell(module, ready):
    """The first code cell: it only imports the tools file."""
    return f'''# given: loads the campus, the pictures, the simulation and the checks from the file {module}.py
try:
    from {module} import *

    print("{ready}")
except ModuleNotFoundError as error:
    if error.name != "{module}":
        raise
    print("Put the file {module}.py into the same folder as this notebook, then run this cell again.")
    print("In Colab: click the folder symbol on the left and upload the file there.")'''


def solution_setup(module, folder):
    """In the solutions: the tools file stays in the folder of the student lab, so there is only one copy of it."""
    return (f"try:\n    from {module} import *",
            f"import sys\n\nsys.path.append(\"../../labs/{folder}\")      # only in this copy: {module}.py is there\n\ntry:\n    from {module} import *")


HOW = """
### How this lab works

Every part follows the same four steps: **observe** the world, **predict** what the robot will do, **experiment**, and **explain** the result.

| You see | What you do |
|---|---|
| `# TODO line 1: ...` in a code cell | Read the instruction. Replace the three dots `...` below it with your code. |
| `# given` in a code cell | Leave this line as it is. |
| **TODO, write** | Double-click the text cell and type your answer. |

After a code task, run its cell with **Shift + Enter**. The check shows **Done**, **Not yet** with the line to look at, or **TODO** if three dots are still there. Stuck for three minutes? Open the **Hint**, and after that the **Solution**.

**Running a simulation earns no marks by itself.** Marks are for your predictions, your observations and your reasons. A wrong prediction with a good explanation is a good answer.
"""


def md(text):
    return ("markdown", text.strip("\n"), {})


def narrow(source, width=94):
    """Break long comments, so that students read every instruction without scrolling sideways."""
    out = []
    for line in source.split("\n"):
        indent, text = re.match(r"(\s*)(.*)", line).groups()
        if len(line) <= width:
            out.append(line)
        elif text.startswith("# "):
            label = re.match(r"# (TODO )?(line \d: |Task \d: |Challenge \d: |practice: )?", text).group(0)
            room, rows = width - len(indent) - len(label), []
            for sentence in re.split(r"(?<=[.?]) ", text[len(label):]):      # a new line starts with a new sentence if it can
                if rows and len(rows[-1]) + 1 + len(sentence) <= room:
                    rows[-1] += " " + sentence
                else:
                    rows += textwrap.wrap(sentence, room)
            out += [indent + label + rows[0]] + [f"{indent}#{' ' * (len(label) - 1)}{row}" for row in rows[1:]]
        elif found := re.match(r"(.*?\S)\s{2,}(# .*)$", line):
            before, comment = found.groups()
            out += [f"{before}  {comment}"] if len(before) + len(comment) + 2 <= width else [indent + comment, before]
        else:
            out.append(line)
    return "\n".join(out)


def code(text, **metadata):
    return ("code", narrow(text.strip("\n")), metadata)


def art(name, alt):
    """An infographic, stored in the text as Colab stores its own pictures."""
    data = base64.b64encode((HERE / "art" / f"{name}.png").read_bytes()).decode()
    return ("markdown", f"![{alt}](data:image/png;base64,{data})", {})


def fold(title, text):
    return f"<details>\n<summary><b>{title}</b></summary>\n\n{text.strip()}\n\n</details>"


def fill(source, answers):
    """Put the answers into the gaps (the three dots outside comments), in order."""
    left, lines = list(answers), []
    for line in source.strip("\n").split("\n"):
        if re.match(r"\s*# TODO (Task|practice)", line):
            continue                                   # the instruction for the whole cell
        if not line.lstrip().startswith("#"):
            while left and "..." in line:
                line = line.replace("...", left.pop(0), 1)
        lines.append(line.replace("# TODO line", "# line"))
    if left:
        raise ValueError(f"Too many answers: {left}")
    return "\n".join(lines).strip("\n")


def solution(task, why):
    """The folded solution under a task: the filled code without the check, then the reason for each line."""
    body = re.split(r"\n\n\n(?=check_|\w+ = check_|race)", fill(*task))[0]
    return fold("Solution", f"```python\n{narrow(body)}\n```\n\n{why.strip()}")


def setup(text="", before=()):
    return [md("## Start (0–5 min)\n\nRun the next cell once. It loads the campus, the pictures, the simulation and the checks from a Python file that must be in the same folder as this notebook." + (" " + text if text else "")),
            *before, code(SETUP)]


def checkpoint(number):
    return [md(f"### Checkpoint\n\nFour questions with immediate feedback. Try them without looking back.\n\n**TODO, write** your result after the last question: *__ of 4 correct. The question I had to think about most:*"),
            code(f"checkpoint({number})")]


def report(lab, tasks):
    return code(f"report({lab!r}, {tasks!r})")


def submit(what, marks, after=""):
    rows = "\n".join(f"| {name} | {points} |" for name, points in marks)
    return md(f"""
### Submission

**TODO, hand in** this notebook with all outputs: {what}. In Colab: File → Download → Download .ipynb.

| What is marked | Marks |
|---|---:|
{rows}
| **Total** | **{sum(p for _, p in marks)}** |

Write down who or what helped you, also an AI tool. You must be able to explain every line.

{after}
""")
