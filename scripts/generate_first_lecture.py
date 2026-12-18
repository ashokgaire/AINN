from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


SCRIPT_DIR = Path(__file__).resolve().parent
COURSE_DIR = (
    SCRIPT_DIR.parent
    if SCRIPT_DIR.name == "scripts"
    else SCRIPT_DIR / "CMP342_AI_Neural_Network"
)
OUT = COURSE_DIR / "lectures" / "00_Course_Orientation" / "CMP342_First_Class_Final_90min.pptx"

BG = RGBColor(248, 247, 242)
PANEL = RGBColor(255, 255, 255)
INK = RGBColor(35, 48, 60)
MUTED = RGBColor(91, 104, 115)
TEAL = RGBColor(32, 105, 98)
BLUE = RGBColor(43, 102, 140)
OCHRE = RGBColor(164, 91, 39)
GREEN = RGBColor(59, 112, 73)
RULE = RGBColor(218, 223, 220)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)


def add_text(
    slide,
    text,
    x,
    y,
    w,
    h,
    size=17,
    color=INK,
    bold=False,
    font="Aptos",
    align=None,
    valign=MSO_ANCHOR.TOP,
    margin=0.05,
):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(margin)
    frame.margin_bottom = Inches(margin)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    if align is not None:
        paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.name = font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    return box


def add_hyperlink(slide, label, url, x, y, w, h, size=13):
    box = add_text(slide, label, x, y, w, h, size, BLUE, True)
    box.text_frame.paragraphs[0].runs[0].hyperlink.address = url


def add_panel(slide, x, y, w, h, accent=None, fill=PANEL):
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = RULE
    shape.line.width = Pt(0.7)
    if accent is not None:
        bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(0.07), Inches(h)
        )
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()
    return shape


def add_bullets(slide, items, x=0.95, y=2.0, w=11.45, h=4.75, size=18, gap=11):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.08)
    frame.margin_right = Inches(0.08)
    frame.margin_top = Inches(0.06)
    frame.margin_bottom = Inches(0.04)
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = f"•  {item}"
        paragraph.space_after = Pt(gap)
        for run in paragraph.runs:
            run.font.name = "Aptos"
            run.font.size = Pt(size)
            run.font.color.rgb = INK
    return box


def add_card(slide, x, y, w, h, heading, body, accent=TEAL, body_size=15):
    add_panel(slide, x, y, w, h, accent)
    add_text(slide, heading, x + 0.22, y + 0.18, w - 0.42, 0.34, 15, accent, True)
    add_text(slide, body, x + 0.22, y + 0.65, w - 0.44, h - 0.78, body_size)


def add_table(slide, rows, x, y, widths, row_height=0.47, font_size=13):
    total_width = sum(widths)
    table_shape = slide.shapes.add_table(
        len(rows), len(widths), Inches(x), Inches(y), Inches(total_width),
        Inches(row_height * len(rows))
    )
    table = table_shape.table
    for column, width in enumerate(widths):
        table.columns[column].width = Inches(width)
    for row_index, row in enumerate(rows):
        table.rows[row_index].height = Inches(
            min(row_height, 0.42) if row_index == 0 else row_height
        )
        for column_index, value in enumerate(row):
            cell = table.cell(row_index, column_index)
            cell.text = value
            cell.margin_left = Inches(0.10)
            cell.margin_right = Inches(0.08)
            cell.margin_top = Inches(0.04)
            cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            cell.fill.fore_color.rgb = PANEL if row_index else RGBColor(235, 239, 236)
            cell.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
            for paragraph in cell.text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = "Aptos"
                    run.font.size = Pt(font_size if row_index else font_size - 0.5)
                    run.font.bold = row_index == 0 or column_index == 0
                    run.font.color.rgb = TEAL if row_index == 0 else INK
    return table_shape


def new_slide(section, heading, subtitle=None):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG
    add_text(slide, section.upper(), 0.68, 0.30, 11.8, 0.25, 10, TEAL, True)
    add_text(slide, heading, 0.68, 0.68, 12.0, 0.62, 27, INK, True, "Georgia")
    if subtitle:
        add_text(slide, subtitle, 0.71, 1.38, 11.9, 0.38, 12, MUTED)
    slide_number = len(prs.slides)
    add_text(
        slide,
        "NCIT  •  BE SOFTWARE ENGINEERING  •  CMP 342",
        0.68,
        7.12,
        8.5,
        0.18,
        8,
        MUTED,
        True,
    )
    add_text(
        slide,
        f"{slide_number:02d}",
        12.05,
        7.08,
        0.55,
        0.22,
        9,
        TEAL,
        True,
        align=PP_ALIGN.RIGHT,
    )
    return slide


def add_timeline(slide, items, x=0.95, y=2.55, width=11.4):
    segment = width / len(items)
    add_panel(slide, x, y + 0.26, width, 0.045, fill=TEAL)
    for index, (date, title, detail) in enumerate(items):
        item_x = x + index * segment
        dot = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(item_x + 0.10),
            Inches(y + 0.11),
            Inches(0.32),
            Inches(0.32),
        )
        dot.fill.solid()
        dot.fill.fore_color.rgb = [TEAL, BLUE, OCHRE, GREEN, TEAL][index % 5]
        dot.line.fill.background()
        add_text(slide, date, item_x, y + 0.66, segment - 0.12, 0.28, 12, TEAL, True)
        add_text(slide, title, item_x, y + 1.02, segment - 0.12, 0.56, 13, INK, True)
        add_text(slide, detail, item_x, y + 1.63, segment - 0.12, 1.45, 11, MUTED)


# 1. Instructor introduction
slide = new_slide(
    "Course instructor",
    "Meet your lecturer",
    "Ashok Gaire  |  Lecturer  •  Data/AI Solution Engineer",
)
add_panel(slide, 0.82, 2.02, 7.05, 4.45, TEAL)
add_text(slide, "TEACHING & PROFESSIONAL BACKGROUND", 1.10, 2.30, 6.45, 0.30, 11, TEAL, True)
add_text(
    slide,
    "I connect academic concepts with practical systems, helping students move from AI foundations to responsible, hands-on applications.",
    1.10,
    2.78,
    6.40,
    0.88,
    16,
    INK,
)
add_text(slide, "Background highlights", 1.10, 3.86, 6.40, 0.34, 15, TEAL, True)
add_bullets(
    slide,
    [
        "Lecturer with teaching experience at Plaksha.",
        "Data/AI Solution Engineer working across data pipelines and applied AI/ML systems.",
        "M.Sc. Computer Science and B.E. Software Engineering, NCIT, Pokhara University.",
    ],
    x=1.08,
    y=4.28,
    w=6.45,
    h=1.90,
    size=14,
    gap=8,
)

add_panel(slide, 8.10, 2.02, 4.42, 4.45, BLUE)
add_text(slide, "CONNECT", 8.38, 2.30, 3.90, 0.30, 11, BLUE, True)
add_text(slide, "Email", 8.38, 2.82, 3.90, 0.23, 10, MUTED, True)
add_hyperlink(
    slide,
    "ashokgaire1@gmail.com",
    "mailto:ashokgaire1@gmail.com",
    8.38,
    3.08,
    3.90,
    0.28,
    12,
)
add_text(slide, "Website", 8.38, 3.58, 3.90, 0.23, 10, MUTED, True)
add_hyperlink(
    slide,
    "ashokgaire.github.io",
    "https://ashokgaire.github.io/",
    8.38,
    3.84,
    3.90,
    0.28,
    12,
)
add_text(slide, "LinkedIn", 8.38, 4.34, 3.90, 0.23, 10, MUTED, True)
add_hyperlink(
    slide,
    "LinkedIn profile",
    "https://www.linkedin.com/in/ashok-gaire-20b5b1149/",
    8.38,
    4.60,
    3.90,
    0.28,
    12,
)
add_text(slide, "WhatsApp", 8.38, 5.10, 3.90, 0.23, 10, MUTED, True)
add_text(slide, "Number / link to be added", 8.38, 5.36, 3.90, 0.48, 12, INK)

# 2. Course cover
slide = prs.slides.add_slide(prs.slide_layouts[6])
slide.background.fill.solid()
slide.background.fill.fore_color.rgb = BG
add_panel(slide, 0.72, 0.72, 11.9, 6.05, TEAL)
add_text(slide, "POKHARA UNIVERSITY  •  FACULTY OF SCIENCE AND TECHNOLOGY", 1.12, 1.12, 10.8, 0.30, 11, TEAL, True)
add_text(slide, "Artificial Intelligence\nand Neural Network", 1.10, 1.85, 10.5, 1.45, 34, INK, True, "Georgia")
add_text(slide, "CMP 342  |  First lecture: course orientation and introduction to AI", 1.13, 3.62, 10.5, 0.42, 16, BLUE)
add_text(slide, "BE Software Engineering  •  NCIT", 1.13, 4.40, 8.5, 0.32, 14, MUTED)
add_text(slide, "Ashok Gaire  |  Lecturer", 1.13, 5.55, 6.5, 0.34, 15, INK, True)
add_text(slide, "90-minute introductory session", 1.13, 5.98, 6.5, 0.28, 11, MUTED)
add_text(slide, "02", 12.05, 7.08, 0.55, 0.22, 9, TEAL, True, align=PP_ALIGN.RIGHT)

# 3. A practical course project
slide = new_slide(
    "Course in practice",
    "We will build a small notebook-file agent",
    "A beginner-friendly coding project: useful, visible results without diving into advanced AI.",
)
add_card(
    slide,
    0.95,
    2.25,
    3.65,
    2.45,
    "Create",
    "Use Python code to create a valid Jupyter notebook with a title, learning goal and starter cell.",
    TEAL,
    15,
)
add_card(
    slide,
    4.85,
    2.25,
    3.65,
    2.45,
    "Inspect",
    "Let the agent list notebook files in its workspace and report how many cells each contains.",
    BLUE,
    15,
)
add_card(
    slide,
    8.75,
    2.25,
    3.65,
    2.45,
    "Update",
    "Ask it to add a short note, then check that it saved the change without overwriting another file.",
    OCHRE,
    15,
)
add_text(
    slide,
    "We will start with clear rules and simple Python—not train a model or call an online AI service.",
    1.02,
    5.25,
    11.25,
    0.50,
    15,
    TEAL,
    True,
)
add_text(
    slide,
    "Chapter 2 guided build: Extension_Notebook_File_Agent.ipynb",
    1.02,
    5.92,
    11.25,
    0.32,
    12,
    MUTED,
)

# 4. Outcomes for this session
slide = new_slide("Lecture 1 • Orientation", "Learning outcomes for today", "By the end of this session, students should be able to:")
add_bullets(
    slide,
    [
        "Describe the structure, objectives and assessment of CMP 342 using the official course outline.",
        "Explain intelligence as a set of capabilities and distinguish common ways of classifying it.",
        "Compare the four approaches to AI: acting humanly, thinking humanly, thinking rationally and acting rationally.",
        "Identify key foundations and selected milestones in AI history.",
        "Analyze benefits, risks and societal implications, including employment, privacy, security and governance.",
    ],
    size=17,
)

# 3. Timed teaching plan
slide = new_slide("Lecture 1 • 90 minutes", "Session plan", "The first part orients students to the course; the second introduces syllabus Unit 1.")
add_table(
    slide,
    [
        ["Time", "Minutes", "Focus"],
        ["0–5", "5", "Welcome, course question and learning outcomes"],
        ["5–15", "10", "Course structure, objectives and seven-chapter roadmap"],
        ["15–22", "7", "Practical work, tutorials, assessment and responsibilities"],
        ["22–32", "10", "Intelligence: meaning, types and components"],
        ["32–44", "12", "AI definitions and the four approaches"],
        ["44–52", "8", "Foundations and selected history"],
        ["52–63", "11", "Benefits, risks, work, privacy, security and governance"],
        ["63–73", "10", "Guided case analysis and small-group activity"],
        ["73–78", "5", "Real-world applications and course connections"],
        ["78–84", "6", "AI era and career pathways"],
        ["84–88", "4", "Human–AI collaboration in a software-engineering story"],
        ["88–90", "2", "Synthesis, exit question and next steps"],
    ],
    0.95,
    1.95,
    [1.35, 1.05, 8.95],
    0.35,
    12,
)

# 4. Official course facts
slide = new_slide("Course orientation", "CMP 342 at a glance", "Course facts below follow the supplied Pokhara University syllabus.")
add_card(slide, 0.85, 2.0, 2.75, 1.72, "3 CREDITS", "Artificial Intelligence and Neural Network (3-1-3)", TEAL, 14)
add_card(slide, 3.78, 2.0, 2.75, 1.72, "45 LECTURE HOURS", "Theory syllabus across seven chapters", BLUE, 14)
add_card(slide, 6.71, 2.0, 2.75, 1.72, "45 PRACTICAL HOURS", "Laboratory work per group, as stated in the syllabus", OCHRE, 13)
add_card(slide, 9.64, 2.0, 2.75, 1.72, "100 MARKS", "50 internal + 50 semester-end examination", GREEN, 14)
add_panel(slide, 0.85, 4.15, 11.54, 1.60, BLUE)
add_text(
    slide,
    "Course purpose",
    1.12,
    4.38,
    2.2,
    0.32,
    15,
    BLUE,
    True,
)
add_text(
    slide,
    "Build foundations in AI, problem solving, knowledge representation and expert systems, then design and evaluate neural networks for software-engineering applications.",
    3.0,
    4.34,
    8.95,
    0.85,
    17,
    INK,
)
add_text(slide, "Instruction: lectures • discussions • readings • practical work • project work", 0.95, 6.25, 11.3, 0.34, 14, MUTED, True)

# 5. General objectives
slide = new_slide("Course orientation", "What the course is designed to develop", "The syllabus general objectives, expressed as capabilities.")
add_bullets(
    slide,
    [
        "Understand foundational principles and techniques of artificial intelligence and neural networks.",
        "Design and implement AI-based solutions for software-engineering problems.",
        "Use knowledge representation and expert-system methods for bounded domains.",
        "Understand neural-network architectures and training, including CNNs and RNNs.",
        "Critically evaluate ethical implications and AI's impact on society.",
    ],
    size=18,
)

# 6. Syllabus map
slide = new_slide("Course orientation", "Seven chapters • 45 lecture hours", "The hour allocations sum to the 45 theory lecture hours specified in the syllabus.")
add_table(
    slide,
    [
        ["Chapter", "Syllabus topic", "Hours"],
        ["1", "Introduction to Artificial Intelligence", "4"],
        ["2", "Intelligent Agents", "5"],
        ["3", "Problem Solving and Search Algorithms", "8"],
        ["4", "Knowledge Representation and Reasoning", "4"],
        ["5", "Expert System", "4"],
        ["6", "Artificial Neural Network", "12"],
        ["7", "Deep Learning", "8"],
        ["", "Total theory lecture hours", "45"],
    ],
    1.05,
    1.92,
    [1.35, 9.1, 1.0],
    0.48,
    14,
)

# 7. Methods and tutorial work
slide = new_slide("Course orientation", "How learning activities are organized", "Lectures are supported by discussion, problem solving, readings, practical work and projects.")
add_card(slide, 0.85, 2.0, 3.72, 3.55, "DISCUSSION • 3 TUTORIAL HOURS", "AI history; AI and society, including employment, privacy and security. Use evidence and consider multiple perspectives.", TEAL, 15)
add_card(slide, 4.80, 2.0, 3.72, 3.55, "PROBLEM SOLVING • 6 HOURS", "Apply a search technique to a real-world problem; design and develop a simple expert system.", BLUE, 15)
add_card(slide, 8.75, 2.0, 3.72, 3.55, "CASE STUDIES • 6 HOURS", "Present a case study on neural-network tools/frameworks and discuss real-world neural-network applications in software engineering.", OCHRE, 14)
add_text(slide, "The syllabus allocates 15 tutorial hours per group (maximum 24 students).", 0.95, 5.95, 11.3, 0.35, 13, MUTED, True)

# 8. Prescribed practical work
slide = new_slide("Course orientation", "Prescribed practical work", "The syllabus names five implementation activities within 45 practical hours per group.")
add_table(
    slide,
    [
        ["No.", "Implementation activity"],
        ["1", "Implement search algorithms (e.g., BFS, DFS, A*) in Python."],
        ["2", "Develop a simple expert system using rule-based reasoning."],
        ["3", "Build and train CNNs for image classification."],
        ["4", "Build and train RNNs for sequence prediction."],
        ["5", "Design a neural-network tool for a software-engineering task (e.g., bug detection or code optimization)."],
    ],
    0.95,
    2.0,
    [1.1, 10.4],
    0.63,
    15,
)
add_text(slide, "The submitted project should apply course knowledge to a problem selected by the student; practical evaluation is based on project work.", 0.98, 6.25, 11.3, 0.45, 13, MUTED)

# 9. Assessment
slide = new_slide("Course orientation", "Assessment and student responsibilities", "Internal assessment contributes 50 marks; the semester-end examination contributes 50 marks.")
add_card(
    slide,
    0.85,
    1.95,
    5.55,
    3.65,
    "INTERNAL • THEORY (30 MARKS)",
    "Attendance and class participation — 10%\nAssignments — 20%\nPresentations / quizzes — 10%\nInternal assessment — 60%",
    TEAL,
    15,
)
add_card(
    slide,
    6.72,
    1.95,
    5.55,
    3.65,
    "INTERNAL • PRACTICAL (20 MARKS)",
    "Attendance and class participation — 10%\nLab report / project report — 20%\nPractical exam / project work — 40%\nViva — 30%",
    BLUE,
    15,
)
add_panel(slide, 0.85, 5.85, 11.42, 0.78, OCHRE)
add_text(
    slide,
    "Eligibility: at least 45% separately in internal assessment and practical evaluation, plus 80% attendance, to appear in the semester-end examination. Complete required work by the announced deadlines.",
    1.10,
    5.98,
    10.88,
    0.47,
    12,
    INK,
    True,
)

# 10. Section transition
slide = new_slide("Part II • Syllabus Unit 1", "Introduction to Artificial Intelligence", "Unit allocation: 4 lecture hours")
add_panel(slide, 0.92, 2.15, 11.35, 2.45, TEAL)
add_text(slide, "Central question", 1.25, 2.52, 2.4, 0.36, 16, TEAL, True)
add_text(
    slide,
    "What do we mean when we say that a machine is intelligent?",
    1.25,
    3.05,
    10.2,
    0.86,
    27,
    INK,
    True,
    "Georgia",
)
add_text(slide, "We will define the problem before evaluating the system.", 1.25, 4.10, 9.8, 0.34, 14, MUTED)

# 11. Unit learning outcomes
slide = new_slide("Unit 1 • Introduction to AI", "Learning outcomes for this unit", "By the end of the unit, students should be able to:")
add_bullets(
    slide,
    [
        "Explain intelligence, its components and selected ways of classifying it.",
        "Describe artificial intelligence and compare its four approaches.",
        "Identify major intellectual foundations and selected milestones in AI history.",
        "Discuss benefits, risks and ethical implications of AI.",
        "Analyze effects on work, employment, privacy and security, and identify governance questions.",
    ],
    size=18,
)

# 12. What is intelligence?
slide = new_slide("Unit 1 • Intelligence", "Intelligence is a capability, not a single test score", "Definitions depend on the task, context and evidence being considered.")
add_card(slide, 0.9, 2.0, 3.68, 3.55, "PERCEIVE", "Acquire information about the world and distinguish relevant signals from noise.", TEAL, 16)
add_card(slide, 4.83, 2.0, 3.68, 3.55, "LEARN & REASON", "Use experience and knowledge to infer, explain, predict or revise a belief.", BLUE, 16)
add_card(slide, 8.76, 2.0, 3.68, 3.55, "ACT TOWARD GOALS", "Choose actions under constraints and adapt when conditions change.", OCHRE, 16)
add_text(slide, "Working definition for this lecture: the capacity to use information and knowledge to achieve goals in a context.", 0.98, 5.98, 11.25, 0.45, 15, INK, True)

# 13. Components of intelligence
slide = new_slide("Unit 1 • Intelligence", "A useful component model", "These capabilities can be studied separately, although intelligent behavior often combines them.")
add_table(
    slide,
    [
        ["Component", "Question it helps answer"],
        ["Perception", "What is happening in the environment?"],
        ["Representation and memory", "What information and knowledge should be retained?"],
        ["Learning", "What can be improved from data or experience?"],
        ["Reasoning and problem solving", "What follows from what is known, and how can a goal be reached?"],
        ["Language and communication", "How can information or intent be expressed and understood?"],
        ["Decision and action", "Which available action best serves the stated objective?"],
    ],
    0.95,
    1.95,
    [3.15, 8.6],
    0.58,
    14,
)

# 14. Types and scope
slide = new_slide("Unit 1 • Intelligence", "Types of intelligence: make the classification explicit", "There is no single taxonomy used in every discipline; state which distinction you mean.")
add_card(slide, 0.9, 2.0, 5.45, 3.55, "NATURAL AND ARTIFICIAL", "Natural intelligence is associated with living organisms. Artificial intelligence refers to computational systems designed to perform tasks associated with intelligent behavior.", TEAL, 16)
add_card(slide, 6.72, 2.0, 5.45, 3.55, "NARROW AND GENERAL SCOPE", "Narrow AI is designed for a bounded task or domain. Artificial general intelligence is a broad research concept concerning flexible capability across many domains; it is not a synonym for current task-specific systems.", BLUE, 15)
add_text(slide, "Do not confuse task performance with human-like understanding or general intelligence.", 0.98, 5.98, 11.25, 0.38, 14, MUTED, True)

# 15. What is AI?
slide = new_slide("Unit 1 • Artificial Intelligence", "Artificial intelligence: field, methods and systems", "AI is not one algorithm or one product category.")
add_panel(slide, 0.92, 2.0, 11.35, 1.35, TEAL)
add_text(
    slide,
    "AI studies computational systems that perceive, reason, learn or act to perform tasks that require intelligent behavior.",
    1.22,
    2.28,
    10.7,
    0.78,
    20,
    INK,
    True,
)
add_bullets(
    slide,
    [
        "The field includes search, logic, planning, probabilistic reasoning, machine learning and neural networks.",
        "Some AI systems use explicit rules; others learn patterns from data; many practical systems combine methods.",
        "The boundary of AI changes over time as once-difficult capabilities become routine software.",
        "A claim that a system is “AI” does not establish that it is accurate, safe or suitable for a particular use.",
    ],
    y=3.75,
    h=2.7,
    size=16,
    gap=8,
)

# 16. Four approaches
slide = new_slide("Unit 1 • Approaches to AI", "Four approaches: distinguish the question being asked", "The approaches are complementary lenses, not mutually exclusive product labels.")
add_table(
    slide,
    [
        ["Approach", "Main question", "Illustrative emphasis"],
        ["Acting humanly", "Does behavior resemble human behavior?", "Conversation, perception and action"],
        ["Thinking humanly", "Does the system model human thought?", "Cognitive models and psychological evidence"],
        ["Thinking rationally", "Are conclusions supported by formal reasoning?", "Logic and valid inference"],
        ["Acting rationally", "Does the action best meet the goal given available information?", "Agents, objectives and performance measures"],
    ],
    0.88,
    2.05,
    [2.4, 4.6, 4.65],
    0.77,
    13,
)
add_text(slide, "The rational-agent perspective is central to the next syllabus unit on Intelligent Agents.", 0.98, 6.15, 11.2, 0.35, 13, MUTED, True)

# 17. Foundations
slide = new_slide("Unit 1 • Foundations", "AI is an interdisciplinary field", "Different disciplines contribute tools, questions and models.")
foundation_items = [
    ("Philosophy", "Knowledge, reasoning, mind and ethics", TEAL),
    ("Mathematics", "Logic, probability, statistics and optimization", BLUE),
    ("Economics", "Utility, decision theory and strategic interaction", OCHRE),
    ("Neuroscience & psychology", "Learning, perception and cognition", GREEN),
    ("Computer science & engineering", "Algorithms, representation and computation", TEAL),
    ("Control theory", "Feedback, dynamics and goal-directed behavior", BLUE),
    ("Linguistics", "Language structure, meaning and communication", OCHRE),
]
for index, (heading, body, accent) in enumerate(foundation_items):
    col = index % 2
    row = index // 2
    add_card(slide, 0.9 + col * 5.85, 1.92 + row * 1.17, 5.42, 0.98, heading, body, accent, 12)

# 18. History
slide = new_slide("Unit 1 • History", "Selected milestones in AI", "A selective timeline: progress has been uneven and shaped by changing methods, data and computing.")
add_timeline(
    slide,
    [
        ("1950", "Turing's question", "Turing discussed machine intelligence and proposed an imitation-game test."),
        ("1956", "Dartmouth workshop", "The term “artificial intelligence” became associated with a research program."),
        ("1970s–80s", "Knowledge-based AI", "Rule-based and expert systems gained attention; limitations became evident."),
        ("1990s–2000s", "Statistical learning", "Data-driven methods and improved computing expanded practical applications."),
        ("2010s–today", "Deep learning & generative AI", "Large datasets and hardware enabled major advances, alongside new questions about risk and governance."),
    ],
)
add_text(slide, "These milestones are not a complete history; they show shifts in research emphasis.", 0.98, 6.35, 11.2, 0.30, 12, MUTED)

# 19. Benefits and risks
slide = new_slide("Unit 1 • Benefits and risks", "Evaluate AI in context", "Outcomes depend on the task, data, design, users and deployment setting.")
add_table(
    slide,
    [
        ["Potential benefit", "Related risk or trade-off"],
        ["Automate repetitive tasks", "Job redesign, displacement or unequal distribution of gains"],
        ["Support decisions with large datasets", "Bias, poor data quality or inappropriate reliance on scores"],
        ["Provide services at scale", "Errors can affect many people; access may remain unequal"],
        ["Improve consistency or speed", "A consistent system can still apply a flawed rule consistently"],
        ["Enable new forms of assistance", "Privacy, security, accountability and environmental costs require attention"],
    ],
    0.95,
    2.0,
    [5.55, 5.9],
    0.66,
    14,
)
add_text(slide, "Ask: who benefits, who bears the cost, and what evidence supports the claimed benefit?", 0.98, 6.28, 11.3, 0.36, 14, TEAL, True)

# 20. Work and employment
slide = new_slide("Unit 1 • AI and society", "Work and employment: analyze tasks, not headlines", "Automation and augmentation can occur together within the same occupation.")
add_bullets(
    slide,
    [
        "AI may automate particular tasks, assist workers with others, and create demand for new skills or services.",
        "Effects vary by occupation, sector, adoption choices, worker bargaining power and public policy.",
        "Potential benefits include productivity and reduced exposure to repetitive tasks; risks include displacement, surveillance and unequal gains.",
        "A responsible assessment considers transition support, job quality, accessibility and who participates in deployment decisions.",
        "Avoid claims that AI will either replace all workers or have no employment impact; examine evidence for a defined context.",
    ],
    size=17,
)

# 21. Privacy and security
slide = new_slide("Unit 1 • AI and society", "Privacy and security are design requirements", "Consider the full data lifecycle and the consequences of system failure.")
add_card(slide, 0.9, 2.0, 5.45, 3.55, "PRIVACY QUESTIONS", "What data is collected, for what purpose, and with whose authority?\n\nCan data collection be minimized? How long is it retained, who can access it, and can affected people exercise their rights?", TEAL, 15)
add_card(slide, 6.72, 2.0, 5.45, 3.55, "SECURITY QUESTIONS", "How could unauthorized access, manipulation or service disruption affect the system and its users?\n\nUse access controls, secure handling, testing, monitoring and incident response appropriate to the system's risk.", BLUE, 15)
add_text(slide, "Do not collect sensitive data simply because it is available.", 0.98, 5.98, 11.25, 0.35, 14, OCHRE, True)

# 22. Ethics
slide = new_slide("Unit 1 • Ethics", "Ethical analysis: make values and impacts visible", "Ethical review should inform design and deployment, not be added only after a failure.")
add_table(
    slide,
    [
        ["Question", "Design or evaluation prompt"],
        ["Fairness", "Are error rates or benefits uneven across affected groups?"],
        ["Transparency", "Can users understand the system's role, limits and basis for a decision?"],
        ["Accountability", "Who owns the decision and responds when harm occurs?"],
        ["Human agency", "Can a person challenge, correct or override a consequential output?"],
        ["Safety and reliability", "What happens outside expected conditions, and how is failure detected?"],
    ],
    0.95,
    2.0,
    [2.55, 8.9],
    0.73,
    14,
)

# 23. Governance
slide = new_slide("Unit 1 • Governance", "Governance connects principles to practice", "Governance includes organizational responsibilities and applicable laws or regulations.")
add_bullets(
    slide,
    [
        "Define intended use, prohibited uses, system boundaries and accountable owners.",
        "Assess risk before deployment; select controls proportional to potential impact.",
        "Document data sources, design choices, evaluation results and known limitations.",
        "Monitor performance and incidents after deployment; update or withdraw a system when needed.",
        "Provide meaningful human review, communication and routes for correction or appeal where decisions affect people.",
    ],
    size=17,
)

# 24. Case study
slide = new_slide("Unit 1 • Applied analysis", "Case study: an AI-assisted applicant shortlist", "Hypothetical teaching case. No real organization or deployed system is being described.")
add_panel(slide, 0.92, 1.95, 11.35, 1.18, BLUE)
add_text(
    slide,
    "A company proposes a model to rank job applications using historical hiring records. Recruiters would review the ranked list.",
    1.22,
    2.17,
    10.6,
    0.65,
    16,
    INK,
)
add_card(slide, 0.92, 3.45, 3.55, 2.45, "POSSIBLE BENEFIT", "Reduce repetitive screening work and help organize a high volume of applications.", TEAL, 14)
add_card(slide, 4.78, 3.45, 3.55, 2.45, "QUESTIONS / RISKS", "Historical bias, proxy variables, privacy, unclear explanations and over-reliance on rankings.", OCHRE, 14)
add_card(slide, 8.64, 3.45, 3.63, 2.45, "POSSIBLE CONTROLS", "Validate across groups, limit data use, keep accountable human review, audit outcomes and offer correction routes.", BLUE, 13)

# 25. Guided activity
slide = new_slide("Unit 1 • Small-group activity", "Analyze the case using a consistent framework", "Groups of 3–4 • 8 minutes to discuss, 2 minutes to report")
add_table(
    slide,
    [
        ["Step", "Prompt"],
        ["1 • Define", "What decision is supported? Who uses the output, and who is affected?"],
        ["2 • Measure", "What would count as a useful outcome? What baseline should be compared?"],
        ["3 • Examine", "What data, errors, privacy concerns and unequal impacts should be checked?"],
        ["4 • Govern", "Who is accountable? What human review, monitoring and appeal are needed?"],
        ["5 • Conclude", "Would you recommend a limited pilot, redesign or no deployment? State the evidence needed."],
    ],
    0.95,
    2.0,
    [2.0, 9.45],
    0.69,
    14,
)
add_text(slide, "Report one benefit, one risk, one safeguard and one unresolved question.", 0.98, 6.35, 11.2, 0.32, 14, TEAL, True)

# 26. Real-world applications
slide = new_slide("Course orientation • Real-world AI", "Where AI methods appear in everyday systems", "Examples connect the course roadmap to practical systems; deployment quality depends on evidence and context.")
add_card(
    slide,
    0.85,
    2.0,
    3.72,
    3.55,
    "PLAN & ACT",
    "Maps search road networks for routes. Delivery robots sense nearby obstacles and choose movements toward a goal.",
    TEAL,
    15,
)
add_card(
    slide,
    4.80,
    2.0,
    3.72,
    3.55,
    "REPRESENT & REASON",
    "Help-desk troubleshooters apply explicit rules. Course-registration tools check prerequisite facts and relationships.",
    BLUE,
    15,
)
add_card(
    slide,
    8.75,
    2.0,
    3.72,
    3.55,
    "LEARN FROM DATA",
    "Spam filters classify messages. Image models can flag regions for professional review; sequence models can forecast sensor readings.",
    OCHRE,
    14,
)
add_text(
    slide,
    "Across all examples, ask: What is the task? What evidence supports performance? Who is affected when the system is wrong?",
    0.98,
    5.95,
    11.3,
    0.58,
    14,
    TEAL,
    True,
)

# 27. Follow-up activity
slide = new_slide("Course orientation • Follow-up", "Map an application to the course", "Individual or pairs • Choose one example and prepare a brief evidence-based analysis.")
add_table(
    slide,
    [
        ["Step", "Follow-up prompt"],
        ["1 • Describe", "Name the task, intended user, inputs and outputs. Avoid assuming how a particular product works."],
        ["2 • Connect", "Which course idea is most relevant: search, agents, knowledge and rules, neural networks or deep learning?"],
        ["3 • Evaluate", "State a success measure, a useful baseline and one realistic failure case."],
        ["4 • Consider", "Who could be affected, what safeguard is appropriate, and what evidence would you want before relying on it?"],
    ],
    0.95,
    2.0,
    [2.0, 9.45],
    0.82,
    14,
)
add_text(
    slide,
    "Bring one example and one open question to the next class.",
    0.98,
    6.05,
    11.2,
    0.35,
    14,
    TEAL,
    True,
)

# 28. Synthesis
slide = new_slide("Unit 1 • Synthesis", "A disciplined way to evaluate an AI claim", "Use this sequence in later chapters, labs and the course project.")
add_table(
    slide,
    [
        ["1", "Specify the task and context"],
        ["2", "Identify the AI approach and assumptions"],
        ["3", "Define a performance measure and a baseline"],
        ["4", "Test with relevant evidence, including failure cases"],
        ["5", "Assess benefits, risks, affected people and safeguards"],
        ["6", "State limitations and who remains accountable"],
    ],
    1.1,
    2.0,
    [1.0, 10.3],
    0.62,
    16,
)

# 29. AI era
slide = new_slide(
    "Unit 1 • AI era",
    "AI era: what is changing—and what is not",
    "AI capabilities are expanding, but usefulness still depends on the task, evidence and people around the system.",
)
add_card(
    slide,
    0.85,
    2.0,
    3.72,
    3.55,
    "MORE TASKS CAN BE ASSISTED",
    "Generative tools can draft or summarize content; predictive systems can estimate likely outcomes; agents can combine tools to pursue bounded goals.",
    TEAL,
    14,
)
add_card(
    slide,
    4.80,
    2.0,
    3.72,
    3.55,
    "WORK WILL BE REDESIGNED",
    "Some tasks may be automated, others accelerated, and new review or coordination work may appear. Effects differ across occupations and organizations.",
    BLUE,
    14,
)
add_card(
    slide,
    8.75,
    2.0,
    3.72,
    3.55,
    "HUMAN RESPONSIBILITY REMAINS",
    "AI output can be incomplete or wrong. People and organizations still need to set goals, check evidence, protect data and take responsibility for decisions.",
    OCHRE,
    14,
)
add_text(
    slide,
    "Frame the AI era as changing how tasks are done—not as a guarantee that every job will disappear or every output will be reliable.",
    0.98,
    5.95,
    11.3,
    0.55,
    13,
    MUTED,
    True,
)

# 30. Careers
slide = new_slide(
    "Unit 1 • Careers",
    "Careers in the AI era: more than one pathway",
    "AI work includes building models, applying tools in a domain, and making systems reliable and accountable.",
)
add_card(
    slide,
    0.85,
    2.0,
    3.72,
    3.55,
    "BUILD AI SYSTEMS",
    "Software and machine-learning engineers, data engineers and researchers develop, train, integrate and maintain AI systems.",
    TEAL,
    14,
)
add_card(
    slide,
    4.80,
    2.0,
    3.72,
    3.55,
    "APPLY AI IN A DOMAIN",
    "Software, health, education, agriculture, finance and other professionals combine domain knowledge with AI tools to solve real problems.",
    BLUE,
    14,
)
add_card(
    slide,
    8.75,
    2.0,
    3.72,
    3.55,
    "EVALUATE & GOVERN",
    "Product, UX, quality, policy, privacy, safety and audit roles help ensure systems work for people and meet their obligations.",
    OCHRE,
    14,
)
add_text(
    slide,
    "Durable preparation: programming and data literacy • domain expertise • critical evaluation • communication • ethical judgment • continuous learning",
    0.98,
    5.85,
    11.3,
    0.68,
    13,
    TEAL,
    True,
)

# 31. Human–AI collaboration
slide = new_slide(
    "Unit 1 • Human–AI collaboration",
    "Working with AI: a software-engineering story",
    "Scenario: a student team must add CSV upload validation to a course project.",
)
add_table(
    slide,
    [
        ["Moment", "Human contribution", "AI contribution", "Human check / ownership"],
        ["1 • Frame", "Clarify requirements, users and constraints.", "Suggest questions or possible edge cases.", "Confirm the real requirement; do not share private data."],
        ["2 • Draft", "Choose the design and context.", "Offer a code or test draft for consideration.", "Review assumptions and edit or reject unsuitable output."],
        ["3 • Verify", "Run the project and inspect failures.", "Help explain errors or suggest further tests.", "Use tests and review; do not treat a plausible answer as proof."],
        ["4 • Deliver", "Decide what is ready to merge.", "Summarize changes or prepare documentation.", "The team owns the result and its effects on users."],
    ],
    0.78,
    1.88,
    [1.32, 3.13, 3.0, 3.7],
    0.76,
    12,
)
add_text(
    slide,
    "Story arc: delegate a bounded task → inspect the suggestion → verify with evidence → make and own the final decision.",
    0.98,
    6.05,
    11.3,
    0.50,
    13,
    TEAL,
    True,
)

# 32. Retrieval check
slide = new_slide("Unit 1 • Check for understanding", "Before the next class", "Answer briefly; use examples where possible.")
add_bullets(
    slide,
    [
        "Distinguish acting humanly from acting rationally.",
        "Name three components of intelligence and explain how they can work together.",
        "Give one foundation of AI and describe its contribution.",
        "Identify one potential benefit and one societal risk in the case study.",
        "Name one career pathway or skill you want to explore in the AI era.",
        "In a human–AI workflow, what should a person verify and remain accountable for?",
    ],
    size=17,
)

# 33. References
slide = new_slide("Unit 1 • References", "Readings and syllabus alignment", "Use the supplied course outline as the authority for scope and assessment.")
add_bullets(
    slide,
    [
        "Pokhara University, Faculty of Science and Technology. CMP 342: Artificial Intelligence and Neural Network. Official course outline supplied for this course.",
        "Russell, S. J., & Norvig, P. Artificial Intelligence: A Modern Approach. 3rd ed., Pearson, 2016.",
        "Bishop, C. M. Pattern Recognition and Machine Learning. Springer, 2006.",
        "Goodfellow, I., Bengio, Y., & Courville, A. Deep Learning. MIT Press, 2016.",
        "Géron, A. Hands-On Machine Learning with Scikit-Learn, Keras, and TensorFlow. 3rd ed., O'Reilly, 2022.",
        "Aggarwal, C. C. Neural Networks and Deep Learning. Springer, 2018.",
    ],
    size=15,
    gap=8,
)
add_text(slide, "Next: Chapter 2 — Intelligent Agents (5 lecture hours).", 0.98, 6.55, 11.2, 0.30, 14, TEAL, True)

OUT.parent.mkdir(parents=True, exist_ok=True)
prs.save(OUT)
print(f"Created: {OUT}")
print(f"Slides: {len(prs.slides)}")
