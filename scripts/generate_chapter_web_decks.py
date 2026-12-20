import json
import re
from html import escape
from pathlib import Path

from pptx import Presentation

from chapter2_deck import build_chapter2_slides, chapter2_assets
from chapter3_deck import build_chapter3_slides, chapter3_assets
from chapter4_deck import build_chapter4_slides, chapter4_assets
from chapter5_deck import build_chapter5_slides, chapter5_assets
from chapter6_deck import build_chapter6_slides, chapter6_assets
from chapter7_deck import build_chapter7_slides, chapter7_assets
from depth_reading import CSS as READING_CSS, SCRIPT as READING_SCRIPT, apply_reading
import deck_search


SCRIPT_DIR = Path(__file__).resolve().parent
COURSE_DIR = SCRIPT_DIR.parent
WEB_DIR = COURSE_DIR / "interactive_slides"
LAUNCHER = COURSE_DIR / "lecture_slides.html"
DECKS = [
    {
        "key": "chapter-0",
        "slug": "chapter_00_course_orientation",
        "file": "lectures/00_Course_Orientation/CMP342_First_Class_Final_90min.pptx",
        "title": "Chapter 0 • Course Orientation and Introduction to AI",
        "short_title": "Course Orientation",
        "description": "Explore the course outline, preparation, AI-era careers, and human–AI collaboration.",
    },
    {
        "key": "chapter-1",
        "slug": "chapter_01_introduction_to_ai",
        "file": "lectures/01_Introduction_to_AI/CMP342_Chapter1_Introduction_to_AI.pptx",
        "title": "Chapter 1 • Introduction to Artificial Intelligence",
        "short_title": "Introduction to AI",
        "description": "Explore what AI is, its foundations, approaches, and effects on society.",
    },
    {
        "key": "chapter-2",
        "slug": "chapter_02_intelligent_agents",
        "file": "lectures/02_Intelligent_Agents/CMP342_Chapter2_Intelligent_Agents.pptx",
        "title": "Chapter 2 • Intelligent Agents",
        "short_title": "Intelligent Agents",
        "description": "Build, break and compare agents in six interactive simulations, with checkpoints and two 90-minute labs.",
    },
    {
        "key": "chapter-3",
        "slug": "chapter_03_problem_solving_and_search",
        "file": "lectures/03_Problem_Solving_and_Search/CMP342_Chapter3_Problem_Solving_and_Search.pptx",
        "title": "Chapter 3 • Problem Solving and Search Algorithms",
        "short_title": "Problem Solving and Search",
        "description": "Search maps, puzzles and timetables in seventeen simulations, and play tic-tac-toe and Bagh-Chal against minimax.",
    },
    {
        "key": "chapter-4",
        "slug": "chapter_04_knowledge_representation_and_reasoning",
        "file": "lectures/04_Knowledge_Representation_and_Reasoning/CMP342_Chapter4_Knowledge_Representation_and_Reasoning.pptx",
        "title": "Chapter 4 • Knowledge Representation and Reasoning",
        "short_title": "Knowledge and Reasoning",
        "description": "Prove, doubt and draw knowledge in ten interactive simulations: logic, resolution, Bayesian networks, frames and ontologies.",
    },
    {
        "key": "chapter-5",
        "slug": "chapter_05_expert_systems",
        "file": "lectures/05_Expert_Systems/CMP342_Chapter5_Expert_Systems.pptx",
        "title": "Chapter 5 • Expert Systems",
        "short_title": "Expert Systems",
        "description": "Build DocByte, NCIT's help-desk expert system, across 6 interactive experiments: MYCIN CFs, architecture X-ray, 5 representations, forward/backward chaining & CBR.",
    },
    {
        "key": "chapter-6",
        "slug": "chapter_06_artificial_neural_networks",
        "file": "lectures/06_Artificial_Neural_Networks/CMP342_Chapter6_Artificial_Neural_Networks.pptx",
        "title": "Chapter 6 • Artificial Neural Networks",
        "short_title": "Artificial Neural Networks",
        "description": "Adjust inputs and weights to see a neuron's weighted sum and activation.",
    },
    {
        "key": "chapter-7",
        "slug": "chapter_07_deep_learning",
        "file": "lectures/07_Deep_Learning/CMP342_Chapter7_Deep_Learning.pptx",
        "title": "Chapter 7 • Deep Learning",
        "short_title": "Deep Learning",
        "description": "Compare how CNNs process images and recurrent networks process sequences.",
    },
]
ACTIVE_DECKS = DECKS
AGENT_CASES = [
    {
        "name": "Software test assistant",
        "category": "Software engineering",
        "scenario": "A developer asks an assistant to suggest tests for a small feature.",
        "percepts": "Task description, selected code context, existing tests, and test failures.",
        "decision": "Choose relevant edge cases and draft candidate tests.",
        "actions": "Present test suggestions for the developer to review and run.",
        "human_check": "The developer checks requirements, runs the tests, and owns the final change.",
        "roles": ["Test planner", "Case designer", "Test runner"],
        "world": "Repository · test suite",
        "world_type": "software",
        "signals": ["Ticket: password-reset expiry", "Code: auth service", "Tests: 18 pass · 1 fail"],
        "goal": "Draft edge-case tests that satisfy the feature requirement.",
        "measure": "Required cases covered · tests pass",
        "tool": "Isolated test runner",
        "result": "Suggestions only · developer reviews before commit.",
        "steps": ["Task arrives", "Read bounded context", "Suggest test cases", "Developer verifies"],
    },
    {
        "name": "CI failure triage",
        "category": "Software engineering",
        "scenario": "An agent summarizes a failed build and helps a team decide what to inspect next.",
        "percepts": "Build status, test reports, error summaries, and approved change metadata.",
        "decision": "Group related failures and suggest a likely area to investigate.",
        "actions": "Create a summary or route the report to an engineer; it does not deploy a fix.",
        "human_check": "An engineer inspects the evidence and decides whether a change is needed.",
        "roles": ["Triage lead", "Log analyst", "Change matcher"],
        "world": "Build logs · CI reports",
        "world_type": "software",
        "signals": ["CI: 7 failures", "Logs: timeout · fixture", "Changes: 3 files"],
        "goal": "Explain the build failure and route useful evidence.",
        "measure": "Evidence-linked summary · engineer confirms",
        "tool": "Log search · test report",
        "result": "Summary to engineer · no automatic deploy.",
        "steps": ["Build fails", "Collect reports", "Group symptoms", "Engineer investigates"],
    },
    {
        "name": "Navigation agent",
        "category": "Mobility",
        "scenario": "A route planner updates a trip when location or road conditions change.",
        "percepts": "Current location, destination, map data, and available traffic updates.",
        "decision": "Compare candidate routes against the chosen travel-time or distance measure.",
        "actions": "Recommend a route or recalculate it after a relevant update.",
        "human_check": "The traveler can reject a route and must follow road signs and local conditions.",
        "roles": ["Route planner", "Traffic analyst", "Safety checker"],
        "world": "Map · traffic feed",
        "world_type": "map",
        "signals": ["GPS: campus gate", "Road: closure alert", "ETA: changing"],
        "goal": "Reach the destination safely and efficiently.",
        "measure": "Safe route · within travel-time constraint",
        "tool": "Map · route update",
        "result": "Route recommended · traveler can reject it.",
        "steps": ["Read location", "Compare routes", "Recommend path", "Replan if changed"],
    },
    {
        "name": "Campus delivery robot",
        "category": "Robotics",
        "scenario": "A small robot carries a library item through shared hallways.",
        "percepts": "Position estimate, nearby obstacles, destination, and battery level.",
        "decision": "Choose a safe next move toward the delivery goal.",
        "actions": "Move, turn, wait, stop, or notify a person when blocked.",
        "human_check": "A supervisor handles blocked routes and verifies safe operation around people.",
        "roles": ["Mission planner", "Perception agent", "Motion controller"],
        "world": "Hallway · sensors · motors",
        "world_type": "robot",
        "signals": ["Pose: hallway 2", "Obstacle: 1.4 m", "Battery: 68%"],
        "goal": "Deliver the item without unsafe contact.",
        "measure": "Correct item delivered · no collision",
        "tool": "Drive motors · emergency stop",
        "result": "Pause and escalate around people or blocked paths.",
        "steps": ["Sense hallway", "Choose next move", "Move or stop", "Escalate if blocked"],
    },
    {
        "name": "Smart irrigation agent",
        "category": "Agriculture",
        "scenario": "A controller decides whether a garden zone needs watering.",
        "percepts": "Soil moisture, recent rainfall, forecast, and water restrictions.",
        "decision": "Estimate whether watering now supports the target while respecting constraints.",
        "actions": "Open a valve for a bounded interval, wait, and sample again.",
        "human_check": "A grower sets limits and checks sensor faults, crop needs, and water use.",
        "roles": ["Water planner", "Sensor analyst", "Constraint checker"],
        "world": "Soil probes · forecast · valves",
        "world_type": "irrigation",
        "signals": ["Moisture: 24%", "Rain: likely", "Limit: 10 L"],
        "goal": "Maintain the soil range while conserving water.",
        "measure": "Moisture target met · water cap respected",
        "tool": "Zone valve · timed pulse",
        "result": "Re-sample before deciding whether to water again.",
        "steps": ["Read soil sensor", "Check conditions", "Water a zone", "Measure again"],
    },
    {
        "name": "Vacuum cleaner agent",
        "category": "Classic teaching example",
        "scenario": "A small cleaner moves between two rooms and cleans when its local sensor detects dirt.",
        "percepts": "Current room, dirt signal, and optionally battery or obstacle information.",
        "decision": "Clean the current room or move according to its policy and available memory.",
        "actions": "Clean, move, pause, or return to charge.",
        "human_check": "A person sets boundaries and handles hazards or a missed area.",
        "roles": ["Room planner", "Dirt detector", "Cleaning controller"],
        "world": "Room sensors · wheels · brush",
        "world_type": "vacuum",
        "signals": ["Room: B", "Dirt: detected", "Battery: 42%"],
        "goal": "Clean reachable areas without collisions.",
        "measure": "Area coverage · no collisions · reserve battery",
        "tool": "Brush · wheel motors",
        "result": "Stop, dock, or request help when a hazard is detected.",
        "steps": ["Sense current room", "Choose clean or move", "Act", "Check room state"],
    },
]


def shape_font_size(shape):
    sizes = []
    if shape.has_text_frame:
        for paragraph in shape.text_frame.paragraphs:
            for run in paragraph.runs:
                if run.font.size is not None:
                    sizes.append(run.font.size.pt)
    return max(sizes, default=0)


def slide_blocks(slide):
    blocks = []
    for shape in slide.shapes:
        if shape.has_table:
            rows = [
                [cell.text.strip() for cell in row.cells]
                for row in shape.table.rows
            ]
            if any(any(cell for cell in row) for row in rows):
                blocks.append({"kind": "table", "rows": rows, "font_size": 0})
        elif shape.has_text_frame:
            lines = [
                paragraph.text.strip()
                for paragraph in shape.text_frame.paragraphs
                if paragraph.text.strip()
            ]
            font_size = shape_font_size(shape)
            if (
                lines
                and font_size > 8
                and not all(line.isdigit() for line in lines)
                and not any(line.startswith("NCIT • BE SOFTWARE ENGINEERING") for line in lines)
            ):
                blocks.append(
                    {"kind": "text", "lines": lines, "font_size": font_size}
                )
    return blocks


def block_text(block):
    if block["kind"] == "table":
        return " | ".join(
            " • ".join(cell for cell in row if cell)
            for row in block["rows"]
            if any(row)
        )
    return " ".join(block["lines"])


def slide_title(blocks):
    text_blocks = [
        (index, block)
        for index, block in enumerate(blocks)
        if block["kind"] == "text"
    ]
    if not text_blocks:
        return "Untitled slide", None
    title_index, title_block = max(
        text_blocks,
        key=lambda item: (item[1]["font_size"], -item[0]),
    )
    return " ".join(title_block["lines"]), title_index


def curate_slide_sources(slides, chapter):
    sources = []
    chapter0_titles = (
        "artificial intelligence and neural network",
        "cmp 342 at a glance",
        "what the course is designed to develop",
        "seven chapters",
        "how learning activities are organized",
        "prescribed practical work",
        "assessment and student responsibilities",
        "ai era: what is changing",
        "careers in the ai era",
        "working with ai: a software-engineering story",
    )
    remove_reading_lines = (
        "official scope:",
        "current department instructions",
        "outside this chapter's stated scope",
        "pokhara university, faculty",
        "official course outline",
        "next: chapter",
    )

    for blocks in slides:
        title, _ = slide_title(blocks)
        normalized_title = " ".join(title.lower().split())
        if chapter["key"] == "chapter-0" and not any(
            phrase in normalized_title for phrase in chapter0_titles
        ):
            continue

        if chapter["key"] == "chapter-0" and normalized_title.startswith(
            "artificial intelligence and neural network"
        ):
            remove_cover_lines = (
                "pokhara university • faculty",
                "be software engineering • ncit",
                "ashok gaire | lecturer",
                "90-minute introductory session",
            )
            for block in blocks:
                if block["kind"] == "text":
                    block["lines"] = [
                        line
                        for line in block["lines"]
                        if not any(
                            term in " ".join(line.lower().split())
                            for term in remove_cover_lines
                        )
                    ]

        title_override = None
        if "syllabus alignment" in title.lower():
            title_override = "Further reading"
            for block in blocks:
                if block["kind"] == "text":
                    block["lines"] = [
                        line
                        for line in block["lines"]
                        if not any(
                            term in " ".join(line.lower().split())
                            for term in remove_reading_lines
                        )
                    ]
            blocks = [
                block
                for block in blocks
                if block["kind"] != "text" or block["lines"]
            ]
        if chapter["key"] == "chapter-0":
            if normalized_title.startswith("seven chapters"):
                title_override = "Course outline • Seven chapters and 45 lecture hours"
            elif normalized_title.startswith("how learning activities are organized"):
                title_override = "What to expect • How learning happens"
            if normalized_title.startswith("ai era:"):
                for block in blocks:
                    if block["kind"] == "text":
                        block["lines"] = [
                            line.replace(
                                "agents can combine tools to pursue bounded goals",
                                "integrated AI tools can assist with several connected tasks",
                            )
                            for line in block["lines"]
                        ]

        sources.append({"blocks": blocks, "title": title_override or title})

    return sources


def talking_points(blocks, title_index):
    points = []
    for index, block in enumerate(blocks):
        if index == title_index or block["font_size"] <= 8:
            continue
        text = " ".join(block_text(block).split())
        if text and len(text) >= 30 and not text.isupper():
            points.append(text[:360])
        if len(points) == 4:
            break
    return points


def spoken_slide_content(blocks, title_index):
    content = []
    for index, block in enumerate(blocks):
        if index == title_index:
            continue
        if block["kind"] == "table":
            if not block["rows"]:
                continue
            headers, *rows = block["rows"]
            for row in rows:
                details = [
                    f"{header}: {value}"
                    for header, value in zip(headers, row)
                    if header and value
                ]
                if details:
                    content.append("; ".join(details))
            continue

        section = ""
        for line in block["lines"]:
            text = " ".join(line.split()).lstrip("•-▪ ").strip()
            if (
                not text
                or re.match(r"^(UNIT \d|COURSE ORIENTATION|CMP 342)", text, re.I)
            ):
                continue
            if len(text) < 70 and text.isupper():
                section = text.title()
                continue
            if section:
                text = f"{section}: {text}"
                section = ""
            content.append(text)

    return " ".join(dict.fromkeys(content))


def spoken_instruction(point):
    text = re.sub(r"^[•▪-]\s*", "", point).strip()
    substitutions = (
        (
            r"^Elicit assumptions from students before revealing or explaining the example",
            "Before I reveal the example, tell me what assumptions you would make",
        ),
        (r"^Let the class identify\b", "Let's identify"),
        (r"^Let the class\b", "Let's"),
        (
            r"^Ask students to predict what will happen before changing a control",
            "Before changing a control, predict what you think will happen",
        ),
        (
            r"^Work from task assumptions and PEAS before writing either policy",
            "Before writing either policy, let's define the task assumptions and PEAS",
        ),
        (
            r"^Invite students to identify\b",
            "Take a moment to identify",
        ),
        (r"^Ask students to predict\b", "Before we begin, let's predict"),
        (r"^Ask students to\b", "Let's consider how we would"),
        (r"^Ask the class to\b", "Tell me how you would"),
        (r"^Emphasize that\b", "Notice that"),
        (r"^Point out that\b", "Notice that"),
        (r"^Explain that\b", "The key point is that"),
        (r"^Clarify that\b", "Remember that"),
        (r"^Keep\b", "Remember"),
        (r"^Invite students to\b", "Let's"),
        (r"^Elicit\b", "Before I explain, tell me"),
        (r"^Identify\b", "Let's identify"),
        (r"^Name\b", "Let's name"),
        (r"^Change\b", "Let's change"),
        (r"^Choose\b", "Let's choose"),
        (r"^Connect\b", "Let's connect"),
        (r"^Discuss\b", "Let's discuss"),
        (r"^Switch\b", "Let's switch"),
        (r"^Read\b", "Let's read"),
        (r"^Write\b", "Let's write"),
        (r"^Trace\b", "Let's trace"),
        (r"^Separate\b", "Let's separate"),
        (r"^Compare\b", "Let's compare"),
        (r"^Build\b", "Let's build"),
        (r"^Work\b", "Let's work"),
        (r"^Use\b", "Let's use"),
        (r"^Start\b", "Let's start"),
        (r"^Run\b", "Now let's run"),
        (r"^Reset and run\b", "Let's reset and run"),
    )
    for pattern, replacement in substitutions:
        if re.search(pattern, text, re.I):
            text = re.sub(pattern, replacement, text, count=1, flags=re.I)
            break
    return text


def presenter_script(title, note, content):
    spoken_title = re.sub(r"\s*[•·]\s*", ": ", title).rstrip(".?! ")
    if title == "Artificial Intelligence and Neural Network":
        return (
            "Welcome to CMP 342. In this first lecture, we will build a practical "
            "starting point for studying artificial intelligence. We will begin by "
            "watching an agent make decisions in a lunar-landing challenge, then use "
            "that example to ask what intelligence means and how AI systems are built. "
            "We will connect the ideas to everyday applications, discuss how AI is "
            "changing work, and consider how people can use these tools while remaining "
            "responsible for the result. You do not need to memorize every term today; "
            "focus on asking what a system observes, what it can do, and how we know "
            "whether it is helping."
        )

    if content:
        explanation = content
    else:
        explanation = " ".join(spoken_instruction(point) for point in note["teaching"])
    prompt = note["prompt"].rstrip(".?")
    seed = sum(ord(character) for character in title)
    openers = (
        "Let’s turn to",
        "Here’s the next idea:",
        "Let’s work through",
        "Now consider",
        "Our focus now is",
    )
    pauses = (
        "Let’s test our understanding:",
        "Before we move on, consider this:",
        "Pause here and think about this question:",
        "Here’s a question for the room:",
        "Let me check our understanding:",
    )
    closings = (
        "Let’s carry that idea into the next part.",
        "Keep that answer in mind as we continue.",
        "We’ll build on that point in the next section.",
        "Hold on to that example as we move forward.",
        "That distinction will help us with the next topic.",
    )
    script = (
        f"{openers[seed % len(openers)]} {spoken_title}. {explanation} "
        f"{pauses[seed % len(pauses)]} {prompt}? "
        f"{closings[seed % len(closings)]}"
    )
    return " ".join(script.split())


def lecturer_note(deck_title, index, titles, points):
    current = titles[index]
    previous = titles[index - 1] if index > 0 else None
    following = titles[index + 1] if index + 1 < len(titles) else None

    if previous:
        opening = (
            f"Link from “{previous}”: recall its main idea, then explain why "
            f"“{current}” is the next step in {deck_title}."
        )
    else:
        opening = (
            f"Open {deck_title} by framing “{current}” as the starting point "
            "for the learning journey."
        )

    teaching = points or [
        "State the purpose of this slide in your own words.",
        "Connect the visual or heading to a concrete example familiar to the class.",
    ]
    bridge = (
        f"Bridge to “{following}” by asking what idea or evidence learners will need next."
        if following
        else "Close the chapter by summarizing its through-line and inviting one takeaway."
    )
    if "Chapter 0" in deck_title:
        board = (
            "Draw three columns: Task | AI can assist with | Human check. Use one "
            "familiar example and keep the task, not the whole job, as the unit of analysis."
        )
        prompt = (
            "Which part of the task could AI assist with, what should a person verify, "
            "and who remains accountable for the outcome?"
        )
        if "career" in current.lower():
            board = (
                "Make three columns: Build AI | Apply AI in a domain | Evaluate/govern AI. "
                "Ask students to place one skill and one job example in each."
            )
            prompt = (
                "Which pathway matches your interests, and which durable skill would "
                "you strengthen first?"
            )
        elif "ai era" in current.lower():
            board = (
                "Write: task → AI assistance → changed workflow → human responsibility. "
                "Use one task instead of making claims about an entire occupation."
            )
            prompt = (
                "Which part of this workflow may change, and what should remain under "
                "human judgment?"
            )
        elif "working with ai" in current.lower() or "human–ai" in current.lower():
            board = (
                "Trace: define the requirement → request a bounded draft → verify with "
                "tests/evidence → accept, edit, or reject."
            )
            prompt = (
                "At which step is human review essential, and what evidence should "
                "the team require before accepting the result?"
            )
    else:
        board = (
            "Write a small trace table: time | location/state | percept | action | "
            "result. Use the two-room example before generalizing to a real agent."
        )
        prompt = (
            "What information did the agent have at this moment, which action did it "
            "choose, and how would its performance measure judge that choice?"
        )
        if "peas" in current.lower() or "delivery robot" in current.lower():
            board = (
                "Draw a four-row PEAS table for the hypothetical campus robot. Ask "
                "the class to justify each sensor and performance measure."
            )
            prompt = (
                "Which relevant state can the robot not observe directly, and how "
                "does that affect its agent design?"
            )
        elif "agent program" in current.lower() or "types of agent" in current.lower():
            board = (
                "Compare two columns: current percept only | percept plus internal "
                "state. Trace what each policy does when it revisits a clean room."
            )
            prompt = (
                "What memory or model would change the agent's next action, and what "
                "would it cost to maintain?"
            )
    return {
        "opening": opening,
        "teaching": teaching,
        "board": board,
        "prompt": prompt,
        "bridge": bridge,
    }


def render_block(block):
    if block["kind"] == "table":
        if not block["rows"]:
            return ""
        header, *body = block["rows"]
        header_html = "".join(f"<th>{escape(cell)}</th>" for cell in header)
        rows_html = "".join(
            "<tr>" + "".join(f"<td>{escape(cell)}</td>" for cell in row) + "</tr>"
            for row in body
        )
        return (
            '<div class="table-wrap"><table><thead><tr>'
            f"{header_html}</tr></thead><tbody>{rows_html}</tbody></table></div>"
        )

    lines = block["lines"]
    if len(lines) > 1 and all(line.lstrip().startswith(("•", "-", "▪")) for line in lines):
        items = "".join(f"<li>{escape(line.lstrip('•-▪ '))}</li>" for line in lines)
        return f"<ul>{items}</ul>"

    rendered = []
    for line in lines:
        if len(line) < 70 and line.isupper():
            rendered.append(f'<h3 class="eyebrow">{escape(line)}</h3>')
        else:
            rendered.append(f"<p>{escape(line)}</p>")
    return "".join(rendered)


def lunar_lander_content():
    return """
<div class="demo lander-demo" data-demo="lander">
  <p class="demo-intro">Watch the controller read the lander state, choose a control action, change the spacecraft's motion, then sense the new state. Compare an automated guided policy, hands-on manual thrusters, and a no-thrust coast. This uses a simplified 2D physics model, not full spacecraft dynamics or a trained flight controller.</p>
  <div class="lander-controls">
    <label for="lander-policy">Control policy
      <select id="lander-policy" data-lander-policy><option value="guided">Guided landing</option><option value="manual">Manual pilot</option><option value="coast">Coast (no thrust)</option></select>
    </label>
    <button class="button-primary" data-lander-action="run">▶ Run mission</button>
    <button data-lander-action="step">Step one cycle</button>
    <button data-lander-action="reset">Reset</button>
    <span class="lander-status" data-lander-status aria-live="polite">Ready for launch</span>
  </div>
  <div class="lander-manual-controls" data-manual-controls hidden>
    <span>Manual thrusters</span>
    <button type="button" aria-pressed="false" data-manual-action="left">◀ Translate left</button>
    <button type="button" aria-pressed="false" data-manual-action="retro">▼ Retro-thrust</button>
    <button type="button" aria-pressed="false" data-manual-action="right">Translate right ▶</button>
    <button type="button" data-manual-action="clear">Clear controls</button>
    <small>Toggle commands, then step or run. Selected thrusters stay active until toggled off.</small>
  </div>
  <div class="lander-world">
    <svg class="lander-svg" viewBox="0 0 640 340" role="img" aria-labelledby="lander-title lander-description">
      <title id="lander-title">Lunar lander control simulation</title>
      <desc id="lander-description">A module descends toward a landing pad while a selected control policy or pilot adjusts horizontal position and vertical speed.</desc>
      <rect width="640" height="340" rx="12" fill="#10233a"/>
      <g class="lander-stars" fill="#dbe8f5"><circle cx="60" cy="48" r="2"/><circle cx="140" cy="83" r="1.5"/><circle cx="226" cy="40" r="1.5"/><circle cx="382" cy="68" r="2"/><circle cx="478" cy="36" r="1.5"/><circle cx="565" cy="86" r="2"/></g>
      <path d="M0 271 Q70 260 132 271 T258 270 L278 266 L288 270 L352 270 L364 265 L378 270 Q462 261 520 271 T640 267 V340 H0 Z" fill="#b9c3cf"/>
      <path d="M270 270 L279 258 H361 L370 270" fill="none" stroke="#f3c86d" stroke-width="4"/>
      <path d="M286 271 V280 M354 271 V280" stroke="#f3c86d" stroke-width="3"/>
      <text x="320" y="302" text-anchor="middle" fill="#34495f" font-size="12" font-weight="800" letter-spacing="2">LANDING ZONE</text>
      <g class="lander-body" data-lander-body transform="translate(220 80)">
        <path class="lander-side-flame left-side-flame" data-lander-side-flame="left" d="M-17 -2 L-31 2 L-17 7 Z"/>
        <path class="lander-side-flame right-side-flame" data-lander-side-flame="right" d="M17 -2 L31 2 L17 7 Z"/>
        <path class="lander-flame" data-lander-flame d="M-8 16 L0 42 L8 16 Z"/>
        <path d="M-17 16 L-13 -16 Q0 -28 13 -16 L17 16 Z" fill="#f3c86d" stroke="#293f59" stroke-width="3"/>
        <circle cx="0" cy="-7" r="7" fill="#7cc9d4" stroke="#293f59" stroke-width="3"/>
        <path d="M-12 13 L-25 29 M12 13 L25 29 M-25 29 H-12 M25 29 H12" fill="none" stroke="#293f59" stroke-width="4" stroke-linecap="round"/>
      </g>
      <circle class="lander-beacon" data-lander-beacon cx="320" cy="244" r="10"/>
      <text data-lander-mode-label x="22" y="28" fill="#dbe8f5" font-size="12" letter-spacing="1.5">MISSION SIMULATION · GUIDED DESCENT</text>
    </svg>
  </div>
  <div class="lander-flow" data-lander-flow data-phase="idle">
    <svg class="lander-flow-svg" viewBox="0 0 1000 300" role="img" aria-labelledby="lander-flow-title lander-flow-description">
      <title id="lander-flow-title">Lunar lander control cycle</title>
      <desc id="lander-flow-description">Sensors measure altitude, drift, speed and fuel. The selected policy or pilot applies an action, thrusters change the lander's motion, and the environment returns a new state to the sensors.</desc>
      <defs><marker id="lander-flow-arrow" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#8095a8"/></marker></defs>
      <path class="lander-flow-link" data-flow-link="sensor-agent" d="M164 95 C205 50 259 50 305 95" marker-end="url(#lander-flow-arrow)"/>
      <path class="lander-flow-link" data-flow-link="agent-thruster" d="M434 95 C475 50 529 50 575 95" marker-end="url(#lander-flow-arrow)"/>
      <path class="lander-flow-link" data-flow-link="thruster-world" d="M704 95 C744 50 781 50 824 95" marker-end="url(#lander-flow-arrow)"/>
      <path class="lander-flow-link lander-feedback-link" data-flow-link="world-sensor" d="M880 153 C880 265 100 265 100 153" marker-end="url(#lander-flow-arrow)"/>
      <g class="lander-flow-node" data-flow-node="perceive">
        <circle class="lander-flow-orb sensor-orb" cx="100" cy="95" r="60"/>
        <path class="sensor-gauge" d="M76 104 A25 25 0 0 1 124 104"/>
        <path class="sensor-ticks" d="M80 91 L75 88 M87 83 L84 78 M100 80 V74 M113 83 L116 78 M120 91 L125 88"/>
        <path class="sensor-needle" d="M100 102 L115 87"/><circle class="sensor-hub" cx="100" cy="102" r="5"/>
        <path class="sensor-sweep" d="M66 112 Q100 132 134 112"/>
        <text class="lander-flow-label" x="100" y="174">PERCEPTS</text>
        <text class="lander-flow-value" x="100" y="195" data-lander-flow-percepts>Read altitude, drift, speed, fuel</text>
      </g>
      <g class="lander-flow-node" data-flow-node="decide">
        <circle class="lander-flow-orb controller-orb" cx="370" cy="95" r="60"/>
        <path class="controller-wire" d="M340 79 L365 94 L399 77 M340 111 L365 96 L399 113 M365 94 L399 95"/>
        <circle class="controller-input" cx="340" cy="79" r="6"/><circle class="controller-input" cx="340" cy="111" r="6"/>
        <circle class="controller-neuron" cx="370" cy="95" r="10"/>
        <circle class="controller-output" cx="400" cy="77" r="6"/><circle class="controller-output" cx="400" cy="95" r="6"/><circle class="controller-output" cx="400" cy="113" r="6"/>
        <text class="lander-flow-label" x="370" y="174" data-lander-controller-label>FLIGHT AGENT</text>
        <text class="lander-flow-value" x="370" y="195" data-lander-flow-decision>Compare state with landing limits</text>
      </g>
      <g class="lander-flow-node" data-flow-node="act">
        <circle class="lander-flow-orb thruster-orb" cx="640" cy="95" r="60"/>
        <path class="thruster-craft" d="M640 56 L658 82 L653 111 L627 111 L622 82 Z"/>
        <circle class="thruster-window" cx="640" cy="79" r="6"/>
        <path class="thruster-wing" d="M627 91 L609 108 M653 91 L671 108 M627 111 H653"/>
        <path class="thruster-flame side-flame" d="M624 98 L613 92 L619 105"/>
        <path class="thruster-flame retro-flame" d="M634 113 L640 130 L646 113"/>
        <text class="lander-flow-label" x="640" y="174">ACTUATORS</text>
        <text class="lander-flow-value" x="640" y="195" data-lander-flow-action>Correct drift · adjust descent</text>
      </g>
      <g class="lander-flow-node" data-flow-node="feedback">
        <path class="environment-ridge" d="M837 126 Q855 116 873 126 T909 126"/>
        <path class="environment-pad" d="M858 126 H902 M864 126 V133 M896 126 V133"/>
        <circle class="environment-marker" cx="880" cy="102" r="8"/>
        <path class="environment-beam" d="M880 112 V125"/>
        <text class="lander-flow-label" x="880" y="174">LUNAR SURFACE</text>
        <text class="lander-flow-value" x="880" y="195">Receives action · returns state</text>
        <text class="lander-feedback-label" x="490" y="247">FEEDBACK · <tspan data-lander-flow-outcome>waiting for first action</tspan></text>
      </g>
    </svg>
    <p class="lander-flow-status" data-lander-flow-status aria-live="polite">Cycle ready · sensors are waiting for the first percepts.</p>
  </div>
  <div class="lander-readouts">
    <div><span>ALTITUDE</span><strong><b data-lander-altitude>100</b> m</strong></div>
    <div><span>VERTICAL SPEED</span><strong><b data-lander-speed>0.20</b> m/s</strong></div>
    <div><span>HORIZONTAL SPEED</span><strong><b data-lander-horizontal-speed>0.40</b> m/s</strong></div>
    <div><span>FUEL</span><strong><b data-lander-fuel>100.0</b>%</strong></div>
    <div class="lander-decision"><span>AGENT DECISION</span><strong data-lander-decision>Waiting for first percepts</strong></div>
  </div>
  <p class="lander-takeaway">Ask: what does the agent sense, what can it change, and what counts as a safe landing? Try the no-thrust policy to compare outcomes.</p>
</div>
"""


def agent_showcase_content():
    return """
<div class="demo showcase-demo" data-demo="agent-showcase">
  <p class="demo-intro">The same perceive–decide–act idea appears in different places. Select a mission to see what the agent observes and what action changes its world.</p>
  <div class="showcase-tabs" role="tablist" aria-label="Agent missions">
    <button class="selected" role="tab" aria-selected="true" data-showcase="software">Software quality</button>
    <button role="tab" aria-selected="false" data-showcase="navigation">Navigation</button>
    <button role="tab" aria-selected="false" data-showcase="irrigation">Smart irrigation</button>
  </div>
  <div class="showcase-scenes">
    <div class="showcase-scene active" data-showcase-scene="software">
      <svg viewBox="0 0 760 260" role="img" aria-label="A software assistant routes a code task through tests for a developer">
        <defs><marker id="showcase-arrow" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#72889e"/></marker></defs>
        <path class="showcase-link" d="M130 130 H285 M375 130 H520" marker-end="url(#showcase-arrow)"/>
        <circle class="showcase-person" cx="90" cy="130" r="38"/><text class="showcase-symbol" x="90" y="139">U</text><text class="showcase-label" x="90" y="194">Developer request</text>
        <circle class="showcase-agent" cx="330" cy="130" r="46"/><text class="showcase-symbol" x="330" y="138">AI</text><text class="showcase-label" x="330" y="194">Test assistant</text>
        <rect class="showcase-screen" x="540" y="85" width="92" height="74" rx="8"/><path class="showcase-code" d="M556 105 H616 M556 120 H604 M556 135 H610"/><circle class="showcase-check" cx="644" cy="137" r="21"/><path class="showcase-checkmark" d="M635 137 L642 144 L654 129"/><text class="showcase-label" x="598" y="194">Tests · human review</text>
        <circle class="showcase-packet" r="7" cy="130"><animate attributeName="cx" values="130;285;375;520" dur="3.5s" repeatCount="indefinite"/></circle>
      </svg>
    </div>
    <div class="showcase-scene" data-showcase-scene="navigation">
      <svg viewBox="0 0 760 260" role="img" aria-label="A navigation agent selects a route using map and traffic information">
        <path class="map-road" d="M40 80 H720 M40 130 H720 M40 180 H720 M130 35 V225 M270 35 V225 M410 35 V225 M550 35 V225 M680 35 V225"/>
        <path class="route-line" d="M90 180 C190 180 190 80 300 80 S420 180 520 130 S620 80 680 80"/>
        <circle class="map-pin" cx="90" cy="180" r="11"/><circle class="map-goal" cx="680" cy="80" r="13"/>
        <circle class="showcase-agent" cx="380" cy="130" r="38"/><text class="showcase-symbol" x="380" y="138">AI</text>
        <text class="showcase-label" x="380" y="193">Route planner</text><text class="showcase-label" x="91" y="224">Current location</text><text class="showcase-label" x="680" y="48">Destination</text>
        <circle class="route-marker" r="8"><animateMotion dur="4s" repeatCount="indefinite" path="M90 180 C190 180 190 80 300 80 S420 180 520 130 S620 80 680 80"/></circle>
      </svg>
    </div>
    <div class="showcase-scene" data-showcase-scene="irrigation">
      <svg viewBox="0 0 760 260" role="img" aria-label="A smart irrigation agent reads a soil sensor and controls a watering valve">
        <path class="field-line" d="M70 200 Q180 150 290 200 T510 200 T730 200"/><path class="field-soil" d="M0 206 Q150 178 300 206 T600 206 T760 202 V260 H0 Z"/>
        <path class="plant-stem" d="M150 200 V115 M150 150 Q115 115 102 128 Q120 157 150 158 M150 138 Q181 105 202 118 Q188 147 150 150"/>
        <circle class="sensor-node" cx="270" cy="190" r="20"/><text class="sensor-text" x="270" y="195">%</text>
        <circle class="showcase-agent" cx="430" cy="110" r="42"/><text class="showcase-symbol" x="430" y="118">AI</text><text class="showcase-label" x="430" y="172">Water planner</text>
        <path class="valve" d="M560 170 V205 M542 170 H578 M548 155 L572 185 M572 155 L548 185"/>
        <path class="water-drop drop-one" d="M630 105 C630 105 615 126 615 137 A15 15 0 0 0 645 137 C645 126 630 105 630 105 Z"/>
        <path class="water-drop drop-two" d="M680 125 C680 125 669 141 669 150 A11 11 0 0 0 691 150 C691 141 680 125 680 125 Z"/>
        <text class="showcase-label" x="150" y="235">Soil + plant</text><text class="showcase-label" x="560" y="235">Valve + water</text>
      </svg>
    </div>
  </div>
  <div class="showcase-caption"><strong data-showcase-title>Software quality</strong><p data-showcase-description></p></div>
  <p class="showcase-check"><strong>Human check:</strong> <span data-showcase-check></span></p>
</div>
"""


def neural_network_content():
    return """
<div class="demo network-demo" data-demo="network">
  <p class="demo-intro">Move two input signals and watch them combine through weighted connections. The values in each circle are activations for this tiny teaching network.</p>
  <div class="network-shell">
    <div class="network-controls">
      <label>Input x₁<input type="range" min="0" max="1" step="0.05" value="0.8" data-network-input="x1"><output data-network-input-value="x1">0.80</output></label>
      <label>Input x₂<input type="range" min="0" max="1" step="0.05" value="0.3" data-network-input="x2"><output data-network-input-value="x2">0.30</output></label>
      <button class="button-primary" data-network-action="animate">▶ Animate signal</button>
      <button data-network-action="step">Next layer</button>
      <button data-network-action="reset">Reset inputs</button>
      <p class="network-status" data-network-status aria-live="polite">Ready · adjust an input</p>
    </div>
    <div class="network-visual-scroll"><svg class="network-scene" viewBox="0 0 820 390" role="img" aria-labelledby="network-title network-description">
      <title id="network-title">A two-input, three-hidden-neuron network</title>
      <desc id="network-description">Input values travel through weighted connections to three hidden neurons and combine into one output activation.</desc>
      <g class="network-edges">
        <path class="network-edge" data-connection="x1-h1" d="M170 100 L385 65"/><text class="network-weight" x="270" y="68">+1.2</text>
        <path class="network-edge" data-connection="x1-h2" d="M170 100 L385 190"/><text class="network-weight" x="270" y="135">−0.8</text>
        <path class="network-edge" data-connection="x1-h3" d="M170 100 L385 315"/><text class="network-weight" x="270" y="235">+0.7</text>
        <path class="network-edge" data-connection="x2-h1" d="M170 285 L385 65"/><text class="network-weight" x="270" y="170">+0.6</text>
        <path class="network-edge" data-connection="x2-h2" d="M170 285 L385 190"/><text class="network-weight" x="270" y="236">+1.1</text>
        <path class="network-edge" data-connection="x2-h3" d="M170 285 L385 315"/><text class="network-weight" x="270" y="303">−1.0</text>
        <path class="network-edge" data-connection="h1-y" d="M465 65 L670 190"/><text class="network-weight" x="550" y="105">+1.0</text>
        <path class="network-edge" data-connection="h2-y" d="M465 190 L670 190"/><text class="network-weight" x="550" y="178">−0.75</text>
        <path class="network-edge" data-connection="h3-y" d="M465 315 L670 190"/><text class="network-weight" x="550" y="276">+0.9</text>
      </g>
      <g class="network-node" data-network-node="x1"><circle cx="130" cy="100" r="39"/><text class="network-node-name" x="130" y="94">x₁</text><text class="network-node-value" x="130" y="116" data-network-value="x1">0.80</text></g>
      <g class="network-node" data-network-node="x2"><circle cx="130" cy="285" r="39"/><text class="network-node-name" x="130" y="279">x₂</text><text class="network-node-value" x="130" y="301" data-network-value="x2">0.30</text></g>
      <g class="network-node hidden-neuron" data-network-node="h1"><circle cx="425" cy="65" r="39"/><text class="network-node-name" x="425" y="59">h₁</text><text class="network-node-value" x="425" y="81" data-network-value="h1">0.00</text></g>
      <g class="network-node hidden-neuron" data-network-node="h2"><circle cx="425" cy="190" r="39"/><text class="network-node-name" x="425" y="184">h₂</text><text class="network-node-value" x="425" y="206" data-network-value="h2">0.00</text></g>
      <g class="network-node hidden-neuron" data-network-node="h3"><circle cx="425" cy="315" r="39"/><text class="network-node-name" x="425" y="309">h₃</text><text class="network-node-value" x="425" y="331" data-network-value="h3">0.00</text></g>
      <g class="network-node output-neuron" data-network-node="y"><circle cx="710" cy="190" r="47"/><text class="network-node-name" x="710" y="183">output</text><text class="network-node-value" x="710" y="207" data-network-value="y">0.00</text></g>
      <text class="network-layer-label" x="130" y="365">INPUT</text><text class="network-layer-label" x="425" y="365">HIDDEN LAYER</text><text class="network-layer-label" x="710" y="265">OUTPUT</text>
    </svg></div>
  </div>
  <p class="network-equation">Each neuron applies <strong>σ(weighted sum + bias)</strong>. Lines show learned weights; a brighter node is more active. This small network illustrates the computation, not a complete AI system.</p>
</div>
"""


def agent_gallery_content():
    return """
<div class="demo agent-gallery" data-demo="agent-gallery">
  <p class="demo-intro">Choose a scenario and watch a small agent team move work from a human request through planning, specialist agents, tools or the physical world, and a human check. This is an illustrative architecture, not a diagram of a particular product.</p>
  <p class="demo-takeaway"><strong>Modern-AI connection:</strong> A large language model is a model, not automatically a complete agent. It can provide language or reasoning inside an agent system; the system also needs defined observations, actions, a task objective and boundaries on tool use.</p>
  <nav class="case-list" data-agent-case-list aria-label="Choose an agent scenario"></nav>
  <div class="scene-heading"><div><p class="case-category" data-case-category></p><h3 data-case-name></h3></div><p class="case-scenario" data-case-scenario></p></div>
  <div class="agent-scene-wrap">
    <svg class="agent-scene" viewBox="0 0 1000 390" role="img" aria-labelledby="agent-scene-title agent-scene-description">
      <title id="agent-scene-title">An agent team collaborating with tools and a human</title>
      <desc id="agent-scene-description">A request flows to a coordinator, three specialist agents, tools or the environment, and a human reviewer. Feedback can return to the coordinator.</desc>
      <defs><marker id="agent-arrow" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="#7890a6"/></marker></defs>
      <path class="agent-link" data-agent-link="request" d="M134 190 L246 190" marker-end="url(#agent-arrow)"/>
      <path class="agent-link" data-agent-link="planning" d="M341 163 C395 132 432 102 477 86" marker-end="url(#agent-arrow)"/>
      <path class="agent-link" data-agent-link="planning" d="M352 190 L477 190" marker-end="url(#agent-arrow)"/>
      <path class="agent-link" data-agent-link="planning" d="M341 217 C395 249 432 278 477 294" marker-end="url(#agent-arrow)"/>
      <path class="agent-link" data-agent-link="work" d="M561 85 C627 89 657 133 675 161" marker-end="url(#agent-arrow)"/>
      <path class="agent-link" data-agent-link="work" d="M562 190 L670 190" marker-end="url(#agent-arrow)"/>
      <path class="agent-link" data-agent-link="work" d="M561 295 C627 291 657 247 675 219" marker-end="url(#agent-arrow)"/>
      <path class="agent-link" data-agent-link="review" d="M768 190 L874 190" marker-end="url(#agent-arrow)"/>
      <path class="agent-link feedback-link" data-agent-link="feedback" d="M900 232 C825 365 434 366 316 243" marker-end="url(#agent-arrow)"/>
      <g class="scene-node" data-scene-node="request">
        <circle class="agent-orb request-orb" cx="90" cy="190" r="42"/>
        <circle class="person-head" cx="90" cy="178" r="8"/><path class="person-body" d="M73 205 C74 187 106 187 107 205"/>
        <text class="node-label" x="90" y="250">Human request</text><text class="node-sub" x="90" y="269" data-request-label>Task arrives</text>
      </g>
      <g class="scene-node" data-scene-node="coordinator">
        <circle class="agent-orb coordinator-orb" cx="300" cy="190" r="52"/>
        <path class="agent-spoke" d="M300 190 L300 163 M300 190 L324 204 M300 190 L276 204"/>
        <circle class="agent-core" cx="300" cy="190" r="12"/><circle class="agent-spark" cx="300" cy="157" r="6"/><circle class="agent-spark" cx="329" cy="207" r="6"/><circle class="agent-spark" cx="271" cy="207" r="6"/>
        <text class="node-label" x="300" y="258">Coordinator agent</text><text class="node-sub" x="300" y="277">Plans · routes · tracks</text>
      </g>
      <g class="scene-node" data-scene-node="planner">
        <circle class="agent-orb specialist-orb" cx="520" cy="75" r="40"/>
        <circle class="specialist-icon" cx="520" cy="75" r="15"/><path class="planner-needle" d="M520 61 L525 76 L520 73 L515 89 Z"/>
        <text class="node-label" x="520" y="128" data-role="0">Planner</text>
      </g>
      <g class="scene-node" data-scene-node="specialist">
        <circle class="agent-orb specialist-orb" cx="520" cy="190" r="40"/>
        <path class="specialist-link" d="M508 190 H532 M520 178 V202"/><circle class="specialist-icon" cx="508" cy="190" r="5"/><circle class="specialist-icon" cx="532" cy="190" r="5"/><circle class="specialist-icon" cx="520" cy="178" r="5"/><circle class="specialist-icon" cx="520" cy="202" r="5"/>
        <text class="node-label" x="520" y="244" data-role="1">Specialist</text>
      </g>
      <g class="scene-node" data-scene-node="verifier">
        <circle class="agent-orb specialist-orb" cx="520" cy="305" r="40"/>
        <path class="verifier-shield" d="M520 284 L536 290 V302 Q534 315 520 323 Q506 315 504 302 V290 Z"/><path class="verifier-check" d="M512 302 L518 308 L529 296"/>
        <text class="node-label" x="520" y="359" data-role="2">Verifier</text>
      </g>
      <g class="scene-node" data-scene-node="world">
        <circle class="agent-orb world-orb" cx="720" cy="190" r="48"/>
        <g class="world-icon active" data-world-visual="software"><path class="tool-glyph" d="M703 176 H737 V203 H703 Z M709 185 L715 190 L709 195 M719 195 H730"/></g>
        <g class="world-icon" data-world-visual="map"><path class="tool-glyph" d="M702 179 L714 175 L727 180 L738 176 V201 L726 205 L714 200 L702 204 Z M714 175 V200 M727 180 V205"/><circle class="world-pin" cx="720" cy="188" r="4"/></g>
        <g class="world-icon" data-world-visual="robot"><circle class="world-pin" cx="720" cy="190" r="5"/><path class="tool-glyph" d="M720 185 V174 M712 202 H728 M710 182 Q698 190 710 198 M730 182 Q742 190 730 198 M706 177 Q688 190 706 204 M734 177 Q752 190 734 204"/></g>
        <g class="world-icon" data-world-visual="irrigation"><path class="tool-glyph" d="M720 204 V185 M720 192 Q706 177 704 185 Q708 194 720 196 M720 188 Q732 173 738 180 Q733 190 720 192"/><path class="world-drop" d="M720 165 C720 165 714 173 714 177 A6 6 0 0 0 726 177 C726 173 720 165 720 165 Z"/></g>
        <g class="world-icon" data-world-visual="vacuum"><path class="tool-glyph" d="M703 194 H729 Q736 194 736 188 V182 H725 V188 H709 V182 H703 Z M708 197 V202 M716 197 V202 M724 197 V202"/><circle class="world-dust" cx="738" cy="177" r="3"/><circle class="world-dust" cx="700" cy="178" r="2"/></g>
        <text class="node-label" x="720" y="254">Tools / world</text><text class="node-sub" x="720" y="273" data-case-world>Environment</text>
      </g>
      <g class="scene-node" data-scene-node="review">
        <circle class="agent-orb review-orb" cx="918" cy="190" r="42"/>
        <circle class="person-head" cx="918" cy="178" r="8"/><path class="person-body" d="M901 205 C902 187 934 187 935 205"/>
        <path class="review-check" d="M907 218 L915 226 L930 210"/>
        <text class="node-label" x="918" y="250">Human review</text><text class="node-sub" x="918" y="269">Approve · edit · stop</text>
      </g>
    </svg>
  </div>
  <div class="agent-console">
    <section class="console-percepts" data-console-panel="percepts">
      <div class="console-heading"><span class="console-signal"></span><strong>LIVE PERCEPTS</strong><small>input stream</small></div>
      <div class="sensor-chips" data-sensor-chips></div>
    </section>
    <section class="console-goal" data-console-panel="goal">
      <div class="console-heading"><strong>GOAL / PERFORMANCE</strong><small>what counts as success?</small></div>
      <p data-case-goal></p>
      <small class="measure-label">MEASURE · <span data-case-measure></span></small>
    </section>
    <section class="console-tool" data-console-panel="tool">
      <div class="console-heading"><strong>TOOL / ACTUATOR</strong><small>what can it change?</small></div>
      <p><b data-case-tool></b></p>
      <small data-case-result></small>
    </section>
    <section class="console-approval" data-console-panel="approval">
      <div class="console-heading"><strong>HUMAN GATE</strong><small>review before impact</small></div>
      <p data-case-human-check></p>
    </section>
  </div>
  <div class="scene-controls">
    <button class="button-primary" data-case-action="play">▶ Play team flow</button>
    <button data-case-action="step">Next event</button>
    <button data-case-action="reset">Reset</button>
    <span class="scene-status" data-case-status aria-live="polite">Ready</span>
  </div>
  <div class="scene-caption" aria-live="polite"><strong data-scene-phase>Request arrives</strong><p data-scene-detail></p></div>
</div>
"""


def interactive_content(deck_key):
    if deck_key == "chapter-0":
        return (
            "Interactive story • Human + AI workflow",
            """
<div class="demo" data-demo="workflow">
  <p class="demo-intro">Move through a small software task. Notice how the human role changes at each step while accountability stays with the team.</p>
  <div class="step-tabs">
    <button data-flow-step="0">1 · Frame</button><button data-flow-step="1">2 · Draft</button>
    <button data-flow-step="2">3 · Verify</button><button data-flow-step="3">4 · Decide</button>
  </div>
  <div class="flow-card" data-flow-card aria-live="polite"></div>
  <div class="flow-progress"><span data-flow-progress></span></div>
</div>
""",
        )
    if deck_key == "chapter-1":
        return (
            "Interactive lens • Four approaches to AI",
            """
<div class="demo" data-demo="approaches">
  <p class="demo-intro">Select a lens. The same application can be examined with different questions.</p>
  <div class="approach-tabs">
    <button data-lens="act-humanly">Acting humanly</button><button data-lens="think-humanly">Thinking humanly</button>
    <button data-lens="think-rationally">Thinking rationally</button><button data-lens="act-rationally">Acting rationally</button>
  </div>
  <div class="flow-card" data-lens-card aria-live="polite"></div>
</div>
""",
        )
    if deck_key == "chapter-2":
        return (
            "Agent program types • Three policies in a two-room world",
            """
<div class="demo" data-demo="agents">
  <p class="demo-intro">Each agent starts in its own copy of the same world: A and B are dirty, and the agent starts in A. Step or run all three policies together.</p>
  <div class="demo-toolbar">
    <button class="button-primary" data-agent-action="run">▶ Run</button>
    <button data-agent-action="step">Step</button><button data-agent-action="reset">Reset</button>
    <span class="demo-hint" data-agent-clock>0 actions</span>
  </div>
  <div class="agent-grid">
    <section class="agent-card" data-agent="reflex"><h3>Simple reflex</h3><p>Uses only the current room's percept.</p><div class="room-pair"></div><strong data-agent-status>Ready</strong><small>Actions: <span data-agent-count>0</span></small></section>
    <section class="agent-card" data-agent="model"><h3>Model-based</h3><p>Remembers which rooms it has checked.</p><div class="room-pair"></div><strong data-agent-status>Ready</strong><small>Actions: <span data-agent-count>0</span></small></section>
    <section class="agent-card" data-agent="goal"><h3>Goal-based</h3><p>Plans toward the goal: both rooms clean.</p><div class="room-pair"></div><strong data-agent-status>Ready</strong><small>Actions: <span data-agent-count>0</span></small></section>
  </div>
  <p class="demo-takeaway">Compare the traces: a policy can keep acting after the goal is reached if its rules do not represent completion.</p>
</div>
""",
        )
    if deck_key == "chapter-3":
        return (
            "Interactive search • Watch A* explore a grid",
            """
<div class="demo" data-demo="astar">
  <p class="demo-intro">A* ranks frontier cells by <strong>f(n) = g(n) + h(n)</strong>. Step through the search or let it run; compare explored cells with the final path.</p>
  <div class="demo-toolbar"><button class="button-primary" data-search-action="run">▶ Run A*</button><button data-search-action="step">Step</button><button data-search-action="reset">Reset</button><span data-search-status>Ready</span></div>
  <div class="search-board" data-search-board role="img" aria-label="Grid map for the A star search demonstration"></div>
  <div class="legend"><span><i class="swatch start"></i>Start</span><span><i class="swatch goal"></i>Goal</span><span><i class="swatch frontier"></i>Frontier</span><span><i class="swatch explored"></i>Explored</span><span><i class="swatch path"></i>Path</span></div>
</div>
""",
        )
    if deck_key == "chapter-4":
        return (
            "Interactive reasoning • From facts to a conclusion",
            """
<div class="demo" data-demo="inference">
  <p class="demo-intro">A small course-registration knowledge base. Reveal the inference trace and inspect which premises support the conclusion.</p>
  <div class="reasoning-flow">
    <div class="reason-node" data-inference-step>Fact: Ada passed programming.</div><div class="reason-arrow">+</div>
    <div class="reason-node" data-inference-step>Fact: Ada is enrolled in AI.</div><div class="reason-arrow">→</div>
    <div class="reason-node" data-inference-step>Rule: both facts imply lab eligibility.</div><div class="reason-arrow">→</div>
    <div class="reason-node result-node" data-inference-step>Conclusion: Ada is eligible for the lab.</div>
  </div>
  <div class="demo-toolbar"><button class="button-primary" data-inference-action="next">Reveal next step</button><button data-inference-action="reset">Reset</button><span data-inference-status>Start with the facts.</span></div>
</div>
""",
        )
    if deck_key == "chapter-5":
        return (
            "Interactive rules • A bounded troubleshooting assistant",
            """
<div class="demo" data-demo="expert">
  <p class="demo-intro">Choose the observed facts. The system should explain which rule matched and remain within this low-risk example's scope.</p>
  <label class="select-label" for="support-case">Observed situation</label>
  <select id="support-case" data-support-case><option value="wifi">Wi-Fi is unavailable on one device</option><option value="power">A device will not power on</option><option value="unknown">The symptoms do not match a known rule</option></select>
  <div class="flow-card rule-result" data-rule-result aria-live="polite"></div>
</div>
""",
        )
    if deck_key == "chapter-6":
        return (
            "Interactive neuron • Adjust inputs and weights",
            """
<div class="demo" data-demo="neuron">
  <p class="demo-intro">Change a value to see how a single neuron computes z = x₁w₁ + x₂w₂ + b, then applies the sigmoid activation.</p>
  <div class="neuron-layout">
    <div class="neuron-controls">
      <label>x₁ <input type="range" min="0" max="1" step="0.01" value="0.8" data-neuron="x1"><output data-value="x1">0.80</output></label>
      <label>w₁ <input type="range" min="-2" max="2" step="0.01" value="0.7" data-neuron="w1"><output data-value="w1">0.70</output></label>
      <label>x₂ <input type="range" min="0" max="1" step="0.01" value="0.4" data-neuron="x2"><output data-value="x2">0.40</output></label>
      <label>w₂ <input type="range" min="-2" max="2" step="0.01" value="-0.3" data-neuron="w2"><output data-value="w2">-0.30</output></label>
      <label>Bias <input type="range" min="-2" max="2" step="0.01" value="0.1" data-neuron="bias"><output data-value="bias">0.10</output></label>
    </div>
    <div class="neuron-visual"><div class="input-node">x₁, x₂</div><div class="weight-lines">× w₁<br>× w₂</div><div class="neuron-node">Σ<br><small>σ(z)</small></div><div class="output-node" data-neuron-output>0.67</div></div>
  </div>
  <div class="formula-readout">Weighted sum z = <strong data-neuron-sum>0.54</strong> <span>→ sigmoid(z) = <strong data-neuron-activation>0.63</strong></span></div>
</div>
""",
        )
    return (
        "Interactive architecture • Images and sequences",
        """
<div class="demo" data-demo="architectures">
  <p class="demo-intro">Choose the input structure. Notice how the architecture's information flow matches the kind of data.</p>
  <div class="step-tabs"><button data-architecture="cnn">Image • CNN</button><button data-architecture="rnn">Sequence • RNN</button></div>
  <div class="architecture-flow" data-architecture-flow aria-live="polite"></div>
  <p class="demo-takeaway" data-architecture-note></p>
</div>
""",
    )


def board_example(deck_key):
    if deck_key == "chapter-0":
        return (
            "Board example • Tasks, AI support, and human checks",
            """
<div class="demo">
  <p class="demo-intro">Draw three columns on the board. Work through one example at a time; distinguish automating a task from replacing an entire occupation.</p>
  <div class="board-grid">
    <article class="board-card"><span>SOFTWARE ENGINEERING</span><h3>Draft test cases</h3><p><strong>AI can assist:</strong> suggest boundary cases or a first draft.</p><p><strong>Human check:</strong> compare with requirements, run tests, review failures, and own the change.</p></article>
    <article class="board-card"><span>STUDY & RESEARCH</span><h3>Summarize a topic</h3><p><strong>AI can assist:</strong> organize themes or explain unfamiliar terms.</p><p><strong>Human check:</strong> verify claims against sources, cite evidence, and correct omissions.</p></article>
    <article class="board-card"><span>PUBLIC SERVICE</span><h3>Answer a routine question</h3><p><strong>AI can assist:</strong> find an approved answer in a bounded knowledge base.</p><p><strong>Human check:</strong> route uncertain or consequential cases to a responsible person.</p></article>
  </div>
  <p class="demo-takeaway">Board prompt: Which tasks are routine, which need judgment, and what evidence would tell us whether the tool helps?</p>
</div>
""",
        )
    return (
        "Board example • PEAS for a campus delivery robot",
        """
<div class="demo">
  <p class="demo-intro">Hypothetical teaching case: a small robot carries a library book between campus rooms. Elicit assumptions before filling the table.</p>
  <div class="table-wrap"><table><thead><tr><th>PEAS element</th><th>Board example</th><th>Question to ask</th></tr></thead><tbody>
    <tr><td>Performance</td><td>Deliver the correct item; avoid collisions; arrive within a useful time; conserve battery.</td><td>What trade-off matters if the fastest route is crowded?</td></tr>
    <tr><td>Environment</td><td>Hallways, rooms, doors, people, obstacles, charging point.</td><td>Which parts change while the robot is moving?</td></tr>
    <tr><td>Actuators</td><td>Drive wheels, stop, turn, display or sound a notification.</td><td>Which actions are available at a doorway?</td></tr>
    <tr><td>Sensors</td><td>Position estimate, proximity sensing, camera or depth sensing, battery level.</td><td>Can it observe every relevant state directly?</td></tr>
  </tbody></table></div>
  <p class="demo-takeaway">Then classify the task environment: likely partially observable, sequential, dynamic, and multi-agent when people share the hallway.</p>
  <p class="demo-takeaway"><strong>Software-agent contrast:</strong> A software agent can sense records, test results or API responses; its actuators may be a database update, notification, recommendation or tool call. For a clinical support example, keep consequential recommendations subject to a qualified person's review.</p>
</div>
""",
    )


DEMO_SCRIPT = r"""
let activeDemoCleanup = () => {};
function initializeDemo(kind) {
  const root = document.querySelector(`[data-demo="${kind}"]`);
  if (!root) return () => {};
  if (window.Ch2Sims && typeof window.Ch2Sims[kind] === "function") return window.Ch2Sims[kind](root) || (() => {});
  if (kind === "lander") {
    const body = root.querySelector("[data-lander-body]");
    const flame = root.querySelector("[data-lander-flame]");
    const policy = root.querySelector("[data-lander-policy]");
    const flow = root.querySelector("[data-lander-flow]");
    let cycleTimer = null, phaseTimer = null, cycleBusy = false, autoRunning = false, state, pendingPlan;
    const phaseMessages = {
      idle: "Cycle ready · sensors are waiting for the first percepts.",
      perceive: "1 · PERCEIVE · read altitude, drift, descent speed and fuel.",
      decide: "2 · DECIDE · compare the current state with landing limits.",
      act: "3 · ACT · apply lateral correction and/or retro-thrust.",
      feedback: "4 · FEEDBACK · observe how the lander's state changed.",
    };
    const initialState = () => ({
      offset: -44, altitude: 92, horizontalSpeed: 0.4,
      verticalSpeed: 0.2, fuel: 100, thrusting: false,
      manual: {left: false, retro: false, right: false},
      decision: "Waiting for first percepts", flowDecision: "Compare state with landing limits",
      flowAction: "Awaiting policy",
      status: "Ready for launch",
    });
    const stop = () => {
      autoRunning = false;
      if (cycleTimer) clearTimeout(cycleTimer);
      cycleTimer = null;
      root.querySelector('[data-lander-action="run"]').textContent = "▶ Run mission";
    };
    const cleanup = () => {
      stop();
      if (phaseTimer) clearTimeout(phaseTimer);
      phaseTimer = null;
      cycleBusy = false;
    };
    const setPhase = phase => {
      flow.dataset.phase = phase;
      root.querySelector("[data-lander-flow-status]").textContent = phaseMessages[phase];
      root.querySelectorAll("[data-flow-node]").forEach(node => {
        node.classList.toggle("active", node.dataset.flowNode === phase);
      });
      root.querySelectorAll("[data-flow-link]").forEach(link => {
        const activeLink = {
          perceive: "sensor-agent",
          decide: "agent-thruster",
          act: "thruster-world",
          feedback: "world-sensor",
        }[phase];
        link.classList.toggle("active", link.dataset.flowLink === activeLink);
      });
    };
    const paint = () => {
      const x = 320 + state.offset * 2.35;
      const y = 270 - Math.max(0, state.altitude) * 2.05;
      const roll = Math.max(-12, Math.min(12, state.horizontalSpeed * 7));
      body.setAttribute("transform", `translate(${x} ${y}) rotate(${roll})`);
      const applyingAction = flow.dataset.phase === "act";
      flame.classList.toggle("active", applyingAction && state.thrusting);
      const manualPolicy = policy.value === "manual";
      const opposedLateralThrust = state.flowAction === "Opposed lateral thrust";
      root.querySelector('[data-lander-side-flame="left"]').classList.toggle("active", applyingAction && (manualPolicy ? state.flowAction.includes("Translate right") || opposedLateralThrust : state.flowAction.includes("right")));
      root.querySelector('[data-lander-side-flame="right"]').classList.toggle("active", applyingAction && (manualPolicy ? state.flowAction.includes("Translate left") || opposedLateralThrust : state.flowAction.includes("left")));
      root.querySelector(".side-flame").classList.toggle("active", applyingAction && (state.flowAction.includes("Correct") || state.flowAction.includes("Translate") || opposedLateralThrust));
      root.querySelector(".retro-flame").classList.toggle("active", applyingAction && state.thrusting);
      root.querySelector("[data-manual-controls]").hidden = policy.value !== "manual";
      root.querySelector("[data-lander-mode-label]").textContent = {
        guided: "MISSION SIMULATION · GUIDED DESCENT",
        manual: "MISSION SIMULATION · MANUAL PILOT",
        coast: "MISSION SIMULATION · NO-THRUST COAST",
      }[policy.value];
      root.querySelector("[data-lander-controller-label]").textContent = {
        guided: "GUIDED FLIGHT AGENT",
        manual: "MANUAL PILOT",
        coast: "NO-THRUST POLICY",
      }[policy.value];
      root.querySelectorAll("[data-manual-action]").forEach(button => {
        const action = button.dataset.manualAction;
        if (action === "clear") {
          button.removeAttribute("aria-pressed");
          button.classList.remove("selected");
          return;
        }
        const selected = state.manual[action];
        button.setAttribute("aria-pressed", String(selected));
        button.classList.toggle("selected", selected);
      });
      root.querySelector("[data-lander-altitude]").textContent = Math.ceil(state.altitude);
      root.querySelector("[data-lander-speed]").textContent = state.verticalSpeed.toFixed(2);
      root.querySelector("[data-lander-horizontal-speed]").textContent = state.horizontalSpeed.toFixed(2);
      root.querySelector("[data-lander-fuel]").textContent = state.fuel.toFixed(1);
      root.querySelector("[data-lander-decision]").textContent = state.decision;
      root.querySelector("[data-lander-status]").textContent = state.status;
      root.querySelector("[data-lander-flow-percepts]").textContent =
        `ALT ${Math.ceil(state.altitude)} · X ${state.offset < 0 ? "L" : "R"}${Math.abs(state.offset).toFixed(0)} · VX ${state.horizontalSpeed.toFixed(2)} · VY ${state.verticalSpeed.toFixed(2)} · F ${state.fuel.toFixed(1)}%`;
      root.querySelector("[data-lander-flow-decision]").textContent = state.flowDecision;
      root.querySelector("[data-lander-flow-action]").textContent = state.flowAction;
      root.querySelector("[data-lander-flow-outcome]").textContent =
        `ALT ${Math.ceil(state.altitude)} · V ${state.verticalSpeed.toFixed(2)}`;
      root.classList.toggle("landed", state.status === "Touchdown · safe landing");
      root.classList.toggle("crashed", state.status === "Impact · review the policy");
    };
    const chooseAction = () => {
      const guided = policy.value === "guided";
      const manual = policy.value === "manual";
      let horizontalSpeed = state.horizontalSpeed;
      let verticalSpeed = state.verticalSpeed + 0.16;
      let fuel = state.fuel;
      let thrusting = false;
      let horizontalAction = "";
      let retroAction = false;
      if (guided) {
        if (fuel > 0) {
          const desiredSpeed = Math.max(-0.9, Math.min(0.9, -state.offset * 0.022));
          horizontalSpeed += Math.max(
            -0.16,
            Math.min(0.16, (desiredSpeed - horizontalSpeed) * 0.22),
          );
        }
        const targetDescent = state.altitude < 22 ? 0.72 : 1.8;
        if (verticalSpeed > targetDescent && fuel > 0) {
          verticalSpeed = Math.max(0.05, verticalSpeed - 0.46);
          fuel = Math.max(0, fuel - 0.55);
          thrusting = true;
        }
      } else if (manual) {
        const sideDirection = state.manual.left === state.manual.right
          ? 0
          : state.manual.left ? -1 : 1;
        if (fuel > 0 && state.manual.left && state.manual.right) {
          horizontalAction = "Opposed lateral thrust";
          fuel = Math.max(0, fuel - 0.5);
        } else if (fuel > 0 && sideDirection !== 0) {
          horizontalSpeed += sideDirection * 0.16;
          horizontalAction = sideDirection < 0 ? "Translate left" : "Translate right";
          fuel = Math.max(0, fuel - 0.25);
        }
        if (fuel > 0 && state.manual.retro) {
          verticalSpeed = Math.max(0.05, verticalSpeed - 0.46);
          fuel = Math.max(0, fuel - 0.55);
          thrusting = true;
          retroAction = true;
        }
      }
      const direction = state.offset < 0 ? "right" : "left";
      const manualActions = [
        horizontalAction,
        retroAction ? "Retro-thrust" : "",
      ].filter(Boolean);
      const flowAction = manual
        ? manualActions.join(" + ") || "Coast · no thrusters selected"
        : !guided
          ? "Coast · engines idle"
          : Math.abs(state.offset) > 10 && thrusting
            ? `Correct ${direction} · retro-thrust`
            : Math.abs(state.offset) > 10
              ? `Correct ${direction} · coast`
              : thrusting ? "Retro-thrust" : "Coast · monitor";
      const decision = manual
        ? `Manual pilot · ${manualActions.join(" + ") || "coast"}`
        : !guided
        ? "No thrust · gravity increases descent speed"
        : Math.abs(state.offset) > 10
          ? `Correct ${direction} · ${thrusting ? "retro-thrust" : "coast"}`
          : thrusting ? "Retro-thrust to slow descent" : "Coast · monitor descent";
      return {
        decision,
        flowDecision: guided
          ? "Balance drift and descent"
          : manual ? "Apply selected thrusters" : "Select no-thrust policy",
        flowAction,
        offset: state.offset + horizontalSpeed,
        altitude: state.altitude - verticalSpeed,
        horizontalSpeed,
        verticalSpeed,
        fuel,
        thrusting,
        policy: policy.value,
      };
    };
    const applyAction = plan => {
      state.offset = plan.offset;
      state.altitude = plan.altitude;
      state.horizontalSpeed = plan.horizontalSpeed;
      state.verticalSpeed = plan.verticalSpeed;
      state.fuel = plan.fuel;
      state.thrusting = plan.thrusting;
      if (state.altitude <= 0) {
        state.altitude = 0;
        const safe = plan.policy !== "coast"
          && Math.abs(state.offset) < 12
          && Math.abs(state.horizontalSpeed) < 0.42
          && state.verticalSpeed < 0.82;
        state.status = safe ? "Touchdown · safe landing" : "Impact · review the policy";
        state.decision = safe ? "Target reached · low-speed touchdown" : "Impact was unsafe · inspect the final state";
        state.flowDecision = "Compare touchdown state with limits";
        state.flowAction = safe ? "Touchdown · within limits" : "Impact · outside limits";
        stop();
      } else {
        state.status = "In flight · feedback received";
      }
      paint();
    };
    const runCycle = fast => {
      if (cycleBusy || state.altitude <= 0) return;
      cycleBusy = true;
      const phases = ["perceive", "decide", "act", "feedback"];
      const phaseDelay = fast ? 90 : 230;
      let index = 0;
      const advancePhase = () => {
        const phase = phases[index];
        setPhase(phase);
        if (phase === "decide") {
          pendingPlan = chooseAction();
          state.decision = pendingPlan.decision;
          state.flowDecision = pendingPlan.flowDecision;
          state.flowAction = pendingPlan.flowAction;
        } else if (phase === "act") {
          applyAction(pendingPlan);
        }
        paint();
        index += 1;
        if (index < phases.length) {
          phaseTimer = setTimeout(advancePhase, phaseDelay);
        } else {
          phaseTimer = setTimeout(() => {
            phaseTimer = null;
            cycleBusy = false;
            if (autoRunning && state.altitude > 0) {
              cycleTimer = setTimeout(() => runCycle(true), fast ? 40 : 0);
            }
          }, phaseDelay);
        }
      };
      advancePhase();
    };
    const reset = () => {
      stop();
      if (phaseTimer) clearTimeout(phaseTimer);
      phaseTimer = null;
      cycleBusy = false;
      pendingPlan = null;
      state = initialState();
      if (policy.value === "manual") {
        state.decision = "Choose thrusters, then step";
        state.flowDecision = "Select manual thrusters";
        state.flowAction = "Coast · no thrusters selected";
      } else if (policy.value === "coast") {
        state.flowAction = "Coast · engines idle";
      }
      setPhase("idle");
      paint();
    };
    root.querySelector('[data-lander-action="step"]').addEventListener("click", () => {
      stop();
      runCycle(false);
    });
    root.querySelector('[data-lander-action="reset"]').addEventListener("click", reset);
    root.querySelectorAll("[data-manual-action]").forEach(button => {
      button.addEventListener("click", () => {
        const action = button.dataset.manualAction;
        if (action === "clear") {
          state.manual = {left: false, retro: false, right: false};
        } else {
          state.manual[action] = !state.manual[action];
        }
        const selected = [
          state.manual.left ? "Translate left" : "",
          state.manual.retro ? "Retro-thrust" : "",
          state.manual.right ? "Translate right" : "",
        ].filter(Boolean);
        state.flowAction = selected.join(" + ") || "Coast · no thrusters selected";
        state.flowDecision = "Apply selected thrusters";
        state.decision = `Manual pilot · ${selected.join(" + ") || "coast"}`;
        paint();
      });
    });
    root.querySelector('[data-lander-action="run"]').addEventListener("click", event => {
      if (autoRunning) stop();
      else {
        autoRunning = true;
        event.currentTarget.textContent = "Ⅱ Pause";
        runCycle(true);
      }
    });
    policy.addEventListener("change", reset);
    reset();
    return cleanup;
  }
  if (kind === "agent-showcase") {
    const cases = {
      software: {
        title: "Software quality",
        description: "The agent reads a bounded task and code context, proposes test cases, then uses test results as feedback.",
        check: "A developer verifies the requirement, runs the tests, and approves any change.",
      },
      navigation: {
        title: "Navigation",
        description: "The agent combines current position, destination, map data, and traffic updates to select or revise a route.",
        check: "A traveler can reject a route and must follow signs and current road conditions.",
      },
      irrigation: {
        title: "Smart irrigation",
        description: "The agent checks soil moisture and constraints before opening a valve for a bounded interval.",
        check: "A grower sets limits and checks sensor faults, crop needs, and water use.",
      },
    };
    const show = key => {
      const current = cases[key];
      root.querySelectorAll("[data-showcase]").forEach(button => {
        const selected = button.dataset.showcase === key;
        button.classList.toggle("selected", selected);
        button.setAttribute("aria-selected", selected ? "true" : "false");
      });
      root.querySelectorAll("[data-showcase-scene]").forEach(scene => {
        scene.classList.toggle("active", scene.dataset.showcaseScene === key);
      });
      root.querySelector("[data-showcase-title]").textContent = current.title;
      root.querySelector("[data-showcase-description]").textContent = current.description;
      root.querySelector("[data-showcase-check]").textContent = current.check;
    };
    root.querySelectorAll("[data-showcase]").forEach(button => {
      button.addEventListener("click", () => show(button.dataset.showcase));
    });
    show("software");
  }
  if (kind === "network") {
    const weights = {
      "x1-h1": 1.2, "x1-h2": -0.8, "x1-h3": 0.7,
      "x2-h1": 0.6, "x2-h2": 1.1, "x2-h3": -1.0,
      "h1-y": 1.0, "h2-y": -0.75, "h3-y": 0.9,
    };
    const sigmoid = value => 1 / (1 + Math.exp(-value));
    const readInput = key => Number(root.querySelector(`[data-network-input="${key}"]`).value);
    let phase = 0, timer = null;
    const stop = () => {
      if (timer) clearInterval(timer);
      timer = null;
      root.querySelector('[data-network-action="animate"]').textContent = "▶ Animate signal";
    };
    const setPhase = value => {
      phase = value;
      const activeNodes = phase === 0
        ? ["x1", "x2"]
        : phase === 1
          ? ["x1", "x2", "h1", "h2", "h3"]
          : ["x1", "x2", "h1", "h2", "h3", "y"];
      root.querySelectorAll("[data-network-node]").forEach(node => {
        node.classList.toggle("active", activeNodes.includes(node.dataset.networkNode));
      });
      root.querySelectorAll("[data-connection]").forEach(edge => {
        edge.classList.toggle("active", phase > 0 && (phase === 1
          ? edge.dataset.connection.startsWith("x")
          : true));
      });
      const labels = ["Input signals", "Hidden neurons combine weighted signals", "Output activation"];
      root.querySelector("[data-network-status]").textContent =
        phase === 2 ? `${labels[phase]} · ${root.querySelector('[data-network-value="y"]').textContent}` : labels[phase];
    };
    const updateValues = () => {
      const x1 = readInput("x1"), x2 = readInput("x2");
      const hidden = {
        h1: sigmoid(1.2 * x1 + 0.6 * x2 - 0.6),
        h2: sigmoid(-0.8 * x1 + 1.1 * x2 - 0.2),
        h3: sigmoid(0.7 * x1 - 1.0 * x2 + 0.1),
      };
      const output = sigmoid(hidden.h1 - 0.75 * hidden.h2 + 0.9 * hidden.h3 - 0.5);
      const values = {x1, x2, ...hidden, y: output};
      for (const [key, value] of Object.entries(values)) {
        const formatted = value.toFixed(2);
        root.querySelector(`[data-network-value="${key}"]`).textContent = formatted;
        const inputOutput = root.querySelector(`[data-network-input-value="${key}"]`);
        if (inputOutput) inputOutput.textContent = formatted;
      }
      root.querySelectorAll("[data-connection]").forEach(edge => {
        const weight = weights[edge.dataset.connection];
        edge.classList.toggle("positive", weight > 0);
        edge.classList.toggle("negative", weight < 0);
        edge.style.strokeWidth = `${1.2 + Math.abs(weight) * 1.6}px`;
      });
    };
    const nextPhase = () => {
      if (phase < 2) setPhase(phase + 1);
      if (phase === 2) stop();
    };
    root.querySelectorAll("[data-network-input]").forEach(input => {
      input.addEventListener("input", () => {
        stop();
        updateValues();
        setPhase(0);
      });
    });
    root.querySelector('[data-network-action="step"]').addEventListener("click", () => {
      stop();
      nextPhase();
    });
    root.querySelector('[data-network-action="reset"]').addEventListener("click", () => {
      stop();
      root.querySelector('[data-network-input="x1"]').value = "0.8";
      root.querySelector('[data-network-input="x2"]').value = "0.3";
      updateValues();
      setPhase(0);
    });
    root.querySelector('[data-network-action="animate"]').addEventListener("click", event => {
      if (timer) stop();
      else {
        setPhase(0);
        event.currentTarget.textContent = "Ⅱ Pause";
        timer = setInterval(nextPhase, 850);
      }
    });
    updateValues();
    setPhase(0);
    return stop;
  }
  if (kind === "agent-gallery") {
    const cases = JSON.parse(document.getElementById("agent-cases").textContent);
    const list = root.querySelector("[data-agent-case-list]");
    const stageNames = [
      "Request arrives",
      "Coordinator plans",
      "Specialists collaborate",
      "Tools / world respond",
      "Human verifies",
    ];
    const stageNodes = [
      ["request"],
      ["coordinator", "planner"],
      ["planner", "specialist", "verifier"],
      ["world"],
      ["review", "coordinator"],
    ];
    const stageLinks = [
      ["request"],
      ["request", "planning"],
      ["planning", "work"],
      ["work", "review"],
      ["review", "feedback"],
    ];
    const stageDetails = currentCase => [
      `${currentCase.name} receives: ${currentCase.percepts}`,
      `${currentCase.roles[0]} frames the goal: ${currentCase.decision}`,
      `${currentCase.roles[1]} and ${currentCase.roles[2]} contribute specialist results for the coordinator to combine.`,
      `${currentCase.world}: ${currentCase.actions}`,
      currentCase.human_check,
    ];
    let selected = 0, activeStep = 0, timer = null;
    const stop = () => {
      if (timer) clearInterval(timer);
      timer = null;
      root.querySelector('[data-case-action="play"]').textContent = "▶ Play flow";
    };
    const paint = () => {
      const currentCase = cases[selected];
      root.querySelectorAll("[data-scene-node]").forEach(node => {
        node.classList.toggle("active", stageNodes[activeStep].includes(node.dataset.sceneNode));
      });
      root.querySelectorAll("[data-agent-link]").forEach(link => {
        link.classList.toggle("active", stageLinks[activeStep].includes(link.dataset.agentLink));
      });
      root.querySelectorAll("[data-case-index]").forEach((button, index) => {
        button.classList.toggle("selected", index === selected);
        button.setAttribute("aria-pressed", index === selected ? "true" : "false");
      });
      root.querySelector("[data-case-category]").textContent = currentCase.category;
      root.querySelector("[data-case-name]").textContent = currentCase.name;
      root.querySelector("[data-case-scenario]").textContent = currentCase.scenario;
      root.querySelector("[data-case-human-check]").textContent = currentCase.human_check;
      root.querySelector("[data-case-world]").textContent = currentCase.world;
      root.querySelectorAll("[data-world-visual]").forEach(icon => {
        icon.classList.toggle("active", icon.dataset.worldVisual === currentCase.world_type);
      });
      root.querySelectorAll("[data-console-panel]").forEach(panel => {
        panel.classList.toggle(
          "active",
          panel.dataset.consolePanel === ["percepts", "goal", "goal", "tool", "approval"][activeStep],
        );
      });
      const signalChips = currentCase.signals.map(signal => {
        const chip = document.createElement("span");
        chip.className = "sensor-chip";
        chip.textContent = signal;
        return chip;
      });
      root.querySelector("[data-sensor-chips]").replaceChildren(...signalChips);
      root.querySelector("[data-case-goal]").textContent = currentCase.goal;
      root.querySelector("[data-case-measure]").textContent = currentCase.measure;
      root.querySelector("[data-case-tool]").textContent = currentCase.tool;
      root.querySelector("[data-case-result]").textContent = currentCase.result;
      root.querySelectorAll("[data-role]").forEach((label, index) => {
        label.textContent = currentCase.roles[index];
      });
      root.querySelector("[data-scene-phase]").textContent = stageNames[activeStep];
      root.querySelector("[data-scene-detail]").textContent = stageDetails(currentCase)[activeStep];
      root.querySelector("[data-case-status]").textContent =
        `Event ${activeStep + 1} of ${stageNames.length}`;
    };
    cases.forEach((currentCase, index) => {
      const button = document.createElement("button");
      button.type = "button";
      button.dataset.caseIndex = index;
      button.textContent = currentCase.name;
      list.append(button);
    });
    list.addEventListener("click", event => {
      const button = event.target.closest("[data-case-index]");
      if (!button) return;
      stop();
      selected = Number(button.dataset.caseIndex);
      activeStep = 0;
      paint();
    });
    const step = () => {
      if (activeStep >= stageNames.length - 1) {
        stop();
        return;
      }
      activeStep += 1;
      paint();
      if (activeStep === stageNames.length - 1) stop();
    };
    root.querySelector('[data-case-action="step"]').addEventListener("click", () => {
      stop();
      step();
    });
    root.querySelector('[data-case-action="reset"]').addEventListener("click", () => {
      stop();
      activeStep = 0;
      paint();
    });
    root.querySelector('[data-case-action="play"]').addEventListener("click", event => {
      if (timer) stop();
      else {
        if (activeStep === stageNames.length - 1) activeStep = 0;
        paint();
        event.currentTarget.textContent = "Ⅱ Pause";
        timer = setInterval(step, 1050);
      }
    });
    paint();
    return stop;
  }
  if (kind === "workflow") {
    const steps = [
      ["Human frames the task", "Clarify the requirement, intended users, constraints, and what must not be shared. AI can suggest questions to ask."],
      ["AI drafts options", "Ask for a bounded draft or alternatives. The human supplies context, checks assumptions, and edits or rejects unsuitable output."],
      ["Both examine evidence", "Run tests, inspect failures, check sources, and compare the result with the requirement. A fluent response is not proof."],
      ["Human owns the decision", "A person decides what is accepted and remains accountable for effects on users."],
    ];
    const show = index => {
      root.querySelector("[data-flow-card]").innerHTML = `<span class="eyebrow">STEP ${index + 1} OF ${steps.length}</span><h3>${steps[index][0]}</h3><p>${steps[index][1]}</p>`;
      root.querySelector("[data-flow-progress]").style.width = `${((index + 1) / steps.length) * 100}%`;
      root.querySelectorAll("[data-flow-step]").forEach((button, i) => button.classList.toggle("selected", i === index));
    };
    root.querySelectorAll("[data-flow-step]").forEach(button => button.addEventListener("click", () => show(Number(button.dataset.flowStep))));
    show(0);
  }
  if (kind === "approaches") {
    const descriptions = {
      "act-humanly": ["Acting humanly", "Does the system's observable behavior resemble a person's behavior on this task? What would count as convincing evidence?"],
      "think-humanly": ["Thinking humanly", "Does the model explain or predict how people think, based on evidence from cognition and psychology?"],
      "think-rationally": ["Thinking rationally", "Do the conclusions follow from stated facts and valid rules of inference?"],
      "act-rationally": ["Acting rationally", "Given its percepts, goals, knowledge, and constraints, does the system choose actions that improve its performance measure?"],
    };
    const show = key => {
      const [title, body] = descriptions[key];
      root.querySelector("[data-lens-card]").innerHTML = `<h3>${title}</h3><p>${body}</p>`;
      root.querySelectorAll("[data-lens]").forEach(button => button.classList.toggle("selected", button.dataset.lens === key));
    };
    root.querySelectorAll("[data-lens]").forEach(button => button.addEventListener("click", () => show(button.dataset.lens)));
    show("act-rationally");
  }
  if (kind === "agents") {
    const names = {reflex: "Simple reflex", model: "Model-based", goal: "Goal-based"};
    const states = {};
    for (const key of Object.keys(names)) {
      const card = root.querySelector(`[data-agent="${key}"]`);
      card.querySelector(".room-pair").innerHTML = ["A", "B"].map((room, index) => `<div class="agent-room" data-room="${index}"><span class="room-label">Room ${room}</span><span class="agent-marker">●</span><strong data-room-state>DIRTY</strong></div>`).join("");
      states[key] = {location: 0, rooms: ["dirty", "dirty"], visited: [true, false], actions: 0, done: false, last: "Ready"};
    }
    let timer = null;
    const paint = () => {
      for (const [key, state] of Object.entries(states)) {
        const card = root.querySelector(`[data-agent="${key}"]`);
        card.querySelectorAll(".agent-room").forEach((room, index) => {
          room.classList.toggle("occupied", state.location === index);
          room.classList.toggle("clean", state.rooms[index] === "clean");
          room.querySelector("[data-room-state]").textContent = state.rooms[index].toUpperCase();
        });
        card.querySelector("[data-agent-count]").textContent = state.actions;
        card.querySelector("[data-agent-status]").textContent = state.done ? "Goal reached" : state.last;
      }
      root.querySelector("[data-agent-clock]").textContent = `${Math.max(...Object.values(states).map(state => state.actions))} actions`;
    };
    const act = (key, state) => {
      if (state.done) return;
      const other = 1 - state.location;
      if (state.rooms[state.location] === "dirty") {
        state.rooms[state.location] = "clean";
        state.last = `Clean ${state.location ? "B" : "A"}`;
      } else if (key === "reflex") {
        state.location = other;
        state.last = `Move to ${other ? "B" : "A"}`;
      } else if (key === "model" && !state.visited[other]) {
        state.location = other;
        state.visited[other] = true;
        state.last = `Check ${other ? "B" : "A"}`;
      } else if (key === "goal") {
        const target = state.rooms.findIndex(room => room === "dirty");
        if (target < 0) state.done = true;
        else {
          state.location = target;
          state.last = `Plan to ${target ? "B" : "A"}`;
        }
      } else {
        state.done = true;
        state.last = "Both rooms checked";
      }
      state.actions += 1;
    };
    const step = () => {
      for (const [key, state] of Object.entries(states)) act(key, state);
      paint();
      if (states.reflex.actions >= 12 && states.model.done && states.goal.done) stop();
    };
    const stop = () => {
      if (timer) clearInterval(timer);
      timer = null;
      root.querySelector('[data-agent-action="run"]').textContent = "▶ Run";
    };
    const reset = () => {
      stop();
      for (const key of Object.keys(states)) states[key] = {location: 0, rooms: ["dirty", "dirty"], visited: [true, false], actions: 0, done: false, last: "Ready"};
      paint();
    };
    root.querySelector('[data-agent-action="step"]').addEventListener("click", step);
    root.querySelector('[data-agent-action="reset"]').addEventListener("click", reset);
    root.querySelector('[data-agent-action="run"]').addEventListener("click", event => {
      if (timer) stop();
      else {
        event.currentTarget.textContent = "Ⅱ Pause";
        timer = setInterval(step, 850);
      }
    });
    paint();
    return stop;
  }
  if (kind === "astar") {
    const width = 7, height = 5, start = 0, goal = 34;
    const walls = new Set([8, 15, 16, 23, 24, 29]);
    let open, cameFrom, costs, explored, path, finished, timer;
    const board = root.querySelector("[data-search-board]");
    const heuristic = id => Math.abs(id % width - goal % width) + Math.abs(Math.floor(id / width) - Math.floor(goal / width));
    const neighbors = id => {
      const x = id % width, y = Math.floor(id / width);
      return [[x + 1, y], [x - 1, y], [x, y + 1], [x, y - 1]]
        .filter(([nx, ny]) => nx >= 0 && nx < width && ny >= 0 && ny < height)
        .map(([nx, ny]) => ny * width + nx)
        .filter(next => !walls.has(next));
    };
    const render = () => {
      board.innerHTML = Array.from({length: width * height}, (_, id) => {
        let cls = "grid-cell";
        if (walls.has(id)) cls += " wall";
        else if (path.has(id)) cls += " path";
        else if (id === start) cls += " start";
        else if (id === goal) cls += " goal";
        else if (explored.has(id)) cls += " explored";
        else if (open.some(node => node.id === id)) cls += " frontier";
        const label = id === start ? "S" : id === goal ? "G" : "";
        return `<div class="${cls}" aria-label="Cell ${id}">${label}</div>`;
      }).join("");
    };
    const reset = () => {
      if (timer) clearInterval(timer);
      timer = null; finished = false; open = [{id: start, f: heuristic(start), g: 0}];
      cameFrom = new Map(); costs = new Map([[start, 0]]); explored = new Set(); path = new Set();
      root.querySelector("[data-search-status]").textContent = "Ready • Manhattan heuristic";
      root.querySelector('[data-search-action="run"]').textContent = "▶ Run A*";
      render();
    };
    const step = () => {
      if (finished || !open.length) {
        finished = true;
        root.querySelector("[data-search-status]").textContent = "No path found";
        return;
      }
      open.sort((a, b) => a.f - b.f || a.g - b.g);
      const current = open.shift();
      if (explored.has(current.id)) return step();
      explored.add(current.id);
      if (current.id === goal) {
        let node = goal; path.add(node);
        while (cameFrom.has(node)) { node = cameFrom.get(node); path.add(node); }
        finished = true;
        root.querySelector("[data-search-status]").textContent = `Path found • ${path.size - 1} steps • ${explored.size} cells explored`;
      } else {
        for (const next of neighbors(current.id)) {
          const cost = current.g + 1;
          if (cost < (costs.get(next) ?? Infinity)) {
            costs.set(next, cost); cameFrom.set(next, current.id);
            open.push({id: next, g: cost, f: cost + heuristic(next)});
          }
        }
        root.querySelector("[data-search-status]").textContent = `${explored.size} explored • ${open.length} in frontier`;
      }
      render();
    };
    root.querySelector('[data-search-action="step"]').addEventListener("click", step);
    root.querySelector('[data-search-action="reset"]').addEventListener("click", reset);
    root.querySelector('[data-search-action="run"]').addEventListener("click", event => {
      if (timer) { clearInterval(timer); timer = null; event.currentTarget.textContent = "▶ Run A*"; }
      else { event.currentTarget.textContent = "Ⅱ Pause"; timer = setInterval(() => { step(); if (finished) { clearInterval(timer); timer = null; event.currentTarget.textContent = "▶ Run A*"; } }, 350); }
    });
    reset();
    return () => { if (timer) clearInterval(timer); };
  }
  if (kind === "inference") {
    const steps = [...root.querySelectorAll("[data-inference-step]")];
    let visible = 0;
    const paint = () => {
      steps.forEach((step, index) => step.classList.toggle("revealed", index < visible));
      root.querySelector("[data-inference-status]").textContent = visible < 2 ? "Start with the facts." : visible < 3 ? "Apply the rule to the matching facts." : "Conclusion follows from the stated knowledge base.";
      root.querySelector('[data-inference-action="next"]').textContent = visible >= steps.length ? "Inference complete" : "Reveal next step";
    };
    root.querySelector('[data-inference-action="next"]').addEventListener("click", () => { visible = Math.min(steps.length, visible + 1); paint(); });
    root.querySelector('[data-inference-action="reset"]').addEventListener("click", () => { visible = 0; paint(); });
    paint();
  }
  if (kind === "expert") {
    const cases = {
      wifi: ["Rule T1 matched", "If one device cannot connect but other devices can, check the device's Wi-Fi setting and reconnect to the known network.", "This is a guided first check, not a diagnosis of the network."],
      power: ["Rule T2 matched", "If the device has no power indicator, check that its power source is connected and working.", "Stop and ask for qualified help if the equipment is damaged or unsafe."],
      unknown: ["No rule matched", "The knowledge base has no supported conclusion for these facts.", "Ask clarifying questions or refer the case to a person; do not invent a rule."],
    };
    const update = () => {
      const [rule, advice, boundary] = cases[root.querySelector("[data-support-case]").value];
      root.querySelector("[data-rule-result]").innerHTML = `<span class="eyebrow">${rule}</span><p>${advice}</p><small>${boundary}</small>`;
    };
    root.querySelector("[data-support-case]").addEventListener("change", update);
    update();
  }
  if (kind === "neuron") {
    const read = key => Number(root.querySelector(`[data-neuron="${key}"]`).value);
    const update = () => {
      for (const key of ["x1", "w1", "x2", "w2", "bias"]) root.querySelector(`[data-value="${key}"]`).textContent = read(key).toFixed(2);
      const sum = read("x1") * read("w1") + read("x2") * read("w2") + read("bias");
      const activation = 1 / (1 + Math.exp(-sum));
      root.querySelector("[data-neuron-sum]").textContent = sum.toFixed(3);
      root.querySelector("[data-neuron-activation]").textContent = activation.toFixed(3);
      root.querySelector("[data-neuron-output]").textContent = activation.toFixed(2);
      root.querySelector("[data-neuron-output]").style.transform = `scale(${0.85 + activation * 0.3})`;
    };
    root.querySelectorAll("[data-neuron]").forEach(input => input.addEventListener("input", update));
    update();
  }
  if (kind === "architectures") {
    const descriptions = {
      cnn: ["Image input", "Convolution filters", "Feature maps", "Class scores"],
      rnn: ["Ordered inputs", "Recurrent update", "Hidden state", "Next-step output"],
    };
    const show = key => {
      root.querySelector("[data-architecture-flow]").innerHTML = descriptions[key].map((step, index) => `<div class="architecture-node"><small>STEP ${index + 1}</small><strong>${step}</strong></div>`).join('<span class="architecture-arrow">→</span>');
      root.querySelector("[data-architecture-note]").textContent = key === "cnn"
        ? "CNN: shared filters detect local spatial patterns across an image."
        : "RNN: a hidden state carries information forward through an ordered sequence.";
      root.querySelectorAll("[data-architecture]").forEach(button => button.classList.toggle("selected", button.dataset.architecture === key));
    };
    root.querySelectorAll("[data-architecture]").forEach(button => button.addEventListener("click", () => show(button.dataset.architecture)));
    show("cnn");
  }
  return () => {};
}
"""


def render_notes(note, title, content="", class_name="notes"):
    teaching = "".join(f"<li>{escape(point)}</li>" for point in note["teaching"])
    script = escape(presenter_script(title, note, content))
    return (
        f'<details class="{class_name}"><summary>Lecturer notes • spoken draft + story flow</summary>'
        f'<p><strong>Suggested spoken script (read or adapt):</strong></p><p>{script}</p>'
        f'<p><strong>Opening link:</strong> {escape(note["opening"])}</p>'
        f"<p><strong>Teaching beats:</strong></p><ul>{teaching}</ul>"
        f'<p><strong>Board / live example:</strong> {escape(note["board"])}</p>'
        f'<p><strong>Check understanding:</strong> {escape(note["prompt"])}</p>'
        f'<p><strong>Transition:</strong> {escape(note["bridge"])}</p>'
        "</details>"
    )


def course_prerequisites_content():
    return """
<p>This course introduces its AI and neural-network topics step by step. You do not need to arrive as an AI specialist.</p>
<h3>Helpful starting points</h3>
<ul>
  <li>Basic programming and problem-solving; Python familiarity will help in practical work.</li>
  <li>Comfort with algebra, functions, graphs and interpreting simple data.</li>
  <li>Willingness to test ideas, explain assumptions and learn from results that do not match expectations.</li>
</ul>
<h3>How to prepare</h3>
<p>Bring a way to take notes, participate in group activities and run the supplied notebooks when a lab requires them. Review a prerequisite skill when it appears; do not treat this list as a replacement for the official programme entry requirements.</p>
"""


def render_slide_data(slides, chapter):
    result = []
    titles = [source["title"] for source in slides]
    for index, source in enumerate(slides):
        slide = source["blocks"]
        _, title_index = slide_title(slide)
        blocks = [block for block_index, block in enumerate(slide) if block_index != title_index]
        note = lecturer_note(
            chapter["title"],
            index,
            titles,
            talking_points(slide, title_index),
        )
        if chapter["key"] == "chapter-0" and index == 0:
            note["bridge"] = (
                "Invite learners to name one familiar system that seems intelligent, then ask what evidence would support that judgment."
            )
        result.append(
            {
                "title": source["title"],
                "body": "".join(render_block(block) for block in blocks),
                "notes": render_notes(
                    note,
                    source["title"],
                    spoken_slide_content(slide, title_index),
                ),
                "demo": "",
            }
        )

    if chapter["key"] == "chapter-0":
        preparation_note = {
            "opening": "Set a welcoming expectation: students can begin without specialist AI knowledge.",
            "teaching": [
                "Name the useful starting points: basic programming, algebra, reading simple data and a willingness to test ideas.",
                "Clarify that Python familiarity helps with practical work, while the course introduces AI concepts progressively.",
                "Invite students to identify one skill they feel confident about and one they may want to refresh.",
            ],
            "board": "Write: bring what you know → ask questions → test evidence → strengthen gaps as they arise.",
            "prompt": "Which starting point feels familiar, and what would help you feel ready to participate?",
            "bridge": "Move from preparation to the chapter roadmap and how learning will happen.",
        }
        preparation_slide = {
            "title": "Prerequisites • Skills that will help",
            "body": course_prerequisites_content(),
            "notes": render_notes(
                preparation_note, "Prerequisites • Skills that will help"
            ),
            "demo": "",
        }
        preparation_position = next(
            (
                index + 1
                for index, slide in enumerate(result)
                if slide["title"].lower().startswith("cmp 342 at a glance")
            ),
            2,
        )
        result.insert(preparation_position, preparation_slide)

    demo_title, demo_body = interactive_content(chapter["key"])
    demo_note = {
        "opening": "Pause the slide sequence and invite learners to explore the model before discussing its assumptions.",
        "teaching": [
            "Ask students to predict what will happen before changing a control.",
            "Connect the visible behavior to the relevant concept from this chapter.",
            "Discuss what the demonstration leaves out and what evidence a real system would require.",
        ],
        "board": (
            "Before running the demo, write the initial state, available percepts, "
            "action rules, and goal/performance measure. Record each step as it runs."
        ),
        "prompt": "Which design choice changed the result, and what would you test next?",
        "bridge": "Return to the chapter's review questions and connect the demonstration to the formal concepts.",
    }
    demo_slide = {
        "title": demo_title,
        "body": demo_body,
        "notes": render_notes(demo_note, demo_title),
        "demo": {
            "chapter-0": "workflow",
            "chapter-1": "approaches",
            "chapter-2": "agents",
            "chapter-3": "astar",
            "chapter-4": "inference",
            "chapter-5": "expert",
            "chapter-6": "neuron",
            "chapter-7": "architectures",
        }[chapter["key"]],
    }
    board_title, board_body = board_example(chapter["key"])
    board_note = {
        "opening": "Use this board example to turn the chapter concepts into a concrete, discussable case.",
        "teaching": [
            "Elicit assumptions from students before revealing or explaining the example.",
            "Write the key elements in the order shown and ask how changing one element affects the design.",
            "Separate what the system can support from what a person must verify or decide.",
        ],
        "board": (
            "Draw the example structure first, leave one row or column blank, and ask students to complete it."
        ),
        "prompt": "Which assumption or missing piece would change your conclusion most?",
        "bridge": "Connect the completed board example to the chapter review and the next practical activity.",
    }
    board_slide = {
        "title": board_title,
        "body": board_body,
        "notes": render_notes(board_note, board_title),
        "demo": "",
    }
    insertion = next(
        (
            index
            for index, slide in enumerate(result)
            if re.search(r"review|retrieval|before the next class|references|further reading|syllabus alignment", slide["title"], re.I)
        ),
        len(result),
    )
    result.insert(insertion, demo_slide)
    result.insert(insertion + 1, board_slide)
    return result


def build_chapter_html(chapter, slides, extra_css="", extra_script=""):
    slide_json = json.dumps(slides, ensure_ascii=False).replace("</", "<\\/")
    chapter_json = json.dumps(chapter, ensure_ascii=False).replace("</", "<\\/")
    document = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#101b2d">
<title>@@CHAPTER_TITLE@@ • CMP 342</title>
<style>
:root{{--ink:#eaf0f6;--muted:#a9b7c8;--panel:#17263a;--panel2:#1d3047;--line:#34485f;--teal:#69d0c0;--gold:#ffca78;--blue:#85b9ff;--bg:#0d1728}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,ui-sans-serif,system-ui,-apple-system,Segoe UI,sans-serif;min-height:100vh}}
button,select,input{{font:inherit}} button{{cursor:pointer}} a{{color:var(--teal)}}
.app{{display:grid;grid-template-columns:280px minmax(0,1fr);min-height:100vh}}
.rail{{position:sticky;top:0;height:100vh;overflow:auto;padding:20px 14px;background:#0a1322;border-right:1px solid #26364a}}
.brand{{display:flex;gap:12px;align-items:center;padding:7px 8px 18px}}.brand-mark{{width:38px;height:38px;border-radius:12px;background:#62d2c2;display:grid;place-items:center;color:#0b1824;font-weight:900}}
.brand strong{{display:block;font-size:.95rem}}.brand small{{color:var(--muted)}}.rail-link{{display:block;text-decoration:none;padding:9px 10px;border-radius:8px;color:#c5d2df;margin-bottom:8px}}.rail-link:hover{{background:var(--panel)}}
.rail-label{{margin:18px 10px 8px;color:#8296ab;font-size:.7rem;letter-spacing:.13em;text-transform:uppercase}}
.slide-nav{{display:grid;gap:4px}}.slide-nav button{{border:0;text-align:left;background:transparent;color:#aab8c8;padding:8px 10px;border-radius:7px;font-size:.84rem;line-height:1.35}}.slide-nav button:hover{{background:#17263a;color:white}}.slide-nav button.active{{color:#071923;background:#76d6c6;font-weight:700}}
.main{{min-width:0;display:flex;flex-direction:column}}.topbar{{height:62px;padding:0 clamp(16px,4vw,48px);border-bottom:1px solid #29394e;display:flex;align-items:center;justify-content:space-between;gap:16px;background:#0d1728d9;position:sticky;top:0;z-index:5;backdrop-filter:blur(12px)}}
.chapter-label{{font-size:.9rem;color:#c1cedb;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}.top-actions{{display:flex;gap:8px}}.icon-btn,.nav-btn{{border:1px solid #3c5269;color:var(--ink);background:#17263a;border-radius:9px;padding:8px 12px}}.icon-btn:hover,.nav-btn:hover{{border-color:var(--teal);color:var(--teal)}}.progress{{height:3px;background:#26384d}}.progress span{{height:100%;display:block;width:0;background:var(--teal);transition:width .25s}}
.viewport{{width:min(1120px,100%);margin:0 auto;padding:clamp(22px,5vw,62px);flex:1;display:grid;align-content:center}}.slide{{min-height:min(70vh,760px);padding:clamp(24px,5vw,58px);border:1px solid #35485f;border-radius:22px;background:#17263a;box-shadow:0 24px 70px #0005;animation:arrive .24s ease-out;overflow:auto}}
@keyframes arrive{{from{{opacity:.45;transform:translateY(7px)}}to{{opacity:1;transform:translateY(0)}}}}.slide-kicker{{color:var(--teal);font-size:.76rem;letter-spacing:.15em;text-transform:uppercase;font-weight:750}}h1{{font-size:clamp(1.8rem,4vw,3rem);line-height:1.12;letter-spacing:-.03em;margin:10px 0 24px;max-width:950px}}
.slide-body{{font-size:clamp(1rem,1.3vw,1.15rem);color:#e2eaf2}}.slide-body>p{{max-width:920px;margin:12px 0}}.slide-body h3,.slide-body .eyebrow{{color:var(--teal);font-size:.82rem;letter-spacing:.1em;margin:22px 0 4px}}.slide-body ul{{padding-left:1.3em;max-width:940px}}.slide-body li{{padding:4px 0}}.slide-body strong{{color:#fff}}
.slide-body table{{width:100%;border-collapse:collapse;min-width:640px;font-size:.88rem}}.slide-body th,.slide-body td{{border:1px solid #3c5067;padding:10px;text-align:left;vertical-align:top}}.slide-body th{{background:#20364c;color:var(--teal)}}.slide-body tr:nth-child(even) td{{background:#ffffff08}}
.notes{{margin-top:30px;border:1px solid #3b5068;border-radius:12px;background:#101d2e}}.notes summary{{cursor:pointer;color:var(--gold);padding:12px 16px;font-weight:700}}.notes-content{{padding:0 18px 14px;color:#cbd6e2;font-size:.93rem}}.notes-content ul{{padding-left:1.2em}}
.demo{{margin-top:28px;padding:clamp(16px,3vw,28px);border-radius:16px;background:#19364a;border:1px solid #3d6471}}.demo h3{{margin:8px 0;color:#f0f7fa}}.demo p{{margin:8px 0}}.demo-intro,.demo-takeaway{{color:#bfd0de}}.demo-toolbar,.step-tabs,.approach-tabs,.legend{{display:flex;align-items:center;flex-wrap:wrap;gap:8px;margin:16px 0}}
.demo button,.demo select{{border:1px solid #50677d;background:#112236;color:#e8f0f6;border-radius:8px;padding:9px 12px}}.demo button:hover,.demo button.selected{{border-color:var(--teal);color:var(--teal);background:#183c46}}.demo button.button-primary{{background:var(--teal);color:#09212a;border-color:var(--teal);font-weight:750}}.demo button.button-primary:hover{{background:#8ee4d7}}.demo-hint,.demo-toolbar [data-search-status],.demo-toolbar [data-inference-status]{{color:#afc1d0;font-size:.88rem}}
.flow-card{{padding:20px;border-radius:12px;background:#0e1c2d;border:1px solid #344d63;min-height:120px}}.flow-progress{{height:5px;margin-top:12px;background:#34495e;border-radius:8px;overflow:hidden}}.flow-progress span{{display:block;height:100%;background:var(--teal);transition:width .25s}}
.agent-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}}.agent-card{{background:#102035;border:1px solid #3c5167;border-radius:12px;padding:14px;min-width:0}}.agent-card h3{{font-size:1rem;margin:0;color:#f0f5fa}}.agent-card p{{font-size:.83rem;color:#afc1d0;min-height:44px}}.agent-card small{{display:block;color:#9eb0c0;margin-top:4px}}.agent-card>strong{{display:block;color:var(--gold);font-size:.85rem;margin-top:8px}}
.room-pair{{display:grid;grid-template-columns:1fr 1fr;gap:7px}}.agent-room{{min-height:86px;position:relative;display:grid;align-content:end;gap:4px;padding:8px;border-radius:9px;background:#613c2c;border:1px solid #8e6544;transition:background .3s,border .3s}}.agent-room.clean{{background:#174d46;border-color:#45a18e}}.room-label{{font-size:.72rem;color:#d4e0ea}}.agent-room strong{{font-size:.7rem;color:#ffcf93}}.agent-room.clean strong{{color:#8ce4c7}}.agent-marker{{position:absolute;top:8px;right:9px;opacity:0;transform:scale(.6);transition:opacity .25s,transform .25s;color:#8fe3d2;font-size:1.5rem}}.agent-room.occupied .agent-marker{{opacity:1;transform:scale(1)}}
.search-board{{display:grid;grid-template-columns:repeat(7,minmax(28px,54px));gap:5px;justify-content:center;margin:20px auto;max-width:430px}}.grid-cell{{aspect-ratio:1;border:1px solid #42576e;background:#20354b;border-radius:7px;display:grid;place-items:center;font-weight:800;transition:background .18s,transform .18s}}.grid-cell.wall{{background:#0b1421;border-color:#101a28}}.grid-cell.start{{background:#2b947f;color:#061a1c}}.grid-cell.goal{{background:#dfaa4f;color:#271a06}}.grid-cell.frontier{{background:#3a6490}}.grid-cell.explored{{background:#344a5d}}.grid-cell.path{{background:#80d8b8;color:#08211b;transform:scale(.96)}}.legend{{justify-content:center;font-size:.8rem;color:#b8c6d3}}.legend span{{display:flex;gap:6px;align-items:center}}.swatch{{width:12px;height:12px;display:inline-block;border-radius:3px;background:#344a5d}}.swatch.start{{background:#2b947f}}.swatch.goal{{background:#dfaa4f}}.swatch.frontier{{background:#3a6490}}.swatch.path{{background:#80d8b8}}
.reasoning-flow{{display:grid;grid-template-columns:1fr auto 1fr auto 1fr auto 1fr;gap:8px;align-items:center;margin:20px 0}}.reason-node{{padding:14px;border:1px solid #53697c;border-radius:10px;background:#12243a;color:#a9b8c8;opacity:.48;transition:opacity .3s,transform .3s,border .3s}}.reason-node.revealed{{opacity:1;transform:translateY(-3px);border-color:var(--teal);color:#edf6f5}}.reason-node.result-node.revealed{{border-color:var(--gold)}}.reason-arrow{{color:var(--teal);font-size:1.3rem}}
.select-label{{display:block;color:var(--teal);font-weight:700;margin:16px 0 6px}}.rule-result small{{display:block;color:#aab9c7;margin-top:10px}}
.neuron-layout{{display:grid;grid-template-columns:minmax(220px,1fr) 1.4fr;gap:24px;align-items:center}}.neuron-controls{{display:grid;gap:11px}}.neuron-controls label{{display:grid;grid-template-columns:42px 1fr 46px;gap:10px;align-items:center;color:#d6e0e9}}.neuron-controls input{{width:100%;accent-color:var(--teal)}}.neuron-controls output{{font-variant-numeric:tabular-nums;color:var(--gold)}}.neuron-visual{{display:flex;align-items:center;justify-content:center;gap:clamp(8px,2vw,24px);min-height:160px}}.input-node,.neuron-node,.output-node{{width:72px;height:72px;border-radius:50%;display:grid;place-items:center;text-align:center;background:#28405b;border:2px solid #5b7b9b;font-weight:800}}.neuron-node{{width:94px;height:94px;background:#24605c;border-color:var(--teal);font-size:1.25rem}}.neuron-node small{{font-size:.72rem}}.output-node{{background:#57472b;border-color:var(--gold);color:#ffdc9b;transition:transform .15s}}.weight-lines{{font-size:.83rem;color:#b7c8d6;line-height:2}}.formula-readout{{padding:12px 15px;border-radius:9px;background:#0e1c2d;color:#dce7ef;margin-top:14px}}
.architecture-flow{{display:flex;align-items:stretch;gap:8px;overflow-x:auto;padding:10px 0}}.architecture-node{{min-width:130px;flex:1;border:1px solid #47627b;border-radius:10px;background:#102238;padding:16px;display:grid;align-content:center;gap:10px}}.architecture-node small{{color:var(--teal);letter-spacing:.1em}}.architecture-arrow{{align-self:center;color:var(--gold);font-size:1.4rem}}
.code-sample{{overflow-x:auto;margin:18px 0;padding:16px 18px;border:1px solid #47627b;border-radius:10px;background:#102238;color:#dce7ef;font-size:.95rem;line-height:1.55}}.code-sample code{{font-family:ui-monospace,SFMono-Regular,Consolas,monospace}}
.case-list{{display:flex;flex-wrap:wrap;gap:7px;margin:14px 0}}.case-list button{{text-align:left;line-height:1.3}}.case-category{{color:var(--teal);font-size:.72rem;letter-spacing:.12em;text-transform:uppercase;font-weight:800;margin:0!important}}.scene-heading{{display:flex;align-items:end;justify-content:space-between;gap:16px}}.scene-heading h3{{font-size:1.3rem;margin:4px 0}}.case-scenario{{color:#bfd0de;max-width:560px;margin:8px 0}}
.agent-scene-wrap{{overflow:hidden;border:1px solid #40576d;border-radius:14px;background:#102238;padding:8px;margin:8px 0}}.agent-scene{{display:block;width:100%;height:auto}}.agent-link{{fill:none;stroke:#71869b;stroke-width:3;opacity:.75;transition:stroke .25s,opacity .25s}}.feedback-link{{stroke-dasharray:6 7}}.agent-link.active{{stroke:#1aa49a;stroke-dasharray:10 9;opacity:1;animation:agent-flow 1s linear infinite}}@keyframes agent-flow{{to{{stroke-dashoffset:-19}}}}.agent-orb{{fill:#fff;stroke:#7690a8;stroke-width:3;transition:stroke .25s,stroke-width .25s,filter .25s}}.request-orb{{fill:#e2f5ee;stroke:#79b9a2}}.coordinator-orb{{fill:#dff5f1;stroke:#1b9b91}}.specialist-orb{{fill:#e7efff;stroke:#698bd2}}.world-orb{{fill:#fff2d6;stroke:#c6963e}}.review-orb{{fill:#f4eaff;stroke:#9574bd}}.scene-node.active .agent-orb{{stroke:#078c86;stroke-width:5;filter:drop-shadow(0 5px 8px #078c8633)}}.person-head,.person-body,.review-check,.tool-glyph{{fill:none;stroke:#34516a;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}}.review-check{{stroke:#6f4a9b;stroke-width:3}}.agent-spoke{{stroke:#168b87;stroke-width:3}}.agent-core{{fill:#168b87}}.agent-spark{{fill:#67c5b7}}.agent-glyph{{font-size:24px;font-weight:850;text-anchor:middle;fill:#3b5f9e}}.node-label{{font-size:17px;font-weight:800;text-anchor:middle;fill:#eaf1f7}}.node-sub{{font-size:14px;text-anchor:middle;fill:#aebdcb}}.scene-controls{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:14px 0 8px}}.scene-status{{font-size:.86rem;color:#aebfce;margin-left:auto}}.scene-caption{{display:flex;align-items:baseline;gap:12px;padding:12px 15px;border-left:3px solid var(--teal);background:#102238;border-radius:0 9px 9px 0}}.scene-caption strong{{white-space:nowrap;color:var(--teal)}}.scene-caption p{{margin:0;color:#d2dde7;font-size:.9rem}}.scene-guardrail{{color:#c3d0dc;font-size:.88rem;margin:12px 2px 0}}.scene-guardrail strong{{color:#936518}}
.lander-controls{{display:flex;align-items:end;gap:9px;flex-wrap:wrap;margin:12px 0}}.lander-controls label{{display:grid;gap:4px;color:#d5e0e9;font-size:.82rem;font-weight:700}}.lander-controls select{{padding:8px 10px}}.lander-status{{margin-left:auto;color:#b8c8d6;font-size:.86rem}}.lander-manual-controls{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:10px 0;padding:10px 12px;border:1px solid #40576d;border-radius:10px;background:#102238}}.lander-manual-controls[hidden]{{display:none}}.lander-manual-controls>span{{color:var(--teal);font-size:.75rem;font-weight:850;letter-spacing:.08em;text-transform:uppercase}}.lander-manual-controls button{{border:1px solid #50677d;background:#172d42;color:#e8f0f6;border-radius:8px;padding:7px 10px;font-size:.82rem}}.lander-manual-controls button[aria-pressed="true"]{{border-color:var(--teal);background:#183c46;color:var(--teal)}}.lander-manual-controls small{{color:#aebfce;font-size:.76rem}}.lander-world{{overflow:hidden;border:1px solid #394f66;border-radius:14px;background:#10233a}}.lander-svg{{display:block;width:100%;height:auto}}.lander-body{{transition:transform .12s linear}}.lander-flame{{fill:#ef8a43;opacity:0;transform-origin:center top}}.lander-flame.active{{opacity:1;animation:flame-flicker .18s ease-in-out infinite alternate}}.lander-beacon{{fill:#f4c568;stroke:#fff3d4;stroke-width:3;animation:beacon-pulse 1.4s ease-in-out infinite alternate}}@keyframes beacon-pulse{{to{{opacity:.45;transform:scale(.72)}}}}@keyframes flame-flicker{{to{{transform:scaleY(.72)}}}}.lander-readouts{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px;margin:10px 0}}.lander-readouts>div{{display:grid;gap:3px;padding:10px 12px;border:1px solid #40576d;border-radius:9px;background:#102238}}.lander-readouts span{{font-size:.64rem;letter-spacing:.1em;color:#9eb3c5;font-weight:800}}.lander-readouts strong{{color:#f3f6f9;font-size:.9rem}}.lander-readouts .lander-decision{{grid-column:span 1}}.lander-takeaway{{color:#c1d0dd;font-size:.86rem;margin:10px 0 0}}.lander-demo.landed .lander-status{{color:#2c9b73}}.lander-demo.crashed .lander-status{{color:#c05f48}}.lander-demo.landed .lander-beacon{{fill:#60d6a5}}.lander-demo.crashed .lander-beacon{{fill:#ec7863}}
.lander-flow{{margin:12px 0;padding:8px 12px;border:1px solid #40576d;border-radius:14px;background:#102238;overflow-x:auto}}.lander-flow-svg{{display:block;width:100%;height:auto}}.lander-flow-link{{fill:none;stroke:#71869b;stroke-width:3;opacity:.65}}.lander-flow-link.active{{stroke:#1aa49a;stroke-dasharray:8 8;opacity:1;animation:agent-flow .55s linear infinite}}.lander-feedback-link{{stroke-dasharray:5 7}}.lander-flow-orb{{fill:#fff;stroke:#7690a8;stroke-width:3;transition:stroke .2s,stroke-width .2s,filter .2s,transform .2s}}.lander-flow-node.active .lander-flow-orb{{stroke:#078c86;stroke-width:5;filter:drop-shadow(0 4px 8px #078c8633);transform:scale(1.05);transform-origin:center}}.sensor-orb{{fill:#e2f5ee;stroke:#79b9a2}}.controller-orb{{fill:#e7efff;stroke:#698bd2}}.thruster-orb{{fill:#fff2d6;stroke:#c6963e}}.sensor-gauge,.sensor-ticks,.sensor-needle,.sensor-sweep,.controller-wire,.environment-ridge,.environment-pad,.environment-beam{{fill:none;stroke:#34516a;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}}.sensor-gauge{{stroke-width:4}}.sensor-hub,.controller-input,.controller-output,.environment-marker{{fill:#fff;stroke:#168f89;stroke-width:3}}.controller-neuron{{fill:#168f89;stroke:#fff;stroke-width:3}}.lander-flow-node.active .controller-neuron,.lander-flow-node.active .environment-marker{{filter:drop-shadow(0 0 6px #168f89)}}.thruster-craft,.thruster-wing{{fill:none;stroke:#a96a12;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}}.thruster-window{{fill:#62bfe0;stroke:#34516a;stroke-width:2}}.thruster-flame{{fill:none;stroke:#e17738;stroke-width:4;stroke-linecap:round;stroke-linejoin:round;opacity:.2}}.thruster-flame.active{{opacity:1;animation:flame-flicker .18s ease-in-out infinite alternate}}.environment-ridge,.environment-pad,.environment-beam{{stroke:#6f4a9b}}.lander-flow-label{{font-size:16px;font-weight:850;letter-spacing:.08em;text-anchor:middle;fill:#eaf1f7}}.lander-flow-value{{font-size:12px;text-anchor:middle;fill:#b8c8d6}}.lander-feedback-label{{font-size:14px;font-weight:750;letter-spacing:.06em;text-anchor:middle;fill:#b8c8d6}}.lander-flow-node.active .lander-feedback-label{{fill:#087f8c}}.lander-flow-status{{margin:2px 6px 6px;color:#b8c8d6;font-size:.84rem}}.lander-side-flame{{fill:#ef8a43;opacity:0;transition:opacity .15s}}.lander-side-flame.active{{opacity:.9}}
.showcase-tabs{{display:flex;gap:8px;flex-wrap:wrap;margin:14px 0}}.showcase-scenes{{overflow:hidden;border:1px solid #40576d;border-radius:13px;background:#102238}}.showcase-scene{{display:none;padding:8px}}.showcase-scene.active{{display:block}}.showcase-scene svg{{display:block;width:100%;height:auto}}.showcase-link{{fill:none;stroke:#72889e;stroke-width:4}}.showcase-person{{fill:#dff5f1;stroke:#68aa9c;stroke-width:3}}.showcase-agent{{fill:#dff5f1;stroke:#188e89;stroke-width:4}}.showcase-symbol{{fill:#176f72;font-size:20px;font-weight:850;text-anchor:middle}}.showcase-label{{fill:#dce7ef;font-size:15px;font-weight:750;text-anchor:middle}}.showcase-screen{{fill:#f8fbff;stroke:#7d93a9;stroke-width:3}}.showcase-code{{fill:none;stroke:#5a7cc0;stroke-width:4;stroke-linecap:round}}.showcase-check{{fill:#dbf4e8;stroke:#4a9e77;stroke-width:3}}.showcase-checkmark{{fill:none;stroke:#247b58;stroke-width:4;stroke-linecap:round;stroke-linejoin:round}}.showcase-packet{{fill:#f3a955}}.map-road{{fill:none;stroke:#52677b;stroke-width:3;stroke-dasharray:5 8}}.route-line{{fill:none;stroke:#42c2b1;stroke-width:6;stroke-linecap:round;stroke-dasharray:8 7}}.map-pin{{fill:#66c6b5;stroke:#e6f4f0;stroke-width:3}}.map-goal{{fill:#f1bf63;stroke:#fff1cf;stroke-width:3}}.route-marker{{fill:#f3a955;stroke:#fff;stroke-width:2}}.field-line{{fill:none;stroke:#77b18b;stroke-width:4}}.field-soil{{fill:#604b3d}}.plant-stem{{fill:none;stroke:#69bd82;stroke-width:8;stroke-linecap:round;stroke-linejoin:round}}.sensor-node{{fill:#dcecf4;stroke:#588aa0;stroke-width:3}}.sensor-text{{fill:#31566b;font-size:12px;font-weight:850;text-anchor:middle}}.valve{{fill:none;stroke:#99b2c5;stroke-width:5;stroke-linecap:round}}.water-drop{{fill:#62bfe0;animation:drop-bob 1s ease-in-out infinite alternate}}.drop-two{{animation-delay:.45s}}@keyframes drop-bob{{to{{transform:translateY(8px);opacity:.55}}}}.showcase-caption{{display:flex;gap:12px;align-items:baseline;margin:12px 0 0;padding:10px 13px;background:#102238;border-left:3px solid var(--teal)}}.showcase-caption strong{{white-space:nowrap;color:var(--teal)}}.showcase-caption p,.showcase-check{{margin:0;color:#c3d0dc;font-size:.88rem}}.showcase-check{{margin-top:10px}}.showcase-check strong{{color:#936518}}
.specialist-icon{{fill:#fff;stroke:#5775b8;stroke-width:3}}.planner-needle{{fill:#5775b8;stroke:#fff;stroke-width:1.5;stroke-linejoin:round}}.specialist-link{{stroke:#5775b8;stroke-width:3}}.verifier-shield{{fill:#fff;stroke:#5c8f76;stroke-width:3;stroke-linejoin:round}}.verifier-check{{fill:none;stroke:#378260;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}}.world-icon{{display:none}}.world-icon.active{{display:block}}.world-pin{{fill:#df9c38;stroke:#fff;stroke-width:2}}.world-drop{{fill:#48a9c5;stroke:#fff;stroke-width:1.5}}.world-dust{{fill:#d79b45;animation:dust-orbit 1.8s ease-in-out infinite alternate}}@keyframes dust-orbit{{to{{transform:translate(3px,-4px);opacity:.45}}}}
.agent-console{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin:12px 0}}.agent-console section{{min-width:0;padding:11px 12px;border:1px solid #40576d;border-radius:10px;background:#102238;transition:border-color .2s,box-shadow .2s,transform .2s}}.agent-console section.active{{border-color:#1aa49a;box-shadow:0 0 0 2px #1aa49a22;transform:translateY(-2px)}}.console-heading{{display:flex;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:8px}}.console-heading strong{{color:#d8e6ee;font-size:.66rem;letter-spacing:.08em}}.console-heading small{{color:#91a6b8;font-size:.65rem;margin-left:auto}}.console-signal{{width:8px;height:8px;border-radius:50%;background:#48c2a5;box-shadow:0 0 0 4px #48c2a522;animation:signal-pulse 1.4s ease-in-out infinite}}@keyframes signal-pulse{{50%{{box-shadow:0 0 0 7px #48c2a510}}}}.sensor-chips{{display:grid;gap:5px}}.sensor-chip{{display:flex;align-items:center;gap:7px;padding:5px 7px;border-radius:6px;background:#172d42;color:#cfdae3;font-size:.68rem;line-height:1.3}}.sensor-chip::before{{content:"";flex:none;width:6px;height:6px;border-radius:50%;background:#70c8bb}}.agent-console section p{{margin:0;color:#d4dfe8;font-size:.78rem;line-height:1.4}}.agent-console section>small{{display:block;color:#9eb0c0;font-size:.7rem;line-height:1.35;margin-top:6px}}.agent-console section p b{{color:#fff}}
.network-shell{{display:grid;grid-template-columns:1fr;align-items:center;gap:10px}}.network-controls{{display:flex;align-items:end;flex-wrap:wrap;gap:9px}}.network-controls label{{display:grid;grid-template-columns:1fr auto;gap:5px 8px;align-items:center;flex:1 1 145px;color:#dbe5ed;font-size:.88rem}}.network-controls input{{grid-column:1/-1;width:100%;accent-color:var(--teal)}}.network-controls output{{color:var(--gold);font-variant-numeric:tabular-nums}}.network-controls button{{font-size:.86rem;padding:8px 10px}}.network-status{{color:#b4c5d3;font-size:.82rem;margin:2px 0}}.network-visual-scroll{{min-width:0;overflow:hidden}}.network-scene{{display:block;width:100%;min-width:0;height:auto}}.network-edge{{fill:none;stroke:#91a2b3;stroke-width:2;opacity:.6;transition:opacity .3s,stroke .3s}}.network-edge.positive{{stroke:#258f86}}.network-edge.negative{{stroke:#c47d48}}.network-edge.active{{opacity:1;stroke-dasharray:8 7;animation:agent-flow .8s linear infinite}}.network-weight{{font-size:12px;text-anchor:middle;fill:#65798b;paint-order:stroke;stroke:#f0f7fa;stroke-width:5px;stroke-linejoin:round}}.network-node circle{{fill:#fff;stroke:#9eb0c2;stroke-width:3;transition:fill .25s,stroke .25s,filter .25s}}.network-node.active circle{{fill:#d8f3ed;stroke:#138f88;filter:drop-shadow(0 4px 8px #168b8730)}}.hidden-neuron circle{{stroke:#8293ce}}.hidden-neuron.active circle{{stroke:#566be0}}.output-neuron circle{{stroke:#d39a43}}.output-neuron.active circle{{fill:#fff0c9;stroke:#b77c1d}}.network-node-name,.network-node-value{{text-anchor:middle;fill:#314a61;font-weight:800}}.network-node-name{{font-size:14px}}.network-node-value{{font-size:12px;fill:#087f8c}}.network-layer-label{{font-size:11px;font-weight:850;letter-spacing:.12em;text-anchor:middle;fill:#708399}}.network-equation{{font-size:.88rem;color:#526a80;margin:10px 0 0}}.network-equation strong{{color:#314a61}}
.board-grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}}.board-card{{background:#102238;border:1px solid #47627b;border-radius:10px;padding:14px}}.board-card>span{{color:var(--teal);font-size:.7rem;letter-spacing:.1em;font-weight:800}}.board-card h3{{font-size:1rem;margin:10px 0}}.board-card p{{font-size:.9rem;color:#c1cedb}}.demo .table-wrap{{overflow-x:auto}}.demo table{{width:100%;border-collapse:collapse;min-width:620px;font-size:.88rem}}.demo th,.demo td{{border:1px solid #425970;padding:10px;text-align:left;vertical-align:top}}.demo th{{color:var(--teal);background:#102238}}
.bottom-nav{{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:16px clamp(16px,4vw,48px) 24px;border-top:1px solid #29394e}}.bottom-nav p{{color:var(--muted);font-size:.88rem;margin:0}}.nav-btn:disabled{{opacity:.4;cursor:not-allowed}}
.focus-mode .app{{grid-template-columns:1fr}}.focus-mode .rail{{display:none}}.focus-mode .viewport{{width:min(1300px,100%)}}.mobile-menu{{display:none}}
@media(max-width:900px){{.app{{grid-template-columns:220px minmax(0,1fr)}}.agent-grid{{grid-template-columns:1fr}}.agent-card p{{min-height:auto}}.network-controls label{{flex-basis:130px}}.scene-heading{{align-items:start;flex-direction:column;gap:4px}}.reasoning-flow{{grid-template-columns:1fr}}.reason-arrow{{transform:rotate(90deg);text-align:center}}}}
@media(max-width:680px){{.app{{display:block}}.rail{{position:fixed;z-index:10;left:-290px;width:280px;transition:left .2s}}.rail.open{{left:0;box-shadow:10px 0 40px #0008}}.mobile-menu{{display:inline-block}}.chapter-label{{font-size:.78rem}}.top-actions .icon-btn{{padding:7px 9px}}.viewport{{padding:18px 12px}}.slide{{min-height:72vh;padding:22px 18px}}.neuron-layout{{grid-template-columns:1fr}}.neuron-visual{{min-height:120px}}.architecture-node{{min-width:115px;padding:12px}}.network-controls{{display:grid;grid-template-columns:1fr 1fr}}.network-controls label{{flex:auto}}.scene-caption{{align-items:start;flex-direction:column;gap:4px}}.scene-status{{margin-left:0}}}}
@media(max-width:800px){{.board-grid{{grid-template-columns:1fr}}}}
@media(max-width:700px){{.lander-readouts{{grid-template-columns:repeat(2,minmax(0,1fr))}}.lander-readouts .lander-decision{{grid-column:span 2}}.lander-status{{margin-left:0;flex-basis:100%}}.showcase-caption{{align-items:start;flex-direction:column;gap:4px}}}}
@media(max-width:700px){{.lander-flow-svg{{min-width:720px}}}}
@media(max-width:900px){{.agent-console{{grid-template-columns:repeat(2,minmax(0,1fr))}}}}
@media(max-width:520px){{.agent-console{{grid-template-columns:1fr}}}}
@media(prefers-reduced-motion:reduce){{*,*::before,*::after{{animation-duration:.01ms!important;transition-duration:.01ms!important;scroll-behavior:auto!important}}}}
:root{{--ink:#17263a;--muted:#60748a;--panel:#fff;--panel2:#f5f8ff;--line:#d8e2ed;--teal:#087f8c;--gold:#a96a12;--blue:#566be0;--bg:#f4f7fc}}
body{{background:var(--bg);color:var(--ink)}}
.rail{{background:#fbfdffed;border-right-color:#dce5ef;box-shadow:8px 0 32px #223a4c08}}
.brand-mark{{background:#62d2c2;box-shadow:0 6px 18px #566be033}}
.brand strong{{color:#1b2b45}}.brand small,.rail-label{{color:#6b7d92}}
.rail-link{{color:#526a80}}.rail-link:hover{{background:#eaf1fa;color:#233c55}}
.slide-nav button{{color:#596e84}}.slide-nav button:hover{{background:#ecf2f8;color:#213d55}}.slide-nav button.active{{color:#fff;background:#178a91;box-shadow:0 5px 14px #4e6dc42b}}
.topbar{{background:#fbfdffe8;border-bottom-color:#dce5ef}}.chapter-label{{color:#465d74}}
.icon-btn,.nav-btn{{border-color:#d3deea;background:#fff;color:#314a62;box-shadow:0 2px 6px #263b5208}}.icon-btn:hover,.nav-btn:hover{{border-color:#7bbcb9;color:#087f8c;background:#f5fffe}}
.progress{{background:#e0e7f0}}.progress span{{background:#12a8a0}}
.slide{{border-color:#e0e7f0;background:#fff;box-shadow:0 22px 62px #29446314}}
.slide-kicker{{color:#0a8992}}.slide-body{{color:#354b61}}.slide-body h3,.slide-body .eyebrow{{color:#087f8c}}.slide-body strong{{color:#1a2e47}}
.slide-body th{{background:#edf4fb;color:#087f8c}}.slide-body th,.slide-body td{{border-color:#d7e1eb}}.slide-body tr:nth-child(even) td{{background:#f7f9fc}}
.notes{{border-color:#dce5ee;background:#f4f8fc}}.notes summary{{color:#75500f}}.notes-content{{color:#435a70}}
.demo{{background:#f0f7fa;border-color:#d4e4ee;box-shadow:0 12px 30px #2448640b}}
.demo h3{{color:#20374f}}.demo-intro,.demo-takeaway{{color:#526a80}}
.demo button,.demo select{{border-color:#ccd9e5;background:#fff;color:#324d65;box-shadow:0 2px 5px #1c34440a}}.demo button:hover,.demo button.selected{{border-color:#65b9b4;color:#087f8c;background:#e8f8f6}}.demo button.button-primary{{background:#108d91;color:#fff;border-color:#108d91;box-shadow:0 5px 14px #4f74c52b}}.demo button.button-primary:hover{{background:#087d84}}
.demo-hint,.demo-toolbar [data-search-status],.demo-toolbar [data-inference-status]{{color:#5d7186}}
.flow-card{{background:#fff;border-color:#d8e4ed;color:#324b62;box-shadow:0 6px 18px #22384b0a}}.flow-progress{{background:#dde7f0}}.flow-progress span{{background:#10a49e}}
.agent-card{{background:#fff;border-color:#dbe5ed;box-shadow:0 6px 16px #24374a0a}}.agent-card h3{{color:#21374e}}.agent-card p,.agent-card small{{color:#63768a}}.agent-card>strong{{color:#885b14}}
.agent-room{{background:#fff2e8;border-color:#e7c9a9}}.agent-room.clean{{background:#e4f7ef;border-color:#a6d9c4}}.room-label{{color:#50667c}}.agent-room strong{{color:#a05d15}}.agent-room.clean strong{{color:#14775d}}.agent-marker{{color:#087f8c}}
.grid-cell{{background:#edf2f8;border-color:#d5e0ea}}.grid-cell.wall{{background:#64748b;border-color:#64748b}}.grid-cell.start{{background:#8ee0c3;color:#144d3d}}.grid-cell.goal{{background:#ffd278;color:#66400a}}.grid-cell.frontier{{background:#b9d9ff;color:#244c79}}.grid-cell.explored{{background:#dce5ee;color:#4b6178}}.grid-cell.path{{background:#67cfac;color:#123e34}}
.legend{{color:#60748a}}.swatch{{background:#dce5ee}}.swatch.start{{background:#8ee0c3}}.swatch.goal{{background:#ffd278}}.swatch.frontier{{background:#b9d9ff}}.swatch.path{{background:#67cfac}}
.reason-node{{background:#fff;border-color:#d1deea;color:#718197}}.reason-node.revealed{{border-color:#58aaa2;color:#23445a}}.reason-node.result-node.revealed{{border-color:#d6a64d}}.reason-arrow{{color:#087f8c}}
.select-label{{color:#087f8c}}.rule-result small{{color:#60748a}}
.neuron-controls label{{color:#3d5369}}.neuron-controls input{{accent-color:#078d92}}.neuron-controls output{{color:#87570c}}.input-node,.neuron-node,.output-node{{background:#e7eff8;border-color:#9bb2cb;color:#314d67}}.neuron-node{{background:#d5f1ec;border-color:#59aaa3;color:#155a5b}}.output-node{{background:#fff1cf;border-color:#dda94b;color:#704d14}}.weight-lines{{color:#60748a}}.formula-readout{{background:#fff;border:1px solid #dce5ee;color:#435a70}}
.architecture-node{{background:#fff;border-color:#d6e0ea;box-shadow:0 5px 14px #263b5209}}.architecture-node small{{color:#087f8c}}.architecture-node strong{{color:#2c435a}}.architecture-arrow{{color:#a96a12}}.code-sample{{background:#f7fafc;border-color:#d8e3ed;color:#2c435a}}
.case-list button{{border-color:#d4deea;background:#fff;color:#40586e}}.case-list button.selected{{background:#e8f8f6;border-color:#58aaa2;color:#087f8c}}.case-category{{color:#087f8c}}.case-scenario{{color:#526a80}}
.agent-scene-wrap{{background:#f8fbfd;border-color:#d6e2ec}}.agent-link{{stroke:#94a6b6}}.agent-link.active{{stroke:#108d87}}.agent-orb{{fill:#fff;border-color:#8194a8}}.request-orb{{fill:#e2f5ee}}.coordinator-orb{{fill:#dff5f1}}.specialist-orb{{fill:#e7efff}}.world-orb{{fill:#fff2d6}}.review-orb{{fill:#f4eaff}}.person-head,.person-body,.tool-glyph{{stroke:#34516a}}.node-label{{fill:#2b435a}}.node-sub{{fill:#6c8093}}.scene-caption{{background:#fff;box-shadow:0 4px 14px #233a4d0a}}.scene-caption p{{color:#526a80}}.scene-guardrail{{color:#526a80}}
.specialist-icon{{fill:#fff;stroke:#5775b8}}.planner-needle{{fill:#5775b8;stroke:#fff}}.specialist-link{{stroke:#5775b8}}.verifier-shield{{fill:#fff;stroke:#5c8f76}}.verifier-check{{stroke:#378260}}.world-pin{{fill:#df9c38;stroke:#fff}}.world-drop{{fill:#48a9c5;stroke:#fff}}.world-dust{{fill:#d79b45}}.agent-console section{{background:#fff;border-color:#dbe5ed;box-shadow:0 4px 12px #24374a08}}.agent-console section.active{{border-color:#58aaa2;box-shadow:0 0 0 2px #58aaa21c}}.console-heading strong{{color:#40586e}}.console-heading small{{color:#76899b}}.sensor-chip{{background:#f0f5f8;color:#435b70}}.sensor-chip::before{{background:#168f89}}.agent-console section p{{color:#40586e}}.agent-console section>small{{color:#687c90}}.agent-console section p b{{color:#233b52}}
.network-controls label{{color:#3d5369}}.network-controls input{{accent-color:#078d92}}.network-controls output{{color:#87570c}}.network-status{{color:#60748a}}.network-edge{{stroke:#8b9cac}}.network-edge.positive{{stroke:#258f86}}.network-edge.negative{{stroke:#c47d48}}.network-weight{{fill:#65798b;stroke:#f8fbfd}}.network-node circle{{fill:#fff;stroke:#9eb0c2}}.network-node.active circle{{fill:#d8f3ed;stroke:#138f88}}.hidden-neuron circle{{stroke:#8293ce}}.hidden-neuron.active circle{{stroke:#566be0}}.output-neuron circle{{stroke:#d39a43}}.output-neuron.active circle{{fill:#fff0c9;stroke:#b77c1d}}.network-node-name,.network-node-value{{fill:#314a61}}.network-node-value{{fill:#087f8c}}.network-layer-label{{fill:#708399}}.network-equation{{color:#526a80}}.network-equation strong{{color:#314a61}}
.lander-controls label{{color:#40586e}}.lander-status{{color:#60748a}}.lander-manual-controls{{background:#f8fbfd;border-color:#d6e2ec}}.lander-manual-controls>span{{color:#087f8c}}.lander-manual-controls button{{border-color:#ccd9e5;background:#fff;color:#324d65}}.lander-manual-controls button[aria-pressed="true"]{{border-color:#65b9b4;background:#e8f8f6;color:#087f8c}}.lander-manual-controls small{{color:#60748a}}.lander-readouts>div{{background:#fff;border-color:#d9e3ed;box-shadow:0 4px 12px #24374a08}}.lander-readouts span{{color:#73869a}}.lander-readouts strong{{color:#2d465e}}.lander-takeaway{{color:#526a80}}.lander-demo.landed .lander-status{{color:#21845f}}.lander-demo.crashed .lander-status{{color:#b85241}}
.lander-flow{{background:#f8fbfd;border-color:#d6e2ec;box-shadow:0 6px 18px #24374a0a}}.lander-flow-link{{stroke:#94a6b6}}.lander-flow-link.active{{stroke:#108d87}}.lander-flow-orb{{fill:#fff;stroke:#8194a8}}.lander-flow-node.active .lander-flow-orb{{stroke:#108d87;filter:drop-shadow(0 4px 8px #108d8730)}}.sensor-orb{{fill:#e2f5ee;stroke:#68aa9c}}.controller-orb{{fill:#e7efff;stroke:#698bd2}}.thruster-orb{{fill:#fff2d6;stroke:#c6963e}}.sensor-gauge,.sensor-ticks,.sensor-needle,.sensor-sweep{{stroke:#34516a}}.sensor-hub,.controller-input,.controller-output{{fill:#fff;stroke:#168f89}}.controller-wire{{stroke:#5775b8}}.controller-neuron{{fill:#168f89;stroke:#fff}}.lander-flow-node.active .controller-neuron,.lander-flow-node.active .environment-marker{{filter:drop-shadow(0 0 6px #168f89)}}.thruster-craft,.thruster-wing{{stroke:#a96a12}}.thruster-window{{fill:#62bfe0;stroke:#34516a}}.thruster-flame{{stroke:#e17738}}.environment-ridge,.environment-pad,.environment-beam{{stroke:#6f4a9b}}.environment-marker{{fill:#fff;stroke:#168f89}}.lander-flow-label{{fill:#40586e}}.lander-flow-value,.lander-flow-status{{fill:#526a80;color:#526a80}}.lander-feedback-label{{fill:#526a80}}.lander-flow-node.active .lander-feedback-label{{fill:#087f8c}}.lander-side-flame{{fill:#e17738}}
.showcase-scenes{{background:#f8fbfd;border-color:#d5e0e9}}.showcase-link{{stroke:#8095a8}}.showcase-person{{fill:#dff5f1;stroke:#68aa9c}}.showcase-agent{{fill:#dff5f1;stroke:#188e89}}.showcase-symbol{{fill:#176f72}}.showcase-label{{fill:#40586e}}.showcase-screen{{fill:#fff;stroke:#7d93a9}}.showcase-code{{stroke:#5a7cc0}}.showcase-check{{fill:#dbf4e8;stroke:#4a9e77}}.showcase-checkmark{{stroke:#247b58}}.showcase-packet{{fill:#d98527}}.map-road{{stroke:#a8b7c5}}.route-line{{stroke:#42a99a}}.map-pin{{fill:#66c6b5;stroke:#fff}}.map-goal{{fill:#f1bf63;stroke:#fff}}.route-marker{{fill:#de7e27;stroke:#fff}}.field-line{{stroke:#77b18b}}.field-soil{{fill:#bda797}}.plant-stem{{stroke:#69a978}}.sensor-node{{fill:#dcecf4;stroke:#588aa0}}.sensor-text{{fill:#31566b}}.valve{{stroke:#7891a5}}.water-drop{{fill:#3da3c6}}.showcase-caption{{background:#fff;box-shadow:0 4px 14px #233a4d0a}}.showcase-caption p,.showcase-check{{color:#526a80}}.showcase-check strong{{color:#936518}}
.board-card{{background:#fff;border-color:#d8e3ed;box-shadow:0 5px 14px #263b5208}}.board-card>span{{color:#087f8c}}.board-card p{{color:#526980}}.demo th,.demo td{{border-color:#d8e3ed}}.demo th{{color:#087f8c;background:#edf4fb}}
.bottom-nav{{border-top-color:#dce5ef}}.bottom-nav p{{color:#667a8f}}.nav-btn:disabled{{opacity:.48}}
@@EXTRA_CSS@@
@@DECK_SEARCH_CSS@@
</style></head>
<body>
<div class="app">
  <aside class="rail" id="rail">
    <div class="brand"><div class="brand-mark">AI</div><div><strong>CMP 342</strong><small>Interactive lecture</small></div></div>
    <a class="rail-link" href="../lecture_slides.html">← All chapters</a>
    <div class="rail-label">Chapter slides</div><nav class="slide-nav" id="slide-nav" aria-label="Slides in this chapter"></nav>
  </aside>
  <main class="main">
    <div class="topbar"><div style="display:flex;align-items:center;gap:10px;min-width:0"><button class="icon-btn mobile-menu" id="menu-button" aria-label="Open slide menu">☰</button><span class="chapter-label" id="chapter-label"></span></div>
      <div class="top-actions"><button class="icon-btn" id="search-button" title="Search this chapter (/ or Ctrl+K)">Search</button><button class="icon-btn" id="notes-button" title="Open the depth reading for this slide">Reading</button><button class="icon-btn" id="focus-button" title="Toggle focus mode">Focus</button></div>
    </div>
    <div class="progress"><span id="progress"></span></div>
    <div class="viewport"><article class="slide" id="slide-stage" aria-live="polite"></article></div>
    <footer class="bottom-nav"><button class="nav-btn" id="previous">← Previous</button><p id="slide-counter"></p><button class="nav-btn" id="next">Next →</button></footer>
  </main>
</div>
<script type="application/json" id="chapter-data">@@CHAPTER_DATA@@</script>
<script type="application/json" id="slides-data">@@SLIDES_DATA@@</script>
<script type="application/json" id="agent-cases">@@AGENT_CASES@@</script>
<script>
@@EXTRA_SCRIPT@@
@@DEMO_SCRIPT@@
const chapter = JSON.parse(document.getElementById("chapter-data").textContent);
const slides = JSON.parse(document.getElementById("slides-data").textContent);
let current = 0;
const nav = document.getElementById("slide-nav");
const stage = document.getElementById("slide-stage");
const rail = document.getElementById("rail");
document.getElementById("chapter-label").textContent = chapter.title;
nav.innerHTML = slides.map((slide, index) => `<button type="button" data-slide-index="${index}">${String(index + 1).padStart(2, "0")} · ${slide.title}</button>`).join("");
function showSlide(index) {
  activeDemoCleanup();
  current = Math.max(0, Math.min(index, slides.length - 1));
  const slide = slides[current];
  const body = slide.demo
    ? `<div class="slide-body"><div data-demo-container>${slide.body}</div></div>`
    : `<div class="slide-body">${slide.body}</div>`;
  stage.innerHTML = `<div class="slide-kicker">${chapter.short_title} · ${String(current + 1).padStart(2, "0")} / ${slides.length}</div><h1>${slide.title}</h1>${body}${slide.notes}`;
  if (slide.demo) {
    activeDemoCleanup = initializeDemo(slide.demo);
  }
  nav.querySelectorAll("button").forEach((button, i) => button.classList.toggle("active", i === current));
  document.getElementById("slide-counter").textContent = `Slide ${current + 1} of ${slides.length}`;
  document.getElementById("progress").style.width = `${((current + 1) / slides.length) * 100}%`;
  document.getElementById("previous").disabled = current === 0;
  document.getElementById("next").disabled = current === slides.length - 1;
  nav.querySelector(".active")?.scrollIntoView({block: "nearest"});
  stage.scrollTop = 0;
  if (window.afterShowSlide) window.afterShowSlide(current);
}
nav.addEventListener("click", event => {
  const button = event.target.closest("[data-slide-index]");
  if (button) { showSlide(Number(button.dataset.slideIndex)); rail.classList.remove("open"); }
});
document.getElementById("previous").addEventListener("click", () => showSlide(current - 1));
document.getElementById("next").addEventListener("click", () => showSlide(current + 1));
document.getElementById("notes-button").addEventListener("click", () => {
  const notes = stage.querySelector(".notes");
  if (notes) { notes.open = !notes.open; notes.scrollIntoView({block: "nearest", behavior: "smooth"}); }
});
document.getElementById("focus-button").addEventListener("click", () => document.body.classList.toggle("focus-mode"));
document.getElementById("menu-button").addEventListener("click", () => rail.classList.toggle("open"));
document.addEventListener("keydown", event => {
  if (["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName)) return;
  if (event.key === "ArrowRight" || event.key === "PageDown") showSlide(current + 1);
  else if (event.key === "ArrowLeft" || event.key === "PageUp") showSlide(current - 1);
  else if (event.key.toLowerCase() === "f") document.body.classList.toggle("focus-mode");
});
@@DECK_SEARCH_SCRIPT@@
</script>
</body></html>"""
    document = document.replace("{{", "{").replace("}}", "}")
    return (
        document.replace("@@CHAPTER_TITLE@@", escape(chapter["title"]))
        .replace("@@CHAPTER_DATA@@", chapter_json)
        .replace("@@SLIDES_DATA@@", slide_json)
        .replace("@@AGENT_CASES@@", json.dumps(AGENT_CASES, ensure_ascii=False).replace("</", "<\\/"))
        .replace("@@DEMO_SCRIPT@@", DEMO_SCRIPT)
        .replace("@@EXTRA_CSS@@", extra_css)
        .replace("@@EXTRA_SCRIPT@@", extra_script)
        .replace("@@DECK_SEARCH_CSS@@", deck_search.CSS)
        .replace("@@DECK_SEARCH_SCRIPT@@", deck_search.SCRIPT)
    )


def build_launcher(deck_counts, decks=None):
    cards = []
    for chapter, count in zip(decks if decks is not None else ACTIVE_DECKS, deck_counts):
        href = f"interactive_slides/{chapter['slug']}.html"
        pptx_href = chapter["file"]
        number = chapter["key"].removeprefix("chapter-")
        cards.append(
            f"""<article class="chapter-card">
  <div class="card-top"><span>CHAPTER {escape(number.upper())}</span><span>{count} slides</span></div>
  <h2>{escape(chapter["short_title"])}</h2><p>{escape(chapter["description"])}</p>
  <div class="card-links"><a class="launch" href="{escape(href)}">Explore chapter <span>↗</span></a><a class="download" href="{escape(pptx_href)}">PowerPoint deck</a></div>
</article>"""
        )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CMP 342 • Interactive chapters</title><style>
:root{{--ink:#17263a;--muted:#5e6f80;--teal:#206962;--line:#dce5e8;--paper:#f4f7f7}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif}}
header,main,footer{{width:min(1120px,calc(100% - 36px));margin:auto}}header{{padding:56px 0 28px}}.eyebrow{{color:var(--teal);font-weight:800;letter-spacing:.14em;font-size:.76rem;text-transform:uppercase}}h1{{font-size:clamp(2rem,5vw,3.8rem);line-height:1.03;letter-spacing:-.04em;margin:12px 0 18px;max-width:850px}}header p{{max-width:760px;color:var(--muted);font-size:1.12rem}}.feature-row{{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}}.feature{{border:1px solid #c9dedb;background:#ffffffa8;padding:8px 12px;border-radius:999px;color:#285d59;font-size:.88rem}}
.chapter-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;padding:18px 0 40px}}.chapter-card{{background:#fff;border:1px solid var(--line);border-radius:16px;padding:22px;box-shadow:0 12px 32px #223a4c0c;display:flex;flex-direction:column;min-height:230px}}.chapter-card:hover{{border-color:#9fc8c2;transform:translateY(-2px);transition:transform .18s,border-color .18s}}.card-top{{display:flex;justify-content:space-between;color:#738395;text-transform:uppercase;letter-spacing:.1em;font-size:.72rem;font-weight:750}}.chapter-card h2{{font-size:1.35rem;line-height:1.2;margin:20px 0 7px}}.chapter-card p{{color:var(--muted);margin:0 0 20px;flex:1}}.card-links{{display:flex;justify-content:space-between;align-items:center;gap:12px}}.launch{{text-decoration:none;background:var(--teal);color:white;padding:10px 14px;border-radius:9px;font-weight:700}}.launch:hover{{background:#154f49}}.download{{color:#577081;font-size:.9rem}}footer{{border-top:1px solid var(--line);padding:18px 0 36px;color:var(--muted);font-size:.9rem}}
@media(max-width:700px){{.chapter-grid{{grid-template-columns:1fr}}header{{padding-top:36px}}.chapter-card{{min-height:0}}}}
</style></head><body><header><div class="eyebrow">NCIT · BE Software Engineering · CMP 342</div><h1>Artificial Intelligence, one interactive chapter at a time.</h1><p>Choose a chapter to explore its lecture slides in a focused presentation view. Use the chapter navigation, keyboard arrows, the depth reading under each slide, and interactive visual labs.</p><div class="feature-row"><span class="feature">Standalone chapter pages</span><span class="feature">Keyboard slide controls</span><span class="feature">Depth reading per slide</span><span class="feature">Interactive demos</span></div></header>
<main><section class="chapter-grid" aria-label="Course chapters">{"".join(cards)}</section></main>
<footer>Open a chapter, then use ← / → to move between slides. Press F for focus mode. Demos run locally in your browser and need no external services.</footer></body></html>"""


def main():
    WEB_DIR.mkdir(parents=True, exist_ok=True)
    deck_counts = []
    generated = []
    for chapter in ACTIVE_DECKS:
        extra_css = extra_script = ""
        if chapter["key"] == "chapter-2":
            # Chapter 2 is authored directly in chapter2_deck.py (not derived from the PPTX).
            slides = build_chapter2_slides()
            extra_css, extra_script = chapter2_assets()
        elif chapter["key"] == "chapter-3":
            # Chapter 3 is authored directly in chapter3_deck.py.
            slides = build_chapter3_slides()
            extra_css, extra_script = chapter3_assets()
        elif chapter["key"] == "chapter-4":
            # Chapter 4 is authored directly in chapter4_deck.py.
            slides = build_chapter4_slides()
            extra_css, extra_script = chapter4_assets()
        elif chapter["key"] == "chapter-5":
            # Chapter 5 is authored directly in chapter5_deck.py.
            slides = build_chapter5_slides()
            extra_css, extra_script = chapter5_assets()
        elif chapter["key"] == "chapter-6":
            # Chapter 6 is authored directly in chapter6_deck.py.
            slides = build_chapter6_slides()
            extra_css, extra_script = chapter6_assets()
        elif chapter["key"] == "chapter-7":
            # Chapter 7 is authored directly in chapter7_deck.py.
            slides = build_chapter7_slides()
            extra_css, extra_script = chapter7_assets()
        else:
            source = COURSE_DIR / chapter["file"]
            if not source.is_file():
                raise FileNotFoundError(f"Lecture deck not found: {source}")
            presentation = Presentation(source)
            ppt_slides = curate_slide_sources(
                [slide_blocks(slide) for slide in presentation.slides],
                chapter,
            )
            slides = render_slide_data(ppt_slides, chapter)
        # Students see a depth reading under each slide; lecturer notes need ?lecturer in the URL.
        apply_reading(chapter["key"], slides)
        extra_css += READING_CSS
        extra_script = READING_SCRIPT + extra_script
        output = WEB_DIR / f"{chapter['slug']}.html"
        output.write_text(build_chapter_html(chapter, slides, extra_css, extra_script), encoding="utf-8")
        deck_counts.append(len(slides))
        generated.append(output)
        print(f"Created: {output} ({len(slides)} slides, including interactive studio)")

    # The launcher lists only released chapters (MAX_PUBLISHED_CHAPTER in ../.env).
    from course_config import MAX_PUBLISHED_CHAPTER
    released = [(chapter, count) for chapter, count in zip(ACTIVE_DECKS, deck_counts)
                if int(chapter["key"].removeprefix("chapter-")) <= MAX_PUBLISHED_CHAPTER]
    LAUNCHER.write_text(build_launcher([c for _, c in released], [ch for ch, _ in released]), encoding="utf-8")
    print(f"Created: {LAUNCHER} ({len(released)} released chapter links, Ch 0–{MAX_PUBLISHED_CHAPTER})")


if __name__ == "__main__":
    main()
