"""Writes the five student notebooks of Chapter 2: one robot, from its first percept to its final test.

The text and the tasks are in scripts/chapter2/robot_labs/lab1.py to lab5.py. Every notebook has one Python file next to it,
ch2_lab1_tools.py to ch2_lab5_tools.py. It holds the campus (world.py), the checks of that lab (tools1.py to tools5.py) and the
simulations of the slides (sim_page.py). The first code cell of the notebook imports it, and the full solution imports the same
file. Hand out both files. They need no internet, except Lab 4, which installs Gymnasium.

    python chapter2_robot_labs.py            writes labs/02_Intelligent_Agents/Lab_01_... to Lab_05_... and the tools files
    python chapter2_solutions.py run         afterwards: writes and runs the full solutions (see that file)

After changing a simulation, a style or a checkpoint of the slides, run this script again.
"""
import json
from pathlib import Path

import nbformat as nbf

from chapter2.robot_labs import lab1, lab2, lab3, lab4, lab5
from chapter2.robot_labs.checkpoints import CHECKPOINTS
from chapter2.robot_labs.parts import SETUP, setup_cell, tools_file
from chapter2.robot_labs.sim_page import packed

HERE = Path(__file__).resolve().parent / "chapter2" / "robot_labs"
LABS = Path(__file__).resolve().parent.parent / "labs" / "02_Intelligent_Agents"
NOTEBOOKS = {  # number: (the lab, its helper files, the simulations it opens)
    1: (lab1, ["tools1.py"], [1]),
    2: (lab2, ["tools2.py"], [2, 3]),
    3: (lab3, ["tools3.py"], [4]),
    4: (lab4, ["tools4.py"], [5]),
    5: (lab5, ["robots.py", "tools3.py", "tools5.py"], [4]),
}


def tools(number):
    """The code of the tools file: helper code, then the packed simulations and the questions of the checkpoint."""
    _, helpers, simulations = NOTEBOOKS[number]
    code = "\n\n\n".join((HERE / name).read_text(encoding="utf-8").strip("\n") for name in ["world.py", *helpers])
    questions = json.dumps({"items": CHECKPOINTS[number]}, ensure_ascii=False).replace("</", "<\\/")
    pages = "\n".join(f"_PAGES[{key!r}] = {packed(key)!r}" for key in [*simulations, "quiz"])
    return f"{code}\n\n\n# ------------------------------------------------------------------ the simulations, compressed\n{pages}\n_QUESTIONS = {questions!r}"


def build(number):
    lab = NOTEBOOKS[number][0]
    notebook = nbf.v4.new_notebook()
    for n, (kind, source, metadata) in enumerate(lab.cells()):
        if source == SETUP:
            source = setup_cell(f"ch2_lab{number}_tools", "Ready. The campus, the simulation and the checks are loaded.")
        cell = nbf.v4.new_markdown_cell(source) if kind == "markdown" else nbf.v4.new_code_cell(source)
        cell.id, cell.metadata = f"lab{number}-{n:02d}", nbf.from_dict(metadata)
        notebook.cells.append(cell)
    notebook.metadata = nbf.from_dict({
        "colab": {"name": f"{lab.NAME}.ipynb", "provenance": [], "toc_visible": True},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    })
    nbf.validate(notebook)
    return lab.NAME, notebook


def main():
    for number in NOTEBOOKS:
        name, notebook = build(number)
        module = LABS / f"ch2_lab{number}_tools.py"
        module.write_text(tools_file(name, tools(number)), encoding="utf-8")
        print(f"Created: {module.name} ({module.stat().st_size // 1024} KB)")
        path = LABS / f"{name}.ipynb"
        nbf.write(notebook, path)
        print(f"Created: {path.name} ({len(notebook.cells)} cells, {path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
