"""Puts a setup cell at the top of every notebook that needs a course file (for example ch3_lab1_tools.py).

The cell downloads the file from the course website, so the notebook alone is enough to start a lab,
in Google Colab or on a laptop (it uses Python, not the wget program, so it also works on Windows).
The cell is found again by its tag and replaced, so running this again is safe. generate_static_site.py
and focused_labs/build.py run it; you can also run it by hand:  python3 lab_setup_cells.py
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from course_config import SITE_REPO

COURSE_DIR = Path(__file__).resolve().parent.parent
TAG = "course-setup"
FOLDERS = ["labs", "lab_solutions", "Assessments"]


def site_url() -> str:
    owner, repo = SITE_REPO.split("/")
    return f"https://{repo}/" if repo.lower() == f"{owner.lower()}.github.io" else f"https://{owner}.github.io/{repo}/"


def _code(nb: dict) -> str:
    return "\n".join("".join(c["source"]) for c in nb["cells"]
                     if c["cell_type"] == "code" and TAG not in c.get("metadata", {}).get("tags", []))


def needed_files(nb: dict, tool_files: dict[str, Path]) -> list[Path]:
    """Course .py files the notebook imports."""
    names = re.findall(r"^\s*(?:from|import)\s+([A-Za-z_]\w*)", _code(nb), re.M)
    return sorted({tool_files[n] for n in names if n in tool_files})


def setup_cell(files: list[Path]) -> dict:
    base = site_url()
    urls = [base + f.relative_to(COURSE_DIR).as_posix() for f in files]
    src = (
        "# Setup: run this cell first. It downloads the course file(s) this lab needs\n"
        "# into the notebook's folder (the same as: !wget -nc <link>). Safe to run again.\n"
        "import pathlib, urllib.request\n\n"
        "FILES = [\n" + "".join(f'    "{u}",\n' for u in urls) + "]\n"
        "for url in FILES:\n"
        "    name = url.rsplit(\"/\", 1)[1]\n"
        "    if pathlib.Path(name).exists():\n"
        "        print(\"Already here:\", name)\n"
        "        continue\n"
        "    try:\n"
        "        urllib.request.urlretrieve(url, name)\n"
        "        print(\"Downloaded:\", name)\n"
        "    except Exception as error:\n"
        "        print(f\"Could not download {name} ({error}).\")\n"
        "        print(\"Download it from the Labs section of the course website and put it next to this notebook.\")"
    )
    lines = src.split("\n")
    return {"cell_type": "code", "execution_count": None, "id": "course-setup",
            "metadata": {"tags": [TAG]}, "outputs": [],
            "source": [line + "\n" for line in lines[:-1]] + [lines[-1]]}


def update(path: Path, tool_files: dict[str, Path]) -> bool:
    raw = path.read_text(encoding="utf-8")
    nb = json.loads(raw)
    cells = [c for c in nb["cells"] if TAG not in c.get("metadata", {}).get("tags", [])]
    files = needed_files(nb, tool_files)
    if files:
        cell = setup_cell(files)
        if (nb.get("nbformat", 4), nb.get("nbformat_minor", 0)) < (4, 5):
            cell.pop("id")
        first_code = next((i for i, c in enumerate(cells) if c["cell_type"] == "code"), len(cells))
        cells.insert(first_code, cell)
    if cells == nb["cells"]:
        return False
    nb["cells"] = cells
    indent = 1 if raw.startswith('{\n "') else 2 if raw.startswith('{\n  "') else None
    out = json.dumps(nb, indent=indent, ensure_ascii=False)
    path.write_text(out + ("\n" if raw.endswith("\n") else ""), encoding="utf-8")
    return True


def main() -> None:
    tool_files: dict[str, Path] = {}
    for folder in ("labs", "Assessments"):  # where students get the .py files from
        for py in (COURSE_DIR / folder).rglob("*.py"):
            if "__pycache__" not in py.parts and not py.name.startswith("reference_"):
                tool_files.setdefault(py.stem, py)
    changed = [p for f in FOLDERS for p in sorted((COURSE_DIR / f).rglob("*.ipynb"))
               if ".ipynb_checkpoints" not in p.parts and update(p, tool_files)]
    for p in changed:
        print("setup cell:", p.relative_to(COURSE_DIR))
    print(f"Lab setup cells up to date ({len(changed)} notebook(s) changed).")


if __name__ == "__main__":
    main()
