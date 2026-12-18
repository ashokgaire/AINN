# ------------------------------------------------------------------ Lab 1
EMPTY = "\n".join([".........."] * 3 + ["S........G"] + [".........."] * 3)


def check_1(run_robot):
    def test():
        seen, campus = [], Campus(EMPTY)

        def robot(percept):
            seen.append(percept)
            return "E"

        run_robot(robot, campus)
        if not seen:
            return "the robot was never asked. Look at line 2: action = robot(percept)"
        if not isinstance(seen[0], Percept):
            return "the robot did not get a percept. Look at line 1: campus.percept() needs its brackets"
        if not campus.steps:
            return "nothing happened on the campus. Look at line 3: campus.do(action)"
        if [p.place for p in seen] != [p.place for p, *_ in campus.history]:
            return "the robot decided with an old percept. Line 1 must stand inside the loop"
        return None
    return _check("Task 1", test, "Your loop senses, decides and acts.", run_robot)


def check_2(robot):
    def test():
        ask = lambda free: robot(Percept((2, 2), (8, 2), free))
        if ask(("N", "E", "S", "W")) != "E":
            return "the goal is in the east and the way is free, but the robot does not go east. Look at line 2: return direction"
        if ask(("N", "S", "W")) == "E":
            return "it drives into a wall. Line 1 must ask: direction in percept.free"
        if ask(("N",)) != "N":
            return "only north is open, so it must go north"
        return None if drive(robot, "open").reached else "it does not reach the goal on the open campus"
    return _check("Task 2", test, "One rule, and the robot delivers on the open campus.", robot)


def check_campus(text, robot):
    """Is this a campus on which the reflex robot fails although a way exists?"""
    try:
        campus = Campus(text)
    except ValueError as error:
        return _result("Your campus", str(error), "")
    if not campus.walls:
        return _result("Your campus", "", "", "There are no walls yet. Replace some dots with #.")
    if not shortest_path(Map(campus.size, campus.walls), campus.start, campus.goal):
        return _result("Your campus", "no way leads to the goal, so every robot must fail. Open one square.", "")
    if drive(robot, text).reached:
        return _result("Your campus", "the robot still delivers. Where would it have to walk away from the goal?", "")
    return _result("Your campus", None, f"It fails with {len(campus.walls)} walls, although a way exists. Can you do it with fewer?")


def draw_loop(environment, percept, decision, action, change):
    """Draw the loop of an agent with the texts of the student."""
    texts = [environment, percept, decision, action, change]
    if any(t is ... or not str(t).strip() for t in texts):
        return _result("Your diagram", "", "", "Write a short text in every line first.")
    box = lambda x, y, w, name, text, colour: (
        f"<foreignObject x='{x}' y='{y}' width='{w}' height='104'><div xmlns='http://www.w3.org/1999/xhtml' style='{FACE};box-sizing:border-box;height:100%;border-radius:12px;background:#fff;border:2.5px solid {colour};padding:8px 12px;font-size:14px;line-height:1.3;color:{INK};overflow:hidden'>"
        f"<div style='font-weight:800;color:{colour};margin-bottom:2px'>{name}</div>{_esc(text)}</div></foreignObject>")
    arrow = lambda d, x, y, turn: f"<path d='{d}' fill='none' stroke='{INK}' stroke-width='3.5'/><path d='M0 0L-12 -7V7Z' fill='{INK}' transform='translate({x} {y}) rotate({turn})'/>"
    _card(f"<svg width='700' height='356' viewBox='0 0 700 356' style='max-width:100%;height:auto'>"
          + box(10, 126, 190, "Environment", environment, "#56657f") + box(255, 10, 190, "Sense: the percept", percept, "#2f7fd6") + box(500, 126, 190, "Decide", decision, "#8e5bd8")
          + box(255, 242, 190, "Act", action, "#0f9d76")
          + arrow("M105 122V62H242", 253, 62, 0) + arrow("M447 62H595V112", 595, 124, 90) + arrow("M595 232V294H458", 447, 294, 180) + arrow("M253 294H105V244", 105, 232, 270)
          + f"<foreignObject x='215' y='140' width='270' height='76'><div xmlns='http://www.w3.org/1999/xhtml' style='{FACE};font-size:14px;line-height:1.3;color:{SOFT};text-align:center'><b style='color:{INK}'>What is different now</b><br/>{_esc(change)}</div></foreignObject></svg>", "The loop of my robot")
    _done["Your diagram"] = True
