"""Chapter 3, §3.2.2.1: heuristics in two simple slides.

Slide 1: what a guess is, admissible and consistent, with one small map.
Slide 2: guesses for the 8-puzzle, worked on one easy board.

Board 1 2 3 / 4 8 _ / 7 6 5 was checked with a program: the best solution has
5 moves (5 up, 6 right, 8 down, 5 left, 6 up), h1 = 3 and h2 = 1 + 2 + 2 = 5.
"""

from chapter2_deck import note
from chapter3_algorithms import GREEN, INK, ORANGE, RED, _svg, _t

BOARD = [1, 2, 3, 4, 8, 0, 7, 6, 5]
GOAL_BOARD = [1, 2, 3, 4, 5, 6, 7, 8, 0]


def _steps_home(cells):
    out = {}
    for i, v in enumerate(cells):
        if v:
            home = v - 1
            out[i] = abs(i // 3 - home // 3) + abs(i % 3 - home % 3)
    return out


def _board(x, y, tile, cells, wrong=(), badges=None):
    out = [f'<rect x="{x - 6}" y="{y - 6}" width="{tile * 3 + 12}" height="{tile * 3 + 12}" rx="15" fill="#5b4632"/>']
    for i, v in enumerate(cells):
        cx, cy = x + (i % 3) * tile, y + (i // 3) * tile
        if v == 0:
            out.append(f'<rect x="{cx + 2}" y="{cy + 2}" width="{tile - 4}" height="{tile - 4}" rx="10" fill="#3d2f22"/>')
            continue
        bad = i in wrong
        fill, stroke, ink = ("#fde3dc", RED, RED) if bad else ("#f7e8c6", "#c9a66b", "#4a3520")
        out.append(f'<rect x="{cx + 2}" y="{cy + 2}" width="{tile - 4}" height="{tile - 4}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="{3 if bad else 1.5}"/>')
        out.append(_t(cx + tile / 2, cy + tile * 0.66, str(v), "h", f"font-size:{tile * 0.48:.0f}px;fill:{ink};"))
        if badges and i in badges:
            bx, by = cx + tile - 12, cy + 12
            out.append(f'<circle cx="{bx}" cy="{by}" r="12" fill="{ORANGE}"/>')
            out.append(_t(bx, by + 5, str(badges[i]), "", "font-size:14px;font-weight:800;fill:#fff;"))
    return "".join(out)


def _map_figure():
    a, b = (190, 110), (770, 110)
    out = [
        '<defs><pattern id="k3hgrass" width="18" height="18" patternUnits="userSpaceOnUse">'
        '<circle cx="4" cy="4" r="1.6" fill="#cfe5c4"/></pattern></defs>',
        '<rect x="0" y="0" width="960" height="320" rx="18" fill="#f3f9ef"/>',
        '<rect x="0" y="0" width="960" height="320" rx="18" fill="url(#k3hgrass)"/>',
        # the hill that the road must go around
        '<path d="M400 205 L480 135 L560 205 Z" fill="#b9a27f"/><path d="M458 154 L480 135 L502 154 Z" fill="#fff"/>',
        # the real road, long and winding
        f'<path d="M{a[0]} {a[1]} C 200 250, 330 250, 400 240 S 560 270, 640 235 S 760 230, {b[0]} {b[1]}" '
        f'fill="none" stroke="{ORANGE}" stroke-width="7" stroke-linecap="round"/>',
        # the straight line: the guess
        f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{GREEN}" stroke-width="4" stroke-dasharray="10 8"/>',
    ]
    out.append(f'<rect x="250" y="40" width="460" height="34" rx="17" fill="#fff" stroke="{GREEN}" stroke-width="2"/>')
    out.append(_t(480, 63, "guess h(n) = 3 km: the straight line, as a bird flies", "", f"font-size:16px;font-weight:700;fill:{GREEN};"))
    out.append(f'<rect x="300" y="272" width="360" height="34" rx="17" fill="#fff" stroke="{ORANGE}" stroke-width="2"/>')
    out.append(_t(480, 295, "true cost = 5 km: the real road", "", f"font-size:16px;font-weight:700;fill:{ORANGE};"))
    for (x, y), label, sub, fill in [(a, "n", "you are here", "#dbe9f7"), (b, "G", "goal", "#bfe8cf")]:
        out.append(f'<circle cx="{x}" cy="{y}" r="28" fill="{fill}" stroke="{INK}" stroke-width="3"/>')
        out.append(_t(x, y + 8, label, "h", "font-size:22px;"))
        out.append(_t(x - 40, y + 6, sub, "s", anchor="end") if label == "n" else _t(x + 40, y + 6, sub, "s", anchor="start"))
    return _svg(960, 320, "A straight line of 3 km from n to the goal, and a winding road of 5 km", "".join(out))


def _puzzle_figure():
    tile = 70
    steps = _steps_home(BOARD)
    wrong = [i for i, v in enumerate(BOARD) if v and steps[i] > 0]
    out = [_t(185, 30, "NOW", "h", "letter-spacing:2px;font-size:16px;"),
           _t(775, 30, "GOAL", "h", "letter-spacing:2px;font-size:16px;"),
           _board(80, 50, tile, BOARD, wrong, {i: steps[i] for i in wrong}),
           _board(670, 50, tile, GOAL_BOARD)]
    # the middle: what each guess says
    out.append('<defs><marker id="k3harr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">'
               f'<path d="M0 0L10 5L0 10Z" fill="{INK}"/></marker></defs>')
    out.append(f'<line x1="330" y1="155" x2="640" y2="155" stroke="{INK}" stroke-width="3" marker-end="url(#k3harr)"/>')
    out.append(_t(485, 140, "real game: 5 moves", "h", "font-size:17px;"))
    rows = [(f"h₁ = 3", "red tiles: 3 tiles are wrong", RED), (f"h₂ = 1 + 2 + 2 = 5", "orange numbers: steps home", ORANGE)]
    for k, (big, small, colour) in enumerate(rows):
        y = 195 + k * 52
        out.append(_t(485, y, big, "", f"font-size:18px;font-weight:800;fill:{colour};"))
        out.append(_t(485, y + 20, small, "s"))
    return _svg(960, 310, "The board 1 2 3, 4 8 gap, 7 6 5 next to the goal board. Tiles 8, 6 and 5 are wrong; they need 1, 2 and 2 steps", "".join(out))


def guess_slide():
    body = f"""
<p class="c2-lead">Greedy and A* both use a <strong>heuristic</strong> h(n): a <strong>guess</strong> of how much is still left from n to the goal. A* finds the best way only if this guess is good. So what is a good guess?</p>
{_map_figure()}
<div class="c2-split">
<div>
<h3>Four guesses for the same place (true cost 5 km)</h3>
<div class="table-wrap k3-fit"><table class="k3-roomy">
<thead><tr><th>Guess h(n)</th><th>Too large?</th><th>Admissible?</th></tr></thead>
<tbody>
<tr><td>0 km</td><td>no</td><td class="c2-good">yes, but it knows nothing</td></tr>
<tr><td>3 km (straight line)</td><td>no</td><td class="c2-good">yes, a good guess</td></tr>
<tr><td>5 km</td><td>no</td><td class="c2-good">yes, perfect</td></tr>
<tr><td>7 km</td><td>yes</td><td class="c2-bad">no</td></tr>
</tbody></table></div>
</div>
<div>
<div class="c2-callout tip"><strong>Admissible = never too large.</strong> h(n) ≤ true cost from n to the goal. The guess is an optimist. A straight line is admissible, because no road is shorter than a straight line.</div>
<div class="c2-callout"><strong>Consistent = it does not drop too fast.</strong> Road A → B costs 2, and h(A) = 4.<br>
h(B) = 3: is 4 ≤ 2 + 3? <span class="c2-good">Yes, consistent.</span><br>
h(B) = 1: is 4 ≤ 2 + 1? <span class="c2-bad">No.</span> The guess fell by 3 on a road of 2.<br>
Rule: h(A) ≤ cost(A, B) + h(B). A consistent guess is always admissible too.</div>
</div>
</div>
"""
    notes = note(
        "We have used h in greedy search and in A*. Now we look at the guess itself. A heuristic is just a guess. Standing at n, we ask: how much is still left to the goal? A* was sure of the best way only because the guess was never too large.\n\nLook at the map. We are at n. A bird would fly 3 km. The real road goes around the hill and is 5 km. The 3 km is our guess, h of n. It is easy to calculate, because we only need the straight line.\n\nNow the table. Four people guess for the same place, where the true answer is 5. Zero is never too large, so it is admissible, but it does not help. Three is a good guess. Five is perfect. Seven is too large, so it is not admissible. That is the whole idea: admissible means never too large. The guess is an optimist.\n\nConsistent is a little stronger. When we walk one road, the guess may go down, but not by more than the road costs. Go through the two lines with the numbers.",
        "A delivery app first shows “at least 20 minutes”, calculated from the straight distance and the top speed. The real time is never shorter than that.",
        "You ask how long a mountain walk takes. An optimist says the time without any rest. The real time is never shorter.",
        "Is the guess “the road distance plus 1 km” admissible for this map?",
        "No. At n it says 6, but the true cost is 5. It is too large.",
        "“The best guess is the one nearest to the true cost, even if it is sometimes too large.” No: a guess that is sometimes too large can make A* miss the best way.",
        "Where do such numbers come from? A recipe, on a small map.",
        moves=["Cover the road with your hand and ask: how far is the goal? Students answer with the straight line.",
               "Write on the board: admissible means h(n) ≤ true cost."],
    )
    return "§3.2.2.1 Heuristics • A good guess", body, notes


def puzzle_slide():
    body = f"""
<p class="c2-lead">For the 8-puzzle there is no map. Trick: <strong>make the game easier</strong>, then count. The easy game never needs more moves than the real one, so the count is never too large.</p>
{_puzzle_figure()}
<div class="c2-split">
<div>
<h3>Count it yourself</h3>
<div class="table-wrap k3-fit"><table class="k3-roomy">
<thead><tr><th>Tile</th><th>In the right place?</th><th>Steps home</th></tr></thead>
<tbody>
<tr><td>1, 2, 3, 4, 7</td><td class="c2-good">yes</td><td>0</td></tr>
<tr><td>8</td><td class="c2-bad">no</td><td>1 (down)</td></tr>
<tr><td>6</td><td class="c2-bad">no</td><td>2 (up, right)</td></tr>
<tr><td>5</td><td class="c2-bad">no</td><td>2 (up, left)</td></tr>
<tr><td><strong>Total</strong></td><td><strong>h₁ = 3</strong></td><td><strong>h₂ = 5</strong></td></tr>
</tbody></table></div>
</div>
<div>
<h3>Which rule did we drop?</h3>
<div class="table-wrap k3-fit"><table class="k3-roomy">
<thead><tr><th>Game</th><th>Rule</th><th>Here</th></tr></thead>
<tbody>
<tr><td>Real game</td><td>A tile slides one square, only into the gap.</td><td>5 moves</td></tr>
<tr><td><strong>h₂</strong>, steps home</td><td>Forget the gap. Tiles may slide over each other.</td><td>5</td></tr>
<tr><td><strong>h₁</strong>, wrong tiles</td><td>A wrong tile jumps home in one move.</td><td>3</td></tr>
</tbody></table></div>
</div>
</div>
<div class="c2-split">
<div class="c2-callout tip"><strong>Bigger is better, if it stays admissible.</strong> Here 3 ≤ 5 ≤ 5. h₂ is never smaller than h₁ (h₂ <em>dominates</em> h₁), so it is closer to the truth and A* visits fewer boards. Have two guesses? Take the larger: max(h₁, h₂).</div>
<div class="c2-callout warn"><strong>The guess must be quick.</strong> Counting tiles is fast. A guess that takes as long as the search itself wins nothing.</div>
</div>
"""
    notes = note(
        "For the puzzle we have no map and no straight line. So we use a trick: we make the game easier, and we count the moves in the easy game.\n\nLook at the board on the left. Tiles 1, 2, 3, 4 and 7 are already at home. Three tiles are wrong: 8, 6 and 5. They are red.\n\nEasiest game: a wrong tile may jump home in one move. Then we need 3 moves. This is h1, the number of wrong tiles.\n\nA bit harder: tiles slide one square at a time, but they may pass over each other. Tile 8 needs 1 step, tile 6 needs 2, tile 5 needs 2. Together 5. This is h2. These are the orange numbers.\n\nThe real game needs 5 moves. Both guesses are never too large, because an easier game can never need more moves. And h2 is closer to the truth. A guess that is closer to the truth, and still never too large, saves work for A*.",
        "Before a trip, Google Maps shows a time from the speed limits. The real trip with traffic lights and jams takes longer, never shorter.",
        "Getting home in a crowd. If people could walk through each other, it would be quick. The real walk is never quicker than that.",
        "Here h2 = 5 and the real game also needs 5 moves. Will h2 always be exact?",
        "No. On harder boards the tiles block each other. For the hard board in the next simulation, h2 says 14, but 20 moves are needed. 14 is still not too large, so it is admissible.",
        "“h1 is the better guess, because it is smaller and so safer.” Both are safe. The larger one, h2, knows more and A* visits fewer boards.",
        "What is a better guess worth? We measure it with the puzzle.",
        moves=["Let the students count h₁ and h₂ for the board before you show the table.",
               "Show the 5 real moves on the board: 5 up, 6 right, 8 down, 5 left, 6 up."],
    )
    return "§3.2.2.1 Heuristics • Guesses for the 8-puzzle", body, notes
