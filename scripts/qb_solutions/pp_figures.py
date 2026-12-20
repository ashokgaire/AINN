"""Figures shown above past-paper model answers.

Most reuse the question-bank figures (same worked example); FROG_CHAINING is drawn here because the
past-paper answer uses its own example.
"""
from __future__ import annotations

import importlib

from figures import diagram

FROG_CHAINING = diagram(
    {
        "f1": (70, 50, "croaks\n(fact)", {"kind": "env", "w": 100}),
        "f2": (70, 130, "eats flies\n(fact)", {"kind": "env", "w": 100}),
        "r1": (250, 90, "R1: croaks ∧ eats flies\n→ frog", {"kind": "mem", "w": 190}),
        "frog": (420, 90, "frog", {"kind": "goal", "w": 80}),
        "r3": (560, 90, "R3: frog\n→ green", {"kind": "mem", "w": 110}),
        "green": (690, 90, "green\n(goal)", {"kind": "agent", "w": 90, "bold": True}),
        "fw": (380, 18, "forward chaining: facts → rules → new facts → goal", {"shape": "text", "size": 12, "color": "#206962"}),
        "bw": (380, 178, "backward chaining: goal → rule that concludes it → sub-goals → facts",
               {"shape": "text", "size": 12, "color": "#c0612b"}),
    },
    [("f1", "r1"), ("f2", "r1"), ("r1", "frog"), ("frog", "r3"), ("r3", "green"),
     ("green", "r3", "", {"dashed": True, "bend": 40, "color": "#c0612b"}),
     ("r3", "frog", "", {"dashed": True, "bend": 40, "color": "#c0612b"}),
     ("frog", "r1", "", {"dashed": True, "bend": 40, "color": "#c0612b"})],
    760, 200, "Fritz the frog: solid arrows fire rules forward from the facts; dashed arrows show backward chaining "
              "turning the goal into sub-goals.",
)

# past-paper id -> list of (chapter, figure name); chapter 0 means this module
MAP: dict[str, list[tuple[int, str]]] = {
    "c1-turing": [(1, "TURING")],
    "c2-agent-types": [(2, "LEARNING")],
    "c3-water-jug": [(3, "WATER_JUG")],
    "c3-farmer": [(3, "FARMER")],
    "c3-hill-astar": [(3, "LANDSCAPE")],
    "c3-ga": [(3, "GA_CROSSOVER"), (3, "GA_WHEEL")],
    "c3-informed-astar": [(3, "PUZZLE")],
    "c3-sa": [(3, "SA_ACCEPT")],
    "c3-greedy-loop": [(3, "GREEDY_GRAPH")],
    "c3-csp": [(3, "AUSTRALIA")],
    "c4-socrates": [(4, "RESOLUTION_SOCRATES")],
    "c4-kiran": [(4, "RESOLUTION_KIRAN")],
    "c4-bayesnet": [(4, "BAYES_NET")],
    "c4-bayes-janakpur": [(4, "JANAKPUR_TREE")],
    "c4-frames": [(4, "SEMANTIC_NET")],
    "c4-email": [(4, "EMAIL_CHAIN")],
    "c5-architecture": [(5, "ARCHITECTURE")],
    "c5-chaining": [(0, "FROG_CHAINING")],
    "c5-knowledge-acquisition": [(5, "KA_WORKFLOW")],
    "c5-cbr": [(5, "CBR_CYCLE")],
    "c6-ml-types": [],
    "c6-confusion-3class": [(6, "CONFUSION")],
    "c6-overfitting": [(6, "FIT_CURVE")],
    "c6-bnn-ann": [(6, "NEURON")],
    "c6-neuron-output": [(6, "NEURON")],
    "c6-evaluation": [(6, "EVAL_PIPELINE")],
    "c6-perceptron-and": [(6, "PERCEPTRON_BOUNDARY")],
    "c6-slp-mlp": [(6, "XOR_PLOT"), (6, "XOR_NET")],
    "c6-rbf": [(6, "RBF_NET")],
    "c7-cnn": [(7, "CNN_PIPELINE"), (7, "CONV_FIG")],
    "c7-rnn-lstm-gru": [(7, "RNN_UNROLLED"), (7, "LSTM_CELL")],
    "c7-transfer": [(7, "TRANSFER")],
}


def figures_for(pp_id: str) -> str:
    """HTML of the figures for a past-paper question ('' if none)."""
    out = []
    for ch, name in MAP.get(pp_id, []):
        mod = globals() if ch == 0 else vars(importlib.import_module(f"qb_solutions.ch{ch}"))
        out.append(mod[name])
    return "\n".join(out)
