"""Build the course search index (search_index.js) for one site scope.

The index is a list of documents; the browser builds the inverted index from it when search is
first used (assets/cmp342-search.js), so the file stays a plain, readable list.

Document fields (short keys keep the file small):
  t  type: slide | past | question | guide | lab | assessment
  c  chapter number (0–7), 9 for older-syllabus past-paper topics, null for course-wide documents
  h  title           g  tags (topic words, boosted)        x  plain text body
  u  link, relative to the site folder; slide links end in #N so the deck opens that slide
  b  breadcrumb shown under the title
  m  optional facts: y = years asked, n = times asked, k = marks

Called by generate_static_site.write_site for the public root (published chapters only) and for
review/ (all chapters). Lecturer-only notes are never indexed.
"""

from __future__ import annotations

import json
import re

import qb_solutions
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

COURSE_DIR = Path(__file__).resolve().parent.parent

TYPE_LABELS = {
    "slide": "Slides",
    "past": "Past papers",
    "question": "Question bank",
    "guide": "Exam guide",
    "lab": "Labs",
    "assessment": "Assessments",
}


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


class _Text(HTMLParser):
    """HTML to plain text: drops script/style, puts a space at every tag boundary."""

    SKIP = {"script", "style"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self.skip:
            self.skip -= 1
        self.parts.append(" ")

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)


def html_text(html: str) -> str:
    parser = _Text()
    parser.feed(html)
    return re.sub(r"\s+", " ", "".join(parser.parts)).strip()


def md_text(md: str) -> str:
    md = re.sub(r"```.*?```", lambda m: m.group(0).strip("`"), md, flags=re.S)
    md = re.sub(r"<[^>]+>", " ", md)
    md = re.sub(r"^\s*\|?[-:| ]+\|?\s*$", " ", md, flags=re.M)  # table separator rows
    md = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", md)
    md = md.replace("**", "").replace("`", "").replace("|", " ").replace("¦", "|")
    md = re.sub(r"^#+\s*", "", md, flags=re.M)
    md = re.sub(r"^\s*[-*]\s+", "", md, flags=re.M)
    return re.sub(r"\s+", " ", unescape(md)).strip()


def _slide_kind(title: str) -> str:
    head = title.split("•")[0].strip()
    if head.startswith("§"):
        return "section"
    return re.sub(r"[\d.]+[A-Z]?$", "", head).strip().lower()


def slide_docs(chapter_slides, asset_prefix: str) -> list[dict]:
    docs = []
    for num, title, href, _pptx, _count, _desc in chapter_slides:
        html = (COURSE_DIR / href).read_text(encoding="utf-8")
        m = re.search(r'<script type="application/json" id="slides-data">(.*?)</script>', html, re.S)
        slides = json.loads(m.group(1).replace("<\\/", "</"))
        ch = int(num)
        for i, slide in enumerate(slides, 1):
            notes = slide.get("notes") or ""
            cut = notes.find('<div class="lecturer-only">')
            if cut >= 0:
                notes = notes[:cut]
            text = html_text(slide["body"] + " " + notes)
            text = re.sub(r"Depth reading · about \d+ min(ute)?s?", " ", text)
            stitle = html_text(slide["title"])
            docs.append({
                "t": "slide", "c": ch, "h": stitle, "g": _slide_kind(stitle) + " " + title,
                "x": re.sub(r"\s+", " ", text).strip(), "u": f"{asset_prefix}{href}#{i}",
                "b": f"Chapter {ch} · {title} · slide {i} of {len(slides)}",
            })
    return docs


def past_paper_docs(max_ch: int) -> list[dict]:
    from past_papers_data import CHAPTER_NAMES, PAPERS, QUESTIONS

    docs = []
    for q in QUESTIONS:
        if q["ch"] != 9 and q["ch"] > max_ch:
            continue
        years = sorted({re.search(r"\d{4}", PAPERS[p][0]).group(0) for p, _, _ in q["asked"]
                        if re.search(r"\d{4}", PAPERS[p][0])})
        marks = sorted({mk for _, _, mk in q["asked"]})
        where = ", ".join(f"{PAPERS[p][0]} Q{num}" for p, num, _ in q["asked"])
        chap = f"Chapter {q['ch']}" if q["ch"] != 9 else "Older syllabus"
        docs.append({
            "t": "past", "c": q["ch"], "h": q["q"], "g": q["topic"] + " " + q["tags"] + " " + CHAPTER_NAMES[q["ch"]],
            "x": md_text(q["answer"]), "u": f"past_papers.html#pp-{q['id']}",
            "b": f"Past paper · {chap} · {q['topic']} · asked {len(q['asked'])}× ({where})",
            "m": {"y": years, "n": len(q["asked"]), "k": "/".join(str(k) for k in marks) + " marks"},
        })
    return docs


def question_bank_docs(groups) -> list[dict]:
    docs = []
    for g in groups:
        for kind, letter in (("short", "s"), ("long", "l")):
            for i, (q, marks, ans) in enumerate(g[kind], 1):
                docs.append({
                    "t": "question", "c": g["chapter"], "h": md_text(q), "g": f"{kind} question {g['title']}",
                    "x": md_text(qb_solutions.solution(g["chapter"], kind, i - 1) or ans),
                    "u": f"question_bank.html#qb-{g['chapter']}-{letter}{i}",
                    "b": f"Question bank · Chapter {g['chapter']} · {kind.title()} {letter.upper()}{i} · {marks}",
                    "m": {"k": marks},
                })
    return docs


def exam_guide_docs(exam_chapters) -> list[dict]:
    docs = []
    for item in exam_chapters:
        ch = int(re.search(r"\d+", item["ch"]).group(0))
        anchor = f"exam_guide.html#exam-ch{ch}"
        docs.append({
            "t": "guide", "c": ch, "h": f"{item['ch']}: {item['focus']}", "g": item["weight"],
            "x": html_text(" ".join(item["must_know"])) + " Common exam trap: " + item["trap"],
            "u": anchor, "b": f"Exam guide · {item['ch']} · must-know points",
        })
        for q, a in item["qa"]:
            docs.append({"t": "guide", "c": ch, "h": q, "g": item["focus"], "x": a, "u": anchor,
                         "b": f"Exam guide · {item['ch']} · how to answer"})
    return docs


def lab_docs(labs, asset_prefix: str) -> list[dict]:
    docs = []
    for lab in labs:
        nb = json.loads((COURSE_DIR / lab["notebook"]).read_text(encoding="utf-8"))
        parts = [lab["desc"]]
        for cell in nb.get("cells", []):
            src = "".join(cell.get("source", []))
            if cell.get("cell_type") == "markdown":
                parts.append(md_text(src))
            else:  # the functions students write are worth finding by name
                parts.extend(re.findall(r"^\s*def (\w+)\(", src, flags=re.M))
        ch = int(re.search(r"\d+", lab["chapter"]).group(0))
        docs.append({
            "t": "lab", "c": ch, "h": lab["title"], "g": lab["deps"] + " " + lab["chapter"] + " notebook colab",
            "x": re.sub(r"\s+", " ", " ".join(parts)).strip()[:20000],
            "u": f"index.html#lab-{slug(lab['title'] + ' ' + lab['chapter'])}",
            "b": f"Lab · {lab['chapter']} · {Path(lab['notebook']).name}",
        })
    return docs


def assessment_docs(assessment_list) -> list[dict]:
    docs = []
    for title, rel, badge in assessment_list:
        md = (COURSE_DIR / rel).read_text(encoding="utf-8")
        doc_id = "asm-" + slug(title)
        sections, cur, fenced = [], [], False
        for line in md.splitlines():  # split at ## headings outside ``` blocks, as md_to_html renders them
            if line.startswith("```"):
                fenced = not fenced
            if line.startswith("## ") and not fenced and cur:
                sections.append("\n".join(cur))
                cur = []
            cur.append(line)
        sections.append("\n".join(cur))
        for sec in sections:
            lines = sec.strip().splitlines()
            if not lines:
                continue
            head = lines[0].lstrip("#").strip() if lines[0].startswith("#") else title
            body = md_text("\n".join(lines[1:] if lines[0].startswith("#") else lines))
            if len(body) < 40:
                continue
            is_intro = lines[0].startswith("# ") or not lines[0].startswith("#")
            anchor = doc_id if is_intro else f"{doc_id}--{slug(head)}"
            docs.append({
                "t": "assessment", "c": None, "h": title if is_intro else f"{title}: {head}",
                "g": badge, "x": body, "u": f"assessments.html#{anchor}", "b": f"Assessment · {title} · {badge}",
            })
    return docs


def collect(max_ch, asset_prefix, chapter_slides, question_groups, exam_chapters, labs, assessments) -> list[dict]:
    return (
        slide_docs(chapter_slides, asset_prefix)
        + past_paper_docs(max_ch)
        + question_bank_docs(question_groups)
        + exam_guide_docs(exam_chapters)
        + lab_docs(labs, asset_prefix)
        + assessment_docs(assessments)
    )


def write_index(out_dir: Path, docs: list[dict], scope: str, max_ch: int) -> Path:
    payload = {"scope": scope, "maxChapter": max_ch, "types": TYPE_LABELS, "docs": docs}
    path = out_dir / "search_index.js"
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    path.write_text("window.CMP342_SEARCH=" + body + ";\n", encoding="utf-8")
    return path
