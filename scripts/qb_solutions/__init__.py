"""Full worked solutions for the question bank (question_bank_data.py holds the questions).

One module per chapter, chN.py, with LONG = {index: markdown} (and optionally SHORT), indexes counted
from 0 in the order of question_bank_data. A solution may hold figures from figures.py on their own
line. Questions without an entry here show the short answer from question_bank_data.
"""

from importlib import import_module


def solution(chapter: int, kind: str, index: int) -> str | None:
    try:
        module = import_module(f"qb_solutions.ch{chapter}")
    except ModuleNotFoundError:
        return None
    return getattr(module, "LONG" if kind == "long" else "SHORT", {}).get(index)
