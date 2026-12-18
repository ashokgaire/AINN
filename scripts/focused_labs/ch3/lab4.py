from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_04_Adversarial_Search_Minimax_and_Alpha_Beta"
REF = "reference_game.py"


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(4, "Adversarial search: minimax and alpha–beta pruning",
                "Now there is an opponent. MAX wants a large result, MIN a small one, and they move in turns. You write "
                "**minimax**, which looks at the whole game tree, and **alpha–beta**, which gets the same answer while it "
                "skips parts of the tree. First on the trees of the lecture, then on tic-tac-toe.",
                [("0–8 min", "Game trees", "nothing: look"),
                 ("8–38 min", "**Part 1** Minimax", "`minimax_value`, `minimax_decision`"),
                 ("38–70 min", "**Part 2** Alpha–beta pruning", "`alphabeta_value`, `alphabeta_decision`"),
                 ("70–75 min", "Finish", "your comparison")]),

        md("""---
## Game trees (0–8 min)

▲ MAX is to move, ▼ MIN is to move, ■ is the end of the game with its **utility**: how good this end is for MAX. A state is the way from the root: `()` is the root, `(0,)` its left child, `(0, 2)` the right child of that.

| You ask | You get |
|---|---|
| `game.to_move(state)` | `"MAX"` or `"MIN"` |
| `game.is_terminal(state)` | `True` if the game is over |
| `game.utility(state)` | the number at the end, only when it is over |
| `game.actions(state)` | the moves: `[0, 1, 2]`, from the left |
| `game.result(state, action)` | the state after the move |

Your functions get `game` and `state` and use only these five. Tic-tac-toe later has exactly the same five methods. `is_terminal(state)` counts as a **visit** of a node."""),
        code('tree("slide")\ntree("deep")'),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Minimax (8–38 min)

**The steps**

1. If the state is terminal, return its **utility**.
2. Otherwise compute the minimax value of every child (call the algorithm again on it).
3. If MAX is to move, return the **largest** child value.
4. If MIN is to move, return the **smallest** child value.
5. At the root: play the action whose child has the largest value.

**Rules for your code**

- `minimax_value(game, state)` follows steps 1 to 4. It calls itself for every child, `game.result(state, a)`.
- `minimax_decision(game, state)` is step 5. It returns the **action**, not the value. Make it work for both players: the largest child for MAX, the smallest for MIN (in tic-tac-toe your function also plays O)."""),
        q("Q1 · predict.", "Calculate the tree `slide` by hand: the value of A, B, C and of the root. Which move is best?",
          "A = min(3, 12, 8) = 3, B = min(2, 4, 6) = 2, C = min(14, 5, 2) = 2. The root is MAX: max(3, 2, 2) = 3. The best move is 0, to A."),
        task(solution, "# Part 1: write minimax_value and minimax_decision. Then run this cell.",
             stub("minimax_value", "game, state", "The minimax value of state.") + "\n\n\n" +
             stub("minimax_decision", "game, state", "The best action in state: the largest child value for MAX, the smallest for MIN."),
             REF, ["minimax_value", "minimax_decision"], "check_minimax(minimax_value, minimax_decision)"),
        hints("""`values = [minimax_value(game, game.result(state, a)) for a in game.actions(state)]`. Then return `max(values)` or `min(values)`.""",
              """In `minimax_decision`, `max(game.actions(state), key=...)` returns the action with the largest value. The key is a function of the action: `lambda a: minimax_value(game, game.result(state, a))`."""),
        q("Q2 · explain.", "Play the animation of the tree `deep`. In which order are the nodes visited? When does a node get its value?",
          "Left first and down to a leaf, like depth-first search: root, A, D, the leaves 3 and 0, then E, and so on. A node gets its value only when all its children have one, on the way back up. The root has the value 11 and the best move is to B."),
        md("### Tic-tac-toe\n\nYour `minimax_decision` plays both sides, X (MAX) and O (MIN), from the empty board. Then: how many nodes does it visit for the first move alone?"),
        code('play(minimax_decision)\ncount_nodes(minimax_decision)'),
        q("Q3 · explain.", "How does the game end, and why? How many nodes did minimax visit for the first move?",
          "A draw. Both players play perfectly, and tic-tac-toe is a draw with perfect play. For the first move minimax visits 549,945 nodes: the whole game tree."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: Alpha–beta pruning (38–70 min)

**α** is the best value that MAX can already be sure of on the way to this node, **β** the best for MIN. When α ≥ β, the players will never let the game come here, so the other children need not be looked at.

**The steps**

1. Call value(root, α = −∞, β = +∞).
2. At a terminal state return its utility.
3. At a **MAX** node: v = −∞. For each child: v = max(v, value(child, α, β)), then α = max(α, v). If **α ≥ β**, stop: skip the other children. Return v.
4. At a **MIN** node: v = +∞. For each child: v = min(v, value(child, α, β)), then β = min(β, v). If **α ≥ β**, stop. Return v.
5. At the root: play the action with the largest value. It is the same as with minimax.

**Rules for your code**

- `alphabeta_value(game, state, alpha=-math.inf, beta=math.inf)`: pass this node's α and β down to every child.
- `alphabeta_decision(game, state)`: go through the root's children like a MAX (or MIN) node. Pass the α (or β) that you have so far to each child, and remember the action of the best value."""),
        q("Q4 · predict.", "In the tree `slide`, which leaves will alpha–beta never look at? Why is it safe to skip them?",
          "The leaves 4 and 6 under B. After A, MAX is sure of 3 (α = 3). The first leaf of B is 2, so B is worth at most 2 for MAX (β = 2 ≤ α). Whatever 4 and 6 are, MAX will choose A, so they cannot change the result."),
        task(solution, "# Part 2: write alphabeta_value and alphabeta_decision. Then run this cell.\nimport math",
             stub("alphabeta_value", "game, state, alpha=-math.inf, beta=math.inf", "The minimax value of state, found with alpha-beta pruning.") + "\n\n\n" +
             stub("alphabeta_decision", "game, state", "The best action in state, found with alpha-beta pruning."),
             REF, ["alphabeta_value", "alphabeta_decision"], "check_alphabeta(alphabeta_value, alphabeta_decision)"),
        hints("""At a MAX node: `v = -math.inf`, then `for a in game.actions(state):` with the three lines of step 3, the last one `if alpha >= beta: break`. A MIN node is the mirror.""",
              """`alphabeta_decision` for MAX: `alpha, best = -math.inf, None`. For each action `v = alphabeta_value(game, game.result(state, a), alpha, math.inf)`; if `best is None or v > alpha`: `best, alpha = a, v`. For MIN the mirror with β."""),
        q("Q5 · explain.", "Play the animation of the tree `deep`. The line below the tree shows α and β. Find one cut at a MIN node and one at a MAX node, and explain each with α and β.",
          "A cut at a MAX node: in A, after D = 3, β = 3. The first leaf of E is 7, so v = 7 ≥ β = 3: MIN at A will never let the game reach E, and the leaves 2 and 11 are pruned. (The same happens at G: 12 ≥ β = 11, the leaf 1 is pruned.) "
          "A cut at a MIN node: after B the root has α = 11. In C, H gives 4, so β = 4 ≤ α = 11: MAX will never choose C, and I with its leaves 9 and 2 is pruned. Six nodes are pruned in all, and the value of the root is still 11."),
        md("### Tic-tac-toe again"),
        code('count_nodes(minimax_decision, alphabeta_decision)\nplay(alphabeta_decision)'),
        q("Q6 · explain.", "How many nodes does each search visit for the first move, and how much faster is alpha–beta? Do both choose the same move?",
          "Minimax 549,945 nodes, alpha–beta 18,296: about 30 times fewer, and it is about 30 times faster. Both choose the same move and get the same value: pruning never changes the result, it only skips work."),
        md("""### Optional: play against your program

You are O. Type the number of a free square (0 1 2 / 3 4 5 / 6 7 8). If you win, your decision function has a mistake."""),
        code("# play_against(alphabeta_decision)"),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (70–75 min)"),
        q("Q7 · conclude.", "In the best case alpha–beta visits about b<sup>d/2</sup> instead of b<sup>d</sup> nodes. What must be true about the order of the children for this best case? A chess program can search 8 moves deep with minimax. About how deep with alpha–beta in the same time?",
          "The best child must come first: then α and β get their final values early and the most branches are cut. With b<sup>d/2</sup> nodes the program can search about twice as deep in the same time: about 16 moves instead of 8."),
        submission([("Part 1: minimax works (Done), Q1, Q2, Q3", 9),
                    ("Part 2: alpha–beta works (Done), Q4, Q5, Q6", 12),
                    ("Q7: conclusion", 4)]),
    ]
