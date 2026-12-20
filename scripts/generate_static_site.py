"""Generate the GitHub Pages static course website for CMP 342 (NCIT).

Outputs at repository root:
  - index.html        Unified course portal: Lecture Slides (Ch 0–7), Labs & Tutorials
                      (Download + Open in Google Colab), Exam & QA Guide link, Assessments link.
  - exam_guide.html   Chapter-by-chapter Exam & Question-Answering Guide (Ch 1–7).
  - assessments.html  Course Project Guide, Final Assignment (NepaliGPT), Take-Home Task 1,
                      Lab Assessment Rubric, and Lab Report Template rendered from Assessments/*.md.
  - .nojekyll         Ensures GitHub Pages serves all static files as-is.

Never links or exposes lab_solutions/.
"""

from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

import build_search_index
import slide_links
import figures
import qb_solutions
from qb_solutions.pp_figures import figures_for as pp_figures_for
from past_papers_data import CHAPTER_NAMES as PP_CHAPTER_NAMES, PAPERS as PP_PAPERS, QUESTIONS as PP_QUESTIONS
from question_bank_data import QUESTION_BANK
from course_config import LAST_CHAPTER, MAX_PUBLISHED_CHAPTER, SITE_BRANCH, SITE_REPO as DEFAULT_GH_REPO, SUBMISSION_FORM_PREFILL

COURSE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_GH_BRANCH = SITE_BRANCH
# Published GitHub Pages scope comes from MAX_PUBLISHED_CHAPTER in ../.env; review/ always builds ALL chapters.


def _ch_num(label: str) -> int:
    m = re.search(r"\d+", label)
    return int(m.group(0)) if m else 0


def deck_slide_count(href: str) -> int:
    """Number of slides in a generated deck, read from the deck itself so the hub never goes stale."""
    html = (COURSE_DIR / href).read_text(encoding="utf-8")
    m = re.search(r'<script type="application/json" id="slides-data">(.*?)</script>', html, re.S)
    return len(json.loads(m.group(1).replace("<\\/", "</")))


def published_slides(max_ch: int = MAX_PUBLISHED_CHAPTER):
    return [(num, title, href, pptx, deck_slide_count(href), desc)
            for num, title, href, pptx, _count, desc in CHAPTER_SLIDES if _ch_num(num) <= max_ch]


def published_past_questions(max_ch: int = MAX_PUBLISHED_CHAPTER):
    """Past-paper questions of the published chapters, plus older-syllabus topics (ch 9)."""
    return [q for q in PP_QUESTIONS if q["ch"] == 9 or q["ch"] <= max_ch]


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def lab_anchor(lab) -> str:
    return "lab-" + slug(lab["title"] + " " + lab["chapter"])


def submit_url(kind: str, item: str) -> str:
    """Google Form link with the submission type and item filled in ('' when submissions are off)."""
    if not SUBMISSION_FORM_PREFILL:
        return ""
    from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
    parts = urlsplit(SUBMISSION_FORM_PREFILL)
    query = [(k, kind if v == "Lab" else item if v == "ITEM_PLACEHOLDER" else v)
             for k, v in parse_qsl(parts.query, keep_blank_values=True)]
    return urlunsplit(parts._replace(query=urlencode(query)))


def lab_submit_item(lab) -> str:
    chapter = lab["chapter"].replace("Chapter ", "Ch ").replace(" (Ext)", "")
    return f"{chapter} · {lab['title']}"


# Assessment documents students hand in: title → (form type, item label)
ASSESSMENT_SUBMISSIONS = {
    "Take-Home Task 1: Search & Agent Analysis": ("Take-home task", "Take-Home Task 1: Search & Agent Analysis"),
    "Course Project Guide": ("Course project milestone", "Course project"),
    "Final Assignment: NepaliGPT (LoRA Fine-Tuning)": ("Final assignment", "Final Assignment: NepaliGPT"),
}


def submit_button(kind: str, item: str, label: str = "Submit ↗") -> str:
    url = submit_url(kind, item)
    if not url:
        return ""
    return (f'<a class="btn btn-submit" href="{escape(url)}" target="_blank" rel="noopener" '
            f'title="Upload your work for {escape(item)} (NCIT Google account)">{label}</a>')


def published_labs(max_ch: int = MAX_PUBLISHED_CHAPTER):
    return [lab for lab in LABS if _ch_num(lab["chapter"]) <= max_ch]


def published_exam_chapters(max_ch: int = MAX_PUBLISHED_CHAPTER):
    return [item for item in EXAM_CHAPTERS if _ch_num(item["ch"]) <= max_ch]


def published_questions(max_ch: int = MAX_PUBLISHED_CHAPTER):
    return [item for item in QUESTION_BANK if item["chapter"] <= max_ch]


def published_assessment_docs(max_ch: int = MAX_PUBLISHED_CHAPTER):
    docs = [
        ("Course Project Guide", "Assessments/Course_Project_Guide.md", "Project Milestones & Viva"),
        ("Take-Home Task 1: Search & Agent Analysis", "Assessments/Take_Home_Task_01_Search_and_Agent_Analysis.md", "Chapters 2 & 3 · 100 pts"),
        ("Lab Assessment Rubric", "Assessments/Lab_Assessment_Rubric.md", "100-pt Formative Rubric"),
        ("Lab Report Template", "Assessments/Lab_Report_Template.md", "Submission Template"),
    ]
    if max_ch >= 7:
        docs.insert(
            1,
            ("Final Assignment: NepaliGPT (LoRA Fine-Tuning)", "Assessments/Final_Assignment_NepaliGPT/Final_Assignment_NepaliGPT.md", "Final Assignment"),
        )
    return docs


CHAPTER_SLIDES = [
    ("0", "Course Orientation", "interactive_slides/chapter_00_course_orientation.html",
     "lectures/00_Course_Orientation/CMP342_First_Class_Final_90min.pptx", 13,
     "Course outline, preparation, AI-era careers, and human–AI collaboration."),
    ("1", "Introduction to AI", "interactive_slides/chapter_01_introduction_to_ai.html",
     "lectures/01_Introduction_to_AI/CMP342_Chapter1_Introduction_to_AI.pptx", 15,
     "Four approaches to AI, Turing test, foundations, history, and societal impact."),
    ("2", "Intelligent Agents", "interactive_slides/chapter_02_intelligent_agents.html",
     "lectures/02_Intelligent_Agents/CMP342_Chapter2_Intelligent_Agents.pptx", 53,
     "6 interactive simulations: lunar lander, PEAS, 5 agent architectures, and learning agents."),
    ("3", "Problem Solving and Search", "interactive_slides/chapter_03_problem_solving_and_search.html",
     "lectures/03_Problem_Solving_and_Search/CMP342_Chapter3_Problem_Solving_and_Search.pptx", 97,
     "17 simulations: BFS, DFS, IDS, UCS, Greedy, A*, hill climbing, annealing, GA, minimax & alpha–beta."),
    ("4", "Knowledge & Reasoning", "interactive_slides/chapter_04_knowledge_representation_and_reasoning.html",
     "lectures/04_Knowledge_Representation_and_Reasoning/CMP342_Chapter4_Knowledge_Representation_and_Reasoning.pptx", 54,
     "Unified Sherlock AI detective story + 10 simulations: logic, resolution, Bayes nets, frames & ontologies."),
    ("5", "Expert Systems", "interactive_slides/chapter_05_expert_systems.html",
     "lectures/05_Expert_Systems/CMP342_Chapter5_Expert_Systems.pptx", 38,
     "DocByte help-desk story + 6 experiments: MYCIN CFs, 6-box architecture X-ray, 5 representations, forward/backward chaining & CBR."),
    ("6", "Artificial Neural Networks", "interactive_slides/chapter_06_artificial_neural_networks.html",
     "lectures/06_Artificial_Neural_Networks/CMP342_Chapter6_Artificial_Neural_Networks.pptx", 0,
     "Machine-learning types, k-means, perceptron & backpropagation traced by hand, loss, regularization, Adam, cross-validation and confusion matrices, with every past-paper question worked."),
    ("7", "Deep Learning", "interactive_slides/chapter_07_deep_learning.html",
     "lectures/07_Deep_Learning/CMP342_Chapter7_Deep_Learning.pptx", 0,
     "CNN structure, convolution & pooling by hand, RNN, LSTM & GRU gate equations, time-series forecasting, transfer learning, GANs and deep RL."),
]


LABS = [
    {
        "chapter": "Chapter 1",
        "title": "Tutorial 1: AI and Society",
        "notebook": "labs/01_Introduction_to_AI/Tutorial_01_AI_and_Society.ipynb",
        "extras": [("Requirements", "labs/01_Introduction_to_AI/ch1_tutorial1_requirements.txt")],
        "deps": "Python standard library",
        "desc": "Evaluate AI approaches, capabilities, risks, and responsible deployment scenarios.",
    },
    {
        "chapter": "Chapter 2",
        "title": "Tutorial 1: Intelligent Agent Design",
        "notebook": "labs/02_Intelligent_Agents/Tutorial_01_Intelligent_Agent_Design.ipynb",
        "extras": [
            ("Student Guide", "labs/02_Intelligent_Agents/guides/Tutorial_01_Student_Guide.md"),
            ("Requirements", "labs/02_Intelligent_Agents/ch2_tutorial1_requirements.txt"),
        ],
        "deps": "Python standard library",
        "desc": "Design PEAS specifications and compare agent architectures on campus tasks.",
    },
    {
        "chapter": "Chapter 2",
        "title": "Lab 1: Explore and Build an Agent",
        "notebook": "labs/02_Intelligent_Agents/Lab_01_Explore_and_Build_an_Agent.ipynb",
        "extras": [
            ("Tools (.py)", "labs/02_Intelligent_Agents/ch2_lab1_tools.py"),
            ("Student Guide", "labs/02_Intelligent_Agents/guides/Lab_01_Student_Guide.md"),
            ("Requirements", "labs/02_Intelligent_Agents/ch2_lab1_requirements.txt"),
        ],
        "deps": "Python standard library",
        "desc": "Sense, decide, and act inside a simulated agent environment.",
    },
    {
        "chapter": "Chapter 2",
        "title": "Lab 2: Rationality and PEAS",
        "notebook": "labs/02_Intelligent_Agents/Lab_02_Rationality_and_PEAS.ipynb",
        "extras": [
            ("Tools (.py)", "labs/02_Intelligent_Agents/ch2_lab2_tools.py"),
            ("Student Guide", "labs/02_Intelligent_Agents/guides/Lab_02_Student_Guide.md"),
            ("Requirements", "labs/02_Intelligent_Agents/ch2_lab2_requirements.txt"),
        ],
        "deps": "Python standard library",
        "desc": "Evaluate rational decision-making against performance measures.",
    },
    {
        "chapter": "Chapter 2",
        "title": "Lab 3: Five Agent Architectures",
        "notebook": "labs/02_Intelligent_Agents/Lab_03_Five_Agent_Architectures.ipynb",
        "extras": [
            ("Tools (.py)", "labs/02_Intelligent_Agents/ch2_lab3_tools.py"),
            ("Student Guide", "labs/02_Intelligent_Agents/guides/Lab_03_Student_Guide.md"),
            ("Requirements", "labs/02_Intelligent_Agents/ch2_lab3_requirements.txt"),
        ],
        "deps": "Python standard library",
        "desc": "Compare simple reflex, model-based, goal-based, utility-based, and learning agents.",
    },
    {
        "chapter": "Chapter 2",
        "title": "Lab 4: Train a Learning Agent",
        "notebook": "labs/02_Intelligent_Agents/Lab_04_Train_a_Learning_Agent.ipynb",
        "extras": [
            ("Tools (.py)", "labs/02_Intelligent_Agents/ch2_lab4_tools.py"),
            ("Student Guide", "labs/02_Intelligent_Agents/guides/Lab_04_Student_Guide.md"),
            ("Requirements", "labs/02_Intelligent_Agents/ch2_lab4_requirements.txt"),
        ],
        "deps": "gymnasium, matplotlib, numpy",
        "desc": "Train and inspect a reinforcement-learning agent using critic feedback.",
    },
    {
        "chapter": "Chapter 2",
        "title": "Lab 5: Agent Evaluation and Challenge",
        "notebook": "labs/02_Intelligent_Agents/Lab_05_Agent_Evaluation_and_Challenge.ipynb",
        "extras": [
            ("Tools (.py)", "labs/02_Intelligent_Agents/ch2_lab5_tools.py"),
            ("Student Guide", "labs/02_Intelligent_Agents/guides/Lab_05_Student_Guide.md"),
            ("Requirements", "labs/02_Intelligent_Agents/ch2_lab5_requirements.txt"),
        ],
        "deps": "Python standard library",
        "desc": "Benchmark agent reliability across edge cases and changing environments.",
    },
    {
        "chapter": "Chapter 2 (Ext)",
        "title": "Extension: Restaurant Agents (Colab)",
        "notebook": "labs/02_Intelligent_Agents/extensions/Extension_Restaurant_Agents_Colab.ipynb",
        "extras": [
            ("Tools (.py)", "labs/02_Intelligent_Agents/extensions/restaurant_tools.py"),
            ("Guide", "labs/02_Intelligent_Agents/guides/Extension_Restaurant_Agents_Student_Guide.md"),
        ],
        "deps": "See extension guide",
        "desc": "Multi-step service agent extension tailored for Google Colab.",
    },
    {
        "chapter": "Chapter 2 (Ext)",
        "title": "Extension: Vacuum Agents (90 min)",
        "notebook": "labs/02_Intelligent_Agents/extensions/Extension_Vacuum_Agents_90_Minutes.ipynb",
        "extras": [
            ("Tools (.py)", "labs/02_Intelligent_Agents/extensions/vacuum_tools.py"),
            ("Guide", "labs/02_Intelligent_Agents/guides/Extension_Vacuum_Agents_Student_Guide.md"),
        ],
        "deps": "Python standard library",
        "desc": "Classic vacuum-world agent variations and performance scoring.",
    },
    {
        "chapter": "Chapter 2 (Ext)",
        "title": "Extension: Notebook File Agent",
        "notebook": "labs/02_Intelligent_Agents/extensions/Extension_Notebook_File_Agent.ipynb",
        "extras": [
            ("Tools (.py)", "labs/02_Intelligent_Agents/extensions/notebook_file_agent_tools.py"),
            ("Guide", "labs/02_Intelligent_Agents/guides/Extension_Notebook_File_Agent_Student_Guide.md"),
        ],
        "deps": "Python standard library",
        "desc": "Build a bounded file-inspecting tool agent with safety guards.",
    },
    {
        "chapter": "Chapter 3",
        "title": "Lab 1: Uninformed Search (BFS, DFS, IDS)",
        "notebook": "labs/03_Problem_Solving_and_Search/Lab_01_Uninformed_Search_BFS_DFS_IDS.ipynb",
        "extras": [
            ("Tools (.py)", "labs/03_Problem_Solving_and_Search/ch3_lab1_tools.py"),
            ("Requirements", "labs/03_Problem_Solving_and_Search/ch3_lab1_requirements.txt"),
        ],
        "deps": "Python standard library (75 min · 25 marks)",
        "desc": "Implement path reconstruction, BFS, DFS, depth-limited search, and iterative deepening with animated traces.",
    },
    {
        "chapter": "Chapter 3",
        "title": "Lab 2: Informed Search (Greedy & A*)",
        "notebook": "labs/03_Problem_Solving_and_Search/Lab_02_Informed_Search_Greedy_and_A_Star.ipynb",
        "extras": [
            ("Tools (.py)", "labs/03_Problem_Solving_and_Search/ch3_lab2_tools.py"),
            ("Requirements", "labs/03_Problem_Solving_and_Search/ch3_lab2_requirements.txt"),
        ],
        "deps": "Python standard library (75 min · 25 marks)",
        "desc": "Implement greedy best-first and A* on weighted mud mazes, plus uniform-cost search (h=0).",
    },
    {
        "chapter": "Chapter 3",
        "title": "Lab 3: Local Search (Hill Climbing, Annealing, GA)",
        "notebook": "labs/03_Problem_Solving_and_Search/Lab_03_Local_Search_Hill_Climbing_Annealing_Genetic.ipynb",
        "extras": [
            ("Tools (.py)", "labs/03_Problem_Solving_and_Search/ch3_lab3_tools.py"),
            ("Requirements", "labs/03_Problem_Solving_and_Search/ch3_lab3_requirements.txt"),
        ],
        "deps": "Python standard library (75 min · 25 marks)",
        "desc": "Implement hill climbing, simulated annealing, selection, crossover, mutation, and genetic search.",
    },
    {
        "chapter": "Chapter 3",
        "title": "Lab 4: Adversarial Search (Minimax & Alpha–Beta)",
        "notebook": "labs/03_Problem_Solving_and_Search/Lab_04_Adversarial_Search_Minimax_and_Alpha_Beta.ipynb",
        "extras": [
            ("Tools (.py)", "labs/03_Problem_Solving_and_Search/ch3_lab4_tools.py"),
            ("Requirements", "labs/03_Problem_Solving_and_Search/ch3_lab4_requirements.txt"),
        ],
        "deps": "Python standard library (75 min · 25 marks)",
        "desc": "Implement minimax and alpha–beta pruning on lecture trees and tic-tac-toe.",
    },
    {
        "chapter": "Chapter 3 (Ext)",
        "title": "Extension: Search on a Small Graph",
        "notebook": "labs/03_Problem_Solving_and_Search/extensions/Extension_Search_on_a_Small_Graph.ipynb",
        "extras": [
            ("Requirements", "labs/03_Problem_Solving_and_Search/extensions/small_graph_requirements.txt"),
        ],
        "deps": "Python standard library",
        "desc": "Worked graph-search trace notebook for pen-and-paper verification.",
    },
    {
        "chapter": "Chapter 4",
        "title": "Lab 1 (Python): Logic & Bayesian Reasoning",
        "notebook": "labs/04_Knowledge_Representation_and_Reasoning/Lab_01_Logic_and_Bayesian_Reasoning.ipynb",
        "extras": [
            ("Tools (.py)", "labs/04_Knowledge_Representation_and_Reasoning/ch4_lab1_tools.py"),
            ("Requirements", "labs/04_Knowledge_Representation_and_Reasoning/ch4_lab1_requirements.txt"),
        ],
        "deps": "Python standard library (75 min · 25 marks)",
        "desc": "Implement pl_true, truth-table entailment, CNF resolution, joint probability, and enumeration_ask.",
    },
    {
        "chapter": "Chapter 4",
        "title": "Lab 1 (Prolog Option): Logic & Bayes in SWI-Prolog",
        "notebook": "labs/04_Knowledge_Representation_and_Reasoning/Lab_01_Logic_and_Bayesian_Reasoning_Prolog.ipynb",
        "extras": [
            ("Tools (.py)", "labs/04_Knowledge_Representation_and_Reasoning/ch4_lab1_prolog_tools.py"),
            ("Requirements", "labs/04_Knowledge_Representation_and_Reasoning/ch4_lab1_prolog_requirements.txt"),
        ],
        "deps": "SWI-Prolog (auto-installed in Colab)",
        "desc": "Horn clauses, unification (needs/2, missing/3), and Bayesian enumeration with animated proof trees.",
    },
    {
        "chapter": "Chapter 5",
        "title": "Lab 1: Expert System (Chaining & Frames)",
        "notebook": "labs/05_Expert_Systems/Lab_01_Expert_System_Forward_Backward_Chaining_Frames.ipynb",
        "extras": [
            ("Tools (.py)", "labs/05_Expert_Systems/ch5_lab1_tools.py"),
            ("Requirements", "labs/05_Expert_Systems/ch5_lab1_requirements.txt"),
        ],
        "deps": "Python standard library (75 min · 25 marks)",
        "desc": "Build forward chaining, backward chaining, and frame inheritance for a laptop help-desk expert system.",
    },
    {
        "chapter": "Chapter 6",
        "title": "Lab 1: Neural Networks from Scratch",
        "notebook": "labs/06_Artificial_Neural_Networks/Lab_01_Neural_Networks_from_Scratch.ipynb",
        "extras": [
            ("Tools (.py)", "labs/06_Artificial_Neural_Networks/ch6_lab1_tools.py"),
            ("Requirements", "labs/06_Artificial_Neural_Networks/ch6_lab1_requirements.txt"),
        ],
        "deps": "numpy (75 min · 25 marks)",
        "desc": "Implement perceptron, forward pass, backpropagation, gradient descent, and Adam from scratch.",
    },
    {
        "chapter": "Chapter 6",
        "title": "Lab 2: Bug Prediction, Evaluation & Regularization",
        "notebook": "labs/06_Artificial_Neural_Networks/Lab_02_Bug_Prediction_Evaluation_and_Regularization.ipynb",
        "extras": [
            ("Tools (.py)", "labs/06_Artificial_Neural_Networks/ch6_lab2_tools.py"),
            ("Requirements", "labs/06_Artificial_Neural_Networks/ch6_lab2_requirements.txt"),
        ],
        "deps": "numpy (75 min · 25 marks)",
        "desc": "Confusion matrix, precision/recall/F1, k-fold cross-validation, L2 penalty, and dropout.",
    },
    {
        "chapter": "Chapter 7",
        "title": "Lab 1: CNN Digit Recognition",
        "notebook": "labs/07_Deep_Learning/Lab_01_CNN_Digit_Recognition.ipynb",
        "extras": [
            ("Tools (.py)", "labs/07_Deep_Learning/ch7_lab1_tools.py"),
            ("Requirements", "labs/07_Deep_Learning/ch7_lab1_requirements.txt"),
        ],
        "deps": "numpy, torch, scikit-learn (75 min · 25 marks)",
        "desc": "Write convolution, ReLU, and max-pooling in NumPy, then train a PyTorch CNN on digits.",
    },
    {
        "chapter": "Chapter 7",
        "title": "Lab 2: RNN & LSTM Server Load Forecasting",
        "notebook": "labs/07_Deep_Learning/Lab_02_RNN_LSTM_Server_Load_Forecasting.ipynb",
        "extras": [
            ("Tools (.py)", "labs/07_Deep_Learning/ch7_lab2_tools.py"),
            ("Requirements", "labs/07_Deep_Learning/ch7_lab2_requirements.txt"),
        ],
        "deps": "numpy, torch (75 min · 25 marks)",
        "desc": "Implement RNN & LSTM cells, sequence windowing, and PyTorch time-series forecasting.",
    },
]


COMMON_CSS = """
:root{
  --ink:#17263a; --muted:#576a7d; --teal:#196861; --teal-dark:#124d47;
  --amber:#b86b09; --paper:#f4f7f8; --card:#ffffff; --line:#d8e3e8;
}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 Inter,system-ui,-apple-system,sans-serif}
a{color:var(--teal)}
.nav-top{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:30}
.nav-inner{width:min(1160px,calc(100% - 32px));margin:auto;display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 0;flex-wrap:wrap}
.brand{font-weight:850;letter-spacing:-.02em;color:var(--ink);text-decoration:none;font-size:1.05rem;display:flex;align-items:center;gap:8px}
.brand span{background:var(--teal);color:#fff;font-size:.72rem;letter-spacing:.1em;padding:3px 8px;border-radius:999px;text-transform:uppercase}
.nav-links{display:flex;gap:8px;flex-wrap:wrap}
.nav-links a{text-decoration:none;color:var(--ink);font-weight:650;font-size:.92rem;padding:7px 12px;border-radius:8px}
.nav-links a:hover,.nav-links a.active{background:#e7f3f1;color:var(--teal-dark)}
.wrap{width:min(1160px,calc(100% - 32px));margin:auto}
.hero{padding:44px 0 28px}
.eyebrow{color:var(--teal);font-weight:800;letter-spacing:.14em;font-size:.76rem;text-transform:uppercase}
h1{font-size:clamp(1.95rem,4.4vw,3.3rem);line-height:1.06;letter-spacing:-.03em;margin:10px 0 14px;max-width:860px}
.lead{color:var(--muted);font-size:1.08rem;max-width:800px;margin:0}
.pills{display:flex;flex-wrap:wrap;gap:9px;margin-top:18px}
.pill{border:1px solid #c6ddd9;background:#fff;padding:6px 12px;border-radius:999px;font-size:.86rem;color:#245954;font-weight:600}
.sec-head{display:flex;justify-content:space-between;align-items:end;gap:16px;flex-wrap:wrap;margin:34px 0 16px;border-bottom:2px solid var(--line);padding-bottom:10px}
.sec-head h2{margin:0;font-size:1.55rem;letter-spacing:-.02em}
.sec-head p{margin:0;color:var(--muted);font-size:.95rem}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.grid-3{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:20px;box-shadow:0 8px 24px #1d34480a;display:flex;flex-direction:column;gap:10px}
.card:hover{border-color:#98c4be}
.card-top{display:flex;justify-content:space-between;align-items:center;gap:8px;font-size:.74rem;font-weight:800;letter-spacing:.09em;text-transform:uppercase;color:#687b8f}
.card h3{margin:2px 0 0;font-size:1.2rem;line-height:1.25}
.card p{margin:0;color:var(--muted);font-size:.95rem;flex:1}
.actions{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:4px}
.btn{display:inline-flex;align-items:center;gap:6px;text-decoration:none;font-weight:700;font-size:.88rem;padding:8px 13px;border-radius:9px;border:1px solid transparent;cursor:pointer}
.btn-primary{background:var(--teal);color:#fff}
.btn-primary:hover{background:var(--teal-dark)}
.btn-colab{background:#fff8eb;color:#8f5200;border-color:#f0cf92}
.btn-colab:hover{background:#ffefd1}
.btn-ghost{background:#f3f7f9;color:var(--ink);border-color:#d4e0e8}
.btn-ghost:hover{background:#e7eff4}
.btn-submit{background:#eef0ff;color:#3a3f9e;border-color:#c9cdf5}
.btn-submit:hover{background:#e0e3ff}
.badge{display:inline-block;background:#eef4f7;color:#3c5368;padding:2px 8px;border-radius:6px;font-size:.78rem;font-weight:650}
.toolbar{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;justify-content:space-between;margin-bottom:16px}
.filter-pills{display:flex;flex-wrap:wrap;gap:6px}
.filter-btn{border:1px solid var(--line);background:#f7fafb;color:var(--ink);padding:6px 12px;border-radius:999px;font-weight:650;font-size:.85rem;cursor:pointer}
.filter-btn.active{background:var(--teal);color:#fff;border-color:var(--teal)}
.repo-box{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:.85rem;color:var(--muted)}
.repo-box input{padding:5px 9px;border:1px solid #bfd0db;border-radius:7px;font:600 .85rem ui-monospace,monospace;color:var(--ink);width:230px}
.callout{background:#fff;border:1px solid var(--line);border-left:5px solid var(--teal);border-radius:12px;padding:14px 18px;margin:14px 0}
.callout.warn{border-left-color:var(--amber);background:#fffcf4}
footer{border-top:1px solid var(--line);margin-top:46px;padding:22px 0 40px;color:var(--muted);font-size:.9rem}
@media(max-width:860px){.grid,.grid-3{grid-template-columns:1fr}}
"""+slide_links.SLIDE_LINK_CSS+figures.CSS+""""""


def nav_bar(active: str, asset_prefix: str = "", review_banner: bool = False) -> str:
    links = [
        ("index.html", "Hub", "home"),
        ("index.html#chapters", "Chapters", "slides"),
        ("index.html#labs", "Labs", "labs"),
        ("past_papers.html", "Past Papers", "past"),
        ("question_bank.html", "Question Bank", "qbank"),
        ("exam_guide.html", "Exam Guide", "exam"),
        ("assessments.html", "Assessments", "assessments"),
    ] + ([("submit.html", "Submit", "submit")] if SUBMISSION_FORM_PREFILL else [])
    items = "".join(
        f'<a href="{href}" class="{"active" if key == active else ""}">{label}</a>'
        for href, label, key in links
    )
    banner = (
        '<div style="background:#17263a;color:#f5f9fc;font-size:.84rem;padding:6px 16px;text-align:center">'
        f'<strong>LOCAL REVIEW PREVIEW (All Chapters 0–{LAST_CHAPTER})</strong> — Not yet published to GitHub Pages. '
        f'<a href="{asset_prefix}index.html" style="color:#ffd275;font-weight:700">Switch to Public Site (Ch 0–{MAX_PUBLISHED_CHAPTER}) →</a>'
        '</div>'
        if review_banner else ""
    )
    search = (
        '<a class="nav-search" href="search.html" data-course-search title="Search the course (/ or Ctrl+K)">'
        '<span><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" '
        'stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>Search</span>'
        '<span class="nav-search-keys"><kbd>/</kbd></span></a>'
    )
    return (
        banner
        + '<nav class="nav-top"><div class="nav-inner">'
        '<a class="brand" href="index.html"><span>CMP 342</span> AI &amp; Neural Network</a>'
        f'<div class="nav-links">{items}</div>{search}'
        "</div></nav>"
    )


def search_assets(asset_prefix: str = "", review_banner: bool = False) -> str:
    """<head> tags every hub page needs for course search (quick panel, / and Ctrl+K)."""
    scope = "review" if review_banner else "public"
    return (
        f'<link rel="stylesheet" href="{asset_prefix}assets/cmp342-search.css">\n'
        f'<script src="{asset_prefix}assets/cmp342-search.js" data-scope="{scope}" data-index="search_index.js" defer></script>'
    )


def md_to_html(text: str, id_prefix: str | None = None) -> str:
    """Minimal, faithful Markdown-to-HTML converter for course assessment markdown files.

    With id_prefix, every ## heading gets id="<id_prefix>--<heading-slug>" so search results can
    link straight to a section."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0

    def inline(s: str) -> str:
        s = escape(s, quote=False)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<em>\1</em>", s)
        s = re.sub(r"(?<![\w*])\*(?=\S)(.+?)(?<=\S)\*(?![\w*])", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        return s.replace("¦", "|")

    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.lstrip().startswith("<figure"):
            out.append(line.strip())  # a figure from figures.py, already HTML
            i += 1
            continue
        if line.startswith("```"):
            i += 1
            buf = []
            while i < len(lines) and not lines[i].startswith("```"):
                buf.append(escape(lines[i]))
                i += 1
            i += 1
            out.append(f'<pre class="md-code"><code>' + "\n".join(buf) + "</code></pre>")
            continue
        if line.startswith("#"):
            lvl = min(4, len(line) - len(line.lstrip("#")))
            hid = f' id="{id_prefix}--{slug(line[lvl:].strip())}"' if id_prefix and lvl == 2 else ""
            out.append(f"<h{lvl}{hid}>{inline(line[lvl:].strip())}</h{lvl}>")
            i += 1
            continue
        if "|" in line and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
            headers = [c.strip() for c in line.strip().strip("|").split("|")]
            i += 2
            rows = []
            while i < len(lines) and "|" in lines[i]:
                rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
                i += 1
            ths = "".join(f"<th>{inline(h)}</th>" for h in headers)
            trs = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f'<div class="table-wrap"><table class="md-table"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>')
            continue
        if line.lstrip().startswith("- "):
            items = []
            while i < len(lines) and lines[i].lstrip().startswith("- "):
                items.append(f"<li>{inline(lines[i].lstrip()[2:])}</li>")
                i += 1
            out.append("<ul>" + "".join(items) + "</ul>")
            continue
        if re.match(r"^\d+\.\s+", line.lstrip()):
            items = []
            while i < len(lines) and re.match(r"^\d+\.\s+", lines[i].lstrip()):
                items.append("<li>" + inline(re.sub(r'^\d+\.\s+', '', lines[i].lstrip())) + "</li>")
                i += 1
            out.append("<ol>" + "".join(items) + "</ol>")
            continue
        para = [line]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(("#", "- ", "```")) and not re.match(r"^\d+\.\s+", lines[i].lstrip()):
            para.append(lines[i].rstrip())
            i += 1
        out.append(f"<p>{inline(' '.join(para))}</p>")
    return "\n".join(out)


def verify_assets(max_ch: int = MAX_PUBLISHED_CHAPTER) -> None:
    missing = []
    for _, _, slide_path, pptx_path, _, _ in published_slides(max_ch):
        for p in (slide_path, pptx_path):
            if not (COURSE_DIR / p).is_file():
                missing.append(p)
    for lab in published_labs(max_ch):
        if not (COURSE_DIR / lab["notebook"]).is_file():
            missing.append(lab["notebook"])
        for _, extra in lab["extras"]:
            if not (COURSE_DIR / extra).is_file():
                missing.append(extra)
    extras = [
        "interactive_slides/rl_waiter_playground.html",
        "syllabus/AINN.pdf",
    ] + [rel for _, rel, _ in published_assessment_docs(max_ch)]
    if max_ch >= 7:
        extras.extend([
            "Assessments/Final_Assignment_NepaliGPT/NepaliGPT_Starter.ipynb",
            "Assessments/Final_Assignment_NepaliGPT/nepaligpt_tools.py",
            "Assessments/Final_Assignment_NepaliGPT/requirements.txt",
        ])
    for extra in extras:
        if not (COURSE_DIR / extra).is_file():
            missing.append(extra)
    if missing:
        raise FileNotFoundError("Missing referenced site assets:\n" + "\n".join(missing))


HUB_CSS = """
.hero-search{display:flex;gap:10px;margin:22px 0 6px;max-width:820px}
.hero-search .btn{padding:0 22px;font-size:1rem}
.hero-chips{display:flex;flex-wrap:wrap;gap:7px;margin:10px 0 0;font-size:.86rem;color:var(--muted);align-items:center}
.hero-chips a{border:1px solid #d3e0e7;background:#fff;color:#2d4a5f;border-radius:999px;padding:3px 10px;text-decoration:none;font-weight:600}
.hero-chips a:hover{border-color:#8fc1ba;color:#124d47}
.grid-4{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
.portal{background:#fff;border:1px solid var(--line);border-radius:16px;padding:18px;text-decoration:none;color:inherit;display:flex;flex-direction:column;gap:6px;box-shadow:0 8px 24px #1d34480a;transition:transform .15s,border-color .15s}
.portal:hover{transform:translateY(-2px);border-color:#98c4be}
.portal .num{font-size:1.9rem;font-weight:850;letter-spacing:-.03em;color:var(--teal-dark);line-height:1}
.portal h3{margin:2px 0 0;font-size:1.08rem}
.portal p{margin:0;color:var(--muted);font-size:.9rem;flex:1}
.portal .go{font-weight:750;color:var(--teal);font-size:.88rem}
.portal.accent{background:linear-gradient(160deg,#fff 40%,#fff6e6);border-color:#f0d6a6}
.portal.accent .num{color:#a35f00}
.ch-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.ch-card{background:#fff;border:1px solid var(--line);border-radius:18px;padding:20px;display:grid;grid-template-columns:auto 1fr;gap:4px 16px;box-shadow:0 8px 24px #1d34480a}
.ch-card:hover{border-color:#98c4be}
.ch-num{grid-row:span 4;width:54px;height:54px;border-radius:14px;background:#e3f4f1;color:var(--teal-dark);display:grid;place-items:center;font-size:1.55rem;font-weight:850}
.ch-card h3{margin:0;font-size:1.22rem;line-height:1.25}
.ch-card p{margin:0;color:var(--muted);font-size:.93rem}
.ch-stats{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.8rem;font-weight:700;color:#55697d;margin-top:4px}
.ch-stats a{color:inherit;text-decoration:none;border-bottom:1px dotted #9db3c2}
.ch-stats a:hover{color:var(--teal-dark);border-bottom-color:var(--teal)}
.ch-card .actions{grid-column:2}
.lab-card{scroll-margin-top:90px}
@media(max-width:980px){.grid-4{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:860px){.ch-grid{grid-template-columns:1fr}}
@media(max-width:520px){.grid-4{grid-template-columns:1fr}.hero-search .btn{display:none}.ch-card{grid-template-columns:1fr}.ch-num{grid-row:auto}.ch-card .actions{grid-column:1}}
"""

SEARCH_ICON = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" '
               'stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>')


def build_index_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "", review_banner: bool = False) -> str:
    slides = published_slides(max_ch)
    labs = published_labs(max_ch)
    qgroups = published_questions(max_ch)
    past = published_past_questions(max_ch)
    q_short = sum(len(g["short"]) for g in qgroups)
    q_long = sum(len(g["long"]) for g in qgroups)
    total_slides = sum(c[4] for c in slides)
    ch_range = f"0–{max_ch}"
    exam_range = f"1–{max_ch}"
    past_by_ch = {}
    for q in past:
        past_by_ch[q["ch"]] = past_by_ch.get(q["ch"], 0) + 1
    qb_by_ch = {g["chapter"]: len(g["short"]) + len(g["long"]) for g in qgroups}
    labs_by_ch = {}
    for lab in labs:
        labs_by_ch.setdefault(_ch_num(lab["chapter"]), []).append(lab)
    hot = sorted(past, key=lambda q: -len(q["asked"]))[:4]

    ch_cards = []
    for num, title, href, pptx, count, desc in slides:
        n = int(num)
        stats = [f"{count} slides"]
        if labs_by_ch.get(n):
            k = len(labs_by_ch[n])
            stats.append(f'<a href="#{lab_anchor(labs_by_ch[n][0])}">{k} lab{"s" if k > 1 else ""}</a>')
        if qb_by_ch.get(n):
            stats.append(f'<a href="question_bank.html?ch={n}">{qb_by_ch[n]} practice questions</a>')
        if past_by_ch.get(n):
            stats.append(f'<a href="past_papers.html?ch={n}">{past_by_ch[n]} past-paper questions</a>')
        stats.append(f'<a href="search.html?ch={n}">browse all</a>')
        ch_cards.append(f"""<article class="ch-card" id="chapter-{n}">
  <div class="ch-num">{escape(num)}</div>
  <h3>{escape(title)}</h3>
  <p>{escape(desc)}</p>
  <div class="ch-stats">{"".join(f"<span>{s}</span>" for s in stats)}</div>
  <div class="actions">
    <a class="btn btn-primary" href="{asset_prefix}{escape(href)}">Open slides ↗</a>
    <a class="btn btn-ghost" href="{asset_prefix}{escape(href)}?lecturer">Lecturer view</a>
    <a class="btn btn-ghost" href="{asset_prefix}{escape(pptx)}" download>PPTX</a>
  </div>
</article>""")

    chapters = sorted({lab["chapter"] for lab in labs}, key=lambda c: (c.replace(" (Ext)", ""), "(Ext)" in c))
    filter_buttons = '<button type="button" class="filter-btn active" data-filter="all">All Chapters</button>' + "".join(
        f'<button type="button" class="filter-btn" data-filter="{escape(ch)}">{escape(ch)}</button>' for ch in chapters
    )
    lab_cards = []
    for lab in labs:
        nb = lab["notebook"]
        extras_html = "".join(
            f'<a class="btn btn-ghost" href="{asset_prefix}{escape(path)}" download>{escape(label)}</a>'
            for label, path in lab["extras"]
        )
        lab_cards.append(
            f"""<article class="card lab-card" id="{lab_anchor(lab)}" data-chapter="{escape(lab['chapter'])}">
  <div class="card-top"><span>{escape(lab['chapter'])}</span><span class="badge">{escape(lab['deps'])}</span></div>
  <h3>{escape(lab['title'])}</h3>
  <p>{escape(lab['desc'])}</p>
  <div class="actions">
    <a class="btn btn-colab colab-link" data-nb="{escape(nb)}" href="https://colab.research.google.com/github/{DEFAULT_GH_REPO}/blob/{DEFAULT_GH_BRANCH}/{escape(nb)}" target="_blank" rel="noopener">Open in Colab ↗</a>
    <a class="btn btn-primary" href="{asset_prefix}{escape(nb)}" download>Download .ipynb</a>
    {submit_button("Lab", lab_submit_item(lab), "Submit lab ↗")}
    {extras_html}
  </div>
</article>"""
        )

    mode_label = (
        "Local review preview of <strong>all chapters (0–7)</strong>"
        if review_banner else f"Course portal, published through <strong>Chapter {max_ch}</strong>"
    )
    hot_links = "".join(
        f'<a href="past_papers.html#pp-{q["id"]}">{escape(q["topic"])} · {len(q["asked"])}×</a>' for q in hot
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 · Artificial Intelligence &amp; Neural Network · NCIT</title>
<style>{COMMON_CSS}{HUB_CSS}</style>
{search_assets(asset_prefix, review_banner)}
</head>
<body>
{nav_bar("home", asset_prefix=asset_prefix, review_banner=review_banner)}
<main class="wrap">
  <header class="hero">
    <div class="eyebrow">Pokhara University · NCIT BE Software Engineering · CMP 342</div>
    <h1>Artificial Intelligence &amp; Neural Network</h1>
    <p class="lead">{mode_label}: interactive slides with a depth reading under every slide, Colab-ready labs, every past-paper question answered, a practice bank, exam guides and assessments — all searchable from one box.</p>
    <form class="hero-search" data-hero-search role="search">
      <label class="sp-box">{SEARCH_ICON}<input type="search" placeholder="Search {total_slides} slides, {len(past)} past-paper answers, {q_short + q_long} practice questions, labs…" aria-label="Search the course"></label>
      <button class="btn btn-primary" type="submit">Search</button>
    </form>
    <div class="hero-chips">Try
      <a href="search.html?q=alpha-beta%20pruning">alpha-beta pruning</a>
      <a href="search.html?q=%22water%20jug%22">"water jug"</a>
      <a href="search.html?q=type%3Apast%20a*">type:past a*</a>
      <a href="search.html?q=backprop">backprop</a>
      <a href="search.html?q=hueristic">hueristic</a>
      · press <kbd>/</kbd> anywhere
    </div>
    <div class="pills">
      <span class="pill">{len(slides)} chapters · {total_slides} slides</span>
      <span class="pill">{len(labs)} labs &amp; tutorials</span>
      <span class="pill">{len(past)} past-paper questions, answered</span>
      <span class="pill">{q_short + q_long} practice questions</span>
      <span class="pill">Works offline</span>
    </div>
  </header>

  <section aria-label="Exam preparation">
    <div class="sec-head"><h2>Prepare for the exam</h2><p>Start with the past papers: they show what Pokhara University actually asks.</p></div>
    <div class="grid-4">
      <a class="portal accent" href="past_papers.html"><span class="num">{len(past)}</span><h3>Past papers, answered</h3><p>Every question of 9 Pokhara University papers (2023–2026), grouped by chapter, with how often each was asked and a full model answer.</p><span class="go">Open past papers →</span></a>
      <a class="portal" href="question_bank.html"><span class="num">{q_short + q_long}</span><h3>Question bank</h3><p>{q_short} short and {q_long} long practice questions for Chapters {exam_range}, with model answers.</p><span class="go">Practise →</span></a>
      <a class="portal" href="exam_guide.html"><span class="num">{len(published_exam_chapters(max_ch))}</span><h3>Exam &amp; answering guide</h3><p>What to know per chapter, how to structure 2-, 5- and 10-mark answers, and the common traps.</p><span class="go">Read the guide →</span></a>
      <a class="portal" href="assessments.html"><span class="num">{len(published_assessment_docs(max_ch))}</span><h3>Assessments</h3><p>Course project guide, take-home tasks{", NepaliGPT final assignment" if max_ch >= 7 else ""}, lab rubric and report template.</p><span class="go">See assessments →</span></a>
    </div>
    <div class="hero-chips" style="margin-top:12px">Most asked: {hot_links}</div>
  </section>

  <section id="chapters">
    <span id="slides"></span>
    <div class="sec-head">
      <h2>Chapters {ch_range}</h2>
      <p>In a deck: <kbd>←</kbd> <kbd>→</kbd> move, <kbd>/</kbd> search the chapter, <kbd>F</kbd> focus; every slide has its own link.</p>
    </div>
    <div class="ch-grid">{"".join(ch_cards)}</div>
    <div class="callout" style="margin-top:16px"><strong>Also:</strong> <a href="{asset_prefix}interactive_slides/rl_waiter_playground.html">reinforcement-learning playground</a> · <a href="{asset_prefix}syllabus/AINN.pdf">syllabus (PDF)</a> · <a href="lecture_slides.html">plain chapter launcher</a></div>
  </section>

  <section id="labs">
    <div class="sec-head">
      <h2>Labs &amp; tutorials</h2>
      <p>Download, or open in Google Colab. Keep each notebook with its <code>*_tools.py</code> file.</p>
    </div>
    <div class="toolbar">
      <div class="filter-pills" role="group" aria-label="Filter labs by chapter">{filter_buttons}</div>
      <div class="repo-box">
        <label for="gh-repo">Colab GitHub repo:</label>
        <input id="gh-repo" type="text" value="{DEFAULT_GH_REPO}" aria-label="GitHub owner and repo">
        <input id="gh-branch" type="text" value="{DEFAULT_GH_BRANCH}" style="width:88px" aria-label="GitHub branch">
      </div>
    </div>
    <div class="callout warn"><strong>Colab tip:</strong> Colab opens <em>only</em> the <code>.ipynb</code> file; it does not copy the matching <code>ch*_lab*_tools.py</code>. Upload the <strong>Tools (.py)</strong> file into Colab's Files panel, or run <code>!wget https://raw.githubusercontent.com/{DEFAULT_GH_REPO}/{DEFAULT_GH_BRANCH}/&lt;path-to-tools.py&gt;</code> in a cell. Locally, keep both files in one folder.</div>
    <div class="grid">{"".join(lab_cards)}</div>
  </section>
</main>
<footer class="wrap">
  CMP 342 · NCIT BE Software Engineering · Generated by <code>scripts/generate_static_site.py</code> · <a href="search.html">Search</a> · <a href="lecture_slides.html">Chapter launcher</a>
</footer>
<script>
(function(){{
  const repoInput = document.getElementById("gh-repo");
  const branchInput = document.getElementById("gh-branch");
  const savedRepo = localStorage.getItem("cmp342_gh_repo");
  const savedBranch = localStorage.getItem("cmp342_gh_branch");
  if (!savedRepo && location.hostname.endsWith(".github.io")) {{
    const owner = location.hostname.split(".")[0];
    const seg = location.pathname.split("/").filter(Boolean)[0];
    repoInput.value = seg && !seg.includes(".") ? owner + "/" + seg : owner + "/" + location.hostname;
  }} else if (savedRepo) {{
    repoInput.value = savedRepo;
  }}
  if (savedBranch) branchInput.value = savedBranch;
  function syncColabLinks() {{
    const repo = repoInput.value.trim() || "{DEFAULT_GH_REPO}";
    const branch = branchInput.value.trim() || "{DEFAULT_GH_BRANCH}";
    localStorage.setItem("cmp342_gh_repo", repo);
    localStorage.setItem("cmp342_gh_branch", branch);
    document.querySelectorAll(".colab-link").forEach(a => {{
      a.href = "https://colab.research.google.com/github/" + repo + "/blob/" + branch + "/" + a.dataset.nb;
    }});
  }}
  repoInput.addEventListener("input", syncColabLinks);
  branchInput.addEventListener("input", syncColabLinks);
  syncColabLinks();
  document.querySelectorAll(".filter-btn").forEach(btn => {{
    btn.addEventListener("click", () => {{
      document.querySelectorAll(".filter-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      const f = btn.dataset.filter;
      document.querySelectorAll(".lab-card").forEach(card => {{
        card.style.display = (f === "all" || card.dataset.chapter === f) ? "" : "none";
      }});
    }});
  }});
}})();
</script>
</body>
</html>"""


PP_CSS = """
.md-body h1,.md-body h2{font-size:1.2rem;margin:16px 0 6px}
.md-body h3,.md-body h4{font-size:1.05rem;margin:12px 0 4px}
.md-body p{margin:8px 0}
.md-body ul,.md-body ol{margin:6px 0;padding-left:1.4em}
.md-table{width:100%;border-collapse:collapse;font-size:.92rem;margin:10px 0}
.md-table th,.md-table td{border:1px solid var(--line);padding:6px 9px;text-align:left;vertical-align:top}
.md-table th{background:#eef4f7}
.table-wrap{overflow-x:auto}
.md-code{background:#f0f4f8;border:1px solid var(--line);border-radius:9px;padding:10px 14px;overflow-x:auto;font-size:.86rem;line-height:1.45}
.pp-heat{width:100%;border-collapse:separate;border-spacing:3px;font-size:.86rem;background:#fff;border:1px solid var(--line);border-radius:14px;padding:8px}
.pp-heat th{font-size:.72rem;color:#687b8f;font-weight:750;text-align:center;padding:4px}
.pp-heat th small{display:block;font-weight:600;letter-spacing:.04em;text-transform:uppercase}
.pp-heat td{text-align:center;border-radius:6px;padding:6px 4px;font-weight:700;color:#17263a}
.pp-heat td.row{text-align:left;font-weight:650;color:#2d4a5f;white-space:nowrap;padding-right:12px}
.pp-heat a{color:inherit;text-decoration:none}
.pp-ch{margin-top:26px}
.pp-list{display:grid;gap:12px}
.pp-q{background:#fff;border:1px solid var(--line);border-radius:14px;padding:16px 18px;scroll-margin-top:90px}
.pp-head{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center}
.pp-topic{font-size:.78rem;font-weight:800;letter-spacing:.07em;text-transform:uppercase;color:var(--teal)}
.pp-badges{display:flex;gap:6px;flex-wrap:wrap}
.pp-badge{font-size:.74rem;font-weight:750;border-radius:6px;padding:2px 8px;background:#eef4f7;color:#3c5368}
.pp-badge.hot{background:#ffe2b3;color:#7c4700}
.pp-badge.warm{background:#fff0d6;color:#8a4f00}
.pp-badge.prev{background:#f1eefc;color:#5b45a0}
.pp-text{margin:8px 0;font-weight:650;font-size:1.02rem}
.pp-asked{display:flex;flex-wrap:wrap;gap:6px}
.pp-asked span{font-size:.78rem;background:#f6f9fb;border:1px solid #dfe8ee;border-radius:999px;padding:2px 9px;color:#4b6075}
.pp-asked span.new{border-color:#bfe0da;background:#effaf8;color:#14635c}
.pp-ans{margin-top:10px;border-top:1px dashed var(--line);padding-top:8px}
.pp-ans summary{cursor:pointer;font-weight:750;color:var(--teal)}
.pp-tools{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.pp-tools select,.pp-tools input{padding:7px 10px;border:1px solid #bfd0db;border-radius:9px;font:inherit;font-size:.9rem;background:#fff}
.pp-tools input{min-width:220px;flex:1}
.pp-count{color:var(--muted);font-size:.9rem;margin:10px 0 0}
"""


def build_past_papers_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "", review_banner: bool = False) -> str:
    qs = published_past_questions(max_ch)
    paper_keys = list(PP_PAPERS)
    chapters = sorted({q["ch"] for q in qs})
    appearances = sum(len(q["asked"]) for q in qs)

    def ch_label(c):
        return f"Ch {c} · {PP_CHAPTER_NAMES[c]}" if c != 9 else PP_CHAPTER_NAMES[9]

    # Heat map: marks asked per chapter per paper.
    marks = {(c, p): 0 for c in chapters for p in paper_keys}
    for q in qs:
        for p, _num, mk in q["asked"]:
            marks[(q["ch"], p)] += mk
    top = max(marks.values()) or 1
    head = "".join(
        f'<th><a href="?paper={p}">{escape(PP_PAPERS[p][0])}<small>{"new" if PP_PAPERS[p][1] == "new" else "previous"}</small></a></th>'
        for p in paper_keys
    )
    rows = []
    for c in chapters:
        cells = []
        for p in paper_keys:
            v = marks[(c, p)]
            alpha = 0 if not v else 0.12 + 0.75 * v / top
            cells.append(f'<td style="background:rgba(25,104,97,{alpha:.2f});color:{"#fff" if alpha > .5 else "#17263a"}">{v or "·"}</td>')
        rows.append(f'<tr><td class="row"><a href="?ch={c}">{escape(ch_label(c))}</a></td>{"".join(cells)}</tr>')
    heat = f'<div class="table-wrap"><table class="pp-heat"><thead><tr><th></th>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'

    sections = []
    for c in chapters:
        items = []
        for q in sorted((q for q in qs if q["ch"] == c), key=lambda q: -len(q["asked"])):
            n = len(q["asked"])
            mk = sorted({m for _, _, m in q["asked"]})
            badges = [f'<span class="pp-badge {"hot" if n >= 4 else "warm" if n >= 2 else ""}">asked {n}×</span>',
                      f'<span class="pp-badge">{"/".join(map(str, mk))} marks</span>']
            if q["syllabus"] == "previous":
                badges.append('<span class="pp-badge prev">previous syllabus</span>')
            asked = "".join(
                f'<span class="{"new" if PP_PAPERS[p][1] == "new" else ""}">{escape(PP_PAPERS[p][0])} · Q{escape(num)} · {m} marks</span>'
                for p, num, m in q["asked"]
            )
            items.append(f"""<article class="pp-q" id="pp-{q['id']}" data-ch="{c}" data-n="{n}" data-syl="{q['syllabus']}" data-papers="{' '.join(sorted({p for p, _, _ in q['asked']}))}">
  <div class="pp-head"><span class="pp-topic">{escape(q['topic'])}</span><span class="pp-badges">{"".join(badges)}</span></div>
  <p class="pp-text">{escape(q['q'])}</p>
  <div class="pp-asked">{asked}</div>
  <details class="pp-ans"><summary>Model answer</summary><div class="md-body">{pp_figures_for(q['id'])}{md_to_html(q['answer'])}</div>{slide_links.links_html(slide_links.match("pp:" + q["id"], q["ch"], q["q"] + " " + q["tags"], q["topic"]), asset_prefix)}</details>
</article>""")
        sections.append(f"""<section class="pp-ch" data-ch="{c}" id="pp-ch-{c}">
  <div class="sec-head"><h2>{escape(ch_label(c))}</h2><p>{len(items)} question{"s" if len(items) != 1 else ""}, most asked first</p></div>
  <div class="pp-list">{"".join(items)}</div>
</section>""")

    ch_buttons = '<button type="button" class="filter-btn active" data-ch="all">All</button>' + "".join(
        f'<button type="button" class="filter-btn" data-ch="{c}">{"Ch " + str(c) if c != 9 else "Older syllabus"}</button>' for c in chapters
    )
    paper_opts = '<option value="all">All 9 papers</option>' + "".join(
        f'<option value="{p}">{escape(PP_PAPERS[p][0])} ({"new" if PP_PAPERS[p][1] == "new" else "previous"} syllabus)</option>' for p in paper_keys
    )
    scope_note = "" if max_ch >= 7 else f'<div class="callout warn">This public site shows questions for Chapters 1–{max_ch} (and older-syllabus topics). Questions for later chapters appear when those chapters are published.</div>'
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 · Past Papers, Answered · NCIT</title>
<style>{COMMON_CSS}{PP_CSS}</style>
{search_assets(asset_prefix, review_banner)}
</head>
<body>
{nav_bar("past", asset_prefix=asset_prefix, review_banner=review_banner)}
<main class="wrap">
  <header class="hero">
    <div class="eyebrow">Pokhara University · CMP 342 · 2023–2026</div>
    <h1>Past papers, answered</h1>
    <p class="lead">Every question from 9 Pokhara University papers — 3 on the current syllabus, 6 on the previous one — merged where the same question returns: <strong>{len(qs)} distinct questions</strong>, asked <strong>{appearances} times</strong>. Each has a model answer written to the marks; the numbers in worked answers are checked by script.</p>
  </header>
  {scope_note}
  <div class="sec-head"><h2>Where the marks go</h2><p>Marks per chapter in each paper. Click a chapter or paper to filter.</p></div>
  {heat}

  <div class="sec-head"><h2>Questions</h2><p>Use <a href="search.html?type=past" >search</a> for ranked results across answers.</p></div>
  <div class="toolbar">
    <div class="filter-pills" id="pp-ch-filters">{ch_buttons}</div>
    <div class="pp-tools">
      <select id="pp-paper" aria-label="Filter by paper">{paper_opts}</select>
      <select id="pp-syl" aria-label="Filter by syllabus"><option value="all">Both syllabi</option><option value="current">Current-syllabus topics</option><option value="previous">Previous-syllabus only</option></select>
      <select id="pp-sort" aria-label="Order"><option value="ch">By chapter</option><option value="n">Most asked first</option></select>
    </div>
  </div>
  <div class="toolbar">
    <div class="pp-tools" style="flex:1"><input id="pp-filter" type="search" placeholder="Filter these questions (e.g. water jug, frames, Bayes)…"></div>
    <div style="display:flex;gap:8px"><button type="button" class="btn btn-ghost" id="pp-open">Show all answers</button><button type="button" class="btn btn-ghost" id="pp-close">Hide all</button></div>
  </div>
  <p class="pp-count" id="pp-count"></p>
  <div id="pp-sections">{"".join(sections)}</div>
  <div id="pp-flat" class="pp-list" hidden></div>
</main>
<footer class="wrap">CMP 342 · NCIT BE Software Engineering · Source scans in <code>old questions/</code> · <a href="index.html">Back to Course Hub</a></footer>
<script>
(function(){{
  const params = new URLSearchParams(location.search);
  let ch = params.get("ch") || "all";
  const paper = document.getElementById("pp-paper"), syl = document.getElementById("pp-syl"), sort = document.getElementById("pp-sort"), filter = document.getElementById("pp-filter");
  if (params.get("paper")) paper.value = params.get("paper");
  const cards = [...document.querySelectorAll(".pp-q")];
  const home = new Map(cards.map(c => [c, c.parentElement]));
  const flat = document.getElementById("pp-flat"), sections = document.getElementById("pp-sections");
  function apply() {{
    const q = filter.value.trim().toLowerCase();
    let shown = 0;
    for (const c of cards) {{
      const ok = (ch === "all" || c.dataset.ch === ch) && (paper.value === "all" || c.dataset.papers.split(" ").includes(paper.value)) &&
        (syl.value === "all" || (syl.value === "previous" ? c.dataset.syl === "previous" : c.dataset.syl === "current")) &&
        (!q || c.textContent.toLowerCase().includes(q));
      c.hidden = !ok; shown += ok;
    }}
    if (sort.value === "n") {{
      cards.slice().sort((a, b) => b.dataset.n - a.dataset.n).forEach(c => flat.append(c));
      flat.hidden = false; sections.hidden = true;
    }} else {{
      cards.forEach(c => home.get(c).append(c));
      document.querySelectorAll(".pp-list").forEach(l => {{ if (l !== flat) [...l.children].sort((a, b) => b.dataset.n - a.dataset.n).forEach(c => l.append(c)); }});
      flat.hidden = true; sections.hidden = false;
      document.querySelectorAll(".pp-ch").forEach(s => {{ s.hidden = ![...s.querySelectorAll(".pp-q")].some(c => !c.hidden); }});
    }}
    document.querySelectorAll("#pp-ch-filters .filter-btn").forEach(b => b.classList.toggle("active", b.dataset.ch === ch));
    document.getElementById("pp-count").textContent = shown + " of " + cards.length + " questions shown";
  }}
  document.querySelectorAll("#pp-ch-filters .filter-btn").forEach(b => b.addEventListener("click", () => {{ ch = b.dataset.ch; apply(); }}));
  [paper, syl, sort].forEach(el => el.addEventListener("change", apply));
  filter.addEventListener("input", apply);
  document.getElementById("pp-open").addEventListener("click", () => document.querySelectorAll(".pp-q:not([hidden]) details").forEach(d => d.open = true));
  document.getElementById("pp-close").addEventListener("click", () => document.querySelectorAll(".pp-q details").forEach(d => d.open = false));
  apply();
}})();
</script>
</body>
</html>"""


def build_search_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "", review_banner: bool = False) -> str:
    scope = "all chapters (0–7)" if review_banner else f"the published chapters (0–{max_ch})"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Search · CMP 342</title>
<style>{COMMON_CSS}
.hero{{padding:30px 0 8px}}
</style>
<script src="search_index.js" defer></script>
{search_assets(asset_prefix, review_banner)}
</head>
<body>
{nav_bar("search", asset_prefix=asset_prefix, review_banner=review_banner)}
<main class="wrap">
  <header class="hero">
    <div class="eyebrow">CMP 342 · Course search</div>
    <h1 style="font-size:clamp(1.7rem,3.4vw,2.5rem)">Search slides, readings, past papers, questions and labs</h1>
    <p class="lead">One index over {scope}. Ranked by relevance, with typo tolerance, abbreviations, phrases and filters.</p>
  </header>
  <div id="search-page"><noscript>Search needs JavaScript.</noscript></div>
</main>
<footer class="wrap">CMP 342 · NCIT BE Software Engineering · <a href="index.html">Back to Course Hub</a></footer>
</body>
</html>"""


EXAM_CHAPTERS = [
    {
        "ch": "Chapter 1 · Introduction to AI",
        "weight": "Conceptual (2–5 marks)",
        "focus": "Four approaches to AI, Turing Test, Foundations, AI Risks & Ethics",
        "must_know": [
            "<strong>4 Approaches (2×2 matrix):</strong> Thinking Humanly (cognitive modeling), Acting Humanly (Turing Test), Thinking Rationally (laws of thought), Acting Rationally (rational agent — standard modern AI view).",
            "<strong>Turing Test capabilities:</strong> NLP, Knowledge Representation, Automated Reasoning, Machine Learning (plus Computer Vision & Robotics for Total Turing Test).",
        ],
        "qa": [
            ("Why does modern AI prefer Rational Agents over 'Laws of Thought'?",
             "Pure logical laws struggle with uncertain environments and computational limits. A rational agent acts to maximize expected performance given available percepts and bounded computation."),
            ("How to structure a 5-mark 'AI in Society / Risks' answer?",
             "State (1) the concrete application & benefit, (2) two failure modes (bias, privacy, hallucination, or misuse), and (3) one engineering safeguard (human oversight, dataset audit, evaluation baseline)."),
        ],
        "trap": "Confusing 'acting humanly' (imitating human mistakes) with 'acting rationally' (doing the right thing to achieve the goal).",
    },
    {
        "ch": "Chapter 2 · Intelligent Agents",
        "weight": "Core Exam Topic (5–10 marks)",
        "focus": "PEAS formulation, 7 Environment Dimensions, 5 Agent Architectures",
        "must_know": [
            "<strong>PEAS template:</strong> Always give concrete, measurable items for <em>Performance measure</em>, <em>Environment</em>, <em>Actuators</em>, and <em>Sensors</em>.",
            "<strong>7 Environment properties:</strong> Fully vs Partially observable; Single vs Multi-agent; Deterministic vs Stochastic; Episodic vs Sequential; Static vs Dynamic; Discrete vs Continuous; Known vs Unknown.",
            "<strong>5 Architectures:</strong> Simple Reflex (condition–action rules), Model-Based Reflex (internal state), Goal-Based (search/planning), Utility-Based (trade-offs & uncertainty), Learning Agent (critic, learning element, performance element, problem generator).",
        ],
        "qa": [
            ("Exam template: 'Design PEAS and classify the environment for an autonomous campus delivery robot / medical diagnosis system.'",
             "Draw a 4-row PEAS table first, then a 7-row classification table giving <em>both</em> the label (e.g., Partially observable, Stochastic, Sequential, Dynamic, Continuous, Multi-agent) AND a one-line justification for each."),
            ("When do you need a Utility-Based agent instead of a Goal-Based agent?",
             "When multiple goals conflict (e.g., speed vs safety vs battery) or outcomes are uncertain, so binary goal success is not enough and expected utility must be maximized."),
        ],
        "trap": "Writing 'Dynamic' when the real reason is 'Partially observable', or omitting the justification on environment classification questions.",
    },
    {
        "ch": "Chapter 3 · Problem Solving & Search",
        "weight": "High Weight (8–10 marks + traces)",
        "focus": "Problem formulation, BFS/DFS/IDS/UCS, Greedy/A*, Admissibility, Hill Climbing/SA/GA, Minimax & Alpha–Beta",
        "must_know": [
            "<strong>5-part problem formulation:</strong> Initial state, Actions(s), Transition model Result(s,a), Goal test, Path cost c(s,a,s').",
            "<strong>Evaluation metrics (b = branching, d = shallowest goal, m = max depth):</strong> BFS complete & optimal (unit cost), O(b^d) time/space; DFS incomplete in infinite/cyclic spaces, O(b·m) space; IDS complete & optimal (unit cost), O(b^d) time, O(b·d) space; A* optimal (tree) if h(n) is admissible: <code>0 ≤ h(n) ≤ h*(n)</code>.",
            "<strong>Alpha–Beta Pruning:</strong> MAX updates <code>α = max(α, v)</code>, MIN updates <code>β = min(β, v)</code>; prune whenever <code>α ≥ β</code>.",
        ],
        "qa": [
            ("How to solve a search trace question without losing marks?",
             "Show a step table with columns: <code>Step | Node Expanded | Frontier (with g/h/f values) | Visited/Explored</code>. State tie-breaking order (e.g., alphabetical) explicitly at the top."),
            ("Explain why A* requires an admissible heuristic.",
             "If h(n) overestimates h*(n), A* can overestimate a true optimal path's f-value and expand a suboptimal goal first. With h(n) ≤ h*(n), f(n) never exceeds the optimal cost C* along the optimal path."),
        ],
        "trap": "Mixing up Greedy (uses f=h) with A* (uses f=g+h), or forgetting to stop expanding when a goal is <em>popped</em> from the frontier rather than when it is first generated (critical for UCS/A*!).",
    },
    {
        "ch": "Chapter 4 · Knowledge Representation & Reasoning",
        "weight": "High Weight (10+ marks + derivations)",
        "focus": "Syntax/Semantics, Entailment, Predicate Logic, Unification, Chaining, CNF & Resolution, Bayes' Rule, Bayesian Networks, Frames & Ontologies",
        "must_know": [
            "<strong>Open vs Closed World:</strong> Not proved ≠ False! Under Open World, missing proof means <strong>Unknown</strong>.",
            "<strong>Predicate Logic rule of thumb:</strong> Universal <code>∀x</code> pairs with implication <code>→</code>; Existential <code>∃x</code> pairs with conjunction <code>∧</code>.",
            "<strong>4-step CNF conversion:</strong> (1) Eliminate <code>↔</code>, (2) Eliminate <code>→</code> (<code>A→B ≡ ¬A∨B</code>), (3) Move <code>¬</code> inward (De Morgan + double negation), (4) Distribute <code>∨</code> over <code>∧</code>.",
            "<strong>Resolution Refutation:</strong> Negate the goal <code>¬α</code>, add to clauses, resolve complementary literals until deriving the empty clause <code>□</code> (contradiction).",
            "<strong>Bayes' Rule:</strong> <code>P(A|B) = P(B|A)P(A) / [P(B|A)P(A) + P(B|¬A)P(¬A)]</code> — always check the base rate!",
        ],
        "qa": [
            ("How to answer Bayes' theorem questions cleanly (e.g., 2% fault rate, 95% detection, 5% false alarm)?",
             "Write all three given numbers symbolically first (<code>P(F)=0.02, P(A|F)=0.95, P(A|¬F)=0.05</code>), compute numerator <code>0.95×0.02 = 0.019</code> and denominator <code>0.019 + 0.05×0.98 = 0.068</code>, then divide (<code>27.94%</code>). Optionally sanity-check with 1,000 builds!"),
            ("How to answer 'Compare Semantic Net, Frame, and Ontology'?",
             "Semantic Net = graph of concepts & links (easy to visualize, informal link meanings); Frame = object with slots, defaults & procedural attachments (supports exceptions); Ontology = formal classes, properties, disjoint/cardinality axioms (OWL enables automated reasoners to infer types and detect contradictions)."),
        ],
        "trap": "Translating 'Every student passed' as ∀x (Student(x) ∧ Passed(x)) (wrong: claims everything in the universe is a student!), or cancelling two opposite pairs in a single resolution step.",
    },
    {
        "ch": "Chapter 5 · Expert Systems",
        "weight": "Medium Weight (5–8 marks)",
        "focus": "Architecture, Knowledge Acquisition, Forward vs Backward Chaining, Explanation Facility",
        "must_know": [
            "<strong>Core components:</strong> Knowledge Base (domain facts & rules), Working Memory (case-specific facts), Inference Engine (forward/backward chaining), Explanation Facility (Why/How), Knowledge Acquisition module, User Interface.",
            "<strong>Forward vs Backward Chaining:</strong> Forward = data-driven (all conclusions from facts; monitoring/configuration); Backward = goal-driven (prove a hypothesis; medical/fault diagnosis).",
        ],
        "qa": [
            ("What distinguishes an Expert System from a standard procedural program?",
             "Separation of declarative domain knowledge (KB) from control flow (Inference Engine), ability to explain reasoning ('How?' via rule trace, 'Why?' via current subgoal), and graceful handling of incomplete inputs or certainty factors."),
        ],
        "trap": "Listing only Knowledge Base and Inference Engine while forgetting Working Memory and the Explanation Facility.",
    },
    {
        "ch": "Chapter 6 · Artificial Neural Networks",
        "weight": "High Weight (8–12 marks + math)",
        "focus": "Perceptron, Activation Functions, MLP & Backpropagation, Regularization, Evaluation Metrics",
        "must_know": [
            "<strong>Single Perceptron:</strong> <code>y = f(Σ w_i x_i + b)</code>. Cannot solve non-linearly separable problems like <strong>XOR</strong> without a hidden layer.",
            "<strong>Backpropagation:</strong> Forward pass computes activations & loss; backward pass applies the <strong>chain rule</strong> to compute <code>∂L/∂w</code> and updates <code>w ← w − η·∂L/∂w</code>.",
            "<strong>Metrics:</strong> Accuracy = (TP+TN)/Total (misleading on imbalanced data); Precision = TP/(TP+FP); Recall = TP/(TP+FN); F1 = 2PR/(P+R).",
        ],
        "qa": [
            ("Why do hidden layers need non-linear activations (ReLU, Sigmoid, Tanh)?",
             "A stack of linear layers collapses mathematically into a single linear transformation (<code>W₂(W₁x) = Wx</code>), so it can never learn non-linear boundaries such as XOR."),
            ("How to diagnose overfitting vs underfitting from train/validation curves?",
             "Underfitting: both train and validation loss stay high (increase capacity / train longer). Overfitting: train loss keeps dropping while validation loss rises (add L2 weight decay, dropout, data augmentation, or early stopping)."),
        ],
        "trap": "Reporting only Accuracy on a 98%-negative dataset (like fault/bug prediction) instead of Precision, Recall, and F1.",
    },
    {
        "ch": "Chapter 7 · Deep Learning",
        "weight": "Medium–High Weight (8–10 marks)",
        "focus": "CNN layers & dimensions, RNN & LSTM gates, Training & Transfer Learning",
        "must_know": [
            "<strong>CNN output size formula:</strong> <code>⌊(W − K + 2P) / S⌋ + 1</code> (width W, kernel K, padding P, stride S). Weight sharing + local receptive fields give translation equivariance and far fewer parameters than dense layers.",
            "<strong>RNN vs LSTM:</strong> Vanilla RNNs suffer from vanishing/exploding gradients over long sequences. LSTM adds a cell state <code>c_t</code> regulated by <strong>forget, input, and output gates</strong> to preserve long-range context.",
        ],
        "qa": [
            ("How to solve a CNN feature-map dimension exam question?",
             "Write the input shape <code>H × W × C_in</code>, apply <code>⌊(W − K + 2P)/S⌋ + 1</code> for each Conv/Pool layer step by step, and show parameter count <code>(K_h × K_w × C_in + 1) × C_out</code> for Conv layers."),
            ("Why use Transfer Learning / LoRA instead of training from scratch?",
             "Pretrained backbones already capture general visual or linguistic features. Fine-tuning (or updating low-rank adapters A·B in LoRA while freezing W) achieves strong task accuracy with dramatically less labeled data and GPU memory."),
        ],
        "trap": "Forgetting the bias term (+1 per filter) when computing CNN parameter counts, or forgetting that Pooling changes spatial dimensions (H, W) while keeping channel count C unchanged.",
    },
]


def build_exam_guide_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "", review_banner: bool = False) -> str:
    cards = []
    for item in published_exam_chapters(max_ch):
        must = "".join(f"<li>{m}</li>" for m in item["must_know"])
        chn = _ch_num(item["ch"])
        qas = "".join(
            f'<div class="callout"><strong>Q: {escape(q)}</strong><p style="margin:6px 0 0">{escape(a)}</p>'
            f'{slide_links.links_html(slide_links.match(f"eg:{chn}:{k}", chn, q), asset_prefix)}</div>'
            for k, (q, a) in enumerate(item["qa"])
        )
        cards.append(
            f"""<article class="card exam-card" id="exam-ch{_ch_num(item['ch'])}" data-search="{escape((item['ch'] + ' ' + item['focus']).lower())}">
  <div class="card-top"><span>{escape(item['ch'])}</span><span class="badge">{escape(item['weight'])}</span></div>
  <h3>{escape(item['focus'])}</h3>
  <ul>{must}</ul>
  {qas}
  <div class="callout warn"><strong>Common exam trap:</strong> {escape(item['trap'])}</div>
</article>"""
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 · Exam &amp; Question-Answering Guide · NCIT</title>
<style>{COMMON_CSS}
.exam-card ul{{margin:6px 0;padding-left:1.3em}}
.exam-card li{{margin:4px 0}}
.search-input{{padding:8px 12px;border:1px solid #bfd0db;border-radius:9px;font-size:.95rem;min-width:260px;flex:1}}
</style>
{search_assets(asset_prefix, review_banner)}
</head>
<body>
{nav_bar("exam", asset_prefix=asset_prefix, review_banner=review_banner)}
<main class="wrap">
  <header class="hero">
    <div class="eyebrow">Pokhara University · CMP 342 Exam Preparation</div>
    <h1>Exam &amp; Question-Answering Guide</h1>
    <p class="lead">How to structure high-scoring answers for 2-mark definitions, 5-mark algorithm traces &amp; derivations, and 10-mark system-design questions across Chapters 1–{max_ch}.</p>
  </header>

  <section class="grid-3">
    <article class="card">
      <div class="card-top"><span>Short Questions</span><span class="badge">2 Marks</span></div>
      <h3>Define + Contrast + Example</h3>
      <p>Give the exact formal definition in 1–2 sentences, contrast it with its closest neighbor (e.g., sound vs complete, syntax vs semantics), and add one concrete example.</p>
    </article>
    <article class="card">
      <div class="card-top"><span>Algorithms &amp; Math</span><span class="badge">5–8 Marks</span></div>
      <h3>Show Every Intermediate State</h3>
      <p>Write the algorithm steps or formula first, draw a neat trace table (Frontier/Open/Closed, CNF steps, Resolution tree, or Bayes numerator/denominator), and box the final answer.</p>
    </article>
    <article class="card">
      <div class="card-top"><span>Design Questions</span><span class="badge">8–10 Marks</span></div>
      <h3>Formulate Before Solving</h3>
      <p>Start with explicit assumptions (PEAS, 5-part search problem, KB facts/rules, or DAG structure), justify every design choice, and end with one honest limitation.</p>
    </article>
  </section>

  <div class="sec-head">
    <h2>Chapter-by-Chapter Question-Answering Playbook</h2>
    <p>Filter by keyword (e.g., <code>Bayes</code>, <code>A*</code>, <code>CNF</code>, <code>LSTM</code>, <code>PEAS</code>)</p>
  </div>
  <div class="toolbar">
    <input id="exam-search" class="search-input" type="search" placeholder="Search topics, formulas, or exam tips...">
    <a class="btn btn-ghost" href="index.html#slides">Jump to Interactive Slides ↗</a>
  </div>

  <div style="display:grid;gap:18px">{"".join(cards)}</div>
</main>
<footer class="wrap">CMP 342 · NCIT BE Software Engineering · <a href="index.html">Back to Course Hub</a></footer>
<script>
document.getElementById("exam-search").addEventListener("input", function() {{
  const q = this.value.trim().toLowerCase();
  document.querySelectorAll(".exam-card").forEach(card => {{
    const text = (card.dataset.search + " " + card.textContent).toLowerCase();
    card.style.display = !q || text.includes(q) ? "" : "none";
  }});
}});
</script>
</body>
</html>"""


def build_assessments_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "", review_banner: bool = False) -> str:
    docs = published_assessment_docs(max_ch)
    sections = []
    for idx, (title, rel_path, badge) in enumerate(docs):
        md_text = (COURSE_DIR / rel_path).read_text(encoding="utf-8")
        doc_id = "asm-" + slug(title)
        body_html = md_to_html(md_text, id_prefix=doc_id)
        extra_btns = ""
        if "NepaliGPT" in rel_path:
            nb = "Assessments/Final_Assignment_NepaliGPT/NepaliGPT_Starter.ipynb"
            extra_btns = (
                f'<a class="btn btn-colab colab-link" data-nb="{nb}" href="https://colab.research.google.com/github/{DEFAULT_GH_REPO}/blob/{DEFAULT_GH_BRANCH}/{nb}" target="_blank" rel="noopener">Open Starter in Colab ↗</a>'
                f'<a class="btn btn-primary" href="{asset_prefix}{nb}" download>Starter .ipynb</a>'
                f'<a class="btn btn-ghost" href="{asset_prefix}Assessments/Final_Assignment_NepaliGPT/nepaligpt_tools.py" download>nepaligpt_tools.py</a>'
                f'<a class="btn btn-ghost" href="{asset_prefix}Assessments/Final_Assignment_NepaliGPT/requirements.txt" download>requirements.txt</a>'
            )
        sections.append(
            f"""<article class="card" id="{doc_id}">
  <div class="card-top"><span>Assessment Document</span><span class="badge">{escape(badge)}</span></div>
  <h3>{escape(title)}</h3>
  <div class="actions">
    {submit_button(*ASSESSMENT_SUBMISSIONS[title], "Submit your work ↗") if title in ASSESSMENT_SUBMISSIONS else ""}
    <a class="btn btn-ghost" href="{asset_prefix}{escape(rel_path)}" download>Download Markdown (.md)</a>
    {extra_btns}
  </div>
  <details {"open" if idx < 2 else ""} style="margin-top:8px">
    <summary style="cursor:pointer;font-weight:700;color:var(--teal-dark)">Read full guide</summary>
    <div class="md-body" style="margin-top:10px;border-top:1px solid var(--line);padding-top:10px">{body_html}</div>
  </details>
</article>"""
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 · Assessments &amp; Project Guides · NCIT</title>
<style>{COMMON_CSS}
.md-body h1,.md-body h2{{font-size:1.25rem;margin:16px 0 6px}}
.md-body h3,.md-body h4{{font-size:1.05rem;margin:12px 0 4px}}
.md-table{{width:100%;border-collapse:collapse;font-size:.92rem;margin:10px 0}}
.md-table th,.md-table td{{border:1px solid var(--line);padding:7px 10px;text-align:left;vertical-align:top}}
.md-table th{{background:#eef4f7}}
.table-wrap{{overflow-x:auto}}
.md-code{{background:#f0f4f8;border:1px solid var(--line);border-radius:9px;padding:10px 14px;overflow-x:auto;font-size:.86rem}}
</style>
{search_assets(asset_prefix, review_banner)}
</head>
<body>
{nav_bar("assessments", asset_prefix=asset_prefix, review_banner=review_banner)}
<main class="wrap">
  <header class="hero">
    <div class="eyebrow">Pokhara University · CMP 342 Evaluation</div>
    <h1>Assessments, Assignments &amp; Rubrics</h1>
    <p class="lead">Course guides, take-home tasks, grading rubrics, and report templates for the currently published chapters.</p>
  </header>
  <div style="display:grid;gap:18px">{"".join(sections)}</div>
</main>
<footer class="wrap">CMP 342 · NCIT BE Software Engineering · <a href="index.html">Back to Course Hub</a></footer>
<script>
(function(){{
  const seg = location.pathname.split("/").filter(Boolean)[0];
  const repo = localStorage.getItem("cmp342_gh_repo") || (location.hostname.endsWith(".github.io") ? location.hostname.split(".")[0] + "/" + (seg && !seg.includes(".") ? seg : location.hostname) : "{DEFAULT_GH_REPO}");
  const branch = localStorage.getItem("cmp342_gh_branch") || "{DEFAULT_GH_BRANCH}";
  document.querySelectorAll(".colab-link").forEach(a => {{
    a.href = "https://colab.research.google.com/github/" + repo + "/blob/" + branch + "/" + a.dataset.nb;
  }});
}})();
</script>
</body>
</html>"""


MINIMAX_PAST_TREE_SVG = """<svg viewBox="0 0 880 280" style="width:100%;max-width:860px;height:auto;display:block;margin:10px auto;background:#fff;border:1px solid #d8e3e8;border-radius:12px" role="img" aria-label="Pokhara University past-paper 14-leaf Minimax and Alpha-Beta tree">
  <g stroke="#687b8f" stroke-width="2" fill="none">
    <line x1="440" y1="36" x2="170" y2="98"/><line x1="440" y1="36" x2="450" y2="98"/><line x1="440" y1="36" x2="730" y2="98"/>
    <line x1="170" y1="98" x2="105" y2="170"/><line x1="170" y1="98" x2="235" y2="170"/>
    <line x1="450" y1="98" x2="355" y2="170"/><line x1="450" y1="98" x2="450" y2="170"/><line x1="450" y1="98" x2="545" y2="170"/>
    <line x1="730" y1="98" x2="665" y2="170"/><line x1="730" y1="98" x2="795" y2="170"/>
    <line x1="105" y1="170" x2="78" y2="238"/><line x1="105" y1="170" x2="132" y2="238"/>
    <line x1="235" y1="170" x2="208" y2="238"/><line x1="235" y1="170" x2="262" y2="238"/>
    <line x1="355" y1="170" x2="328" y2="238"/><line x1="355" y1="170" x2="382" y2="238"/>
    <line x1="450" y1="170" x2="423" y2="238"/><line x1="450" y1="170" x2="477" y2="238"/>
    <line x1="545" y1="170" x2="518" y2="238"/><line x1="545" y1="170" x2="572" y2="238"/>
    <line x1="665" y1="170" x2="638" y2="238"/><line x1="665" y1="170" x2="692" y2="238"/>
    <line x1="795" y1="170" x2="768" y2="238"/><line x1="795" y1="170" x2="822" y2="238"/>
  </g>
  <g font-family="system-ui,sans-serif" font-weight="800" font-size="13" fill="#17263a">
    <text x="16" y="40">MAX</text><text x="16" y="103">MIN</text><text x="16" y="175">MAX</text><text x="16" y="243">Leaves</text>
  </g>
  <g fill="#196861"><circle cx="440" cy="36" r="8"/><circle cx="105" cy="170" r="7"/><circle cx="235" cy="170" r="7"/><circle cx="355" cy="170" r="7"/><circle cx="450" cy="170" r="7"/><circle cx="545" cy="170" r="7"/><circle cx="665" cy="170" r="7"/><circle cx="795" cy="170" r="7"/></g>
  <g fill="#b86b09"><circle cx="170" cy="98" r="8"/><circle cx="450" cy="98" r="8"/><circle cx="730" cy="98" r="8"/></g>
  <g font-family="ui-monospace,monospace" font-weight="800" font-size="15" text-anchor="middle" fill="#17263a">
    <text x="78" y="260">5</text><text x="132" y="260">2</text>
    <text x="208" y="260">7</text><text x="262" y="260">2</text>
    <text x="328" y="260">2</text><text x="382" y="260">1</text>
    <text x="423" y="260">8</text><text x="477" y="260">2</text>
    <text x="518" y="260">6</text><text x="572" y="260">3</text>
    <text x="638" y="260">5</text><text x="692" y="260">1</text>
    <text x="768" y="260">4</text><text x="822" y="260">3</text>
  </g>
</svg>"""


def build_question_bank_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "", review_banner: bool = False) -> str:
    groups = published_questions(max_ch)
    total_short = sum(len(g["short"]) for g in groups)
    total_long = sum(len(g["long"]) for g in groups)
    ch_buttons = '<button type="button" class="filter-btn active" data-ch="all">All Chapters</button>' + "".join(
        f'<button type="button" class="filter-btn" data-ch="{g["chapter"]}">Chapter {g["chapter"]} ({len(g["short"])+len(g["long"])})</button>'
        for g in groups
    )
    sections_html = []
    for g in groups:
        short_items = "".join(
            f"""<article class="q-item q-short" id="qb-{g['chapter']}-s{i}" data-ch="{g['chapter']}" data-kind="short">
  <div class="q-head"><span class="q-num">Ch {g['chapter']} · S{i}</span><span class="badge">{escape(marks)}</span></div>
  <p class="q-text">{escape(q)}</p>
  <details class="q-ans"><summary>Show model answer</summary><div class="md-body">{md_to_html(qb_solutions.solution(g["chapter"], "short", i - 1) or ans)}</div>{slide_links.links_html(slide_links.match(f"qb:{g['chapter']}:s{i - 1}", g["chapter"], q), asset_prefix)}</details>
</article>"""
            for i, (q, marks, ans) in enumerate(g["short"], 1)
        )
        long_items = "".join(
            f"""<article class="q-item q-long" id="qb-{g['chapter']}-l{i}" data-ch="{g['chapter']}" data-kind="long">
  <div class="q-head"><span class="q-num">Ch {g['chapter']} · L{i}</span><span class="badge badge-long">{escape(marks)}</span></div>
  <p class="q-text">{escape(q)}</p>
  <details class="q-ans"><summary>Show full solution</summary><div class="md-body">{md_to_html(qb_solutions.solution(g["chapter"], "long", i - 1) or ans)}</div>{slide_links.links_html(slide_links.match(f"qb:{g['chapter']}:l{i - 1}", g["chapter"], q), asset_prefix)}</details>
</article>"""
            for i, (q, marks, ans) in enumerate(g["long"], 1)
        )
        sections_html.append(
            f"""<section class="ch-bank" data-ch="{g['chapter']}">
  <div class="sec-head">
    <h2>{escape(g['title'])}</h2>
    <p>{len(g['short'])} Short + {len(g['long'])} Long = <strong>{len(g['short'])+len(g['long'])} questions</strong></p>
  </div>
  <div class="q-group" data-kind="short">
    <h3 class="q-subheading">Short Questions (2–5 marks)</h3>
    <div class="q-list">{short_items}</div>
  </div>
  <div class="q-group" data-kind="long">
    <h3 class="q-subheading long">Long Questions (7–10 marks)</h3>
    <div class="q-list">{long_items}</div>
  </div>
</section>"""
        )

    ocr_card = ""
    if review_banner:
        ocr_card = f"""<section class="card" style="margin:24px 0">
  <div class="card-top"><span>OCR Past-Paper Archive</span><span class="badge">19 Scanned Pages</span></div>
  <h3>Extracted Pokhara University Old Questions (2023–2026)</h3>
  <p>All 19 scanned exam pages from <code>old questions/</code> have been OCR-transcribed with tables, formulas, and Mermaid/ASCII diagrams into Markdown.</p>
  <div class="actions">
    <a class="btn btn-primary" href="{asset_prefix}old%20questions/EXTRACTED_OLD_QUESTIONS.md" download>Download EXTRACTED_OLD_QUESTIONS.md</a>
  </div>
  <details style="margin-top:8px"><summary style="cursor:pointer;font-weight:700;color:var(--teal-dark)">Preview reconstructed 14-leaf Minimax / Alpha–Beta Tree (Spring 2023 &amp; 2026)</summary>{MINIMAX_PAST_TREE_SVG}</details>
</section>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 · Question Bank (Ch 1–{max_ch}) · NCIT</title>
<style>{COMMON_CSS}
.q-subheading{{margin:16px 0 10px;padding:7px 12px;background:#e8f3f1;border-left:4px solid var(--teal);border-radius:8px;font-size:1.05rem;color:var(--teal-dark)}}
.q-subheading.long{{background:#fff6e5;border-left-color:var(--amber);color:#7c4700}}
.q-list{{display:grid;gap:10px}}
.q-item{{background:#fff;border:1px solid var(--line);border-radius:12px;padding:14px 16px}}
.q-head{{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:6px}}
.q-num{{font-size:.78rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:#576a7d}}
.badge-long{{background:#fff0d4;color:#8a4f00}}
.q-text{{margin:0;font-weight:600;color:var(--ink)}}
.q-ans{{margin-top:8px;border-top:1px dashed var(--line);padding-top:6px}}
.q-ans summary{{cursor:pointer;font-size:.88rem;font-weight:700;color:var(--teal)}}
.q-ans p{{margin:6px 0 0;color:#33475b;font-size:.94rem}}
.search-input{{padding:8px 12px;border:1px solid #bfd0db;border-radius:9px;font-size:.95rem;min-width:220px;flex:1}}
</style>
{search_assets(asset_prefix, review_banner)}
</head>
<body>
{nav_bar("qbank", asset_prefix=asset_prefix, review_banner=review_banner)}
<main class="wrap">
  <header class="hero">
    <div class="eyebrow">Pokhara University · CMP 342 Practice Bank</div>
    <h1>Question Bank — Short &amp; Long Questions</h1>
    <p class="lead"><strong>{total_short + total_long} exam-style practice questions</strong> modeled on Pokhara University past papers (2023–2026) across Chapters 1–{max_ch}: <strong>{total_short} Short Questions</strong> and <strong>{total_long} Long Questions</strong>, separated cleanly for focused revision.</p>
  </header>

  {ocr_card}

  <div class="toolbar">
    <div class="filter-pills" id="ch-filters">{ch_buttons}</div>
    <div class="filter-pills" id="kind-filters">
      <button type="button" class="filter-btn active" data-kind="all">Short + Long</button>
      <button type="button" class="filter-btn" data-kind="short">Short Only ({total_short})</button>
      <button type="button" class="filter-btn" data-kind="long">Long Only ({total_long})</button>
    </div>
  </div>
  <div class="toolbar">
    <input id="q-search" class="search-input" type="search" placeholder="Search questions (e.g., water jug, Bayes, alpha-beta, CNN, PEAS)...">
    <div style="display:flex;gap:8px">
      <button type="button" class="btn btn-ghost" id="expand-all">Show All Answers</button>
      <button type="button" class="btn btn-ghost" id="collapse-all">Hide All</button>
    </div>
  </div>

  {"".join(sections_html)}
</main>
<footer class="wrap">CMP 342 · NCIT BE Software Engineering · <a href="index.html">Back to Course Hub</a></footer>
<script>
(function(){{
  let curCh = "all", curKind = "all";
  const searchEl = document.getElementById("q-search");
  function apply() {{
    const q = searchEl.value.trim().toLowerCase();
    document.querySelectorAll(".ch-bank").forEach(sec => {{
      const chMatch = curCh === "all" || sec.dataset.ch === curCh;
      let anyVisible = false;
      sec.querySelectorAll(".q-group").forEach(grp => {{
        const kMatch = curKind === "all" || grp.dataset.kind === curKind;
        let grpAny = false;
        grp.querySelectorAll(".q-item").forEach(item => {{
          const show = chMatch && kMatch && (!q || item.textContent.toLowerCase().includes(q));
          item.style.display = show ? "" : "none";
          if (show) {{ grpAny = true; anyVisible = true; }}
        }});
        grp.style.display = grpAny ? "" : "none";
      }});
      sec.style.display = anyVisible ? "" : "none";
    }});
  }}
  document.querySelectorAll("#ch-filters .filter-btn").forEach(b => b.addEventListener("click", () => {{
    document.querySelectorAll("#ch-filters .filter-btn").forEach(x => x.classList.remove("active"));
    b.classList.add("active"); curCh = b.dataset.ch; apply();
  }}));
  document.querySelectorAll("#kind-filters .filter-btn").forEach(b => b.addEventListener("click", () => {{
    document.querySelectorAll("#kind-filters .filter-btn").forEach(x => x.classList.remove("active"));
    b.classList.add("active"); curKind = b.dataset.kind; apply();
  }}));
  searchEl.addEventListener("input", apply);
  document.getElementById("expand-all").addEventListener("click", () => document.querySelectorAll("details.q-ans").forEach(d => d.open = true));
  document.getElementById("collapse-all").addEventListener("click", () => document.querySelectorAll("details.q-ans").forEach(d => d.open = false));
  const startCh = new URLSearchParams(location.search).get("ch");
  const startBtn = startCh && document.querySelector('#ch-filters .filter-btn[data-ch="' + startCh + '"]');
  if (startBtn) startBtn.click();
}})();
</script>
</body>
</html>"""


def build_lecture_launcher_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "") -> str:
    cards = []
    for num, title, href, pptx, count, desc in published_slides(max_ch):
        cards.append(
            f"""<article class="chapter-card">
  <div class="card-top"><span>CHAPTER {escape(num.upper())}</span><span>{count} slides</span></div>
  <h2>{escape(title)}</h2><p>{escape(desc)}</p>
  <div class="card-links"><a class="launch" href="{asset_prefix}{escape(href)}">Explore chapter <span>↗</span></a><a class="download" href="{asset_prefix}{escape(pptx)}">PowerPoint deck</a></div>
</article>"""
        )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 • Interactive chapters (0–{max_ch})</title><style>
:root{{--ink:#17263a;--muted:#5e6f80;--teal:#206962;--line:#dce5e8;--paper:#f4f7f7}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}}
header,main,footer{{width:min(1120px,calc(100% - 36px));margin:auto}}header{{padding:56px 0 28px}}.eyebrow{{color:var(--teal);font-weight:800;letter-spacing:.14em;font-size:.76rem;text-transform:uppercase}}h1{{font-size:clamp(2rem,5vw,3.8rem);line-height:1.03;letter-spacing:-.04em;margin:12px 0 18px;max-width:850px}}header p{{max-width:760px;color:var(--muted);font-size:1.12rem}}.feature-row{{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}}.feature{{border:1px solid #c9dedb;background:#ffffffa8;padding:8px 12px;border-radius:999px;color:#285d59;font-size:.88rem}}
.chapter-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;padding:18px 0 40px}}.chapter-card{{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px;box-shadow:0 12px 32px #223a4c0c;display:flex;flex-direction:column;min-height:230px}}.chapter-card:hover{{border-color:#9fc8c2;transform:translateY(-2px);transition:transform .18s,border-color .18s}}.card-top{{display:flex;justify-content:space-between;color:#738395;text-transform:uppercase;letter-spacing:.1em;font-size:.72rem;font-weight:750}}.chapter-card h2{{font-size:1.35rem;line-height:1.2;margin:20px 0 7px}}.chapter-card p{{color:var(--muted);margin:0 0 20px;flex:1}}.card-links{{display:flex;justify-content:space-between;align-items:center;gap:12px}}.launch{{text-decoration:none;background:var(--teal);color:white;padding:10px 14px;border-radius:9px;font-weight:700}}.launch:hover{{background:#154f49}}.download{{color:#577081;font-size:.9rem}}footer{{border-top:1px solid var(--line);padding:18px 0 36px;color:var(--muted);font-size:.9rem}}
@media(max-width:700px){{.chapter-grid{{grid-template-columns:1fr}}header{{padding-top:36px}}.chapter-card{{min-height:0}}}}
</style></head><body><header><div class="eyebrow">NCIT · BE Software Engineering · CMP 342</div><h1>Artificial Intelligence, one interactive chapter at a time.</h1><p>Choose a chapter (0–{max_ch}) to explore its lecture slides in a focused presentation view, or return to the <a href="index.html">main course hub</a> for labs, question bank, exam guides, and assessments.</p><div class="feature-row"><span class="feature">Standalone chapter pages</span><span class="feature">Keyboard slide controls</span><span class="feature">Depth reading per slide</span><span class="feature">Interactive demos</span></div></header>
<main><section class="chapter-grid" aria-label="Course chapters">{"".join(cards)}</section></main>
<footer>Open a chapter, then use ← / → to move between slides. Press F for focus mode. Demos run locally in your browser and need no external services.</footer></body></html>"""


def build_submit_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "", review_banner: bool = False) -> str:
    """One page listing everything students can hand in for the released chapters."""
    groups: dict[str, list[str]] = {}
    for lab in published_labs(max_ch):
        chapter = lab["chapter"].replace(" (Ext)", "")
        groups.setdefault(chapter, []).append(
            f'<li><span><a href="index.html#{lab_anchor(lab)}">{escape(lab["title"])}</a></span>'
            f'{submit_button("Lab", lab_submit_item(lab), "Submit ↗")}</li>'
        )
    lab_html = "".join(
        f'<section class="card"><div class="card-top"><span>{escape(ch)}</span>'
        f'<span class="badge">{len(items)} lab{"s" if len(items) != 1 else ""}</span></div>'
        f'<ul class="submit-list">{"".join(items)}</ul></section>'
        for ch, items in groups.items()
    )
    asm_items = "".join(
        f'<li><span><a href="assessments.html#asm-{slug(title)}">{escape(title)}</a> '
        f'<em>{escape(kind)}</em></span>{submit_button(kind, item, "Submit ↗")}</li>'
        for title, _path, _badge in published_assessment_docs(max_ch)
        if title in ASSESSMENT_SUBMISSIONS
        for kind, item in [ASSESSMENT_SUBMISSIONS[title]]
    )
    other = submit_button("Other", "", "Open a blank submission form ↗")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 · Submit your work · NCIT</title>
<style>{COMMON_CSS}
.steps{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:18px 0 26px;padding:0;list-style:none;counter-reset:step}}
.steps li{{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px 16px;counter-increment:step;font-size:.93rem;color:var(--muted)}}
.steps li::before{{content:counter(step);display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--teal);color:#fff;font-weight:800;margin-bottom:6px}}
.steps b{{display:block;color:var(--ink)}}
.submit-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;align-items:start}}
.submit-list{{list-style:none;margin:0;padding:0}}
.submit-list li{{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:9px 0;border-top:1px solid var(--line)}}
.submit-list li:first-child{{border-top:0}}
.submit-list a:not(.btn){{color:var(--ink);font-weight:650;text-decoration:none}}
.submit-list a:not(.btn):hover{{color:var(--teal-dark);text-decoration:underline}}
.submit-list em{{display:block;font-style:normal;color:var(--muted);font-size:.84rem}}
.submit-list .btn{{flex:none}}
h2.section{{font-size:1.3rem;margin:30px 0 12px}}
@media(max-width:860px){{.steps,.submit-grid{{grid-template-columns:1fr}}}}
</style>
{search_assets(asset_prefix, review_banner)}
</head>
<body>
{nav_bar("submit", asset_prefix=asset_prefix, review_banner=review_banner)}
<main class="wrap">
  <header class="hero">
    <div class="eyebrow">CMP 342 · Hand in your work</div>
    <h1>Submit labs and assessments</h1>
    <p class="lead">Each Submit button opens the course submission form with the item already filled in. Your files go straight to the lecturer, and you get an email receipt.</p>
  </header>
  <ol class="steps">
    <li><b>Sign in with your NCIT account</b>Use your <code>@ncit.edu.np</code> Google account. Personal Gmail accounts cannot submit.</li>
    <li><b>Check the item</b>Make sure the form shows the right lab or task, then add your name and roll number.</li>
    <li><b>Upload your files</b>Notebook (<code>.ipynb</code>), code, PDF report or a <code>.zip</code>: up to 5 files, 100 MB each.</li>
    <li><b>Keep your receipt</b>A confirmation arrives in your NCIT inbox. No email within a few minutes? Submit again or tell the lecturer.</li>
  </ol>
  <div class="callout warn"><strong>Deadlines:</strong> the submission time is recorded automatically (Nepal time). Late work is marked by that timestamp, so submit before the deadline your lecturer announced.</div>
  {'<h2 class="section">Assessments</h2><section class="card"><ul class="submit-list">' + asm_items + '</ul></section>' if asm_items else ''}
  <h2 class="section">Labs and tutorials</h2>
  <div class="submit-grid">{lab_html}</div>
  <p style="margin-top:22px;color:var(--muted)">Submitting something not listed here? {other}</p>
</main>
<footer class="wrap">CMP 342 · NCIT BE Software Engineering · <a href="index.html">Back to Course Hub</a></footer>
</body>
</html>"""


def write_site(out_dir: Path, max_ch: int, asset_prefix: str = "", review_banner: bool = False) -> None:
    verify_assets(max_ch)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(build_index_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "question_bank.html").write_text(build_question_bank_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "exam_guide.html").write_text(build_exam_guide_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "assessments.html").write_text(build_assessments_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "lecture_slides.html").write_text(build_lecture_launcher_html(max_ch, asset_prefix), encoding="utf-8")
    (out_dir / "past_papers.html").write_text(build_past_papers_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "search.html").write_text(build_search_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    submit_page = out_dir / "submit.html"
    if SUBMISSION_FORM_PREFILL:
        submit_page.write_text(build_submit_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    elif submit_page.exists():
        submit_page.unlink()
    docs = build_search_index.collect(
        max_ch, asset_prefix, published_slides(max_ch), published_questions(max_ch),
        published_exam_chapters(max_ch), published_labs(max_ch), published_assessment_docs(max_ch),
    )
    build_search_index.write_index(out_dir, docs, "review" if review_banner else "public", max_ch)


def main() -> None:
    import lab_setup_cells  # every lab notebook downloads its own course files
    lab_setup_cells.main()
    # 1. Public GitHub Pages site at repo root (Chapters 0 to MAX_PUBLISHED_CHAPTER, set in .env)
    write_site(COURSE_DIR, MAX_PUBLISHED_CHAPTER, asset_prefix="", review_banner=False)
    (COURSE_DIR / ".nojekyll").write_text("", encoding="utf-8")
    # 2. Local all-chapters review site under review/ (every chapter, gitignored)
    write_site(COURSE_DIR / "review", max_ch=LAST_CHAPTER, asset_prefix="../", review_banner=True)
    print(
        f"Generated public site (Ch 0–{MAX_PUBLISHED_CHAPTER}) at root "
        f"and full review site (Ch 0–{LAST_CHAPTER}) at review/"
    )


if __name__ == "__main__":
    main()
