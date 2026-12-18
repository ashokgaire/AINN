# ------------------------------------------------------------------ games: a tree from the lecture, and tic-tac-toe
import math

_TREES = {
    "slide": [[3, 12, 8], [2, 4, 6], [14, 5, 2]],                      # the tree of the lecture
    "small": [[4, 7], [1, 9]],
    "deep": [[[3, 0], [7, 2, 11]], [[11, 10], [12, 1]], [[4, 0], [9, 2]]],   # MAX, MIN, MAX, then the leaves
    "wide": [[8, 7, 3], [9, 1, 6], [2, 4, 1], [1, 3, 5], [3, 9, 2]],
    "one leaf": 6,
}


class GameTree:
    """A game written as a tree. A state is the way from the root: () is the root, (0,) its left child, (0, 2) ...

    game.to_move(state)       "MAX" or "MIN": who chooses here (the root is MAX)
    game.is_terminal(state)   True at a leaf: the game is over
    game.utility(state)       the number at a leaf: how good the end is for MAX
    game.actions(state)       the moves: 0, 1, 2 ... (0 is the left child)
    game.result(state, a)     the state after the move a
    """

    def __init__(self, name="slide"):
        self.name = name if isinstance(name, str) else "your tree"
        self.tree = _TREES[name] if isinstance(name, str) else name
        self.root = ()
        self._fresh()

    def _fresh(self, limit=200_000):
        self._log, self._budget = [], _Budget(limit)

    def __repr__(self):
        return f"GameTree({self.name!r})"

    def _node(self, state):
        t = self.tree
        for i in state:
            t = t[i]
        return t

    def to_move(self, state):
        return "MAX" if len(state) % 2 == 0 else "MIN"

    def is_terminal(self, state):
        self._budget.tick()
        self._log.append(tuple(state))
        return not isinstance(self._node(state), list)

    def utility(self, state):
        return self._node(state)

    def actions(self, state):
        return list(range(len(self._node(state))))

    def result(self, state, action):
        return tuple(state) + (action,)

    def _names(self):
        """The names of the inner nodes, as in the picture: A, B, C ... level by level, from the left."""
        names, level, letter = {(): "the root"}, [()], 0
        while level:
            nxt = []
            for s in level:
                if isinstance(self._node(s), list):
                    if s:
                        names[s] = chr(65 + letter)
                        letter += 1
                    nxt += [s + (i,) for i in range(len(self._node(s)))]
                else:
                    names[s] = f"the leaf {self._node(s)}"
            level = nxt
        return names


@_quiet
def tree(name="slide"):
    """Show a game tree. ▲ MAX chooses the largest value, ▼ MIN the smallest. The squares are the ends of the game."""
    game = GameTree(name)
    _player({"view": "tree", "title": f"Game tree '{name}'", "tree": game.tree, "frames": [], "ab": False, "showLeaves": True,
             "text": f"Game tree {name}"})


_REF_SOURCE = "REF_SOURCE"
_REF = {}
exec(_REF_SOURCE, _REF)


def _frames(name, ab):
    game = GameTree(name)
    frames = []
    if ab:
        _REF["_trace_alphabeta"](game, (), -math.inf, math.inf, frames)
    else:
        _REF["_trace_minimax"](game, (), frames)
    return frames


def _check_tree_search(value_fn, decision_fn, title, ab):
    report = _Report(title)
    shown = None
    ref_value = "alphabeta_value" if ab else "minimax_value"
    for name in ["slide", "small", "deep", "wide", "one leaf"]:
        game = GameTree(name)
        ok, value = _run(report, lambda: value_fn(game, ()))
        if not ok:
            return report.show()
        visits = game._log
        ref = GameTree(name)
        right = _REF["minimax_value"](ref, ())
        ref = GameTree(name)
        _REF[ref_value](ref, ())
        expected = ref._log
        names = game._names()
        if name == "deep":
            shown = (name, visits == expected, visits)
        if not visits:
            report.fail(f"Tree '{name}': your code never called <code>game.is_terminal(state)</code>. Ask it first, in every call.")
            break
        if value != right:
            report.fail(f"Tree '{name}': the root got the value {_esc(value)}, but the right value is {right}. " + _why_value(game, value_fn))
            break
        if visits != expected:
            report.fail(f"Tree '{name}': {_why_order(game, visits, expected, names, ab)}")
            break
        nodes = len(set(visits))
        report.ok(f"Tree '{name}': value {value}, {_n(nodes, 'node')} visited" +
                  (f", {_count_nodes(game) - nodes} pruned" if ab else ""))
    else:
        for name in ["slide", "small", "deep", "wide"]:
            game = GameTree(name)
            ok, move = _run(report, lambda: decision_fn(game, ()))
            if not ok:
                return report.show()
            best = _REF["minimax_decision"](GameTree(name), ())
            if move != best:
                report.fail(f"Tree '{name}': {decision_fn.__name__} chose the move {_esc(move)}, but the best move is {best} "
                            f"(to {GameTree(name)._names()[(best,)]}). Return the <b>action</b> whose child has the largest value.")
                break
        else:
            report.ok("The best move is right in all four trees, for example the move 0 (to A) in the tree of the lecture.")
    report.show()
    if shown:
        name, same, visits = shown
        game = GameTree(name)
        frames = _frames(name, ab) if same else [{"p": list(s), "t": "leaf" if not isinstance(game._node(s), list) else "enter",
                                                   "v": game._node(s) if not isinstance(game._node(s), list) else None} for s in visits]
        value = _REF["minimax_value"](GameTree(name), ())
        move = _REF["minimax_decision"](GameTree(name), ())
        _player({"view": "tree", "title": f"{title} on tree '{name}': what your code did" + ("" if same else " (only the order of your visits)"),
                 "tree": game.tree, "frames": frames, "ab": ab, "complete": same and ab, "best": move if same else None,
                 "done": f"<b>Finished.</b> The root has the value {value}. The best move is {move}, to {game._names()[(move,)]}." if same else None,
                 "speed": "slow", "text": title})
    return not report.failed


def _count_nodes(game):
    out, todo = 0, [()]
    while todo:
        s = todo.pop()
        out += 1
        if isinstance(game._node(s), list):
            todo += [s + (i,) for i in range(len(game._node(s)))]
    return out


def _why_value(game, value_fn):
    swapped = GameTree([[3, 12, 8], [2, 4, 6]])
    try:
        v = value_fn(swapped, ())
    except Exception:
        return ""
    if v == 6:
        return "Did you swap MAX and MIN? MAX takes the largest value, MIN the smallest. The root is MAX."
    if v == 12:
        return "Does every node take the largest value? MIN nodes take the <b>smallest</b>."
    return "Return the utility at a leaf, the largest child value at MAX and the smallest at MIN."


def _why_order(game, visits, expected, names, ab):
    if ab:
        full = GameTree(game.tree)
        _REF["minimax_value"](full, ())
        if visits == full._log:
            return ("the value is right, but you visited every node: nothing was pruned. After each child update α (at MAX) "
                    "or β (at MIN), and stop the loop with <code>break</code> as soon as α ≥ β. Pass α and β down to the children.")
        if len(visits) < len(expected) and visits == expected[:len(visits)]:
            return f"you stopped after {len(visits)} visits, but {len(expected)} were expected. Is α ≥ β the condition to stop?"
        extra = next((s for s in visits if s not in expected), None)
        if extra is not None:
            return (f"you visited {names.get(extra, extra)}, which alpha–beta prunes. Do you pass the α and β of this node to the "
                    "children, not −∞ and +∞ again?")
        missing = next((s for s in expected if s not in visits), None)
        if missing is not None:
            return f"you pruned {names.get(missing, missing)}, but it must be visited. Stop only when α ≥ β."
    i = next((i for i, (a, b) in enumerate(zip(visits, expected)) if a != b), min(len(visits), len(expected)))
    if len(visits) > len(expected) and visits[:len(expected)] == expected:
        return "you visited some nodes twice. Compute the value of every child once, and keep it in a variable."
    got = names.get(visits[i], visits[i]) if i < len(visits) else "nothing"
    want = names.get(expected[i], expected[i]) if i < len(expected) else "nothing"
    return f"visit {i + 1} was {got}, but {want} was expected. Go through the children with <code>game.actions(state)</code>, left first."


@_quiet
def check_minimax(minimax_value, minimax_decision):
    """Runs your minimax on five trees, checks the values and the best move, and animates the deep tree."""
    return _check_tree_search(minimax_value, minimax_decision, "Minimax", ab=False)


@_quiet
def check_alphabeta(alphabeta_value, alphabeta_decision):
    """Runs your alpha-beta on five trees: same values as minimax, and exactly the right nodes pruned."""
    return _check_tree_search(alphabeta_value, alphabeta_decision, "Alpha–beta pruning", ab=True)


# ------------------------------------------------------------------ tic-tac-toe
_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


class TicTacToe:
    """Tic-tac-toe. A state is a string of 9 squares, read row by row: 'X', 'O' or '.'. X is MAX and begins.

    The same five methods as GameTree: to_move, is_terminal, utility (+1 X wins, -1 O wins, 0 draw), actions (the free
    squares 0..8) and result.
    """

    def __init__(self):
        self.root = "." * 9
        self.nodes = 0

    def to_move(self, state):
        return "MAX" if state.count("X") == state.count("O") else "MIN"

    def _winner(self, state):
        for a, b, c in _LINES:
            if state[a] != "." and state[a] == state[b] == state[c]:
                return state[a]
        return None

    def is_terminal(self, state):
        self.nodes += 1
        return self._winner(state) is not None or "." not in state

    def utility(self, state):
        return {"X": 1, "O": -1, None: 0}[self._winner(state)]

    def actions(self, state):
        return [i for i, s in enumerate(state) if s == "."]

    def result(self, state, action):
        return state[:action] + ("X" if self.to_move(state) == "MAX" else "O") + state[action + 1:]


def _board(state, last=None, size=26):
    cells = "".join(f"<div style='width:{size}px;height:{size}px;display:flex;align-items:center;justify-content:center;"
                    f"font:700 {size * .6:.0f}px system-ui;background:{'#f2e3b3' if i == last else '#fff'};"
                    f"color:{'#1f63ad' if ch == 'X' else '#c0392b'}'>{'' if ch == '.' else ch}</div>" for i, ch in enumerate(state))
    return (f"<div style='display:inline-grid;grid-template-columns:repeat(3,{size}px);gap:2px;background:#9fb3c4;"
            f"padding:2px;margin:4px 6px 4px 0;border-radius:3px'>{cells}</div>")


@_quiet
def play(decision, start="." * 9):
    """Your decision function plays both sides of tic-tac-toe, from start to the end. Shows every board."""
    game, state, boards, moves = TicTacToe(), start, [], []
    report = _Report(f"Tic-tac-toe with {decision.__name__}")
    import time
    t = time.perf_counter()
    while not (game._winner(state) or "." not in state):
        ok, move = _run(report, lambda: decision(game, state), guard=False)
        if not ok:
            return report.show()
        if move not in game.actions(state):
            report.fail(f"{decision.__name__} returned {_esc(move)}, but the free squares are {game.actions(state)}.")
            return report.show()
        state = game.result(state, move)
        boards.append(_board(state, move))
        moves.append(move)
    seconds = time.perf_counter() - t
    result = {1: "X wins", -1: "O wins", 0: "a draw"}[game.utility(state)]
    _show_html(f"<div style='font:14px system-ui'>{''.join(boards)}</div><div style='font:14px system-ui;color:{INK}'>"
               f"<b>Result: {result}.</b> {game.nodes:,} nodes visited for {len(moves)} moves, {seconds:.1f} seconds.</div>",
               f"moves {moves}: {result}, {game.nodes} nodes, {seconds:.1f} s")
    return result


@_quiet
def count_nodes(*decisions, start="." * 9):
    """How many nodes does each decision function visit to choose the first move from this board?"""
    rows = []
    for decision in decisions:
        game = TicTacToe()
        report = _Report(decision.__name__)
        ok, timed = _run(report, lambda: _seconds(lambda: decision(game, start)), guard=False)
        if not ok:
            return report.show()
        move, seconds = timed
        rows.append((decision.__name__, f"{game.nodes:,}", move, f"{seconds:.2f} s"))
    head = ("decision", "nodes visited", "move chosen", "time")
    cells = "".join("<tr>" + "".join(f"<td style='padding:3px 12px;text-align:{'left' if j == 0 else 'right'}'>{_esc(v)}</td>"
                                     for j, v in enumerate(r)) + "</tr>" for r in rows)
    _show_html(("" if start == "." * 9 else _board(start)) + "<table style='border-collapse:collapse;font:14px system-ui,sans-serif'><tr>" +
               "".join(f"<th style='padding:3px 12px;border-bottom:2px solid #9fb3c4'>{h}</th>" for h in head) + f"</tr>{cells}</table>",
               "\n".join("  ".join(str(v) for v in r) for r in [head, *rows]))


def play_against(decision):
    """You play O against your decision function (X begins). Type the number of a free square, 0 to 8."""
    game, state = TicTacToe(), "." * 9
    while not (game._winner(state) or "." not in state):
        if game.to_move(state) == "MAX":
            state = game.result(state, decision(game, state))
        else:
            _show_html(_board(state, size=34) + "<div style='font:13px system-ui'>squares: 0 1 2 / 3 4 5 / 6 7 8</div>", state)
            move = input(f"Your move, a free square {game.actions(state)}: ").strip()
            if not move.isdigit() or int(move) not in game.actions(state):
                print("That square is not free. Try again.")
                continue
            state = game.result(state, int(move))
    _show_html(_board(state, size=34), state)
    print({1: "X, the computer, wins.", -1: "You win! Then the decision function has a mistake.", 0: "A draw."}[game.utility(state)])
