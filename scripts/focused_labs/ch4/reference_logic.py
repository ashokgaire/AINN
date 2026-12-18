import itertools


def pl_true(sentence, model):
    """Is sentence true in model? model maps every symbol to True or False."""
    if isinstance(sentence, str):                       # a symbol
        return model[sentence]
    op, *args = sentence
    if op == "not":
        return not pl_true(args[0], model)
    if op == "and":
        return all(pl_true(a, model) for a in args)
    if op == "or":
        return any(pl_true(a, model) for a in args)
    if op == "implies":                                 # false only when the premise is true and the conclusion false
        return (not pl_true(args[0], model)) or pl_true(args[1], model)
    if op == "iff":
        return pl_true(args[0], model) == pl_true(args[1], model)
    raise ValueError(f"unknown operator {op}")


def tt_entails(kb, alpha):
    """KB entails alpha if alpha is true in every model in which KB is true."""
    symbols = symbols_in(kb, alpha)
    for values in itertools.product([True, False], repeat=len(symbols)):     # every row of the truth table
        model = dict(zip(symbols, values))
        if pl_true(kb, model) and not pl_true(alpha, model):
            return False                                # a counterexample: KB true, alpha false
    return True


def resolve(ci, cj):
    """All clauses that come from ci and cj by cancelling one complementary pair of literals."""
    resolvents = []
    for literal in ci:
        if negate(literal) in cj:
            resolvents.append(frozenset((ci - {literal}) | (cj - {negate(literal)})))
    return resolvents


def pl_resolution(clauses, query):
    """Does the KB (a set of clauses) entail the literal query? Proof by refutation."""
    clauses = set(clauses) | {frozenset([negate(query)])}        # KB and not query
    new = set()
    while True:
        pairs = [(ci, cj) for ci, cj in itertools.combinations(list(clauses), 2)]
        for ci, cj in pairs:
            resolvents = resolve(ci, cj)
            if frozenset() in resolvents:               # the empty clause: a contradiction
                return True
            new |= set(resolvents)
        if new <= clauses:                              # nothing new: no proof
            return False
        clauses |= new


def joint_probability(bn, assignment):
    """P(x1, ..., xn) = the product of P(xi | parents(Xi)) over all variables."""
    p = 1.0
    for var in bn.variables:
        p *= bn.p(var, assignment[var], assignment)
    return p


def enumeration_ask(bn, X, evidence):
    """P(X | evidence) as a dict {True: ..., False: ...}: sum the joint over the hidden variables, then normalise."""
    hidden = [v for v in bn.variables if v != X and v not in evidence]
    result = {}
    for x in (True, False):
        total = 0.0
        for values in itertools.product([True, False], repeat=len(hidden)):
            assignment = {**evidence, X: x, **dict(zip(hidden, values))}
            total += joint_probability(bn, assignment)
        result[x] = total
    alpha = 1 / (result[True] + result[False])          # normalise
    return {x: alpha * p for x, p in result.items()}
