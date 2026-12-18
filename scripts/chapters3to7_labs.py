"""Writes the notebooks of Chapters 3 to 7, for the students and for the lecturer.

The same delivery robot as in Chapter 2 gets a search, rules, an expert system and a neural network. The text, the tasks and
the answers of each lab are in scripts/chapters3to7/ch3_lab1.py and so on. Every notebook has one Python file next to it, for
example ch3_lab1_tools.py, with the campus of Chapter 2 (world.py), common_tools.py, the checks of that lab and its simulation.
The first code cell imports it, and the full solution imports the same file. Hand out both files.

    python chapters3to7_labs.py                writes the student notebooks and their tools files
    python chapters3to7_labs.py run            writes also the full solutions and runs them, so that the outputs are saved
                                               (needs nbclient, ipykernel and numpy; for Chapters 6 and 7 also torch and scikit-learn)
    python chapters3to7_labs.py run ch3        only the labs with this text in their name

Pictures: chapters3to7_labs_art.py. Change a lab in its Python file, not in the .ipynb file.
"""
import importlib
import json
import sys
from pathlib import Path

import nbformat as nbf

import chapter2_solutions as solutions
from chapter2.robot_labs.parts import SETUP, setup_cell, solution_setup, tools_file
from chapters3to7.simulations import packed

HERE = Path(__file__).resolve().parent
COURSE = HERE.parent
# Chapters 3-7 moved to focused_labs/build.py (December 2026). The old entries stay here as comments only.
LABS = {  # the module with the text: (folder of the chapter, number of the lab, helper files)
    # "ch3_lab1": ("03_Problem_Solving_and_Search", 1, ["ch3_tools.py"]),
    # "ch3_lab2": ("03_Problem_Solving_and_Search", 2, ["ch3_tools.py"]),
    # "ch3_lab3": ("03_Problem_Solving_and_Search", 3, ["ch3_tools.py", "ch3_local_tools.py"]),
    # "ch3_lab4": ("03_Problem_Solving_and_Search", 4, ["ch3_tools.py", "ch3_game_tools.py"]),
    # "ch4_lab1": ("04_Knowledge_Representation_and_Reasoning", 1, ["ch4_tools.py"]),
    # "ch5_lab1": ("05_Expert_Systems", 1, ["ch5_tools.py"]),
    # "ch6_lab1": ("06_Artificial_Neural_Networks", 1, ["ch6_tools.py"]),
    # "ch6_lab2": ("06_Artificial_Neural_Networks", 2, ["ch6_tools.py"]),
    # "ch7_lab1": ("07_Deep_Learning", 1, ["ch7_tools.py"]),
    # "ch7_lab2": ("07_Deep_Learning", 2, ["ch7_tools.py"]),
}
CAMPUS = {"ch3_lab1", "ch3_lab2"}  # the labs on the campus of the robot; the start cell of the others does not mention it


def safe(value):
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def tools_code(lab, tools):
    """The code of the tools file: helper code, then the packed simulations, their settings and the questions of the checkpoint."""
    files = [HERE / "chapter2" / "robot_labs" / "world.py", *(HERE / "chapters3to7" / name for name in ["common_tools.py", *tools])]
    code = "\n\n\n".join(file.read_text(encoding="utf-8").strip("\n") for file in files)
    pages = "\n".join(f"_PAGES[{name!r}] = {packed(name)!r}" for name in [*lab.SIMULATIONS, "quiz"])
    settings = "\n".join(f"_SETTINGS[{name!r}] = json.loads({safe(config)!r})" for name, config in lab.SIMULATIONS.items())
    return (f"{code}\n\n\n# ------------------------------------------------------------------ the simulations, compressed\n{pages}\n{settings}\n"
            f"_QUESTIONS = {safe({'items': lab.CHECKPOINT})!r}")


def build(key):
    """The student notebook of one lab."""
    _, number, _ = LABS[key]
    lab = importlib.import_module(f"chapters3to7.{key}")
    notebook = nbf.v4.new_notebook()
    for n, (kind, source, metadata) in enumerate(lab.cells()):
        source = setup_cell(f"{key}_tools", "Ready. The simulation and the checks are loaded.") if source == SETUP else source
        source = source if key in CAMPUS else source.replace("loads the campus, the", "loads the")
        cell = nbf.v4.new_markdown_cell(source) if kind == "markdown" else nbf.v4.new_code_cell(source)
        cell.id, cell.metadata = f"lab{number}-{n:02d}", nbf.from_dict(metadata)
        notebook.cells.append(cell)
    notebook.metadata = nbf.from_dict({
        "colab": {"name": f"{lab.NAME}.ipynb", "provenance": [], "toc_visible": True},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    })
    nbf.validate(notebook)
    return lab, notebook


def solve(key, lab, folder):
    """The full solution, made from the student notebook with the functions of the Chapter 2 solutions."""
    solutions.LABS, solutions.OUT = folder, COURSE / "lab_solutions" / folder.name
    solutions.GAPS[lab.NAME] = {key: answers for key, (_, answers) in lab.TASKS.items() if answers}
    solutions.TEXT[lab.NAME], solutions.CODE[lab.NAME] = list(lab.TEXT), [solution_setup(f"{key}_tools", folder.name), *lab.CODE]
    notebook = solutions.solve(lab.NAME)
    solutions.run(notebook, lab.NAME)
    return notebook


def main(execute=False, only=""):
    for key in [k for k in LABS if only in k and (HERE / "chapters3to7" / f"{k}.py").exists()]:
        folder = COURSE / "labs" / LABS[key][0]
        lab, notebook = build(key)
        path = folder / f"{key}_tools.py"
        text = tools_file(lab.NAME, tools_code(lab, LABS[key][2]))
        path.write_text(text if key in CAMPUS else text.replace("the campus, the pictures", "the pictures", 1), encoding="utf-8")
        print(f"Created: {path.name} ({path.stat().st_size // 1024} KB)")
        path = folder / f"{lab.NAME}.ipynb"
        nbf.write(notebook, path)
        print(f"Created: {path.name} ({len(notebook.cells)} cells, {path.stat().st_size // 1024} KB)")
        if execute:
            solution = solve(key, lab, folder)
            path = COURSE / "lab_solutions" / folder.name / f"{lab.NAME}_full_solution.ipynb"
            path.parent.mkdir(parents=True, exist_ok=True)
            nbf.write(solution, path)
            print(f"Created: {path.name}, with outputs ({path.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    words = [word for word in sys.argv[1:] if word != "run"]
    main(execute="run" in sys.argv[1:], only=words[0] if words else "")
