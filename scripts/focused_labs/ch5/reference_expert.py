def forward_chain(rules, memory):
    """Fire every rule whose conditions are all known, until no rule adds a new fact. Return the memory."""
    while True:
        fired = False
        for rule in rules:                                            # match
            if rule.conclusion not in memory and all(c in memory for c in rule.conditions):
                memory.add(rule.conclusion, rule)                     # act
                fired = True
        if not fired:                                                 # nothing new: stop
            return memory


def backward_chain(rules, memory, goal, seen=frozenset()):
    """Can goal be proved from the facts in memory with the rules?"""
    if goal in memory:                                                # 1. a known fact
        return True
    if goal in seen:                                                  #    a circle: A needs B, B needs A
        return False
    for rule in rules:                                                # 2. a rule that concludes the goal
        if rule.conclusion == goal:
            if all(backward_chain(rules, memory, c, seen | {goal}) for c in rule.conditions):
                return True
    return False                                                      # 3. no way to prove it


def get_value(kb, frame, slot):
    """The value of slot in frame, inherited along the is_a chain. The nearest frame wins. None if no frame has it."""
    while frame is not None:
        slots = kb.slots(frame)
        if slot in slots:
            return slots[slot]
        frame = slots.get("is_a")
    return None


def is_kind_of(kb, frame, category):
    """Is frame the category itself, or below it in the is_a chain?"""
    while frame is not None:
        if frame == category:
            return True
        frame = kb.slots(frame).get("is_a")
    return False
