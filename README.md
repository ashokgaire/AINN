# CMP 342 — Artificial Intelligence and Neural Network

BE Software Engineering · NCIT · Pokhara University ([syllabus](syllabus/AINN.pdf))

## 🌐 Course website: **https://ashokgaire.github.io/AINN/**

Chapters are released as they are taught; the site currently covers **Chapters 0–3**.

| | |
|---|---|
| [Course hub](https://ashokgaire.github.io/AINN/) | slides, labs and everything below in one place |
| [Search](https://ashokgaire.github.io/AINN/search.html) | slides, readings, past papers, questions and labs (press `/` on any page) |
| [Past papers, answered](https://ashokgaire.github.io/AINN/past_papers.html) | every Pokhara University question 2023–2026 with a model answer |
| [Question bank](https://ashokgaire.github.io/AINN/question_bank.html) | practice questions with full worked solutions and figures |
| [Exam guide](https://ashokgaire.github.io/AINN/exam_guide.html) | what to know per chapter and how to answer 2-, 5- and 10-mark questions |
| [Assessments](https://ashokgaire.github.io/AINN/assessments.html) · [Submit work](https://ashokgaire.github.io/AINN/submit.html) | tasks, rubrics, templates and the submission form |

Labs open directly in Google Colab from the site; the first cell of each notebook downloads the files it needs.

## Course map

| Ch | Topic | Hours |
|---:|---|---:|
| 1 | Introduction to Artificial Intelligence | 4 |
| 2 | Intelligent Agents | 5 |
| 3 | Problem Solving and Search Algorithms | 8 |
| 4 | Knowledge Representation and Reasoning | 4 |
| 5 | Expert Systems | 4 |
| 6 | Artificial Neural Networks | 12 |
| 7 | Deep Learning | 8 |

Prescribed practical work (45 hours): search algorithms (Ch 3), a rule-based expert system (Ch 5), a neural-network tool for a software-engineering task (Ch 6), and a CNN and an RNN (Ch 7). Each lab has students write the algorithm themselves; a check explains the first mistake and animates what their code did.

## Repository layout

| Folder | Contents | For students? |
|---|---|---|
| `lectures/` | PowerPoint decks | yes |
| `labs/` | lab notebooks with their `*_tools.py` and requirements files | yes |
| `Assessments/` | take-home task, final assignment (NepaliGPT-mini), rubric, report template | yes |
| `lab_solutions/` | full solutions and a lecturer guide per chapter | lecturer |
| `scripts/` | generators for decks, labs, site, search index and model answers | lecturer |
| `old questions/` | the past Pokhara University papers | — |

The interactive HTML decks are not kept on `main`: they are on the [`ainn-release`](https://github.com/ashokgaire/AINN/tree/ainn-release) branch (the live site) and the `course-site-search-submissions` branch, and `scripts/generate_chapter_web_decks.py` rebuilds them.

Do not edit generated files (decks, notebooks, site pages) by hand; change the source in `scripts/` and rebuild.

## Building and publishing

Requires Python 3 (`pip install -r requirements.txt`; the Ch 6–7 labs also need `labs/requirements-labs.txt`).

```bash
cd scripts
python3 generate_chapter_web_decks.py   # interactive decks
python3 focused_labs/build.py           # Ch 3–7 labs and solutions
python3 generate_static_site.py         # site pages + search index (run after the decks)
python3 check_exam_numbers.py           # re-checks every number in the worked answers
python3 deploy_site.py --push           # publish to the ainn-release branch (GitHub Pages)
```

Settings live in `.env`:

| Variable | Meaning |
|---|---|
| `MAX_PUBLISHED_CHAPTER` | last chapter shown on the public site (0–7); raise it and redeploy to release a chapter |
| `SUBMISSION_FORM_PREFILL` | Google Form behind the Submit buttons (created by `scripts/submission_form.gs`); empty hides them |
| `SITE_REPO`, `SITE_BRANCH` | where the site is published (`ashokgaire/AINN`, `ainn-release`) |

`generate_static_site.py` also writes a preview of all chapters to `review/` (not published). `deploy_site.py` copies only the released pages and the files they link to into the `ainn-release` branch and refuses to publish solutions, scripts or unreleased chapters.
