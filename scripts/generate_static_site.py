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

from question_bank_data import QUESTION_BANK

COURSE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_GH_REPO = "ashokgaire/Slides"
DEFAULT_GH_BRANCH = "main"
MAX_PUBLISHED_CHAPTER = 3  # Published GitHub Pages scope; review/ always builds ALL chapters (0–7)


def _ch_num(label: str) -> int:
    m = re.search(r"\d+", label)
    return int(m.group(0)) if m else 0


def published_slides(max_ch: int = MAX_PUBLISHED_CHAPTER):
    return [c for c in CHAPTER_SLIDES if _ch_num(c[0]) <= max_ch]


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
     "lectures/06_Artificial_Neural_Networks/CMP342_Chapter6_Artificial_Neural_Networks.pptx", 16,
     "Perceptrons, activation functions, backpropagation, regularization, and evaluation metrics."),
    ("7", "Deep Learning", "interactive_slides/chapter_07_deep_learning.html",
     "lectures/07_Deep_Learning/CMP342_Chapter7_Deep_Learning.pptx", 16,
     "CNNs for images, RNNs & LSTMs for sequences, training practices, and modern architectures."),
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
"""


def nav_bar(active: str, asset_prefix: str = "", review_banner: bool = False) -> str:
    links = [
        ("index.html", "Course Hub", "home"),
        ("index.html#slides", "Lecture Slides", "slides"),
        ("index.html#labs", "Labs & Colab", "labs"),
        ("question_bank.html", "Question Bank", "qbank"),
        ("exam_guide.html", "Exam & QA Guide", "exam"),
        ("assessments.html", "Assessments", "assessments"),
        (f"{asset_prefix}syllabus/AINN.pdf", "Syllabus PDF", "syllabus"),
    ]
    items = "".join(
        f'<a href="{href}" class="{"active" if key == active else ""}">{label}</a>'
        for href, label, key in links
    )
    banner = (
        '<div style="background:#17263a;color:#f5f9fc;font-size:.84rem;padding:6px 16px;text-align:center">'
        '<strong>LOCAL REVIEW PREVIEW (All Chapters 0–7)</strong> — Not yet published to GitHub Pages. '
        f'<a href="{asset_prefix}index.html" style="color:#ffd275;font-weight:700">Switch to Public Site (Ch 0–{MAX_PUBLISHED_CHAPTER}) →</a>'
        '</div>'
        if review_banner else ""
    )
    return (
        banner
        + '<nav class="nav-top"><div class="nav-inner">'
        '<a class="brand" href="index.html"><span>CMP 342</span> Artificial Intelligence &amp; Neural Network</a>'
        f'<div class="nav-links">{items}</div>'
        "</div></nav>"
    )


def md_to_html(text: str) -> str:
    """Minimal, faithful Markdown-to-HTML converter for course assessment markdown files."""
    lines = text.splitlines()
    out: list[str] = []
    i = 0

    def inline(s: str) -> str:
        s = escape(s, quote=False)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<!\w)_(.+?)_(?!\w)", r"<em>\1</em>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        return s

    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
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
            out.append(f"<h{lvl}>{inline(line[lvl:].strip())}</h{lvl}>")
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
                items.append(f"<li>{inline(re.sub(r'^\d+\.\s+', '', lines[i].lstrip()))}</li>")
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


def build_index_html(max_ch: int = MAX_PUBLISHED_CHAPTER, asset_prefix: str = "", review_banner: bool = False) -> str:
    slides = published_slides(max_ch)
    labs = published_labs(max_ch)
    qgroups = published_questions(max_ch)
    q_short = sum(len(g["short"]) for g in qgroups)
    q_long = sum(len(g["long"]) for g in qgroups)
    total_slides = sum(c[4] for c in slides)
    ch_range = f"0–{max_ch}"
    exam_range = f"1–{max_ch}"

    slide_cards = []
    for num, title, href, pptx, count, desc in slides:
        badge = "Interactive + Story" if num in ("2", "3", "4") else "Web Deck"
        slide_cards.append(
            f"""<article class="card">
  <div class="card-top"><span>Chapter {escape(num)} · {count} slides</span><span class="badge">{badge}</span></div>
  <h3>{escape(title)}</h3>
  <p>{escape(desc)}</p>
  <div class="actions">
    <a class="btn btn-primary" href="{asset_prefix}{escape(href)}">Open Web Slides ↗</a>
    <a class="btn btn-ghost" href="{asset_prefix}{escape(href)}?lecturer">Lecturer View</a>
    <a class="btn btn-ghost" href="{asset_prefix}{escape(pptx)}" download>PPTX</a>
  </div>
</article>"""
        )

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
            f"""<article class="card lab-card" data-chapter="{escape(lab['chapter'])}">
  <div class="card-top"><span>{escape(lab['chapter'])}</span><span class="badge">{escape(lab['deps'])}</span></div>
  <h3>{escape(lab['title'])}</h3>
  <p>{escape(lab['desc'])}</p>
  <div class="actions">
    <a class="btn btn-colab colab-link" data-nb="{escape(nb)}" href="https://colab.research.google.com/github/{DEFAULT_GH_REPO}/blob/{DEFAULT_GH_BRANCH}/{escape(nb)}" target="_blank" rel="noopener">Open in Colab ↗</a>
    <a class="btn btn-primary" href="{asset_prefix}{escape(nb)}" download>Download .ipynb</a>
    {extras_html}
  </div>
</article>"""
        )

    mode_label = "Full Review Preview (all Chapters 0–7)" if review_banner else f"Static course portal for GitHub Pages (currently published through <strong>Chapter {max_ch}</strong>)"
    assess_desc = (
        "Course Project Guide, NepaliGPT LoRA Final Assignment, Take-Home Task 1, 100-point Rubric, and Report Template."
        if max_ch >= 7
        else "Course Project Guide, Take-Home Task 1 (Chapters 2 &amp; 3), 100-point Lab Assessment Rubric, and Lab Report Template."
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 · Artificial Intelligence &amp; Neural Network · NCIT</title>
<style>{COMMON_CSS}</style>
</head>
<body>
{nav_bar("home", asset_prefix=asset_prefix, review_banner=review_banner)}
<main class="wrap">
  <header class="hero">
    <div class="eyebrow">Pokhara University · NCIT BE Software Engineering · CMP 342</div>
    <h1>Artificial Intelligence &amp; Neural Network</h1>
    <p class="lead">{mode_label}: interactive web lecture slides (Chapters {ch_range}), downloadable &amp; Google Colab–ready Jupyter labs, Question Bank ({q_short} short + {q_long} long), exam guides, and assessments.</p>
    <div class="pills">
      <span class="pill">{len(slides)} Web Slide Decks ({total_slides} slides)</span>
      <span class="pill">{len(labs)} Lab &amp; Tutorial Notebooks</span>
      <span class="pill">{q_short + q_long} Exam Questions (Ch {exam_range})</span>
      <span class="pill">One-Click Google Colab</span>
      <span class="pill">Offline-First HTML</span>
    </div>
  </header>

  <section class="grid-3" aria-label="Quick portals">
    <article class="card">
      <div class="card-top"><span>Practice</span><span class="badge">{q_short} Short · {q_long} Long</span></div>
      <h3>Question Bank (Ch {exam_range})</h3>
      <p>Past-paper-style practice bank organized separately into <strong>Short Questions (2–5 marks)</strong> and <strong>Long Questions (7–10 marks)</strong> with expandable model answers and reconstructed exam tree diagrams.</p>
      <div class="actions"><a class="btn btn-primary" href="question_bank.html">Open Question Bank ↗</a></div>
    </article>
    <article class="card">
      <div class="card-top"><span>Exam Prep</span><span class="badge">Ch {exam_range}</span></div>
      <h3>Exam &amp; Question-Answering Guide</h3>
      <p>Structured 2-mark, 5-mark, and 10-mark answer templates, trace checklists, formula sheets, and common exam traps for Chapters {exam_range}.</p>
      <div class="actions"><a class="btn btn-primary" href="exam_guide.html">Open Exam Guide ↗</a></div>
    </article>
    <article class="card">
      <div class="card-top"><span>Evaluation &amp; Bonus</span><span class="badge">Rubrics · Sandbox</span></div>
      <h3>Assessments, Playground &amp; Syllabus</h3>
      <p>{assess_desc}</p>
      <div class="actions">
        <a class="btn btn-primary" href="assessments.html">Assessments ↗</a>
        <a class="btn btn-ghost" href="{asset_prefix}interactive_slides/rl_waiter_playground.html">RL Playground</a>
        <a class="btn btn-ghost" href="{asset_prefix}syllabus/AINN.pdf">Syllabus PDF</a>
      </div>
    </article>
  </section>

  <section id="slides">
    <div class="sec-head">
      <h2>Lecture Slides (Chapters {ch_range})</h2>
      <p>Use <strong>← / →</strong> to step through slides, <strong>F</strong> for focus mode, or open <strong>Reading</strong> under each slide.</p>
    </div>
    <div class="grid">{"".join(slide_cards)}</div>
  </section>

  <section id="labs">
    <div class="sec-head">
      <h2>Labs &amp; Tutorials (Download or Open in Google Colab)</h2>
      <p>Keep each notebook together with its <code>*_tools.py</code> file when running locally in Jupyter or VS Code.</p>
    </div>
    <div class="toolbar">
      <div class="filter-pills" role="group" aria-label="Filter labs by chapter">{filter_buttons}</div>
      <div class="repo-box">
        <label for="gh-repo">Colab GitHub Repo:</label>
        <input id="gh-repo" type="text" value="{DEFAULT_GH_REPO}" aria-label="GitHub owner and repo">
        <input id="gh-branch" type="text" value="{DEFAULT_GH_BRANCH}" style="width:88px" aria-label="GitHub branch">
      </div>
    </div>
    <div class="callout warn"><strong>Colab tip:</strong> Google Colab opens <em>only</em> the single <code>.ipynb</code> file from GitHub — it does not automatically copy sibling <code>ch*_lab*_tools.py</code> files. After opening in Colab, download and upload the matching <strong>Tools (.py)</strong> file into Colab's Files panel (or run <code>!wget https://raw.githubusercontent.com/{DEFAULT_GH_REPO}/{DEFAULT_GH_BRANCH}/&lt;path-to-tools.py&gt;</code> in a cell). For local work, put both files in one folder.</div>
    <div class="grid">{"".join(lab_cards)}</div>
  </section>
</main>
<footer class="wrap">
  CMP 342 · NCIT BE Software Engineering · Static site generated by <code>scripts/generate_static_site.py</code>. Also see <a href="lecture_slides.html">minimal slide launcher</a>.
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
    if (owner && seg) repoInput.value = owner + "/" + seg;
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
      const nb = a.dataset.nb;
      a.href = "https://colab.research.google.com/github/" + repo + "/blob/" + branch + "/" + nb;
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
        qas = "".join(
            f'<div class="callout"><strong>Q: {escape(q)}</strong><p style="margin:6px 0 0">{escape(a)}</p></div>'
            for q, a in item["qa"]
        )
        cards.append(
            f"""<article class="card exam-card" data-search="{escape((item['ch'] + ' ' + item['focus']).lower())}">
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
        body_html = md_to_html(md_text)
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
            f"""<article class="card" id="doc-{idx}">
  <div class="card-top"><span>Assessment Document</span><span class="badge">{escape(badge)}</span></div>
  <h3>{escape(title)}</h3>
  <div class="actions">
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
  const repo = localStorage.getItem("cmp342_gh_repo") || (location.hostname.endsWith(".github.io") && location.pathname.split("/").filter(Boolean)[0] ? location.hostname.split(".")[0] + "/" + location.pathname.split("/").filter(Boolean)[0] : "{DEFAULT_GH_REPO}");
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
            f"""<article class="q-item q-short" data-ch="{g['chapter']}" data-kind="short">
  <div class="q-head"><span class="q-num">Ch {g['chapter']} · S{i}</span><span class="badge">{escape(marks)}</span></div>
  <p class="q-text">{escape(q)}</p>
  <details class="q-ans"><summary>Show model answer / key points</summary><p>{escape(ans)}</p></details>
</article>"""
            for i, (q, marks, ans) in enumerate(g["short"], 1)
        )
        long_items = "".join(
            f"""<article class="q-item q-long" data-ch="{g['chapter']}" data-kind="long">
  <div class="q-head"><span class="q-num">Ch {g['chapter']} · L{i}</span><span class="badge badge-long">{escape(marks)}</span></div>
  <p class="q-text">{escape(q)}</p>
  <details class="q-ans"><summary>Show solution outline</summary><p>{escape(ans)}</p></details>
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


def write_site(out_dir: Path, max_ch: int, asset_prefix: str = "", review_banner: bool = False) -> None:
    verify_assets(max_ch)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(build_index_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "question_bank.html").write_text(build_question_bank_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "exam_guide.html").write_text(build_exam_guide_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "assessments.html").write_text(build_assessments_html(max_ch, asset_prefix, review_banner), encoding="utf-8")
    (out_dir / "lecture_slides.html").write_text(build_lecture_launcher_html(max_ch, asset_prefix), encoding="utf-8")


def main() -> None:
    # 1. Public GitHub Pages site at repo root (Chapters 0–3)
    write_site(COURSE_DIR, MAX_PUBLISHED_CHAPTER, asset_prefix="", review_banner=False)
    (COURSE_DIR / ".nojekyll").write_text("", encoding="utf-8")
    # 2. Local all-chapters review site under review/ (Chapters 0–7, gitignored)
    write_site(COURSE_DIR / "review", max_ch=7, asset_prefix="../", review_banner=True)
    print(
        f"Generated public site (Ch 0–{MAX_PUBLISHED_CHAPTER}) at root "
        f"and full review site (Ch 0–7) at review/"
    )


if __name__ == "__main__":
    main()
