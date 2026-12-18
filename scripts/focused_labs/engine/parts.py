"""Pieces that the four notebooks share. Each lab module builds a list of cells: ("markdown" | "code", text)."""
import ast
from pathlib import Path

HERE = Path(__file__).resolve().parent
CONTEXT = {"chapter": 3, "title": "Problem Solving and Search", "tools": "ch3_lab1_tools", "dir": HERE}  # set by build.py
SOLUTION_TAB = {3}  # chapters whose student notebooks get a closed "Solution" tab after the hints of each task


def md(text):
    return ("markdown", text)


def code(text):
    return ("code", text)


def source(reference, *names):
    """The exact source of these functions in a reference file, for the full solution."""
    src = (Path(CONTEXT["dir"]) / reference).read_text()
    lines = src.splitlines()
    found = {node.name: "\n".join(lines[node.lineno - 1:node.end_lineno])
             for node in ast.parse(src).body if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    return "\n\n\n".join(found[n] for n in names)


def task(solution, header, stub, reference, names, check):
    """One code cell: the student writes the functions; the last line checks them and animates the run."""
    body = source(reference, *names) if solution else stub.strip("\n")
    CONTEXT["last_task"] = None if solution else (reference, names)  # the hints cell after it may show the solution
    return code(f"{header.strip()}\n\n\n{body}\n\n\n{check}  # given: checks your code and shows what it did")


def stub(name, args, doc):
    return f'def {name}({args}):\n    """{doc}"""\n    # write your code here\n    raise NotImplementedError'


def question(solution, label, text, answer):
    if solution:
        return md(f"**{label}** {text}\n\n> **Model answer.** {answer}")
    return md(f"**{label}** {text}\n\n*Your answer:*")


def hints(*items):
    """The hints of the task cell above, each folded. In the chapters of SOLUTION_TAB a folded Solution follows them:
    the code of the reference file, so it is the same code as in the full solution and in the checks."""
    out = [f"<details>\n<summary><b>Hint {i}</b></summary>\n\n{h.strip()}\n\n</details>" for i, h in enumerate(items, 1)]
    last, CONTEXT["last_task"] = CONTEXT.get("last_task"), None
    if last and CONTEXT["chapter"] in SOLUTION_TAB:
        out.append("<details>\n<summary><b>Solution</b> (open it only after you tried, to check your code)</summary>\n\n"
                   f"```python\n{source(*last[:1], *last[1])}\n```\n\n</details>")
    return md("\n\n".join(out))


def header(number, title, lead, rows, minutes=75, colab_note="", how=None):
    tools, chapter, chapter_title = CONTEXT["tools"], CONTEXT["chapter"], CONTEXT["title"]
    table = "\n".join(f"| {t} | {p} | {w} |" for t, p, w in rows)
    solution_note = (" Still stuck? The **Solution** after the hints shows the model code: read it, close it, then write your own."
                     if chapter in SOLUTION_TAB else "")
    return [md(f"""# Lab {number}: {title}

**CMP 342 Artificial Intelligence and Neural Network, Chapter {chapter}: {chapter_title}**<br>
BE Software Engineering, NCIT · {minutes} minutes · 25 marks

{lead}

| Time | Part | You write |
|---|---|---|
{table}"""),
            md(how) if how else md(f"""### How this lab works

1. Read the **steps** of the algorithm. They are the same steps as in the lecture and in the exam.
2. Write the **whole function** in the code cell. Only the name and the docstring are given.
3. Run the cell (**Shift + Enter**). The last line checks your function on several problems:
   - **Done**: everything is right,
   - **Not yet**: the first thing that is wrong, in plain words,
   - **TODO**: the function is not written yet.
4. Below the check you see an **animation of what your code really did**. Press **Play**, or step with **▶|**.
5. Answer the question under the cell. Marks are for working code and for your answers, not for running cells.

Stuck for five minutes? Open **Hint 1**, then **Hint 2**.{solution_note} You must be able to explain every line that you hand in."""),
            md("## Start\n\nRun the next cell once. It loads the problem, the checks and the animation from the file "
               f"`{tools}.py`. That file must be in the same folder as this notebook (in Colab: the folder symbol on the left, then upload).{colab_note}"),
            code(f'''# given
try:
    from {tools} import *

    print("Ready.")
except ModuleNotFoundError as error:
    if error.name != "{tools}":
        raise
    print("Put the file {tools}.py into the same folder as this notebook, then run this cell again.")''')]


def submission(rows, extra=""):
    table = "\n".join(f"| {w} | {m} |" for w, m in rows)
    return md(f"""---
## Hand in

Hand in this notebook **with all outputs** (Colab: File → Download → Download .ipynb).{extra}

| What is marked | Marks |
|---|---:|
{table}
| **Total** | **25** |

Write down who or what helped you, also an AI tool. In the viva you explain your code line by line.""")
