"""Chapter 3, §3.4: minimax and alpha–beta on a real chess position, two half-moves deep.

chess_minimax_slide()   : the board and the game tree side by side (chapter3/js/77_chess.js), with the algorithm,
                          why minimax helps, where it works and real-world examples.
chess_alphabeta_slide() : the same position with α and β; the order of the moves can be switched.

The position (White: Kg1 Qa2 Nc3 pawns b2 f2 g2 h2; Black: Kg8 Rd5 Bb4 Nf6 pawns a7 e6 f7 g7 h7, White to move) is
level in material. Three White moves are shown, each with three Black answers. Every leaf is scored by material
(pawn 1, knight 3, bishop 3, rook 5, queen 9), and checkmate counts as −∞. All leaf values, the minimax values and
the numbers of leaves that alpha–beta looks at are calculated below. The moves were checked once with python-chess:
they are legal, Ne4 Rd1 is checkmate (the knight on c3 no longer guards d1), each MIN node contains Black's best
answer of all legal replies, and Nxd5 is the best of all 26 White moves at this depth.
"""

import json

from chapter2_deck import note

START = {"g1": "K", "a2": "Q", "c3": "N", "b2": "P", "f2": "P", "g2": "P", "h2": "P",
         "g8": "k", "d5": "r", "b4": "b", "f6": "n", "a7": "p", "e6": "p", "f7": "p", "g7": "p", "h7": "p"}
WORTH = {"p": 1, "n": 3, "b": 3, "r": 5, "q": 9, "k": 0}
MATE = -1000                       # shown as −∞
MATES = {("Ne4", "Rd1#")}          # checked with python-chess; material alone can not see a mate

# (move, from, to, what it is), then Black's answers. The order here is the order "as the moves come".
TREE = [
    ("Qxd5", "a2", "d5", "The queen takes the rook: +5 at once, the biggest capture on the board.",
     [("Bxc3", "b4", "c3", "The bishop takes the knight."),
      ("Nxd5", "f6", "d5", "The knight takes the queen."),
      ("exd5", "e6", "d5", "The pawn takes the queen.")]),
    ("Nxd5", "c3", "d5", "The knight takes the rook.",
     [("Bc5", "b4", "c5", "The bishop moves away and does not take back."),
      ("Nxd5", "f6", "d5", "The knight takes back the knight."),
      ("exd5", "e6", "d5", "The pawn takes back the knight.")]),
    ("Ne4", "c3", "e4", "The knight jumps to the centre and attacks the knight on f6.",
     [("Bc5", "b4", "c5", "The bishop moves."),
      ("Nxe4", "f6", "e4", "The knight takes the knight."),
      ("Rd1#", "d5", "d1", "The rook goes to d1: check, and the king can not escape. <b>Checkmate</b>, because the knight no longer guards d1.")]),
]


def material(board):
    return sum(WORTH[p.lower()] * (1 if p.isupper() else -1) for p in board.values())


def play(board, frm, to):
    b = dict(board)
    b[to] = b.pop(frm)
    return b


def leaf_values():
    """[[value of every Black answer] for every White move], in the order of TREE."""
    assert material(START) == 0
    out = []
    for move, frm, to, _, replies in TREE:
        after = play(START, frm, to)
        out.append([MATE if (move, r) in MATES else material(play(after, rf, rt)) for r, rf, rt, _ in replies])
    return out


def orders(values):
    """Two orders of search: as the moves come, and best moves first (MAX: largest first, MIN: smallest first)."""
    listed = {"white": [0, 1, 2], "replies": [[0, 1, 2] for _ in TREE]}
    mins = [min(v) for v in values]
    best = {"white": sorted(range(3), key=lambda i: -mins[i]),
            "replies": [sorted(range(3), key=lambda j: v[j]) for v in values]}
    return {"listed": listed, "best": best}


def search(values, order, prune):
    """Root value, best move and number of leaves looked at, with or without alpha–beta."""
    alpha, best, seen, best_move = float("-inf"), float("-inf"), 0, None
    for w in order["white"]:
        v = float("inf")
        for r in order["replies"][w]:
            seen += 1
            v = min(v, values[w][r])
            if prune and alpha >= v:
                break
        if v > best:
            best, best_move = v, TREE[w][0]
        alpha = max(alpha, best)
    return best, best_move, seen


VALUES = leaf_values()
ORDERS = orders(VALUES)
COUNTS = {(o, p): search(VALUES, ORDERS[o], p) for o in ORDERS for p in (False, True)}
assert all(c[:2] == (2, "Nxd5") for c in COUNTS.values())
assert COUNTS[("listed", False)][2] == 9 and COUNTS[("listed", True)][2] == 7 and COUNTS[("best", True)][2] == 5


def _data(mode, modes=("minimax", "alphabeta"), labels=None):
    tree = [{"san": m, "from": f, "to": t, "say": s, "d1": material(play(START, f, t)),
             "replies": [{"san": r, "from": rf, "to": rt, "say": rs, "value": VALUES[i][j]} for j, (r, rf, rt, rs) in enumerate(rep)]}
            for i, (m, f, t, s, rep) in enumerate(TREE)]
    labels = labels or {"minimax": "Minimax", "alphabeta": "Alpha–beta", "depth1": "Depth 1"}
    return json.dumps({"start": START, "tree": tree, "orders": ORDERS, "mode": mode, "modes": list(modes), "labels": labels},
                      ensure_ascii=False).replace("</", "<\\/")


def _sim(mode, **kw):
    return f'<div class="demo c2-sim k3-chess" data-demo="k3-chess"><script type="application/json" data-chess>{_data(mode, **kw)}</script></div>'


def _cards(cards):
    return '<div class="k3-chess-cards">' + "".join(
        f'<div class="k3-kind" style="--c:{c}"><b>{h}</b><ul>{"".join(f"<li>{x}</li>" for x in items)}</ul></div>' for h, c, items in cards) + "</div>"


def _examples(rows):
    return ('<h3>Real-world examples</h3><div class="table-wrap"><table class="k3-roomy"><thead><tr><th>Where</th><th>What the search does</th></tr></thead><tbody>'
            + "".join(f"<tr><td><strong>{a}</strong></td><td>{b}</td></tr>" for a, b in rows) + "</tbody></table></div>")


LEGEND = ('<p class="k3-chess-key">Leaf value = material of White − material of Black after two half-moves '
          '(pawn 1, knight 3, bishop 3, rook 5, queen 9; checkmate of White = −∞). The position starts level: 0.</p>')

MINIMAX_STEPS = [
    "If the position is the end of the game, or the depth limit is reached, return its <strong>value</strong> (here: material, or −∞ for mate).",
    "Otherwise make every legal move in turn and call minimax on the new position, one level deeper.",
    "If <strong>White (MAX)</strong> is to move, return the <strong>largest</strong> value.",
    "If <strong>Black (MIN)</strong> is to move, return the <strong>smallest</strong> value.",
    "At the root, play the move with the largest value.",
]
MINIMAX_CODE = """def minimax(s, depth):
    if depth == 0 or is_terminal(s):
        return evaluate(s)         # material, ±∞ for mate
    values = [minimax(result(s, a), depth - 1)
              for a in actions(s)]
    if to_move(s) == MAX:
        return <b>max(values)</b>
    return <b>min(values)</b>

def best_move(s, depth):
    return max(actions(s),
               key=lambda a: minimax(result(s, a), depth - 1))"""

ALPHABETA_STEPS = [
    "Start at the root with <strong>α = −∞</strong> (best sure value of MAX) and <strong>β = +∞</strong> (best sure value of MIN).",
    "Search the moves depth-first, as in minimax, and pass α and β down.",
    "At a MAX node, after each child: α = max(α, value).",
    "At a MIN node, after each child: β = min(β, value).",
    "As soon as <strong>α ≥ β</strong>, stop at this node: its other children can not change the decision.",
    "At the root, play the move with the largest value: the same move as minimax.",
]
ALPHABETA_CODE = """def alphabeta(s, depth, α=-∞, β=+∞):
    if depth == 0 or is_terminal(s):
        return evaluate(s)
    if to_move(s) == MAX:
        v = -∞
        for a in ordered(actions(s)):  # best first
            v = max(v, alphabeta(result(s, a), depth-1, α, β))
            α = max(α, v)
            <b>if α >= β: break</b>    # MIN avoids it
        return v
    v = +∞
    for a in ordered(actions(s)):
        v = min(v, alphabeta(result(s, a), depth-1, α, β))
        β = min(β, v)
        <b>if α >= β: break</b>        # MAX avoids it
    return v"""


def _algorithm(steps, code):
    return ('<div class="c2-split k3-wide-r"><div><h3>The algorithm</h3><ol class="k3-steps">'
            + "".join(f"<li>{s}</li>" for s in steps) + f'</ol></div><div><h3>In code</h3><pre class="k3-code">{code}</pre></div></div>')


def chess_minimax_slide():
    seen = COUNTS[("listed", False)][2]
    lead = ("White to move, and the material is level. A beginner grabs the biggest piece: the queen takes the rook. "
            "Minimax first asks <strong>what Black answers best</strong>, and only then chooses. Press <strong>Next step</strong>: "
            "the board shows each position that the search imagines, and the tree collects its values.")
    body = (f'<p class="c2-lead">{lead}</p>{_sim("minimax")}{LEGEND}'
            + _algorithm(MINIMAX_STEPS, MINIMAX_CODE)
            + _cards([
                ("Why it helps", "#1f63ad", [
                    "It plans against the <strong>best answer</strong> of the opponent, not a hopeful one, so it does not fall for Qxd5.",
                    "Its value is a <strong>guarantee</strong>: White gets at least +2 here, whatever Black does.",
                    "It is general: it needs only moves, results, an end test and a value. No chess knowledge is in the search."]),
                ("Where it works", "#1d8a5b", [
                    "Two players who take <strong>turns</strong>.",
                    "<strong>Zero-sum</strong>: what one wins, the other loses.",
                    "<strong>Perfect information</strong> and no chance: both see everything, no dice.",
                    "Small games to the end; large games with a <strong>depth limit</strong> and an <strong>evaluation</strong>."]),
                ("Where it does not work as it is", "#b34a14", [
                    "Dice or cards from a deck: needs <em>expected</em> values (expectiminimax).",
                    "Hidden information, such as the cards in Call Break.",
                    "More than two players, or players who are not opponents.",
                    "A very large tree without a good evaluation."]),
            ])
            + _examples([
                ("Chess programs", "Deep Blue, which beat Garry Kasparov in 1997, and Stockfish today: minimax with alpha–beta, a depth limit and an evaluation."),
                ("Checkers", "The program Chinook searched the game tree; in 2007 its team proved that checkers is a draw with perfect play."),
                ("Board-game apps", "Tic-tac-toe, Connect Four, Bagh-Chal: the “computer” player is a depth-limited minimax."),
                ("Security planning", "A defender chooses a protection and assumes that an attacker finds the best answer to it: the move with the best worst case."),
                ("Decisions under the worst case", "Choosing a plan whose worst result is the least bad, for example a reserve of medicine when the road may close."),
            ]))
    notes = note(
        f"This is minimax on a real chess board. Look at the position: White has a queen and a knight, Black a rook, a bishop and a knight, and the material is level: zero.\n\nWho would take the rook with the queen? Many hands. The rook is worth 5, so it looks like +5. Press Next step and watch the board. The search plays Qxd5 in its head, then tries every answer of Black. The pawn takes the queen: now White has lost 9 and won 5, so the leaf says minus 4. MIN takes the smallest value, so Qxd5 is worth minus 4.\n\nNow the knight takes the rook. Black takes back the knight, and White is still plus 2. That is the guarantee.\n\nThe third move, Ne4, looks active. But the knight on c3 was guarding d1. Black plays Rd1, and it is checkmate. Minus infinity.\n\nMAX compares minus 4, plus 2 and minus infinity and plays Nxd5. The same move a strong player chooses. The search looked at all {seen} leaves.",
        "Chess programs do exactly this, only deeper: Stockfish looks at many million positions in each second, and it uses alpha–beta to skip most of them.",
        "Before you lend money to a friend, you ask what happens in the worst case, not in the best case.",
        "Why is Qxd5 worth −4 and not +5?",
        "Because MIN chooses the next move. Black takes back the queen with the pawn: White wins 5 and loses 9.",
        "Minimax looks for the best capture. It looks for the best guaranteed result after the opponent's best answer. Here a quiet-looking knight move (Ne4) is even a disaster.",
        "Then we play a game that the computer can calculate to the end.",
        moves=["Ask for a vote before pressing Next step: which White move is best? Write the votes on the board.",
               "Stop after the first leaf (Bxc3, +2) and ask: is Qxd5 now worth +2? No, Black has more answers.",
               "At Ne4 → Rd1#, show why d1 is free: the knight left c3.",
               "Finish with the green arrow: Nxd5, value +2. Compare with the votes."],
    )
    return "§3.4.1 Chess board • Minimax picks a move", body, notes, "k3-chess"


def chess_alphabeta_slide():
    ls, lb = COUNTS[("listed", True)][2], COUNTS[("best", True)][2]
    lead = ("The same position, now with <strong>α</strong> and <strong>β</strong>. Once one move is known to give +2, a single good answer of Black "
            "is enough to drop another move: you do not need to know <em>how bad</em> it is, only that it is worse. "
            f"Switch the order and count the leaves: {ls} of 9 as the moves come, {lb} of 9 with the best moves first.")
    body = (f'<p class="c2-lead">{lead}</p>{_sim("alphabeta")}{LEGEND}'
            + _algorithm(ALPHABETA_STEPS, ALPHABETA_CODE)
            + _cards([
                ("Why it helps", "#1f63ad", [
                    "<strong>Same answer</strong> as minimax: the same move and the same value at the root.",
                    "Far fewer positions: with the best moves first about <strong>b<sup>m/2</sup></strong> instead of b<sup>m</sup>.",
                    "So in the same time the program looks about <strong>twice as deep</strong>, and a deeper search plays much better."]),
                ("Where it works", "#1d8a5b", [
                    "Wherever minimax works: two players, turns, zero-sum, everything visible.",
                    "Best when good moves can be <strong>guessed first</strong>: captures, checks, the best move of the last search.",
                    "Together with a depth limit and an evaluation in every real game program."]),
                ("Where it helps little", "#b34a14", [
                    "When the worst moves come first: no cut at all.",
                    "When the tree is tiny: the saving does not matter.",
                    "Dice and hidden cards: the simple α–β rule does not apply as it is."]),
            ])
            + _examples([
                ("Deep Blue (1997)", "Alpha–beta on special chips, about 200 million positions per second, beat the world champion Garry Kasparov."),
                ("Stockfish", "One of the strongest chess programs: alpha–beta search with very good move ordering and a small neural network as evaluation."),
                ("Game apps and puzzles", "Chess, checkers, Connect Four and Bagh-Chal players on phones, which must answer in a second on a small processor."),
                ("The same idea outside games", "<em>Branch and bound</em> in scheduling and route planning: stop a branch as soon as a bound shows that it can not beat the best solution found so far."),
            ]))
    notes = note(
        f"Same board, same three moves. Now we carry alpha and beta.\n\nFirst, as the moves come: Qxd5 first. All three answers must be looked at, because we have nothing to compare with yet: minus 4. Alpha is now minus 4. Then Nxd5: plus 2, alpha is plus 2. Then Ne4. The first answer of Black, Bc5, gives 0. Zero is less than 2, so White will never play Ne4. We stop. Rd1 mate is never looked at, and it does not matter: Ne4 is already worse. {ls} of 9 leaves.\n\nNow switch to Best moves first. Nxd5 comes first: plus 2. Then Qxd5, and the first answer takes the queen: minus 4. Cut. Then Ne4, first answer Rd1 mate: cut. Only {lb} of 9 leaves, and the same answer: Nxd5, plus 2.\n\nThis is why real chess programs try captures and the best move of the last search first.",
        "Deep Blue looked at about 200 million positions per second. Without alpha–beta, the same hardware would have seen far fewer half-moves ahead.",
        "When you buy a phone and already have a good offer, one serious problem with another phone is enough to drop it. You do not test all its other features.",
        "In the order as the moves come, why is Rd1 mate never looked at, although it is the most important answer to Ne4?",
        "Because Bc5 already gives 0, which is less than the +2 that White has with Nxd5. White will not play Ne4 anyway, so its exact value does not matter.",
        "Alpha–beta skips the dangerous moves. It skips moves that can not change the decision. Here it skipped the mate after Ne4, because Ne4 was already rejected.",
        "Large games need one more idea: a depth limit with an evaluation.",
        moves=["Run “As the moves come” first and count the leaves aloud: 7 of 9.",
               "Ask before the first cut: Bc5 gives 0 after Ne4. Do we need the other answers?",
               "Switch to “Best moves first”: 5 of 9. Same move, same value.",
               "Switch to Minimax for comparison: 9 of 9."],
    )
    return "§3.4.2 Chess board • Alpha–beta skips replies", body, notes, "k3-chess"


def chess_horizon_block():
    """For the slide on depth limits: the same position searched to depth 1 and to depth 2 (the horizon effect)."""
    d1 = {m: material(play(START, f, t)) for m, f, t, _, _ in TREE}
    assert d1 == {"Qxd5": 5, "Nxd5": 5, "Ne4": 0}
    return ('<h3>The horizon effect on the chess board</h3><p class="c2-lead">The position of the chess slides, searched with a '
            '<strong>depth limit of 1</strong>: the program stops after White\'s move and evaluates the material. Qxd5 looks like +5, '
            'because Black\'s answer exd5 lies <strong>behind the horizon</strong>. Switch to depth 2 and the queen is lost: −4.</p>'
            + _sim("depth1", modes=("depth1", "minimax"), labels={"depth1": "Depth 1", "minimax": "Depth 2"}))
