"""Depth reading: the student-facing study notes under every slide of the interactive decks.

Each chapter module (ch0.py, ch2.py, ...) holds READING, a dict that maps a slide title to a
reading written in a small markup:

    Lead paragraph (the idea of the slide in two or three sentences).

    ## A concept heading
    Paragraphs are separated by a blank line.
    - a bullet list
    1. a numbered list
    term :: definition          (a block of these becomes a "Key terms" list)
    > Example: a callout        (label before the colon: Example, Remember, Mistake, Try, Formula)
    ```  (a line of three backticks opens and closes a code block, inside one paragraph)
    ?? A self-check question || its answer, hidden until the student opens it

    Inline: **bold**, _italic_, `code`. A single * stays literal (A*, h*). Text is escaped, so < and > are safe.

apply_reading(chapter_key, slides) puts the reading in slide["notes"]. The old lecturer notes are
kept after it inside <div class="lecturer-only">, which is shown only when the page is opened with
?lecturer in its URL (spoken script, expected answers and classwork solutions stay with the lecturer).
"""

import importlib
import re
import sys
from html import escape

MODULES = {"chapter-0": "ch0", "chapter-2": "ch2", "chapter-3": "ch3", "chapter-4": "ch4", "chapter-5": "ch5", "chapter-6": "ch6", "chapter-7": "ch7"}


def _inline(text):
    codes = []

    def keep(match):
        codes.append(f"<code>{escape(match.group(1), quote=False)}</code>")
        return f"\x00{len(codes) - 1}\x00"

    text = re.sub(r"`(.+?)`", keep, text)
    text = escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w\x00])_(?!\s)(.+?)(?<!\s)_(?![\w])", r"<em>\1</em>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], text)


def _kind(line):
    if line.startswith("```"):
        return "code"
    if line.startswith("## "):
        return "heading"
    if line.startswith("- "):
        return "ul"
    if re.match(r"\d+\. ", line):
        return "ol"
    if " :: " in line:
        return "terms"
    if line.startswith("> "):
        return "callout"
    if line.startswith("?? "):
        return "check"
    return "p"


def _render(kind, lines):
    if kind == "heading":
        return "".join(f"<h4>{_inline(line[3:])}</h4>" for line in lines)
    if kind == "ul":
        return "<ul>" + "".join(f"<li>{_inline(line[2:])}</li>" for line in lines) + "</ul>"
    if kind == "ol":
        return "<ol>" + "".join(f"<li>{_inline(line.split('. ', 1)[1])}</li>" for line in lines) + "</ol>"
    if kind == "terms":
        items = "".join(
            f"<dt>{_inline(t)}</dt><dd>{_inline(d)}</dd>" for t, d in (line.split(" :: ", 1) for line in lines)
        )
        return f'<div class="dr-terms"><h5>Key terms</h5><dl>{items}</dl></div>'
    if kind == "callout":
        text = " ".join(line[2:] if line.startswith("> ") else line for line in lines)
        label, _, body = text.partition(": ")
        tag = label.lower().split()[0] if label else "note"
        return f'<div class="dr-callout dr-{tag}"><h5>{_inline(label)}</h5><p>{_inline(body)}</p></div>'
    if kind == "check":
        question, _, answer = " ".join(lines)[3:].partition(" || ")
        return (
            f'<div class="dr-check"><h5>Check yourself</h5><p>{_inline(question)}</p>'
            f"<details><summary>Show the answer</summary><p>{_inline(answer)}</p></details></div>"
        )
    return f"<p>{_inline(' '.join(lines))}</p>"


def _block(block):
    """Render one blank-line-separated block; it may mix a heading, code, lists and text lines."""
    lines = [line.rstrip() for line in block.strip("\n").split("\n")]
    html, i = [], 0
    while i < len(lines):
        kind = _kind(lines[i])
        if kind == "code":  # everything up to the closing fence, kept verbatim
            end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("```")), len(lines))
            code = "\n".join(lines[i + 1 : end])
            html.append(f'<pre class="dr-code"><code>{escape(code, quote=False)}</code></pre>')
            i = end + 1
            continue
        if kind in ("callout", "check"):  # these run to the end of the block
            html.append(_render(kind, lines[i:]))
            break
        j = i + 1
        while j < len(lines) and _kind(lines[j]) == kind and kind != "heading":
            j += 1
        html.append(_render(kind, lines[i:j]))
        i = j
    return "".join(html)


def render_reading(text):
    blocks = [b for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    words = len(re.findall(r"\w+", text))
    minutes = max(1, round(words / 180))
    body = "".join(_block(b) for b in blocks)
    return (
        '<details class="notes reading"><summary>Depth reading '
        f'<span class="dr-time">· about {minutes} min</span></summary>'
        f'<div class="notes-content reading-content">{body}</div></details>'
    )


def load(chapter_key):
    name = MODULES.get(chapter_key)
    if not name:
        return {}
    return importlib.import_module(f"depth_reading.{name}").READING


def apply_reading(chapter_key, slides):
    """Replace each slide's notes with its depth reading; keep the lecturer notes for ?lecturer."""
    reading = load(chapter_key)
    missing = []
    for slide in slides:
        own = slide.pop("reading", None)  # a generated slide (e.g. a section break) may bring its own reading
        text = reading.get(slide["title"], own)
        old = slide.get("notes", "")
        if "lecturer-only" in old:  # already applied
            continue
        if text is None:
            missing.append(slide["title"])
            continue
        slide["notes"] = render_reading(text) + (f'<div class="lecturer-only">{old}</div>' if old else "")
    if missing:
        print(f"[depth reading] {chapter_key}: no reading for {len(missing)} slide(s):", file=sys.stderr)
        for title in missing:
            print("   -", title, file=sys.stderr)
    return slides


CSS = """
.reading{margin-top:28px}
.reading>summary{font-weight:750;letter-spacing:.01em}
.reading .dr-time{font-weight:500;opacity:.7;font-size:.85em}
.reading-content{display:block;line-height:1.7;font-size:.97rem;max-width:860px}
.reading-content h4{margin:20px 0 6px;font-size:1.02rem;letter-spacing:0;text-transform:none;color:inherit;border-bottom:1px solid rgba(127,145,165,.35);padding-bottom:4px}
.reading-content p{margin:8px 0}
.reading-content ul,.reading-content ol{margin:6px 0;padding-left:1.4em}
.reading-content li{padding:2px 0}
.reading-content code{font-family:ui-monospace,SFMono-Regular,Menlo,monospace;font-size:.9em;background:rgba(127,145,165,.16);padding:1px 5px;border-radius:5px}
.reading-content h5{margin:0 0 4px;font-size:.68rem;letter-spacing:.13em;text-transform:uppercase;opacity:.8}
.dr-callout,.dr-terms,.dr-check{border:1px solid rgba(127,145,165,.4);border-left-width:4px;border-radius:10px;padding:10px 14px;margin:12px 0;background:rgba(127,145,165,.07)}
.dr-callout p,.dr-check p{margin:2px 0}
.dr-example,.dr-worked{border-left-color:#3a8fd6}
.dr-remember,.dr-formula,.dr-rule{border-left-color:#2a9d8f}
.dr-mistake,.dr-careful{border-left-color:#d9534f}
.dr-try,.dr-think{border-left-color:#e0a030}
.dr-terms{border-left-color:#7a62c9}
.dr-terms dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 14px;margin:4px 0}
.dr-terms dt{font-weight:700}.dr-terms dd{margin:0}
.dr-check{border-left-color:#e0a030}
.dr-check details{margin-top:6px}.dr-check summary{cursor:pointer;font-weight:650;font-size:.9rem;padding:0}
.dr-code{background:rgba(127,145,165,.13);border:1px solid rgba(127,145,165,.3);border-radius:8px;padding:10px 14px;overflow:auto;font-size:.86rem;line-height:1.5;margin:10px 0}
.dr-code code{background:none;padding:0}
.lecturer-only{display:none}
body.lecturer .lecturer-only{display:block}
@media(max-width:620px){.dr-terms dl{grid-template-columns:1fr}.dr-terms dd{margin-bottom:6px}}
"""

SCRIPT = """
if (new URLSearchParams(location.search).has("lecturer")) document.body.classList.add("lecturer");
"""
