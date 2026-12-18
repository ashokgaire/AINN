"""The checkpoint of each lab: four questions with immediate feedback. The slides and the notebooks show the same ones."""


def _choice(kind, q, options, answer, explain, code=None):
    item = {"type": kind, "q": q, "options": options, "answer": answer, "explain": explain}
    return {**item, "code": code} if code else item


def _bug(q, code, answer, explain):
    return {"type": "debug", "q": q, "code": code, "answer": answer, "explain": explain}


CHECKPOINTS = {
    1: [
        _choice("mcq", "A glass wall stands in front of the robot. Its sensors do not react to glass. Where does the robot learn about the wall?",
                ["In the percept before the move", "In the next percept, as a bump", "Never, it stays the same robot forever", "In the action"], 1,
                "The glass is part of the environment but not of the percept. After the robot hits it, the next percept reports a bump."),
        _bug("The robot drives into a wall again and again, although its rule is correct. Which line is wrong?",
             ["def run_robot(robot, campus):", "    percept = campus.percept()", "    while not campus.finished:", "        action = robot(percept)", "        campus.do(action)"], 1,
             "The percept is read only once, before the loop. The robot then decides with old information. Line 2 must stand inside the loop."),
        _choice("predict", "The robot always takes the first free direction from this list. Which way does it go?",
                ["North", "East", "South", "It stops"], 2,
                "East comes first but is not free. The next direction in the list is south, and it is free.",
                ["wishes = ['E', 'S', 'W', 'N']", "free   = ('N', 'S', 'W')"]),
        _choice("mcq", "Which sentence describes an actuator?",
                ["It tells the robot how far the next wall is", "It turns the decision “go east” into a movement", "It stores the squares that were visited", "It decides which direction is best"], 1,
                "An actuator changes the world. The first answer is a sensor, the third is memory, and the fourth is the agent program."),
    ],
    2: [
        _choice("mcq", "The robot took the safest route, but a falling tree made it late. Was the decision rational?",
                ["No, because the parcel was late", "Yes, if this route had the best expected result with what it knew", "No, a rational agent knows everything", "Only if it arrives next time"], 1,
                "Rational is a judgement of the decision, not of the luck. It uses the information that was available before the trip."),
        _choice("predict", "Which route does this measure choose?",
                ["Main road", "Park path", "Both are equal", "Neither"], 1,
                "Main road: 3 × 4 + 1 × 10 = 22. Park path: 3 × 8 + 1 × 5 = 29. Safety counts three times, so the slower route wins.",
                ["weights   = {'safety': 3, 'time': 1}", "main_road = {'safety': 4, 'time': 10}", "park_path = {'safety': 8, 'time': 5}"]),
        _choice("classify", "A chess program can no longer see some of the squares. Which property changes?",
                ["Deterministic becomes stochastic", "Fully observable becomes partially observable", "Discrete becomes continuous", "Static becomes dynamic"], 1,
                "The rules and the pieces are the same. Only the information is missing, so the program now needs memory or beliefs about the hidden squares."),
        _choice("mcq", "A company pays its robots for every metre they drive. What will a rational robot do?",
                ["Deliver as fast as possible", "Drive long detours", "Stand still to save battery", "Refuse the job"], 1,
                "It does what the measure pays for. Measure the result you want, which is a delivered parcel, and not the activity."),
    ],
    3: [
        _choice("classify", "A robot keeps a count of how often it was on each square and prefers squares with a low count. It has no plan. Which architecture is it?",
                ["Simple reflex", "Model-based", "Goal-based", "Learning"], 1,
                "The count is an internal state that describes what happened before. A goal-based agent would also look ahead for a way to the goal."),
        _choice("predict", "A coin is worth 15 points. The detour to it takes 8 extra steps, and each step costs 2 points. What does the utility-based robot do?",
                ["It takes the coin", "It leaves the coin", "It takes the coin only if it sees a wall", "It depends on luck"], 1,
                "The detour earns 15 and costs 8 × 2 = 16. Leaving the coin is one point better."),
        _bug("This goal-based robot keeps driving into a wall that it has just seen. Which line is wrong?",
             ["def __call__(self, percept):", "    path = shortest_path(self.map, percept.place, percept.goal)", "    self.map.add(percept)", "    return path[0]"], 1,
             "It plans before it puts the new percept on its map, so the plan is one step behind. Line 2 and line 3 must change places."),
        _choice("mcq", "All robots see only the next squares. In the U-shaped trap the memory robot now gets more points than the planner. What do you conclude?",
                ["Planning is a bad idea", "The simulator has a mistake", "The best architecture depends on the information and the environment", "Memory is always better"], 2,
                "The planner was better with the map and worse without it. The ranking changed because the information changed, not because one idea is better in general."),
    ],
    4: [
        _choice("classify", "The robot sometimes makes a random move, only to see what happens. Which component of the learning agent is this?",
                ["Performance element", "Critic", "Learning element", "Problem generator"], 3,
                "The problem generator suggests moves that bring new experience. The performance element would take the best known move."),
        _choice("predict", "The old guess is 4. The robot gets −1 and the best guess on the next square is 10. With alpha 0.5 and gamma 1, what is the new guess?",
                ["4", "5", "6.5", "9"], 2,
                "It got −1 + 10 = 9. The surprise is 9 − 4 = 5. Half of it is added: 4 + 2.5 = 6.5."),
        _bug("This robot practises for hours and never improves. Which line is wrong?",
             ["for episode in range(500):", "    Q = np.zeros((70, 4))", "    state, _ = env.reset()", "    finished = False", "    while not finished:", "        ...  # choose, step, learn"], 1,
             "The table Q is emptied at the start of every episode, so everything that was learned is lost. Line 2 must stand before the loop."),
        _choice("mcq", "You raise the goal reward from 50 to 200, and the points per episode rise by 150. Did the robot get better?",
                ["Yes, four times better", "Not necessarily: compare the steps, because the scale of the points changed", "Yes, the points are the measure", "No, more reward always makes it worse"], 1,
                "The same route now simply pays more. To compare two settings, use a measure that the setting does not change, for example the number of steps."),
    ],
    5: [
        _choice("classify", "A robot explores a new building every day. The map changes, but the goal address is known. Which starting point fits best?",
                ["A learning robot that practised in one building", "A robot with its own map that plans again after each percept", "A simple reflex robot", "A fixed list of moves"], 1,
                "Experience from one building does not help in the next one. A map that grows with each percept works in a building that the robot has never seen."),
        _choice("mcq", "Your robot reaches the goal in all 20 practice maps. What do you test next?",
                ["The same 20 maps again", "Maps it has never seen, and broken sensors", "Nothing, 20 of 20 is perfect", "Only the fastest map"], 1,
                "A result on known maps says little about new ones. Change the conditions and report where it fails."),
        _bug("This robot should remember a glass wall after it hits it. Which line is wrong?",
             ["def __call__(self, percept):", "    self.map.add(percept)", "    if not percept.bump:", "        self.map.walls.add(self.target)", "    path = shortest_path(self.map, percept.place, percept.goal)"], 2,
             "It marks the square as a wall when there was no bump. Line 3 must be: if percept.bump."),
        _choice("mcq", "Robot A scores 40 points on average and fails in 1 of 20 trips. Robot B scores 35 and never fails. Which one is better?",
                ["A, because 40 is more than 35", "B, because it never fails", "It depends on what a failed trip costs. State the measure first", "They are equal"], 2,
                "A lost pizza and a lost medicine are different. Choose the performance measure before you compare, and write it down."),
    ],
}
