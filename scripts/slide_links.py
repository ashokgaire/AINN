"""Finds the slides that teach the topic of a worked answer, for "See it in the slides" links.

Each past-paper answer, question-bank answer and exam-guide answer gets up to three links
straight to the slide (deck.html#N). Matching is BM25 over the slide titles and text of the
question's own chapter, with the slide title counting most. Wrong match? Pin the right slides in
OVERRIDES (key → list of slide titles' text, or deck numbers) and rebuild.
"""

from __future__ import annotations

import math
import re
from collections import Counter
from functools import lru_cache

import build_search_index

STOP = set("""a an and are as at be by can do does for from give how in into is it its of on or show
state the their them then there these this to using what when where which why with write explain
describe discuss define list differentiate between example examples suitable diagram briefly short
note notes mention compare marks mark your you each also all any two three four five find value
values given following problem use used above below""".split())
ALIASES = {"a*": "astar", "α": "alpha", "β": "beta", "alpha-beta": "alphabeta", "min-max": "minimax",
           "back-propagation": "backpropagation", "backprop": "backpropagation", "k-means": "kmeans",
           "cnns": "cnn", "rnns": "rnn", "lstms": "lstm", "gans": "gan", "fopl": "fol",
           "first-order": "fol", "convolutional": "cnn", "recurrent": "rnn"}
# Slides that never answer a question on their own
SKIP_TITLE = re.compile(r"^(agenda|outline|break|recap|summary|learning outcomes?|today|exit ticket|"
                        r"lab prep|lab \d|lab kickoff|references?|questions?\??|thank you|course map|chapter route|"
                        r"in practice|what to expect|review questions|chapter summary|chapter \d+ assessment|"
                        r"timeline|further reading|review ?(&|and|,) ?discussion|lab deliverables|opening (story|mission)|"
                        r"how this chapter works|coding challenges|chapter sections complete|drill)\b", re.I)
SKIP_TEXT = re.compile(r"Section [\d.]+ complete, a new section begins")

# Hand corrections: answer key -> exact slide numbers in its chapter deck ([] = no slide covers it).
# Keys: "pp:<past-paper id>", "qb:<chapter>:<s|l><index>", "eg:<chapter>:<index>".
OVERRIDES: dict[str, list[int]] = {
    "pp:c3-farmer": [9, 11],            # not in the deck: problem formulation and state space instead
    "pp:c3-means-end": [],              # older-syllabus topic, no slide
    "pp:c3-csp": [],                    # older-syllabus topic, no slide
    "pp:c3-astar-bestfirst": [34, 37],  # greedy best-first and A*
    "pp:c3-bfs-dfs": [16, 19, 28],      # BFS, DFS, comparison
    "pp:c3-tower-of-hanoi": [5, 9],     # problem-solving process, problem formulation
    "pp:c4-kiran": [14, 25],            # inference, resolution refutation
    "pp:c4-fol-prolog": [12, 20],       # predicate logic, backward chaining (Prolog)
    "pp:c4-restaurant": [6, 9],         # propositional syntax, truth-table entailment
    "pp:c4-email": [9, 14],             # truth tables, inference rules
    "pp:c6-rbf": [85],
    "pp:c2-agent-types": [27],
    "pp:c5-architecture": [9, 10],
    "pp:c1-intelligence": [5],
    "pp:c6-learning-process": [32, 33], # the training loop, backprop by hand
    # question bank
    "qb:1:s0": [5, 6],
    "qb:1:s1": [6],
    "qb:1:s9": [6],
    "qb:1:l6": [7],
    "qb:1:l9": [8],
    "qb:2:s1": [15],
    "qb:2:s7": [19],
    "qb:2:l5": [31, 32],
    # exam guide
    "eg:1:0": [6],
    "eg:3:0": [17, 37],
    "eg:7:0": [8, 9, 11],
    "qb:3:l2": [9, 11],
    "qb:3:l8": [],
    "qb:4:l1": [31, 33, 34],
    "qb:4:l2": [31, 32, 33],
    "qb:4:l4": [6, 9],
    "qb:4:l7": [20],
    "qb:5:l2": [21, 23, 24],
    "qb:5:s0": [4, 5],
    "qb:5:s4": [14, 15],
    "qb:5:l6": [14, 15],
    "qb:7:s8": [],
    "qb:7:s10": [],
    "qb:7:l6": [],
    "qb:7:l8": [],
}


def stem(word: str) -> str:
    for suf in ("ations", "ation", "ings", "ing", "ies", "ers", "ed", "es", "s"):
        if len(word) > len(suf) + 3 and word.endswith(suf):
            return word[: -len(suf)] + ("y" if suf == "ies" else "")
    return word


def tokens(text: str) -> list[str]:
    text = text.lower()
    for k, v in ALIASES.items():
        text = text.replace(k, f" {v} ")
    words = re.findall(r"[a-z0-9]+", text)
    return [stem(w) for w in words if w not in STOP and len(w) > 1]


@lru_cache(maxsize=None)
def _index():
    import generate_static_site as site  # late import: site imports this module

    docs = build_search_index.slide_docs(site.CHAPTER_SLIDES, "")
    by_ch: dict[int, list[dict]] = {}
    for d in docs:
        d["n"] = int(d["u"].rsplit("#", 1)[1])
        d["tt"] = Counter(tokens(d["h"]))
        d["bt"] = Counter(tokens(d["x"]))
        d["len"] = sum(d["bt"].values()) + 1
        plain = re.sub(r"^§[\d.–]+\s*", "", d["h"])
        d["skip"] = d["n"] == 1 or bool(SKIP_TITLE.match(plain) or SKIP_TEXT.search(d["h"]))
        by_ch.setdefault(d["c"], []).append(d)
    stats = {}
    for ch, ds in by_ch.items():
        df = Counter()
        for d in ds:
            df.update(set(d["tt"]) | set(d["bt"]))
        stats[ch] = (df, len(ds), sum(d["len"] for d in ds) / len(ds))
    return by_ch, stats


def _score(d, q: Counter, df, n, avg) -> float:
    s = 0.0
    for term, qw in q.items():
        if term not in df:
            continue
        idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
        tf = d["bt"].get(term, 0)
        body = tf * 2.2 / (tf + 1.2 * (0.4 + 0.6 * d["len"] / avg)) if tf else 0.0
        title = 3.0 if term in d["tt"] else 0.0
        s += idf * qw * (body + title)
    return s


def match(key: str, chapter: int, query: str, focus: str = "", limit: int = 3) -> list[dict]:
    """Best slides for a question: [{'n', 'title', 'href', 'ch'}]. focus (e.g. the topic) weighs triple."""
    by_ch, stats = _index()
    if chapter not in by_ch:
        return []
    ds = by_ch[chapter]
    if key in OVERRIDES:
        pick = [d for n in OVERRIDES[key] for d in ds if d["n"] == n]
    else:
        q = Counter(tokens(query))
        for t in tokens(focus):
            q[t] += 3
        df, n, avg = stats[chapter]
        scored = sorted(((_score(d, q, df, n, avg), d) for d in ds if not d["skip"]),
                        key=lambda x: -x[0])
        if not scored or scored[0][0] <= 0:
            return []
        top = scored[0][0]
        pick = [d for s, d in scored[:limit] if s >= 0.6 * top]
        pick.sort(key=lambda d: d["n"])
    return [{"n": d["n"], "title": d["h"], "href": d["u"], "ch": d["c"]} for d in pick]


def links_html(slides: list[dict], asset_prefix: str = "") -> str:
    """A small row of chips that open the deck at each slide."""
    if not slides:
        return ""
    from html import escape

    chips = "".join(
        f'<a class="slide-link" href="{asset_prefix}{escape(s["href"])}" target="_blank" rel="noopener" '
        f'title="Chapter {s["ch"]} slides · slide {s["n"]}">'
        f'<b>#{s["n"]}</b> {escape(s["title"][:70])}</a>'
        for s in slides
    )
    return f'<div class="slide-links"><span>See it in the slides (Ch {slides[0]["ch"]}):</span>{chips}</div>'


SLIDE_LINK_CSS = """
.slide-links{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:10px 0 2px;font-size:.84rem}
.slide-links>span{color:var(--muted,#5e6f80);font-weight:650;margin-right:2px}
.slide-link{display:inline-flex;gap:6px;align-items:baseline;background:#eef7f5;border:1px solid #c5e1dc;color:#155e57;
  padding:4px 10px;border-radius:999px;text-decoration:none;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.slide-link:hover{background:#dff0ec;border-color:#9fcdc5}
.slide-link b{font-variant-numeric:tabular-nums}
"""
