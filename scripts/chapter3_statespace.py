"""Chapter 3, §3.1.5: two picture slides for state, action, transition model and state space."""

from chapter2_deck import note
from chapter3_algorithms import BLUE, GREEN, INK, ORANGE, _svg, _t

PURPLE = "#7b4fc9"
ACTION_COLOUR = {"Up": BLUE, "Down": ORANGE, "Left": GREEN, "Right": PURPLE}
MOVE = {"Up": (0, -1), "Down": (0, 1), "Left": (-1, 0), "Right": (1, 0)}


def _markers(prefix, colours):
    marks = "".join(
        f'<marker id="{prefix}{i}" viewBox="0 0 10 10" refX="8" refY="5" markerUnits="userSpaceOnUse" markerWidth="18" markerHeight="18" orient="auto-start-reverse">'
        f'<path d="M0 0L10 5L0 10Z" fill="{c}"/></marker>' for i, c in enumerate(colours))
    return f"<defs>{marks}</defs>"


def _board(x, y, tile, cells, moved=None, colour=INK):
    """An 8-puzzle board. cells: 9 numbers, 0 is the gap. moved: index of a tile to highlight."""
    out = [f'<rect x="{x - 6}" y="{y - 6}" width="{tile * 3 + 12}" height="{tile * 3 + 12}" rx="{tile * 0.22:.0f}" fill="#5b4632"/>']
    for i, v in enumerate(cells):
        cx, cy = x + (i % 3) * tile, y + (i // 3) * tile
        if v == 0:
            out.append(f'<rect x="{cx + 2}" y="{cy + 2}" width="{tile - 4}" height="{tile - 4}" rx="{tile * 0.14:.0f}" fill="#3d2f22"/>')
            continue
        hit = i == moved
        fill = colour + "26" if hit else "#f7e8c6"
        stroke = colour if hit else "#c9a66b"
        out.append(f'<rect x="{cx + 2}" y="{cy + 2}" width="{tile - 4}" height="{tile - 4}" rx="{tile * 0.14:.0f}" fill="#fffaf0"/>')
        out.append(f'<rect x="{cx + 2}" y="{cy + 2}" width="{tile - 4}" height="{tile - 4}" rx="{tile * 0.14:.0f}" fill="{fill}" stroke="{stroke}" stroke-width="{3 if hit else 1.5}"/>')
        out.append(_t(cx + tile / 2, cy + tile * 0.66, str(v), "h", f"font-size:{tile * 0.48:.0f}px;fill:{colour if hit else '#4a3520'};"))
    return "".join(out)


def _result(cells, action):
    g = cells.index(0)
    dx, dy = MOVE[action]
    t = g + dx + 3 * dy
    new = list(cells)
    new[g], new[t] = new[t], new[g]
    return new, g  # the tile that moved now stands where the gap was


def transition_slide():
    s = [7, 2, 4, 5, 0, 6, 8, 3, 1]
    actions = ["Up", "Down", "Left", "Right"]
    out = [_markers("k3sa", [ACTION_COLOUR[a] for a in actions])]
    top = 46
    # headers
    for x, n, text in [(136, "1", "STATE  s"), (440, "2", "ACTION  a"), (790, "3", "TRANSITION  s′ = Result(s, a)")]:
        out.append(f'<circle cx="{x - len(text) * 5.4 - 18:g}" cy="20" r="13" fill="{INK}"/>')
        out.append(_t(x - len(text) * 5.4 - 18, 25, n, "", "font-size:14px;font-weight:800;fill:#fff;"))
        out.append(_t(x, 26, text, "h", "letter-spacing:1px;font-size:16px;"))
    # the state
    tile = 64
    bx, by = 40, top + 90
    out.append(_board(bx, by, tile, s))
    gx, gy = bx + tile * 1.5, by + tile * 1.5
    for a in actions:
        dx, dy = MOVE[a]
        out.append(f'<line x1="{gx}" y1="{gy}" x2="{gx + dx * 24}" y2="{gy + dy * 24}" stroke="{ACTION_COLOUR[a]}" stroke-width="5" stroke-linecap="round" marker-end="url(#k3sa{actions.index(a)})"/>')
    out.append(_t(136, by + 3 * tile + 38, "Actions(s) = {Up, Down, Left, Right}", "s", "font-weight:700;fill:#21374e;"))
    out.append(_t(136, by + 3 * tile + 60, "the gap can move four ways", "s"))
    # the four results
    ctile = 30
    for k, a in enumerate(actions):
        cy = top + 4 + k * 104
        colour = ACTION_COLOUR[a]
        yt = cy + ctile * 1.5
        x0, y0 = bx + 3 * tile + 14, gy
        x1 = 626
        out.append(f'<path d="M{x0} {y0}C{x0 + 150} {y0} {x1 - 140} {yt} {x1} {yt}" fill="none" stroke="{colour}" stroke-width="4" marker-end="url(#k3sa{k})"/>')
        mx = (x0 + 3 * (x0 + 150) + 3 * (x1 - 140) + x1) / 8
        my = (y0 + 3 * y0 + 3 * yt + yt) / 8
        out.append(f'<rect x="{mx - 38:g}" y="{my - 16:g}" width="76" height="30" rx="15" fill="{colour}"/>')
        out.append(_t(mx, my + 5, a, "", "font-weight:800;fill:#fff;"))
        new, moved = _result(s, a)
        out.append(_board(642, cy, ctile, new, moved, colour))
        out.append(_t(752, yt - 4, f"Result(s, {a})", "h l", f"fill:{colour};font-size:17px;"))
        out.append(_t(752, yt + 18, f"tile {s[s.index(0) + MOVE[a][0] + 3 * MOVE[a][1]]} slid into the gap", "s l"))
    fig = _svg(980, 470, "An 8-puzzle board in the middle of a game is the state s. The gap in the centre can move up, down, left or right. Four coloured arrows lead to the four boards that these actions create.", "".join(out))
    body = (
        '<p class="c2-lead">Three words carry every search problem. Here they are on one 8-puzzle board: '
        'a <strong>state</strong>, the <strong>actions</strong> that are possible in it, and the <strong>transition model</strong> that says where each action leads.</p>'
        + fig +
        '<div class="c2-cards k3-three">'
        '<div class="c2-card"><span class="c2-kicker">State s</span><h4>A snapshot</h4><p>Everything the search must know about one moment, and nothing more. Here: where the 8 tiles and the gap are.</p></div>'
        '<div class="c2-card"><span class="c2-kicker">Actions(s)</span><h4>What is possible here</h4><p>The list depends on the state. A gap in the centre has 4 actions, a gap at an edge 3, a gap in a corner only 2.</p></div>'
        '<div class="c2-card"><span class="c2-kicker">Result(s, a)</span><h4>Where it leads</h4><p>The state after action a. The agent uses this model to try actions in its head, without touching the real board.</p></div>'
        '</div>'
        '<div class="c2-callout tip"><strong>Each arrow is one transition:</strong> s —a→ s′. Repeat this for the new boards, and the arrows grow into a graph: the <strong>state space</strong>.</div>'
    )
    return ("§3.1.5 State, action, transition • One step up close", body, note(
        "Let's make the three most important words of the table visible.\n\nOn the left is one state: a board in the middle of a game. A state is a snapshot. It says where every tile is, and nothing else, not the colour of the board, not who is playing.\n\nIn the middle are the actions. The gap is in the centre, so four actions are possible: the gap can move up, down, left or right. If the gap were in a corner, only two would be possible. So the actions depend on the state. We write Actions of s.\n\nOn the right is the transition model. For each action it tells us the new state. Result of s and Up is the board at the top: the 2 slid down into the gap. The coloured tile in each small board is the tile that moved.\n\nPlease notice: the agent has not touched anything yet. It only asked the model: what would happen if? This is exactly what search does, thousands of times.",
        "A navigation app has the same three parts: the state is your position, the actions are the roads at this crossing, and the map tells where each road ends.",
        "A chess player thinks: if I move the knight here, the board looks like this. The board in the head is the result of the transition model.",
        "How many actions does the board on the top right, Result(s, Up), have?",
        "Three. The gap is now in the middle of the top edge, so it can move down, left or right.",
        "An action is the same as a state. An action is an arrow between two states. The same action, Up, leads to different boards from different states.",
        "Now we draw all states and all arrows of a small world at once.",
        moves=["Hold up a real or paper 8-puzzle and slide one tile. Ask: which word of the table did I just use?"],
    ))


# ---------------------------------------------------------------- vacuum world
# A state: (robot in room 0 or 1, dirt in room 0, dirt in room 1)
COLUMNS = [(True, True), (True, False), (False, True), (False, False)]
COLUMN_NAME = ["both rooms dirty", "only left dirty", "only right dirty", "both clean"]
CARD_W, CARD_H = 180, 96
RW = 78
COL_X = [30, 270, 510, 750]
ROW_Y = [92, 292]


def _room_card(x, y, robot, dirt, kind):
    stroke = {"start": "#e4572e", "goal": GREEN, "path": GREEN, "": "#c5d4e0"}[kind]
    width = 4 if kind else 2
    out = [f'<rect x="{x}" y="{y}" width="{CARD_W}" height="{CARD_H}" rx="14" fill="#fff" stroke="{stroke}" stroke-width="{width}"/>']
    for r in (0, 1):
        rx, ry, rw, rh = x + 10 + r * (RW + 4), y + 10, RW, 76
        out.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" rx="8" fill="{"#e9dcc4" if dirt[r] else "#e3f1f4"}"/>')
        out.append(f'<path d="M{rx} {ry + rh * 0.5}H{rx + rw}M{rx + rw * 0.5} {ry}V{ry + rh}" stroke="#ffffff" stroke-width="1.5" opacity=".7"/>')
        if dirt[r]:
            for dx, dy, s in [(18, 56, 8), (30, 62, 5), (62, 22, 7), (70, 32, 4), (50, 58, 5)]:
                out.append(f'<ellipse cx="{rx + dx}" cy="{ry + dy}" rx="{s + 2}" ry="{s}" fill="#8a6a42"/>')
        else:
            out.append(f'<path d="M{rx + 66} {ry + 14}l3 7 7 3-7 3-3 7-3-7-7-3 7-3z" fill="#7cc6d6"/>')
    # the robot
    cx, cy = x + 10 + robot * (RW + 4) + RW / 2, y + 50
    out.append(f'<ellipse cx="{cx}" cy="{cy + 19}" rx="21" ry="5" fill="#13243a" opacity=".22"/>')
    out.append(f'<circle cx="{cx}" cy="{cy}" r="21" fill="#27365a"/><circle cx="{cx}" cy="{cy}" r="15" fill="#3d5a8c"/>')
    out.append(f'<circle cx="{cx - 5}" cy="{cy - 3}" r="3.2" fill="#fff"/><circle cx="{cx + 5}" cy="{cy - 3}" r="3.2" fill="#fff"/>')
    out.append(f'<path d="M{cx - 6} {cy + 6}q6 5 12 0" stroke="#fff" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    out.append(f'<circle cx="{cx}" cy="{cy - 21}" r="4" fill="#f2b632"/>')
    return "".join(out)


def vacuum_slide():
    out = [_markers("k3vw", ["#9fb3c4", ORANGE, BLUE, GREEN])]
    path = {(0, 0), (0, 2), (1, 2), (1, 3)}  # (row, column) on the solution
    for row in (0, 1):
        for col, dirt in enumerate(COLUMNS):
            kind = "start" if (row, col) == (0, 0) else ("goal" if col == 3 else ("path" if (row, col) in path else ""))
            out.append(_room_card(COL_X[col], ROW_Y[row], row, dirt, kind))

    def chip(x, y, text, colour):
        return (f'<rect x="{x - 15:g}" y="{y - 14:g}" width="30" height="28" rx="14" fill="{colour}"/>'
                + _t(x, y + 6, text, "", "font-weight:800;fill:#fff;font-size:16px;"))

    def colour_of(edge, base):
        return GREEN if edge in solution else base

    solution = {("S", 0, 0), ("R", 2), ("S", 1, 2)}
    # Right (down) and Left (up) between the rows, in every column
    for col in range(4):
        cx = COL_X[col] + CARD_W / 2
        on = ("R", col) in solution
        c = GREEN if on else BLUE
        m = 3 if on else 2
        out.append(f'<line x1="{cx - 24}" y1="{ROW_Y[0] + CARD_H + 8}" x2="{cx - 24}" y2="{ROW_Y[1] - 10}" stroke="{c}" stroke-width="{5 if on else 3.5}" marker-end="url(#k3vw{m})"/>')
        out.append(chip(cx - 24, (ROW_Y[0] + CARD_H + ROW_Y[1]) / 2, "R", c))
        out.append(f'<line x1="{cx + 24}" y1="{ROW_Y[1] - 8}" x2="{cx + 24}" y2="{ROW_Y[0] + CARD_H + 10}" stroke="{BLUE}" stroke-width="3.5" marker-end="url(#k3vw2)"/>')
        out.append(chip(cx + 24, (ROW_Y[0] + CARD_H + ROW_Y[1]) / 2, "L", BLUE))
    # Suck: top row (robot left) both→only right (col 0→2), only left→clean (1→3)
    for (a, b, lift) in [(0, 2, 66), (1, 3, 40)]:
        on = ("S", 0, a) in solution
        c = GREEN if on else ORANGE
        x1, x2 = COL_X[a] + CARD_W / 2, COL_X[b] + CARD_W / 2 - 30
        y = ROW_Y[0] - 4
        out.append(f'<path d="M{x1} {y}C{x1} {y - lift} {x2} {y - lift} {x2} {y - 6}" fill="none" stroke="{c}" stroke-width="{5 if on else 3.5}" marker-end="url(#k3vw{3 if on else 1})"/>')
        out.append(chip((x1 + x2) / 2, y - lift * 0.75, "S", c))
    # bottom row (robot right): both→only left (0→1), only right→clean (2→3)
    for (a, b) in [(0, 1), (2, 3)]:
        on = ("S", 1, a) in solution
        c = GREEN if on else ORANGE
        y = ROW_Y[1] + CARD_H / 2
        x1, x2 = COL_X[a] + CARD_W + 4, COL_X[b] - 8
        out.append(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{c}" stroke-width="{5 if on else 3.5}" marker-end="url(#k3vw{3 if on else 1})"/>')
        out.append(chip((x1 + x2) / 2, y - 22, "S", c))
    for col in range(4):
        out.append(_t(COL_X[col] + CARD_W / 2, ROW_Y[1] + CARD_H + 30, COLUMN_NAME[col], "s", "font-weight:700;"))
    out.append(_t(COL_X[0] + 8, ROW_Y[0] - 10, "start", "h l", "fill:#e4572e;font-size:16px;"))
    out.append(_t(COL_X[3] + CARD_W - 8, ROW_Y[0] - 10, "goal", "h", "fill:#1d8a5b;font-size:16px;text-anchor:end;"))
    out.append(_t(COL_X[3] + CARD_W - 8, ROW_Y[1] + CARD_H + 52, "goal", "h", "fill:#1d8a5b;font-size:16px;text-anchor:end;"))
    out.append(_t(30, ROW_Y[1] + CARD_H + 56, "top row: robot in the left room · bottom row: robot in the right room", "s l"))
    fig = _svg(980, 456, "The eight states of the vacuum world as small pictures of two rooms. Arrows R and L move the robot between the rows, arrows S remove dirt. The path Suck, Right, Suck from the start to a clean goal is green.", "".join(out))
    body = (
        '<p class="c2-lead">The <strong>vacuum world</strong> is small enough to draw completely. Two rooms, one robot, dirt or no dirt: '
        '2 × 2 × 2 = <strong>8 states</strong>. Every arrow is one transition.</p>'
        + fig +
        '<div class="c2-split"><div class="table-wrap k3-fit"><table class="k3-roomy"><tbody>'
        '<tr><td><strong>States</strong></td><td>room of the robot, dirt in the left room, dirt in the right room: 8 states</td></tr>'
        '<tr><td><strong>Initial state</strong></td><td>any; here robot left, both rooms dirty</td></tr>'
        '<tr><td><strong>Actions</strong></td><td><b style="color:#1f63ad">L</b>eft, <b style="color:#1f63ad">R</b>ight, <b style="color:#b34a14">S</b>uck</td></tr>'
        '<tr><td><strong>Transition model</strong></td><td>the arrows. Suck in a clean room, Left in the left room and Right in the right room change nothing (loops, not drawn).</td></tr>'
        '<tr><td><strong>Goal test</strong></td><td>both rooms clean</td></tr>'
        '<tr><td><strong>Path cost</strong></td><td>1 for each action</td></tr>'
        '</tbody></table></div>'
        '<div><div class="c2-callout tip"><strong>The green path is a solution:</strong> Suck, Right, Suck. Path cost 3. It is optimal: each room needs one Suck, and the robot must move once.</div>'
        '<div class="c2-callout"><strong>Exam tip.</strong> “Draw the state space of the vacuum world” is a classic question. Draw 8 boxes, then the L, R and S arrows, then mark the start and the goals.</div></div>'
        '</div>'
    )
    return ("§3.1.5 The state space • Vacuum world as a graph", body, note(
        "Now the whole state space of a small world. A robot vacuum cleaner lives in two rooms. In each room there is dirt or not, and the robot is in one of the two rooms. Two times two times two: eight states. Here they are, all eight.\n\nThe top row has the robot in the left room, the bottom row in the right room. The columns show the dirt: both rooms dirty, only the left, only the right, and both clean.\n\nThe blue arrows are Right and Left: they move the robot between the rows and leave the dirt as it is. The orange arrows are Suck: they remove the dirt under the robot, so they move to another column.\n\nOur start is on the top left: robot left, both rooms dirty. Follow the green path. Suck: the left room is clean, we are in the column only right dirty. Right: the robot moves to the bottom row. Suck: both rooms are clean. Three actions, path cost 3.\n\nSome actions change nothing, for example Suck in a clean room. They are loops from a state to itself. We do not draw them, but they exist, and a search must not run around in them forever.",
        "Real robot vacuum cleaners have a much larger state space: the map of the flat, the battery and the dirt in every square. The idea is the same, and their planning software searches this space.",
        "A board game board: the squares are the states and the rules say along which lines you may move.",
        "What is the shortest solution if the robot starts in the right room and both rooms are dirty?",
        "Suck, Left, Suck: also 3 actions. On the picture: from the bottom left box, S to the right, then L up, then S on the top row.",
        "The state space is the picture on the screen. In real problems nobody draws it. The search creates only the part that it needs, one state at a time.",
        "Five questions on this first part, then we start to search.",
        moves=["Let the class draw the 8 boxes on paper first, and add only the R arrows. Then the S arrows. Then compare with the slide."],
    ))
