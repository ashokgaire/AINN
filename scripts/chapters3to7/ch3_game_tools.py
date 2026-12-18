# ------------------------------------------------------------------ Chapter 3, Lab 4: games
# A board is a text with nine signs, read like a page: "XO.......". A dot is a free square. X always begins.
EMPTY = "........."
LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))


def turn(board):
    """The sign of the player who moves now."""
    return "X" if board.count("X") == board.count("O") else "O"


def winner(board):
    """X or O if somebody has three in a line, else an empty text."""
    for a, b, c in LINES:
        if board[a] != "." and board[a] == board[b] == board[c]:
            return board[a]
    return ""


def game_over(board):
    return winner(board) != "" or "." not in board


def utility(board):
    """The value of a finished game: +1 if X has won, -1 if O has won, 0 for a draw."""
    return {"X": 1, "O": -1, "": 0}[winner(board)]


# ------------------------------------------------------------------ pictures
def _grid(board, size=150, notes=None, last=None):
    k, out = size / 3, []
    line = next((l for l in LINES if winner(board) and all(board[i] == winner(board) for i in l)), ())
    for i, sign in enumerate(board):
        x, y = i % 3 * k, i // 3 * k
        note = (notes or {}).get(i)
        fill = "#ffe1a1" if i in line else "#fff3d6" if i == last else "#fff" if note is None else {1: "#d3efe4", 0: "#eef2f7", -1: "#fbdad5"}.get(note, "#fff")
        out.append(f"<rect x='{x + 1.5:.1f}' y='{y + 1.5:.1f}' width='{k - 3:.1f}' height='{k - 3:.1f}' rx='5' fill='{fill}' stroke='#b7c4d6' stroke-width='1.5'/>")
        if sign != ".":
            out.append(f"<text x='{x + k / 2:.1f}' y='{y + k * .77:.1f}' text-anchor='middle' font-size='{k * .78:.0f}' font-weight='900' fill='{'#2f7fd6' if sign == 'X' else '#e4572e'}'>{sign}</text>")
        else:
            out.append(f"<text x='{x + k / 2:.1f}' y='{y + k * .64:.1f}' text-anchor='middle' font-size='{k * (.4 if note is not None else .3):.0f}' font-weight='700' fill='{INK if note is not None else '#a9b6c8'}'>{i if note is None else f'{note:+d}' if note else '0'}</text>")
    return f"<svg width='{size}' height='{size}' viewBox='0 0 {size} {size}' style='display:block'>{''.join(out)}</svg>"


def show_board(*boards, title=""):
    """One or more boards side by side. The small numbers are the names of the free squares."""
    for board in boards:
        if not isinstance(board, str) or len(board) != 9 or set(board) - set("XO."):
            return print(f"This is not a board: {board!r}. A board has nine signs: X, O or a dot.")
    _card(f"<div style='display:flex;flex-wrap:wrap;gap:22px'>{''.join(_grid(b) for b in boards)}</div>", _esc(title))


# ------------------------------------------------------------------ running the student's code
def _counted(function, work, limit=3_000_000):
    """Run work() and count how often this function is called, also when it calls itself."""
    space, name = function.__globals__, function.__name__
    old, n = space.get(name), [0]

    def count(*args, **more):
        n[0] += 1
        if n[0] > limit:
            raise _Endless(f"{name} never comes to an end. Does result() really put a new sign on the board?")
        return function(*args, **more)

    space[name] = count
    try:
        return work(count), n[0]
    finally:
        space[name] = old


def show_values(value, board, title=""):
    """The value of every free square, calculated by the student's function. Green is good for X, red is good for O."""
    waiting = _open(*_parts(value))
    if waiting:
        return print(f"TODO     {waiting}")
    moves, result = value.__globals__["moves"], value.__globals__["result"]
    try:
        notes, n = _counted(value, lambda f: {m: f(result(board, m)) for m in moves(board)})
    except (Exception, RecursionError) as error:
        return print(f"The calculation could not finish: {_message(error)}")
    _card(f"<div style='display:flex;gap:22px;align-items:center;flex-wrap:wrap'>{_grid(board, 180, notes)}<div><b>{turn(board)} moves now.</b><br>+1: X wins with best play &nbsp; 0: a draw &nbsp; −1: O wins<br><span style='color:{SOFT}'>{n + 1:,} calculated positions</span></div></div>", _esc(title))


def count_positions(functions, boards):
    """How many positions does each function look at? Draws one table."""
    rows = []
    for title, board in boards.items():
        for name, function in functions.items():
            waiting = _open(*_parts(function))
            if waiting:
                print(f"TODO     {name}: {waiting}")
                continue
            try:
                value, n = _counted(function, lambda f: f(board))
            except (Exception, RecursionError) as error:
                print(f"{name}: {_message(error)}")
                continue
            rows.append((_esc(name), _esc(title), value, f"<b>{n:,}</b>"))
    if rows:
        table(rows, ["Board", "Value for X", "Calculated positions"], first="Search")


def order_table(function, orders, board=EMPTY):
    """The same search, but moves(board) gives the squares in another order."""
    waiting = _open(*_parts(function))
    if waiting:
        return print(f"TODO     {waiting}")
    space, rows = function.__globals__, []
    old = space["moves"]
    try:
        for name, order in orders.items():
            if sorted(order) != list(range(9)):
                return print(f"{name}: every square from 0 to 8 must be in the list exactly once")
            space["moves"] = lambda b, order=order: sorted(old(b), key=order.index)
            value, n = _counted(function, lambda f: f(board))
            rows.append((_esc(name), value, f"<b>{n:,}</b>"))
    except (Exception, RecursionError) as error:
        return print(f"The calculation could not finish: {_message(error)}")
    finally:
        space["moves"] = old
    table(rows, ["Value for X", "Calculated positions"], first="Order of the squares")


def random_player(board):
    return random.choice([i for i in range(9) if board[i] == "."])


def _match(x, o):
    board, history = EMPTY, []
    while not game_over(board):
        move = (x if turn(board) == "X" else o)(board)
        if not isinstance(move, int) or not 0 <= move < 9 or board[move] != ".":
            raise ValueError(f"{turn(board)} wants to play {move}, but this is not a free square")
        board = board[:move] + turn(board) + board[move + 1:]
        history.append(move)
    return board, history


def tournament(players, games=50):
    """Every player against every other one, as X and as O. players: {name: function that returns a square}."""
    for name, player in players.items():
        waiting = _open(*_parts(player))
        if waiting:
            return print(f"TODO     {name}: {waiting}")

    def remember(player):                            # a position that comes back does not have to be calculated again
        if player is random_player:
            return player
        known = {}

        def move(board):
            if board not in known:
                known[board] = player(board)
            return known[board]
        return move

    quick, rows = {name: remember(player) for name, player in players.items()}, []
    random.seed(11)
    try:
        for a in players:
            for b in players:
                if a == b and len(players) > 1 and players[a] is random_player:
                    continue
                ends = [winner(_match(quick[a], quick[b])[0]) for _ in range(games)]
                rows.append((f"{_esc(a)} against {_esc(b)}", ends.count("X"), ends.count(""), ends.count("O")))
    except (Exception, RecursionError) as error:
        return print(f"The tournament stopped: {_message(error)}")
    table(rows, ["X wins", "Draw", "O wins"], first="X against O", title=f"{games} games each")


def play(player, my_moves, computer_begins=False):
    """You against the program. Write your moves into the list, one more each time, and run the cell again."""
    waiting = _open(*_parts(player))
    if waiting:
        return print(f"TODO     {waiting}")
    mine, board, pictures, left = "O" if computer_begins else "X", EMPTY, [], list(my_moves)
    try:
        while not game_over(board):
            if turn(board) == mine:
                if not left:
                    break
                move = left.pop(0)
                if not isinstance(move, int) or not 0 <= move < 9 or board[move] != ".":
                    return print(f"The square {move} is not free. Take one of: {', '.join(str(i) for i in range(9) if board[i] == '.')}")
            else:
                move = player(board)
            board = board[:move] + turn(board) + board[move + 1:]
            pictures.append(_grid(board, 112, last=move))
    except (Exception, RecursionError) as error:
        return print(f"The program stopped: {_message(error)}")
    text = {mine: "You have won!", "": "A draw." if game_over(board) else f"You are {mine}. Add your next move to the list and run the cell again."}.get(winner(board), "The program has won.")
    _card(f"<div style='display:flex;flex-wrap:wrap;gap:16px'>{''.join(pictures) or _grid(board, 112)}</div><div style='margin-top:8px'><b>{text}</b></div>")


# ------------------------------------------------------------------ Bagh-Chal: 25 points, 4 tigers, 20 goats
def _bagh_near():
    near = []
    for p in range(25):
        r, c = divmod(p, 5)
        ways = [(0, 1), (1, 0), (0, -1), (-1, 0)] + ([] if (r + c) % 2 else [(1, 1), (1, -1), (-1, 1), (-1, -1)])
        at = lambda y, x: y * 5 + x if 0 <= y < 5 and 0 <= x < 5 else -1
        near.append([(at(r + y, c + x), at(r + 2 * y, c + 2 * x)) for y, x in ways if at(r + y, c + x) >= 0])
    return near


_NEAR = _bagh_near()


class Bagh:
    """A position of Bagh-Chal. T is a tiger, G a goat and . a free point."""

    def __init__(self, points="T...T...............T...T", left=20, eaten=0, player="G"):
        self.points, self.left, self.eaten, self.player = points, left, eaten, player

    def moves(self):
        """All legal moves as (from, to, eaten goat). Captures come first, so that alpha-beta can cut more."""
        p = self.points
        if self.player == "G" and self.left:
            return [(-1, i, -1) for i in range(25) if p[i] == "."]
        quiet, eat = [], []
        for i in range(25):
            if p[i] == self.player:
                for one, two in _NEAR[i]:
                    if p[one] == ".":
                        quiet.append((i, one, -1))
                    elif self.player == "T" and p[one] == "G" and two >= 0 and p[two] == ".":
                        eat.append((i, two, one))
        return eat + quiet

    def play(self, move):
        start, end, eaten = move
        points = list(self.points)
        if start >= 0:
            points[start] = "."
        if eaten >= 0:
            points[eaten] = "."
        points[end] = self.player
        return Bagh("".join(points), self.left - (start < 0), self.eaten + (eaten >= 0), "T" if self.player == "G" else "G")

    def features(self):
        """(eaten goats, goats in danger, trapped tigers)"""
        p, danger, trapped = self.points, set(), 0
        for i in range(25):
            if p[i] == "T":
                free = False
                for one, two in _NEAR[i]:
                    if p[one] == ".":
                        free = True
                    elif p[one] == "G" and two >= 0 and p[two] == ".":
                        free = True
                        danger.add(one)
                trapped += not free
        return self.eaten, len(danger), trapped

    def over(self):
        return "tigers" if self.eaten >= 5 else "goats" if self.player == "T" and not self.moves() else ""


def _bagh_value(state, depth, estimate, alpha, beta, count):
    count[0] += 1
    end = state.over()
    if end:
        return 10_000 + depth if end == "tigers" else -10_000 - depth
    moves = state.moves() if depth else []
    if not moves:
        return estimate(*state.features())
    tiger = state.player == "T"
    value = -math.inf if tiger else math.inf
    for move in moves:
        got = _bagh_value(state.play(move), depth - 1, estimate, alpha, beta, count)
        if tiger:
            value = max(value, got)
            alpha = max(alpha, value)
        else:
            value = min(value, got)
            beta = min(beta, value)
        if alpha >= beta:
            break
    return value


def _bagh_move(state, depth, estimate, count, chance):
    """The best move. Between equal moves chance decides, so that every game is different."""
    tiger, best, value = state.player == "T", [], None
    for move in state.moves():
        alpha, beta = (-math.inf, math.inf) if value is None else (value - 1e-9, math.inf) if tiger else (-math.inf, value + 1e-9)
        got = _bagh_value(state.play(move), depth - 1, estimate, alpha, beta, count)
        if value is None or (got > value if tiger else got < value):
            best, value = [move], got
        elif got == value:
            best.append(move)
    return chance.choice(best)


def _bagh_game(tigers, goats, seed, limit=100):
    """tigers and goats: (estimate, depth). Returns the winner, the last position, the number of moves and the counted positions."""
    chance, state, count = random.Random(seed), Bagh(), [0]
    for n in range(limit):
        if state.over() or not state.moves():
            break
        state = state.play(_bagh_move(state, (tigers if state.player == "T" else goats)[1], (tigers if state.player == "T" else goats)[0], count, chance))
    else:
        n = limit
    return state.over() or "draw", state, n, count[0]


def _bagh_picture(state, size=250):
    k, m = (size - 50) / 4, 25
    at = lambda i: (m + i % 5 * k, m + i // 5 * k)
    roads = "".join(f"M{at(i)[0]:.0f} {at(i)[1]:.0f}L{at(one)[0]:.0f} {at(one)[1]:.0f}" for i in range(25) for one, _ in _NEAR[i] if one > i)
    out = [f"<rect width='{size}' height='{size}' rx='12' fill='#dcb37a'/><path d='{roads}' stroke='#7a5230' stroke-width='2' fill='none'/>"]
    for i, sign in enumerate(state.points):
        x, y = at(i)
        if sign == "T":
            out.append(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='15' fill='#e8862b' stroke='#4a2b10' stroke-width='2.5'/><path d='M{x - 8:.0f} {y - 9:.0f}l5 5M{x:.0f} {y - 12:.0f}v7M{x + 8:.0f} {y - 9:.0f}l-5 5' stroke='#4a2b10' stroke-width='3' stroke-linecap='round'/><circle cx='{x - 5:.0f}' cy='{y:.0f}' r='2.2' fill='#1c2b4b'/><circle cx='{x + 5:.0f}' cy='{y:.0f}' r='2.2' fill='#1c2b4b'/><path d='M{x - 5:.0f} {y + 6:.0f}q5 4 10 0' stroke='#4a2b10' stroke-width='2' fill='none'/>")
        elif sign == "G":
            out.append(f"<circle cx='{x:.0f}' cy='{y:.0f}' r='11' fill='#fff' stroke='#5c6c86' stroke-width='2.5'/><path d='M{x - 7:.0f} {y - 8:.0f}q-5 -6 -1 -9M{x + 7:.0f} {y - 8:.0f}q5 -6 1 -9' stroke='#5c6c86' stroke-width='2.5' fill='none' stroke-linecap='round'/>")
    return f"<svg width='{size}' height='{size}' viewBox='0 0 {size} {size}' style='display:block'>{''.join(out)}</svg>"


def show_game(estimate, tigers=2, goats=2, seed=1, other=None):
    """One game of the program against itself. The numbers are the depth of the search for each side."""
    waiting = _open(estimate)
    if waiting:
        return print(f"TODO     {waiting}")
    try:
        end, state, n, count = _bagh_game((estimate, tigers), (other or estimate, goats), seed)
    except Exception as error:
        return print(f"The game stopped: {_message(error)}")
    eaten, _, trapped = state.features()
    text = {"tigers": "The tigers win.", "goats": "The goats win.", "draw": "A draw: nobody has won after 100 moves."}[end]
    _card(f"<div style='display:flex;gap:22px;align-items:center;flex-wrap:wrap'>{_bagh_picture(state)}<div><b>{text}</b><br>{n} moves<br>{eaten} of 5 goats eaten<br>{trapped} of 4 tigers trapped<br><span style='color:{SOFT}'>{count:,} calculated positions</span></div></div>",
          f"Tigers think {tigers} ahead, goats think {goats} ahead")


def bagh_matches(pairs, games=10):
    """pairs: {name: ((estimate, depth) of the tigers, (estimate, depth) of the goats)}. Draws one table."""
    rows = []
    for name, (tigers, goats) in pairs.items():
        waiting = _open(tigers[0], goats[0])
        if waiting:
            return print(f"TODO     {name}: {waiting}")
        try:
            ends = [_bagh_game(tigers, goats, seed)[0] for seed in range(games)]
        except Exception as error:
            return print(f"{name}: {_message(error)}")
        rows.append((_esc(name), *(f"{ends.count(side)}" for side in ("tigers", "goats", "draw"))))
    table(rows, ["Tigers win", "Goats win", "Draw"], first="Tigers against goats", title=f"{games} games each")


# ------------------------------------------------------------------ checks of Lab 4
NEAR_END = "XOXOOX..."           # X moves. Square 6 loses, 7 is a draw and 8 wins.


def check_rules(moves, result):
    def test():
        got = moves("XO.XO.X.O")
        if got == [0, 1, 3, 4, 6, 8]:
            return 'your list contains the squares that are taken. A free square has a dot: board[square] == "."'
        if got == list(range(9)):
            return 'your list contains every square. Line 1 must ask: board[square] == "."'
        if got != [2, 5, 7]:
            return f"the free squares of XO.XO.X.O are 2, 5 and 7, but your code says {got}"
        after = result(EMPTY, 4), result("....X....", 0)
        if any(not isinstance(b, str) for b in after):
            return "the new board must be a text of nine signs"
        if any(len(b) != 9 for b in after):
            return f"the new board has {len(after[0])} signs and not 9. The last piece begins behind the square: board[move + 1:]"
        if after[1].startswith("X"):
            return "the wrong player moves. turn(board) gives the sign of the player whose turn it is"
        return None if after == ("....X....", "O...X....") else f"after the move 4 the empty board must be ....X...., but it is {after[0]}"
    return _check("Task 1", test, "Your program knows the legal moves and what they do.", moves, result)


def _wrong_value(function, name, lines):
    """The usual mistakes of minimax and alpha-beta, found on boards near the end."""
    tests = {NEAR_END: 1, "XOXOOXX..": -1, "XOXOOX.X.": 0, "X.O.X.O.." : 1, "XX.OO....": 1, "XO.......": 1, "X...O....": 0}
    for board, want in tests.items():
        try:
            got, n = _counted(function, lambda f: f(board), 60_000)
        except RecursionError:
            return f"{name} calls itself for ever. Does result() put a new sign on the board?"
        except TypeError:
            return f"{name} must return one number, not a list. {lines}"
        if got is None:
            return f"{name} returns nothing for the board {board}. Look at {lines}"
        if got != want:
            return f"the board {board} ({turn(board)} moves) has the value {str(want) if want < 1 else '+1'}, but your function says {got}. {lines}"
    return None


def check_minimax(minimax):
    def test():
        return _wrong_value(minimax, "minimax", "Line 3: X takes max(values). Line 4: O takes min(values)")
    return _check("Task 2", test, "X takes the largest value, O the smallest one.", minimax)


def check_best(best_move):
    def test():
        if best_move(NEAR_END) != 8:
            return f"on the board {NEAR_END} X wins with square 8, but your function takes {best_move(NEAR_END)}. The key is the value of the board AFTER the move: minimax(result(board, move))"
        got = best_move("XOXOOXX..")
        if got != 7:
            return f"on the board XOXOOXX.. O wins with square 7, but your function takes {got}"
        got = best_move("X........")                 # here the next move does not end the game, so only a look at all answers helps
        return None if got == 4 else f"after X........ O must take the centre, square 4, but your function takes {got}. It must look to the end of the game: minimax(result(board, move))"
    return _check("Task 3", test, "The program plays the move with the best value.", *_parts(best_move))


def check_alphabeta(alphabeta):
    def test():
        problem = _wrong_value(alphabeta, "alphabeta", "Line 6: beta = min(beta, value). Line 7: stop if alpha >= beta")
        if problem:
            return problem
        _, n = _counted(alphabeta, lambda f: f("X...O...."), 60_000)
        if n >= 1500:
            return f"the values are right, but your search looks at {n:,} positions and cuts too little. O must lower beta and stop if alpha >= beta"
        return None
    return _check("Task 4", test, "The same values with much less work.", alphabeta)


def check_estimate_bagh(estimate):
    def test():
        a, b, c, d = estimate(0, 0, 0), estimate(1, 0, 0), estimate(0, 1, 0), estimate(0, 0, 1)
        if not all(isinstance(v, (int, float)) for v in (a, b, c, d)):
            return "the function must return one number"
        if b <= a:
            return "an eaten goat is good for the tigers, so it must make the number larger"
        if d >= a:
            return "a trapped tiger is bad for the tigers, so it must make the number smaller. Use a minus sign"
        if c < a:
            return "a goat in danger is good for the tigers, so it must not make the number smaller"
        return None
    return _check("Task 5", test, "Your program can judge a position of Bagh-Chal.", estimate)
