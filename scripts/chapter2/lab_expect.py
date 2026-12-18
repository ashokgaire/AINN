"""The last four slides of Chapter 2: what to expect in the class labs, the advanced labs and the take-home extensions.

The minutes are the ones in the notebooks. Change them here when a lab changes. Icons and buttons: js/99_lab_expect.js, styles: expect.css.
"""
THINK, CODE, TEST, REST = "think", "code", "test", "rest"
KINDS = {THINK: "Look, predict, explain", CODE: "Write code", TEST: "Experiment and test", REST: "Start and finish"}
ADVANCED, HOME = "#7a3fa0", "#3d5a78"

# for each class lab: (minutes, name of the part, kind), the lines of code that students write, what to expect
CLASS_LABS = [
    {"parts": [(5, "", REST), (14, "Watch", THINK), (13, "Build", CODE), (7, "Break", TEST), (6, "", REST)],
     "lines": "5", "expect": "Your robot gets stuck, and that is correct.", "why": "It has no memory, so the same percept gives the same mistake."},
    {"parts": [(3, "", REST), (10, "PEAS", THINK), (17, "Measure", CODE), (11, "Classify", THINK), (4, "", REST)],
     "lines": "2", "expect": "No route is always the best.", "why": "You change the weights, and the rational choice changes with them."},
    {"parts": [(10, "Predict", THINK), (35, "Six experiments, A to F", TEST), (17, "Five robots", CODE), (8, "Inspect", THINK), (5, "", REST)],
     "lines": "5", "expect": "The winner of one experiment loses another.", "why": "The longest list of experiments. Save every run, because you need the numbers."},
    {"parts": [(5, "", REST), (12, "Observe", THINK), (20, "Build", CODE), (20, "Change settings", TEST), (12, "Evaluate", TEST), (6, "", REST)],
     "lines": "8", "expect": "The robot starts badly and improves with practice.", "why": "Use Google Colab. You prove the learning with a graph and a test."},
    {"parts": [(5, "", REST), (7, "Pick", THINK), (15, "Repair", CODE), (6, "Limits", TEST), (10, "Present", THINK), (2, "", REST)],
     "lines": "1–2", "expect": "The repaired robot still fails somewhere.", "why": "Work in a group of three or four. An honest weakness brings marks."},
]

ADVANCED_LABS = [
    {"icon": "vacuum", "title": "Build three vacuum agents", "when": "Good after Lab 3", "lines": "14",
     "idea": "A robot vacuum has a body but no mind. You write three minds, then let them compete in the same flats.",
     "parts": [(10, "Start", "Meet the flat and the percept", ""), (15, "The loop", "Sense, decide, act", "3 lines"), (15, "Reflex agent", "React to the dust under the robot", "3 lines"),
               (18, "Memory agent", "Remember, go back, stop", "3 lines"), (14, "Measure", "Score the agents in 40 flats", "3 lines"), (13, "Uncertain results", "Choose a route by expected score", "2 lines"), (5, "Finish", "Match code and concepts", "")],
     "need": "Python only. Keep <code>vacuum_tools.py</code> next to the notebook.",
     "expect": "With a bad measure, a robot that leaves the flat dirty wins the competition.",
     "file": "Extension_Vacuum_Agents_90_Minutes.ipynb"},
    {"icon": "waiters", "title": "One restaurant, three waiters", "when": "After Lab 4", "lines": "16",
     "idea": "Three agents serve one restaurant in Kathmandu. One follows rules, one uses a language model, one learns from points.",
     "parts": [(8, "Start", "Install and meet the restaurant", ""), (17, "Rule waiter", "Plain Python, tested with eight customers", "6 lines"),
               (30, "Language waiter", "LangChain, a small language model, your own tool", "6 lines"), (28, "Learning waiter", "Gymnasium, rewards and puddles", "4 lines"), (7, "Finish", "Compare the three", "")],
     "need": "Google Colab and good internet, the model is about 700 MB. Upload <code>restaurant_tools.py</code> too.",
     "expect": "The language waiter may promise a pizza that is not on the menu. Your results can differ from your neighbour’s.",
     "file": "Extension_Restaurant_Agents_Colab.ipynb"},
]

TAKE_HOME = [
    {"icon": "rooms", "title": "Tutorial 1: Agent design", "when": "Before Lab 1", "time": "30 min", "code": "No code to write",
     "do": ["Run two finished vacuum agents", "Compare their traces, step by step", "Classify the world and draw the loop"],
     "expect": "One agent never stops by itself. Find out why.", "hand": "PEAS, classification, drawing and a short argument",
     "file": "Tutorial_01_Intelligent_Agent_Design.ipynb"},
    {"icon": "files", "title": "An agent for notebook files", "when": "Any time", "time": "Your own speed", "code": "3 lines of code",
     "do": ["Read a small agent that creates notebook files", "Add the actions <code>list</code> and <code>rename</code>", "Keep it safe: it never overwrites a file"],
     "expect": "The agent refuses some requests. This is its safety rule, not a bug.", "hand": "The notebook with three times PASS, and your explanation",
     "file": "Extension_Notebook_File_Agent.ipynb"},
    {"icon": "graph", "title": "Task 1: Search and agent analysis", "when": "Part A now, B and C after Chapter 3", "time": "Date from your lecturer", "code": "BFS, DFS and A*",
     "do": ["Part A: write PEAS for a route-finding agent", "Part B: write and compare three searches", "Part C: name one limitation"],
     "expect": "The largest task. You start from your own map, without gaps to fill.", "hand": "Code, a test table and a report of 2–3 pages",
     "file": "Take_Home_Task_01_Search_and_Agent_Analysis.md"},
]


def icon(name, colour):
    return f'<svg class="lx-icon" data-icon="{name}" data-colour="{colour}" viewBox="0 0 96 72" aria-hidden="true"></svg>'


def frame(view, lead, body):
    return f'<p class="c2-lead">{lead}</p><div class="demo c2-sim lx" data-demo="lab-expect" data-view="{view}">{body}</div>'


def overview(labs):
    """All labs on one map. The width of a solid block is its time."""
    scale, x, y = 2.35, 118, 176
    out, ends = [], []

    def block(left, top, width, height, colour, tier, go, lines, dashed=False):
        text = "".join(f'<text x="{left + width / 2:.0f}" y="{top + dy}" class="{cls}">{t}</text>' for t, dy, cls in lines)
        out.append(f'<g class="lx-stop{" lx-open" if dashed else ""}" data-tier="{tier}" data-go="{go}" role="button" tabindex="0" style="--c:{colour}">'
                   f'<rect x="{left:.0f}" y="{top}" width="{width:.0f}" height="{height}" rx="11"/>{text}</g>')

    link = lambda d, colour, tier: out.append(f'<path d="{d}" class="lx-link" data-tier="{tier}" style="--c:{colour}" marker-end="url(#lx-{tier})"/>')
    heading = lambda text, top, colour, tier, left=14: out.append(f'<text x="{left}" y="{top}" class="lx-lane" data-tier="{tier}" fill="{colour}">{text}</text>')

    heading("Take-home", 22, HOME, "home")
    block(14, 36, 30 * scale + 14, 74, HOME, "home", "home", [("Tutorial 1", 32, "t"), ("30 min", 54, "s")])
    block(330, 36, 176, 74, HOME, "home", "home", [("Notebook file agent", 32, "t"), ("any time, your speed", 54, "s")], True)
    block(744, 36, 202, 74, HOME, "home", "home", [("Task 1: Search", 32, "t"), ("finish it after Chapter 3", 54, "s")], True)
    heading("In class", y - 12, "#17304a", "class", x)
    names = [("Explore", "and build"), ("Rationality", "and PEAS"), ("Five", "architectures"), ("Train a", "learning agent"), ("Agent", "challenge")]
    for n, (lab, name) in enumerate(zip(labs, names), 1):
        width = lab["minutes"] * scale
        block(x, y, width - 5, 124, lab["colour"], "class", f"lab{n}",
              [(f"Lab {n}", 25, "n"), (name[0], 47, "t"), (name[1], 64, "t"), (f"{lab['minutes']} min", 91, "s"), (f"{lab['marks']} marks", 109, "s")])
        x += width
        ends.append(x)
    total = sum(lab["marks"] for lab in labs)
    out.append(f'<g data-tier="class"><text x="{x + 12:.0f}" y="{y + 36}" class="lx-sum">{total} marks</text><text x="{x + 12:.0f}" y="{y + 59}" class="lx-more">+ {100 - total} for notebook</text>'
               f'<text x="{x + 12:.0f}" y="{y + 78}" class="lx-more">and reflection</text></g>')
    heading("Advanced, 90 min each", 386, ADVANCED, "advanced")
    block(ends[2] - 106, 350, 90 * scale, 74, ADVANCED, "advanced", "advanced", [("Three vacuum agents", 32, "t"), ("more Python practice", 54, "s")])
    block(ends[3] - 52, 350, 90 * scale, 74, ADVANCED, "advanced", "advanced", [("Restaurant, three waiters", 32, "t"), ("language model, Colab", 54, "s")])
    link(f"M56 112V{y + 62}H111", HOME, "home")
    link(f"M{ends[2] - 34:.0f} {y + 127}V343", ADVANCED, "advanced")
    link(f"M{ends[3] - 24:.0f} {y + 127}V343", ADVANCED, "advanced")
    markers = "".join(f'<marker id="lx-{tier}" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10z" fill="{c}"/></marker>' for tier, c in (("home", HOME), ("advanced", ADVANCED)))
    minutes = sum(lab["minutes"] for lab in labs)
    tiers = [
        ("class", "Class labs", "#087f8c", "For everybody", f"5 labs, {minutes // 60} h {minutes % 60} min", f"{total} of the 100 lab marks",
         "You fill short gaps in finished code. Most marks are for your predictions, numbers and reasons."),
        ("advanced", "Advanced labs", ADVANCED, "For more depth", "2 labs, 90 min each", "Extra, not in the 100 marks",
         "You build complete agents one after the other, and compare them at the end."),
        ("home", "Take-home extensions", HOME, "On your own", "From 30 min to a small report", "Your lecturer tells you what to hand in",
         "More reading and writing, less help. You decide the speed."),
    ]
    cards = "".join(f'<section data-tier="{t}" style="--c:{c}"><h4>{name}</h4><p class="lx-who">{who}</p><ul><li>{time}</li><li>{marks}</li></ul><p>{expect}</p></section>' for t, name, c, who, time, marks, expect in tiers)
    buttons = '<button type="button" data-show="" class="selected" aria-pressed="true">Show all</button>' + "".join(f'<button type="button" data-show="{t[0]}" aria-pressed="false">{t[1]}</button>' for t in tiers)
    return frame("map", "Every lab of this chapter on one map. A solid block is as wide as its time. Click a block to see its details.",
                 f'<div class="lx-show" role="group" aria-label="Highlight">{buttons}</div>'
                 f'<div class="lx-map"><svg viewBox="0 0 960 436" role="group" aria-label="Map of all labs: take-home work, five class labs, two advanced labs"><defs>{markers}</defs>{"".join(out)}</svg></div><div class="lx-tiers">{cards}</div>')


def class_labs(labs):
    longest = max(lab["minutes"] for lab in labs)
    legend = "".join(f'<span><i class="lx-{kind}"></i>{text}</span>' for kind, text in KINDS.items())
    rows = ""
    for n, (lab, more) in enumerate(zip(labs, CLASS_LABS), 1):
        if sum(p[0] for p in more["parts"]) != lab["minutes"]:
            raise ValueError(f"Lab {n}: the parts do not add up to {lab['minutes']} minutes")
        bar = "".join(f'<span class="lx-{kind}" style="flex:{minutes}" title="{name or KINDS[kind]}: {minutes} min">{f"<b>{name}</b><small>{minutes} min</small>" if minutes >= 6 and name else ""}</span>' for minutes, name, kind in more["parts"])
        lines = "line of code" if more["lines"] == "1" else "lines of code"
        rows += (f'<article style="--c:{lab["colour"]}">{icon(f"lab{n}", lab["colour"])}<div class="lx-time"><h4>Lab {n}: {lab["short"]} <small>{lab["minutes"]} min · {lab["marks"]} marks</small></h4>'
                 f'<div class="lx-bar" style="width:{100 * lab["minutes"] / longest:.1f}%">{bar}</div></div>'
                 f'<p class="lx-lines"><b>{more["lines"]}</b>{lines}</p><p class="lx-expect"><b>{more["expect"]}</b> {more["why"]}</p></article>')
    return frame("class", "Where does the time go, how much do you write, and what will surprise you?",
                 f'<div class="lx-legend">{legend}</div><div class="lx-rows">{rows}</div>')


def advanced_labs():
    cards = ""
    for lab in ADVANCED_LABS:
        if sum(p[0] for p in lab["parts"]) != 90:
            raise ValueError(f"{lab['title']}: the parts do not add up to 90 minutes")
        start, steps = 0, ""
        for minutes, name, text, lines in lab["parts"]:
            steps += f'<li style="--m:{minutes}"><time>{start}–{start + minutes}</time><span><b>{name}</b>{text}</span><em>{lines}</em></li>'
            start += minutes
        cards += (f'<article><header>{icon(lab["icon"], ADVANCED)}<div><span class="lx-when">{lab["when"]}</span><h4>{lab["title"]}</h4></div><p class="lx-lines"><b>{lab["lines"]}</b>lines of code</p></header>'
                  f'<p>{lab["idea"]}</p><ol class="lx-steps">{steps}</ol>'
                  f'<dl><dt>Expect</dt><dd><b>{lab["expect"]}</b></dd><dt>You need</dt><dd>{lab["need"]}</dd><dt>Notebook</dt><dd><code>{lab["file"]}</code></dd></dl></article>')
    return frame("advanced", "Two extra labs for students who want more. You write a little more code and make more decisions than in class.", f'<div class="lx-pair" style="--c:{ADVANCED}">{cards}</div>')


def take_home():
    cards = "".join(
        f'<article><header>{icon(task["icon"], HOME)}<span class="lx-when">{task["when"]}</span></header><h4>{task["title"]}</h4><p class="lx-facts"><span>{task["time"]}</span><span>{task["code"]}</span></p>'
        f'<ol>{"".join(f"<li>{step}</li>" for step in task["do"])}</ol>'
        f'<dl><dt>Expect</dt><dd><b>{task["expect"]}</b></dd><dt>Hand in</dt><dd>{task["hand"]}</dd><dt>File</dt><dd><code>{task["file"]}</code></dd></dl></article>' for task in TAKE_HOME)
    ready = ('<div class="lx-ready"><h4>Ready for a class lab?</h4>'
             '<div><b>1</b><p>Put two files into one folder, for example<br><code>Lab_01_Explore_and_Build_an_Agent.ipynb</code><br><code>ch2_lab1_tools.py</code></p></div>'
             '<div><b>2</b><p>Read the student guide of the lab. It has no answers, but it tells you what to prepare.</p></div>'
             '<div><b>3</b><p>On your own computer, install <code>ch2_lab1_requirements.txt</code>. Run the setup cell: it must print <strong>Ready.</strong></p></div></div>')
    return frame("home", "Work for your own desk: one task before the labs, one for any time, and one that leads to Chapter 3.", f'<div class="lx-three" style="--c:{HOME}">{cards}</div>{ready}')
