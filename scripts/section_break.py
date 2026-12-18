"""Section-break slides: one slide between two syllabus sections that says which section is complete and which begins.

Used by chapter2_deck.py, chapter3_deck.py and chapter4_deck.py. A break goes right after the checkpoint of a section (or
after its last slide when the section has no checkpoint). The slide shows the whole chapter as a strip (done, now, later),
what the students can do now, and the question of the new section. It carries its own depth reading in slide["reading"],
which apply_reading uses when the reading modules have no entry for the title. Styles: .sb-* in scripts/chapter2/chapter2.css.
"""

from html import escape

from chapter2_deck import note, render_notes

WRAP_UP = ("✓", "Wrap-up")


def _strip(sections, done):
    cells = []
    for i, (num, name) in enumerate(sections):
        state = "done" if i <= done else ("now" if i == done + 1 else "later")
        mark = "✓" if state == "done" else ("▶" if state == "now" else "")
        cells.append(f'<div class="sb-step sb-{state}"><b>{mark} {escape(num)}</b><span>{escape(name)}</span></div>')
    if done == len(sections) - 1:
        cells.append('<div class="sb-step sb-now"><b>▶ Wrap-up</b><span>labs, assessment, review</span></div>')
    return '<div class="sb-strip">' + "".join(cells) + "</div>"


def section_break(sections, done, can_now, question, coming, link, check, next_title=None):
    """Return a ready slide dict. `sections` is the list of (number, name) of the chapter; `done` is the index of the section
    just finished. The next section is done + 1, or the wrap-up of the chapter when `done` is the last section.

    can_now: what the students can do now (list of short phrases). question: the question of the next section.
    coming: what the next section contains (list). link: one sentence on how the next part builds on the finished one.
    check: (question, answer) for the depth reading. next_title: the name of the next part, only for the wrap-up."""
    d_num, d_name = sections[done]
    last = done == len(sections) - 1
    n_num, n_name = ("", next_title or "Chapter wrap-up") if last else sections[done + 1]
    n_label = n_name if last else f"{n_num} {n_name}"
    title = (f"Chapter sections complete • {n_name}" if last
             else f"§{n_num} {n_name} • Section {d_num} complete, a new section begins")

    li = lambda items: "".join(f"<li>{escape(x)}</li>" for x in items)
    body = f"""
<div class="sb-wrap">
  {_strip(sections, done)}
  <div class="sb-cols">
    <div class="sb-card sb-card-done"><span class="sb-kicker">✓ Section complete</span><h3>{escape(d_num)} {escape(d_name)}</h3>
      <p>You can now:</p><ul>{li(can_now)}</ul></div>
    <div class="sb-arrow" aria-hidden="true">→</div>
    <div class="sb-card sb-card-next"><span class="sb-kicker">▶ Begins now</span><h3>{escape(n_label)}</h3>
      <p class="sb-question">{escape(question)}</p><p>In this part:</p><ul>{li(coming)}</ul></div>
  </div>
  <p class="sb-link"><strong>The bridge.</strong> {escape(link)}</p>
</div>
"""
    notes = note(
        f"Section {d_num}, {d_name}, is complete. Before we go on, let us say in one minute what we can do now: "
        + "; ".join(can_now) + ".\n\n"
        + f"Now {n_label} begins. Its question is: {question} {link}",
        "In a project, a milestone review closes one phase before the next one starts. Nobody starts the next phase with open questions from the last one.",
        "A trek has a rest point between two stages. You look back at the way you came, and then at the way that is still ahead.",
        f"What can you do now that you could not do at the start of section {d_num}?",
        "; ".join(can_now) + ".",
        "A new section is a new topic that has nothing to do with the old one. It is not: " + link[0].lower() + link[1:],
        f"Let's begin {n_label}.",
        moves=[f"Point at the strip: the green steps are done, the highlighted one starts now.",
               "Ask one student to read the left card aloud, and another to answer the question on the right in one sentence."],
    )

    reading = (
        f"Section **{d_num} {d_name}** is complete. "
        + (f"The sections of this chapter are done; what follows is **{n_name}**." if last else f"Section **{n_num} {n_name}** begins now.")
        + "\n\n## What you finished\n" + "\n".join(f"- {x}" for x in can_now)
        + f"\n\n## What begins now\n**{question}**\n\n" + "\n".join(f"- {x}" for x in coming)
        + f"\n\n## How the two connect\n{link}"
        + f"\n\n?? {check[0]} || {check[1]}\n"
    )
    return {"title": title, "body": body, "notes": render_notes(notes), "demo": "", "reading": reading}
