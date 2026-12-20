"""Writes the focused labs of Chapters 3 to 7: student notebooks, tools files, full solutions.

    python focused_labs/build.py              (from the folder scripts/) all labs
    python focused_labs/build.py run          also runs every notebook: the full solutions are saved with their outputs,
                                              the student notebooks are checked for errors (needs IPython)
    python focused_labs/build.py run ch6      only the labs whose key contains this text, for example ch6 or ch7_lab2

The idea of every lab: one family of algorithms, one part per algorithm. Students write each algorithm in full from the
steps of the lecture. The check runs it, says what is wrong in plain words and animates what *their* code did.

    engine/common.py         reports, the animation player, the guard against endless loops (in every tools file)
    engine/player.js/.css    the animation player: views grid, timetable, tree, frames, field, chart
    engine/parts.py          the pieces of a notebook: header, task cell, hints, questions, hand-in table
    chN/                     one folder per chapter: the problem and checks (*.py), the model code (reference_*.py),
                             the text of each notebook (labN.py)

The model code goes into the tools file compressed. It is also the code of the full solutions, so the solutions and the
checks can never disagree. Change a lab here, never in the .ipynb file.
"""
import base64
import importlib.util
import json
import sys
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENGINE = HERE / "engine"
COURSE = HERE.parent.parent
CHAPTERS = {3: ("03_Problem_Solving_and_Search", "Problem Solving and Search"),
            4: ("04_Knowledge_Representation_and_Reasoning", "Knowledge Representation and Reasoning"),
            5: ("05_Expert_Systems", "Expert Systems"),
            6: ("06_Artificial_Neural_Networks", "Artificial Neural Network"),
            7: ("07_Deep_Learning", "Deep Learning")}
TORCH = "# PyTorch (torch) is a large download. Install it before the class, or use Google Colab.\n"
LABS = {  # key: (chapter, number, problem modules, reference file, extra code, packages)
    "ch3_lab1": (3, 1, ["grid.py"], "reference_grid.py", "", []),
    "ch3_lab2": (3, 2, ["grid.py"], "reference_grid.py",
                 'bfs_from_lab1 = _REF["breadth_first_search"]   # a ready BFS, for the comparison in Lab 2\n', []),
    "ch3_lab3": (3, 3, ["local.py"], "reference_local.py", "", []),
    "ch3_lab4": (3, 4, ["game.py"], "reference_game.py", "", []),
    "ch4_lab1": (4, 1, ["logic.py"], "reference_logic.py", "", []),
    "ch4_lab1_prolog": (4, 1, ["prolog.py"], "reference_prolog.pl", "", []),
    "ch5_lab1": (5, 1, ["expert.py"], "reference_expert.py", "", []),
    "ch6_lab1": (6, 1, ["neural.py"], "reference_neural.py", "", ["numpy"]),
    "ch6_lab2": (6, 2, ["evaluate.py"], "reference_evaluate.py", "", ["numpy"]),
    "ch7_lab1": (7, 1, ["deep.py", "cnn.py"], "reference_cnn.py", "", ["numpy", "scikit-learn", "torch"]),
    "ch7_lab2": (7, 2, ["deep.py", "rnn.py"], "reference_rnn.py", "", ["numpy", "torch"]),
}
TEXT = {"ch4_lab1_prolog": "lab1_prolog.py"}  # a lab whose text is not in labN.py, for example the Prolog option of a lab
PROLOG = ("# This lab also needs SWI-Prolog, a program, not a Python package (Colab installs it by itself):\n"
          "#   Windows and macOS: https://www.swi-prolog.org/download/stable  (Windows: tick 'Add swipl to the PATH')\n"
          "#   Ubuntu: sudo apt install swi-prolog       macOS with Homebrew: brew install swi-prolog\n")


def text_file(key):
    chapter, number, *_ = LABS[key]
    return HERE / f"ch{chapter}" / TEXT.get(key, f"lab{number}.py")


def tools_code(key):
    chapter, number, modules, reference, extra, _ = LABS[key]
    folder = HERE / f"ch{chapter}"
    common = (ENGINE / "common.py").read_text()
    js, css = (ENGINE / "player.js").read_text(), (ENGINE / "player.css").read_text()
    common = common.replace('"PLAYER_JS"', repr(js)).replace('"PLAYER_CSS"', repr(" ".join(css.split())))
    packed = base64.b64encode(zlib.compress((folder / reference).read_text().encode(), 9)).decode()
    load = f'import base64 as _b64, zlib as _zlib\n_REF_SOURCE = _zlib.decompress(_b64.b64decode("{packed}")).decode()'
    body = "\n\n".join((folder / m).read_text() for m in modules)
    assert body.count('_REF_SOURCE = "REF_SOURCE"') == 1, key
    body = body.replace('_REF_SOURCE = "REF_SOURCE"', load)
    return (f'"""Tools for Chapter {chapter}, Lab {number}: the problem, the checks and the animation.\n\n'
            "Keep this file in the same folder as the notebook. You do not need to read it or to change it.\n"
            'It is written by scripts/focused_labs/build.py, so changes here are lost when the labs are built again.\n"""\n'
            f"{common}\n\n{body}\n{extra}")


def content(key):
    """The module with the text of a lab, for example ch6/lab2.py."""
    chapter, number, *_ = LABS[key]
    sys.path.insert(0, str(ENGINE))
    import parts
    parts.CONTEXT.update(chapter=chapter, title=CHAPTERS[chapter][1], tools=f"{key}_tools", dir=HERE / f"ch{chapter}")
    spec = importlib.util.spec_from_file_location(f"text_{key}", text_file(key))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def notebook(cells, name, outputs=None):
    nb = {"cells": [], "metadata": {
        "colab": {"name": f"{name}.ipynb", "provenance": [], "toc_visible": True},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
    for i, (kind, source) in enumerate(cells):
        cell = {"cell_type": kind, "id": f"c{i:02d}", "metadata": {}, "source": source.strip("\n").splitlines(keepends=True)}
        if kind == "code":
            cell.update(execution_count=None, outputs=[])
            if outputs and outputs[i]:
                cell["execution_count"], cell["outputs"] = outputs[i]
        nb["cells"].append(cell)
    return json.dumps(nb, indent=1, ensure_ascii=False) + "\n"


def execute(cells, folder):
    """Run the code cells in one IPython shell inside folder. Returns the outputs of every cell, and the errors."""
    import os
    from IPython.core.interactiveshell import InteractiveShell
    from IPython.utils.capture import capture_output
    shell = InteractiveShell.instance()
    shell.reset()
    old = os.getcwd()
    os.chdir(folder)
    sys.path.insert(0, str(folder))
    for name in [m for m in sys.modules if m.endswith("_tools") and m.startswith("ch")]:
        del sys.modules[name]
    outputs, errors, count = [], [], 0
    before = set(Path(folder).iterdir())
    try:
        for kind, source in cells:
            if kind != "code":
                outputs.append(None)
                continue
            count += 1
            with capture_output() as cap:
                result = shell.run_cell(source, store_history=False)
            out = []
            if cap.stdout:
                out.append({"output_type": "stream", "name": "stdout", "text": cap.stdout.splitlines(keepends=True)})
            for o in cap.outputs:
                data = {k: (v.splitlines(keepends=True) if isinstance(v, str) else v) for k, v in o.data.items()}
                out.append({"output_type": "display_data", "data": data, "metadata": {}})
            if not result.success:
                errors.append(f"cell {count}: {result.error_in_exec or result.error_before_exec!r}")
            outputs.append((count, out))
    finally:
        os.chdir(old)
        sys.path.remove(str(folder))
        for made in set(Path(folder).iterdir()) - before:   # files the notebook wrote, such as the .pl files of the Prolog lab
            if made.is_file() and made.suffix == ".pl":
                made.unlink()
    return outputs, errors


def main():
    run = "run" in sys.argv[1:]
    only = [a for a in sys.argv[1:] if a != "run"]
    for key, (chapter, number, *_, packages) in LABS.items():
        if only and not any(o in key for o in only):
            continue
        folder_name = CHAPTERS[chapter][0]
        labs_out, solutions_out = COURSE / "labs" / folder_name, COURSE / "lab_solutions" / folder_name
        labs_out.mkdir(parents=True, exist_ok=True)
        solutions_out.mkdir(parents=True, exist_ok=True)
        if not text_file(key).exists():
            print(f"{key}: not written yet")
            continue
        (labs_out / f"{key}_tools.py").write_text(tools_code(key))
        lab = content(key)
        student, solution = lab.cells(solution=False), lab.cells(solution=True)
        outputs = None
        if run:
            _, errors = execute(student, labs_out)
            print(f"{key} student notebook: {'no errors' if not errors else errors}")
            outputs, errors = execute(solution, labs_out)
            print(f"{key} full solution:    {'no errors' if not errors else errors}")
        (labs_out / f"{lab.NAME}.ipynb").write_text(notebook(student, lab.NAME))
        (solutions_out / f"{lab.NAME}_full_solution.ipynb").write_text(notebook(solution, lab.NAME, outputs))
        (labs_out / f"{key}_requirements.txt").write_text(
            f"# Packages for {lab.NAME}.ipynb on your own computer (not needed in Google Colab)\n"
            f"# Install: python -m pip install -r {key}_requirements.txt\n" + (TORCH if "torch" in packages else "") +
            (PROLOG if "prolog" in key else "") +
            "notebook\n" + "".join(p + "\n" for p in packages) +
            ("" if packages else "# No other packages: this lab uses only the Python standard library.\n"))
        print("wrote", lab.NAME)
        cache = labs_out / "__pycache__"
        if cache.exists():
            import shutil
            shutil.rmtree(cache)


if __name__ == "__main__":
    main()
    sys.path.insert(0, str(HERE.parent))
    import lab_setup_cells  # put the download cell back at the top of every notebook
    lab_setup_cells.main()
