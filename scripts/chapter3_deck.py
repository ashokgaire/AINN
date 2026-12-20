"""Chapter 3 (Problem Solving and Search Algorithms) interactive deck: slides, checkpoints, lecturer notes.

generate_chapter_web_decks.py renders these slides into one self-contained HTML page. The simulations of this chapter are in
scripts/chapter3/js/ (10_logic.js holds all algorithms, without page access) and their styles in scripts/chapter3/chapter3.css.
Three simulations are the same ones as in the labs: the campus search, the climber in the fog and the game tree. They come from
scripts/chapters3to7/js/. Basic layout classes, helpers and the quiz engine are shared with Chapter 2.
"""

import json
from pathlib import Path

from chapter2_deck import mcq, note, quiz, render_notes, sim
from chapter3_algorithms import SLIDES as ALGORITHM_SLIDES
from chapter3_statespace import transition_slide, vacuum_slide
from chapter3_classwork import CLASSWORK, solution_html
from chapter3_cwsteps import walkthrough
from chapter3_heuristics import guess_slide, puzzle_slide
from chapter3_astar_h import compare_slide, over_slide, under_slide, values_slide
from chapter3_classwork import solution_html as _solution_html
from chapter3_games import minimax_slide, zero_sum_slide
from chapter3_chess import chess_alphabeta_slide, chess_horizon_block, chess_minimax_slide
from chapter3_applied import APPLIED, round_slide
from chapter3_truck import truck_slide
from chapter3_inside import ab_stack_slide, minimax_stack_slide, population_slide, wheel_slide
from chapter3_gacases import cases_slide, lab_slide as ga_lab_slide
from section_break import section_break

ALGORITHM_SLIDES["minimax"] = minimax_slide

SCRIPTS = Path(__file__).resolve().parent
SHARED_JS = ["00_common.js", "01_sprites.js", "70_teaching.js"]
LAB_JS = ["guide.js", "search.js", "climb.js", "gametree.js"]
LAB_CSS = ["labs.css", "climb.css", "gametree.css"]


def chapter3_assets():
    """Return (css, js): the shared toolkit first, then the simulations of the labs, then the files of Chapter 3."""
    read = lambda path: path.read_text(encoding="utf-8")
    labs = SCRIPTS / "chapters3to7" / "js"
    css = [SCRIPTS / "chapter2" / "chapter2.css", SCRIPTS / "chapter2" / "labs.css", *(labs / name for name in LAB_CSS), SCRIPTS / "chapter3" / "chapter3.css"]
    js = [SCRIPTS / "chapter2" / "js" / name for name in SHARED_JS] + [labs / name for name in LAB_JS] + sorted((SCRIPTS / "chapter3" / "js").glob("*.js"))
    return "\n".join(map(read, css)), "\n".join(map(read, js))


def labsim(kind, intro, config):
    """A simulation of the labs on a slide, with its own settings and without the guided experiments."""
    data = json.dumps(config, ensure_ascii=False).replace("</", "<\\/")
    return f'<p class="c2-lead">{intro}</p><div class="demo c2-sim" data-demo="{kind}"><script type="application/json" data-config>{data}</script></div>'


# Simulation 3: what kind of search each of the three is, before the students run them.
THREE_BLIND = (
    '<div class="k3-kinds">'
    '<div class="k3-kind" style="--c:#2f7fd6"><b>BFS</b><span>breadth-first</span>'
    '<p><em>Frontier:</em> a <strong>queue</strong>, the oldest square leaves first.</p>'
    '<p><em>Order:</em> level by level, like a wave: all squares 1 step away, then 2, then 3.</p>'
    '<p><em>Way:</em> the <strong>shortest</strong>. <em>Memory:</em> the whole wave, <strong>large</strong>.</p></div>'
    '<div class="k3-kind" style="--c:#8e5bd8"><b>DFS</b><span>depth-first</span>'
    '<p><em>Frontier:</em> a <strong>stack</strong>, the newest square leaves first.</p>'
    '<p><em>Order:</em> down one corridor as far as possible, then back up.</p>'
    '<p><em>Way:</em> any way, often <strong>long</strong>. <em>Memory:</em> one path and its side branches, <strong>small</strong>.</p></div>'
    '<div class="k3-kind" style="--c:#d6336c"><b>IDS</b><span>iterative deepening = DFS + a limit, in a loop</span>'
    '<p><em>Frontier:</em> a <strong>stack</strong>, like DFS, but never deeper than the <strong>limit</strong>.</p>'
    '<p><em>Order:</em> limit 0, 1, 2, … Every round starts again at S, so the goal is found level by level, like BFS.</p>'
    '<p><em>Way:</em> the <strong>shortest</strong>, like BFS. <em>Memory:</em> <strong>small</strong>, like DFS. <em>Price:</em> the near squares are visited again in every round.</p></div>'
    '</div>'
    '<p class="k3-kinds-foot">All three are <strong>uninformed</strong> (blind) searches: they use only the map, never where G is. '
    'IDS is not a third order of its own. It is DFS inside a loop, and the loop makes it find the goal level by level like BFS. '
    'On a campus this small every frontier stays small; the memory difference shows in large trees (next simulation). '
    'Use <strong>⏭ Finish this round</strong> to jump from one limit to the next.</p>'
)


# The campuses of the lecture. The labs use others, so that their predictions stay open.
BLIND = {
    "Long wall": "..............\n.......#......\n.......#......\n.......#......\n..S....#...G..\n.......#......\n.......#......\n.......#......\n.......#......",
    "Rooms": "......#.......\n..S...#.......\n......#...#...\n..........#...\n####.######...\n.......#......\n.......#...G..\n..............\n.......#......",
    "Goal in the west": "..............\n..............\n..............\n..............\n.G.......S....\n..............\n..............\n..............\n..............",
}
PRICED = {
    "Pond": "..............\n...~~~~.......\n...~~~~~......\n.S.~~~~~~..G..\n...~~~~~......\n....~~~.......\n..............",
    "Wet gate": "......#.......\n......#.......\n......#.......\n.S....~.....G.\n......#.......\n......#.......\n......#.......\n......#.......\n..............",
    "Dead end": "..............\n....######....\n.........#....\n.........#....\n..S......#..G.\n.........#....\n.........#....\n....######....\n..............",
}
BOOKTREE = {"3 × 3 moves": {"shape": [3, 3], "leaves": [3, 12, 8, 2, 4, 6, 14, 5, 2]},
            "4 levels": {"shape": [2, 2, 2, 2], "leaves": [3, 17, 2, 12, 15, 25, 0, 2, 5, 3, 2, 14, 1, 9, 7, 4]}}

# ---------------------------------------------------------------------------
# Slide bodies
# ---------------------------------------------------------------------------

COVER = """
<div class="c2-cover">
  <div>
    <p class="c2-lead">In Chapter 2 the goal-based robot called a ready-made function to find its way. Now we open this function. An agent that <strong>searches</strong> tries out actions in its head before it moves.</p>
    <div class="c2-pills"><span class="c2-pill">8 lecture hours</span><span class="c2-pill">17 interactive simulations</span><span class="c2-pill">checkpoint after every section</span><span class="c2-pill">four labs</span></div>
    <p class="c2-small">CMP 342 · Pokhara University · NCIT BE Software Engineering · Chapter 3 of 7</p>
  </div>
  <div class="c2-cover-map">
    <div><b>3.1</b> Problem solving</div>
    <div><b>3.2.1</b> Uninformed search: BFS, DFS, iterative deepening</div>
    <div><b>3.2.2</b> Informed search: heuristics, greedy, A*</div>
    <div><b>3.3</b> Local search: hill climbing, annealing, genetic algorithms</div>
    <div><b>3.4</b> Games: minimax and alpha–beta pruning</div>
  </div>
</div>
"""

ROUTE = """
<p class="c2-lead"><strong>Syllabus aim:</strong> formulate real-world problems and apply search algorithms to solve them.</p>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th>Hour</th><th>Syllabus</th><th>The question</th><th>You experiment with</th></tr></thead>
<tbody>
<tr><td>1</td><td>3.1 Problem solving</td><td>How do I describe a problem so that a program can solve it?</td><td>two jugs and six rules</td></tr>
<tr><td>2–3</td><td>3.2.1 Uninformed search</td><td>In which order do I try things if I know nothing about the goal?</td><td>a tree, a campus, the cost of growth</td></tr>
<tr><td>4–5</td><td>3.2.2 Informed search</td><td>What is a good guess worth?</td><td>the highways of Nepal, the 8-puzzle, a pond</td></tr>
<tr><td>6–7</td><td>3.3 Local search</td><td>What if only the result counts, not the way to it?</td><td>a climber in the fog, 8 queens, a population of boards</td></tr>
<tr><td>7–8</td><td>3.4 Adversarial search</td><td>What if somebody works against me?</td><td>a game tree, tic-tac-toe, Bagh-Chal</td></tr>
</tbody></table></div>
<div class="c2-split">
<div><h3>At the end you can</h3><ul>
<li>write a real problem as states, actions, costs and a goal,</li>
<li>trace BFS, DFS, iterative deepening, greedy search and A* on paper,</li>
<li>say which search is complete and optimal, and under which condition,</li>
<li>use local search when a good result is enough,</li>
<li>calculate minimax values and cut branches with alpha–beta.</li></ul></div>
<div class="c2-callout"><strong>One colour code for the whole chapter.</strong> Yellow is the <strong>frontier</strong>: known, not visited yet. Teal is <strong>visited</strong>. Each algorithm keeps its own colour: BFS blue, DFS violet, lowest cost gold, greedy orange, A* green.</div>
</div>
"""

AGENT = """
<p class="c2-lead">A <strong>problem-solving agent</strong> is a goal-based agent that looks for a <strong>sequence of actions</strong>. A reflex agent asks “What do I do now?” This one asks “What will happen if I do this, then this, then this?”</p>
<div class="k3-scroll"><svg class="k3-fig" viewBox="0 0 980 262" role="img" aria-label="The agent sees the state of the world. In its head it tries sequences of actions in a model. Only the best sequence is carried out in the world.">
  <defs><marker id="k3-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#5b7088"/></marker></defs>
  <rect x="10" y="66" width="220" height="130" rx="16" fill="#e3f0d2" stroke="#86ab57" stroke-width="2.5"/><text class="h" x="120" y="120">The world</text><text class="s" x="120" y="146">every step costs time,</text><text class="s" x="120" y="166">and some can not be undone</text>
  <ellipse cx="642" cy="131" rx="314" ry="118" fill="#fff" stroke="#9fb6cb" stroke-width="2.5"/><text class="h" x="640" y="44">In its head: a model of the world</text>
  <g stroke="#b3c3d2" stroke-width="3" fill="none"><path d="M430 140L530 92M430 140L530 188M560 88L660 72M560 92L660 112M560 188L660 166M560 192L660 212M690 72L790 72"/></g>
  <g stroke="#0f9d76" stroke-width="7" fill="none" stroke-linecap="round"><path d="M430 140L530 188M560 188L660 166M690 166L790 152M820 152L868 152"/></g>
  <g fill="#8fcfcb" stroke="#2f8f89" stroke-width="2.5"><circle cx="418" cy="140" r="17"/><circle cx="545" cy="90" r="15"/><circle cx="545" cy="189" r="15"/><circle cx="675" cy="166" r="15"/><circle cx="805" cy="152" r="15"/></g>
  <g fill="#ffdf94" stroke="#c58a0c" stroke-width="2.5"><circle cx="675" cy="72" r="15"/><circle cx="675" cy="113" r="15"/><circle cx="675" cy="213" r="15"/><circle cx="805" cy="72" r="15"/></g>
  <path d="M876 164V128M876 128L906 138L876 148Z" fill="#1d8a5b" stroke="#1d8a5b" stroke-width="3" stroke-linejoin="round"/>
  <g stroke="#5b7088" stroke-width="3" fill="none"><path d="M234 104H318" marker-end="url(#k3-a)"/><path d="M322 162H240" marker-end="url(#k3-a)"/></g><text x="278" y="92">sees</text><text x="282" y="188">does</text>
</svg></div>
<div class="c2-cards k3-three">
  <div class="c2-card"><span class="c2-kicker">What it needs</span><h4>A model</h4><p>It must know the result of every action without doing it.</p></div>
  <div class="c2-card"><span class="c2-kicker">What it gains</span><h4>Mistakes cost nothing</h4><p>A wrong turn in the head takes a microsecond. On the road it takes an hour.</p></div>
  <div class="c2-card"><span class="c2-kicker">When it works best</span><h4>A quiet world</h4><p>Known, fully observable, deterministic and static. Then the plan is still right when it is carried out.</p></div>
</div>
"""

PROCESS = """
<p class="c2-lead">Every problem in this chapter goes through the same four phases. The second one needs a person, and it decides whether the others can succeed.</p>
<div class="c2-flowrow">
  <div><small>1</small><strong>Formulate the goal</strong><p>What do I want? The medicine must be at the health post.</p></div><span>→</span>
  <div><small>2</small><strong>Formulate the problem</strong><p>Which states and actions do I look at? Squares and four directions.</p></div><span>→</span>
  <div><small>3</small><strong>Search</strong><p>Try sequences of actions in the model until one reaches the goal.</p></div><span>→</span>
  <div><small>4</small><strong>Execute</strong><p>Carry out the solution, one action after the other.</p></div>
</div>
<pre class="k3-code">def problem_solving_agent(percept):
    state = update(state, percept)
    if plan is empty:
        goal    = formulate_goal(state)            <b># 1</b>
        problem = formulate_problem(state, goal)   <b># 2</b>
        plan    = search(problem)                  <b># 3</b>
    return plan.pop_first()                        <b># 4</b></pre>
<div class="c2-split">
<div class="c2-callout"><strong>Eyes closed.</strong> In a world that never changes, the agent can carry out the whole plan without looking. This is called <strong>open loop</strong>.</div>
<div class="c2-callout warn"><strong>Eyes open.</strong> On Tuesday the bridge was gone. In the real world the agent must check its percepts and <strong>plan again</strong> if something is different. This is a <strong>closed loop</strong>.</div>
</div>
"""

PRODUCTION = """
<p class="c2-lead">A <strong>production system</strong> is the classic way to write a problem solver. It keeps three things apart: what is true now, what can be done, and who decides.</p>
<div class="c2-cards k3-three">
  <div class="c2-card"><span class="c2-kicker">Part 1</span><h4>Working memory</h4><p>The current state. For example (a, b) = (5, 0): five litres in the big jug, none in the small one.</p></div>
  <div class="c2-card"><span class="c2-kicker">Part 2</span><h4>Rule base</h4><p>Productions of the form <strong>IF</strong> condition <strong>THEN</strong> action. The condition is checked against the working memory.</p></div>
  <div class="c2-card"><span class="c2-kicker">Part 3</span><h4>Control strategy</h4><p>Often several rules match. The strategy chooses one of them. This is where search comes in.</p></div>
</div>
<div class="c2-flowrow"><div><small>MATCH</small><strong>Which rules fit?</strong><p>All of them form the conflict set.</p></div><span>→</span><div><small>CHOOSE</small><strong>Take one</strong><p>The control strategy decides.</p></div><span>→</span><div><small>FIRE</small><strong>Change the memory</strong><p>The action makes a new state.</p></div><span>↺</span></div>
<div class="c2-split">
<div><h3>A good control strategy</h3><ul><li><strong>causes motion:</strong> it does not walk in a circle,</li><li><strong>is systematic:</strong> it does not forget a possibility.</li></ul></div>
<div><h3>Types of production systems</h3><ul>
<li><strong>Monotonic:</strong> a rule that fires never blocks another rule that could have fired. Proving theorems is like this.</li>
<li><strong>Commutative:</strong> monotonic, and the order of the rules does not change the result.</li>
<li><strong>Not monotonic:</strong> an action can destroy a possibility. Most games and robots are like this.</li></ul></div>
</div>
"""

DEFINED = """
<p class="c2-lead">A program can only search if somebody can say exactly when the job is done. Many important problems do not start like that.</p>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th></th><th>Well-defined problem</th><th>Ill-defined problem</th></tr></thead>
<tbody>
<tr><td><strong>Start</strong></td><td>known exactly</td><td>partly unknown</td></tr>
<tr><td><strong>Actions</strong></td><td>a clear list with clear results</td><td>open, new ideas are allowed</td></tr>
<tr><td><strong>Goal</strong></td><td>a test says yes or no</td><td>people disagree whether it is reached</td></tr>
<tr><td><strong>Solution</strong></td><td>can be checked and compared</td><td>better or worse, never simply right</td></tr>
<tr><td><strong>Examples</strong></td><td>8-puzzle, shortest route, Sudoku, 8 queens</td><td>design a nice city centre, write a good essay, improve traffic</td></tr>
</tbody></table></div>
<h3>From ill-defined to well-defined: “Make our canteen better”</h3>
<div class="c2-flowrow">
  <div><small>CHOOSE</small><strong>What exactly?</strong><p>The waiting time at lunch.</p></div><span>→</span>
  <div><small>MEASURE</small><strong>When is it good?</strong><p>Nobody waits longer than 8 minutes.</p></div><span>→</span>
  <div><small>LIMIT</small><strong>What may change?</strong><p>The break times of 14 classes.</p></div><span>→</span>
  <div><small>RESULT</small><strong>A search problem</strong><p>Give each class one of five break times.</p></div>
</div>
<div class="c2-callout warn"><strong>Something is always lost.</strong> The new problem says nothing about the taste of the food. The step from ill-defined to well-defined is a decision of people, and it should be written down.</div>
"""

FORMULATE = """
<p class="c2-lead">A well-defined search problem has <strong>five parts</strong>. If you can fill in this table, you can use every algorithm of this chapter.</p>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th>Part</th><th>Relief truck</th><th>Two jugs</th><th>8-puzzle</th></tr></thead>
<tbody>
<tr><td><strong>States</strong> and the initial state</td><td>the square of the truck; the depot</td><td>(a, b); (0, 0)</td><td>the position of 8 tiles and the gap; any board</td></tr>
<tr><td><strong>Actions</strong> in a state</td><td>north, east, south, west, if possible</td><td>the rules that match</td><td>slide one of 2 to 4 tiles into the gap</td></tr>
<tr><td><strong>Transition model</strong> Result(s, a)</td><td>the next square</td><td>the new amounts</td><td>tile and gap change places</td></tr>
<tr><td><strong>Goal test</strong></td><td>at the health post?</td><td>a = 4?</td><td>1 to 8 in order?</td></tr>
<tr><td><strong>Path cost</strong> g</td><td>the fuel of all squares</td><td>1 for each rule</td><td>1 for each move</td></tr>
</tbody></table></div>
<div class="c2-split">
<div><h3>The state space</h3><p>All states that can be reached, with the actions as arrows between them. It is a graph. A <strong>solution</strong> is a path from the initial state to a goal. An <strong>optimal</strong> solution has the lowest path cost.</p>
<p>Two jugs: 24 pairs of amounts. 8-puzzle: 181 440 boards. 15-puzzle: about 10<sup>13</sup>.</p></div>
<div><h3>Abstraction</h3><p>The state of the truck says nothing about the radio, the driver or the weather. <strong>Leave out what does not change the solution.</strong></p>
<p>The test: can every step of the simple plan really be carried out in the detailed world? Then the abstraction is valid.</p></div>
</div>
"""

SEARCHING = """
<p class="c2-lead">All algorithms of the next three hours are the <strong>same loop</strong>. They differ in one line only: which node leaves the frontier next?</p>
<div class="c2-split">
<pre class="k3-code">def search(problem):
    frontier = [start]
    while frontier:
        node = <b>take one out of the frontier</b>
        if node is a goal:
            return the way to node
        for child in expand(node):
            if child is new:
                add child to the frontier
    return "no solution"</pre>
<div><h3>Words you need</h3><ul>
<li><strong>Node:</strong> a state together with the way that led to it. The same state can appear in several nodes.</li>
<li><strong>Expand:</strong> apply all actions to a node and create its children.</li>
<li><strong>Frontier:</strong> nodes that are created and not expanded yet.</li>
<li><strong>Explored set:</strong> states that we know already. Without it, the search can run in circles.</li></ul></div>
</div>
<h3>Four questions for every search</h3>
<div class="c2-cards">
  <div class="c2-card"><h4>Complete?</h4><p>Does it always find a solution if there is one?</p></div>
  <div class="c2-card"><h4>Optimal?</h4><p>Is the solution that it finds the cheapest one?</p></div>
  <div class="c2-card"><h4>Time?</h4><p>How many nodes does it create?</p></div>
  <div class="c2-card"><h4>Space?</h4><p>How many nodes must it remember at the same time?</p></div>
</div>
<div class="c2-callout"><strong>Three letters.</strong> <strong>b</strong> is the branching factor, the largest number of children. <strong>d</strong> is the depth of the nearest goal. <strong>m</strong> is the length of the longest path.</div>
"""

BFS = """
<p class="c2-lead"><strong>Breadth-first search</strong> visits all nodes of one level before the next level. The frontier is a <strong>queue</strong>: first in, first out.</p>
<div class="c2-split">
<pre class="k3-code">frontier = deque([start])
before   = {start: None}
while frontier:
    here = frontier.<b>popleft()</b>  <b># oldest</b>
    if here == goal:
        break
    for there in neighbours(here):
        if there not in before:
            before[there] = here
            frontier.append(there)</pre>
<div class="table-wrap k3-fit"><table class="k3-roomy"><tbody>
<tr><td><strong>Complete</strong></td><td class="c2-good">yes, if b is finite</td></tr>
<tr><td><strong>Optimal</strong></td><td>yes, if <strong>all steps cost the same</strong></td></tr>
<tr><td><strong>Time</strong></td><td>O(b<sup>d</sup>)</td></tr>
<tr><td><strong>Space</strong></td><td class="c2-bad">O(b<sup>d</sup>)</td></tr>
</tbody></table></div>
</div>
<h3>Why memory is the real problem</h3>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th>Depth of the goal (b = 10)</th><th>Nodes</th><th>Time, 1 million nodes per second</th><th>Memory, 1 kB per node</th></tr></thead>
<tbody><tr><td>4</td><td>11 111</td><td>11 milliseconds</td><td>11 MB</td></tr><tr><td>6</td><td>1 111 111</td><td>1.1 seconds</td><td>1.1 GB</td></tr><tr><td>8</td><td>about 10<sup>8</sup></td><td>2 minutes</td><td class="c2-bad">111 GB</td></tr><tr><td>10</td><td>about 10<sup>10</sup></td><td>3 hours</td><td class="c2-bad">11 TB</td></tr></tbody></table></div>
<div class="c2-callout tip"><strong>The first way that BFS finds has the fewest steps,</strong> because all shorter ways were finished before. Fewest steps is not the same as cheapest.</div>
"""

DFS = """
<p class="c2-lead"><strong>Depth-first search</strong> follows one way to its end and then goes back to the last choice. The frontier is a <strong>stack</strong>: last in, first out.</p>
<div class="c2-split">
<pre class="k3-code">frontier = [start]
before   = {start: None}
while frontier:
    here = frontier.<b>pop()</b>  <b># newest</b>
    if here == goal:
        break
    for there in neighbours(here):
        if there not in before:
            before[there] = here
            frontier.append(there)</pre>
<div class="table-wrap k3-fit"><table class="k3-roomy"><tbody>
<tr><td><strong>Complete</strong></td><td>only in a finite space, and only if it avoids known states</td></tr>
<tr><td><strong>Optimal</strong></td><td class="c2-bad">no, it returns the first way that it finds</td></tr>
<tr><td><strong>Time</strong></td><td class="c2-bad">O(b<sup>m</sup>), bad if m is much larger than d</td></tr>
<tr><td><strong>Space</strong></td><td class="c2-good">O(b · m) on a tree</td></tr>
</tbody></table></div>
</div>
<div class="c2-cards k3-three">
  <div class="c2-card"><span class="c2-kicker">Its strength</span><h4>Almost no memory</h4><p>With b = 10 and m = 12, DFS on a tree stores 121 nodes. BFS would store a million at depth 6.</p></div>
  <div class="c2-card"><span class="c2-kicker">Its weakness</span><h4>One wrong turn</h4><p>If the first branch is endless, DFS never comes back, even if the goal is right beside the start.</p></div>
  <div class="c2-card"><span class="c2-kicker">Be careful</span><h4>The set of known states</h4><p>On a graph we keep <code>before</code> to avoid circles. Then the small memory is gone too.</p></div>
</div>
<div class="c2-callout tip"><strong>Depth-limited search</strong> is DFS that stops at depth ℓ. No endless branch can catch it. But who tells us a good limit?</div>
"""

IDS = """
<p class="c2-lead"><strong>Iterative deepening</strong> does not guess the limit. It runs depth-limited DFS with limit 0, then 1, then 2, until it finds the goal.</p>
<div class="c2-split">
<pre class="k3-code">for limit in 0, 1, 2, 3, ...:
    answer = <b>depth_limited(start, limit)</b>
    if answer is found:
        return answer</pre>
<div class="table-wrap k3-fit"><table class="k3-roomy"><tbody>
<tr><td><strong>Complete</strong></td><td class="c2-good">yes, like BFS</td></tr>
<tr><td><strong>Optimal</strong></td><td>yes, if all steps cost the same</td></tr>
<tr><td><strong>Time</strong></td><td>O(b<sup>d</sup>), like BFS</td></tr>
<tr><td><strong>Space</strong></td><td class="c2-good">O(b · d), like DFS</td></tr>
</tbody></table></div>
</div>
<h3>“But it repeats everything!” Yes, and it hardly matters</h3>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th>b = 10, goal at depth 5</th><th>depth 0</th><th>1</th><th>2</th><th>3</th><th>4</th><th>5</th><th>Sum</th></tr></thead>
<tbody>
<tr><td>Nodes on the level</td><td>1</td><td>10</td><td>100</td><td>1 000</td><td>10 000</td><td>100 000</td><td><strong>111 111</strong> (BFS)</td></tr>
<tr><td>Visited how often</td><td>6 ×</td><td>5 ×</td><td>4 ×</td><td>3 ×</td><td>2 ×</td><td>1 ×</td><td></td></tr>
<tr><td>Work of iterative deepening</td><td>6</td><td>50</td><td>400</td><td>3 000</td><td>20 000</td><td>100 000</td><td><strong>123 456</strong></td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Only 11% more work, and the memory falls from 111 111 nodes to 51.</strong> Nearly all nodes of a tree are on its last level, and this level is visited once. If the space is large and the depth is unknown, this is the uninformed search to prefer.</div>
"""

UNINFORMED = """
<p class="c2-lead">These searches are called <strong>uninformed</strong> or blind. They know the goal only when they stand on it.</p>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th></th><th><i class="k3-dot" style="background:#2f7fd6"></i>Breadth-first</th><th><i class="k3-dot" style="background:#8e5bd8"></i>Depth-first</th><th>Depth-limited (ℓ)</th><th><i class="k3-dot" style="background:#0b858c"></i>Iterative deepening</th><th><i class="k3-dot" style="background:#c98a06"></i>Lowest cost</th></tr></thead>
<tbody>
<tr><td><strong>Next node</strong></td><td>the oldest</td><td>the newest</td><td>the newest, above ℓ</td><td>the newest, ℓ grows</td><td>lowest g</td></tr>
<tr><td><strong>Complete</strong></td><td>yes</td><td>no *</td><td>only if ℓ ≥ d</td><td>yes</td><td>yes, if every step costs more than some ε &gt; 0</td></tr>
<tr><td><strong>Optimal</strong></td><td>if steps cost the same</td><td>no</td><td>no</td><td>if steps cost the same</td><td><strong>yes</strong></td></tr>
<tr><td><strong>Time</strong></td><td>O(b<sup>d</sup>)</td><td>O(b<sup>m</sup>)</td><td>O(b<sup>ℓ</sup>)</td><td>O(b<sup>d</sup>)</td><td>depends on the costs</td></tr>
<tr><td><strong>Space</strong></td><td>O(b<sup>d</sup>)</td><td>O(b · m)</td><td>O(b · ℓ)</td><td>O(b · d)</td><td>depends on the costs</td></tr>
</tbody></table></div>
<p class="c2-small">* Yes in a finite state space if known states are not visited again. The space of DFS and its relatives is for search on a tree.</p>
<div class="c2-split">
<div><h3>Choose BFS when</h3><ul><li>the goal is near, and memory is enough,</li><li>you need the fewest steps.</li></ul></div>
<div><h3>Choose DFS when</h3><ul><li>there are many solutions, all of them deep,</li><li>any solution is good enough.</li></ul></div>
</div>
"""

PRICES = """
<p class="c2-lead">On the relief map a square of road costs 1 and a steep hill 8. BFS counts squares, so it does not see this. The frontier needs a better order: a <strong>priority queue</strong>, in which the node with the smallest number leaves first.</p>
<div class="k3-scroll"><svg class="k3-fig" viewBox="0 0 980 190" role="img" aria-label="A line from the start over the node n to the goal. g of n is the cost of the way behind. h of n is the estimate of the way ahead.">
  <path d="M70 96Q160 30 250 96T470 96" fill="none" stroke="#c98a06" stroke-width="9" stroke-linecap="round"/><path d="M510 96H890" stroke="#e4572e" stroke-width="7" stroke-dasharray="4 15" stroke-linecap="round"/>
  <circle cx="62" cy="96" r="20" fill="#8fcfcb" stroke="#2f8f89" stroke-width="3"/><circle cx="490" cy="96" r="24" fill="#f2b632" stroke="#9c6509" stroke-width="3"/><text class="h" x="490" y="102">n</text><path d="M904 108V62M904 62L942 75L904 88Z" fill="#1d8a5b" stroke="#1d8a5b" stroke-width="4" stroke-linejoin="round"/>
  <text x="62" y="146">start</text><text x="910" y="146">goal</text><text class="h" x="262" y="154">g(n): what did the way cost so far?</text><text class="s" x="262" y="176">known exactly</text><text class="h" x="700" y="154">h(n): how far is it still?</text><text class="s" x="700" y="176">only a guess</text>
</svg></div>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th>Search</th><th>Priority f(n)</th><th>It looks</th><th>Group</th></tr></thead>
<tbody>
<tr><td><i class="k3-dot" style="background:#c98a06"></i><strong>Lowest cost first</strong> (uniform-cost, Dijkstra)</td><td><code>g(n)</code></td><td>only back</td><td>uninformed</td></tr>
<tr><td><i class="k3-dot" style="background:#e4572e"></i><strong>Greedy best-first</strong></td><td><code>h(n)</code></td><td>only ahead</td><td>informed</td></tr>
<tr><td><i class="k3-dot" style="background:#0f9d76"></i><strong>A*</strong></td><td><code>g(n) + h(n)</code></td><td>back and ahead</td><td>informed</td></tr>
</tbody></table></div>
<div class="c2-split"><div class="c2-callout"><strong>Best-first search</strong> is the common name: one loop, one priority queue, and a function f that gives every node a number.</div>
<div class="c2-callout tip"><strong>A first guess for h:</strong> on a map, the straight line to the goal. No road is shorter, so this guess is never too large. Such a guess is called <strong>admissible</strong>. More on good guesses after A*.</div></div>
"""

GREEDY = """
<p class="c2-lead"><strong>Greedy best-first search</strong> always visits the node that <em>seems</em> nearest to the goal: f(n) = h(n). It never asks what the way has cost.</p>
<div class="c2-split">
<div>
<h3>Trace: Kathmandu to Tansen</h3>
<div class="table-wrap k3-fit"><table class="k3-roomy"><thead><tr><th>Visit</th><th>Frontier with h</th></tr></thead><tbody>
<tr><td>Kathmandu</td><td><strong>Naubise 156</strong></td></tr>
<tr><td>Naubise</td><td><strong>Mugling 100</strong>, Hetauda 154</td></tr>
<tr><td>Mugling</td><td><strong>Dumre 86</strong>, Narayangadh 88, Gorkha 108, Hetauda 154</td></tr>
<tr><td>Dumre</td><td><strong>Pokhara 58</strong>, Narayangadh 88, Besisahar 91, …</td></tr>
<tr><td>Pokhara</td><td><strong>Tansen 0</strong>, Baglung 45, …</td></tr>
<tr><td>Tansen</td><td>goal: <strong>320 km</strong></td></tr>
</tbody></table></div>
</div>
<div>
<h3>Properties</h3>
<div class="table-wrap k3-fit"><table class="k3-roomy"><tbody>
<tr><td><strong>Complete</strong></td><td>in a finite space, if known states are skipped</td></tr>
<tr><td><strong>Optimal</strong></td><td class="c2-bad">no</td></tr>
<tr><td><strong>Time, space</strong></td><td>O(b<sup>m</sup>) in the worst case, often very good in practice</td></tr>
</tbody></table></div>
<div class="c2-callout warn"><strong>One small difference decided.</strong> At Mugling, Dumre looks 2 km better than Narayangadh. But the road over Pokhara is long and winding. The way over Narayangadh and Butwal has only <strong>299 km</strong>.</div>
</div>
</div>
<div class="c2-callout tip"><strong>Use it</strong> when you need an answer quickly and a way that is a bit longer does no harm.</div>
"""

ASTAR = """
<p class="c2-lead"><strong>A*</strong> estimates the cost of the <em>whole</em> way through a node: <strong>f(n) = g(n) + h(n)</strong>. It is complete, and with an admissible heuristic (never too large) it is optimal.</p>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th>Visit (Kathmandu to Tansen)</th><th>The best of the frontier, with f = g + h</th></tr></thead><tbody>
<tr><td>Mugling</td><td><strong>Dumre 135 + 86 = 221</strong>, Narayangadh 146 + 88 = 234, Gorkha 142 + 108 = 250, Hetauda 133 + 154 = 287</td></tr>
<tr><td>Dumre</td><td><strong>Narayangadh 234</strong>, Gorkha 250, Pokhara 200 + 58 = 258, Besisahar 268, Hetauda 287</td></tr>
<tr><td>… Narayangadh, Gorkha, Pokhara, Besisahar</td><td><strong>Butwal 260 + 21 = 281</strong>, Hetauda 287, Baglung 317, <em>Tansen 320 + 0</em></td></tr>
<tr><td>Butwal</td><td>Hetauda 287, <strong>Tansen 299 + 0</strong>: a cheaper way to a known place!</td></tr>
<tr><td>Hetauda, Tansen</td><td>goal: <strong>299 km</strong>, and nothing in the frontier is smaller</td></tr>
</tbody></table></div>
<div class="c2-split">
<div><h3>Why the answer is optimal</h3>
<ol class="k3-steps"><li>Suppose a goal with cost C leaves the frontier, and a cheaper way with cost C* &lt; C exists.</li><li>Some node n of this cheaper way still waits in the frontier.</li><li>h is admissible, so f(n) = g(n) + h(n) ≤ C*.</li><li>Then f(n) &lt; C, and n would have left <em>before</em> this goal. A contradiction.</li></ol></div>
<div><div class="c2-callout warn"><strong>Stop at the right moment.</strong> Tansen was in the frontier with 320 for a long time. A* ends when the goal <strong>leaves</strong> the frontier, not when it enters.</div>
<div class="c2-callout"><strong>The price:</strong> A* keeps all nodes in memory. With a weak heuristic it still grows exponentially. <strong>IDA*</strong> combines A* with iterative deepening: the limit is f and not the depth.</div></div>
</div>
"""

HILL_FROM_H = """
<div class="table-wrap k3-fit" style="margin-top:14px"><table class="k3-roomy">
<thead><tr><th>Same h₂, three ways to use it</th><th>What it keeps</th><th>Can it go back?</th><th>Start B</th></tr></thead>
<tbody>
<tr><td><strong>Hill climbing</strong>: go to the best neighbour, stop if none is better</td><td>one board</td><td class="c2-bad">no</td><td class="c2-bad">stuck at h₂ = 3</td></tr>
<tr><td><strong>Greedy best-first</strong>: f = h</td><td>a frontier</td><td class="c2-good">yes</td><td class="c2-good">finds a way</td></tr>
<tr><td><strong>A*</strong>: f = g + h</td><td>a frontier</td><td class="c2-good">yes</td><td class="c2-good">finds the best way, 13 moves</td></tr>
</tbody></table></div>
"""

LOCAL = """
<p class="c2-lead">Until now the <strong>way</strong> was the answer. For many problems the way does not matter: nobody asks how the exam timetable was made, only whether it is good.</p>
<div class="k3-scroll"><svg class="k3-fig" viewBox="0 0 980 262" role="img" aria-label="A landscape with a local maximum, a plateau, a global maximum and the current state">
  <rect width="980" height="262" rx="16" fill="#eaf3f8"/>
  <path d="M0 262V214C60 206 90 112 150 112S236 206 290 202S366 150 420 150H530C590 150 610 34 680 34S790 204 850 196S940 160 980 172V262Z" fill="#7fa58a"/><path d="M0 214C60 206 90 112 150 112S236 206 290 202S366 150 420 150H530C590 150 610 34 680 34S790 204 850 196S940 160 980 172" fill="none" stroke="#2d4a38" stroke-width="4"/>
  <g stroke="#21374e" stroke-width="2"><path d="M150 106V70"/><path d="M475 144V108"/><path d="M706 36L760 30"/></g>
  <text class="h" x="150" y="60">local maximum</text><text class="h" x="475" y="98">plateau</text><text class="h l" x="768" y="36">global maximum</text>
  <circle cx="262" cy="196" r="13" fill="#e4572e" stroke="#fff" stroke-width="3"/><text x="262" y="236" fill="#fff" style="fill:#fff">current state</text>
  <text class="s l" x="16" y="26">value</text><text class="s" x="916" y="252" style="fill:#fff">all states →</text>
</svg></div>
<div class="c2-split">
<div><h3>How local search works</h3><ul><li>Keep <strong>one complete state</strong>, for example a full timetable.</li><li>Change a little thing and look at the value again.</li><li>Remember neither the way nor the states that you have seen.</li></ul></div>
<div><h3>What you win and lose</h3><ul><li class="c2-good">almost no memory,</li><li class="c2-good">good results in spaces that are far too large for A*,</li><li class="c2-bad">no proof that the result is the best one.</li></ul></div>
</div>
<div class="c2-callout"><strong>Optimization problem:</strong> find the state with the best value of an <strong>objective function</strong>. “Find the highest peak” and “find the lowest cost” are the same task: just change the sign.</div>
"""

TRAPS = """
<p class="c2-lead"><strong>Hill climbing</strong> takes the best neighbour as long as it is better than the current state. It is like climbing in thick fog without a memory. Three landscapes stop it.</p>
<div class="k3-traps">
  <figure><svg viewBox="0 0 300 150" aria-hidden="true"><path d="M0 150V120C30 118 46 66 84 66S136 122 160 120S196 24 232 24S282 110 300 112V150Z" fill="#7fa58a"/><path d="M0 120C30 118 46 66 84 66S136 122 160 120S196 24 232 24S282 110 300 112" fill="none" stroke="#2d4a38" stroke-width="4"/><circle cx="84" cy="55" r="11" fill="#e4572e" stroke="#fff" stroke-width="3"/></svg><figcaption><b>Local maximum</b>Every neighbour is lower, but a higher peak exists somewhere else.<em>Help: start again from random states.</em></figcaption></figure>
  <figure><svg viewBox="0 0 300 150" aria-hidden="true"><path d="M0 150V132C30 126 40 84 66 84H190C220 84 226 24 252 24S290 70 300 78V150Z" fill="#7fa58a"/><path d="M0 132C30 126 40 84 66 84H190C220 84 226 24 252 24S290 70 300 78" fill="none" stroke="#2d4a38" stroke-width="4"/><circle cx="120" cy="73" r="11" fill="#e4572e" stroke="#fff" stroke-width="3"/><path d="M96 48h-22m0 0l8-6m-8 6l8 6M144 48h22m0 0l-8-6m8 6l-8 6" stroke="#21374e" stroke-width="3" fill="none"/></svg><figcaption><b>Plateau</b>All neighbours have the same value. Which direction is right? A <strong>shoulder</strong> is a plateau with an exit upwards.<em>Help: allow some steps to the side.</em></figcaption></figure>
  <figure><svg viewBox="0 0 300 150" aria-hidden="true"><rect width="300" height="150" fill="#dcebdf"/>
    <g font-family="system-ui,sans-serif" font-weight="800" font-size="19" text-anchor="middle"><g fill="#8fb69b"><rect x="62" y="4" width="46" height="34"/><rect x="110" y="4" width="46" height="34"/><rect x="62" y="40" width="46" height="34"/><rect x="158" y="40" width="46" height="34"/><rect x="62" y="112" width="46" height="34"/><rect x="110" y="76" width="46" height="34"/><rect x="206" y="76" width="46" height="34"/><rect x="158" y="112" width="46" height="34"/><rect x="206" y="112" width="46" height="34"/><rect x="206" y="40" width="46" height="34"/><rect x="62" y="76" width="46" height="34" fill="#4f8d66"/><rect x="110" y="112" width="46" height="34"/></g><rect x="110" y="40" width="46" height="34" fill="#e4572e"/><rect x="158" y="4" width="46" height="34" fill="#4f8d66"/><rect x="206" y="4" width="46" height="34" fill="#8fb69b"/><rect x="158" y="76" width="46" height="34" fill="#8fb69b"/>
    <g fill="#16351f"><text x="85" y="28">2</text><text x="133" y="28">5</text><text x="181" y="28" fill="#fff">8</text><text x="229" y="28">6</text><text x="85" y="64">4</text><text x="133" y="64" fill="#fff">7</text><text x="181" y="64">5</text><text x="229" y="64">3</text><text x="85" y="100" fill="#fff">6</text><text x="133" y="100">4</text><text x="181" y="100">2</text><text x="229" y="100">1</text><text x="85" y="136">3</text><text x="133" y="136">2</text><text x="181" y="136">1</text><text x="229" y="136">0</text></g></g></svg><figcaption><b>Ridge</b>A narrow crest runs diagonally: 6, 7, 8. North, east, south and west of the 7 everything is lower, so the climber stops.<em>Help: more kinds of moves, here diagonal ones.</em></figcaption></figure>
</div>
<div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Variant</th><th>Idea</th></tr></thead><tbody>
<tr><td><strong>Steepest ascent</strong></td><td>look at all neighbours and take the best one</td></tr>
<tr><td><strong>Stochastic hill climbing</strong></td><td>take any better neighbour by chance, steeper ones more often</td></tr>
<tr><td><strong>First choice</strong></td><td>create random neighbours until one is better. Good if there are thousands of them</td></tr>
<tr><td><strong>Random restart</strong></td><td>“If you do not succeed, try again.” Success rate p needs about 1 ÷ p attempts</td></tr>
</tbody></table></div>
"""

ANNEAL = """
<p class="c2-lead">A blacksmith heats metal and cools it slowly, so that its atoms find a good order. <strong>Simulated annealing</strong> does the same with a search: at the beginning it accepts bad steps often, later almost never.</p>
<div class="c2-split">
<pre class="k3-code">T = start_temperature
while T > 0.5:
    next  = a random neighbour of here
    delta = value(next) - value(here)
    if delta > 0:
        here = next   <b># better: always</b>
    elif random() < <b>exp(delta / T)</b>:
        here = next   <b># worse: sometimes</b>
    T = T * 0.99      <b># cool down</b></pre>
<div><div class="k3-math">P(accept a worse step) = e<sup>ΔE ÷ T</sup></div>
<p>ΔE is negative for a bad step. Two things make the chance smaller: a <strong>worse step</strong> and a <strong>lower temperature</strong>.</p></div>
</div>
<div class="table-wrap"><table class="k3-roomy"><thead><tr><th>The step goes down by</th><th>T = 40 (hot)</th><th>T = 10</th><th>T = 2</th><th>T = 0.5 (cold)</th></tr></thead><tbody>
<tr><td><strong>2</strong></td><td>95%</td><td>82%</td><td>37%</td><td>2%</td></tr>
<tr><td><strong>10</strong></td><td>78%</td><td>37%</td><td>0.7%</td><td>about 0</td></tr>
<tr><td><strong>30</strong></td><td>47%</td><td>5%</td><td>about 0</td><td>about 0</td></tr>
</tbody></table></div>
<div class="c2-split">
<div class="c2-callout tip"><strong>Hot:</strong> nearly a random walk. It explores. <strong>Cold:</strong> nearly hill climbing. It improves.</div>
<div class="c2-callout warn"><strong>The guarantee is only theory.</strong> If T falls slowly enough, the best state is found with a probability that goes to 1. “Slowly enough” can take longer than trying everything.</div>
</div>
"""

GENETIC = """
<p class="c2-lead">A <strong>genetic algorithm</strong> does not improve one state but a whole <strong>population</strong>. Good states have children, and the children mix the properties of two parents.</p>
<div class="c2-flowrow">
  <div><small>START</small><strong>Population</strong><p>Some random states, each written as a string.</p></div><span>→</span>
  <div><small>1</small><strong>Fitness</strong><p>A number says how good each one is.</p></div><span>→</span>
  <div><small>2</small><strong>Selection</strong><p>Fitter ones become parents more often.</p></div><span>→</span>
  <div><small>3</small><strong>Crossover</strong><p>Cut two strings and swap the tails.</p></div><span>→</span>
  <div><small>4</small><strong>Mutation</strong><p>Change a digit now and then.</p></div><span>↺</span>
</div>
<div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Biology</th><th>Algorithm</th><th>8 queens</th></tr></thead><tbody>
<tr><td>individual, chromosome</td><td>a state, written as a string</td><td><code>5 6 7 4 5 6 7 6</code>: the row of each queen</td></tr>
<tr><td>fitness</td><td>objective function</td><td>pairs of queens that do not attack each other, at most 8 · 7 ÷ 2 = 28</td></tr>
<tr><td>selection</td><td>probability = fitness ÷ sum of all</td><td>a board with 24 is chosen twice as often as one with 12</td></tr>
<tr><td>crossover</td><td>cut two strings at one place</td><td><code>327|52411</code> and <code>247|48552</code> give <code>32748552</code> and <code>24752411</code></td></tr>
<tr><td>mutation</td><td>a small random change</td><td>one queen moves to a random row</td></tr>
</tbody></table></div>
<div class="c2-split">
<div class="c2-callout tip"><strong>Crossover helps only if pieces are useful on their own.</strong> Four queens on the left that do not attack each other are such a piece. So the way you write the state decides a lot.</div>
<div class="c2-callout warn"><strong>Without mutation</strong> the population becomes more and more alike. If no board has a 3 at the first place, crossover can never create it.</div>
</div>
"""

GAMES = """
<p class="c2-lead">Until now the world waited for us. In a game somebody answers every move, and this somebody wants the <strong>opposite</strong>. A plan with a fixed sequence of moves is useless. We need an answer to <strong>every</strong> reply.</p>
<div class="c2-split">
<div><h3>A game as a search problem</h3><ul>
<li><strong>S₀:</strong> the position at the beginning</li>
<li><strong>To-Move(s):</strong> whose turn is it?</li>
<li><strong>Actions(s):</strong> the legal moves</li>
<li><strong>Result(s, a):</strong> the position after a move</li>
<li><strong>Is-Terminal(s):</strong> is the game over?</li>
<li><strong>Utility(s):</strong> the value of the end, for example +1, 0 or −1</li></ul></div>
<div><h3>The games of this chapter are</h3><ul>
<li><strong>for two players</strong> who take turns: <span style="color:#1f63ad;font-weight:800">MAX</span> wants a large value, <span style="color:#b34a14;font-weight:800">MIN</span> a small one,</li>
<li><strong>zero-sum:</strong> what one wins, the other loses,</li>
<li><strong>deterministic:</strong> no dice,</li>
<li><strong>of perfect information:</strong> both see everything.</li></ul></div>
</div>
<div class="table-wrap"><table class="k3-roomy"><thead><tr><th></th><th>No chance (no dice, no shuffle)</th><th>With chance (dice or shuffled cards)</th></tr></thead><tbody>
<tr><td><strong>Everything is visible</strong><br><small>perfect information</small></td><td><strong>chess, Go, tic-tac-toe, Bagh-Chal, checkers</strong> ← this chapter</td><td>ludo, backgammon, Monopoly</td></tr>
<tr><td><strong>Something is hidden</strong><br><small>imperfect information</small></td><td><strong>Battleship</strong>: where are the ships?<br><strong>Stratego</strong>: which piece is which?<br><strong>Lukamari</strong> (hide-and-seek): where are the hiders?</td><td><strong>Call Break, Marriage, poker</strong>: the cards in the other hands are hidden, <em>and</em> the deal is random</td></tr>
</tbody></table></div>
<div class="c2-split">
<div class="c2-callout"><strong>Why Battleship is “hidden”.</strong> Each player places ships secretly on a grid. You call a square and hear only “hit” or “miss”. Nothing is random, but you must decide <strong>without seeing the full state</strong>. Like two armies behind hills: each knows its own troops, not where the enemy is.</div>
<div class="c2-callout tip"><strong>Chess under a cloth.</strong> Your opponent covers some pieces with a cloth: you see <em>where</em> they stand, not <em>what</em> they are (that is Stratego). Now you must also reason about what you cannot see. That is <strong>imperfect information</strong>.</div>
</div>
<div class="c2-callout"><strong>Minimax value:</strong> the result of a position if <strong>both</strong> sides play as well as possible from here to the end.</div>
"""

MINIMAX = """
<p class="c2-lead">Calculate from the <strong>bottom to the top</strong>. At a MAX node take the largest value of the children, at a MIN node the smallest one.</p>
<div class="c2-split">
<pre class="k3-code">def minimax(state):
    if is_terminal(state):
        return utility(state)
    values = [minimax(result(state, a))
              for a in actions(state)]
    if to_move(state) == MAX:
        return <b>max(values)</b>
    return <b>min(values)</b></pre>
<div class="table-wrap k3-fit"><table class="k3-roomy"><tbody>
<tr><td><strong>Complete</strong></td><td class="c2-good">yes, if the tree is finite</td></tr>
<tr><td><strong>Optimal</strong></td><td>yes, against an opponent who plays perfectly</td></tr>
<tr><td><strong>Time</strong></td><td class="c2-bad">O(b<sup>m</sup>)</td></tr>
<tr><td><strong>Space</strong></td><td class="c2-good">O(b · m), it is a depth-first search</td></tr>
</tbody></table></div>
</div>
<div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Game</th><th>Moves in a position, b</th><th>Length, m</th><th>Can minimax reach the end?</th></tr></thead><tbody>
<tr><td>Tic-tac-toe</td><td>9, then fewer</td><td>at most 9</td><td class="c2-good">yes: 549 946 positions</td></tr>
<tr><td>Chess</td><td>about 35</td><td>about 80 half-moves</td><td class="c2-bad">no: about 10<sup>123</sup> nodes</td></tr>
<tr><td>Go</td><td>about 250</td><td>about 150</td><td class="c2-bad">no: about 10<sup>360</sup> nodes</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>What if the opponent makes mistakes?</strong> Then MAX gets at least the minimax value, often more. Perhaps another move would set a better trap, but only with a risk.</div>
"""

ALPHABETA = """
<p class="c2-lead"><strong>Alpha–beta pruning</strong> gives the same answer as minimax and skips branches that can not change it. If a move is already worse than one you have, you do not need to know <em>how much</em> worse.</p>
<div class="c2-split k3-wide-r">
<div><div class="c2-callout"><strong>α</strong> is the best value that <strong style="color:#1f63ad">MAX</strong> can already be sure of on this path. It starts at −∞ and grows.</div>
<div class="c2-callout warn"><strong>β</strong> is the best value that <strong style="color:#b34a14">MIN</strong> can already be sure of on this path. It starts at +∞ and falls.</div>
<div class="k3-math">Cut as soon as α ≥ β</div></div>
<pre class="k3-code">def value(s, α, β):
    if is_terminal(s): return utility(s)
    if to_move(s) == MAX:
        v = -∞
        for a in actions(s):
            v = max(v, value(result(s, a), α, β))
            α = max(α, v)
            <b>if α >= β: break</b>
        return v
    v = +∞
    for a in actions(s):
        v = min(v, value(result(s, a), α, β))
        β = min(β, v)
        <b>if α >= β: break</b>
    return v</pre>
</div>
<div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Order of the moves</th><th>Nodes</th><th>What it means</th></tr></thead><tbody>
<tr><td>Worst moves first</td><td>O(b<sup>m</sup>)</td><td>no cut at all, as slow as minimax</td></tr>
<tr><td>Random order</td><td>about O(b<sup>3m/4</sup>)</td><td>a good help</td></tr>
<tr><td><strong>Best moves first</strong></td><td><strong>O(b<sup>m/2</sup>)</strong></td><td>in the same time, the search looks <strong>twice as deep</strong></td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>So programs try promising moves first:</strong> captures, then threats, then moves that were good in similar positions.</div>
"""

LIMIT = """
<p class="c2-lead">Even with pruning, nobody reaches the end of a chess game. So the program stops at a <strong>depth limit</strong> and <strong>estimates</strong> the position there. It is the idea of the heuristic again, now for games.</p>
<div class="c2-flowrow">
  <div><small>INSTEAD OF</small><strong>Is the game over?</strong><p>is_terminal(state)</p></div><span>→</span>
  <div><small>WE ASK</small><strong>Is it deep enough?</strong><p>depth == 0, or the game is over</p></div><span>→</span>
  <div><small>INSTEAD OF</small><strong>Who has won?</strong><p>utility(state)</p></div><span>→</span>
  <div><small>WE ASK</small><strong>Who stands better?</strong><p>evaluate(state)</p></div>
</div>
<h3>An evaluation function: a weighted sum of features</h3>
<div class="k3-math">eval(s) = w₁ · f₁(s) + w₂ · f₂(s) + …</div>
<div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Bagh-Chal, seen by the tigers</th><th>Feature</th><th>Weight in our program</th></tr></thead><tbody>
<tr><td>Eaten goats</td><td>0 to 5</td><td>+100</td></tr><tr><td>Goats in danger</td><td>a tiger could eat them now</td><td>+12</td></tr><tr><td>Trapped tigers</td><td>0 to 4</td><td>−40</td></tr></tbody></table></div>
<div class="c2-split">
<div class="c2-callout warn"><strong>The horizon effect.</strong> A program with depth 3 does not see the disaster in move 4. It may even play delaying moves that push the disaster behind its horizon, and believe that the problem is gone.</div>
<div class="c2-callout"><strong>Modern programs.</strong> Stockfish searches with alpha–beta and uses a small neural network as evaluation. AlphaGo used neural networks together with another search: Monte Carlo tree search.</div>
</div>
"""

CHOOSE = """
<p class="c2-lead">Do not start with the algorithm. Start with the problem, and answer these questions from top to bottom.</p>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th>Question about the problem</th><th>If yes, use</th><th>Remember</th></tr></thead>
<tbody>
<tr><td>Does somebody work <strong>against</strong> you?</td><td><strong>Minimax with alpha–beta</strong></td><td>depth limit and evaluation for large games</td></tr>
<tr><td>Does only the <strong>result</strong> count, and is the space huge?</td><td><strong>Local search</strong>: hill climbing with restarts, then annealing or a genetic algorithm</td><td>no proof that the result is the best</td></tr>
<tr><td>Do you need the <strong>cheapest way</strong>, and is there an estimate that is never too large?</td><td><strong>A*</strong></td><td>check that h is admissible; watch the memory</td></tr>
<tr><td>The cheapest way, but <strong>no estimate</strong>?</td><td><strong>Lowest cost first</strong></td><td>the same as A* with h = 0</td></tr>
<tr><td>A <strong>quick</strong> way is enough, and there is an estimate?</td><td><strong>Greedy best-first</strong></td><td>the way can be much too long</td></tr>
<tr><td>All steps cost the <strong>same</strong>, and the goal is near?</td><td><strong>BFS</strong></td><td>memory grows with b<sup>d</sup></td></tr>
<tr><td>All steps cost the same, depth <strong>unknown</strong>, little memory?</td><td><strong>Iterative deepening</strong></td><td>about 11% more work than BFS for b = 10</td></tr>
<tr><td>Many solutions, all <strong>deep</strong>, and any of them is fine?</td><td><strong>DFS</strong></td><td>avoid endless branches and circles</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Try the simple method first.</strong> If BFS solves your problem in a second, the discussion is over.</div>
"""

SYSTEMS = """
<p class="c2-lead">Search is one of the oldest ideas of AI, and it runs in many programs that nobody calls AI any more.</p>
<div class="c2-cards k3-three">
  <div class="c2-card"><span class="c2-kicker">Lowest cost, A*</span><h4>Route planners</h4><p>Engines such as OSRM prepare shortcuts in the road network in advance. Then a search over a continent takes milliseconds.</p></div>
  <div class="c2-card"><span class="c2-kicker">A*</span><h4>Computer games</h4><p>Characters find their way around walls with A* or one of its relatives, many times in a second.</p></div>
  <div class="c2-card"><span class="c2-kicker">BFS</span><h4>Social networks</h4><p>“Friends of friends” are all people at depth 2 of a breadth-first search.</p></div>
  <div class="c2-card"><span class="c2-kicker">Local search</span><h4>University timetables</h4><p>UniTime, an open-source system, plans courses and exams with constraint solving and local search.</p></div>
  <div class="c2-card"><span class="c2-kicker">Annealing</span><h4>Chip design</h4><p>One of the first uses of simulated annealing, in 1983, was to place the parts of a computer so that the wires stay short.</p></div>
  <div class="c2-card"><span class="c2-kicker">Genetic algorithm</span><h4>An antenna in space</h4><p>NASA flew an antenna in 2006 whose strange, bent shape was found by an evolutionary algorithm.</p></div>
</div>
<div class="c2-callout warn"><strong>Where a person stays responsible.</strong> The search finds the best answer to the problem that <em>you</em> wrote down. If the cost function forgets a hospital, a school zone or a poor neighbourhood, the optimal plan forgets it too.</div>
"""

LABS = """
<p class="c2-lead">Four labs, the prescribed practical 1 of the syllabus and its continuation. Every part has the same steps: <strong>observe, predict, experiment, explain.</strong></p>
<div class="table-wrap"><table class="k3-roomy">
<thead><tr><th>Lab</th><th>After</th><th>You write</th><th>What to expect</th><th>Time, marks</th></tr></thead>
<tbody>
<tr><td><strong>1</strong> Search the campus with BFS and DFS</td><td>hour 3</td><td>legal moves, queue, stack (6 lines)</td><td>One word changes, and the robot thinks in another order.</td><td>65 min, 25</td></tr>
<tr><td><strong>2</strong> Find the cheapest way with A*</td><td>hour 5</td><td>prices, an estimate, one search with three rules (8 lines)</td><td>You break A* on purpose with an estimate that is too large.</td><td>75 min, 25</td></tr>
<tr><td><strong>3</strong> Plan the exam week with local search</td><td>hour 7</td><td>a cost, neighbours, hill climbing, annealing, crossover (8 lines)</td><td>Your own timetable against three algorithms.</td><td>75 min, 25</td></tr>
<tr><td><strong>4</strong> Play to win with minimax</td><td>hour 8</td><td>minimax, alpha–beta, an evaluation (8 lines)</td><td>A program that never loses at tic-tac-toe, and a team for Bagh-Chal.</td><td>75 min, 25</td></tr>
</tbody></table></div>
<div class="c2-split">
<div><h3>Before every lab</h3><ul><li>Copy the notebook <strong>and</strong> its tools file, for example <code>ch3_lab3_tools.py</code>, into the same folder.</li><li>Run the first cell and look for the word <strong>Ready</strong>.</li><li>You need only Python and Jupyter or Google Colab, no other library.</li></ul></div>
<div><h3>What gets marks</h3><ul><li>your predictions, also the wrong ones, if you explain them,</li><li>your observations with numbers,</li><li>your reasons. Running a cell earns nothing by itself.</li></ul></div>
</div>
<div class="c2-callout tip"><strong>Folder:</strong> <code>labs/03_Problem_Solving_and_Search</code>. For more practice on paper, use the extension “Search on a small graph”. The take-home task of Chapter 2 also uses these algorithms.</div>
"""

REVIEW = """
<div class="c2-split">
<div>
<h3>Exam-style review questions</h3>
<ol>
  <li>Explain the four phases of a problem-solving agent with an example from daily life.</li>
  <li>What is a production system? Write the rules for jugs of 4 and 3 litres and the goal “2 litres in the big jug”.</li>
  <li>Distinguish well-defined and ill-defined problems. Turn one ill-defined problem into a well-defined one.</li>
  <li>Compare BFS, DFS and iterative deepening: completeness, optimality, time and space.</li>
  <li>Show for b = 3 and d = 4 how many nodes BFS and iterative deepening visit.</li>
  <li>Define an admissible heuristic. Prove that A* with such a heuristic is optimal.</li>
  <li>Why is the taxi distance better than the number of misplaced tiles? Calculate both for a board of your choice.</li>
  <li>Explain local maximum, plateau and ridge with drawings, and name a remedy for each.</li>
  <li>How does simulated annealing escape from a local maximum? What is the role of T?</li>
  <li>Describe one generation of a genetic algorithm for the 8-queens problem.</li>
  <li>Apply minimax and alpha–beta to a tree with the leaves 5, 6, 7 | 4, 9, 8 | 3, 2, 1. Which leaves are cut?</li>
</ol>
</div>
<div>
<h3>Further reading</h3>
<ul>
  <li>Russell, S. &amp; Norvig, P. <em>Artificial Intelligence: A Modern Approach</em>: the chapters on solving problems by searching, on search in complex environments, and on adversarial search. The 8 queens and the 3 × 3 game tree of this chapter follow their examples.</li>
  <li>Rich, E., Knight, K. &amp; Nair, S. B. <em>Artificial Intelligence</em>: production systems and the water jugs.</li>
  <li>Pokhara University, CMP 342 syllabus, Chapter 3.</li>
</ul>
<div class="c2-callout tip"><strong>Next chapter:</strong> the robot searched a map that somebody gave it. In Chapter 4 it gets facts and rules, and it must find out the rest by itself.</div>
</div>
</div>
"""

# ---------------------------------------------------------------------------
# Checkpoints
# ---------------------------------------------------------------------------

CHECK_PROBLEM = [
    mcq("Which part of a production system decides what happens if three rules match?", ["The working memory", "The rule base", "The control strategy", "The goal test"], 2,
        "The three rules form the conflict set. The control strategy takes one of them."),
    mcq("Which of these problems is well-defined?", ["Make the college website more beautiful", "Visit 12 shops by the shortest round trip", "Write a fair exam", "Reduce the stress of students"], 1,
        "Start, actions and cost are clear, and two solutions can be compared with a number. The others need a decision of people first.", "classify"),
    mcq("A lift moves between 6 floors, and its door is open or closed. How many states are there?", ["6", "8", "12", "64"], 2,
        "Each of the 6 floors can be combined with 2 positions of the door: 6 × 2 = 12.", "predict"),
    mcq("Which information does NOT belong to the state of the 8-puzzle?", ["The position of the gap", "The position of tile 5", "The colour of the tiles", "The position of tile 1"], 2,
        "The colour never changes the solution. Leaving it out is a valid abstraction."),
    mcq("An agent has a complete plan. Then a road is closed. What does a closed-loop agent do?", ["It notices this and plans again", "It drives on, because the plan was optimal", "It stops for ever", "It deletes its goal"], 0,
        "Closed loop means that the percepts are still used while the plan is carried out."),
]

CHECK_BLIND = [
    mcq("The frontier of BFS is [C, D, E], with C as the oldest. C has the children F and G. What is the frontier after the visit of C?", ["[F, G, D, E]", "[D, E, F, G]", "[G, F, D, E]", "[D, F, E, G]"], 1,
        "C leaves at the front, and the children go to the end of the queue.", "predict"),
    mcq("And if the same algorithm used a stack, with E as the newest. Which node would be visited next?", ["C", "D", "F", "E"], 3,
        "A stack gives back the newest node. C would have to wait.", "predict"),
    mcq("When does BFS find the cheapest way?", ["Always", "Never", "If all steps cost the same", "If the goal is deep"], 2,
        "BFS finds the fewest steps. This is the cheapest way only if every step has the same price."),
    mcq("The state space is very large, the depth of the goal is unknown, and the memory is small. Which uninformed search fits?", ["BFS", "Iterative deepening", "DFS without a limit", "Lowest cost first"], 1,
        "It needs as little memory as DFS and is complete like BFS.", "classify"),
    mcq("b = 2 and the goal is at depth 3. How often does iterative deepening visit the root?", ["Once", "Twice", "Three times", "Four times"], 3,
        "Once in each round, with the limits 0, 1, 2 and 3."),
    mcq("What happens to DFS if one branch of the tree is endless and contains no goal?", ["It may never come back from this branch", "It finds the goal, but slowly", "It changes to BFS", "Its memory stays empty"], 0,
        "DFS finishes a branch before it tries the next one. An endless branch is never finished."),
]

CHECK_INFORMED = [
    mcq("A* is at a node with g = 12 and h = 7. What is f, and what does it mean?", ["5, the rest of the way", "7, the distance to the goal", "19, the estimated cost of the whole way through this node", "84, the priority"], 2,
        "f = g + h: what is paid already, plus the guess for the rest."),
    mcq("The true costs to the goal are A 8, B 5, C 3. Which heuristic is admissible?", ["A 7, B 5, C 2", "A 9, B 4, C 3", "A 8, B 6, C 0", "A 8, B 5, C 4"], 0,
        "Every value must be at most the true cost. The other three are too large at one node.", "predict"),
    mcq("What does A* become if h = 0 for every node?", ["Greedy best-first search", "Lowest cost first", "Depth-first search", "Hill climbing"], 1,
        "f = g + 0. The answer is still optimal, but the search has no direction."),
    mcq("The goal has just entered the frontier with f = 40. Another node in it has f = 36. What does A* do?", ["It stops, the goal is found", "It deletes the node with 36", "It starts again", "It visits the node with 36 first"], 3,
        "Through this node there may be a way that costs less than 40. A* ends when the goal leaves the frontier.", "predict"),
    mcq("h₁ and h₂ are admissible, and h₂ ≥ h₁ everywhere. Which one is better for A*?", ["h₁, because it is smaller and safer", "h₂, because it is closer to the true cost", "Both visit the same nodes", "Neither, only h = 0 is optimal"], 1,
        "Both give an optimal answer. The larger one lets A* ignore more nodes."),
    mcq("Why can greedy search return a way that is too long?", ["It uses a stack", "It visits too many nodes", "It never looks at the cost that was paid so far", "It needs an admissible heuristic"], 2,
        "f = h. A node that seems near the goal wins, even if the way to it was very expensive."),
]

CHECK_LOCAL = [
    mcq("Hill climbing stands on a state. All neighbours have exactly the same value. What is this?", ["A ridge", "A global maximum", "A plateau", "A local minimum"], 2,
        "A flat region gives no direction. Some steps to the side may find the exit."),
    mcq("Annealing looks at a step with ΔE = −5. When is the chance to take it the largest?", ["At T = 50", "At T = 5", "At T = 1", "It is always 0"], 0,
        "e to the power of −5 ÷ 50 is about 90%. At T = 5 it is 37%, at T = 1 less than 1%.", "predict"),
    mcq("Hill climbing solves 1 of 7 random boards. About how many starts does random restart need on average?", ["2", "3", "7", "49"], 2,
        "With success rate p, the average number of attempts is 1 ÷ p."),
    mcq("The parents are 1111 and 2222, and the cut is after the first digit. Which child is possible before the mutation?", ["1212", "1222", "1122", "2221"], 1,
        "One digit of the first parent, then the tail of the second one. The other child is 2111.", "predict"),
    mcq("For which problem is local search the WRONG choice?", ["Place 20 routers so that the signal is good", "Plan 60 exams without clashes", "Arrange the parts of a chip", "Find the steps that solve a Rubik's cube"], 3,
        "There the way is the answer. Everybody knows what the solved cube looks like.", "classify"),
    mcq("What happens to a genetic algorithm without mutation?", ["The boards become alike, and missing digits never come back", "It becomes A*", "The fitness always reaches the maximum", "The population grows"], 0,
        "Crossover only mixes what is already there."),
]

CHECK_GAMES = [
    mcq("A MIN node has children with the values 7, 4 and 9. What is its value?", ["9", "20", "4", "7"], 2,
        "MIN takes the smallest value."),
    mcq("MAX has three moves. They lead to MIN nodes with the leaves (5, 8), (9, 2) and (6, 7). Which move is best?", ["The first, worth 5", "The second, worth 9", "The third, worth 6", "All are equal"], 2,
        "The MIN nodes have the values 5, 2 and 6. The 9 is tempting, but MIN will answer with the 2.", "predict"),
    mcq("At a node, α = 6 and β = 4. What happens?", ["The other moves of this node are cut", "α and β change places", "The search starts again", "The node gets the value 5"], 0,
        "α ≥ β: one of the players already has something better higher up, so this node will never be reached."),
    mcq("Alpha–beta finds another move value for the root than minimax. What is the reason?", ["It is faster, so it is less exact", "The order of the moves was bad", "The depth was too small", "There is a mistake in the program"], 3,
        "Pruning never changes the value of the root. A bad order makes it slower, not wrong."),
    mcq("With perfect move order, how does alpha–beta change the depth that can be reached in the same time?", ["It stays the same", "About twice as deep", "One level deeper", "Ten times as deep"], 1,
        "The number of nodes falls from b to the power of m to b to the power of m ÷ 2."),
    mcq("A program wins a piece now and loses the game in move 5. Its depth limit is 4. What is this?", ["The horizon effect", "A zero-sum game", "A plateau", "An inadmissible heuristic"], 0,
        "The disaster is behind the horizon, so the evaluation sees only the piece that was won."),
]

FINAL = [
    mcq("Which list contains the parts of a search problem?", ["Rules, facts, proof, goal", "Initial state, actions, transition model, goal test, path cost", "Sensors, actuators, performance, environment", "Population, fitness, crossover, mutation"], 1,
        "The third list is PEAS without its order, the fourth one belongs to genetic algorithms."),
    mcq("Two jugs of 5 and 3 litres. The state is (2, 3), and you pour the small jug into the big one. What is the new state?", ["(5, 3)", "(0, 5)", "(5, 0)", "(2, 0)"], 2,
        "The big jug has room for 3 more litres, and exactly 3 come from the small one.", "predict"),
    mcq("What is the greatest practical problem of BFS?", ["Its memory", "It is not complete", "It needs a heuristic", "It can not handle graphs"], 0,
        "The whole last level must be stored, and this is nearly the whole tree."),
    mcq("A tree has b = 4 and m = 10. Which search needs the least memory?", ["BFS", "Lowest cost first", "A*", "DFS"], 3,
        "DFS stores one path and its neighbours, about 4 · 10 nodes."),
    mcq("A taxi app knows for each pair of places the straight line and the highest speed in the city. Which estimate of the TIME is admissible?", ["Straight line ÷ average speed", "Straight line ÷ highest speed", "Length of the last trip ÷ average speed", "Straight line × highest speed"], 1,
        "Nobody can be faster than the straight line at the highest speed. With the average speed, the estimate can be too large."),
    mcq("A heuristic is sometimes larger than the true cost. What can happen?", ["A* never ends", "A* always fails", "A* may return a way that is not the cheapest", "Nothing, A* corrects it"], 2,
        "The guarantee is gone. The result can still be optimal by luck."),
    mcq("Simulated annealing with T near 0 from the beginning behaves almost like…", ["a random walk", "BFS", "minimax", "hill climbing"], 3,
        "Bad steps have nearly no chance, so only improvements are accepted."),
    mcq("Two boards have the fitness 24 and 12. How often is the first one chosen as a parent, compared with the second?", ["Twice as often", "Always", "12 times as often", "Equally often"], 0,
        "The probability is proportional to the fitness: 24 ÷ 12 = 2."),
    mcq("The leaves are 3, 5 | 2, 9 | 0, 7. MAX is at the root, then MIN. Which leaves does alpha–beta skip from left to right?", ["None", "5, 9 and 7", "9 and 7", "Only 7"], 2,
        "The first MIN node gives 3. At the second one, 2 is already worse than 3, so the 9 is cut. At the third one, 0 is worse, so the 7 is cut.", "predict"),
    mcq("You must place 400 exams into 30 time slots. A good plan is enough. Where do you start?", ["A* with h = 0", "Local search", "Minimax", "BFS"], 1,
        "The space has 30 to the power of 400 states, and only the finished plan counts.", "classify"),
]


# ---------------------------------------------------------------------------
# Slides and lecturer notes
# ---------------------------------------------------------------------------


SECTIONS = [("3.1", "Problem solving"), ("3.2.1", "Uninformed search"), ("3.2.2", "Informed search"),
            ("3.3", "Local search"), ("3.4", "Adversarial search")]


def build_chapter3_slides():
    s = []

    def add_break(done, **kw):
        s.append(section_break(SECTIONS, done, **kw))

    def add(title, body, notes, demo=""):
        if title == "§3.4 Depth limit and evaluation • Games that are too large":
            body, demo = body + chess_horizon_block(), "k3-chess"
        body += APPLIED.get(title, "")     # why it helps, where it works, real-world examples
        s.append({"title": title, "body": body, "notes": render_notes(notes), "demo": demo})

    def add_algorithm(key, then=None):
        title, body, notes, *demo = ALGORITHM_SLIDES[key]()
        c_title, c_body, c_notes, solution = CLASSWORK[key]()
        c_notes["transition"] = then or notes["transition"]   # the classwork leads on to where the algorithm slide led
        notes["transition"] = "Now it is your turn, with pen and paper."
        add(title, body, notes, demo[0] if demo else "")
        rendered = render_notes(c_notes).replace('<div class="notes-content">', '<div class="notes-content">' + solution_html(solution), 1)
        s.append({"title": c_title, "body": c_body + walkthrough(key, solution), "notes": rendered, "demo": f"k3-cw-{key}"})

    add("Problem Solving and Search Algorithms", COVER, note(
        "Welcome to Chapter 3. In Chapter 2 we built agents that see, decide and act. The goal-based robot knew where it wanted to go, and it called a function that gave it the way. We never asked how this function works. Today we open it.\n\nThe idea is simple. Before the agent moves, it tries out many actions in its head. Most of them lead nowhere, and that costs nothing. Only the best sequence is carried out. The difficult part is the order in which we try things, because the number of possibilities grows very fast.\n\nWe will use the same idea for maps, for puzzles, for timetables and for games.",
        "When you ask your phone for a way to Pokhara, it does not try the roads with a real car. It searches a map in its memory.",
        "A chess player touches a piece only after thinking. The thinking is the search, the touching is the action.",
        "When did you last plan several steps ahead, before you did the first one?",
        "Good examples are travelling with two buses, cooking for guests, or choosing the order of exams to prepare for.",
        "Search means looking for a file or a website. In this chapter, search means looking for a sequence of actions or for a good state.",
        "Let's begin with a truck, a river and a health post that waits for medicine.",
    ))

    add("Opening mission • Medicine for the health post", sim("k3-relief",
        "A health post needs medicine. Each square costs fuel: road 1, rice field 3, forest 5, steep hill 8. <strong>Find the route that needs the least fuel.</strong>"), note(
        "The truck stands at the depot, and the health post is on the other side of the river. Each square has a price. A road is cheap, a rice field is expensive, a steep hill is very expensive. Please find the route with the smallest sum.\n\nMost people follow the road first. This costs 29. It is possible to do better. Who finds a route with less?\n\nNow the computer searches. Watch the numbers. It asks: where can I be with one unit of fuel, with two, with three? So when it arrives, it knows that nothing cheaper exists. The best route costs 23. It leaves the road for a moment and crosses one rice field. Now we press Go, and the truck drives this route.\n\nOn Tuesday a flood takes the northern bridge. The old plan is worthless, and we have to search again. Now the best route costs 26.",
        "After the earthquakes and floods in Nepal, relief teams had to plan routes again and again, because roads were closed from one hour to the next.",
        "It is like shopping with little money. You do not take the first offer. You compare the sum.",
        "Why is the computer sure that 23 is the best result, although you are only fairly sure?",
        "It looked at all squares that can be reached with 23 units or less. We looked at a few routes that came to our mind.",
        "The shortest route is the cheapest one. Here the number of squares and the fuel are two different things.",
        "The computer needed three things from us: the squares, the moves and the prices. Describing a problem in this way is the first topic. Here is the plan.",
        moves=["Let a volunteer draw a route on Monday. Write the fuel on the board, then ask for a better one. Two or three attempts are enough.", "Press “Let the computer search” and read the first numbers aloud: “Where can I be with 3 units?”", "Compare: 29 for the road only, 23 for the best route. Press “Go: drive the best route”: the truck drives the green route square by square, and the fuel counts up to 23. Show the rice field that makes the difference.", "Press “Tuesday: after the flood”. Ask for a guess before the search. The answer is 26, over the southern bridge and one steep hill."],
    ), demo="k3-relief")

    add("Chapter route • Eight lecture hours", ROUTE, note(
        "This chapter has eight hours, and it is one of the largest of the course. In the first hour we learn to describe a problem. In the next four hours we look for a way, first without any knowledge about the goal and then with a good guess. After this we look at problems in which only the result counts. And at the end somebody plays against us.\n\nPlease remember the two colours. Yellow is the frontier: places that we know but have not visited. Teal means visited. You will see these colours in nearly every simulation and in the labs.",
        "Look at the last column of the table. A map service, a timetable program and a chess program are three different products, but each of them is a search.",
        "You learn one recipe and then change one ingredient at a time.",
        "Which of the five rows sounds most useful for your own project?",
        "All answers are fine. Write some of them on the board and come back to them in the last hour.",
        "I have to learn ten different algorithms by heart. Most of them are the same loop with another order, so there is much less to remember.",
        "Let's start with the agent that thinks before it acts.",
        moves=["Plan for the hours: 3.1 in hour 1, up to checkpoint 3.2 in hour 3, up to checkpoint 3.3 in hour 5, local search in hour 6 and the first half of hour 7, and games in the rest."],
    ))

    add("§3.1.1 Problem-solving agents", AGENT, note(
        "Look at the picture. On the left is the world. On the right is the head of the agent. The agent sees the state of the world and then starts to imagine. What happens if I go left? And after this, if I go straight on? Every circle is a state that exists only in the head. The green line is the plan that reaches the flag. Only this line is carried out.\n\nFor this the agent needs a model. It must know the result of an action without doing it. If the model is wrong, the plan will be wrong too.\n\nThe last card is important. The method works best in a world that is known, fully observable, deterministic and static. You know these words from Chapter 2.",
        "A printer that must print ten pages in the best order, or a robot arm that plans its movement before it starts.",
        "Think of packing a bag in your head. You notice that the laptop does not fit, and nothing had to be taken out again.",
        "Which property of the world must be true, so that the plan is still correct after ten minutes?",
        "The world must be static, so it does not change while we plan and act. And it must be deterministic, so each action has the result that we expect.",
        "Every agent that has a goal searches. Some goal-based agents have a ready-made plan or a rule. They only search if they have to find the sequence by themselves.",
        "What exactly does this agent do, step by step?",
    ))

    add("§3.1.2 The problem-solving process • Four phases", PROCESS, note(
        "The process has four phases. First we formulate the goal. This tells us which states are good enough. Second, we formulate the problem: which states and which actions do we look at? Third, we search. And fourth, we execute the solution.\n\nLook at the program. The agent does not search again in each step. It searches once, keeps the plan and takes out one action after the other.\n\nThe program has a weak point. It does not look whether the world is still the same. This is called open loop: the agent acts with closed eyes. On Tuesday the bridge was gone. A careful agent compares the world with its expectation, and if there is a difference, it plans again.",
        "A navigation app says “new route” when you miss a turn. This is the closed loop.",
        "A recipe. You read it once and then follow it. But if there is no egg in the house, you stop and make another plan.",
        "In which phase did we decide that the truck can not stop in the middle of a square?",
        "In phase 2, when we formulated the problem. It is a simplification that we chose. The world did not give it to us.",
        "The search is the main work. In practice, a bad formulation in phase 2 can not be repaired by any algorithm.",
        "There is a classic way to write down such a problem solver: the production system.",
    ))

    add("§3.1.3 Production systems • Memory, rules, control", PRODUCTION, note(
        "A production system has three parts. The working memory holds the state of the world now. The rule base holds rules: if this condition is true, then you may do this. And the control strategy decides which rule is used, if several of them match.\n\nThe system repeats three words. Match: which rules fit? Choose: take one of them. Fire: change the working memory. Then it starts again.\n\nA good control strategy has two properties. It causes motion, so it does not run in a circle. And it is systematic, so it does not forget a possibility. We will see in a minute what happens without them.\n\nThe types on the right are a favourite question in exams. The most important word is monotonic: nothing that was possible becomes impossible.",
        "Business rule engines in banks and insurance companies still work in this way. The people who know the rules can change them without touching the engine.",
        "A kitchen: the table with the food is the memory, the cookbook is the rule base, and the cook who decides what to do next is the control strategy.",
        "Chess: can a move that is possible now become impossible later, because of another move?",
        "Yes, this happens all the time. So chess is not monotonic, and the order of the moves matters.",
        "The rules are the program, so they run from top to bottom. No. The order comes from the control strategy, not from the list.",
        "Let's put two jugs on the table and try it.",
    ))

    add("§3.1.3 Simulation 1 • Two jugs, six rules", sim("k3-jugs",
        "One jug holds 5 litres, the other 3. There are no marks on them. <strong>Get exactly 4 litres into the big jug.</strong>"), note(
        "We have a jug for five litres, a jug for three litres, and as much water as we like. We want exactly four litres in the big jug. On the left you see the rule base. The rules that match now are active. In the middle is the working memory. On the right you see all 24 states, six amounts times four amounts.\n\nFirst you are the control strategy. Tell me a rule.\n\nNow we let the computer choose. The strategy “First match” always takes the first rule that fits. It fills the big jug, then the small one, then it empties the big one, and then it comes back to where it was. It moves in a circle and never stops. The random strategy finds the goal some time, with many useless steps. Breadth-first search is systematic. It finds the shortest sequence: six rules.",
        "The same form is used when a program must bring a server into a wanted state: which commands, in which order?",
        "A person who loses the key and looks in the same three pockets again and again has the strategy “first match”.",
        "Which of the two properties is missing in “First match”, and which one in “Random”?",
        "“First match” does not lead to the goal, because it runs in a circle. “Random” moves, but it is not systematic: it visits the same states many times.",
        "The rules solve the problem. The rules are the same in all four cases. Only the control strategy is different.",
        "The jugs have an exact start, exact rules and an exact goal. Not every problem is so friendly.",
        moves=["“You choose”: take rules from the class. Many groups need 8 or more.", "“First match”, then “Run”. Wait until the system says that it is in a circle.", "“Random”, then “Run”. Read the number of rules.", "“Breadth-first search”, then “Run”. The way is (5,0), (2,3), (2,0), (0,2), (5,2), (4,3). Follow it on the right."],
    ), demo="k3-jugs")

    add("§3.1.4 Well-defined and ill-defined problems", DEFINED, note(
        "In a well-defined problem, everything is clear: where we start, what we can do, and how we see that we are finished. Two people who check a solution will always agree.\n\nIn an ill-defined problem at least one of these parts is missing. “Make our canteen better.” Better for whom? Cheaper, faster, healthier? There is no test that says yes or no.\n\nBut a program needs such a test. So we must change the problem. Look at the four steps below. We choose one aspect, we measure it, we decide what may change, and then we have a search problem.\n\nBe honest about this step. We lost something on the way. Our new problem does not know anything about the taste of the food.",
        "A customer says: “The app must be user-friendly.” A software engineer turns it into: “A new user can send the first payment in less than two minutes.”",
        "A patient says: “I do not feel well.” The doctor asks questions until there is something that can be treated and checked.",
        "“Write a good final-year project.” Is this well-defined? How could you change it?",
        "It is ill-defined. The marking scheme of the department makes it better defined: chapters, a working program, a date and points for each part.",
        "Ill-defined means difficult, and well-defined means easy. Chess is perfectly well-defined and very difficult.",
        "Now we write down a well-defined problem so exactly that a program can read it.",
    ))

    add("§3.1.5 Problem formulation • Five parts", FORMULATE, note(
        "This is perhaps the most important table of the chapter. A search problem has five parts: the states with the initial state, the actions, the transition model, the goal test and the path cost. If you can fill in this table, you can use every algorithm that comes later, without changing the algorithm.\n\nRead the second column. The state is only the square of the truck. The truck has a colour, a driver and a radio, but this does not change the solution, so we leave it out. This is called abstraction.\n\nLook at the sizes. Two jugs have 24 states. The 8-puzzle has 181,440. The 15-puzzle, which is only one row larger, has about ten thousand billion. So we can not write down all states. We create them when we need them.",
        "In the lab you do exactly this: you give the search a function that returns the neighbours of a place. Everything else stays the same.",
        "A map of a city is an abstraction too. A map that shows every stone would be as large as the city, and useless.",
        "Formulate this problem: a farmer, a goat, a wolf and a bundle of grass must cross a river in a small boat. What is a state?",
        "A state says for each of the four on which side they are: 2 × 2 × 2 × 2 = 16 states. Some of them are forbidden, for example goat and grass alone.",
        "A larger state is more exact and therefore better. Each extra detail multiplies the number of states.",
        "Let's make the three central words visible: state, action and transition.",
        moves=["Cover one column with your hand or a sheet, and let the class fill it in.", "Solve the question about the river together. Draw the 16 states only if somebody asks for them."],
    ))

    add(*transition_slide())

    add(*vacuum_slide())

    add("Checkpoint 3.1 • Describe the problem", quiz("Five questions on problem solving. Discuss with your neighbour before you click.", CHECK_PROBLEM), note(
        "Five questions on the first hour. Please decide alone first, then talk to your neighbour, and then we vote. If you and your neighbour have different answers, do not only compare the letters. Explain your reason.\n\nQuestion 3 asks for a number of states. Multiply the possibilities of each part.",
        "The review of a requirement document works in this way: read alone, discuss, decide.",
        "A climber checks the rope before the mountain, not on it.",
        "Which of the five parts of a problem did you forget most easily?",
        "Many people forget the transition model, because it seems too clear to mention.",
        "A question that I solved by luck is solved. If you can not say why the other three options are wrong, read the slide again.",
        "The problem is described. Now we search.",
        moves=["Show of hands for each question before you click.", "For question 2, ask how the other three problems could become well-defined."],
    ), demo="quiz")

    add_break(0,
        can_now=["describe a problem-solving agent and its four phases", "write a problem as states, actions, transition model, goal test and path cost", "tell a well-defined problem from an ill-defined one"],
        question="In which order do I try things if I know nothing about where the goal is?",
        coming=["one search loop with a frontier", "breadth-first search", "depth-first search", "iterative deepening", "how fast the tree grows"],
        link="The five parts of a problem are exactly what a search algorithm needs: it starts in the initial state, uses the actions and the transition model to make children, and stops at the goal test.",
        check=("Which part of the problem description does a search algorithm use to create the children of a node?", "The actions and the transition model: Actions(s) says what can be done, Result(s, a) says where it leads."))

    add("§3.2 Search algorithms • One loop, many orders", SEARCHING, note(
        "Here is the loop of all searches. We have a frontier, and at the beginning it contains only the start. In each round we take one node out. If it is the goal, we are finished. If not, we create its children and put the new ones into the frontier.\n\nLook at the bold line: take one out. It does not say which one. This is the only difference between breadth-first, depth-first, greedy search and A*.\n\nWe need two words that sound similar. A state is a situation in the world, for example “at the library”. A node is a state together with the way that led to it.\n\nWe will judge every algorithm with four questions: is it complete, is it optimal, how much time and how much memory does it need? And please learn the three letters b, d and m. You need them in the exam.",
        "A web crawler has the same loop. The frontier contains links that it has found and not opened yet.",
        "Looking for a lost child in a market. The frontier is the list of alleys that you have seen but not entered.",
        "What happens if we forget the test “if child is new”, and two places are neighbours of each other?",
        "The search jumps between them for ever. Each one is the child of the other one.",
        "Expanding and visiting a goal are the same moment as creating it. We test a node when it leaves the frontier. This difference will be important for A*.",
        "Let's see three orders on one small tree.",
    ))

    add("§3.2.1 Simulation 2 • Three orders on one tree", sim("k3-tree",
        "Fifteen places, one goal. Choose an algorithm and predict <strong>which node is visited next</strong>. Click on another node to make it the goal."), note(
        "This tree has fifteen nodes, from A to O. The goal is L. On the right you see the frontier as it is in the memory.\n\nWe start with breadth-first. Before each step, please tell me the next node. The oldest one leaves the queue. So the search goes level by level and visits L as the twelfth node. At most, eight nodes waited in the frontier.\n\nNow depth-first. The newest node leaves the stack. The search goes down to the bottom on the left side and comes back. It needs eleven visits, and at most four nodes waited.\n\nAnd iterative deepening. It starts again with a larger limit each time, so you see A four times. It needs 22 visits. The memory is as small as with depth-first.",
        "A backup program that walks through the folders of your disk uses one of these orders. If folders are very deep, the choice matters.",
        "Breadth-first reads the first page of every book. Depth-first reads the first book to the end, then the second one.",
        "Which goal is best for depth-first in this picture, and which is worst?",
        "The nodes at the far left are best, for example H. O is the worst: it is the last node for both searches, after 15 visits.",
        "Depth-first is faster because it needed 11 instead of 12. This is only because of the place of L. With J as the goal, the numbers are 7 and 10. With O, both need 15.",
        "Now we look at each of them more closely.",
        moves=["Breadth-first, goal L: press “Step” and let the class say the next letter before each click.", "Ask for a prediction of the largest frontier, then run depth-first.", "Iterative deepening: stop after the second round and ask what is different now.", "Click on O, then on J, and compare the numbers."],
    ), demo="k3-tree")

    add("§3.2.1.1 Breadth-first search", BFS, note(
        "Breadth-first search uses a queue. The node that waited longest is next. So all places with distance 1 are visited first, then all with distance 2, and so on. It looks like a wave in water.\n\nIt is complete: if there is a goal, the wave will reach it. And if all steps cost the same, the first way that it finds is the best one.\n\nNow look at the second table. With ten children for each node, a goal at depth 8 needs about a hundred million nodes. Two minutes of time are fine. But 111 gigabytes of memory are not. At depth 10 we would need eleven terabytes. So with breadth-first search we usually run out of memory long before we run out of patience.",
        "Social networks use it for “people you may know”. The goal is near, usually two steps away, so the memory is enough.",
        "A stone falls into a lake, and the wave reaches all points with the same distance at the same time.",
        "Breadth-first needs 6 steps, and another way needs 8 steps but costs less money. Which one does it return?",
        "The way with 6 steps. It does not know prices.",
        "The program is slow, so I need a faster computer. The memory is the limit here, and a faster processor only fills it sooner.",
        "Let's run it by hand on a small tree.",
    ))

    add_algorithm("bfs")

    add("§3.2.1.2 Depth-first search", DFS, note(
        "Compare the two programs. Only one word is different: pop instead of popleft. The newest node is next. So the search follows one way to its end, then returns to the last junction and tries the next way.\n\nIts strength is the memory. On a tree it stores only the current path and the open neighbours beside it. Its weakness is bad luck. If the first branch is endless, it never comes back. And the first solution that it finds is usually not the best one.\n\nBe careful with the table. The small memory is true for a tree. If we keep all visited places, as in our program, the memory grows again. Many textbooks mention this only in a small sentence, and it is a nice question in an oral exam.\n\nWe can give it a depth limit. Then no branch is endless. But a limit that is too small hides the goal.",
        "A Sudoku program writes a number, goes on, and takes it back when it finds a mistake. This backtracking is a depth-first search.",
        "Walking through a maze with one hand on the wall. You find an exit, but not the nearest one.",
        "The goal is a direct child of the start, but it is the last one. The first child has a million descendants. Which search finds it first?",
        "Breadth-first, after a few visits. Depth-first visits the whole first branch before it.",
        "Depth-first finds the deepest solution. It finds the first one in its own order, and this can be a near one too.",
        "Here are the steps, on the same small tree.",
    ))

    add_algorithm("dfs")

    add("§3.2.1.3 Iterative deepening", IDS, note(
        "Iterative deepening runs depth-first search with the limit 0, then 1, then 2, and so on. It forgets everything between two rounds. At first this looks stupid. Let's calculate.\n\nIn a tree with ten children, the last level has 100,000 nodes, and all levels above together have only 11,111. So the last level is nearly everything, and it is visited only once. The root is visited six times, but it is just one node. Together we have 123,456 visits instead of 111,111. This is 11 percent more.\n\nAnd for this small price the memory falls from 111,111 nodes to about 51. So if the state space is large and we do not know how deep the goal is, this is the method to prefer among the uninformed searches.",
        "Chess programs search depth 1, then 2, then 3, until the time is over. At any moment they have a finished answer, and the last round helps them to order the moves.",
        "You look for your key first in the room, then in the house, then also in the garden. Looking in the room again takes very little time.",
        "With b = 2, is the extra work smaller or larger than with b = 10?",
        "Larger. The last level is only about half of the tree, so the repeated part counts more. The work is about twice as much.",
        "Repeating work is always bad design. Here it is a good trade: a bit of time for a lot of memory.",
        "Here are both algorithms, traced on our small tree.",
        moves=["Write 1, 10, 100, 1 000 … on the board, and let the class add them before you show the table."],
    ))

    add_algorithm("ids")

    add("§3.2.1 Simulation 3 • BFS, DFS and iterative deepening on the campus", THREE_BLIND + labsim("search",
        "The robot starts at <strong>S</strong> and wants to reach <strong>G</strong>. Run <strong>BFS</strong>, <strong>DFS</strong> and <strong>IDS</strong> on the same campus. Compare the length of the way, the number of visited places and the largest frontier. Then paint your own walls.",
        {"algorithms": ["bfs", "dfs", "ids"], "prices": False, "maps": BLIND, "experiments": []}), note(
        "A campus is not a tree. There are many ways to the same place, so the robot marks the places that it knows already.\n\nStart with the three cards. BFS uses a queue, DFS a stack. IDS also uses a stack, so inside one round it is a DFS. The difference is the limit and the loop around it.\n\nFirst “Long wall”. Breadth-first spreads like a wave and finds a way with 17 steps. It visited 94 places. Now depth-first: 63 places, but the way has 59 steps. You can see the snake on the map.\n\nNow IDS on the same map. Step through round 1 and 2 by hand: limit 0 visits only S, limit 1 visits S and its neighbours. The dashed pink squares are at depth = limit; the search does not go past them. Then press Finish this round a few times and watch the dashed ring grow like the BFS wave. It needs 18 rounds (limit 0 to 17) and finds the same 17 steps as BFS, because the first round that reaches G is the round whose limit is the shortest distance. The price: 2568 visits, because every round starts again at S.\n\nNow the map “Goal in the west”. What do you expect? Depth-first needs only 9 visits, breadth-first needs 97, and both find the way with 8 steps. Is depth-first suddenly intelligent? No. It prefers the west because of the order of the neighbours in our program, and the goal is in the west. It was luck.\n\nSo please never judge an algorithm after one example.",
        "The flood fill in a paint program uses this search: it colours all pixels that can be reached.",
        "Two people look for a shop. One walks around all blocks near the hotel. The other one takes the first street and walks for an hour.",
        "Can you paint a map on which breadth-first returns a longer way than depth-first?",
        "No. With equal prices, breadth-first always returns a way with the fewest steps. The other one can only be equal.",
        "Depth-first is better because it visits fewer places. Look at the length of the way: 59 steps instead of 17.",
        "The campus numbers hide one thing: what does each search keep in memory? Let's watch it, node by node.",
        moves=["“Long wall”: ask for a prediction of the number of steps, then run both. 17 and 59 steps, 94 and 63 visits.", "Then IDS on “Long wall”: ask how many steps it will find before you run it. 17 steps, like BFS, but 2568 visits in 18 rounds; largest frontier 16 (BFS 14, DFS 39). On “Goal in the west”: 8 steps, 409 visits. On “Rooms”: 16 steps, 1515 visits.", "“Goal in the west”: vote first. 97 and 9 visits. Ask for the reason.", "Switch on “I am the algorithm” and let a student click the next place for breadth-first.", "“Rooms” is a reserve: 16 and 36 steps."],
    ), demo="search")

    add("§3.2.1 Simulation 4a • What is in memory, step by step", sim("k3-memory",
        "One tree with 3 children for each node and 40 nodes. The goal is the last leaf, so every search has to look at everything. Before you press Run, <strong>guess the largest memory</strong> of each search."), note(
        "Each box in the memory row is one node of the tree. There is one rule for all three searches: a node stays in memory while it waits in the frontier, or while something below it is still waiting, because we need it to give back the way. Everything else is thrown away. Yellow is waiting, dark teal is kept for the way back, a dashed circle was visited and thrown away.\n\nFirst breadth-first. Press Step a few times. After the second level, all nine nodes of level two have produced their children, and the whole last level, 27 nodes, waits in the queue. Together with the nodes above it, the memory row is full: 40 boxes. Breadth-first needs the whole tree in memory.\n\nNow depth-first, on the same tree. Watch the memory row. It goes up to 10 and never higher: one path of four nodes and the brothers waiting beside it. When a leaf is visited it is thrown away at once, and when the last child of a node is done, the node goes too.\n\nNow iterative deepening. Each round starts again at A, and the memory row empties between the rounds. It also never needs more than 10 boxes. The price is in the visits counter: 58 instead of 40.\n\nThe chart keeps the line of each search you ran to the end. One line climbs to the top, the other two stay flat. This is b to the power of d against b times d.",
        "A phone app that crawls a website with breadth-first search crashes on a big site. With depth-first and a depth limit, it runs on the same phone.",
        "Breadth-first is like keeping every open browser tab until the whole level is read. Depth-first keeps only the tabs on the way you came, plus the links you have not clicked yet on those pages.",
        "With 10 children instead of 3, and depth 3: how many boxes for breadth-first, and how many for depth-first?",
        "Breadth-first: 1 + 10 + 100 + 1000 = 1111. Depth-first: one path of 4 plus 9 waiting brothers on each of 3 levels, about 31. The formula b · m + 1 gives 31.",
        "Depth-first needs little memory because it visits few nodes. No: here it visits all 40 nodes, exactly as many as breadth-first. It needs little memory because it throws nodes away early.",
        "Ten boxes against forty is small. Let's make the tree really large and calculate.",
        moves=["Before Run: ask each student to write a guess for the largest memory of BFS and DFS.", "Breadth-first: press Step until the memory row is full (after visit 13). Stop and point at it: 40 of 40.", "Depth-first: press Step until visit 4 (memory 10). Then step through 1, 2, 3 and watch E disappear with 3.", "Iterative deepening: press To the end and compare the visits: 58.", "Click on the leaf 1 (far left) to make it the goal and run all three again. Ask why depth-first is now fastest."],
    ), demo="k3-memory")

    add("§3.2.1 Simulation 4b • How fast it grows", sim("k3-growth",
        "Now the real sizes. Change the tree and compare the work and the memory of the three searches. In the cards the scale is logarithmic: each line is a factor."), note(
        "Here we do not search, we only calculate. In Simulation 4a we counted the boxes by hand. Here the same rule is used for trees with millions of nodes: breadth-first keeps a whole level, depth-first and iterative deepening keep one path and the nodes waiting beside it.\n\nThe first slider is the number of moves in each state. The second one is the depth of the nearest goal. The third one is the depth of the whole tree.\n\nWe start with ten moves, a goal at depth 6 and a tree with depth 12. Breadth-first needs about one million nodes. Depth-first needs in the worst case about a million times more, because it can fall into the deep part of the tree.\n\nNow the second example: only three moves, but the goal is at depth 16. These are 65 million nodes for breadth-first and 97 million for iterative deepening.\n\nMove one slider at a time. Which letter hurts more: b or d?",
        "Passwords are the same calculation. One more character multiplies the work of an attacker by the number of possible characters.",
        "The old story of the chessboard: one grain of rice on the first square, two on the second, four on the third. At the end, no country has enough rice.",
        "The goal is one level deeper, and b = 10. How much longer do I have to wait?",
        "About ten times as long. Each level has ten times as many nodes as the one before.",
        "If the computer is twice as fast, we can search twice as deep. With b = 10 it does not even give us one more level.",
        "Let's put all properties into one table.",
        moves=["Start with b = 3, d = 3 and m = 3: the cards show 40 and 10 stored nodes, the same numbers as the memory row in Simulation 4a. Now raise b to 10.", "“A small puzzle”: read the three numbers of nodes and the memory.", "Change m from 12 to 20. Only depth-first changes.", "“Goal at the bottom”: d is equal to m. Now depth-first does not need more time than the others, and it keeps its small memory."],
    ), demo="k3-growth")

    add("§3.2.1 Uninformed search • Comparison", UNINFORMED, note(
        "This table is the summary of hours two and three. Please copy it by hand. Do not learn it by heart without the reasons.\n\nRead it by row. Complete: breadth-first and iterative deepening are complete, because they finish a level before the next one. Optimal: both only if all steps cost the same. Time: the exponent is d for the good ones and m for depth-first. Space: here depth-first and iterative deepening win.\n\nThe last column is new: lowest cost first, also called uniform-cost search. It takes the node with the lowest price so far. The truck used it in our first mission. It is still called uninformed, because it knows nothing about the direction of the goal.",
        "In a job interview, nobody asks you to recite the table. They ask: which search would you take here, and why?",
        "Four tools in a box. None of them is the best tool. There is only the best tool for this screw.",
        "Why is depth-first not complete, although it looks at everything sooner or later?",
        "In an endless tree, “later” never comes. In a finite space without repeated states it does, and this is the star in the table.",
        "Uninformed means that the algorithm is bad. It only means that it has no extra knowledge about the problem.",
        "Six questions, and then we give our robot a sense of direction.",
        moves=["Cover the rows and fill them in with the class. Ask each time for the reason."],
    ))

    add("Checkpoint 3.2 • Uninformed search", quiz("Six questions on BFS, DFS and iterative deepening. Use paper for the first two.", CHECK_BLIND), note(
        "Six questions. For the first two, please write the frontier on paper. Most mistakes in the exam come from a frontier that is kept in the head.\n\nAfter this checkpoint you can do Lab 1. There you write the queue and the stack yourself.",
        "When you trace a program by hand, you also write a table with one line for each step.",
        "A musician practises slowly with notes before playing fast from memory.",
        "Who had a different order of the children? Does it change the answer?",
        "The order of the children changes the path of both searches. So an exam question always says it, for example “from left to right”.",
        "The answer to question 5 is three, because the goal has depth 3. The limit 0 counts too, so there are four rounds.",
        "Until now, all steps had the same price, and nobody had any idea where the goal is. We change both.",
        moves=["Question 6 is a good one for a discussion. Ask for a real example of an endless branch: a calendar website with a link “next month”."],
    ), demo="quiz")

    add_break(1,
        can_now=["trace BFS with a queue and DFS with a stack on paper", "explain why iterative deepening repeats the top levels", "judge a search by completeness, optimality, time and memory with b, d and m"],
        question="What is a good guess about the remaining distance worth?",
        coming=["the cost so far g, the estimate h and their sum f", "lowest-cost-first search", "greedy best-first search", "A* search", "admissible and inadmissible heuristics"],
        link="The search loop stays the same. Only the rule for “take one out of the frontier” changes: instead of the oldest or the newest node, we take the cheapest or the most promising one.",
        check=("Uninformed and informed search use the same loop. What is the only thing that differs?", "Which node is taken out of the frontier next: by age (BFS, DFS) or by a number such as g, h or f = g + h."))

    add("§3.2.2 From steps to prices • g, h and f", PRICES, note(
        "Remember the truck. Breadth-first would count squares, and the steep hill would look as good as the road. We need another order.\n\nWe give each node a number f, and the node with the smallest number leaves the frontier first. This is called a priority queue.\n\nLook at the picture. We are at n. Behind us is the way that we have paid already. This is g, and we know it exactly. Ahead of us is the rest. This is h, and we can only guess it.\n\nNow we have three possibilities. Look only back: this is lowest cost first. Look only ahead: this is greedy search. Look at both: this is A*. So three famous algorithms differ in one short formula.",
        "Lowest cost first is the algorithm that Edsger Dijkstra published in 1959. Networks still use it: the routing protocol OSPF calculates the ways between routers with it.",
        "On a trip, g is the money that you have spent, and h is what you think you will still need.",
        "Which of the two numbers can be wrong, g or h?",
        "Only h. We have really gone the way behind us, at least in the model.",
        "g is the number of steps. It is the sum of the prices. Only if each price is 1 is it the same.",
        "Before we add a guess, let's run lowest cost first on a small graph.",
    ))

    add_algorithm("ucs", then="Lowest cost first looks only back. Now the opposite: a search that looks only ahead.")

    add("§3.2.2.2 Greedy best-first search", GREEDY, note(
        "Greedy search looks only ahead. It always takes the place that seems nearest to the goal. The word greedy means: take what looks best now, and do not think about the consequences.\n\nFollow the table. We want to go from Kathmandu to Tansen. The numbers are straight lines to Tansen in kilometres. At Mugling there are two good candidates: Dumre with 86 and Narayangadh with 88. Greedy takes Dumre, because it is two kilometres better. Then Pokhara, and then Tansen. The way has 320 kilometres.\n\nBut over Narayangadh and Butwal it would be 299 kilometres. The small difference at Mugling decided everything, and greedy search never looks back.\n\nStill, it is useful. It visited only six places. If the answer must come quickly, this can be the right choice.",
        "A network card, a game character or a small robot with a weak processor often prefers a quick and good way to a late and perfect one.",
        "In the mountains you always walk toward the top that you can see, and suddenly you stand in front of a deep valley.",
        "At which moment could greedy search have noticed its mistake?",
        "When it arrived at Pokhara and added up the kilometres. But it does not use this sum, so it never notices.",
        "Greedy search is wrong because the guess is bad. The straight line is a good guess. The problem is that g is missing.",
        "First the steps, on a small graph.",
        moves=["The distances are rounded and made for teaching. Say this, before somebody from Palpa corrects you."],
    ))

    add_algorithm("greedy", then="Greedy forgot g. A* uses both numbers.")

    add("§3.2.2.3 A* search", ASTAR, note(
        "A* adds both numbers. g is what we have paid, h is the guess for the rest, so f is the guess for the whole way through this node.\n\nFollow the table. Look at the third row. Tansen is already in the frontier with 320 kilometres, over Pokhara. We have found a way! But A* does not stop. Butwal has 281, so over Butwal there may be a way with only 281 kilometres. It looks, and it finds 299. Now Hetauda with 287 is still smaller, so it looks there too. Only then Tansen leaves the frontier.\n\nNow the proof, in four sentences. Suppose A* returns a way that is too expensive. Then a part of the better way was still waiting in the frontier. Its f is at most the best cost, because h is never too large. So it was smaller, and it would have been taken first. This is a contradiction.\n\nA detail for good students: in a graph search that never opens a visited place again, we need the stronger property, consistency. The straight line has it.",
        "A* was developed around 1968 for Shakey, one of the first mobile robots. It is still used in many computer games.",
        "Before you book a flight, you compare the price that you see with the cheapest price that the other websites could still offer.",
        "Why may A* not stop when Tansen enters the frontier for the first time?",
        "At this moment the way has 320 kilometres, but another node promises 281. A cheaper way is still possible.",
        "A* is always fast. With a weak heuristic it visits nearly everything, and all nodes stay in memory.",
        "Here are the steps, on our small graph.",
        moves=["Write f = g + h for the four places at Mugling on the board, before you show the row.", "The proof: write C*, C and n on the board, and let the class say the third line."],
    ))

    add_algorithm("astar", then="Now greedy, A* and lowest cost first on a real map, step by step.")

    add("§3.2.2 Simulation 5 • The highways of Nepal", sim("k3-roads",
        "From <strong>Kathmandu</strong> to <strong>Tansen</strong>: which way does each search find? Read the table of the frontier at every step."), note(
        "The map shows twelve places and simplified road distances. On the right is the frontier with all three numbers: g, h and the priority.\n\nWe start with greedy. Step by step: Naubise, Mugling, and now the decision. Please look at column h: Dumre 86, Narayangadh 88. It takes Dumre and arrives with 320 kilometres after 6 places.\n\nNow A*. At Mugling, it also takes Dumre first, because 135 plus 86 is 221, and Narayangadh has 234. But then Narayangadh is next, because the other ways become more expensive. At the end it finds 299 kilometres. It visited 11 places.\n\nLowest cost first finds 299 as well, with 12 places.\n\nNow the landslide between Mugling and Narayangadh. It happens nearly every monsoon. Ask the class before you press run.",
        "The road between Mugling and Narayangadh was blocked by landslides in many monsoon seasons. Then drivers really have to plan again.",
        "Two drivers at a junction. One follows the sign with the smaller number. The other one also remembers how much petrol is already gone.",
        "With the landslide, which way do the three searches find?",
        "All three find 320 kilometres over Pokhara. The way that was a mistake before is now the best one.",
        "A* always visits fewer places than greedy search. Usually it visits more. It needs them to be sure.",
        "A* was sure because the straight line is never too large. So what makes a guess good?",
        moves=["Greedy with “Step”: stop at Mugling and let the class choose.", "A* with “Step”: stop when Tansen appears in the frontier with 320. Ask: are we finished? We are not.", "Switch on the landslide and run all three: 320 each.", "If there is time: Hetauda to Baglung. Greedy finds 423 km, A* finds 276 km."],
    ), demo="k3-roads")

    for make in (guess_slide, values_slide, puzzle_slide):
        add(*make())

    add("§3.2.2.1 Simulation 6 • What is a good guess worth?", sim("k3-puzzle",
        "Choose a board. <strong>①</strong> Solve it yourself and read the two guesses. <strong>②</strong> Watch A* choose, board by board, with f = g + h. <strong>③</strong> Run BFS on the same board and see why it is lost."), note(
        "This is the 8-puzzle. The same board is used in all three tabs.\n\nTab one. Click a tile beside the gap. The panel shows two guesses: h1 counts the tiles in a wrong place, h2 adds the steps of every tile to its home. Switch on the arrows: the arrows are h2. Both guesses are never too large, because every wrong tile needs at least that many moves.\n\nTab two is the heart of the slide. Choose Medium, 12 moves. The big board is the one A* takes now. Under it: g, the moves made so far, plus h2, the steps the tiles still need at least, gives f. f is a promise: every solution through this board needs at least f moves. A* always takes the board with the smallest f from the frontier at the bottom. Its children are below on the right: one move each, with their own g plus h equals f. The move back is skipped, because that board is already known.\n\nPress Play and watch the green line: “proved so far: no solution has fewer than … moves”. It climbs 6, 8, 10, 12. When the goal comes out with f = 12, every other board in the frontier has f of at least 12, so nothing shorter can exist. 45 boards in all.\n\nTab three. Press Run. BFS looks at 1,700 boards for the same board, A* with h2 at 45. Look at the chart. Blue is the number of boards at each distance from the start. BFS has no guess, so it must take every board at distance 1, then every board at distance 2, and so on, all of them, before it may look at distance 12. Green is what A* took at each distance: a handful. The blue crowds are boards that move tiles away from home, so their h is large and A* never opens them.\n\nNow Very hard, 26 moves: BFS looks at 157,594 boards, 87 percent of the whole puzzle. On the 8-puzzle it still finishes, because the puzzle has only 181,440 boards. The table at the bottom shows the 15-puzzle: ten trillion boards, 121 days and 84 terabytes. This is why BFS cannot solve it.",
        "In a route planner, better estimates are calculated once during the night. Then millions of questions are answered quickly during the day.",
        "Looking for a book in a library. BFS reads every shelf near the door, then every shelf one room further. A* reads the sign “science, second floor” and walks there.",
        "In tab two, the start board of Medium has h2 = 6, but the solution needs 12 moves. Is the guess wrong?",
        "No. It must not be larger than 12, and 6 is smaller. The tiles block each other, and h2 does not know this. A guess that is too small costs only extra boards, never a wrong answer.",
        "BFS fails because it is slow. On the 8-puzzle BFS does finish and finds the same 26 moves. It fails because it must look at every board closer than the goal, and that number grows exponentially: on a bigger puzzle no computer can store them.",
        "And what happens if a guess is too small, or too large? Back to a small map.",
        moves=["Tab ①, Easy: let a student solve it by hand in 4 moves. Switch on the arrows and calculate h₂ together.",
               "Tab ②, Medium: press Next step three times and read g + h = f aloud each time. Then press ▶ Play and pause when the green line says 10.",
               "Still tab ②: point at a dashed child (the move back) and ask why it is skipped.",
               "Tab ③, Medium: ask for a guess of BFS first, then Run: 1,700 against 45. Read the chart from left to right.",
               "Tab ③, Very hard: 157,594 against 550. Then the 15-puzzle table: 121 days, 84 TB."],
    ), demo="k3-puzzle")

    add(*under_slide())
    add(*over_slide())
    title, body, notes, solution = compare_slide()
    s.append({"title": title, "body": body, "demo": "",
              "notes": render_notes(notes).replace('<div class="notes-content">', '<div class="notes-content">' + _solution_html(solution), 1)})

    add("§3.2.2 Simulation 7 • Four searches and a pond", labsim("search",
        "Water costs 5, dry ground costs 1. Run all four searches. Then change the factor of <strong>h</strong> and watch when A* loses its guarantee.",
        {"algorithms": ["bfs", "cost", "greedy", "astar"], "prices": True, "maps": PRICED, "experiments": []}), note(
        "Between the start and the goal there is a pond. A step into water costs 5. Please guess: which searches go through the water?\n\nBreadth-first goes straight through it: 10 steps, but the cost is 34. Greedy does the same with only 11 visits. Lowest cost first walks around the pond: 16 steps, cost 16, 83 visits. And A* finds the same cost of 16 with 59 visits.\n\nNow the slider. We multiply h by 3. The guess is now too large in principle. A* visits only 36 places and is lucky: the cost is still 16. With the factor 5 it visits 11 places, and it walks through the water. The cost is 34. It has become greedy.\n\nWith the factor 0 the guess disappears, and A* becomes lowest cost first.",
        "Some games use a factor a bit larger than 1 on purpose. The way is a little longer, but the answer comes much earlier. This is called weighted A*.",
        "A person who always says “we are nearly there” is an optimist. A person who exaggerates the rest of the way makes everybody run to the first place that looks near.",
        "With the factor 3 the result was still 16. Is the estimate then admissible?",
        "No. It is larger than the true cost at many places. The good result was luck, and there is no guarantee on another map.",
        "The way through the water is always wrong. On the map “Wet gate”, the only short way has one wet square, and all searches are right to take it.",
        "Check yourself with six questions. After them you can do Lab 2.",
        moves=["“Pond”: let the class vote, then run the four searches. Costs 34, 16, 34 and 16.", "A* with the factor 3, then 5. Visits 36 and 11, cost 16 and 34.", "“Dead end”: greedy walks into the trap but still wins with 61 visits. A* needs 90.", "Let a student paint a campus on which greedy finds a way that is as bad as possible."],
    ), demo="search")

    add("Checkpoint 3.3 • Informed search", quiz("Six questions on heuristics, greedy search and A*.", CHECK_INFORMED), note(
        "Six questions on hours four and five. Question 2 is the typical exam question: compare each guess with the true cost. One value that is too large is enough to lose the property.\n\nQuestion 4 is about the moment when A* stops. Remember the 320 kilometres.",
        "A code review has the same question: is it correct always, or was it correct in the examples that I tried?",
        "A judge must not decide when the first witness has spoken.",
        "Who can explain question 4 with the map of Nepal?",
        "Tansen entered the frontier with 320, but Butwal promised 281. A* looked there first and found 299.",
        "Admissible means that the guess is nearly correct. It only means that it is never too large, and even 0 is admissible.",
        "In all these problems, the way was the answer. Now we look at problems where nobody asks for the way.",
        moves=["For question 2, write the three true costs on the board and cross out each wrong value."],
    ), demo="quiz")

    add_break(2,
        can_now=["compute g, h and f for a node", "trace lowest-cost-first, greedy and A* on paper", "check whether a heuristic is admissible and say what happens when it is not"],
        question="What if only the final state counts, not the way to it?",
        coming=["hill climbing and its traps", "simulated annealing", "genetic algorithms", "eight queens as the common example"],
        link="The heuristic stays with us: in local search it becomes the height of the hill. But we no longer keep a frontier or a path, only the current state.",
        check=("Why can local search solve problems that A* can not, for example 400 exams in 30 slots?", "It keeps only the current state, not a frontier of all paths, so its memory stays tiny even when the state space is astronomically large."))

    add("§3.3 Local search • Only the result counts", LOCAL, note(
        "Think about the timetable of our college. Nobody asks in which order the classes were placed. Only the finished table matters. For such problems it would be a waste to store ways.\n\nLocal search starts with one complete state, for example a random timetable. It may be terrible. Then we change a little thing and look: is it better? So we improve it step by step.\n\nLook at the picture. Each point from left to right is a state, and the height is its value. We want to reach the highest point, the global maximum. But there are other hills on the way: local maxima. And flat parts: plateaus.\n\nWe need nearly no memory. The price is that we never know whether a better state exists somewhere else.",
        "Training a neural network is also a local search. Millions of weights are changed a little in each step, so that the error becomes smaller. We will come back to this in Chapter 6.",
        "A sculptor does not plan each hit with the hammer. They look at the stone, change something, and look again.",
        "Which of these are problems for local search: a way out of a maze, a seating plan for a wedding, the placing of routers in a building?",
        "The seating plan and the routers. For the maze we need the way itself.",
        "Local search is for small problems. The opposite is true: it is most useful if the space is far too large for all other methods.",
        "The simplest local search follows the slope upwards.",
    ))

    add("§3.3.1 Simulation 8 • A climber in the fog", labsim("climb",
        "The climber sees only the next step to the left and to the right. It always goes up. <strong>Does it reach the highest peak?</strong>",
        {"algorithms": ["hill"], "lands": ["one", "three", "plateau"], "land": "one", "start": 12, "experiments": []}), note(
        "This is hill climbing. The climber stands in thick fog and sees only the neighbours. The rule is simple: if a neighbour is higher, go there. If no neighbour is higher, stop.\n\nOn the first mountain this works from every place. Now we choose “Three peaks”. The climber starts at the left, climbs a small hill and stops. For the climber, this is the top of the world. We take the fog away, and we see the higher peaks.\n\nNow “100 random starts”. Only 40 of 100 reach the highest peak. The numbers on the map show where the others ended.\n\nThen “A plateau”. The climber stops on flat ground, because no neighbour is higher. With 10 steps to the side allowed, 60 of 100 succeed. With 30 steps, all of them.",
        "A company improves its website with many small tests. Each test makes it a bit better. But a completely different design might be far better, and small steps never find it.",
        "You look for the best restaurant and only ever compare your favourite with the one next door.",
        "How could the climber reach the highest peak without seeing more than its neighbours?",
        "It can start again from many random places and remember the best result. With a success rate of 40%, after five attempts more than 90% have found the top.",
        "The climber stops because it has found the best state. It stops because it has found no better neighbour.",
        "But a real problem has no picture of a landscape. Where does the hill come from?",
        moves=["“One peak”, “Run”. Then move the climber to other places.", "“Three peaks”, with fog. After the run ask: is this the top? Then switch the fog off.", "“100 random starts” on “Three peaks”: 40 of 100.", "“A plateau”: first 0 steps to the side, 48 of 100. Then 10: 60 of 100. Then 30: 100 of 100."],
    ), demo="climb")

    add("§3.3.1 Hill climbing • The heuristic is the hill", sim("k3-hillh",
        "Hill climbing needs a height for every state. For the 8-puzzle we take the <strong>heuristic h₂</strong> (steps home) from informed search and turn it upside down: <strong>the smaller h₂, the higher the climber</strong>. h₂ = 0, the goal, is the top.") + HILL_FROM_H, note(
        "Yes, hill climbing and heuristics belong together. The climber needs to know which neighbour is higher. In the picture of Simulation 8 we simply saw the height. In a real problem the height is a number that we calculate, and usually it is a heuristic, or an objective function.\n\nWe take h2 from the 8-puzzle, the steps home. Small h2 is good, so we turn the picture upside down: h2 = 0 is the top of the hill.\n\nStart A. The climber looks at the boards that are one move away and takes the one with the smallest h2. 5, 4, 3, 2, 1, 0. It reaches the goal in five moves.\n\nNow Start B. 5, 4, 3, and then it stops. All neighbours have h2 = 4. Only tile 4 is wrong, but it is far from home, and the other tiles are in its way. To bring it home, some tiles must first leave their places, so h2 must get worse first. Hill climbing never goes down, so it is stuck on a local top. Switch the fog off: the real top is behind a valley.\n\nThis is the difference to A*. A* uses the same h2, but it keeps a frontier and can go back. Hill climbing keeps only one board.",
        "A navigation app that only ever takes the road that points most directly at the goal can end in a dead-end street near the goal.",
        "Walking at night towards the lights of a town. You always take the path that goes most directly towards the lights, and you end at the bank of a river with no bridge.",
        "Hill climbing and greedy best-first both use only h. What is the difference?",
        "Greedy keeps a frontier of all waiting boards, so it can go back to another one. Hill climbing keeps only the current board. It needs almost no memory, but it can not go back.",
        "A local top means that h₂ is a bad heuristic. No: h₂ is admissible and A* solves Start B with it. The problem is that the climber never accepts a worse step.",
        "Three kinds of landscapes make trouble. You need their names for the exam.",
        moves=["Start A: press “One step up” five times. Let the class say the h₂ of each neighbour first.",
               "Start B: three steps, then it stops. Ask: is this the goal? Which tile is wrong?",
               "Switch the fog off and show the real top behind the valley."],
    ), demo="k3-hillh")

    add("§3.3.1 Hill climbing and its problems", TRAPS, note(
        "Here are the three problems. The local maximum: every neighbour is lower, but a higher peak exists elsewhere. The plateau: all neighbours are equal, and there is no direction. The ridge is more difficult to imagine. Look at the numbers on the right. The good way goes diagonally from 6 over 7 to 8. But our climber can only go north, east, south and west. From the 7, all four neighbours are lower, 5, 5, 4 and 4. So it stops, although the 8 is so near.\n\nEach problem has its own help. For a local maximum, start again somewhere else. For a plateau, allow some steps to the side. For a ridge, give the climber more kinds of moves.\n\nThe table shows four variants. Random restart is simple and surprisingly strong.",
        "Programs that place exams combine several kinds of moves: move one exam, or swap two exams. This helps against ridges.",
        "The ridge is like a crowded shelf. To improve it, you must move two books at the same time. Moving one book alone always makes it worse.",
        "Why does random restart not help much if the success rate is one in a million?",
        "On average we need 1 divided by p attempts, so here a million. Then we should change the method or the way we write the state.",
        "A plateau is always the end. Some plateaus are shoulders: after the flat part it goes up again.",
        "Here are the steps, traced on a small landscape.",
        moves=["Draw the three landscapes on the board and let the class name them, before you show the slide.", "Ridge: let a student read the four neighbours of the 7 aloud."],
    ))

    add_algorithm("hill")

    add("§3.3.1 Simulation 9 • Eight queens, 1000 attempts", sim("k3-queens",
        "No queen may attack another. <strong>h</strong> = the number of attacking pairs. Press <strong>Next step</strong> and follow the lit line of the algorithm: first it <em>looks</em> at all 56 neighbours, then it <em>moves</em> to the best one, or <em>stops</em>."), note(
        "Eight queens stand on a board, one in each column. Two queens attack each other if they are in the same row or on the same diagonal. h is the number of attacking pairs. We want h = 0, so our climber goes down.\n\nLook at the algorithm on the right. Press Next step once. Line 2 and 3 light up: the program has looked at all 56 neighbours. A neighbour is the same board with one queen moved inside its column, 7 squares in 8 columns. The small number on each square is the h of that neighbour. The green squares have the smallest h, and the orange arrow shows the one that was chosen, by chance if several are equal.\n\nPress again: line 5, the queen moves, h goes down. Again and again. The chart below shows h after every move: it falls fast, 17, 12, 8, 5, 3, 2… and then it stops. Line 4: no neighbour is better. We are stuck with h = 1 or 2. This is a local minimum.\n\nNow switch on Random restart and press Play. When it is stuck, line 6 lights up, and the climber starts again on a new random board. The chart shows each restart as a red dashed line. Sooner or later one attempt reaches 0.\n\nThen the 1000 attempts. Only about 12 percent reach h = 0. The histogram shows where the others end: about half at h = 1, a third at h = 2. Very close, but stuck. A failure costs only 3 or 4 moves, so we simply restart: about 8 attempts on average.\n\nFinally press Play a solved run. It replays a few attempts from the test that got stuck and the one that succeeds, move by move, and ends with the finished board.",
        "The queens stand for real tasks: no two exams with the same students at the same time, or no two radio stations with the same frequency beside each other.",
        "A room with eight people who do not want to sit next to each other. You move one person at a time, always to the seat that makes the fewest people unhappy.",
        "There are about 17 million boards. Why does one attempt need only 3 or 4 moves?",
        "Each step looks at 56 neighbours and takes the best one, so it goes straight down. It never looks at the rest of the space. That is also why it gets stuck: it only sees its neighbours.",
        "Hill climbing is useless because 88 percent of attempts fail. One attempt takes less than a millisecond, so random restart simply tries again; about 8 attempts on average give a solution.",
        "Steps to the side help on flat ground. But what helps in a deep valley? Sometimes we must go uphill.",
        moves=["Press Next step slowly, and before each move ask: which green square would you take? Read the lit line aloud.",
               "Climb until it is stuck. Point at line 4 and at the numbers: every number around the queens is larger or equal.",
               "Switch on Random restart and press ▶ Play. Count the restarts in the chart.",
               "Test 1000 times: about 12 %. Read the histogram: h = 1 and h = 2 dominate.",
               "Switch on the side steps and test again: about 94 %, with more moves.",
               "Press ▶ Play a solved run and let it end on the solved board."],
    ), demo="k3-queens")

    add("§3.3.2 Simulated annealing • Bad steps, at the right time", ANNEAL, note(
        "Hill climbing never accepts a bad step. A random walk accepts everything. Simulated annealing is between them, and it changes with time.\n\nThe name comes from metal. If you cool hot metal very slowly, the atoms find a good order. If you cool it quickly, it becomes hard but brittle.\n\nLook at the program. We take one random neighbour. If it is better, we go. If it is worse, we throw a dice. The chance is e to the power of delta divided by T.\n\nRead the table. At the beginning, T is 40. Even a step that goes down by 30 has a chance of 47 percent. At T equal 2, a small bad step still has 37 percent, but a step of 10 has less than one percent. At the end, nearly no bad step is accepted.\n\nSo the search first finds the right region and then the top in this region.",
        "In 1983, researchers at IBM used it to place the parts of a computer so that the wires became short. Since then it has been used for timetables, routes and factory plans.",
        "Shake a box with small stones. First strongly, then more and more gently. The stones find a good place. If you never shake, they stay as they fell.",
        "What happens if we cool down too quickly?",
        "The search becomes hill climbing after a few steps. It climbs the hill on which it happens to stand.",
        "Bad steps are accepted by mistake. They are the reason why the method can leave a local maximum.",
        "Let's trace it by hand, starting where hill climbing got stuck.",
        moves=["Calculate one value with the class: a step down by 10 at T = 10 gives e to the power of −1, about 37%."],
    ))

    add_algorithm("anneal")

    add("§3.3.2 Simulation 10 • Cool down slowly", labsim("climb",
        "The same mountains, now with both methods. Change how fast the temperature falls, and compare <strong>100 random starts</strong>.",
        {"algorithms": ["anneal", "hill"], "lands": ["three", "rough", "plateau"], "land": "three", "start": 12, "experiments": []}), note(
        "The same three peaks. Hill climbing found the highest one in 40 of 100 runs. Now we use annealing.\n\nAt the beginning the climber jumps around. It looks confused. Then the temperature falls, and it becomes calmer. At the end it climbs the hill on which it stands.\n\nNow we test 100 starts with different cooling. With a factor of 0.7 only 24 reach the top. This is worse than hill climbing! With 0.98 we have 50, with 0.995 we have 72, and with 0.999 we have 93. But look at the last column: one run now needs more than 4,000 steps instead of 8.\n\nSo slow cooling is the price of a good result. Then the rough slope. Here hill climbing is nearly helpless with 10 of 100, and annealing reaches 92 already with a start temperature of 10.",
        "A team that plans the delivery routes for tomorrow lets the computer cool slowly for the whole night. A taxi app can not wait so long.",
        "A student tries many hobbies in the first year and only a few in the last year.",
        "Hill climbing with random restarts needs 8 steps for a run and succeeds in 40%. Annealing needs 4,380 steps for 93%. Which one is better here?",
        "Here the restarts. 4,380 steps are more than 500 runs of hill climbing. On this small map restarts win. On rough ground with thousands of small hills, annealing wins.",
        "Annealing is always better than hill climbing. With bad settings it is worse, as the factor 0.7 shows.",
        "Until now one climber was alone. What if twenty of them can learn from each other?",
        moves=["“Run” once with × 0.98 and without fog, so that everybody sees the jumps.", "“100 random starts” with × 0.7, × 0.98, × 0.995, × 0.999: 24, 50, 72 and 93 of 100. Ask for a prediction before the last one.", "“Rough slope”: hill climbing 10 of 100. Annealing with start T 10 and × 0.98: 92 of 100.", "Discuss the last column of the table. A fair comparison needs the same number of steps."],
    ), demo="climb")

    add(*round_slide())

    add("§3.3.3 Genetic algorithms • Learn from each other", GENETIC, note(
        "Genetic algorithms borrow an idea from nature. We do not have one state but a population, for example twenty boards. Each board is written as a string of eight digits. Each digit is the row of one queen.\n\nFirst we calculate the fitness. For eight queens, we count the pairs that do NOT attack each other. The best value is 28.\n\nThen comes the selection. Fitter boards become parents more often, but weak ones have a chance too. Then crossover: we cut two parents at the same place and swap the tails. Look at the example in the table: 327 from the first parent and 48552 from the second one. And last the mutation: sometimes a digit changes by chance.\n\nThen the children are the new population, and we start again.",
        "In the 2000s, engineers at NASA let an evolutionary algorithm design a small antenna. The result looks like a bent paper clip, and it worked better than the designs of the experts for this mission.",
        "Two students exchange their notes. One has good notes for the first half of the course, the other one for the second half. The combination can be better than both.",
        "Why do we let weak boards have children at all?",
        "They may contain a good part that no strong board has. If we only take the best ones, all boards soon look the same.",
        "Evolution finds the perfect solution. It finds good solutions, without any guarantee, and it often needs many evaluations.",
        "Let's see a whole population evolve, one picture per individual.",
        moves=["Crossover by hand: let two students write eight digits, cut after the third one and swap the tails."],
    ))

    add(*population_slide())
    add(*wheel_slide())

    add_algorithm("genetic")

    add("§3.3.3 Simulation 11 • Evolution of eight queens", sim("k3-genetic",
        "Twenty boards, written as strings. Follow one generation in four stages, then let the population run until a board has the fitness <strong>28</strong>."), note(
        "Here are our twenty boards, and the ten best are shown. The bar is the fitness, and the percentage is the chance to become a parent. You see that the chances are not very different. Even a weak board may be chosen.\n\nPress “Next stage”. Now you see the pairs of parents. Next stage: the cut. Blue comes from the first parent, orange from the second one. Next stage: the mutation. The digits with a frame were changed by chance.\n\nNow we let it run. The green line is the best board, the grey one is the average. The green line goes up in steps and then stays flat for a long time. Typically it needs 150 to 200 generations, but the number is different each time. It can also be more than a thousand.\n\nThen we switch off “Keep the two best boards” and try again. Now a good board can be lost, and it takes much longer.",
        "Keeping the best ones has a name: elitism. Nearly every practical program uses it.",
        "A cooking club. Each week the members combine two recipes and change something small. The two best recipes of the last week always stay in the book.",
        "What happens if you set the mutation to zero?",
        "The boards become more and more alike, and the curve stays flat. A digit that is missing in all boards can not come back.",
        "More mutation is always better, because there is more variety. If each child changes a lot, good parts are destroyed, and we have a random search.",
        "Hill climbing with restarts solves this puzzle in some milliseconds. So why do we need populations? They are useful if parts of a solution can be combined, and if we can calculate the fitness but not a direction.",
        moves=["“Next stage” four times. Let the class find the changed digits.", "“Run to a solution”. While it runs, let the class guess the number of generations.", "Set the mutation to 0 with a new population. Stop after some hundred generations.", "Switch off “Keep the two best boards” and compare."],
    ), demo="k3-genetic")

    add(*cases_slide())
    add(*truck_slide())
    add(*ga_lab_slide())

    add("Checkpoint 3.4 • Local search", quiz("Six questions on hill climbing, annealing and genetic algorithms.", CHECK_LOCAL), note(
        "Six questions on local search. Question 2 needs the formula: e to the power of delta divided by T. You do not need a calculator. It is enough to see which fraction is nearest to zero.\n\nAfter this checkpoint you can do Lab 3. There you plan an exam week with the three methods.",
        "When two algorithms compete, always ask for the number of evaluations, not only for the result.",
        "A warm-up before the match in the next hour.",
        "In question 5, why is the cube a wrong choice for local search?",
        "We know the final state already. We need the sequence of moves, so it is a problem for A* or iterative deepening.",
        "The three methods need different problems. All three need only two things: a state that can be changed and a value.",
        "Until now nobody tried to stop us. In the last part, somebody does.",
        moves=["Question 3 connects to the queens: 1 of 7 is the success rate that we measured."],
    ), demo="quiz")

    add_break(3,
        can_now=["run hill climbing and name its three traps", "explain when simulated annealing accepts a bad step", "describe selection, crossover and mutation in a genetic algorithm"],
        question="What if somebody works against me?",
        coming=["zero-sum games and game trees", "the minimax algorithm", "alpha–beta pruning", "depth limits and evaluation functions"],
        link="Until now the world only changed when the agent acted. In a game an opponent chooses every second move, so the search must assume the best reply of the other side.",
        check=("Why can an ordinary search not plan a game of tic-tac-toe?", "It assumes that the agent chooses every action. In a game the opponent chooses half of them, so minimax takes the minimum at the opponent's levels."))

    add("§3.4 Adversarial search • Games", GAMES, note(
        "In a game there is an opponent. We can decide our move, but not the answer. A plan such as “left, left, right” makes no sense, because the other one does not follow our plan. We need a strategy: an answer to every possible reply.\n\nOn the left you see the formulation. It is nearly the same as for a search problem. New is the question whose turn it is, and the path cost is replaced by the utility at the end.\n\nWe call the players MAX and MIN. MAX wants a large number, MIN a small one. They do not need two different values, because it is a zero-sum game. What one wins, the other loses.\n\nLook at the table at the bottom. Today we stay in the first field: no dice, and everything is visible. Call Break and poker are much harder, because we do not see the cards of the others.",
        "Security works like a game too. The defender chooses a protection, and the attacker looks for the weakest point of exactly this protection.",
        "Planning a walk is search. Planning a conversation in which the other person wants the opposite is a game.",
        "Is the price negotiation in a shop a zero-sum game?",
        "Only the price itself is: each rupee that I save is lost by the seller. But if the deal fails, both lose something. So the whole situation is not zero-sum.",
        "MIN is the bad player. MIN plays just as well as MAX. It only wants the other direction.",
        "First an agreement: whose number do we write at the end of the game?",
    ))

    add(*zero_sum_slide())

    add("§3.4.1 The minimax algorithm", MINIMAX, note(
        "Minimax calculates backwards. At the end of the game we know the value. One move before the end, the player simply takes the best child. Then one more move before, and so on, until we are at the top.\n\nAt a MAX node, we take the largest value of the children. At a MIN node, we take the smallest one. The program is short, because it calls itself.\n\nWhat does the result mean? It is the value that MAX can be sure of, even if the opponent plays perfectly.\n\nThe price is time. Minimax is a complete depth-first search, so it looks at b to the power of m nodes. For tic-tac-toe these are 549,946 positions, and a computer does it in less than a second. For chess it is hopeless, even with all computers in the world.",
        "The same calculation helps in negotiations and in security: choose the option whose worst result is the least bad.",
        "You give your sister the choice of the larger piece of cake, so you cut it as equally as possible. You have calculated her answer.",
        "Why do we start to calculate at the bottom and not at the top?",
        "Only the end of the game has a known value. All values above are calculated from it.",
        "MAX chooses the branch with the largest leaf. No. MIN will not let MAX reach this leaf.",
        "Let's calculate a small tree together.",
    ))

    add("§3.4.1 Simulation 12 • Minimax by hand", labsim("gametree",
        "MAX moves first, then MIN answers. <strong>Which move is best for MAX, and what is it worth?</strong> Calculate it first, then press Run. Click on a leaf to change its number.",
        {"trees": BOOKTREE, "modes": ["minimax"], "experiments": []}), note(
        "At the top is MAX with three moves: A, B and C. Under them is MIN. At the bottom are nine results.\n\nPlease calculate on paper. Start with the left MIN node: the leaves are 3, 12 and 8. MIN takes 3. The second one: 2, 4 and 6. MIN takes 2. The third one: 14, 5 and 2. MIN takes 2. So MAX can choose between 3, 2 and 2, and takes the first move with the value 3.\n\nWhy not the third move, with the beautiful 14? Because MIN will answer with the 2.\n\nNow we change a leaf. If I change the 2 on the far right into a 7, what is the best move then? The third node has now 14, 5 and 7, so its value is 5. The best move is now C.\n\nFor quick students there is a tree with four levels. Its value is 3 as well.",
        "An engineer who plans for the worst case does this calculation: not the best possible result counts, but the result that is guaranteed.",
        "A goalkeeper does not ask where the player would like to shoot, but which corner is the most dangerous one if the keeper jumps the other way.",
        "Which leaf could you change so that the best move becomes B?",
        "The 2 under B. If it becomes 5, then B has the value 4, and this is more than 3.",
        "MIN chooses the leaf that is worst for MIN. MIN chooses the smallest number, because this is the best one for MIN.",
        "You can calculate it. But how does the program do it? Let's look inside the recursion.",
        moves=["Give the class two minutes with paper, then “Step” through the tree. Beside each triangle the calculation grows, for example min(3, 12, …), and becomes min(3, 12, 8) = 3 when the node is finished.", "Read the trace panel aloud after “Run”: the four rows are the exam answer, in the order a depth-first search finishes the nodes.", "Click on the last leaf, change 2 into 7, and ask for the new move: C, value 5.", "Choose “4 levels” for quick students. The value is 3."],
    ), demo="gametree")

    add(*minimax_stack_slide())

    add_algorithm("minimax", then="Now the same algorithm on a real chess board.")
    add(*chess_minimax_slide())

    add("§3.4.1 Simulation 13 • Can you beat it?", sim("k3-ttt",
        "The computer calculates every position to the end of the game. <strong>Try to win.</strong> Then show the minimax values and find out why you can not."), note(
        "Who wants to play against the computer? You begin.\n\nWhile we play, look at the panel “The last thought of the computer”. After your first move, it looks at about 60,000 positions.\n\nNobody has won? Then we switch on the minimax values. Each free square shows the result if both sides play perfectly from there. At the beginning all nine squares show 0. So tic-tac-toe is a draw, and no first move wins.\n\nNow I play the centre. You see what the computer must do: only the four corners are 0. The edges lose. And if I begin in a corner, the only good answer is the centre.\n\nThe computer is not clever. It has simply seen the end of every game. The last panel shows how many positions it needs with and without alpha–beta.",
        "Checkers was solved in 2007 after many years of calculation: with perfect play it is a draw. For chess, nobody knows the answer.",
        "Playing against somebody who has read the last page of the book before you open it.",
        "The computer never loses. Does it also win as often as possible against a weak player?",
        "Not necessarily. If two moves are both worth 0, it does not know which one is more difficult for a human. It assumes a perfect opponent.",
        "The computer learned from its games. It did not learn anything. It calculates everything again for each move.",
        "Half a million positions is a lot for such a small game. Can we get the same answer with less work?",
        moves=["Two volunteers play. Each has one game.", "Switch on the values at the empty board: nine zeros. Click the centre and look at the values for the answer.", "Read the numbers of the last thought aloud: after one move about 60,000 positions, with alpha–beta 2,000 to 5,000."],
    ), demo="k3-ttt")

    add("§3.4.2 Alpha–beta pruning", ALPHABETA, note(
        "Imagine you choose between two restaurants. In the first one everything is fine, so you have a good offer. In the second one, the first thing you see is a rat in the kitchen. Do you read the rest of the menu? No. It does not matter how bad the soup is. The second one is already worse than the first.\n\nThis is pruning. We carry two numbers with us. Alpha is the best value that MAX has for sure. Beta is the best value that MIN has for sure. As soon as alpha is at least as large as beta, we stop at this node.\n\nThe answer is always the same as with minimax. Please write this down, because students often lose a point here.\n\nThe last table is important for practice. The order of the moves decides how much we save. With the best order, the exponent is divided by two. So in the same time the program looks twice as deep.",
        "The computer Deep Blue, which beat the chess champion Garry Kasparov in 1997, used alpha–beta on special hardware. Stockfish uses it today.",
        "In a job interview for a driver, the candidate says: “I have no licence.” You do not need the other questions any more.",
        "At a MIN node, the first child has the value 2, and alpha is 3. Why can we stop?",
        "MIN will get 2 or less here. But MAX has already a move with 3 and will never come to this node.",
        "Pruning means that the result is a bit less exact. The value at the root is exactly the same. Only inner nodes may have a bound and not their true value.",
        "We run it on the tree that we know already.",
        moves=["Tell the story of the restaurant before you show the formula.", "Write α = 3 on the board and let the class decide at the second node after the leaf 2."],
    ))

    add("§3.4.2 Simulation 14 • Cut the tree", labsim("gametree",
        "The same tree, now with α and β. <strong>Which leaves can be skipped?</strong> Then order the moves, best first or worst first, and count again.",
        {"trees": BOOKTREE, "modes": ["alphabeta", "minimax"], "experiments": []}), note(
        "Our tree again: 3, 12, 8, then 2, 4, 6, then 14, 5, 2. We go from left to right.\n\nThe first node gives 3, so alpha at the root is 3. Now the second node. Its first leaf is 2. MIN has already 2, and MAX has already 3. So we cut: the leaves 4 and 6 are never looked at. The third node: 14 is larger than 3, so we must go on. 5 is larger too. 2 is smaller, but it was the last leaf, so there is nothing left to save.\n\nWe looked at 7 of 9 leaves. Now press “Best moves first”. Only 5 of 9 are left. With “Worst moves first” it is all nine.\n\nThe tree with four levels shows the effect better. There it looks at 8 of 16 leaves.",
        "Chess programs store good moves from the last search and try them first. It is cheap, and it makes the search much deeper.",
        "Look for a mistake in a contract. If you read the most suspicious page first, you are finished sooner.",
        "What would happen if the leaves of the third node had the order 2, 5, 14?",
        "The first leaf 2 is smaller than 3, so 5 and 14 are cut. Then we look at only 5 leaves.",
        "Alpha–beta cuts bad branches. It cuts branches that can not change the decision. A branch that is cut can contain very good leaves, as long as the opponent will not allow them.",
        "Now a deeper tree, where α and β travel down more than one level.",
        moves=["“Step” to the first cut. Let a student explain it with alpha and beta.", "“Run”, and read the leaves: 7 of 9. Then Minimax: 9 of 9, and the same move and value.", "“Best moves first”, then “Worst moves first”, and compare the table.", "“4 levels”: 8 of 16 leaves, value 3."],
    ), demo="gametree")

    add(*ab_stack_slide())

    add_algorithm("alphabeta", then="Now the same cuts on the chess board.")
    add(*chess_alphabeta_slide())

    add("§3.4 Depth limit and evaluation • Games that are too large", LIMIT, note(
        "A chess program can not reach the end of the game. So we make two changes. Instead of “Is the game over?” we ask “Is it deep enough?” And instead of “Who has won?” we ask “Who stands better?”\n\nThe second question needs an evaluation function. We look at some features of the position, give each one a weight, and add them up. In chess, a queen is worth 9 and a pawn 1. In our game with tigers and goats, an eaten goat is worth 100 points, and a trapped tiger costs 40.\n\nYou know this idea. It is a heuristic again. It guesses the value of a state without a complete search.\n\nThere is a danger: the horizon effect. If the disaster comes one move after the limit, the program does not see it. So good programs search further if the position is not quiet, for example in the middle of an exchange of pieces.",
        "A bank decides about a loan with a sum of weighted features too. The weights are important, and people should be able to check them.",
        "A doctor can not see the future of a patient. But some values, such as blood pressure and temperature, give a good estimate.",
        "Which weight would you change to make the tigers more careful?",
        "Give trapped tigers a larger penalty. Then the tigers keep more free space and hunt less.",
        "With a perfect evaluation function we need a very deep search. If it were perfect, depth 1 would be enough. Search repairs the mistakes of the evaluation.",
        "Let's use all of this in a game from Nepal.",
    ))

    add("§3.4 Simulation 15 • Bagh-Chal", sim("k3-bagh",
        "Four tigers hunt twenty goats. Tigers win when they have eaten <strong>five goats</strong>. Goats win when <strong>no tiger can move</strong>. Choose a side, or let two programs play."), note(
        "Bagh-Chal is a traditional game from Nepal. Who knows the rules? Four tigers start in the corners. The goats are placed one after the other, and only then they may move. A tiger eats a goat by jumping over it to a free point.\n\nThe program uses everything from this hour: minimax, alpha–beta, a depth limit and an evaluation function.\n\nNow an experiment. The computer plays against itself. First the tigers think three moves ahead, and the goats only one. The tigers win nearly always. Now the other way: tigers one, goats three. Now the goats win more often. The evaluation function is the same in both cases. Only the depth is different.\n\nLook at the panel with the positions. At depth 4 it looks at some thousand positions with alpha–beta. Without it, there would be many times more.",
        "In our test, we let the programs play 20 games. With depth 3 against 1, the tigers won all 20. With 1 against 3, the goats won 11, the tigers 6, and 3 were draws.",
        "A player who thinks three moves ahead against a player who only thinks about the next move.",
        "Why are goats more difficult to play than tigers, for a person and for a program?",
        "The plan of the goats needs many moves: slowly close the space. A tiger wins something in one jump. A short search sees the jump, but not the slow plan.",
        "The deeper search always wins. With equal strength, the evaluation function and chance decide, and many games end in a draw.",
        "The last checkpoint, and after it Lab 4, where you write this program yourself.",
        moves=["“You play the goats”: play some moves with the class, and explain the jump when it happens.", "“Computer against computer” with tigers 3 and goats 1. Then 1 and 3. Let the class bet.", "Point at the number of positions, and compare it with the number without alpha–beta.", "Depth 5 can take a moment. Start with 3."],
    ), demo="k3-bagh")

    add("Checkpoint 3.5 • Games", quiz("Six questions on minimax, alpha–beta and evaluation.", CHECK_GAMES), note(
        "Six questions on the last part. For question 2, draw the small tree. Do not look for the largest leaf. Ask first what MIN will do.\n\nQuestion 4 is a good question for programmers. If two methods must give the same result, you can use one to test the other. You will do this in the lab.",
        "Testing a fast new function against the slow old one is a normal technique in software projects.",
        "Check the sum of a long bill twice, once from the top and once from the bottom.",
        "Why is 9 in question 2 a trap?",
        "It is the largest leaf, but it is beside a 2. MIN takes the 2, so this move is the worst of the three.",
        "If alpha and beta are equal, we must go on. We can stop: the node can not give a better result than the one that we have.",
        "We know many algorithms now. Which one do we take?",
        moves=["Draw the tree of question 2 on the board after the vote."],
    ), demo="quiz")

    add_break(4,
        can_now=["compute minimax values in a game tree", "cut branches with alpha–beta and say which leaves are skipped", "explain why large games need a depth limit and an evaluation function"],
        question="Which search fits which problem, and how do I prove that I can use them?",
        coming=["a decision table for all algorithms", "where search is used today", "the four labs", "the mixed chapter assessment and review questions"],
        link="All five sections answered one question: in which order do I try things? The wrap-up puts the answers side by side so that you can choose.",
        check=("Name the search you would choose for: the shortest route on a map with distances; a timetable that only needs to be good; a move in chess.", "A* with the straight-line distance; local search (hill climbing, annealing or a genetic algorithm); minimax with alpha–beta and a depth limit."),
        next_title="Wrap-up: choosing a search, labs and assessment")

    add("Which algorithm when? • A decision table", CHOOSE, note(
        "Start at the top. Is there an opponent? Then we need minimax. Does only the result count? Then local search. If we need the way, and it must be the cheapest, we use A* if there is an admissible estimate, and lowest cost first if there is none. And so on.\n\nThe order of the questions is important. Many students start with the algorithm that they like best. Start with the problem.\n\nThe last line is a serious advice. Take the simplest method first. Measure it. If it solves the problem in one second, you are finished.",
        "In software projects, the same rule holds for databases and frameworks: first the requirement, then the tool.",
        "A doctor asks for the symptoms before choosing a medicine.",
        "Which row fits a Sudoku?",
        "We need only the result, and all solutions have the same depth. Depth-first search with backtracking is the usual answer. Local search works too, but without a guarantee.",
        "The last algorithm in the book is the best one. A* is useless for a timetable, and a genetic algorithm is a bad route planner.",
        "Where do these algorithms work today?",
        moves=["Read the problems from the route slide that the class chose in the first hour, and find the right row for each."],
    ))

    add("In practice • Who searches today?", SYSTEMS, note(
        "Some examples from practice. Route planners prepare the map in advance, so that the search is very short when you ask. Games use A* for their characters. Social networks use breadth-first search. Timetable programs use local search. Chip designers have used simulated annealing since the eighties. And NASA has flown an antenna that was found by an evolutionary algorithm.\n\nNone of these programs looks like a robot with a face. Search is a quiet technology.\n\nPlease read the box at the bottom. The search gives the best answer to the question that was written down. If somebody forgets an important cost, the program will not notice. As engineers we are responsible for the question, not only for the answer.",
        "A route that is three minutes faster can lead thousands of cars past a school. The algorithm is correct. The cost function is incomplete.",
        "The wish from a fairy tale: you get exactly what you said, not what you meant.",
        "Which cost would you add to a route planner for ambulances in Kathmandu?",
        "The width of the road, the traffic at this hour, road works, and perhaps the quality of the surface for an injured person.",
        "The computer has calculated it, so it is fair. It is optimal for a cost function that a person wrote.",
        "Now it is your turn: four labs.",
    ))

    add("The four labs • What to expect", LABS, note(
        "There are four labs. Each one needs a notebook and a tools file in the same folder. If the tools file is missing, nothing works, so please check this first.\n\nIn Lab 1 you write the queue and the stack. In Lab 2 you write A*, and then you break it on purpose. In Lab 3 you plan an exam week, first by hand and then with three algorithms. In Lab 4 you write a program that never loses at tic-tac-toe, and then a team for Bagh-Chal.\n\nIn each part you first observe, then you write a prediction, then you experiment, and then you explain. A wrong prediction with a good explanation gets full marks. A correct number without a reason does not.",
        "Professional teams write down what they expect from a change before they measure it. Otherwise everybody says afterwards that it was clear.",
        "A cook tastes the soup before adding salt, not only after.",
        "Why do we ask for the prediction before the experiment?",
        "Because after it, everybody believes that they knew the answer. The difference between prediction and result is the place where we learn.",
        "I can copy the solution and still learn it. You learn it when your own loop runs for ever and you find out why.",
        "One last test on the whole chapter.",
        moves=["Show the folder labs/03_Problem_Solving_and_Search and the two files of a lab.", "For the lecturer: model answers and expected results are in the folder lab_solutions/03_Problem_Solving_and_Search. Do not project this folder."],
    ))

    add("Chapter assessment • Mixed checkpoint", quiz("Ten questions on the whole chapter. Aim for at least 8 of 10.", FINAL), note(
        "Ten questions on all eight hours. Take about twelve minutes. Use paper for questions 2 and 9.\n\nIf you have eight or more, you are ready for the review questions. With less, write down the numbers that you missed and go back to the simulation of this section.",
        "Before a release, a team tests all parts together, because some mistakes only appear then.",
        "The last practice match before the real one.",
        "Which question would you use in the exam, and why?",
        "Questions that need a calculation or a reason are better than a definition, for example 2, 5 and 9.",
        "With a good score I can skip the review questions. Recognising an answer is easier than writing a trace or a proof.",
        "Review questions and reading for home.",
        moves=["After the test, ask for the two questions with the most mistakes and solve them on the board."],
    ), demo="quiz")

    add("Review questions and further reading", REVIEW, note(
        "These questions have the style of the exam. Do not only read them. Write at least one trace and the proof for A* by hand.\n\nSome help for question 2: fill the small jug, pour it into the big one, fill the small one again and pour until the big one is full. Then 2 litres are left in the small one. Empty the big one and pour the 2 litres over. For question 5: breadth-first visits 1 + 3 + 9 + 27 + 81 = 121 nodes, and iterative deepening 5 + 12 + 27 + 54 + 81 = 179.\n\nQuestion 11: the three MIN nodes give 5, 4 and 3. Two nodes are cut early.",
        "Keep your notes about heuristics. In Chapter 6, the error of a network takes the place of the height of the mountain.",
        "A map of the chapter for the evening before the exam.",
        "Which question would you like to solve together now?",
        "Choose question 5 or 11 if nobody answers. Both have a clear result that students can check.",
        "Reading the answers is enough. The exam asks you to produce an answer, so practise exactly this.",
        "In Chapter 4, the robot gets facts and rules, and it finds out things that nobody told it.",
        moves=["Solution for question 11: move A is worth 5. At the second node the first leaf 4 is smaller than 5, so 9 and 8 are cut. At the third node the 3 is smaller, so 2 and 1 are cut. Alpha–beta looks at 5 of 9 leaves."],
    ))
    return s
