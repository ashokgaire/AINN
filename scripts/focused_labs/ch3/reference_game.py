import math


def minimax_value(game, state):
    if game.is_terminal(state):                                   # 1. the end of the game
        return game.utility(state)
    values = [minimax_value(game, game.result(state, a))           # 2. the value of every child
              for a in game.actions(state)]
    if game.to_move(state) == "MAX":
        return max(values)                                         # 3.
    return min(values)                                             # 4.


def minimax_decision(game, state):
    """5. The action with the best child: the largest value for MAX, the smallest for MIN."""
    best = max if game.to_move(state) == "MAX" else min
    return best(game.actions(state), key=lambda a: minimax_value(game, game.result(state, a)))


def alphabeta_value(game, state, alpha=-math.inf, beta=math.inf):
    if game.is_terminal(state):                                   # 2.
        return game.utility(state)
    if game.to_move(state) == "MAX":                              # 3.
        v = -math.inf
        for a in game.actions(state):
            v = max(v, alphabeta_value(game, game.result(state, a), alpha, beta))
            alpha = max(alpha, v)
            if alpha >= beta:
                break                                              # prune the other children
        return v
    v = math.inf                                                   # 4.
    for a in game.actions(state):
        v = min(v, alphabeta_value(game, game.result(state, a), alpha, beta))
        beta = min(beta, v)
        if alpha >= beta:
            break
    return v


def alphabeta_decision(game, state):
    """5. Like minimax_decision, but every child is searched with the alpha and beta known so far."""
    alpha, beta = -math.inf, math.inf
    best_action = None
    if game.to_move(state) == "MAX":
        for a in game.actions(state):
            v = alphabeta_value(game, game.result(state, a), alpha, beta)
            if best_action is None or v > alpha:
                best_action, alpha = a, max(alpha, v)
    else:
        for a in game.actions(state):
            v = alphabeta_value(game, game.result(state, a), alpha, beta)
            if best_action is None or v < beta:
                best_action, beta = a, min(beta, v)
    return best_action


# ---- the frames of the animation: the same searches, writing down every step
def _trace_minimax(game, state, frames):
    if game.is_terminal(state):
        frames.append({"p": list(state), "t": "leaf", "v": game.utility(state)})
        return game.utility(state)
    frames.append({"p": list(state), "t": "enter"})
    values = [_trace_minimax(game, game.result(state, a), frames) for a in game.actions(state)]
    v = max(values) if game.to_move(state) == "MAX" else min(values)
    frames.append({"p": list(state), "t": "exit", "v": v})
    return v


def _trace_alphabeta(game, state, alpha, beta, frames):
    big = lambda x: 1e9 if x == math.inf else -1e9 if x == -math.inf else x
    if game.is_terminal(state):
        frames.append({"p": list(state), "t": "leaf", "v": game.utility(state), "a": big(alpha), "b": big(beta)})
        return game.utility(state)
    frames.append({"p": list(state), "t": "enter", "a": big(alpha), "b": big(beta)})
    maximise = game.to_move(state) == "MAX"
    v = -math.inf if maximise else math.inf
    cut = False
    actions = game.actions(state)
    for i, a in enumerate(actions):
        w = _trace_alphabeta(game, game.result(state, a), alpha, beta, frames)
        if maximise:
            v, alpha = max(v, w), max(alpha, max(v, w))
        else:
            v, beta = min(v, w), min(beta, min(v, w))
        if alpha >= beta:
            cut = i < len(actions) - 1
            break
    frames.append({"p": list(state), "t": "exit", "v": big(v), "a": big(alpha), "b": big(beta), "cut": cut})
    return v
