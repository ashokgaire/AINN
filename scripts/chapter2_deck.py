"""Chapter 2 (Intelligent Agents) interactive deck: slide content, checkpoints and lecturer notes.

The generator in generate_chapter_web_decks.py renders these slides into a single, self-contained
HTML presentation. Simulation code and styles live in scripts/chapter2/.
"""

import base64
import json
from html import escape
from pathlib import Path

from chapter2 import lab_expect
from chapter2.robot_labs.checkpoints import CHECKPOINTS

ASSET_DIR = Path(__file__).resolve().parent / "chapter2"


def chapter2_assets():
    """Return (css, js) for the Chapter 2 simulations, concatenated in file order."""
    css = "\n".join(path.read_text(encoding="utf-8") for path in sorted(ASSET_DIR.glob("*.css")))
    js = "\n".join(
        path.read_text(encoding="utf-8") for path in sorted((ASSET_DIR / "js").glob("*.js"))
    )
    return css, js


def note(say, example, analogy, ask, answer, misconception, transition, moves=None):
    return {
        "say": say,
        "example": example,
        "analogy": analogy,
        "ask": ask,
        "answer": answer,
        "misconception": misconception,
        "transition": transition,
        "moves": moves or [],
    }


def render_notes(n):
    paragraphs = "".join(f"<p>{escape(p.strip())}</p>" for p in n["say"].split("\n\n") if p.strip())
    moves = ""
    if n["moves"]:
        items = "".join(f"<li>{escape(m)}</li>" for m in n["moves"])
        moves = f'<div><h6>Live demo moves</h6><ol>{items}</ol></div>'
    return (
        '<details class="notes c2-notes"><summary>Lecturer notes</summary>'
        '<div class="notes-content">'
        f'<div class="c2-note-say"><h6>Say it (natural spoken explanation)</h6>{paragraphs}</div>'
        '<div class="c2-note-grid">'
        f'<div><h6>Real-world example</h6><p>{escape(n["example"])}</p></div>'
        f'<div><h6>Analogy for students</h6><p>{escape(n["analogy"])}</p></div>'
        f'<div><h6>Ask the class</h6><p>{escape(n["ask"])}</p></div>'
        f'<div class="c2-note-answer"><h6>Expected answer</h6><p>{escape(n["answer"])}</p></div>'
        f'<div class="c2-note-myth"><h6>Common misconception</h6><p>{escape(n["misconception"])}</p></div>'
        f'<div><h6>Transition</h6><p>{escape(n["transition"])}</p></div>'
        f"{moves}</div></div></details>"
    )


def picture(name, alt, folder="lab04", style="c2-picture"):
    """An infographic of chapter2_lab04_art.py or chapter2_robot_labs_art.py, stored inside the page."""
    data = base64.b64encode((ASSET_DIR / folder / f"{name}.webp").read_bytes()).decode()
    return f'<img class="{style}" src="data:image/webp;base64,{data}" alt="{escape(alt, quote=True)}">'


def sim(kind, intro):
    return f'<p class="c2-lead">{intro}</p><div class="demo c2-sim" data-demo="{kind}"></div>'


def quiz(intro, items):
    data = json.dumps({"items": items}, ensure_ascii=False).replace("</", "<\\/")
    return (
        f'<p class="c2-lead">{intro}</p>'
        f'<div class="demo c2-sim" data-demo="quiz"><script type="application/json" data-quiz>{data}</script></div>'
    )


def mcq(q, options, answer, explain, kind="mcq", code=None):
    item = {"type": kind, "q": q, "options": options, "answer": answer, "explain": explain}
    if code:
        item["code"] = code
    return item


def debug(q, code, answer, explain):
    return {"type": "debug", "q": q, "code": code, "answer": answer, "explain": explain}


# ---------------------------------------------------------------------------
# Slide bodies
# ---------------------------------------------------------------------------

COVER = """
<div class="c2-cover">
  <div>
    <p class="c2-lead">An agent <strong>perceives</strong> its environment through sensors and <strong>acts</strong> on it through actuators. In this chapter you will turn that one sentence into agents you can build, test, break and improve.</p>
    <div class="c2-pills"><span class="c2-pill">5 lecture hours</span><span class="c2-pill">6 interactive simulations</span><span class="c2-pill">five labs with one robot</span><span class="c2-pill">checkpoint after every section</span></div>
    <p class="c2-small">CMP 342 · Pokhara University · NCIT BE Software Engineering · Chapter 2 of 7</p>
  </div>
  <div class="c2-cover-map">
    <div><b>2.1</b> Agents and environments</div>
    <div><b>2.2</b> Rationality and performance measures</div>
    <div><b>2.3</b> Task environments and their properties</div>
    <div><b>2.4</b> Structure of agents and types of agent programs</div>
    <div><b>2.5</b> Learning agents</div>
    <div><b>+</b> Enrichment: always-on multi-agent systems</div>
  </div>
</div>
"""

LECTURER = """
<p class="c2-lead"><strong>Ashok Gaire</strong> · Lecturer · Data/AI Solution Engineer</p>
<div class="c2-lecturer">
  <section>
    <h3>Teaching and professional background</h3>
    <p class="c2-lecturer-say">I connect academic concepts with practical systems, helping students move from AI foundations to responsible, hands-on applications.</p>
    <h4>Background highlights</h4>
    <ul>
      <li>Data/AI Solution Engineer working across data pipelines and applied AI/ML systems.</li>
      <li>M.Sc. Computer Science and B.E. Software Engineering, NCIT, Pokhara University.</li>
    </ul>
  </section>
  <section class="connect">
    <h3>Connect</h3>
    <dl>
      <dt>Email</dt><dd><a href="mailto:ashokgaire1@gmail.com">ashokgaire1@gmail.com</a></dd>
      <dt>Website</dt><dd><a href="https://ashokgaire.github.io/" target="_blank" rel="noopener">ashokgaire.github.io</a></dd>
      <dt>LinkedIn</dt><dd><a href="https://www.linkedin.com/in/ashok-gaire-20b5b1149/" target="_blank" rel="noopener">LinkedIn profile</a></dd>
      <dt>WhatsApp</dt><dd>9840188627</dd>
    </dl>
  </section>
</div>
"""

HOW = """
<p class="c2-lead">Every topic in this chapter goes through four steps. You will not just watch an agent work: you will control its environment, change its knowledge and objectives, make it fail and explain why.</p>
<div class="c2-flowrow">
  <div><small>1 · CONCEPT</small><strong>Understand the theory</strong><p>Precise definitions from the syllabus.</p></div><span>→</span>
  <div><small>2 · VISUAL</small><strong>See how it works</strong><p>Agents opened up, one decision at a time.</p></div><span>→</span>
  <div><small>3 · EXPERIMENT</small><strong>Change inputs, observe</strong><p>Six simulations with failure cases.</p></div><span>→</span>
  <div><small>4 · BUILD</small><strong>Implement it yourself</strong><p>Five Python labs, one robot, with guides and checks.</p></div>
</div>
<h3>By the end of this chapter you can</h3>
<ul>
  <li>Distinguish an agent, its environment, percepts, actions, agent function, agent program and architecture.</li>
  <li>Define rationality using a performance measure, percept sequence, prior knowledge and available actions — and separate it from omniscience and success.</li>
  <li>Specify a task environment with PEAS and classify it on seven dimensions.</li>
  <li>Compare simple-reflex, model-based, goal-based, utility-based and learning agents in the same environment, and build a reflex, a model-based, a rational and a learning agent in Python.</li>
  <li>Evaluate an agent with evidence: traces, repeated trials and honest limitations.</li>
</ul>
"""

ROUTE = """
<p><strong>Syllabus aim:</strong> design and implement intelligent agents. Each hour pairs one syllabus section with one experiment and one checkpoint (60 minutes of teaching; breaks scheduled separately).</p>
<div class="table-wrap"><table>
<thead><tr><th>Hour</th><th>Syllabus scope</th><th>Concept focus</th><th>Experiment · check</th></tr></thead>
<tbody>
<tr><td>1 · 0–60</td><td>2.1 Agents and Environments</td><td>Percepts, percept sequence, sensors, actuators, agent function.</td><td>Lunar lander · perceive–act loop · Simulation 1 · Checkpoint 2.1</td></tr>
<tr><td>2 · 60–120</td><td>2.2 Concept of Rationality<br>2.2.1 Performance Measures<br>2.2.2 Rationality and Rational Agent</td><td>Measures of outcomes, expected utility, rational ≠ omniscient ≠ successful.</td><td>Simulation 2 · Checkpoint 2.2</td></tr>
<tr><td>3 · 120–180</td><td>2.3 Task Environment and Its Properties</td><td>PEAS; seven environment dimensions and their design consequences.</td><td>Simulation 3 (classification game)</td></tr>
<tr><td>4 · 180–240</td><td>2.4 Structure of Agents<br>2.4.1 Agent Programs<br>2.4.2 Types of Agent Programs</td><td>Function vs program vs architecture; five agent types.</td><td>Live program trace · a diagram for each agent · Simulation 4 · Checkpoint 2.4</td></tr>
<tr><td>5 · 240–300</td><td>2.5 Learning Agents</td><td>Four components; three styles of learning; points, Q-update and curiosity.</td><td>Three lessons · learning waiter · street corners · Simulation 5 · Checkpoint 2.5 · enrichment (Simulation 6) · assessment</td></tr>
</tbody></table></div>
<p class="c2-small">Hour 5 is full. If time is short, leave Simulation 6 (enrichment) and “Three styles of reinforcement learning” for self-study; the five syllabus sections always come first.</p>
"""

AGENTS_ENVIRONMENTS = """
<p class="c2-lead">An <strong>agent</strong> is anything that perceives its environment through <strong>sensors</strong> and acts upon it through <strong>actuators</strong>.</p>
<div class="demo c2-sim" data-demo="agent-loop"></div>
<dl class="c2-dl c2-dl-wide">
  <dt>Percept</dt><dd>The agent's sensor input at one instant.</dd>
  <dt>Percept sequence</dt><dd>The complete history of everything the agent has perceived.</dd>
  <dt>Action</dt><dd>What the agent does; it changes the environment.</dd>
  <dt>Agent function</dt><dd>f : P* → A, which maps any percept sequence to an action.</dd>
  <dt>Utility (score)</dt><dd>A number for how good the result is. For the vacuum: +1 for every clean room each minute, −1 for every move. More in 2.2.</dd>
</dl>
"""

RATIONALITY = """
<p class="c2-lead">A <strong>rational agent</strong> selects, for each possible percept sequence, the action <strong>expected</strong> to maximize its performance measure, given the evidence in the percept sequence and its built-in knowledge.</p>
<div class="c2-cards">
  <div class="c2-card"><span class="c2-kicker">1</span><h4>Performance measure</h4><p>What counts as success.</p></div>
  <div class="c2-card"><span class="c2-kicker">2</span><h4>Prior knowledge</h4><p>What the agent knows about the environment before acting.</p></div>
  <div class="c2-card"><span class="c2-kicker">3</span><h4>Available actions</h4><p>What it is able to do.</p></div>
  <div class="c2-card"><span class="c2-kicker">4</span><h4>Percept sequence</h4><p>What it has perceived so far.</p></div>
</div>
<div class="c2-split">
  <div class="c2-callout"><strong>Rational ≠ omniscient.</strong> An omniscient agent knows the actual outcome of its actions. A rational agent maximizes <em>expected</em> performance; it can make a good decision and still get a bad outcome.</div>
  <div class="c2-callout warn"><strong>Case:</strong> a car brakes after sensing a pedestrian and a slippery road, and is hit from behind. Judge the choice with the percepts, knowledge, actions and safety measure available at decision time — not with hindsight.</div>
</div>
<p>Rational agents also <strong>gather information</strong> (look before crossing), <strong>learn</strong> from what they perceive, and become more <strong>autonomous</strong> as their behaviour depends more on their own experience than on built-in knowledge.</p>
"""

PERFORMANCE = """
<p class="c2-lead">Design performance measures around <strong>what you want in the environment</strong>, not around how you think the agent should behave.</p>
<div class="table-wrap"><table>
<thead><tr><th>Lens</th><th>Vacuum example</th><th>Delivery-robot example</th><th>Question it answers</th></tr></thead>
<tbody>
<tr><td>Goal</td><td>Both rooms clean.</td><td>Parcel delivered.</td><td>What outcome do we want?</td></tr>
<tr><td>Performance measure</td><td>Clean floor over time, energy used, no collisions.</td><td>Weighted safety, delivery time, battery, pedestrian comfort.</td><td>How do we judge behaviour in the environment?</td></tr>
<tr><td>Training signal (reward / loss)</td><td>+1 per dirt unit sucked (risky proxy).</td><td>−1 per minute late.</td><td>What feedback guides learning — and could it be gamed?</td></tr>
</tbody></table></div>
<div class="c2-split">
  <div class="c2-callout warn"><strong>Proxy trap:</strong> reward a vacuum for <em>sucking dirt</em> and it may dump dirt and suck it again. Reward a support bot for <em>fast replies</em> and accuracy may fall. When a measure becomes a target, it can stop measuring what you wanted.</div>
  <div class="c2-callout"><strong>Multi-objective measures</strong> combine criteria with weights: U = Σ w<sub>k</sub> · score<sub>k</sub>. The weights are a value judgement — who decides them is a design and ethics question.</div>
</div>
<p class="c2-small">Simulation 2 lets you change these weights and watch the rational choice change.</p>
"""

PEAS = """
<p class="c2-lead">Before designing an agent, specify its <strong>task environment</strong> with PEAS. Changing any of the four changes the design problem.</p>
<div class="table-wrap"><table>
<thead><tr><th>Agent</th><th>Performance measure</th><th>Environment</th><th>Actuators</th><th>Sensors</th></tr></thead>
<tbody>
<tr><td>Automated taxi</td><td>Safe, fast, legal, comfortable trip; profit</td><td>Roads, traffic, pedestrians, customers, weather</td><td>Steering, accelerator, brake, indicator, horn, display</td><td>Cameras, lidar, radar, GPS, speedometer, odometer</td></tr>
<tr><td>Two-room vacuum</td><td>Clean rooms, few actions, no collisions</td><td>Rooms A and B, dirt</td><td>Left, Right, Suck</td><td>Location, dirt sensor</td></tr>
<tr><td>Software test assistant</td><td>Required cases covered, failing tests found, developer time saved</td><td>Repository, CI system, developers</td><td>Run tests, post PR comment, open issue</td><td>Diff, test reports, webhooks</td></tr>
<tr><td>Campus delivery robot</td><td>Correct item, no collisions, on time, battery reserve</td><td>Hallways, doors, people, charging point</td><td>Wheels, stop, display or sound</td><td>Position estimate, proximity, camera, battery level</td></tr>
</tbody></table></div>
<div class="c2-callout tip">For software agents, <strong>sensors</strong> are inputs (records, API responses, test results) and <strong>actuators</strong> are outputs (database writes, messages, tool calls). Consequential actions — refunds, clinical recommendations, deployments — need a human gate.</div>
"""

PROPERTIES = """
<p class="c2-lead">Seven independent questions classify a task environment. Each answer has a <strong>design consequence</strong>.</p>
<div class="table-wrap"><table>
<thead><tr><th>Dimension</th><th>Question</th><th>Example</th><th>Design consequence</th></tr></thead>
<tbody>
<tr><td>Fully / partially observable</td><td>Do sensors give the complete relevant state?</td><td>Chess · Poker</td><td>Partial → keep internal state or beliefs.</td></tr>
<tr><td>Deterministic / stochastic</td><td>Is the next state fully determined by the current state and action?</td><td>Crossword · Taxi driving</td><td>Stochastic → probabilities, expected utility, contingencies.</td></tr>
<tr><td>Episodic / sequential</td><td>Does the current decision affect future decisions?</td><td>Defect image classifier · Chess</td><td>Sequential → look ahead or learn long-term value.</td></tr>
<tr><td>Static / dynamic</td><td>Can the world change while the agent deliberates?</td><td>Crossword · Traffic</td><td>Dynamic → decide fast, re-sense often.</td></tr>
<tr><td>Discrete / continuous</td><td>Are states, time and actions countable?</td><td>Chess · Steering angle</td><td>Continuous → control, discretization or approximation.</td></tr>
<tr><td>Single / multi-agent</td><td>Do other agents' goals affect performance?</td><td>Crossword · Chess, traffic</td><td>Multi → model, compete or cooperate with others.</td></tr>
<tr><td>Known / unknown</td><td>Does the agent know the rules — the outcomes of its actions?</td><td>Chess · A new video game</td><td>Unknown → explore and learn.</td></tr>
</tbody></table></div>
<p class="c2-small">Known ≠ observable: solitaire is known but partially observable; a new video game can be fully observable on screen but unknown. The hardest case is partially observable, stochastic, sequential, dynamic, continuous, multi-agent and unknown — which describes driving a taxi.</p>
"""

STRUCTURE = """
<p class="c2-lead"><strong>Agent = architecture + program.</strong> The <strong>agent function</strong> is the abstract mapping from percept sequences to actions; the <strong>agent program</strong> implements it; the <strong>architecture</strong> is the computing device with physical sensors and actuators that runs the program.</p>
<div class="demo c2-sim" data-demo="program-trace"></div>
"""

TYPES = """
<p class="c2-lead">Each agent is a stack of abilities over the same world. Dashed plates are abilities it does not have.</p>
<div class="demo c2-sim" data-demo="arch-diagrams"></div>
"""

AGENT_TABLE = """
<p class="c2-lead">Read it from top to bottom: each agent keeps the abilities of the one above and adds <strong>one new part</strong>. The learning agent is different. It can be built around any of the other four.</p>
<div class="table-wrap"><table>
<thead><tr><th>Agent</th><th>How does it choose an action?</th><th>Memory</th><th>Looks ahead</th><th>Compares outcomes</th><th>Improves itself</th><th>Where it fails</th><th>Example</th></tr></thead>
<tbody>
<tr><td><strong>1 Simple reflex</strong></td><td>The first <strong>rule</strong> that fits the current percept</td><td>no</td><td>no</td><td>no</td><td>no</td><td>If one percept is not enough. It can repeat the same moves for ever.</td><td>Smoke alarm, automatic door</td></tr>
<tr><td><strong>2 Model-based reflex</strong></td><td>A rule that fits the <strong>internal state</strong></td><td class="c2-good">yes</td><td>no</td><td>no</td><td>no</td><td>If the model is wrong. A new task needs new rules.</td><td>Car that remembers a hidden cyclist</td></tr>
<tr><td><strong>3 Goal-based</strong></td><td>The first step of a <strong>plan</strong> that reaches the goal</td><td class="c2-good">yes</td><td class="c2-good">yes</td><td>no</td><td>no</td><td>If several plans reach the goal. It can not say which one is better.</td><td>Navigation to a destination</td></tr>
<tr><td><strong>4 Utility-based</strong></td><td>The action with the <strong>highest expected utility</strong></td><td class="c2-good">yes</td><td class="c2-good">yes</td><td class="c2-good">yes</td><td>no</td><td>If the numbers for utility or risk are wrong. It also needs the most calculation.</td><td>Delivery app that weighs time against risk</td></tr>
<tr><td><strong>5 Learning</strong></td><td>As the agent inside, which <strong>feedback</strong> changes step by step</td><td colspan="3">depends on the agent inside (1 to 4)</td><td class="c2-good">yes</td><td>If there is too little experience, or if the feedback rewards the wrong thing.</td><td>Music app that learns your taste</td></tr>
</tbody></table></div>
<div class="c2-split">
<div class="c2-callout"><strong>One question for each agent.</strong> 1: What do I see now? 2: What is the world like now? 3: What happens if I do this, and does it lead to my goal? 4: How good will the result be? 5: How can I do it better next time?</div>
<div class="c2-callout tip"><strong>Lower in the table does not mean better.</strong> Each new part costs calculation, data and work. Choose the simplest agent that does the job well enough.</div>
</div>
"""

LEARNING = """
<p class="c2-lead">A <strong>learning agent</strong> can operate in initially unknown environments and become more competent than its initial knowledge allows.</p>
<div class="architecture-flow" aria-label="Learning-agent feedback process">
  <div class="architecture-node"><small>1 · ACT</small><strong>Performance element</strong><p>Selects external actions (this is the whole agent we studied in 2.4).</p></div>
  <span class="architecture-arrow" aria-hidden="true">→</span>
  <div class="architecture-node"><small>2 · ASSESS</small><strong>Critic</strong><p>Compares percepts with a fixed performance standard and gives feedback.</p></div>
  <span class="architecture-arrow" aria-hidden="true">→</span>
  <div class="architecture-node"><small>3 · IMPROVE</small><strong>Learning element</strong><p>Uses feedback to modify the performance element.</p></div>
  <span class="architecture-arrow" aria-hidden="true">→</span>
  <div class="architecture-node"><small>4 · EXPLORE</small><strong>Problem generator</strong><p>Suggests exploratory actions that lead to new, informative experience.</p></div>
</div>
<div class="c2-split">
  <div class="c2-callout"><strong>Example:</strong> a shopping recommender (performance element) shows products; purchases and ratings are compared with a business standard (critic); the ranking model is updated (learning element); occasionally new products are shown to learn about them (problem generator).</div>
  <div class="c2-callout tip"><strong>One concrete learning element:</strong> Q-learning keeps a value Q(s,a) for each state–action pair and updates it from reward r:<br><code>Q(s,a) ← Q(s,a) + α [ r + γ·max Q(s′,·) − Q(s,a) ]</code><br>The architecture is broader than reinforcement learning: supervised learning, rule learning and model updates also fit.</div>
</div>
<p class="c2-small">The performance standard must be outside the agent: an agent allowed to change its own standard could “improve” by lowering it.</p>
"""

RL_IDEA = f"""
<p class="c2-lead">The robot acts, the restaurant answers with points and a new square, and the robot remembers what paid off. Nobody tells it which move would have been right.</p>
{picture("slide_reward", "The robot sends an action, go right, to the restaurant. The restaurant answers with a reward, minus 1, and a new state, square 12. In Gymnasium this is one line: new_state, reward, ended = env.step(action). The points: plus 20 for reaching the table, minus 10 for slipping in a puddle, minus 1 for every other step.")}
<div class="c2-callout"><strong>The four components again.</strong> The rule that picks the move is the performance element, the points come from the critic, the corrected guess is the learning element, and a random move is the problem generator.</div>
"""

RL_UPDATE = f"""
<p class="c2-lead"><strong>Q(s, a)</strong> is a guess: “If I make move <em>a</em> on square <em>s</em>, how many points will follow?” After each move the robot corrects one guess.</p>
{picture("slide_surprise", "Its guess was 4. What it got is worth 8: the reward minus 1 plus 0.9 times 10, the best guess of the next square. The surprise is 8 minus 4, so 4. The new guess is 4 plus 0.5 times 4, so 6. Below, the value travels back from the table, one square per delivery: after 1, 3 and 12 deliveries more squares in front of the table have a high value.")}
<div class="c2-callout tip"><strong>The same in one line:</strong> <code>Q(s,a) ← Q(s,a) + α [ r + γ·max Q(s′,·) − Q(s,a) ]</code><br>α = 0.5 is how much of the surprise it believes. γ = 0.9 is how much later points still count.</div>
"""

ALWAYS_ON = """
<p class="c2-lead">Modern software agents often run <strong>continuously</strong>: they wake on events or schedules, coordinate with other agents, call tools and keep memory. The classical agent ideas still apply — they just need more guardrails.</p>
<svg class="c2-aon" viewBox="0 0 640 320" role="img" aria-label="Always-on agentic system architecture">
  <text x="20" y="22" class="c2-aon-head">TRIGGERS</text>
  <rect x="16" y="34" width="132" height="44" rx="10" class="c2-aon-box"></rect><text x="82" y="54" text-anchor="middle">Events · webhooks</text><text x="82" y="69" text-anchor="middle" class="c2-aon-sub">new order, failed build</text>
  <rect x="16" y="90" width="132" height="44" rx="10" class="c2-aon-box"></rect><text x="82" y="110" text-anchor="middle">Schedules</text><text x="82" y="125" text-anchor="middle" class="c2-aon-sub">every 30 min audit</text>
  <rect x="16" y="146" width="132" height="44" rx="10" class="c2-aon-box"></rect><text x="82" y="166" text-anchor="middle">Messages</text><text x="82" y="181" text-anchor="middle" class="c2-aon-sub">from people or agents</text>
  <path d="M148 56 C 200 60, 220 120, 250 140" class="c2-aon-link"></path><path d="M148 112 L 250 150" class="c2-aon-link"></path><path d="M148 168 C 200 168, 220 162, 250 160" class="c2-aon-link"></path>
  <circle cx="320" cy="160" r="78" class="c2-aon-ring"></circle>
  <circle cx="320" cy="160" r="66" class="c2-aon-core"></circle>
  <text x="320" y="132" text-anchor="middle" class="c2-aon-head">AGENT RUNTIME</text>
  <text x="320" y="152" text-anchor="middle">perceive → plan</text><text x="320" y="170" text-anchor="middle">→ act → observe</text>
  <text x="320" y="190" text-anchor="middle" class="c2-aon-sub">loop never ends</text>
  <circle r="6" class="c2-aon-dot"><animateMotion dur="4s" repeatCount="indefinite" path="M320 82 A78 78 0 1 1 319.9 82"></animateMotion></circle>
  <rect x="232" y="250" width="176" height="40" rx="10" class="c2-aon-box"></rect><text x="320" y="268" text-anchor="middle">Memory</text><text x="320" y="283" text-anchor="middle" class="c2-aon-sub">short-term context · long-term store</text>
  <path d="M320 226 L320 250" class="c2-aon-link"></path>
  <text x="470" y="22" class="c2-aon-head">ACTIONS &amp; CONTROLS</text>
  <rect x="470" y="34" width="154" height="44" rx="10" class="c2-aon-box"></rect><text x="547" y="54" text-anchor="middle">Tools (actuators)</text><text x="547" y="69" text-anchor="middle" class="c2-aon-sub">APIs, messages, devices</text>
  <rect x="470" y="90" width="154" height="44" rx="10" class="c2-aon-guard"></rect><text x="547" y="110" text-anchor="middle">Guardrails</text><text x="547" y="125" text-anchor="middle" class="c2-aon-sub">permissions, budgets, limits</text>
  <rect x="470" y="146" width="154" height="44" rx="10" class="c2-aon-human"></rect><text x="547" y="166" text-anchor="middle">Human approval gate</text><text x="547" y="181" text-anchor="middle" class="c2-aon-sub">consequential actions</text>
  <rect x="470" y="202" width="154" height="44" rx="10" class="c2-aon-box"></rect><text x="547" y="222" text-anchor="middle">Audit log · metrics</text><text x="547" y="237" text-anchor="middle" class="c2-aon-sub">observability</text>
  <rect x="470" y="258" width="154" height="40" rx="10" class="c2-aon-guard"></rect><text x="547" y="282" text-anchor="middle">⏻ Kill switch</text>
  <path d="M390 140 C 430 100, 440 60, 470 56" class="c2-aon-link"></path><path d="M392 152 L470 112" class="c2-aon-link"></path><path d="M392 164 L470 168" class="c2-aon-link"></path><path d="M388 182 C 430 210, 440 222, 470 224" class="c2-aon-link"></path>
</svg>
<div class="table-wrap"><table>
<thead><tr><th>Classical agent idea</th><th>In an always-on agentic system</th></tr></thead>
<tbody>
<tr><td>Percept</td><td>Event, message, tool result, timer</td></tr>
<tr><td>Actuator / action</td><td>Tool or API call, message to a person or agent</td></tr>
<tr><td>Internal state</td><td>Persistent memory and shared blackboard</td></tr>
<tr><td>Performance measure</td><td>Service objectives (on-time %, error rate, cost), audited outcomes</td></tr>
<tr><td>Multi-agent environment</td><td>Coordinator plus specialist agents with separate permissions</td></tr>
</tbody></table></div>
<div class="c2-callout warn"><strong>A large language model is a model, not automatically an agent.</strong> It can be the decision component of an agent program; the system still needs defined percepts, actions, a performance measure, permissions and a human who owns the outcome. You can build one yourself with LangChain in the restaurant extension of the labs.</div>
"""

LAB_ROUTE = f"""
<p class="c2-lead">One robot must deliver parcels on a campus that it does not know. In each lab it gets <strong>one new ability</strong>, and you write it.</p>
{picture("slide_road", "The path of one robot through five labs. Lab 1: it reacts to what it senses. Lab 2: it knows what counts as success. Lab 3: it remembers, plans and compares. Lab 4: it learns from experience. Lab 5: it is tested and repaired.", "robot_labs/art", "lab-road")}
<div class="c2-flowrow lab-stages">
  <div><strong>1 Observe</strong><p>What does the agent perceive, and what is its goal?</p></div><span>→</span>
  <div><strong>2 Predict</strong><p>Write down what it will do, before you press Run.</p></div><span>→</span>
  <div><strong>3 Experiment</strong><p>Change one thing, run it, and note the numbers.</p></div><span>→</span>
  <div><strong>4 Explain</strong><p>Connect the result with the idea from the lecture.</p></div>
</div>
<div class="c2-split lab-times">
<div><h3>One day, five hours</h3><div class="table-wrap"><table><tbody>
<tr><td>0–45 min</td><td>Lab 1</td></tr><tr><td>45–90</td><td>Lab 2</td></tr><tr><td>90–105</td><td>Break</td></tr><tr><td>105–180</td><td>Lab 3</td></tr><tr><td>180–195</td><td>Break</td></tr><tr><td>195–270</td><td>Lab 4</td></tr><tr><td>270–300</td><td>Lab 5: repair and poster. The presentations (15 min) open the next class.</td></tr>
</tbody></table></div></div>
<div><h3>Or four classes of 90 minutes</h3><div class="table-wrap"><table><tbody>
<tr><td>Class 1</td><td>Lab 1 and Lab 2</td></tr><tr><td>Class 2</td><td>Lab 3, then 15 min to compare the results of the class</td></tr><tr><td>Class 3</td><td>Lab 4, then 15 min to form the groups for Lab 5</td></tr><tr><td>Class 4</td><td>Lab 5, with more time for the presentations and questions</td></tr>
</tbody></table></div></div>
</div>
"""

LAB_CARDS = [
    {
        "short": "Explore and build", "title": "Explore and build an intelligent agent", "minutes": 45, "marks": 10, "colour": "#c9451f",
        "idea": "The robot learns to sense and to act. It has no memory and no plan yet.",
        "simulations": [[1, "Open Simulation 1"]], "notebook": "Lab_01_Explore_and_Build_an_Agent.ipynb", "place": "Jupyter, VS Code or Colab",
        "objectives": ["Name environment, percepts, actions, sensors and actuators", "Explain how the percept leads to the action", "See what the agent cannot know"],
        "tasks": ["Fill in the observation table for the agent of Simulation 1", "Predict and test four situations: an obstacle, a small sensor range, missing information, a changed world", "Write the loop <b>sense, decide, act</b> and one rule (5 lines)", "Build a campus on which your robot fails", "Draw the loop of your robot"],
        "questions": ["What does the percept <em>not</em> tell the robot?", "Why does it repeat the same mistake?", "Can an agent be intelligent if it cannot observe the entire environment?"],
        "submit": ["Observation table and predictions", "Your three code cells with the replay", "Your diagram with an explanation"],
    },
    {
        "short": "Rationality and PEAS", "title": "Evaluate rationality and design a PEAS specification", "minutes": 45, "marks": 15, "colour": "#087f8c",
        "idea": "The robot learns what counts as success. You decide it, with numbers.",
        "simulations": [[2, "Open Simulation 2"], [3, "Open Simulation 3"]], "notebook": "Lab_02_Rationality_and_PEAS.ipynb", "place": "Jupyter, VS Code or Colab",
        "objectives": ["Write a PEAS specification for a real task", "Turn a performance measure into code", "Classify a task environment and give reasons"],
        "tasks": ["Write the PEAS card of the delivery robot", "Predict the route for three missions, then check it in Simulation 2", "Write <code>measure</code> and <code>best_route</code> (2 lines)", "Find weights that make each of the three routes the best one", "Classify the environment on seven properties"],
        "questions": ["Which agent is more rational: the fast one or the safe one?", "Was the decision wrong if the robot had bad luck?", "Is the fastest agent always the most rational agent?"],
        "submit": ["PEAS card", "Three weight experiments with reasons", "Classification with one reason for each property"],
    },
    {
        "short": "Five architectures", "title": "Compare five agent architectures", "minutes": 75, "marks": 25, "colour": "#2468b4",
        "idea": "The same robot gets five different minds. You find out when each one is the best.",
        "simulations": [[4, "Open Simulation 4, guided", "guided"]], "notebook": "Lab_03_Five_Agent_Architectures.ipynb", "place": "Jupyter, VS Code or Colab",
        "objectives": ["Predict which architecture fails in a given world, and why", "Write the one line that makes each architecture different", "Compare agents fairly: same world, same measure"],
        "tasks": ["Write five predictions before anything runs", "Do the six guided experiments A to F and save every run", "Copy your results table into the notebook", "Write one decision line for each of the five robots, then start your own race", "Explain two decisions with the decision inspector", "Solve one problem in challenge mode"],
        "questions": ["Which information was available to the agent?", "Why did it choose this action, and what happened next?", "Is one architecture always the best?"],
        "submit": ["Predictions, results and explanations", "Five robots and the race", "Your conclusion: when is each architecture enough?"],
    },
    {
        "short": "Train an agent", "title": "Build and train a learning agent", "minutes": 75, "marks": 25, "colour": "#a06a00",
        "idea": "The robot gets no map and no rules. It becomes better with practice, and you write the practice.",
        "simulations": [[5, "Open Simulation 5"]], "notebook": "Lab_04_Train_a_Learning_Agent.ipynb", "place": "Google Colab, with Gymnasium",
        "objectives": ["Find the four components of a learning agent in running code", "Write a small Q-learning agent", "Show with a graph and a test that it really learned"],
        "tasks": ["Match the four components with Simulation 5", "Write <code>choose</code>, <code>learn</code> and <code>train</code> (6 lines)", "Change one setting at a time: learning rate, curiosity, reward, penalty, practice runs", "Draw the points and the steps per practice run", "Test the robot before and after the practice", "Open a door: which robots find the shorter way?"],
        "questions": ["Why can more points mean that nothing got better?", "What happens when the robot stops exploring?", "Which learning agent does not use rewards?"],
        "submit": ["Your three functions", "Three experiments with prediction and reason", "Graphs, the test before and after, your explanation"],
    },
    {
        "short": "Agent challenge", "title": "Evaluate an agent and solve a challenge", "minutes": 45, "marks": 15, "colour": "#0b7d5c",
        "idea": "Five robots are in the repair shop. Each group finds out why one of them fails, and repairs it.",
        "simulations": [[4, "Simulation 4, challenge mode", "challenge"]], "notebook": "Lab_05_Agent_Evaluation_and_Challenge.ipynb", "place": "Groups of three or four",
        "objectives": ["Choose an architecture for a problem and defend it", "Define the performance measure before the test", "Say honestly where the agent still fails"],
        "tasks": ["Choose one robot: unknown maze, speed against safety, a robot that loops, invisible glass walls, or a learner that learns nothing", "Watch it fail, and predict what a change will do", "Repair it and note every version", "Test it under new conditions", "Present your poster in two minutes"],
        "questions": ["Which assumption of your robot is no longer true in the new test?", "Which result would convince a customer?", "When would you choose the simplest agent on purpose?"],
        "submit": ["Versions and test tables", "The poster: problem, architecture, measure, result, limitation", "A two-minute presentation"],
    },
]


def lab_cards():
    cards = [{**card, "quiz": CHECKPOINTS[n], "tools": f"ch2_lab{n}_tools.py"} for n, card in enumerate(LAB_CARDS, 1)]
    data = json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")
    return (
        '<p class="c2-lead">Choose a lab. The button opens its simulation, and a second button brings you back here.</p>'
        f'<div class="demo c2-sim" data-demo="lab-cards"><script type="application/json" data-labs>{data}</script></div>'
        '<p class="c2-small lab-note">All files are in <code>labs/02_Intelligent_Agents/</code>. Keep a notebook and its tools file in the same folder. As homework before Lab 1 you can do <code>Tutorial_01_Intelligent_Agent_Design.ipynb</code> (30 min). '
        'Fast students find three more notebooks in <code>extensions/</code>: a restaurant with a rule, a language and a learning waiter (LangChain, 90 min), a robot vacuum (90 min), and an agent that writes notebooks. The last slides of this chapter show what to expect in each of them.</p>'
    )


CODING = """
<p class="c2-lead">Each of these concepts is only one or two lines of Python. Can you still write them without the guide?</p>
<div class="table-wrap"><table>
<thead><tr><th>Concept</th><th>Coding challenge</th><th>In the code</th><th>Where</th></tr></thead>
<tbody>
<tr><td>Agent loop</td><td>Sense, decide and act until the trip is over</td><td><code>run_robot</code></td><td>Lab 1, Task 1</td></tr>
<tr><td>Simple reflex</td><td>Take the first open direction</td><td><code>reflex_robot</code></td><td>Lab 1, Task 2 · Lab 3, Task 1</td></tr>
<tr><td>PEAS</td><td>Describe a task environment as data</td><td><code>peas</code></td><td>Lab 2, Task 1</td></tr>
<tr><td>Performance measure</td><td>Weight times score, for every criterion</td><td><code>measure</code></td><td>Lab 2, Task 2</td></tr>
<tr><td>Model-based</td><td>Make squares expensive that were visited before</td><td><code>MemoryRobot</code></td><td>Lab 3, Task 2</td></tr>
<tr><td>Goal-based</td><td>Do the first step of the plan, then plan again</td><td><code>GoalRobot</code></td><td>Lab 3, Task 3</td></tr>
<tr><td>Utility-based</td><td>What a plan earns minus what it costs</td><td><code>UtilityRobot</code></td><td>Lab 3, Task 4</td></tr>
<tr><td>Explore or exploit</td><td>Mostly the best known move, sometimes a new one</td><td><code>choose</code></td><td>Lab 4, Task 1</td></tr>
<tr><td>Learning</td><td>Correct a guess with the surprise</td><td><code>learn</code>, <code>train</code></td><td>Lab 4, Tasks 2 and 3</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>The search comes later.</strong> The goal-based robot uses a ready-made <code>shortest_path</code>. You write that function yourself in Chapter 3.</div>
"""

DELIVERABLES = """
<p class="c2-lead">Running a simulation earns no marks by itself. Marks are for predictions, observations and reasons.</p>
<div class="c2-split">
<div class="table-wrap lab-marks"><table>
<thead><tr><th>Laboratory component</th><th>Marks</th></tr></thead>
<tbody>
<tr><td>Lab 1: Explore and build an agent</td><td>10</td></tr>
<tr><td>Lab 2: Rationality and PEAS</td><td>15</td></tr>
<tr><td>Lab 3: Five architectures</td><td>25</td></tr>
<tr><td>Lab 4: Learning agent</td><td>25</td></tr>
<tr><td>Lab 5: Agent challenge</td><td>15</td></tr>
<tr><td>Laboratory notebook and reflection</td><td>10</td></tr>
<tr><td><strong>Total</strong></td><td><strong>100</strong></td></tr>
</tbody></table><p class="c2-small">Suggested marks. The last section of every notebook shows how its own marks are divided.</p></div>
<div>
<h3>Full marks look like this</h3>
<ul>
  <li>The prediction was written <strong>before</strong> the run, with a reason. It may be wrong.</li>
  <li>The result has numbers: steps, score, number of trips.</li>
  <li>The explanation says what the agent knew and why it chose this action.</li>
  <li>The limitation is honest: a condition in which the agent fails.</li>
</ul>
<h3>Check before you hand in</h3>
<ul>
  <li>Run the whole notebook once from top to bottom. All outputs are visible.</li>
  <li>Write down where AI or a classmate helped you. You must be able to explain every line.</li>
  <li>Reflection: one page for each lab. What did you expect, what happened, and what changed your mind?</li>
</ul>
</div>
</div>
"""

REVIEW = """
<div class="c2-split">
<div>
<h3>Exam-style review questions</h3>
<ol>
  <li>Distinguish an agent function from an agent program and from the architecture. Why is a table-driven agent impractical?</li>
  <li>“A rational agent always succeeds.” Criticize this statement using the definition of rationality and one example.</li>
  <li>Write PEAS for an automated taxi and classify its task environment on all seven dimensions with justification.</li>
  <li>Compare goal-based and utility-based agents. When does a goal alone fail to choose the best action?</li>
  <li>Draw the learning-agent architecture. Explain the role of the critic and why its performance standard must be fixed.</li>
  <li>Give a poorly chosen performance measure for a software agent and the behaviour it might encourage.</li>
  <li>An always-on customer-support agent can issue refunds. Which classical agent concepts help you design its permissions and human approval rules?</li>
</ol>
</div>
<div>
<h3>Further reading</h3>
<ul>
  <li>Russell, S. &amp; Norvig, P. <em>Artificial Intelligence: A Modern Approach</em>, Chapter 2 “Intelligent Agents” (core text for this chapter).</li>
  <li>Sutton, R. &amp; Barto, A. <em>Reinforcement Learning: An Introduction</em>, Chapter 6 (Q-learning) — more about the method of Lab 4.</li>
  <li>Pokhara University CMP 342 syllabus, Chapter 2 — the prescribed scope comes first; enrichment supports it.</li>
</ul>
<div class="c2-callout tip"><strong>Next chapter:</strong> goal-based agents need <em>search</em>. Chapter 3 formalizes problem-solving agents and the BFS, DFS and A* algorithms you already used in Simulation 4.</div>
</div>
</div>
"""

# ---------------------------------------------------------------------------
# Checkpoints
# ---------------------------------------------------------------------------

CHECK_21 = [
    mcq("A robot vacuum's bump sensor reports a collision. In agent terms, that report is a…", ["Percept", "Action", "Actuator", "Performance measure"], 0,
        "It is sensor input at one time step — a percept. The wheels are actuators; “turn left” would be an action."),
    mcq("In Simulation 1 the agent has sensor range 3 and no memory. A hidden obstacle is two cells ahead. What happens?",
        ["It steers around it because it is within range", "It bumps into it, turns, and may bump into it again later", "It stops forever", "It remembers the obstacle after the bump"], 1,
        "Hidden obstacles never appear in a percept, so range does not help. Without internal state the bump is forgotten once the percept changes.", kind="predict"),
    mcq("Which statement about the agent function is true?", ["It maps only the current percept to an action", "It maps any complete percept sequence to an action", "It is the physical robot", "It is the same thing as the agent program"], 1,
        "The agent function is the abstract mapping from percept sequences to actions; a program implements it on an architecture."),
    mcq("A customer-support chatbot's environment includes…", ["Only its model weights", "Users, conversations and the tools or APIs it can call", "Only its training data", "Nothing — software agents have no environment"], 1,
        "Software agents have environments too. Their sensors are inputs (messages, API results); their actuators are outputs (replies, tool calls)."),
]

CHECK_22 = [
    mcq("An autonomous car brakes hard for a child-shaped shadow that turns out to be a plastic bag. Was braking rational?",
        ["No — there was no child", "Yes, if braking maximized expected performance given its percepts and knowledge", "Only if no car was behind it", "Rationality cannot be judged for vehicles"], 1,
        "Rationality is judged with the information available at decision time, not with hindsight. Rationality does not require omniscience."),
    mcq("A vacuum agent gets +1 for every unit of dirt it sucks up. What failure might this measure encourage?",
        ["Cleaning too slowly", "Dumping dirt and sucking it up again", "Never moving", "Running out of battery"], 1,
        "Measure outcomes in the environment (a clean floor over time), not activity. Rewarding the action invites gaming the measure."),
    mcq("In Simulation 2 the robot chooses the route with the highest expected utility, but an unexpected obstacle causes an incident. This shows…",
        ["The agent was irrational", "A rational decision can have a bad outcome", "The weights must have been wrong", "Expected utility is meaningless"], 1,
        "Rational ≠ successful. Judge the decision by its expected performance; judge the policy over many trials.", kind="predict"),
    mcq("EU(a) = 0.7 × 80 + 0.2 × 50 + 0.1 × 0. What is EU(a)?", ["56", "66", "70", "43"], 1,
        "0.7 × 80 = 56; 0.2 × 50 = 10; 0.1 × 0 = 0. The sum is 66."),
]

CHECK_24 = [
    debug("This reflex vacuum agent never cleans room A. Which line is the bug?", [
        "def reflex_vacuum_agent(percept):",
        "    location, status = percept",
        '    if location == "A":',
        '        return "Right"',
        '    elif status == "Dirty":',
        '        return "Suck"',
        "    else:",
        '        return "Left"',
    ], 2, "Rule order matters: the dirt check must come first. Here a dirty room A always triggers “Right”."),
    debug("This model-based agent's internal state is wrong. Which line is the bug?", [
        "def model_based_agent(percept, memory):",
        "    location, status = percept",
        "    memory[status] = location",
        '    if status == "Dirty":',
        '        return "Suck"',
        '    if all(memory.get(room) == "Clean" for room in "AB"):',
        '        return "NoOp"',
        '    return "Right" if location == "A" else "Left"',
    ], 2, "The model must record the status of each location: memory[location] = status. Swapping key and value breaks the agent's model of the world, so it never stops."),
    mcq("In the U-shaped trap of Simulation 4 the beacon points east into a pocket. Which agent is most likely to loop forever?",
        ["Simple reflex", "Model-based", "Goal-based (BFS)", "Utility-based"], 0,
        "It has no memory, so it repeats the same rules in the same situations. Visit counts (model-based) or a plan (goal-based) break the loop.", kind="predict"),
    mcq("Both a goal-based and a utility-based agent reach the goal. Why might the utility-based agent take a longer path?",
        ["It is broken", "Its utility counts costs and rewards, so a detour for a coin or around a hazard can be worth more", "It does not know the goal", "Longer paths are always better"], 1,
        "A goal is binary (reached or not). A utility function ranks outcomes, so it can trade path length against reward and risk."),
    mcq("Which situation requires internal state?",
        ["A thermostat reading the current room temperature", "A vacuum that senses only its current room and must know which rooms are already clean", "A chess program that sees the whole board", "A calculator"], 1,
        "Internal state is needed when relevant parts of the world are not observable in the current percept."),
]

CHECK_25 = [
    mcq("Which component judges how well the agent is doing against a fixed performance standard?", ["Performance element", "Critic", "Learning element", "Problem generator"], 1,
        "The critic provides feedback; the learning element uses that feedback to change the performance element."),
    mcq("Why must the performance standard be outside the agent's control?", ["To save memory", "Otherwise the agent could lower the standard instead of improving its behaviour", "Because critics are slow", "It should not be"], 1,
        "If the agent could edit its own standard, “improvement” could mean redefining success."),
    mcq("Q(s,a) = 2.0, α = 0.5, r = −1, γ = 0.9, max Q(s′,·) = 4.0. What is the new Q(s,a)?", ["2.3", "2.6", "1.5", "3.3"], 0,
        "Target = −1 + 0.9 × 4.0 = 2.6. New Q = 2.0 + 0.5 × (2.6 − 2.0) = 2.3."),
    mcq("You set ε = 0 from the start and train the maze agent. What is the risk?", ["Learning becomes too fast", "It may never discover a better route because it stops exploring", "Q-values become positive", "Nothing changes"], 1,
        "Without the problem generator's exploration, the agent repeats whatever looked best first. Try it in Simulation 5.", kind="predict"),
    mcq("A program gets 10,000 photos, and each one is marked “cat” or “dog”. It learns to name new photos. Which style of learning is this?", ["Learning from answers (supervised)", "Learning from patterns (unsupervised)", "Learning from points (reinforcement)", "No learning at all"], 0,
        "Every example comes with the right answer. Without the marks it would be learning from patterns. Points would only say how good its own answer was."),
    mcq("A robot draws where each move leads and plans its way before it walks. Which style of reinforcement learning is this?", ["It learns values", "It learns habits", "It learns a map", "It learns from answers"], 2,
        "This is model-based learning: the robot keeps a model of the world and plans with it. Values are numbers for moves, and habits are how much it likes each move."),
]

FINAL = [
    mcq("For an automated taxi, “passenger comfort” belongs to which PEAS element?", ["Performance measure", "Environment", "Actuators", "Sensors"], 0,
        "It is part of how behaviour is judged, so it belongs to the performance measure."),
    mcq("Solving a printed crossword puzzle is…", ["Fully observable, deterministic, static, discrete", "Partially observable, stochastic, dynamic, continuous", "Fully observable, stochastic, dynamic, discrete", "Partially observable, deterministic, static, continuous"], 0,
        "The whole grid is visible, nothing changes unless you write, and letters and squares are discrete."),
    mcq("Poker is partially observable because…", ["the cards are shuffled", "opponents' cards are hidden", "betting is sequential", "there are several players"], 1,
        "Observability is about whether the sensors reveal the relevant state. Shuffling makes it stochastic; several players make it multi-agent."),
    mcq("Which statement is FALSE?", ["A rational agent maximizes expected performance", "A rational agent must know the outcomes of its actions in advance", "Rationality depends on the percept sequence", "Gathering information can be a rational action"], 1,
        "That describes omniscience, which rationality does not require."),
    debug("This thermostat switches the heater on and off every few seconds. Which line is the bug?", [
        "def thermostat(temp, target=20):",
        "    if temp < target - 0.5:",
        '        return "HEAT_ON"',
        "    if temp > target - 0.5:",
        '        return "HEAT_OFF"',
        '    return "NO_CHANGE"',
    ], 3, "Both rules use target − 0.5, so there is no dead band and the heater chatters around 19.5 °C. The off rule should use target + 0.5."),
    mcq("In Simulation 6 the autonomy level is “Suggest only” during rush hour. What happens?", ["Agents act faster", "The approval queue grows and customers wait: human review becomes the bottleneck", "Refunds are paid automatically", "Nothing changes"], 1,
        "Human gates protect consequential actions but cost time. Designers choose limits that balance risk and throughput.", kind="predict"),
    mcq("A language model that only answers questions, with no tools or memory, is best described as…", ["A complete multi-agent system", "A model that can be the decision component of an agent whose only actuator is text output", "A goal-based robot", "Not software"], 1,
        "An agent needs percepts, actions and a performance measure. The model can sit inside the agent program."),
    mcq("A table-driven vacuum agent with |P| = 4 possible percepts and a lifetime of T = 20 steps needs about how many table entries?", ["80", "about 1.5 × 10¹²", "20", "400"], 1,
        "Σ 4ᵗ for t = 1…20 ≈ 1.47 × 10¹². That is why we write compact agent programs instead of tables."),
    mcq("For a static, fully observable environment where the right action depends only on the current state, the simplest adequate design is…", ["A learning agent", "A simple reflex agent", "A utility agent with probabilities", "A multi-agent coordinator"], 1,
        "Add memory, planning, utilities or learning only when the environment or the measure requires them."),
    mcq("A recommender is rewarded on clicks only. Clicks rise while purchases and trust fall. This is…", ["Rational behaviour under the true goal", "A proxy measure diverging from the real objective", "A partially observable environment", "A sensor fault"], 1,
        "The agent optimizes what it is measured on. Fix the performance measure, not the agent."),
]


# ---------------------------------------------------------------------------
# The deck
# ---------------------------------------------------------------------------

SECTIONS = [("2.1", "Agents and environments"), ("2.2", "Rationality"), ("2.3", "Task environments"),
            ("2.4", "Structure of agents"), ("2.5", "Learning agents")]


def build_chapter2_slides():
    from section_break import section_break  # here, because section_break imports this module

    s = []

    def add_break(done, **kw):
        s.append(section_break(SECTIONS, done, **kw))

    def add(title, body, notes, demo=""):
        s.append({"title": title, "body": body, "notes": render_notes(notes), "demo": demo})

    add("Intelligent Agents", COVER, note(
        "Welcome to Chapter 2. Today we stop treating artificial intelligence as one mysterious thing and start describing it as an agent: something that perceives, decides and acts in a loop. By the end of this chapter you will not just know the definitions — you will have built agents, changed their sensors, broken them on purpose and explained why they failed.\n\nWe follow the syllabus exactly: agents and environments, rationality and performance measures, task environments, the structure and types of agent programs, and learning agents. Each section ends with a short checkpoint, and the chapter finishes with two labs of 90 minutes where you build your own agents in Python.",
        "A robot vacuum, Google Maps re-routing you around traffic, and a CI bot that comments on your pull request are all agents with sensors, actions and a measure of success.",
        "An agent is like a driver: eyes and ears are sensors, hands and feet are actuators, and the driving rules plus experience form the program.",
        "Name one system you used today that seemed to “decide” something. What did it sense, and what did it do?",
        "Any system with clear inputs and actions: navigation app (GPS, traffic → route), spam filter (email text → move to spam), thermostat (temperature → heater).",
        "AI means human-like general intelligence. In this course an agent can be very simple; what matters is the perceive–decide–act structure and how we judge it.",
        "Before we start, a short word about who is teaching you.",
    ))

    add("Meet your lecturer", LECTURER, note(
        "Let me introduce myself briefly. I am Ashok Gaire. I teach, and I also work as a Data and AI Solution Engineer, on data pipelines and applied AI and machine-learning systems. I studied here: B.E. Software Engineering and M.Sc. Computer Science at NCIT.\n\nThat is why this course connects the concepts with working systems. If you have a question after class, use one of the contacts on the right.",
        "Add one short story from your own projects here: a system that behaved differently from what you expected.",
        "A trekking guide who has walked the path can tell you where people usually slip.",
        "Which part of working with AI systems would you like to hear about from practice?",
        "Answers vary. Note two or three topics on the board and come back to them when they fit a section.",
        "The lecturer has all the answers. In this chapter you test the answers yourself in the simulations.",
        "Now let's see an agent make decisions before we define anything: the lunar lander.",
    ))

    add("Opening mission • Can an agent land safely?", sim("lander",
        "Before every burn the agent imagines nine futures and fires the best one."), note(
        "Before I give you a single definition, let's watch an agent work. It senses its altitude, falling speed, drift and fuel. Then it predicts: it imagines nine possible burns and follows each one to the best landing that is still possible. Orange lines can still land safely, red ones cannot. It fires the best burn for four seconds, and then it senses again. That cycle of sensing, deciding and acting is the heart of this chapter.\n\nLook at the chart on the right. It shows the same altitude against falling speed. The hatched region means too fast to stop. A good agent falls quickly while it is safe and brakes just before the red line.\n\nWe will compare four pilots: the agent, the same agent with its eyes closed after the first plan, one of you, and nobody at all. Ask yourself what counts as a good landing: speed, distance from the pad, fuel, or time? That question is the performance measure, and we will spend a whole section on it.",
        "Reusable rocket boosters land in this way: the computer keeps re-planning the remaining descent from fresh sensor readings. Their physics and sensors are far richer than this simplified model.",
        "Braking a bicycle before a junction: you picture where you will stop, and you keep correcting because the road is never exactly what you expected.",
        "The agent and the “eyes closed” pilot start with the same plan. Why does only one of them survive a jammed thruster?",
        "The agent senses the unexpected drift and plans again. The other one follows a plan for a world that no longer exists. Sensing again after every action is what makes the difference.",
        "The agent “knows” the future. It only predicts with a model, and the jammed thruster is not in that model. It copes because it looks again.",
        "Let's name what we just saw: the agent–environment loop.",
        moves=["Agent lands: press Step through two full cycles and say sense, predict, act aloud. Then press Play.", "Around 300 m, pause on Predict. Only three of nine burns are still safe: ask why they all use the full engine.", "Fly it again and press “Jam a side thruster” halfway. Then do the same with “One plan, eyes closed” and compare.", "You land: let a volunteer fly with W, S, A and D while the class watches the red region.", "Last, run “No engine” as the baseline and ask which landing was best, and by which measure."],
    ), demo="lander")

    add("How this chapter works • Theory → visual → experiment → build", HOW, note(
        "Here is how we will work. Every topic goes through four steps. First the concept, with precise definitions you can write in an exam. Second a visual, so you can see how the parts connect. Third an experiment: a simulation where you change the environment, the sensors, the objectives or the knowledge, and watch the agent's decisions change — including making it fail. Fourth, you build it yourself in the lab.\n\nThe difference between an animation and a simulation matters. An animation shows you what happens. A simulation lets you ask why it happens and what changes when the assumptions change. That is the skill an AI engineer needs.",
        "Engineers test autonomous systems this way: simulation with edge cases and failure injection long before real deployment.",
        "Learning to drive: theory test, watching an instructor, practising in an empty car park, then driving on real roads.",
        "Which of the five outcomes do you think will be hardest, and why?",
        "Often “rational ≠ successful” and “classify on seven dimensions” feel hardest because they require judgement, not memorization.",
        "Watching a demo equals understanding it. Understanding shows when you can predict what will change when an assumption changes.",
        "Here is how the five syllabus hours fit together.",
    ))

    add("Chapter route • Five lecture hours", ROUTE, note(
        "This map shows the five syllabus hours. Each hour has one section of the syllabus, one main concept, one experiment and one checkpoint. Notice the order: we start with the agent–environment loop, define success, describe the task, choose a program, and finally let the agent learn from feedback.\n\nThe labs are separate: five notebooks of 45 to 75 minutes each, all about the same robot. The always-on multi-agent simulation is enrichment: valuable for software engineers, but it never replaces the prescribed material.",
        "A software sprint plan: each block has a goal, an activity and a check, so progress is visible.",
        "Like a recipe with stages — prepare ingredients, cook, taste, adjust — each hour builds on the previous one.",
        "Which section do you expect to matter most when you design a real agent, and why?",
        "Usually 2.2 (the performance measure) or 2.3 (the environment), because every later design choice depends on them.",
        "Agent types are the main content. In practice the measure and the environment decide which type you need.",
        "Hour 1 begins: agents and environments.",
    ))

    add("§2.1 Agents and environments • The perceive–act loop", AGENTS_ENVIRONMENTS, note(
        "An agent is anything that perceives its environment through sensors and acts upon it through actuators. A percept is what the sensors deliver at one instant. The percept sequence is the complete history of everything the agent has perceived. The agent's behaviour is described by the agent function, which maps any percept sequence to an action.\n\nWatch the robot vacuum. It works by itself in a virtual flat, and nobody steers it. First it senses: the teal scan covers only the room it is in, so it knows “A, dirty” and nothing about room B. Then it decides. Then it acts: the wheels and the suction do the work. Then the world has changed, and the next percept comes from that new world. The coloured ring around the agent is this loop: teal, amber, red, grey.\n\nNow look at the strip under the room. It is the percept sequence, growing by one entry each time round. The indigo box marks the percepts this decision really uses. With “Uses this percept only” the box holds one entry. With “Uses the percept sequence” it reaches back over earlier ones. That is what P* means in the agent function, and that choice will distinguish the agent types in section 2.4.\n\nThe third button, “Uses a utility”, adds a score. Each lap is one minute. Every minute the robot earns 1 point for every clean room and loses 1 point for every move. The utility agent does not move by habit. In a clean room it asks: how likely is new dust in the other room? Moving is worth that chance times 2 points, minus 1 point for the move. Waiting is worth 0. So it waits while the other room is probably clean, and checks when dust has become likely. After 12 minutes: this percept only 11 points, percept sequence 13, utility 16. This is a preview of performance measures in 2.2 and of utility-based agents in 2.4.\n\nThe other two tabs have the same loop in different rooms. The thermostat never moves: it reads the air and switches a heater. The software test agent has no body at all; the flying robot only stands in for a program that reads repository events and starts tests.",
        "A software test agent: its sensors are webhooks and test reports, its actuators are the CI API and pull-request comments.",
        "A percept is one photo; the percept sequence is the whole photo album. Some agents only look at the latest photo.",
        "For the thermostat, what is the percept, what is the action, and what is the environment?",
        "Percept: the current temperature reading. Action: heater on, off or no change. Environment: the room air, which the heater changes and the weather also changes.",
        "Only robots have sensors and actuators. Software agents sense through inputs and act through outputs and tool calls.",
        "Now you design the sensors and actuators yourself in Simulation 1.",
        moves=["The agent starts by itself after a short close-up of its sensors and actuators. Press Restart to hold that close-up, Pause to talk, and Step to go one phase at a time. Drag the room to look around; double-click to return.", "Vacuum robot: step through one full lap and ask the class to name the percept, the decision, the action and the change.", "Switch to “Uses the percept sequence” and play to the end. The robot stops early and misses the new dust in room A: ask whether memory made it better or worse.", "Switch to “Uses a utility”. Watch the score line under the picture. At minute 4 the robot waits: 0.4 × 2 − 1 = −0.2. At minute 5 it moves: 0.6 × 2 − 1 = +0.2. At the end compare the three scores: 11, 13 and 16.", "Thermostat: compare the highest temperature with and without memory (22.3 and 20.8 °C).", "Software test agent: ask the class to name its sensors and actuators first, then compare 120 test runs with 84."],
    ), demo="agent-loop")

    add("Simulation 1 • Build your own intelligent agent", sim("builder",
        "Edit the world, the sensors and the actuators, then run the agent step by step. The right-hand panels show the four parts of every agent cycle: the percept, the percept history, the internal state and the decision with its reason."), note(
        "This is our first laboratory. On the left is the world as it really is. Dark squares are walls the sensors can detect. Dashed red squares are hidden obstacles — imagine glass walls or a black object that the sensor cannot see. Brown squares are dirt.\n\nOn the right is the agent's side: what it perceives now, what it has perceived before, what it remembers, which actions are available, and which one it chose and why. Let's change one thing at a time. First the sensor range. Then the hidden obstacle. Then memory. Then we remove an actuator. Each change shows a different idea from the definitions: sensors limit percepts, percepts are not the world, internal state summarizes history, and an agent can only change the world through its actuators.",
        "A warehouse robot with short-range lidar collides with a glass door its sensor cannot detect — a real failure mode that engineers handle with maps, extra sensors and memory.",
        "Walking in a dark room with a torch: the torch beam is your sensor range, and a glass table is a hidden obstacle.",
        "Why does the agent hit the hidden obstacle even with a 3-cell sensor range, and what changes when memory is on?",
        "Range only helps with what the sensor can detect; the hidden obstacle never enters a percept. With memory, the bump is recorded in the belief map, so the agent plans around that cell afterwards. Without memory it can hit it again.",
        "A bigger sensor range always fixes perception problems. Some state is simply not observable; the agent needs memory, other sensors or caution.",
        "So far the agent had a fixed scoring rule. Next: what does it mean to choose well? Rationality.",
        moves=["Run the Hidden obstacle trap with default settings and stop at the first collision; show the percept panel — no obstacle was perceived.", "Switch to Agent's view to compare the belief map with the true world.", "Set sensor range to 0, memory off, and run: count wasted moves. Then turn memory on and compare the score.", "Untick SUCK: the agent still perceives dirt but cannot change it.", "Load Two rooms, one doorway with range 2: without memory the agent hits the step limit with dirt left; with memory it explores the unobserved room and cleans everything. On the open floor the two finish level — the wider the sensor, the less memory matters."],
    ), demo="builder")

    add("Checkpoint 2.1 • Percepts, sensors and actions", quiz("Answer individually, then compare with a neighbour. Explanations appear after each answer.", CHECK_21), note(
        "Take three minutes for these four questions. Answer alone first; then compare with your neighbour and argue about any disagreement. I'm listening for the language we just learned: percept, percept sequence, actuator, agent function.",
        "Code review checklists work the same way: quick checks that catch a misunderstanding before it spreads into the design.",
        "Like checking your mirrors before changing lanes: a few seconds that prevent a large error later.",
        "Which question did you and your neighbour disagree about, and who convinced whom?",
        "Usually question 2: many expect sensor range to reveal hidden obstacles. The correct reasoning is that hidden objects never enter a percept.",
        "The agent function and the agent program are the same thing. One is the abstract mapping; the other is code that implements it.",
        "Hour 2: how do we decide whether an agent is doing the right thing?",
    ), demo="quiz")

    add_break(0,
        can_now=["name the sensors, actuators and percepts of an agent", "draw the perceive–act loop", "tell the agent function from the percept sequence it maps"],
        question="When does an agent do the right thing?",
        coming=["performance measures: judge outcomes, not intentions", "the rational agent", "rational is not the same as omniscient or successful"],
        link="We now know what an agent senses and does. Next we need a way to say whether what it does is good, and that needs a performance measure.",
        check=("An agent has perfect sensors and actuators but no performance measure. What can we not say about it?", "Whether it is rational: rationality is always judged against a performance measure, given what the agent perceived and knows."))

    add("§2.2 Rationality • Doing the right thing with what you know", RATIONALITY, note(
        "A rational agent chooses, for each percept sequence, the action expected to maximize its performance measure, given the evidence in the percept sequence and its built-in knowledge. Four things determine rationality: the performance measure, the prior knowledge, the available actions and the percept sequence.\n\nThe key word is expected. Rationality is not omniscience — an omniscient agent would know what will actually happen, which is impossible. It is also not success: a rational decision can lead to a bad outcome because the world is uncertain. Think of the car that brakes for a pedestrian on a slippery road and gets hit from behind. If braking had the best expected outcome given what the car perceived, it was rational, even though the result was bad. Rational agents also gather information when it is worth it, learn from experience and become more autonomous over time.",
        "A doctor orders a test with a small risk because the expected benefit of the information outweighs the risk. If a rare complication happens, the decision can still have been rational.",
        "Taking an umbrella when the forecast says 70 % rain is rational even if it ends up sunny. Judging that choice by the sunshine is hindsight.",
        "Is it rational for a delivery robot to stop and wait when its camera is blinded by sunlight?",
        "Often yes: with very little information, waiting or slowing down to gather better percepts can maximize expected performance, especially when safety has a high weight.",
        "Rational means always getting the best result, or means behaving like a human. It means maximizing expected performance given what the agent knows.",
        "Rationality depends on the performance measure — so let's make that measure precise.",
    ))

    add("§2.2.1 Performance measures • Judge outcomes, not intentions", PERFORMANCE, note(
        "The performance measure states what counts as success. A good rule from the textbook: design measures according to what you actually want in the environment, not according to how you think the agent should behave.\n\nSeparate three things. The goal is the outcome you want. The performance measure is how an observer judges behaviour over time. A training signal, such as a reward or a loss, is what a learning agent receives as feedback — and it is often only a proxy. When the proxy is easier to optimize than the real goal, an agent will find the shortcut: a vacuum rewarded for sucking dirt can dump and re-suck it; a support bot rewarded for speed can give fast, wrong answers. Most real measures combine several criteria with weights, and choosing those weights is a value judgement.",
        "Social media platforms optimizing engagement found that outrage drives clicks — a proxy measure diverging from users' long-term interests.",
        "A teacher who grades only by the length of an essay will soon receive very long, very empty essays.",
        "A ride-sharing dispatch agent is measured only on average pickup time. What undesirable behaviour might appear?",
        "It may ignore distant or less profitable areas, cancel long trips, or accept unsafe shortcuts. Add measures for coverage, safety and completed trips.",
        "There is one correct performance measure. Measures are design choices; different stakeholders weigh safety, speed and cost differently.",
        "Now let's put weights, probabilities and uncertainty into one playground.",
    ))

    add("Simulation 2 • Rationality and performance-measure playground", sim("rationality",
        "A delivery robot chooses a route without knowing today's conditions. Judge its decision and its outcome separately."), note(
        "The robot has to bring a parcel to the client, and there are three routes. Fog covers each route, because the agent does not know today's conditions: there may be a festival on the main road, mud in the park, or a maintenance cart in the tunnel.\n\nSo it imagines. For each route it plays 20 possible deliveries. Each dot is one of them: green arrives on time, amber is delayed, red has an incident. On the right every dot lies on a scale from 0 to 100, at the score that delivery would earn. The triangle is the point where the pile balances. That balance point is the expected score, or expected utility. The rational agent takes the route whose balance point lies furthest to the right.\n\nWhat is a good score? That is the bar at the top, the performance measure: 100 points shared between safety, speed, battery and comfort. Change the mission from parcel to hot lunch and watch the dots slide. The same robot, with the same beliefs, now takes another route, and it is still rational.\n\nNow send it. The board on the right keeps two questions apart. Was it the best decision with what the agent knew? Did it go well? A rational decision can go badly, and a poor one can be lucky. Only over many deliveries does the better decision win, and only if the beliefs fit the day. That is why a percept has value: press “Look first” and the fog lifts.",
        "Ride-hailing and logistics platforms choose routes by expected travel time and risk, and re-plan when live traffic data arrives.",
        "Choosing between a highway that is usually fast and a back road that is reliably slower, before checking today's traffic.",
        "We change the mission from Parcel to Hot lunch. The robot and its beliefs stay the same. Will it take another route, and is it still rational?",
        "It moves from the service tunnel (C) to the main road (A), because speed now carries 75 of the 100 points. It is still rational: rationality is always relative to the performance measure we gave it.",
        "A bad outcome proves a bad decision. Judge decisions by the information available; judge the policy over many repetitions.",
        "Let's check that you can separate rational from lucky.",
        moves=["Compare the three missions before sending anything: Parcel takes C, Hot lunch takes A, Medicine takes B. Ask which border in the performance bar caused each change, then drag one yourself.", "Click an imagined delivery (a dot) to turn it from on time to delayed to an incident. Ask how many incidents route C can take before the choice flips.", "Send the robot several times until one delivery is rational but unlucky. Read the line under the picture aloud.", "Choose route A yourself on the Parcel mission and send until it succeeds: discuss why the board calls it only lucky.", "Press New day, then Send 500: the teal marks show the real average today. If they disagree with the agent, press Look first and watch the choice change.", "For the formula, open Show the calculation: the table has the exact probabilities, and each row shows EU = Σ P × U."],
    ), demo="rationality")

    add("Checkpoint 2.2 • Rational or just lucky?", quiz("Four questions on rationality and performance measures. Work it out on paper before clicking for question 4.", CHECK_22), note(
        "Four questions. The last one is a calculation: do it on paper before you click. I want to see whether you can separate the quality of a decision from the quality of its outcome, and whether you can spot a measure that rewards the wrong thing.",
        "Post-incident reviews in engineering ask “Was the decision reasonable given what we knew?” before asking “What went wrong?”",
        "A goalkeeper who dives the right way and still concedes a perfect penalty made a good decision.",
        "Give your own example of a rational decision with a bad outcome.",
        "Any decision with high expected value that failed by chance: studying the likely exam topics and getting an unexpected question; a safe route closed by an accident.",
        "Expected utility is only for exams. It is exactly how routing, recommendation and many safety systems compare actions.",
        "Hour 3: before choosing a design, specify the task environment.",
    ), demo="quiz")

    add_break(1,
        can_now=["write a performance measure that judges outcomes", "decide whether an agent is rational, lucky or omniscient", "explain expected value as the basis of a rational choice"],
        question="How do I describe the world an agent must work in?",
        coming=["PEAS: performance, environment, actuators, sensors", "seven properties of an environment", "a classification game"],
        link="The performance measure is the P in PEAS. Now we add the other three letters and describe the environment the agent will face.",
        check=("Which letter of PEAS did we already study in section 2.2?", "P, the performance measure."))

    add("§2.3 Task environments • Specify with PEAS", PEAS, note(
        "Before we design any agent we must specify the task environment. PEAS is the checklist: Performance measure, Environment, Actuators and Sensors. Look at the automated taxi row. The performance measure includes safety, speed, legality, comfort and profit — they conflict, so we will need trade-offs. The environment includes other traffic and pedestrians, so other agents matter. The actuators and sensors fix what the agent can possibly do and know.\n\nFor software agents, sensors are inputs and actuators are outputs. A test assistant senses diffs and test reports, and acts by running tests and posting comments. Once you write PEAS, the boundary of the problem becomes explicit — and changing any one element changes the design.",
        "Before building a code-review bot, a team writes PEAS: what will it read, what can it post, what may it never do, and how will they measure whether it helps?",
        "PEAS is like the job description for an employee: what success looks like, where you work, what tools you have, and what information you get.",
        "Write PEAS for a smart irrigation controller for a farm in the Terai.",
        "P: healthy crop, water used, energy cost, no overflow. E: soil, plants, weather, water source. A: valves, pump. S: soil-moisture probes, rain gauge, forecast feed, flow meter.",
        "PEAS is just a table to memorize. It is a design tool: missing sensors or actuators show you what the agent can never do.",
        "With PEAS written, we classify the environment on seven dimensions.",
    ))

    add("§2.3 Environment properties • Seven questions to ask", PROPERTIES, note(
        "Seven independent questions describe the environment. Is it fully or partially observable? Deterministic or stochastic? Episodic or sequential? Static or dynamic? Discrete or continuous? Single-agent or multi-agent? Known or unknown?\n\nEach answer tells you something about the design. Partially observable means you need memory or beliefs. Stochastic means you need probabilities and expected utility. Sequential means you must look ahead. Dynamic means you must decide quickly. Continuous means numeric control or approximation. Multi-agent means you must model others. Unknown means you must learn. Notice that known and observable are different: you can know all the rules of solitaire and still not see the hidden cards. Taxi driving is the hard case on almost every dimension.",
        "A defect-detection camera on an assembly line is close to episodic: each image is judged independently. A robot arm assembling parts is sequential: one wrong move ruins later steps.",
        "Playing cards in the dark (partially observable), with dice (stochastic), against a friend (multi-agent), with a timer (dynamic).",
        "Classify an online exam proctoring system on observability, determinism and number of agents.",
        "Partially observable (it cannot see the whole room or intentions), stochastic (behaviour and camera noise), multi-agent (students may act strategically).",
        "These properties belong to the problem in general. They belong to a specific task with specific sensors and assumptions; change the sensors and the classification can change.",
        "Now test your classification skills — with twists.",
    ))

    add("Simulation 3 • PEAS and environment classification lab", sim("classify",
        "Choose an environment, build its PEAS, classify it on all seven dimensions and check your answers. Then apply a twist — change one assumption — and decide what changes."), note(
        "Work in pairs. Pick chess first because it is the easiest. Build PEAS by placing the cards, then classify the seven dimensions, then check. Read the feedback carefully: for every dimension you get the reason, a counterexample, and the design consequence.\n\nNow the most important part: twists. Add fog of war to chess. What changed? Only observability. Add a chess clock — the board does not change while you think, but your time does, which is called semi-dynamic. Then try the taxi with “add lidar and an HD map”: nothing changes. Better sensors do not make the environment fully observable. Finally try the shopping recommender with “optimize clicks only”: again no property changes — but the behaviour we will get changes, because the performance measure changed.",
        "Game AI teams classify environments before choosing algorithms: perfect-information games use search; hidden-information games such as poker need beliefs and probability.",
        "Changing one rule in a sport, like adding a shot clock in basketball, changes the strategy even though the court is the same.",
        "Which twist surprised you most, and why?",
        "Commonly the lidar twist (no change) or the weather forecaster being episodic, because the forecast does not change the weather.",
        "Every change in a scenario changes the classification. Some changes affect only the performance measure or the sensors' quality, not the environment's properties.",
        "Hour 4: how is an agent built inside?",
        moves=["Do chess together on the board: PEAS, classify, check.", "Apply “Fog of war”, re-check, and ask which single property changed.", "Pairs do taxi and weather; discuss the defensible-answer notes (e.g., weather episodic vs sequential).", "End with the recommender's “optimize clicks only” twist to connect back to performance measures."],
    ), demo="classify")

    add_break(2,
        can_now=["write a PEAS description for a new agent", "classify an environment along the seven properties", "say which property makes a task hard, for example partial observability"],
        question="What does the program inside an agent look like?",
        coming=["agent = architecture + program", "five types: simple reflex, model-based, goal-based, utility-based, learning", "five architectures in one world"],
        link="The properties of the environment decide the design: a partially observable world needs memory (a model), a world with many goals needs a utility.",
        check=("An environment is partially observable. Which agent type is the simplest one that can still work well?", "A model-based reflex agent: it keeps an internal state for what it can not see right now."))

    add("§2.4 Structure of agents • Agent = architecture + program", STRUCTURE, note(
        "So far we described agents from the outside, by their behaviour. Now we look inside. The agent function is abstract: a mathematical mapping from every possible percept sequence to an action. The agent program is concrete: code that runs and implements the mapping, taking the current percept as input. The architecture is the device that runs the program, with physical sensors and actuators.\n\nLet's execute the reflex vacuum program. Choose a percept and watch the highlighted lines. Then look at the calculator on the right. If we tried to implement the agent function as a lookup table, we would need one entry for every possible percept sequence. Even with four possible percepts and a lifetime of twenty steps, that is over a trillion entries. The eight-line program gives the same reflex behaviour. That is the central challenge of AI: compact programs that produce rational behaviour.",
        "A traffic-light controller: the architecture is the embedded board and sensors, the program is the firmware, the function is the specification of which light to show in each situation.",
        "A song (function) can be written as sheet music (program) and played on a piano or guitar (architecture).",
        "If we move the same vacuum program from a cheap robot to an expensive one with better sensors, what changes: the function, the program or the architecture?",
        "The architecture changes. The program may stay the same, but the behaviour (the function actually realized) can change because the percepts differ.",
        "The agent program receives the whole percept history. Typically it receives only the current percept; any history it needs must be stored as internal state.",
        "Programs come in a few basic types. Let's see them as diagrams.",
        moves=["Execute with [A, Dirty], then [B, Clean]; ask students to predict which lines will run before pressing.", "Move the lifetime slider from 1 to 20 with |P| = 4, then switch |P| to 100."],
    ), demo="program-trace")

    add("§2.4.2 Agent 1 • Simple reflex agent", sim("diagram-reflex",
        "A <strong>simple reflex agent</strong> looks at the current percept, finds the rule that fits, and acts."), note(
        "Here is the first agent as a diagram. On the right is the environment: two rooms and a cleaning robot. A percept comes in through the sensors at the top. The robot now knows what the world is like at this moment, and nothing more. One condition–action rule fits, and it gives the action. The actuators carry it out, and the environment changes.\n\nThe row below shows the states that this agent can tell apart. They are simply its percepts. Follow the arrows: it sucks in A, goes right, sucks in B. Now both rooms are clean, but look at what happens. It goes left, then right, then left again. Nothing in this diagram can remember that the work is done.",
        "A smoke alarm: smoke above the limit, so sound the alarm. A door that opens when the sensor sees a person works in the same way.",
        "A reflex in your body: you pull your hand away from a hot pan before you think about it.",
        "After step 9 both rooms are clean. Why does the robot not stop?",
        "Its only input is the current percept, for example [B, Clean]. It has no place where “A is clean too” could be stored, so no rule can use that fact.",
        "Simple reflex agents are useless. When one percept is enough to choose well, they are the fastest and easiest design to test.",
        "What is the smallest thing we must add so that the robot can stop? Memory.",
        moves=["Before you press anything, let the class name the parts from top to bottom.", "Use Step for the first three steps: sense, match a rule, act.", "Press Play and stop at step 12. Ask for the next two states before they light up."],
    ), demo="diagram-reflex")

    add("§2.4.2 Agent 2 • Model-based reflex agent", sim("diagram-model",
        "A <strong>model-based reflex agent</strong> keeps an internal state, so it can use what it cannot see right now."), note(
        "The three purple boxes are new. The state is the memory. The two boxes below it are the model: how the world changes on its own, and what the robot's own actions do. Every new percept is combined with the old state and the model, and the result is the best picture of the world that the agent has.\n\nThe rules are still rules, but now they read the state and not only the percept. Look at the states below and compare them with the slide before. There it was one room at a time; here each state says something about both rooms, and one of them contains a question mark. That question mark is partial observability. In the last state both rooms are known to be clean, and the robot stops.",
        "A car that keeps track of a cyclist who is hidden behind a bus for two seconds.",
        "You leave the house and remember that the stove is off. You cannot see the stove, but your memory answers the question.",
        "The state says that A is clean. Can it be wrong?",
        "Yes. It is a belief. If somebody walks through A with dirty shoes, the model “clean rooms stay clean” is wrong, and the robot stops too early.",
        "The internal state is the real state of the world. It is only the agent's best estimate, and it depends on a correct model.",
        "This robot remembers the past, but it never thinks about the future. The next agent does.",
        moves=["Ask which three boxes are new, and what each one is needed for.", "At step 2 show the two-way arrow between the state and “what the world is like now”: the state is read and then updated.", "Compare the last state with the loop on the slide before."],
    ), demo="diagram-model")

    add("§2.4.2 Agent 3 • Goal-based agent", sim("diagram-goal",
        "A <strong>goal-based agent</strong> imagines what its actions lead to, and chooses a first step that leads to the goal."), note(
        "Now the condition–action rules are gone. In their place there are two new parts: a goal, and the question “what happens if I do action A?”. The same model that updated the memory is now used to look into the future.\n\nThe row below is called the state space. Each shape is a situation and each arrow is an action. The orange dotted arrows are the plan: the robot follows them in its head before it moves. Right, Suck, Left leads to the goal, all clean and back home. Then it takes only the first step, looks again, and plans again. Finding such a path is called search, and that is Chapter 3.",
        "A navigation app: you type the destination, it imagines routes on the map, and then tells you only the next turn.",
        "Planning a trek: you look at the map in the evening and walk in your mind before you walk with your feet.",
        "We change the goal to “all clean”, and it does not matter where the robot stands. What must be changed in the program?",
        "Only the goal. The plan becomes Right, Suck, because the third state now passes the goal test. In a reflex agent we would have to rewrite the rules.",
        "The agent carries out the whole plan blindly. Here it takes one step, senses again and checks the plan, because the world may have changed.",
        "Two plans can both reach the goal. Which one is better? A goal cannot answer that.",
        moves=["Cover the goal box and ask what the robot would do without it.", "At step 2 follow the orange arrows with your finger and let the class say the actions.", "Ask what the two arrows below the row are: actions that are possible but do not help."],
    ), demo="diagram-goal")

    add("§2.4.2 Agent 4 • Utility-based agent", sim("diagram-utility",
        "A <strong>utility-based agent</strong> gives each possible outcome a number, and takes the action with the highest expected utility."), note(
        "Room B is dirty and a baby is sleeping there. The robot has two modes. Quiet takes 30 minutes. Turbo takes 10 minutes but may wake the baby. For a goal-based agent both are fine, because the room is clean in every case. The green boxes are new: a utility function that gives a number to each outcome.\n\nQuiet is certain and worth 7. Turbo is a lottery: with 80 percent it is worth 10, with 20 percent minus 20. On average that is 8 minus 4, so 4. Seven is more than four, and the robot chooses Quiet. Now move the slider. At 5 percent risk Turbo is worth 8.5, and the robot changes its mind. At exactly 10 percent the two are equal. Nobody changed the program; only the risk changed.",
        "A delivery app that compares a fast road with a risk of traffic jams and a slower road that is always free.",
        "Crossing a busy road or using the bridge: both bring you to the other side, but you weigh seconds against danger.",
        "At which risk does the robot change from Turbo to Quiet, and how do you calculate it?",
        "At 10 percent. Turbo is worth 10 × (1 − p) − 20 × p = 10 − 30p. This equals 7 when p = 0.10. Above that Quiet is better.",
        "The highest utility means the best possible outcome. The agent maximizes the average over all outcomes, so it may refuse an action that could be excellent.",
        "So far we have written every number and every rule ourselves. What if we do not know them?",
        moves=["Vote first: Quiet or Turbo? Then press Play.", "Move the slider to 5, 10 and 40 percent and step to the decision each time.", "Let the class calculate the expected utility at 30 percent: 10 − 9 = 1."],
    ), demo="diagram-utility")

    add("§2.4.2 Agent 5 • Learning agent", sim("diagram-learning",
        "A <strong>learning agent</strong> puts a critic and a learning element around any of the other agents, so that it improves with experience."), note(
        "The big blue box, the performance element, is the agent that we already know. It can be any of the four before. Around it there are three new parts inside the agent, and one outside. The critic compares the result with the performance standard. The learning element changes the performance element. The problem generator suggests something new.\n\nThe example is simple. Where should the robot clean first, in the hall or in the kitchen? It believes the hall is worth 3 and the kitchen 0, because it has never tried the kitchen. On day one the problem generator says: try it. The kitchen brings 8 points, a surprise of plus 8, and the guess moves half of the way, to 4. After that the robot chooses the kitchen by itself, and the guess goes to 6 and to 7. The states below are not places. They are states of knowledge.",
        "A music app plays an unknown song now and then, sees whether you skip it, and changes the next list.",
        "A cook tastes the soup (critic), changes the recipe (learning element), and sometimes tries a new spice (problem generator).",
        "What would happen without the problem generator?",
        "The robot would choose the hall every day, because 3 is more than 0. It would never find out that the kitchen is worth 8: the loop over the first state.",
        "The performance standard belongs to the agent. It must be fixed and outside, otherwise the agent could improve by lowering it.",
        "Five diagrams are a lot to remember. Let's put them into one table.",
        moves=["Point at the standard outside the agent box and ask why it is there.", "Go through day 1 with Step: explore, act, assess, improve.", "Before day 3 let the class calculate the new guess: 6 + ½ × 2 = 7."],
    ), demo="diagram-learning")

    add("§2.4.2 Five agents in one table", AGENT_TABLE, note(
        "Here are the five agents from the last five slides in one table. Go through the columns in the middle: memory, looks ahead, compares outcomes, improves itself. The first agent has none of these abilities. The second one has a memory. The third one can also look into the future. The fourth one can also say which future is better.\n\nThe last row is different. A learning agent is not a fifth step on the same stairs. It is a frame around one of the other agents. So a learning agent with a simple reflex agent inside is possible, and such systems exist.\n\nNow look at the column “Where it fails”. The weakness of one agent is nearly always the reason for the next one. The reflex agent repeats its moves, so we add memory. With memory alone we need new rules for every task, so we add a goal. A goal can not compare two good plans, so we add utility.",
        "A washing machine with fixed programs is cheap and reliable, and nobody wants it to learn. A spam filter without learning would be useless after some weeks.",
        "Five people on their way to work. One follows the signs. One remembers which road was closed yesterday. One looks at the map. One compares time, money and risk. And one becomes better every week.",
        "An exam question gives you an agent with a memory and fixed rules, but without a goal. Which type is it, and how do you know?",
        "A model-based reflex agent. The memory excludes the simple reflex agent, and without a goal it can not be goal-based.",
        "Agent 4 is always better than agent 1. If one percept is enough for the right action, the simple reflex agent gives the same result, is faster and is easier to test.",
        "Now use the table: which of these five is the coding assistant on your laptop?",
        moves=["Cover the column “Where it fails” and let the class complete it from the five diagrams.", "Name an example, such as a lift, a chess program or a spam filter, and let the class find the row. Ask for the column that decides it.", "Students may copy this table. It is a frequent exam question."],
    ))

    add("Claude Code and Codex • Which type of agent?", sim("diagram-coding",
        "Coding assistants such as Claude Code and Codex are mainly <strong>goal-based agents with an internal state</strong>. A trained language model makes the decisions."), note(
        "Many of you use a coding assistant. Let us put it into the same diagram. The environment is your project: files, a terminal, tests. The percepts are text, for example the content of a file or the output of a command. The actuators are tools that edit files and run commands.\n\nThe goal is your request: fix the failing test. The state is the context: the conversation, the files it has read, and project notes. Then it goes round the loop. It reads, it edits, it runs the tests, and if they still fail it goes back. Change the request and the same program does something else. That is why we call it goal-based.\n\nBe careful with the word learning. The language model inside was trained before, so it is the product of learning. But while it works in your project the model itself does not change. If it writes a note for next time, its memory changes, not the model. And a language model alone, without tools and without this loop, is only the decision part of an agent.",
        "You write “add a dark mode”. The assistant searches the project, changes several files, runs the build, reads an error message, repairs it and then reports.",
        "A new colleague with a lot of general experience: they know programming already, but on the first day they must read your project and ask what you want.",
        "Is Claude Code or Codex a learning agent? Defend your answer.",
        "Not in the strict sense while it works: there is no learning element that changes the model during your session. The model was trained with learning methods before, and companies may train later versions. Notes that are read again next time are internal state. A good answer names the component and says when the learning happens.",
        "A system must belong to exactly one type. Real systems combine them: fixed rules for safety, memory, a goal, and a decision part that was learned.",
        "Now we put the five agents next to each other as stacks of abilities.",
        moves=["Before the diagram, let the class vote for one of the five types.", "Step through round 1 and ask where each percept comes from.", "Show the arrow “tests still fail”: without tests the agent has no reliable goal test.", "Use the table at the end to discuss each type."],
    ), demo="diagram-coding")

    add("§2.4.2 Types of agent programs • Five architectures", TYPES, note(
        "Five basic designs. A simple reflex agent uses condition–action rules on the current percept: fast and transparent, but blind to anything it cannot see right now. A model-based reflex agent adds internal state, plus knowledge of how the world evolves and what its actions do, so it can handle partial observability. A goal-based agent adds goals and asks “what will happen if I do this?” — that requires search or planning. A utility-based agent replaces a yes-or-no goal with a utility that ranks outcomes, so it can trade off speed, safety and cost under uncertainty. A learning agent wraps any of these with a critic and a learning element so that it improves from feedback.\n\nIn the picture each agent is a stack of plates over the same small world. The thought rises from plate to plate and comes back down as an action. A dashed outline is an ability the agent does not have, and that gap explains how it fails. The reflex agent has only its percept, so it walks into the dead end and repeats two moves forever. Memory breaks the loop. A plan finds the shortest route, straight through the puddle. Values make the agent go round the puddle and pick up the coin. The learning agent has no map and no plan, only experience, and after enough practice it finds the same score.\n\nPoints: 50 for the goal, 10 for the coin, minus 15 for the puddle, minus 1 for each step.",
        "A smoke detector is a simple reflex agent; a smart thermostat that learns your schedule is a learning agent; a navigation app is goal- and utility-based.",
        "Reflex: touching a hot stove. Model-based: remembering you left the stove on. Goal-based: planning a meal. Utility-based: choosing the healthiest affordable meal. Learning: cooking better each time.",
        "Which agent type would you choose for a spam filter, and why?",
        "A learning agent (spam patterns change), whose performance element is usually a classifier applying learned rules — an example of combining types.",
        "Types form a ranking, so utility-based is always better. More capability costs computation, data and design effort; use the simplest design that meets the measure.",
        "Now run all five in the same world.",
        moves=["Open the tabs in order and ask which new plate appeared.", "Simple reflex: press Play and let the class spot the loop before the text explains it.", "Goal-based, then utility-based: compare 12 steps and 23 points with 14 steps and 46 points. Which one is better, and by whose measure?", "The model-based agent also beats the goal-based one (32 points against 23). Ask why: it missed the puddle by luck, and nobody told the goal-based agent that puddles matter.", "Utility-based: step to the top plate. Height is what a tile can still earn, and the puddle is a pit. Connect this to the expected-utility table in Simulation 2.", "Learning: set practice runs to none, then 40, then 600, and watch the top plate fill up."],
    ), demo="arch-diagrams")

    add("Simulation 4 • Five architectures, one world", sim("five-agents",
        "All five agents start in identical copies of the same world and act at the same time. Edit the world, the action cost, the uncertainty and the information available. Click an agent to inspect its percept, knowledge, available actions, decision and reason. <strong>Guided experiments</strong> and <strong>Challenge mode</strong> belong to Lab 3, and <strong>Free play</strong> has all controls."), note(
        "This is the most important simulation in the chapter. Five independently implemented agents, the same environment, the same performance measure, the same random slips. The letters are R for simple reflex, M for model-based, G for goal-based, U for utility-based, L for learning.\n\nWe start with the U-shaped trap. Run it. The reflex agent follows its rules into the pocket and loops forever; it has no memory, so the same situation produces the same action. The model-based agent uses visit counts to escape. The goal and utility agents plan around the walls. The learning agent wanders, because it has no experience yet. Open the inspector on each and read the reason it gives.\n\nNow change one thing at a time: the coin detour with action cost 1 and then 4; the hazard shortcut with slip 0 and then 25 %; train the learning agent 100 episodes; switch to local sensors. Finally run 20 trials. Remember: these rankings come from the rules we implemented here, not from a law of nature.",
        "Robotics teams benchmark planners in shared simulators with identical seeds so that differences come from the algorithm, not from luck.",
        "Five students take the same exam in the same room: one memorizes rules, one takes notes, one plans, one weighs marks against time, one learns from past papers.",
        "In the hazard shortcut with slip at 25 %, why does the utility agent take a longer route while the goal agent walks through the puddles?",
        "The goal test only asks whether the goal is reached, so all goal-reaching paths are equal and BFS picks the shortest. The utility agent includes the expected cost of falls, which grows with slip probability, so the safer detour has higher expected utility.",
        "One architecture is always best. The ranking changes with the environment, the costs and the information available — that is what the 20 trials in this simulation measure.",
        "Check that you can predict and debug agent programs.",
        moves=["For the lecture choose Free play. Guided experiments ask for a prediction first, which also works well with a class vote.", "U-shaped trap: Run, then inspect R while it loops; inspect M to show visit counts.", "Coin detour: run with cost 1 (U takes the coin), then cost 4 (U goes direct) — challenge 5.", "Hazard shortcut: slip 0 then 25 % — challenge 3.", "Train the learning agent ×100 and run again — challenge 4.", "Run 20 trials and discuss the bar chart; repeat with local sensors."],
    ), demo="five-agents")

    add("Checkpoint 2.4 • Predict and debug the agent", quiz("Two debug-the-agent exercises, one prediction and two concept questions. For debugging, click the faulty line.", CHECK_24), note(
        "Debugging is where understanding shows. In the first program, read the rules in order and simulate a dirty room A. In the second, ask what the internal state is supposed to represent. Then predict the U-trap and explain the difference between a goal and a utility.",
        "Many production incidents in rule-based systems come from rule order: a general rule placed before a specific one swallows it.",
        "A recipe that says “serve” before “cook” is syntactically fine but useless — order is part of the logic.",
        "How would you write a unit test that catches the first bug?",
        "Assert that reflex_vacuum_agent(('A', 'Dirty')) == 'Suck'. Testing each percept combination covers the whole reflex agent function.",
        "If the code runs without errors, the agent is correct. Correctness means the right action for every relevant percept — which needs tests.",
        "Hour 5: agents that improve from experience.",
    ), demo="quiz")

    add_break(3,
        can_now=["tell the agent function from the agent program and the architecture", "draw the diagram of each of the five agent types", "predict and debug the behaviour of an agent program"],
        question="How can an agent get better by itself?",
        coming=["four components: performance element, critic, learning element, problem generator", "three styles of learning", "reinforcement learning, the Q-update and curiosity"],
        link="The learning agent is the fifth type from section 2.4. Now we open it and see how feedback changes the other four kinds of program.",
        check=("Which component of a learning agent says how well the agent is doing?", "The critic. It compares the behaviour with the performance standard and gives feedback to the learning element."))

    add("§2.5 Learning agents • Four components", LEARNING, note(
        "Every agent so far had a fixed program written by us. A learning agent can start with little knowledge and become more competent than its designer made it. It has four components. The performance element is everything we studied in 2.4: it takes percepts and chooses actions. The critic tells the agent how well it is doing with respect to a fixed performance standard. The learning element uses the critic's feedback to modify the performance element. The problem generator suggests exploratory actions — trying something new to gain informative experience, even if it is not the best action right now.\n\nThe standard must be fixed and outside the agent; otherwise it could improve by lowering the bar. Q-learning is one concrete learning element: it keeps a value for each state–action pair and nudges that value towards the reward received plus the discounted value of the next state. But learning agents are broader than reinforcement learning.",
        "A spam filter: the performance element classifies email, the critic uses users' “not spam” clicks as feedback, the learning element retrains, and occasionally borderline messages are shown to collect labels.",
        "Learning to cook: you cook (performance element), taste it against what good food should taste like (critic), adjust the recipe (learning element), and sometimes try a new spice (problem generator).",
        "In a recommendation system, which component is the click data, and which component decides to show a new, untested product?",
        "Clicks and purchases are percepts that the critic evaluates against the standard; showing an untested product is the problem generator's exploration.",
        "The critic chooses the actions, or learning means a neural network. The performance element acts; learning can use many methods.",
        "What comes back to the agent after an action: the right answer, nothing, or points?",
    ))

    add("Three styles of learning • One robot, three lessons", sim("three-styles",
        "The same robot learns three jobs. Follow the four steps in each column and watch what comes back in the third one."), note(
        "Here are three lessons for the same waiter robot. In the first it learns the names of dishes. In the second it looks for groups of guests. In the third it carries momo to a table. Each lesson has the same four steps: it sees something, it decides, something comes back, and it changes.\n\nGo through one round slowly and stop at the third step, because there the three styles differ. On the left the cook tells the robot the right answer. That is supervised learning. In the middle nobody says anything. The robot only looks for guests that are similar. That is unsupervised learning. On the right it gets points. The points say how good the move was, but not which move would have been better. That is reinforcement learning.\n\nThen look at the boards. The board is what the robot keeps in its head: a border between two names, three flags in the middle of three groups, or one guess for each square.",
        "A photo app learns your friends' names from your labels, a bank groups customers without labels, and a warehouse robot improves with points in a simulator.",
        "A child learns animal names from a parent, sorts toy bricks alone, and learns to ride a bicycle by falling and staying up.",
        "A shop has ten thousand receipts and wants to find typical kinds of customers. Nobody has labelled the receipts. Which style fits?",
        "Learning from patterns, so unsupervised learning. There is no right answer in the data and nothing gives points. A person must look at the groups afterwards and decide what they mean.",
        "Reinforcement learning is supervised learning with numbers. A label tells the robot the right answer. A reward only tells it how good its own choice was.",
        "We stay with the third style. How does a robot learn from points?",
        moves=["Press “Next step” four times and read the active row across all three columns. Stop at “Gets back”.", "Press “Next step” for a second round and let the class predict what the first robot will answer.", "Press “10 rounds” twice. The border, the flags and the bars settle.", "Ask for a name for groups A, B and C. The robot cannot know that they are breakfast, lunch and dinner.", "“Start again” brings other dishes, guests and moves."],
    ), demo="three-styles")

    add("Reinforcement learning from points", RL_IDEA, note(
        "This robot must carry momo from the kitchen to a table. Nobody gives it a map, and nobody tells it which move is right. It tries something, and the restaurant answers with two things: points, and the square where the robot now stands.\n\nFollow the arrows. The robot sends an action: go right. The restaurant sends back a reward of minus one, because every step costs a little, and the new state, square 12. Then it starts again. That is all the robot ever gets.\n\nThe points at the bottom are our choice. Plus twenty for the table, minus ten for a puddle, minus one for every other step. They are the performance measure from section 2.2, written as numbers. The robot will do what the points say, not what we meant.",
        "Training a warehouse robot in simulation works like this: points for a delivery, a penalty for a collision, a small cost for time.",
        "Teaching a dog to sit: you cannot explain it, but you can give a treat at the right moment.",
        "How is this different from learning with labelled examples, such as photos marked cat or dog?",
        "With labels, each example carries the right answer. Here the robot only hears how good its last move was, and the important points may come many moves later.",
        "The reward tells the robot what to do. It only tells the robot how good the result was; which move to choose is what the robot must learn.",
        "What does the robot change in its memory after each answer?",
    ))

    add("Q-learning • Correcting a guess", RL_UPDATE, note(
        "Inside the robot there is a table of guesses. For each square and each move it stores one number: how many points will follow if I do this? We call the number Q.\n\nDo the example slowly. The guess was 4. The robot moves, pays one point, and lands on a square whose best guess is 10. Ten points later are worth nine now, so what it got is minus one plus nine: eight. The surprise is eight minus four: four. It does not believe the whole surprise, only half of it, so the new guess is six.\n\nNow the three pictures at the bottom. At first only the square next to the table gets a value. After the next deliveries the square before it learns from its neighbour, and so on. The value travels back from the table to the kitchen.",
        "A navigation app works with a similar idea: the expected time from here is the time to the next junction plus the expected time from there.",
        "You guess that the bus takes 20 minutes. Today it took 40. Tomorrow you do not plan 40, but perhaps 30.",
        "The guess is 6, the robot pays 1 point and the best guess of the next square is again 10. What is the new guess?",
        "What it got is −1 + 0.9 × 10 = 8. The surprise is 2. Half of it is 1, so the new guess is 7. Each visit moves the guess closer to 8.",
        "The robot must reach the table to learn anything. It learns from every step, because the guess of the next square already carries information.",
        "Let's watch the guesses grow while the robot learns.",
    ))

    add("Reinforcement learning playground • Teach a waiter", sim("rl-waiter",
        "The robot starts with no knowledge. The higher a square stands, the more points the robot expects from there, so a trained robot simply walks uphill."), note(
        "At the start every square has the same height: the robot expects nothing anywhere. Now let it learn. Each time it corrects a guess, a square rises or sinks. The higher a square stands, the more points the robot expects from there.\n\nFor about thirty tries it looks hopeless. Then it reaches the table, the square next to the table rises, and soon there is a hill from the kitchen to the table. Now the robot needs no map. On each square it looks for the highest neighbour and walks uphill.\n\nThe best part is changing the points. Use the other two presets and let the class predict the result before you press the button.",
        "Games companies test bots that find unexpected tricks to collect points. The bot is not cheating: the points allowed it.",
        "A child who gets a coin for every finished vegetable may finish them by giving them to the dog.",
        "With the preset “Steps hurt”, the robot jumps into the nearest puddle. Is it broken?",
        "No. Every step costs so much that ending the trip early loses fewer points than walking to the table. It is rational for the points we gave; the points are wrong.",
        "A robot that behaves badly has learned badly. Often it has learned exactly what we rewarded.",
        "The slider in the playground was called curiosity. How much curiosity is right?",
        moves=["Press “One step” three or four times on Slow. Read the last surprise aloud: old value, what it got, new value.", "Press “Let it learn” and change to Very fast. With the starting settings it knows the 8-move route after about 35 tries. Then press “Show its route”.", "Click a square on the route to spill water there. Predict first: what happens to the hill? Let it learn again.", "Press “Steps hurt”. Ask what the robot will do, then let it learn: it goes into the nearest puddle after 2 moves.", "Press “Only the table counts” and let it learn. The first delivery takes more than a hundred tries, because nothing tells the robot that it is getting closer."],
    ), demo="rl-waiter")

    add("Explore or exploit • How curious should a robot be?", sim("curiosity",
        "Where does the momo sell best? Nobody knows. Every evening each robot can go back to its best corner so far, or try another one."), note(
        "Five street corners, and one of them sells clearly more than the others. The numbers are hidden under the covers. Every evening each robot takes its momo to one corner, counts what it sold and corrects its average for this corner.\n\nThe robots differ in one thing only: how often they are curious. The first one is never curious. The second is curious on one evening in ten. The third is always curious. The fourth starts very curious and calms down. Choose corners with the class for a few evenings before you let the robots run alone.\n\nTo go back to the best corner so far is called exploiting. To try another one is called exploring. Every evening you can do only one of them. Too little exploring, and you stay at a poor corner for ever. Too much, and you know the best corner but hardly ever sell there.",
        "An online shop shows most visitors the product page that sells best, and shows a new version to a few visitors to find out whether it is better.",
        "Choosing a place for lunch: your usual one is good. But if you never try another one, you will never know what is around the corner.",
        "Look at the robot that is never curious. Why does it stay at its first corner, even when that corner is poor?",
        "All averages start at 0. After the first evening its first corner has more than 0, so it is the best it knows. It never sees another number that could change its mind.",
        "Exploring is lost money. It costs something today, but it is the only way to find a corner that is better on all the evenings that follow.",
        "Curiosity helps every learner. But what should a learner keep in its memory? There are three answers.",
        moves=["Let the class choose a corner four or five times by clicking it. The robots play at the same time.", "Press “Next evening” and read the four steps for the robot “A little curious”. The eyes of a robot turn orange when it is curious.", "Press “30 evenings” three times and compare the numbers on the right.", "Press “Lift the covers”. Which robot found the best corner? How far are the averages from the true lines?", "Press “New town” and repeat: sometimes the robot without curiosity is lucky. We played 1,000 towns of 100 evenings: never curious sold 5.4 plates per evening, always curious 5.2, a little curious 6.8, curious first and then less 7.2."],
    ), demo="curiosity")

    add("Three styles of reinforcement learning • Values, habits, a map", sim("rl-styles",
        "Three robots get the same points on the same floor. They differ in what they remember."), note(
        "Until now our robot kept one number for every move. That is only one style. Here are three robots on the same small floor with the same points.\n\nThe first one learns values, as in our playground. After every move it corrects one number. The second one learns habits. It does not ask how good a move is. It only knows how much it likes each move, and the bigger the arrow, the more it likes it. It waits until the try is over, adds up the points, and then makes all moves of this try a little more likely or less likely. The third one learns a map. It draws where each move leads, and then it plans the way in its head before it walks.\n\nWatch the line chart. The map needs the fewest tries, the values need some more, and the habits need many more. But the map robot thinks for longer before each move, and for a kitchen full of people nobody can draw a complete map. Habits work where there are too many possible moves to number them, for example the angles of a robot arm.",
        "DQN learned values and played Atari games. Policy methods such as PPO train robot arms and help to tune chat assistants. MuZero learned its own model of chess and Go and planned with it. Large systems often mix the styles.",
        "Three ways to learn the way to a new college: remember how good each turn was, get used to a route until your feet know it, or draw a map and plan.",
        "After the robots have learned, we spill water on the route. Which robot adapts first, and which one has the most trouble?",
        "The map and the values adapt after a few tries. The habits have the most trouble: the robot likes its old way so much that it hardly ever tries another one, so it gets no new information.",
        "The map is the best style because it needs the fewest tries. It depends on the task: how costly a try is, how much time there is to think, and whether the world can be drawn as a map at all.",
        "Now a maze, where we can watch the four components one by one.",
        moves=["Press “One move” three times. Read the row “Learns” across the three columns: one number, nothing yet, a new square.", "Press “10 tries”. On the second floor a frame shows the moves of the last try: solid green means more likely, dashed red means less likely.", "Press “50 tries” and read the sentence at the bottom. In 300 runs the middle result was: map from try 6, values from try 10, habits from try 50.", "Let the class predict, then press “Spill water on the route”, “10 tries” and “50 tries”. Map and values needed 2 or 3 tries. In about three of four runs the habits were still wrong after 60 tries.", "If time is short, show only the first two moves and the chart."],
    ), demo="rl-styles")

    add("Simulation 5 • A learning agent learns a maze", sim("learning",
        "The agent starts with no knowledge (every Q-value is 0). Watch one episode to see each component act, then train and compare behaviour before and after learning."), note(
        "Press Watch one episode. Each step lights up the components in order: the problem generator decides whether to explore, the performance element picks an action, the environment returns a new state, the critic computes the reward, and the learning element updates one Q-value — the exact numbers appear in the formula box.\n\nAt first the agent wanders: it has no experience. Now train 100 episodes. Look at the reward graph rising and the steps graph falling. Switch the overlay to policy arrows: the learned policy points towards the goal. Before versus after shows the same agent, same maze, different behaviour — because of feedback. Then break it on purpose: set ε to zero, or remove the step penalty, or set γ to zero, and explain what happens.",
        "Warehouse robots and game-playing agents use reinforcement learning in simulation before careful real-world deployment.",
        "Learning the fastest way through a new campus: first you get lost, you remember dead ends, and after a week you walk the best route without thinking.",
        "With γ = 0, why does learning a long route become very slow or impossible?",
        "The update then uses only the immediate reward. The goal reward is never propagated back through earlier states, so the agent cannot tell which early moves lead toward the goal.",
        "Exploration is wasted time. Without the problem generator, the agent can lock into a poor early habit.",
        "Quick check on learning agents.",
        moves=["Watch one episode on Medium at Normal speed; narrate the four components for three steps.", "Train ×100; show the reward and steps charts, then the policy arrows and Show learned route.", "Reset with ε = 0, train ×100, and compare.", "Optional: Complex maze, or step penalty 0."],
    ), demo="learning")

    add("Checkpoint 2.5 • Learning agents", quiz("Six questions on the learning agent, the styles of learning and the Q-update.", CHECK_25), note(
        "Do the Q-update calculation on paper first: compute the target, the error, then the step. Then explain why the performance standard must stay outside the agent, and what ε controls.",
        "Model monitoring in production uses a fixed external metric, such as fraud caught per thousand transactions, because the model itself cannot be trusted to grade itself.",
        "A student who grades their own exam with their own answer key will always get full marks.",
        "Explain α, γ and ε in one sentence each.",
        "α: how far each update moves the estimate. γ: how much future reward counts. ε: how often the agent explores instead of exploiting.",
        "A higher learning rate is always faster and better. High α reacts quickly but is noisy and can be unstable.",
        "Where do these ideas appear in real systems?",
    ), demo="quiz")

    add_break(4,
        can_now=["name the four components of a learning agent", "tell supervised, unsupervised and reinforcement learning apart", "apply one Q-learning update and explain explore versus exploit"],
        question="Where are these agents at work, and how do I build one myself?",
        coming=["six working agents seen as an X-ray", "enrichment: always-on multi-agent systems", "the five labs with one robot", "the mixed chapter assessment and review"],
        link="All five sections described one agent from different sides. The wrap-up shows real agents and then lets you build your own.",
        check=("For a robot vacuum, name its PEAS, its agent type and one thing it could learn.", "P: clean floor, low energy; E: rooms, furniture, dirt; A: wheels, brush; S: bump sensor, dirt sensor, camera. A model-based or learning agent; it could learn which rooms get dirty fastest."),
        next_title="Wrap-up: applications, labs and assessment")

    add("Applications • X-ray of six working agents", sim("agent-gallery", "Painted is the real world, drawn is what the agent knows. Drag the red grip to compare them."), note(
        "Here are six working agents, each opened like an X-ray. One side of the red line is the real world. The other side is what the agent knows about it. The two are never the same, and that gap is where agents go wrong.\n\nEvery decision has four parts: sense, believe, weigh and act. Read them in the column on the right while the picture shows the same thing. In “weigh” you see the options the agent compared and what each one would cost. Nothing here is a recording: the robot really plans paths, the CI agent really updates probabilities, the navigation app really searches the map.\n\nFor each case ask the Chapter 2 questions. What are the percepts? What are the actions? What is the performance measure? What kind of environment is it? Where must a human approve?",
        "The same four parts run in a campus delivery robot, a CI failure triage bot, a navigation app, a smart irrigation system, a robot vacuum and a software test assistant.",
        "A doctor with an X-ray: the patient is the world, the picture is only evidence, and treatment follows from what the doctor believes.",
        "In the navigation scenario, which action changes the physical world, and who is accountable?",
        "Following the route moves the vehicle; the app only recommends. The driver remains accountable and can reject the route.",
        "The agent sees what we see. It acts on its belief, so a blocked sensor or a flaky test can lead a perfectly rational agent to a wrong action.",
        "What changes when such a system runs all the time?",
        moves=["Delivery robot: step through one decision and drag the red line to compare the street with what the lidar sees.", "Press the red button in any scenario to change the world in the middle of a run. Ask the class to predict the new belief before you step.", "CI agent: one flaky test misleads it. Watch the probabilities recover as more evidence arrives.", "Software test assistant: stop at the human approval, answer “no”, and discuss why a person decides here."],
    ), demo="agent-gallery")

    add("Enrichment • From agent loop to always-on agentic systems", ALWAYS_ON, note(
        "This is enrichment, beyond the prescribed syllabus, but it matters for software engineers. Modern agentic systems often run continuously. They wake up on triggers — events, schedules or messages — run the same perceive, plan, act loop, keep memory between runs, call tools, and coordinate with other agents.\n\nMap it back to the chapter. Percepts become events and tool results. Actuators become API calls and messages. Internal state becomes persistent memory. The performance measure becomes service objectives such as on-time rate and error rate. And because these agents act repeatedly and quickly, we add guardrails: permissions, budgets, approval gates for consequential actions, audit logs and a kill switch. A language model can be the decision component of such an agent, but on its own it is not the whole agent.",
        "Monitoring agents in operations teams watch alerts all night, open incidents and suggest fixes, but a human approves risky changes such as rollbacks in production.",
        "A night-shift security guard who works continuously, follows a rulebook, writes in a logbook, has keys to some doors but not others, and must call a supervisor before anything serious.",
        "Which actions of an always-on support agent should never be fully autonomous, and why?",
        "Refunds above a limit, account deletion, legal or medical statements — high-impact or hard-to-reverse actions need a human gate and an audit trail.",
        "More autonomy is always more efficient. Without limits, errors repeat at machine speed; autonomy must match the risk of each action.",
        "Let's run one: a restaurant that never sleeps.",
    ))

    add("Simulation 6 • Always-on multi-agent operations centre", sim("operations",
        "<strong>Enrichment activity.</strong> A restaurant's agent team runs continuously: orders arrive as events, specialist agents coordinate through a coordinator, a scheduled audit fires every 30 minutes, and consequential actions pass a human approval gate. Inject failures and change the autonomy level."), note(
        "The system is already running — it is always on. Orders arrive as events. The order agent validates them, the coordinator routes work, the inventory agent reserves ingredients, the kitchen agent assigns stations, the delivery agent assigns drivers, and the support agent monitors delivery times and talks to customers. Watch the message packets on the network and the heartbeat pulses on each agent.\n\nNow inject failures one at a time. Ingredient runs out: watch the order agent hide the dish, the inventory agent propose a reorder, and the support agent offer a substitute. Driver unavailable: the coordinator re-plans. Then change the autonomy level. With “suggest only”, every action waits for you, and the queue grows in rush hour. With “act within limits”, small actions run automatically and large ones wait. With “full autonomy”, nothing is reviewed — only acceptable in a sandbox. Finally press the kill switch: agents halt but events keep arriving.",
        "Food-delivery platforms, airline disruption management and cloud operations all use coordinated automated agents with human escalation.",
        "An air-traffic control tower: many specialists, one coordinating view, strict procedures, and humans who can override.",
        "Which performance measure would you use for this agent team, and how could optimizing one metric hurt another?",
        "On-time delivery rate, cancellations, waste and customer satisfaction. Optimizing on-time rate alone could cause cancelling difficult orders or over-promising; optimizing cost could cause stock-outs.",
        "Multi-agent means the agents are smarter. Each specialist here is simple; the behaviour comes from coordination, shared memory and well-designed permissions.",
        "Now you build these ideas yourself, in five labs.",
        moves=["Let it run 20 simulated minutes at 2×; point out heartbeats, packets and the scheduled audit.", "Inject “Ingredient runs out” and follow the log from inventory to order to support.", "Switch to “Suggest only” with rush-hour demand: count the approval queue; approve one, reject one refund.", "Press the kill switch and show orders piling up in Intake; resume."],
    ), demo="operations")

    add("Laboratory • One robot, five labs", LAB_ROUTE, note(
        "In the labs you follow one robot. It must deliver parcels on a campus that it does not know. In Lab 1 it can only react. In Lab 2 you decide what a good delivery is. In Lab 3 it gets a memory, a plan and a way to compare plans. In Lab 4 nobody tells it anything, and it learns by practice. In Lab 5 you get robots that fail, and you repair them.\n\nEvery lab works in four steps. First observe. Then predict, and write your prediction down, because later you will not remember it honestly. Then experiment, and change only one thing at a time. At the end explain the result with the words of this chapter.\n\nThe notebooks contain the campus, the simulation and the checks, so you never start from an empty file. Look for the word TODO: above every gap there is an instruction. If you are stuck for three minutes, open the hint.",
        "Robot companies work in the same order: first a simple controller, then a clear measure of success, then smarter planning, and at the end a long list of tests under new conditions.",
        "Like learning to cook one dish really well: you start with the simple version and improve the same dish each time, so you notice what each change does.",
        "Why should you write the prediction down before the run?",
        "After you have seen the result, it feels as if you knew it before. A written prediction shows what you really believed, and that is where you learn something.",
        "A wrong prediction costs marks. It does not. A prediction with a reason and an honest explanation afterwards gets full marks.",
        "Let's look at each lab.",
        moves=["Follow the road from left to right and ask what the robot can do at each stop that it could not do before.", "Choose the timetable that fits your class. In the five-hour day, Lab 5 has only 30 minutes, so plan 15 minutes for the presentations in the next class."],
    ))

    add("Laboratory • The five labs", lab_cards(), note(
        "Here is the plan of each lab: what you can do afterwards, the tasks, the questions and what you hand in. Choose a card, and the button opens the simulation that belongs to it.\n\nLab 3 is the centre. Simulation 4 now has a guided mode with six experiments: you predict first, and only then the Run button works. After each run press Save this run, and at the end copy the table into your notebook. The challenge mode has five problems without steps.\n\nLab 4 runs in Google Colab, because it uses Gymnasium. The other labs run in Jupyter, in VS Code or in Colab, and they need no extra libraries and no internet.",
        "Course labs at technical universities and training at robot companies use the same form: a simulator, a small piece of code, and a report that explains the result.",
        "Like the stations of a driving course: each one trains one skill, and the last one is the drive in real traffic.",
        "Which of the five robots in Simulation 4 do you expect to fail first in a dead end?",
        "The simple reflex robot. The same percept comes back, so the same rule fires again.",
        "The goal of Lab 3 is to find the best architecture. The goal is to say when each one is enough, because the ranking changes with the environment and the information.",
        "The same tasks, sorted by the concepts of this chapter.",
        moves=["Before Lab 3: open Simulation 4 from the card and do experiment A together. Let the class vote before you press Run.", "Before Lab 4: let everybody upload the notebook and the file ch2_lab4_tools.py to Colab and run the two setup cells.", "Use the checkpoint of a lab as an exit ticket in the last three minutes."],
    ), demo="lab-cards")

    add("Coding challenges • One per concept", CODING, note(
        "This table connects every concept with the lines that you write in the labs. Use it as a study guide before the exam: read the concept, cover the rest of the row, and try to write the line on paper.\n\nLook at the rows model-based, goal-based and utility-based. The programs are almost the same, and one line makes the difference: a memory in the first, the next step of a plan in the second, and value minus cost in the third.",
        "“Write a function that returns the option with the highest value” is a common interview question. It is Task 2 of Lab 2.",
        "Like practising each chord alone before you play the whole song.",
        "Which of these lines is the definition of rationality, written as code?",
        "best_route and the decision line of the utility robot: calculate the value of every option with the performance measure, then take the highest.",
        "The code is separate from the theory. Each line here is one definition from this chapter that a computer can run.",
        "How are the labs marked?",
    ))

    add("Laboratory notebook, marks and quality checks", DELIVERABLES, note(
        "Here is how the labs are marked. The largest parts are Lab 3 and Lab 4, because there you compare, build and explain. Nobody gets full marks for pressing Run. What counts is the prediction before the run, the numbers, and the reason.\n\nIf an agent fails and you can explain why, that is a good answer. A perfect-looking result without an explanation is not. If an AI tool or a classmate helped you, write that down. You must still be able to explain every line.",
        "Engineering reports in companies are judged on two things: can somebody repeat the test, and does the conclusion follow from the data?",
        "Like a science report: method, result, discussion and limits, not only the final number.",
        "What does another student need to repeat your result?",
        "The notebook with its outputs, the campus, the settings and the number of trips. One lucky run is not enough, so give an average when something is random.",
        "Only working code earns marks. The code is the smaller part in every lab.",
        "Let's check the whole chapter with a mixed assessment.",
    ))

    add("Chapter assessment • Mixed checkpoint", quiz("Ten questions covering the whole chapter: concepts, classification, prediction and debugging. Aim for at least 8 / 10.", FINAL), note(
        "This assessment covers every section. Use it at the end of hour five or as revision before the exam. If you score below eight, revisit the matching simulation: classification questions map to Simulation 3, rationality to Simulation 2, agent types to Simulation 4, learning to Simulation 5.",
        "Certification exams for cloud and AI roles use similar scenario-based questions rather than pure definitions.",
        "A full practice match after training individual skills.",
        "Which question type was hardest for the class: concept, prediction or debugging?",
        "Debugging is usually hardest; it requires simulating the program mentally — the core skill for implementing agents.",
        "Assessment is only for grades. It shows you which simulation to revisit.",
        "Close with review questions and reading.",
    ), demo="quiz")

    add("Review, discussion and further reading", REVIEW, note(
        "To finish: these seven questions are typical of what you should be able to answer in an exam, each with an example. The reading is Russell and Norvig, Chapter 2, which follows the same structure as our syllabus. Next chapter, we take the goal-based agent and study the search algorithms it uses — BFS, DFS and A* — which you have already seen working in Simulation 4.",
        "Every agent you meet — from a smart thermostat to an AI coding assistant — can be analysed with PEAS, environment properties and agent type.",
        "The chapter gave you a lens: once you learn to see percepts, actions and measures, you see agents everywhere.",
        "What is one idea from this chapter you will use when you next design software?",
        "Answers vary: write the performance measure first; check what the system cannot observe; add a human gate for risky actions; test agents against edge cases.",
        "Agents are only about robots or chatbots. Any software that senses and acts towards a measured goal can be designed as an agent.",
        "Last, what you can expect in the labs.",
    ))

    add("What to expect • All labs on one map", lab_expect.overview(LAB_CARDS), note(
        "This map shows all the practical work of the chapter. In the middle are the five labs that we do together in class. They belong together, because the same robot returns in each of them, so please do them in this order.\n\nBelow are two advanced labs of 90 minutes. They are extra. The vacuum lab is good after Lab 3, when you want more practice with Python. The restaurant lab is the more difficult one and needs Lab 4 first.\n\nAbove is the work for home. Tutorial 1 comes before Lab 1. The agent for notebook files can be done at any time. You finish the take-home task after Chapter 3, because it needs search.",
        "Companies train new engineers in the same way: a shared course first, then projects for depth, then work on your own.",
        "A trek with a guide, two side trips, and walks that you do alone.",
        "Which lab would you skip if you had only one week, and what would you miss later?",
        "There is no good one to skip among the class labs: Lab 3 uses the rule of Lab 1, and Lab 5 expects Labs 1 to 3. The advanced labs are the ones that can wait.",
        "Advanced labs are necessary for full marks. They are extra practice, and the 100 lab marks come from the class labs, the laboratory notebook and the reflection.",
        "Let's look at the class labs first.",
        moves=["Press “Class labs”, “Advanced labs” and “Take-home extensions” one after the other while you speak. The rest of the map becomes pale.", "Click Lab 3 to open its card, then use the list on the left to come back.", "Tell the class now which extensions you expect, and the dates."],
    ), demo="lab-expect")

    add("What to expect • The five class labs", lab_expect.class_labs(LAB_CARDS), note(
        "Each row is one lab, and all bars have the same time scale. Dark blue is the time in which you write code. Look how short it is. Most of the time you watch, predict, test and explain.\n\nThe number on the right counts the lines that you write yourself. In Lab 3 it is one line for each of the five robots.\n\nRead the last column before you start. In Lab 1 your robot will get stuck. In Lab 5 the repaired robot still fails somewhere. These are not mistakes in the lab. They are the results that you explain.",
        "Testing often takes more time than writing the code, also in professional robot software.",
        "Like a science practical: setting up the experiment is short, and understanding the result takes longer.",
        "Why does Lab 3 have 35 minutes of experiments and only five lines of code?",
        "One line makes the difference between two architectures. To know when this line helps, you need several worlds and fair comparisons.",
        "More code means a more difficult lab. Lab 5 has one or two lines and asks for the most judgement.",
        "Some of you will want more. That is what the advanced labs are for.",
        moves=["Ask the class to find the longest dark blue part before you explain the colours.", "Let each student choose the surprise that they believe least. Come back to it after that lab."],
    ), demo="lab-expect")

    add("What to expect • Advanced labs", lab_expect.advanced_labs(), note(
        "Both advanced labs take 90 minutes. The height of each step shows its time.\n\nIn the vacuum lab you write three minds for the same robot: one that only reacts, one that remembers, and one that calculates with probabilities. It needs only Python, and it is good practice if the first labs went too fast for you.\n\nThe restaurant lab is the more difficult one. You build a waiter with rules, a waiter with a small language model, and a waiter that learns from points. Use Google Colab, because the model has to be downloaded. Do not be surprised if the language waiter says something that is not true. Finding such a case is part of the lab.",
        "Customer-service systems combine the same parts: fixed rules, a language model with tools, and sometimes a policy that learns.",
        "Learning to cook one dish in three ways, to find out which one suits which guest.",
        "The tool says that pizza is not on the menu, and the language waiter says that the order is placed. Whom do you believe?",
        "The tool. It reads the real menu. The model only writes text that sounds right, so important facts must come from the tools.",
        "The waiter with the language model is always the best one. Rules are fast and predictable, and they are enough when the inputs are few and known.",
        "And what can you do at home?",
        moves=["Ask who has used LangChain or a language model in a program before. Put these students into different groups.", "For the restaurant lab, let everybody run the two setup cells first, because the model downloads while you explain."],
    ), demo="lab-expect")

    add("What to expect • Take-home extensions", lab_expect.take_home(), note(
        "These three tasks are for home. Tutorial 1 is short, about 30 minutes, and you write no code. Do it before Lab 1.\n\nThe agent for notebook files is a small, useful tool. You add two actions and keep the agent safe. Work at your own speed.\n\nThe take-home task is the largest one. You can write part A now, because it uses PEAS and the properties of an environment. Parts B and C need the search algorithms of Chapter 3.\n\nAt the bottom you see how to prepare a class lab. Every notebook has a second file with tools. Keep both in the same folder, run the setup cell at home, and look for the word Ready.",
        "File tools and backup programs have the same rule as this agent: never overwrite without permission.",
        "Training between two matches: short, regular and without a coach.",
        "The notebook agent refuses to create a file with a name that already exists. Is this a limitation or a good decision?",
        "A good decision. A refusal costs a moment, but an overwritten file is lost. The performance measure includes safety.",
        "The setup cell shows an error, so the lab is broken. Usually the tools file is not in the same folder. In Colab you upload it again in every new session.",
        "Chapter 3: problem-solving agents and search.",
        moves=["Show the folder with the two files of Lab 1 on the projector and run the setup cell.", "Give the date for Tutorial 1 and for the take-home task."],
    ), demo="lab-expect")
    return s
