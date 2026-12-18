# ------------------------------------------------------------------ the robots of Lab 3, ready to use
class ReflexRobot:
    """Looks only at the percept of this moment."""

    def __call__(self, percept):
        if percept.coins:
            return percept.coins[0]
        for direction in towards(percept.place, percept.goal):
            if direction in percept.free:
                return direction
        return "STOP"


class ModelRobot:
    """Remembers how often it was on each square."""

    def __init__(self):
        self.visits = Counter()

    def __call__(self, percept):
        self.visits[percept.place] += 1
        if percept.coins:
            return percept.coins[0]

        def points(direction):
            square = next_square(percept.place, direction)
            return 3 * self.visits[square] + distance(square, percept.goal)

        return min(percept.free, key=points)


class GoalRobot:
    """Plans the way with the fewest steps on its own map."""

    def __init__(self):
        self.map = Map()

    def __call__(self, percept):
        self.map.add(percept)
        path = shortest_path(self.map, percept.place, percept.goal)
        return path[0] if path else "STOP"


class UtilityRobot:
    """Compares plans: what does each one earn, and what does it cost?"""

    def __init__(self, cost=1, slip=0.0):
        self.map, self.cost, self.slip = Map(), cost, slip

    def __call__(self, percept):
        self.map.add(percept)
        plans = make_plans(self.map, percept, self.cost, self.slip)
        best = max(plans, key=lambda plan: plan.value - plan.cost)
        return best.path[0]
