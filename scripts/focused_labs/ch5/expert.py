# ------------------------------------------------------------------ an expert system for the laptop help desk
import sys as _sys


class Rule:
    """IF all conditions THEN conclusion.   rule.name, rule.conditions (a list), rule.conclusion"""

    def __init__(self, name, conditions, conclusion):
        self.name, self.conditions, self.conclusion = name, list(conditions), conclusion

    def __repr__(self):
        return f"{self.name}: IF {' AND '.join(self.conditions)} THEN {self.conclusion}"


RULES = [
    Rule("R0", ["storage_problem", "update_indexing"], "advice: buy a larger disk"),
    Rule("R1", ["no_lights", "charger_light_off"], "power_fault"),
    Rule("R2", ["power_fault"], "advice: try another charger"),
    Rule("R3", ["fan_spins", "screen_black", "external_monitor_works"], "display_fault"),
    Rule("R4", ["display_fault"], "advice: replace the screen cable"),
    Rule("R5", ["fan_spins", "screen_black", "beeps"], "memory_fault"),
    Rule("R6", ["memory_fault"], "advice: reseat the RAM"),
    Rule("R7", ["boots", "slow", "disk_full"], "storage_problem"),
    Rule("R8", ["storage_problem"], "advice: free disk space"),
    Rule("R9", ["boots", "slow", "high_cpu", "recent_update"], "update_indexing"),
    Rule("R10", ["update_indexing"], "advice: wait one hour after the update"),
    Rule("R11", ["boots", "wifi_off", "others_online"], "wifi_disabled"),
    Rule("R12", ["wifi_disabled"], "advice: switch the wifi on"),
]
CASES = {
    "black screen": ["fan_spins", "screen_black", "external_monitor_works"],
    "slow after update": ["boots", "slow", "disk_full", "high_cpu", "recent_update"],
    "dead": ["no_lights", "charger_light_off"],
    "no wifi": ["boots", "wifi_off"],
    "beeping": ["fan_spins", "screen_black", "beeps", "boots", "wifi_off", "others_online"],
}


class WorkingMemory:
    """The facts that are known now.   fact in memory   memory.add(fact, rule)   memory.facts"""

    def __init__(self, facts):
        self.facts = list(facts)
        self._log, self._budget, self._watch = [], _Budget(50_000), None

    def __contains__(self, fact):
        self._budget.tick()
        depth = 0
        if self._watch is not None:
            f = _sys._getframe(1)
            while f is not None:
                depth += f.f_code is self._watch
                f = f.f_back
        self._log.append(("test", fact, depth))
        return fact in self.facts

    def add(self, fact, rule=None):
        self._budget.tick()
        self._log.append(("add", fact, getattr(rule, "name", "?")))
        if fact not in self.facts:
            self.facts.append(fact)

    def __repr__(self):
        return f"WorkingMemory({self.facts})"


def rules():
    """Show the rules of the help desk."""
    rows = "".join(f"<tr><td><b>{r.name}</b></td><td style='text-align:left'>IF {' AND '.join(r.conditions)}</td>"
                   f"<td style='text-align:left'>THEN <b>{_esc(r.conclusion)}</b></td></tr>" for r in RULES)
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'><table class='c3t'>{rows}</table></div></div>",
               "\n".join(map(repr, RULES)))


_REF_SOURCE = "REF_SOURCE"
_REF = {}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: forward chaining
def _forward_frames(case, start, adds):
    fired = {}
    frames = []
    for k in range(len(adds) + 1):
        fired = {name: i + 1 for i, (fact, name) in enumerate(adds[:k])}
        new = [fact for fact, _ in adds[:k]]
        rule_rows = "".join(
            f"<tr class='{'now' if k and RULES_BY.get(adds[k - 1][1]) is r else 'yes' if r.name in fired else ''}'>"
            f"<td><b>{r.name}</b></td><td style='text-align:left'>IF {' AND '.join(r.conditions)}</td>"
            f"<td style='text-align:left'>THEN {_esc(r.conclusion)}</td><td>{('fired ' + str(fired[r.name])) if r.name in fired else ''}</td></tr>"
            for r in RULES)
        memory = "".join(f"<div class='c3chip'>{_esc(f)}</div>" for f in start) + "".join(
            f"<div class='c3chip {'c3new' if i == k - 1 else 'c3got'}'>{_esc(f)}</div>" for i, f in enumerate(new))
        html = (f"<div style='display:flex;gap:18px;flex-wrap:wrap'><table class='c3t'><tr><th>rule</th><th>IF</th><th>THEN</th><th></th></tr>{rule_rows}</table>"
                f"<div style='min-width:230px'><b>Working memory</b><br>{memory}</div></div>")
        info = (f"Case '{case}': the observations are in working memory. Press <b>Play</b>." if k == 0 else
                f"Step {k}: {adds[k - 1][1]} fires and adds <b>{_esc(adds[k - 1][0])}</b>.")
        frames.append({"html": html, "info": info})
    if frames:
        frames[-1]["info"] += " No rule can add anything new: finished." if adds else " No rule fires."
    return frames


RULES_BY = {r.name: r for r in RULES}
_CHIP = ("<style>.c3chip{display:block;margin:3px 0;padding:3px 8px;border-radius:12px;background:#eef2f5;font:13px system-ui}"
         ".c3new{background:#dbe8f7;outline:2px solid #1f63ad}.c3got{background:#d6f0e2}</style>")


@_quiet
def check_forward(forward_chain):
    """Runs your forward chaining on five cases and animates the first one."""
    report = _Report("Forward chaining")
    shown = None
    for case, facts in CASES.items():
        memory = WorkingMemory(facts)
        ok, got = _run(report, lambda: forward_chain(RULES, memory))
        if not ok:
            return report.show()
        want = _REF["forward_chain"](RULES, WorkingMemory(facts)).facts
        adds = [(e[1], e[2]) for e in memory._log if e[0] == "add"]
        if shown is None:
            shown = (case, facts, adds)
        if got is not memory:
            report.fail(f"Case '{case}': return the working memory itself.")
            return report.show()
        known = set(facts)
        for fact, name in adds:
            rule = RULES_BY.get(name)
            if rule is None:
                report.fail(f"Case '{case}': you added {_esc(fact)} without a rule. Call <code>memory.add(rule.conclusion, rule)</code>.")
                return report.show()
            missing = [c for c in rule.conditions if c not in known]
            if missing:
                report.fail(f"Case '{case}': {name} fired, but its condition {_esc(missing[0])} was not known yet. A rule fires only when <b>all</b> conditions are in memory.")
                return report.show()
            if fact in known:
                report.fail(f"Case '{case}': {name} added {_esc(fact)} a second time. Fire a rule only if its conclusion is not known yet, or the loop never stops.")
                return report.show()
            known.add(fact)
        if set(memory.facts) != set(want):
            lost = [f for f in want if f not in memory.facts]
            report.fail(f"Case '{case}': {_esc(lost[0])} was never added, but a rule can derive it. Repeat the pass over all rules "
                        "until a whole pass fires nothing: a new fact can make an earlier rule true.")
            shown = (case, facts, adds)
            break
        new = [f for f, _ in adds]
        report.ok(f"Case '{case}': {len(adds)} rules fired → " + (", ".join(_esc(f) for f in new if f.startswith("advice")) or "no advice"))
    report.show()
    if shown:
        case, facts, adds = shown
        frames = _forward_frames(case, facts, adds)
        for f in frames:
            f["html"] = _CHIP + f["html"]
        _player({"view": "frames", "title": f"Forward chaining, case '{case}': what your code did", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 2: backward chaining
_CIRCLE = [Rule("C1", ["b"], "a"), Rule("C2", ["a"], "b"), Rule("C3", ["c"], "a")]


@_quiet
def check_backward(backward_chain):
    """Asks your backward chaining eight questions and animates the search for the first goal."""
    report = _Report("Backward chaining")
    tests = [("black screen", "advice: replace the screen cable"), ("black screen", "advice: reseat the RAM"),
             ("slow after update", "advice: buy a larger disk"), ("dead", "advice: try another charger"),
             ("no wifi", "advice: switch the wifi on"), ("beeping", "fan_spins"), ("beeping", "advice: reseat the RAM")]
    shown = None
    for case, goal in tests:
        memory = WorkingMemory(CASES[case])
        memory._watch = backward_chain.__code__
        ok, got = _run(report, lambda: backward_chain(RULES, memory, goal))
        if not ok:
            return report.show()
        want = _REF["backward_chain"](RULES, WorkingMemory(CASES[case]), goal)
        if shown is None:
            shown = (case, goal, memory._log)
        if got != want:
            report.fail(f"Case '{case}', goal <b>{_esc(goal)}</b>: you returned {_esc(got)}, but it is {want}. " +
                        ("Try every rule whose conclusion is the goal, and prove <b>all</b> its conditions with backward_chain."
                         if want else "A rule helps only if all its conditions can be proved."))
            shown = (case, goal, memory._log)
            break
        tested = [e[1] for e in memory._log if e[0] == "test"]
        report.ok(f"Case '{case}': {_esc(goal)}? {got} ({_n(len(tested), 'fact')} looked up)")
    else:
        memory = WorkingMemory(["c0"])
        memory._watch = backward_chain.__code__
        try:
            ok, got = _run(report, lambda: backward_chain(_CIRCLE, memory, "a"))
        except RecursionError:
            ok, got = False, None
            report.fail("Rules C1: b → a and C2: a → b form a circle, and your search went round it forever (RecursionError). "
                        "Pass the set of goals you are already trying, <code>seen</code>, and return False for a goal in it.")
        if ok and got is not False:
            report.fail(f"With the circle b → a, a → b and no facts, the goal a cannot be proved, but you returned {_esc(got)}.")
        elif ok:
            report.ok("A circle of rules (b → a, a → b) does not trap your search.")
    report.show()
    if shown:
        case, goal, log = shown
        tests_ = [e for e in log if e[0] == "test"]
        base = min((d for _, _, d in tests_), default=1)
        rows, infos = [], [f"Case '{case}': prove <b>{_esc(goal)}</b>. Press <b>Play</b>."]
        known = set(CASES[case])
        for _, fact, depth in tests_:
            provable = _REF["backward_chain"](RULES, WorkingMemory(CASES[case]), fact)
            mark = "✓ known fact" if fact in known else ("✓ provable" if provable else "✗ cannot be proved")
            cls = "yes" if provable else "no"
            rows.append(f"<tr class='{cls}'><td style='text-align:left;padding-left:{10 + 26 * (depth - base)}px'>{_esc(fact)}</td><td>{mark}</td></tr>")
            rules_for = [r.name for r in RULES if r.conclusion == fact]
            infos.append(f"Is <b>{_esc(fact)}</b> known? " + ("Yes, it is an observation." if fact in known else
                         f"No. Rules that conclude it: {', '.join(rules_for) or 'none'}."))
        _player({"view": "frames", "title": f"Backward chaining for '{goal}': what your code asked",
                 "pre": "<table class='c3t'><tr><th>goal (indented: a condition of the goal above)</th><th></th></tr>",
                 "rows": rows, "mid": "</table>", "post": "", "infos": infos, "speed": "slow"})


# ------------------------------------------------------------------ Part 3: frames and inheritance
_FRAMES = {
    "Device": {"has_battery": False, "can_install_apps": True, "warranty_years": 1},
    "Laptop": {"is_a": "Device", "has_battery": True, "has_keyboard": True},
    "Tablet": {"is_a": "Device", "has_battery": True, "has_keyboard": False},
    "Desktop": {"is_a": "Device", "has_keyboard": True},
    "Chromebook": {"is_a": "Laptop", "can_install_apps": False},
    "Gaming laptop": {"is_a": "Laptop", "warranty_years": 2},
    "Ram's laptop": {"is_a": "Chromebook", "owner": "Ram"},
    "Sita's laptop": {"is_a": "Gaming laptop", "owner": "Sita"},
    "Lab PC 07": {"is_a": "Desktop", "location": "Lab 2"},
}
_POS = {"Device": (330, 30), "Laptop": (170, 110), "Tablet": (330, 110), "Desktop": (490, 110), "Chromebook": (90, 190),
        "Gaming laptop": (250, 190), "Ram's laptop": (90, 270), "Sita's laptop": (250, 270), "Lab PC 07": (490, 190)}


class FrameBase:
    """Frames with slots.   kb.slots(frame) -> the dict of the slots written in this frame only (is_a: the parent)"""

    def __init__(self):
        self._log, self._budget = [], _Budget(10_000)

    def slots(self, frame):
        self._budget.tick()
        self._log.append(frame)
        return dict(_FRAMES[frame])

    @property
    def frames(self):
        return list(_FRAMES)


def _net(visited, answer_at=None):
    edges = "".join(f"<line x1='{_POS[f][0]}' y1='{_POS[f][1] - 14}' x2='{_POS[s['is_a']][0]}' y2='{_POS[s['is_a']][1] + 14}' "
                    f"stroke='{'#1f63ad' if f in visited and s['is_a'] in visited else '#9fb3c4'}' stroke-width='{3 if f in visited and s['is_a'] in visited else 1.5}' marker-end='url(#arr)'/>"
                    for f, s in _FRAMES.items() if "is_a" in s)
    nodes = ""
    for f, (x, y) in _POS.items():
        fill = "#d6f0e2" if f == answer_at else "#dbe8f7" if f in visited else "#fff"
        local = ", ".join(f"{k}: {v}" for k, v in _FRAMES[f].items() if k != "is_a")
        nodes += (f"<g><rect x='{x - 72}' y='{y - 14}' width='144' height='28' rx='6' fill='{fill}' stroke='#21374e'/>"
                  f"<text x='{x}' y='{y + 5}' text-anchor='middle' font-weight='700'>{_esc(f)}</text>"
                  f"<title>{_esc(local)}</title></g>")
    return (f"<svg width='600' height='300' style='font:12px system-ui'><defs><marker id='arr' markerWidth='8' markerHeight='8' refX='7' refY='4' orient='auto'>"
            f"<path d='M0,0 L8,4 L0,8 z' fill='#9fb3c4'/></marker></defs>{edges}{nodes}</svg>")


def frames_net():
    """Show the frames: an arrow means is_a. Hover over a frame to see its own slots."""
    rows = "".join(f"<tr><td><b>{_esc(f)}</b></td><td style='text-align:left'>{_esc(', '.join(f'{k}: {v}' for k, v in s.items()))}</td></tr>" for f, s in _FRAMES.items())
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'>{_net(set())}<table class='c3t'>{rows}</table></div></div>", "frames")


@_quiet
def check_frames(get_value, is_kind_of):
    """Asks your functions about the devices and animates the walk up the is_a chain for one question."""
    report = _Report("Frames and inheritance")
    tests = [("Ram's laptop", "owner"), ("Ram's laptop", "has_battery"), ("Ram's laptop", "can_install_apps"),
             ("Sita's laptop", "warranty_years"), ("Lab PC 07", "has_battery"), ("Tablet", "has_keyboard"), ("Laptop", "colour")]
    shown = None
    for frame, slot in tests:
        kb = FrameBase()
        ok, got = _run(report, lambda: get_value(kb, frame, slot))
        if not ok:
            return report.show()
        want = _REF["get_value"](FrameBase(), frame, slot)
        if (frame, slot) == ("Ram's laptop", "can_install_apps") or shown is None:
            shown = (frame, slot, list(kb._log), got)
        if got != want or type(got) is not type(want):
            report.fail(f"{_esc(frame)} . {slot}: you returned {_esc(repr(got))}, but it is {_esc(repr(want))}. " +
                        ("Walk up: look in the frame first, then in its is_a parent, and so on. The <b>nearest</b> value wins: a Chromebook overrides the Device default."
                         if want is not None else "No frame on the chain has this slot: return None."))
            shown = (frame, slot, list(kb._log), got)
            break
        report.ok(f"{_esc(frame)} . {slot} = {_esc(repr(got))} (looked at {_n(len(kb._log), 'frame')})")
    else:
        for frame, cat in [("Ram's laptop", "Laptop"), ("Ram's laptop", "Device"), ("Tablet", "Laptop"), ("Lab PC 07", "Lab PC 07")]:
            ok, got = _run(report, lambda: is_kind_of(FrameBase(), frame, cat))
            if not ok:
                return report.show()
            want = _REF["is_kind_of"](FrameBase(), frame, cat)
            if got != want:
                report.fail(f"is_kind_of({_esc(frame)}, {cat}): you returned {_esc(got)}, but it is {want}. Follow is_a up to the top; a frame is also a kind of itself.")
                break
        else:
            report.ok("is_kind_of is right, also through two is_a steps and for the frame itself.")
    report.show()
    if shown:
        frame, slot, log, got = shown
        frames = [{"html": _net(set()), "info": f"Question: <b>{_esc(frame)} . {slot}</b>? Press <b>Play</b>."}]
        for k in range(1, len(log) + 1):
            here = log[k - 1]
            has = slot in _FRAMES.get(here, {})
            frames.append({"html": _net(set(log[:k]), here if has else None),
                           "info": f"Look in <b>{_esc(here)}</b>: " + (f"it has {slot} = {_esc(_FRAMES[here][slot])}. Done." if has else
                                   f"no {slot} here" + (f", go up to {_FRAMES[here]['is_a']}." if "is_a" in _FRAMES.get(here, {}) else ", and there is no parent.")) })
        _player({"view": "frames", "title": f"Inheritance: {frame} . {slot}, what your code looked at", "frames": frames, "speed": "slow"})
