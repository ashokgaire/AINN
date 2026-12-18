# ------------------------------------------------------------------ Lab 2
PARTS = {"Performance": ("#0d8b8f", "what counts as success"), "Environment": ("#56657f", "what surrounds the robot"),
         "Actuators": ("#0f9d76", "what it can do"), "Sensors": ("#2f7fd6", "what it can notice")}
SCENARIO = {"the battery": (("battery", "charge", "energy", "power"), ("Performance", "Sensors")), "the pedestrians": (("pedestrian", "people", "person", "student", "crowd", "collision", "safe"), ("Performance", "Environment", "Sensors")),
            "the deadline": (("deadline", "time", "late", "fast", "quick"), ("Performance",)), "the weather": (("weather", "rain", "wet", "fog", "wind"), ("Environment", "Sensors")),
            "the parcel": (("parcel", "package", "delivery", "door", "item"), ("Performance", "Actuators"))}


def check_peas(peas):
    missing = [name for name in PARTS if name not in peas]
    if missing:
        return _result("Your PEAS table", f"the part {missing[0]} is missing", "")
    short = [name for name in PARTS if any(x is ... for x in peas[name]) or len(peas[name]) < 3]
    if short:
        return _result("Your PEAS table", "", "", f"{', '.join(short)}: at least three texts each.")
    _done["Your PEAS table"] = True
    panels = "".join(f"<div style='background:#fff;border-top:5px solid {colour};border-radius:10px;padding:9px 13px'><b style='color:{colour}'>{name}</b><div style='font-size:13px;color:{SOFT}'>{hint}</div>"
                     f"<ul style='margin:6px 0 0;padding-left:18px'>{''.join(f'<li>{_esc(x)}</li>' for x in peas[name])}</ul></div>" for name, (colour, hint) in PARTS.items())
    open_points = []
    for thing, (words, places) in SCENARIO.items():
        for place in places:
            if not any(w in str(x).lower() for x in peas[place] for w in words):
                open_points.append(f"Where is {thing} in your {place.lower()} list?")
    tip = f"<div style='margin-top:11px;background:#fff6e3;border-radius:10px;padding:8px 13px'><b>Think again:</b> {' '.join(open_points[:3])} Perhaps you have a good reason to leave it out.</div>" if open_points else f"<div style='margin-top:11px;color:{TEAL}'><b>Every point of the scenario appears.</b></div>"
    _card(f"<div style='display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:10px'>{panels}</div>{tip}", "PEAS of the campus delivery robot", 900)


ROUTES = {"Main road": "#e4572e", "Park path": "#0f9d76", "Service tunnel": "#2f7fd6"}
CRITERIA = {"time": "#2f7fd6", "battery": "#c98a06", "safety": "#0f9d76", "accuracy": "#8e5bd8", "cost": "#e4572e"}


def check_2(measure, best_route, routes):
    def test():
        got = measure({"time": 10, "safety": 3}, {"time": 1, "safety": 2})
        if got != 16:
            return f"with the scores time 10 and safety 3, and the weights 1 and 2, the total should be 16, but it is {got!r}. Line 1: weights[name] * scores[name]"
        for name in ROUTES:
            wish = {k: (1 if v == max(routes[r][k] for r in routes) else 0) for k, v in routes[name].items()}
            want = max(routes, key=lambda r: sum(wish[k] * routes[r][k] for k in wish))
            if best_route(wish) != want:
                return "it does not take the route with the highest total. Line 2: measure(routes[route], weights)"
        return None
    return _check("Task 2", test, "The robot takes the route with the most points.", measure, best_route)


def try_weights(**weights):
    """Show the totals of all routes for these weights, with the student's own functions."""
    import __main__ as notebook
    measure, best_route, routes = (getattr(notebook, name, None) for name in ("measure", "best_route", "routes"))
    if not measure or _open(measure, best_route):
        return print("Finish Task 2 first, then run this cell again.")
    strange = [w for w in weights if w not in CRITERIA]
    if strange:
        return print(f"{strange[0]} is not a criterion. Use {', '.join(CRITERIA)}.")
    weights = {name: weights.get(name, 0) for name in CRITERIA}
    totals = {name: measure(routes[name], weights) for name in routes}
    best, top, rows = best_route(weights), max(1, max(totals.values())), ""
    for name in routes:
        bar = "".join(f"<span title='{k}' style='display:inline-block;height:24px;width:{300 * weights[k] * routes[name][k] / top:.1f}px;background:{colour}'></span>" for k, colour in CRITERIA.items())
        win = name == best
        rows += (f"<div style='display:grid;grid-template-columns:130px 1fr;gap:10px;align-items:center;padding:6px 8px;border-radius:9px;{'background:#e0f3ef' if win else ''}'><b>{name}</b>"
                 f"<span style='display:flex;align-items:center;gap:9px;line-height:0'><span style='display:inline-flex;border-radius:5px;overflow:hidden'>{bar}</span><b style='line-height:1.2'>{totals[name]:g}</b>{f'<span style=line-height:1.2;color:{TEAL};font-weight:700>the robot takes this one</span>' if win else ''}</span></div>")
    legend = " ".join(f"<span style='display:inline-flex;align-items:center;gap:5px;margin-right:12px'><span style='width:11px;height:11px;border-radius:3px;background:{c}'></span>{k} × {weights[k]:g}</span>" for k, c in CRITERIA.items())
    _card(rows + f"<div style='font-size:13.5px;color:{SOFT};margin-top:9px'>{legend}</div>", "", 720)


WORLD = {
    "observability": (("partially",), "Its sensors reach only the next few metres. Buildings and people hide the rest."),
    "determinism": (("stochastic",), "Wheels slip and people step in the way, so the same action can end differently."),
    "dependency": (("sequential",), "A detour now costs battery and time that are missing later."),
    "change": (("dynamic",), "People and other vehicles move while the robot is thinking."),
    "representation": (("continuous",), "Position, speed and battery level change smoothly. On the map of Lab 3 we simplify them to squares."),
    "agents": (("multi", "single"), "Multi, if the people and other robots act with their own goals. Single is possible if you treat them as moving obstacles. Your reason decides."),
    "knowledge": (("unknown", "known"), "Unknown, if the robot must find out where the paths lead and how slippery they are. Known, if it has a map and its own motion model. Your reason decides."),
}


def check_world(world):
    waiting = [k for k in WORLD if world.get(k) in (None, ...) or ... in (world.get(k) if isinstance(world.get(k), tuple) else ())]
    if waiting:
        return _result("The environment", "", "", f"Still open: {', '.join(waiting)}. Write a word and a reason.")
    rows, right = [], 0
    for key, (good, why) in WORLD.items():
        word, reason = world[key]
        fits = any(str(word).lower().strip().startswith(g) for g in good)
        right += fits
        rows.append((key, _esc(word), f"<span style='color:{TEAL if fits else RED};font-weight:700'>{'fits' if fits else 'look again'}</span>", f"<span style='font-size:14px'>{why}</span>" if fits else f"<span style='font-size:14px;color:{SOFT}'>Open the same property in Simulation 3 and compare it with the warehouse robot.</span>"))
    table([(a, b, c, f"<div style='text-align:left;max-width:420px'>{d}</div>") for a, b, c, d in rows], ["You wrote", "", "Compare your reason"], "Property", "The environment of the delivery robot", 900)
    _done["The environment"] = right == len(WORLD)
