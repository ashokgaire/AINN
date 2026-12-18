"""Pieces that the notebooks of Chapters 3 to 7 share. Most of them are the ones of the Chapter 2 labs."""
import base64
from pathlib import Path

from chapter2.robot_labs.parts import SETUP, checkpoint, code, fill, fold, md, narrow, report, solution, submit  # noqa: F401  (the labs import them from here)

HERE = Path(__file__).resolve().parent

HOW = """
### How this lab works

Every part follows four steps: **observe**, **predict**, **experiment** and **explain**.

| You see | What you do |
|---|---|
| `# TODO line 1: ...` in a code cell | Read the instruction. Replace the three dots `...` below it with your code. |
| `# given` in a code cell | Leave this line as it is. |
| **TODO, write** | Double-click the text cell and type your answer. |

Run a code cell with **Shift + Enter**. The check shows **Done**, **Not yet** with the line to look at, or **TODO** if three dots are still there. Stuck for three minutes? Open the **Hint**, and after that the **Solution**.

**Running a cell earns no marks by itself.** Marks are for your predictions, your observations and your reasons. A wrong prediction with a good explanation is a good answer.
"""


def art(name, alt):
    """An infographic of this folder, stored in the text as Colab stores its own pictures."""
    data = base64.b64encode((HERE / "art" / f"{name}.png").read_bytes()).decode()
    return ("markdown", f"![{alt}](data:image/png;base64,{data})", {})


def setup(text="", before=()):
    return [md("## Start (0–5 min)\n\nRun the next cell once. It loads the simulation, the pictures and the checks from a Python file that must be in the same folder as this notebook." + (" " + text if text else "")),
            *before, code(SETUP)]


def part(tasks, number, why=""):
    """The folded solution of one task: only the code of the student's cell, without the check."""
    return solution(tasks[f"# TODO Task {number}"], why)
