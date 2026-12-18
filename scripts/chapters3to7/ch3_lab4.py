"""Chapter 3, Lab 4: Play to win with minimax (75 minutes)."""
from .parts import HOW, art, checkpoint, code, fold, md, part, report, setup, submit

NAME = "Lab_04_Play_to_Win_with_Minimax"
TASKS = {
    "# TODO Task 1": ('''
# TODO Task 1: replace the three dots ... Then run this cell.
# A board is a text with nine signs, for example "XO.......". A dot is a free square.

def moves(board):
    """The numbers of all free squares."""
    # TODO line 1: is this square free? Use board[square] == "."
    return [square for square in range(9) if ...]


def result(board, move):
    """The new board. turn(board) is the sign of the player who moves."""
    # TODO line 2: the board before the square, the new sign, the board behind it. Use board[:move] + turn(board) + board[move + 1:]
    return ...


check_rules(moves, result)                           # given: shows Done, or the line to look at
''', ['board[square] == "."', "board[:move] + turn(board) + board[move + 1:]"]),
    "# TODO Task 2": ('''
# TODO Task 2: replace the three dots ... Then run this cell.

def minimax(board):
    """The value of this board, if both sides play as well as possible."""
    if game_over(board):
        return utility(board)                        # given: +1, 0 or -1
    values = [minimax(result(board, move)) for move in moves(board)]
    if turn(board) == "X":
        # TODO line 3: X wants a large value. Use max(values)
        return ...
    # TODO line 4: O wants a small value. Use min(values)
    return ...


check_minimax(minimax)                               # given: shows Done, or the line to look at
''', ["max(values)", "min(values)"]),
    "# TODO Task 3": ('''
# TODO Task 3: replace the three dots ... Then run this cell.

def best_move(board):
    """The square that the program plays."""
    choose = max if turn(board) == "X" else min      # given: X takes the largest value, O the smallest one

    def value_after(move):
        # TODO line 5: the value of the board after this move. Use minimax(result(board, move))
        return ...

    return choose(moves(board), key=value_after)


check_best(best_move)                                # given: shows Done, or the line to look at
''', ["minimax(result(board, move))"]),
    "# TODO Task 4": ('''
# TODO Task 4: replace the three dots ... Then run this cell.

def alphabeta(board, alpha=-2, beta=2):
    """The same value as minimax. Branches that can not change the result are skipped."""
    if game_over(board):
        return utility(board)

    if turn(board) == "X":                           # given: the side of X is finished
        value = -2
        for move in moves(board):
            value = max(value, alphabeta(result(board, move), alpha, beta))
            alpha = max(alpha, value)                # X is sure of at least this value
            if alpha >= beta:
                break                                # O will never come to this board
        return value

    value = 2                                        # now the side of O, as in a mirror
    for move in moves(board):
        value = min(value, alphabeta(result(board, move), alpha, beta))
        # TODO line 6: O is sure of at most this value. Use min(beta, value)
        beta = ...
        # TODO line 7: is the window closed? Use alpha >= beta
        if ...:
            break
    return value


check_alphabeta(alphabeta)                           # given: shows Done, or the line to look at
''', ["min(beta, value)", "alpha >= beta"]),
    "# TODO Task 5": ('''
# TODO Task 5: replace the three dots ... Then run this cell.

def estimate(eaten, danger, trapped):
    """How good is this position for the tigers? A large number is good for the tigers."""
    # TODO line 8: goats that were eaten, goats in danger, and minus trapped tigers. Use 100 * eaten + 12 * danger - 40 * trapped
    return ...


check_estimate_bagh(estimate)                        # given: shows Done, or the line to look at
''', ["100 * eaten + 12 * danger - 40 * trapped"]),
}

TREES = {
    "First tree": {"shape": [3, 3], "leaves": [4, 11, 6, 3, 15, 9, 7, 5, 8]},
    "Deep tree": {"shape": [2, 2, 2, 2], "leaves": [8, 4, 5, 1, 5, 4, 6, 5, 8, 3, 1, 6, 2, 1, 3, 9]},
}
SIMULATIONS = {"gametree": {
    "trees": TREES, "modes": ["minimax", "alphabeta"],
    "experiments": [
        {"id": "A", "name": "The tempting 15", "tree": "First tree", "mode": "minimax", "need": ["minimax"],
         "observe": "You are <b>MAX</b>. You choose A, B or C, and then <b>MIN</b> chooses one of three results. Under B there is a 15.",
         "ask": "Which move is the best one for MAX?",
         "options": ["A", "B, because of the 15", "C"], "answer": 2,
         "steps": ["Press <b>Step</b> several times. Every triangle gets a value when all its branches are finished.", "Press <b>Run</b> to see the end."],
         "explain": "C, and its value is 5. After B, MIN does not give you the 15 but the 3. The values of the three moves are 4, 3 and 5. MAX asks: <b>what is the worst that can happen after this move?</b> and takes the move with the best answer."},
        {"id": "B", "name": "Not every leaf", "tree": "First tree", "mode": "alphabeta", "need": ["alphabeta"],
         "observe": "The same tree, now with two more numbers: <b>α</b> is what MAX is sure of, <b>β</b> is what MIN is sure of.",
         "ask": "How many of the 9 leaves must be looked at?",
         "options": ["All 9", "7", "3"], "answer": 1,
         "steps": ["Press <b>Step</b> until the first <b>Cut</b>. Read the reason.", "Press <b>Run</b>. Compare value and move with experiment A."],
         "explain": "7. After A, MAX is sure of 4. The first leaf under B is 3, so B is worth 3 or less. The 15 and the 9 are not important any more, and the search never sees them. Value and move are the same as before."},
        {"id": "C", "name": "The order counts", "tree": "First tree", "mode": "alphabeta", "sort": "best", "need": ["alphabeta, best first", "alphabeta, worst first"],
         "observe": "The same nine numbers, but now the best move of each side stands on the left.",
         "ask": "How many leaves are necessary now?",
         "options": ["Fewer than 7", "Also 7", "More than 7"], "answer": 0,
         "steps": ["Press <b>Run</b>.", "Press <b>Worst moves first</b> and run it again."],
         "explain": "Only 5 with the best moves first, and all 9 with the worst moves first. The value is always 5. So a good guess about the next move saves a lot of time, and a bad guess does no harm to the answer."},
        {"id": "D", "name": "Deeper", "tree": "Deep tree", "mode": "minimax", "need": ["minimax", "alphabeta"],
         "observe": "Four levels: MAX, MIN, MAX, MIN. There are 16 leaves.",
         "ask": "How many leaves will alpha–beta look at?",
         "options": ["All 16", "About 9", "Fewer than 5"], "answer": 1,
         "steps": ["Run <b>Minimax</b>.", "Choose <b>With alpha–beta</b> and run it. Look for a cut that removes more than one leaf."],
         "explain": "9 of 16. The last cut removes four leaves at once: move A is worth 4, and after the first half of B, MIN can already reach 3 there. So the second half of B can not help MAX any more. In deeper trees such cuts remove whole regions, and the search can look further ahead in the same time."},
    ]}}

CHECKPOINT = [
    {"type": "predict", "q": "O moves now. Which value does minimax give to this board?", "code": ["values = [1, 0, 1]", 'if turn(board) == "X":', "    return max(values)", "return min(values)"],
     "options": ["1", "0", "2"], "answer": 1, "explain": "O takes the smallest value, and this is 0: a draw."},
    {"type": "debug", "q": "This program is X. It plays terrible moves. Which line is wrong?", "code": ["def best_move(board):", "    def value_after(move):", "        return minimax(result(board, move))", "    return min(moves(board), key=value_after)"], "answer": 3,
     "explain": "X must take the move with the largest value, so it must be max. With min, the program always takes the move that is worst for X."},
    {"type": "mcq", "q": "Alpha–beta returns another value than minimax for the same board. What is the reason?", "options": ["It is only an estimate", "The order of the moves is bad", "There is a mistake in the code", "The board is too large"], "answer": 2,
     "explain": "Both must always give the same value. This is why you can use minimax as a test for your alpha–beta."},
    {"type": "mcq", "q": "Why does a chess program need an evaluation function?", "options": ["It can not search to the end of the game", "The rules are too difficult", "Alpha–beta does not work for chess", "To count its pieces for the user"], "answer": 0,
     "explain": "The tree is far too large. The program stops at a certain depth and estimates how good the position is."},
]


def cells():
    return [
        md("""
# Lab 4: Play to win with minimax

**CMP 342 Artificial Intelligence and Neural Network, Chapter 3: Problem Solving and Search**<br>
BE Software Engineering, NCIT · 75 minutes · 25 marks

In the first three labs the world waited for the robot. Today somebody answers every move and wants the opposite of what you want. You write a program for tic-tac-toe that never loses. Then you make it thirty times faster, and you use the same idea for **Bagh-Chal**, the game of the tigers and the goats.
"""),
        art("think_twice", "A tic-tac-toe board with three free squares. X looks at the three moves and at the answers of O. The values minus one, zero and plus one go up the tree. X takes the largest value, O the smallest one."),
        md("""
**After this lab you can**

- describe a game with moves, a result and a value at the end,
- calculate the value of a game tree on paper and in Python,
- explain with α and β why a branch can be skipped,
- write an evaluation for a game that is too large to calculate to the end.

| Time | Part | What you do |
|---|---|---|
| 0–15 min | **Part 1** The rules | play against your neighbour, write the moves |
| 15–30 min | **Part 2** Think one move further | four experiments in the simulation |
| 30–46 min | **Part 3** A program that never loses | minimax, and you play against it |
| 46–58 min | **Part 4** Do not look at everything | alpha–beta and the order of the moves |
| 58–70 min | **Part 5** Tigers and goats | a depth limit and your own evaluation |
| 70–75 min | Finish | your conclusion, the checkpoint |

**Short of time?** Do the experiments A, B and C in class. D and the tournament of your own evaluation can be done at home.
"""),
        md(HOW),
        *setup(),
        md("""
---
## Part 1: The rules (5–15 min)

Play two games of tic-tac-toe on paper against your neighbour, and change who begins.

**TODO 1, write.**

- *Results of our two games:*
- *Is there a first move with which you can always win?* (yes / no / I do not know)

The program writes a board as a text with nine signs, read like a page. The squares have the numbers 0 to 8. **X always begins.**
"""),
        code('show_board(EMPTY, "X...O....", "XOXOOX...", title="Three boards: ......... , X...O.... and XOXOOX...")'),
        md("""
A game has the same parts as a search problem, and some new ones. These are ready for you: `turn(board)` says who moves, `game_over(board)` says if the game has ended, and `utility(board)` gives the value of a finished game: **+1** if X has won, **−1** if O has won, **0** for a draw.

> **TODO, Task 1.** Write the legal moves and what they do.
"""),
        code(TASKS["# TODO Task 1"][0]),
        md(fold("Hint", "`\"abcdef\"[:2]` is `\"ab\"` and `\"abcdef\"[3:]` is `\"def\"`. If you put an x between them, you get `\"abxdef\"`: the sign with the number 2 was replaced.") + "\n\n"
           + part(TASKS, 1, "`result` does not change the old board, it makes a new one. The program will try thousands of moves *in its head*, and the real board must stay as it is.")),
        md("""
---
## Part 2: Think one move further (15–30 min)

Look at the picture at the top once more, and begin at the bottom. Then do the experiments **A to D**: observe, predict, experiment, explain. MAX is the player who wants a large number, MIN wants a small one.
"""),
        code('simulation("gametree")'),
        md("""
**TODO 2, write.** One row for each experiment.

| Experiment | My prediction | Result | Why |
|---|---|---|---|
| A The tempting 15 | | move: __ , value: __ | |
| B Not every leaf | | __ of 9 leaves | |
| C The order counts | | best first: __ , worst first: __ | |
| D Deeper | | __ of 16 leaves | |

**On paper.** The leaves are `6, 8, 2 | 5, 7, 9 | 4, 1, 3`. MAX moves first, then MIN.

- *Values of the three moves: __ , __ , __ . MAX plays __ .*
- *Alpha–beta from left to right skips these leaves:*

Check it: choose **Free play**, the `First tree`, click on each leaf and write your number.
"""),
        md("""
---
## Part 3: A program that never loses (30–46 min)

> **TODO, Task 2.** Write the heart of the program. The function calls itself: the value of a board comes from the values of the boards after it.
"""),
        code(TASKS["# TODO Task 2"][0]),
        md(fold("Hint", "X is the player MAX, O is the player MIN. `max([3, 8, 5])` is 8.") + "\n\n"
           + part(TASKS, 2, "The last moves are calculated first. Then the values go up, from board to board, and at every level another player chooses.")),
        md("""
**TODO 3, predict.** On this board X moves, and three squares are free. *Which value has square 6? __ Square 7? __ Square 8? __* Then run the cell.
"""),
        code('show_values(minimax, "XOXOOX...")'),
        md("""
Now the question from Part 1. The program calculates **every** possible game from the empty board. This takes some seconds.
"""),
        code('''
show_values(minimax, EMPTY, "Is there a first move that always wins?")

show_values(minimax, "X........", "X has taken a corner. What must O do?")
'''),
        md("""
**TODO 4, write.**

- *The best first move for X is* ______ *, because*
- *After X has taken a corner, O may only play on __ . All other answers lose.*

> **TODO, Task 3.** Let the program choose a move.
"""),
        code(TASKS["# TODO Task 3"][0]),
        md(fold("Hint", "First make the move: `result(board, move)` is the new board. Then ask for the value of this new board.") + "\n\n"
           + part(TASKS, 3, "The program looks at the board **after** each move. The value of the board before the move is the same for all moves, so it would not help.")),
        code('tournament({"Minimax": best_move, "Random": random_player})'),
        md("""
**Now you.** You are X. Write your first move into the list and run the cell. The program answers. Add your second move behind the first one, for example `[4, 2]`, and run the cell again.
"""),
        code('''
# TODO 5: can you win?
play(best_move, [4])
'''),
        md("""
**TODO 5, write.**

- *My result in three games:*
- *The program sometimes does not win against the random player although it could have won faster. Which information is missing in the values +1, 0 and −1?*
"""),
        md("""
---
## Part 4: Do not look at everything (46–58 min)

Minimax calculates 549 946 positions for the empty board. Most of them can not change the answer.

> **TODO, Task 4.** The side of X is finished. Write the side of O. It is the same in a mirror.
"""),
        code(TASKS["# TODO Task 4"][0]),
        md(fold("Hint", """
6. X raises α with `max`. O lowers β. Which function gives the smaller one of two numbers?
7. The condition is the same for both sides: the window between α and β is empty.
""") + "\n\n" + part(TASKS, 4, """
- **Line 6** remembers what O can already reach. O will not accept anything that is larger.
- **Line 7** stops this board. If β is not larger than α, X has a better move somewhere else and will never come here.""")),
        md("""
**TODO 6, predict.** *For the empty board, alpha–beta needs about __ positions and not 549 946.*
"""),
        code('''
count_positions({"Minimax": minimax, "Alpha–beta": alphabeta},
                {"empty": EMPTY, "X in the centre": "....X...."})
'''),
        md("""
The search tries the moves in the order 0, 1, 2 … 8. Now we change only this order.
"""),
        code('''
order_table(alphabeta, {
    "0, 1, 2 … 8": [0, 1, 2, 3, 4, 5, 6, 7, 8],
    "centre, corners, edges": [4, 0, 2, 6, 8, 1, 3, 5, 7],
    "edges, corners, centre": [1, 3, 5, 7, 0, 2, 6, 8, 4],
})
'''),
        md("""
**TODO 7, write.**

- *Alpha–beta needs only one position in __ . The value is* (the same / different)*, because*
- *The best order needs __ positions, the worst one __ . The centre should come first, because*
"""),
        md("""
---
## Part 5: Tigers and goats (58–70 min)

**Bagh-Chal** is played on 25 points. Four tigers stand in the corners. The goats are placed one after the other, and after all 20 are placed, they may move. A tiger eats a goat by jumping over it. Tigers win with **five eaten goats**. Goats win if **no tiger can move**.

A game has often more than 60 moves, so no computer can calculate it to the end in a short time. The program looks only **two moves** ahead and then **estimates** the position. The search is ready: it is alpha–beta with a depth limit. The estimate comes from you.

> **TODO, Task 5.** Write the evaluation. Look at it as a tiger: what is good, what is bad?
"""),
        code(TASKS["# TODO Task 5"][0]),
        md(fold("Hint", "A goat in the stomach is certain, so it counts most. A goat in danger can still run away. A trapped tiger is bad for the tigers, so it needs a minus sign.") + "\n\n"
           + part(TASKS, 5, "It is a heuristic, as in Lab 2: a cheap guess in the place of an exact calculation. Other numbers are possible too. You can test them in a moment.")),
        code('''
show_game(estimate, tigers=2, goats=2)

bagh_matches({
    "Depth 2 against depth 2": ((estimate, 2), (estimate, 2)),
    "Depth 3 against depth 1": ((estimate, 3), (estimate, 1)),
    "Depth 1 against depth 3": ((estimate, 1), (estimate, 3)),
}, games=20)
'''),
        md("""
**TODO 8, write.**

- *Looking further ahead helps the side that does it. My proof:*

Now both sides look two moves ahead, but one side has a **simple** evaluation that counts only the eaten goats.

**TODO 9, predict.** *Who wins if the goats have your evaluation, and the tigers have the simple one?*
"""),
        code('''
def simple(eaten, danger, trapped):
    return 100 * eaten


bagh_matches({
    "Simple tigers, simple goats": ((simple, 2), (simple, 2)),
    "My tigers, simple goats": ((estimate, 2), (simple, 2)),
    "Simple tigers, my goats": ((simple, 2), (estimate, 2)),
}, games=20)
'''),
        md("""
**TODO 10, experiment.** Change the three numbers in Task 5, for example a smaller danger or a larger penalty for trapped tigers. Run Task 5 and the last cell again.

| My numbers (eaten, danger, trapped) | My tigers against simple goats | Simple tigers against my goats |
|---|---|---|
| 100, 12, −40 | | |
| | | |
| | | |

*20 games with some luck are few. A difference of one or two wins means* ______ *.*
"""),
        md("""
---
## Finish (70–75 min)

**TODO 11, conclude.** Use your own numbers.

| Idea | What it does | My proof, a number from today |
|---|---|---|
| Minimax | | |
| Alpha–beta | | |
| Good order of moves | | |
| Depth limit with an evaluation | | |

**TODO 12.** A company wants a program for **Call Break**, where nobody sees the cards of the others. *Which parts of your program can stay, and what does not work any more?*

*My answer:*
"""),
        *checkpoint(4),
        md("""
**TODO 13, reflect.**

- *My prediction that was most wrong, and what I learned from it:*
- *The program never loses at tic-tac-toe. Is it intelligent? My opinion and one reason:*
"""),
        md(fold("Challenge for fast students: win faster", """
Minimax does not see a difference between a win now and a win in three moves. Give a quick win a larger value.

```python
def quick(board):
    \"\"\"Like minimax, but a win with many free squares is worth more.\"\"\"
    if game_over(board):
        return utility(board) * (1 + board.count("."))
    values = [quick(result(board, move)) for move in moves(board)]
    return max(values) if turn(board) == "X" else min(values)


for value in (minimax, quick):
    board = "XOOX....."
    print(value.__name__, {move: value(result(board, move)) for move in moves(board)})
```

X can win at once. Compare the two lines: which version sees it? Which square would `best_move` take with `minimax`? Then think: why must a *quick loss* have a smaller value than a slow one?
""") + "\n\n" + fold("Solution of the challenge", """
Minimax gives **+1** to all five squares, so `best_move` takes the first one, square 4. This wins too, but later. `quick` gives **5** to square 6 and at most 3 to the others, so the program closes the column 0, 3, 6 at once.

A loss with many free squares is a quick loss, for example −4. X wants the largest value, so it prefers −2, a loss that comes later. Then the opponent has more chances to make a mistake. The values are still correct: positive means that X wins, negative means that O wins.
""")),
        report("Chapter 3, Lab 4", ["Task 1", "Task 2", "Task 3", "Task 4", "Task 5"]),
        submit("the table of the experiments, your tree on paper, five tasks, the counted positions, the matches and your conclusion", [
            ("The rules of the game (Task 1, TODO 1)", 2), ("Four experiments and the tree on paper (TODO 2)", 6), ("Minimax and the best move (Tasks 2 and 3, TODO 3 to 5)", 5), ("Alpha–beta and the order of the moves (Task 4, TODO 6 and 7)", 5), ("The evaluation for Bagh-Chal (Task 5, TODO 8 to 10)", 4), ("Conclusion and reflection (TODO 11 to 13)", 3)],
            "**Next:** in Chapter 4 the robot gets facts and rules, and it draws conclusions from them."),
    ]


TEXT = [
    ("**TODO 1, write.**", """
- For example: one draw and one win for the player who began.
- Most groups write “I do not know” or “yes, the centre”. The right answer is **no**. You calculate it in Part 3.
"""),
    ("**TODO 2, write.** One row", """
| Experiment | Result | Why |
|---|---|---|
| A The tempting 15 | move: C, value: 5 | MIN answers B with the 3 and not with the 15. The worst results after A, B and C are 4, 3 and 5. |
| B Not every leaf | 7 of 9 leaves | MAX is already sure of 4. The first leaf of B is 3, so the rest of B is not important. |
| C The order counts | best first: 5, worst first: 9 | A good move at the beginning makes α large, and then more branches can be cut. |
| D Deeper | 9 of 16 leaves | One cut near the top removes four leaves at the same time. |

**On paper.** The values are **2, 5 and 1**. MAX plays the second move, **B**, with the value 5. Alpha–beta skips the leaves **1 and 3** under C: after the 4, C can not be better than 5 any more. Under B nothing is cut, because 5, 7 and 9 are all larger than 2.
"""),
    ("**TODO 3, predict.**", "Square 6: **−1** (O answers on 7 and has the column 1, 4, 7). Square 7: **0** (O must answer on 8, then it is a draw). Square 8: **+1** (X has the column 2, 5, 8)."),
    ("**TODO 4, write.**", """
- There is no best first move. All nine squares have the value **0**: if both sides play well, the game is a draw.
- After X has taken a corner, O may only play in the **centre**, square 4. All other squares have the value +1, so X can win.
"""),
    ("**TODO 5, write.**", """
- Against this program the best possible result is a draw.
- The values do not say **how long** it takes to win. A win in one move and a win in five moves are both worth 1. The challenge at the end repairs this.
"""),
    ("**TODO 6, predict.**", "A good guess is everything between 10 000 and 100 000. The result is **18 297**."),
    ("**TODO 7, write.**", """
- One position in **30** (18 297 of 549 946). The value is the same, 0, because only branches that can not change the result are skipped.
- The best order needs **7 275** positions, the worst one **42 094**. The centre should come first because it belongs to four lines. It is often the strongest move, so α and β are close together early and more branches can be cut.
"""),
    ("**TODO 8, write.**", "With depth 3 against depth 1, the tigers win all **20** games. With depth 1 against depth 3, the goats win **11** games, and with equal depth 2 they win only 4."),
    ("**TODO 9, predict.**", "The goats do not lose any game: 8 wins and 12 draws. With the simple evaluation on both sides, they lost 7 of 20. They search exactly as deep as before. Only the knowledge in the evaluation is different."),
    ("**TODO 10, experiment.**", """
| My numbers | My tigers against simple goats | Simple tigers against my goats |
|---|---|---|
| 100, 12, −40 | 18 wins, 2 draws | 8 wins of the goats, 12 draws |
| 100, 30, −40 | 20 wins | 8 wins of the goats, 12 draws |
| 100, 0, −40 | 13 wins, 6 draws, 1 loss | 12 wins of the goats, 4 draws, 4 losses |
| 100, 12, 0 | 16 wins, 4 draws | 7 wins of the goats, 13 draws |

The number for goats **in danger** is important: without it, the tigers win fewer games. The goats win more games without it, but they also lose four. The other changes make a small difference.

With 20 games, a difference of one or two wins can be **luck**. For a serious answer we need several hundred games.
"""),
    ("**TODO 11, conclude.**", """
| Idea | What it does | My proof |
|---|---|---|
| Minimax | finds the best move against a perfect opponent | no loss in any game of the tournament, as X and as O |
| Alpha–beta | gives the same value with less work | 18 297 positions and not 549 946 |
| Good order of moves | makes more cuts possible | 7 275 positions with the centre first, 42 094 with the edges first |
| Depth limit with an evaluation | makes large games possible, but the result is only an estimate | Bagh-Chal: 18 of 20 wins of my tigers against simple goats, although both look two moves ahead |

**TODO 12.** The rules (`moves`, `result`, the value at the end) can stay in the same form. But the program does not know the cards of the others, so it does not know the position. It would need an average over many possible distributions of the cards, as with the expected utility in Chapter 2. There are also four players and not two.
"""),
    ("**TODO 13, reflect.**", """
- *Most wrong:* for example “the first player can force a win from the centre”. All nine squares have the value 0.
- *Intelligent?* Both answers are possible with a reason. *No:* it only follows a rule and calculates everything, and it does not understand the game. *Yes:* it chooses the best action for its goal in every position, and this is our definition of a rational agent.
"""),
]
CODE = [
    ("# TODO 5: can you win?\nplay(best_move, [4])", "# the best possible result against this program is a draw\nplay(best_move, [4, 2, 3, 7, 8])"),
]
