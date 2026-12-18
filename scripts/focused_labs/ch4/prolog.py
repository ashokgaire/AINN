# ------------------------------------------------------------------ Prolog: find SWI-Prolog, run a program, read its answers
import os as _os
import re as _re
import shutil as _shutil
import subprocess as _subprocess
import tempfile as _tempfile
from pathlib import Path as _Path

# The driver is loaded before the student's file. It runs the commands that Python sends and writes every result
# as one line that begins with @, so that Python can read it. The student's predicates live in the module user;
# the driver lives in its own module, so a student predicate can never clash with it.
_DRIVER = r"""
:- module(lab, []).
:- use_module(library(lists)).
:- use_module(library(time)).
:- use_module(library(solution_sequences)).
:- use_module(library(readutil)).
:- use_module(library(apply)).
:- use_module(library(yall)).
:- use_module(library(prolog_wrap)).

:- multifile user:message_hook/3.
user:message_hook(Term, Kind, Lines) :-
    nb_current(lab_capture, true), memberchk(Kind, [error, warning]),
    Term \= time_limit_exceeded,
    lab:out_lines(Kind, Lines).

out_lines(Kind, Lines) :-
    with_output_to(string(S), print_message_lines(current_output, '', Lines)),
    split_string(S, "\n", "\n ", Parts0), exclude(==(""), Parts0, Parts),
    atomic_list_concat(Parts, ' | ', Text),
    format("@MSG\t~w\t~w~n", [Kind, Text]).

opts([quoted(true), portray(true), max_depth(14), spacing(next_argument)]).

run(File) :-
    set_prolog_flag(answer_write_options, [quoted(true), max_depth(14)]),
    read_file_to_terms(File, Commands, []),
    forall(nth1(N, Commands, C), ( format("@CMD\t~w~n", [N]), once(do(C)) ; true )),
    format("@DONE~n").

error_kind(time_limit_exceeded, timeout) :- !.
error_kind(lab_steps, steps) :- !.
error_kind(error(resource_error(_), _), stack) :- !.
error_kind(error(existence_error(procedure, _), _), unknown) :- !.
error_kind(error(instantiation_error, _), instantiation) :- !.
error_kind(_, other).

report(E) :-
    error_kind(E, Kind),
    (   Kind == timeout -> Text = 'the question ran for more than 3 seconds'
    ;   Kind == steps -> Text = 'the proof took too many steps'
    ;   catch(( phrase('$messages':translate_message(E), Lines),
                with_output_to(string(S), print_message_lines(current_output, '', Lines)),
                split_string(S, "\n", "\n ", P0), exclude(==(""), P0, P), atomic_list_concat(P, ' | ', Text) ),
              _, format(atom(Text), "~q", [E]))
    ),
    format("@ERR\t~w\t~w~n", [Kind, Text]).

guarded(Goal) :- catch(call_with_time_limit(3, Goal), E, (report(E), fail)).

parse(Text, Goal, Bindings) :-
    catch(term_string(Goal, Text, [variable_names(Bindings), module(user)]), E, (report(E), fail)).

% ---------------------------------------------------------------- the commands
do(load(File)) :-
    nb_setval(lab_capture, true),
    catch(load_files(user:File, [if(true)]), E, (print_message(error, E))),
    nb_setval(lab_capture, false),
    format("@LOADED~n").

do(goal(Text)) :-                        % change the facts quietly, for example retract(review)
    parse(Text, G, _), guarded(once(user:G)) -> true ; true.

do(ask(Text, Max)) :-                    % like the prompt ?- : the first Max answers
    (   parse(Text, G, Bs)
    ->  Max1 is Max + 1,
        (   guarded(findall(Bs, limit(Max1, user:G), Answers))
        ->  length(Answers, N),
            format("@COUNT\t~w~n", [N]),
            opts(O),
            forall(( nth1(I, Answers, A), I =< Max ),
                   ( exclude([_=V]>>(var(V)), A, Shown),
                     format("@SOL\t~W~n", [Shown, O]) ))
        ;   true
        )
    ;   true
    ).

do(rows(Text, Template)) :-              % for the checks: every answer as one row, the template written with ~q
    (   parse(Text, G, Bs), memberchk(Template=T, Bs)
    ->  (   guarded(findall(T, limit(200, user:G), Rows))
        ->  forall(member(R, Rows), format("@ROW\t~q~n", [R])), format("@END~n")
        ;   true
        )
    ;   format("@ERR\tother\tno variable ~w in the question~n", [Template])
    ).

do(trace(Text, Max)) :-                  % the proof of the first answer, port by port
    (   parse(Text, G, Bs)
    ->  nb_setval(lab_id, 0), nb_setval(lab_steps, 0), nb_setval(lab_max, Max),
        (   guarded(once(solve(G, 0, 0)))
        ->  opts(O), format("@RES\ttrue\t~W~n", [Bs, O])
        ;   format("@RES\tfalse~n")
        )
    ;   true
    ).

do(spy(Name/Arity)) :-                   % write every outermost call of Name/Arity with its result
    functor(Head, Name, Arity),
    nb_setval(lab_depth, 0),
    (   predicate_property(user:Head, defined)
    ->  wrap_predicate(user:Head, lab_spy, Wrapped, lab:spied(Head, Wrapped))
    ;   true
    ).

spied(Head, Wrapped) :-
    nb_getval(lab_depth, D), D1 is D + 1,
    setup_call_cleanup(nb_setval(lab_depth, D1), Wrapped, nb_setval(lab_depth, D)),
    ( D =:= 0 -> format("@SPY\t~q~n", [Head]) ; true ).

% ---------------------------------------------------------------- the tracer: a Prolog interpreter in Prolog
step :-
    nb_getval(lab_steps, S), S1 is S + 1, nb_setval(lab_steps, S1),
    nb_getval(lab_max, M), ( S1 > M -> throw(lab_steps) ; true ).

new_id(Id) :- nb_getval(lab_id, I), Id is I + 1, nb_setval(lab_id, Id).

ev(Port, Id, Parent, Goal, Extra) :-
    step, opts(O),
    format("@EV\t~w\t~w\t~w\t~W\t~W~n", [Port, Id, Parent, Goal, O, Extra, O]).

own(G) :-
    predicate_property(user:G, defined),
    \+ predicate_property(user:G, imported_from(_)),
    \+ predicate_property(user:G, built_in).

solve(V, _, _) :- var(V), !, throw(error(instantiation_error, _)).
solve(true, _, _) :- !.
solve(!, _, _) :- !.
solve((A, B), P, D) :- !, solve(A, P, D), solve(B, P, D).
solve((C -> T ; E), P, D) :- !, ( solve(C, P, D) -> solve(T, P, D) ; solve(E, P, D) ).
solve((A ; B), P, D) :- !, ( solve(A, P, D) ; solve(B, P, D) ).
solve((C -> T), P, D) :- !, ( solve(C, P, D) -> solve(T, P, D) ).
solve(\+ G, P, D) :- !,
    new_id(Id), ev(call, Id, P, (\+ G), ''), D1 is D + 1,
    (   \+ solve(G, Id, D1)
    ->  ( ev(exit, Id, P, (\+ G), '') ; ev(redo, Id, P, (\+ G), ''), fail )
    ;   ev(fail, Id, P, (\+ G), ''), fail
    ).
solve(G, P, D) :-
    own(G), !,
    new_id(Id), ev(call, Id, P, G, ''), D1 is D + 1,
    (   clause(user:G, Body, Ref), nth_clause(_, N, Ref),
        ev(try, Id, P, G, N-(G :- Body)),
        solve(Body, Id, D1),
        ( ev(exit, Id, P, G, '') ; ev(redo, Id, P, G, ''), fail )
    ;   ev(fail, Id, P, G, ''), fail
    ).
solve(G, P, _) :-                          % a built-in or library predicate: one step, not opened
    new_id(Id), ev(call, Id, P, G, builtin),
    (   call(user:G)
    *-> ( ev(exit, Id, P, G, builtin) ; ev(redo, Id, P, G, builtin), fail )
    ;   ev(fail, Id, P, G, builtin), fail
    ).
"""

_SWIPL = None
_WORK = _Path(_tempfile.mkdtemp(prefix="prolog_lab_"))
(_WORK / "lab_driver.pl").write_text(_DRIVER, encoding="utf-8")


def _find_swipl():
    """The path of the program swipl: on the PATH, in the usual places of Windows and macOS, or in Colab after apt-get."""
    found = _os.environ.get("SWIPL") or _shutil.which("swipl")
    if found:
        return found
    for place in [r"C:\Program Files\swipl\bin\swipl.exe", r"C:\Program Files (x86)\swipl\bin\swipl.exe",
                  "/Applications/SWI-Prolog.app/Contents/MacOS/swipl", "/opt/homebrew/bin/swipl", "/usr/local/bin/swipl"]:
        if _Path(place).exists():
            return place
    return None


def _setup():
    global _SWIPL
    _SWIPL = _find_swipl()
    if _SWIPL is None and ("google.colab" in sys.modules or _os.environ.get("COLAB_RELEASE_TAG")):
        print("Installing SWI-Prolog in Colab (once per session, about 30 seconds) ...")
        _subprocess.run("apt-get -qq update && apt-get -qq install -y swi-prolog-nox", shell=True,
                        stdout=_subprocess.DEVNULL, stderr=_subprocess.DEVNULL)
        _SWIPL = _find_swipl()
    if _SWIPL is None:
        print("SWI-Prolog was not found. Install it from https://www.swi-prolog.org/download/stable\n"
              "(Windows: tick 'Add swipl to the PATH'; macOS: brew install swi-prolog; Ubuntu: sudo apt install swi-prolog),\n"
              "then restart the kernel and run this cell again. Or open this notebook in Google Colab.")
        return
    out = _subprocess.run([_SWIPL, "-q", "-f", "none", "-g", "current_prolog_flag(version, V), format('~w', [V])", "-t", "halt"],
                          stdin=_subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    v = out.stdout.strip()
    if not v.isdigit():
        _SWIPL = None
        print("SWI-Prolog was found but did not start:\n" + (out.stderr or out.stdout).strip()[-500:])
        return
    print(f"SWI-Prolog {int(v) // 10000}.{int(v) // 100 % 100}.{int(v) % 100} is ready.")


class _Result:
    """The answers of one command: messages, errors, solutions, rows, events, spied calls."""

    def __init__(self):
        self.msgs, self.errors, self.sols, self.rows, self.events, self.spied = [], [], [], [], [], []
        self.count, self.res, self.res_bindings, self.complete = None, None, "", False

    @property
    def error(self):
        return self.errors[0] if self.errors else None


def _prolog(files, commands):
    """Run SWI-Prolog once: load the files, then run the commands. Returns one _Result per command."""
    if _SWIPL is None:
        raise RuntimeError("SWI-Prolog is not installed: run the first code cell of the notebook and read what it says.")
    cmds = [f"load({_q(_Path(f).resolve().as_posix())})." for f in files] + [c + "." for c in commands]
    cmd_file = _WORK / "commands.pl"
    cmd_file.write_text("\n".join(cmds) + "\n", encoding="utf-8")
    try:
        proc = _subprocess.run([_SWIPL, "-q", "--stack-limit=64m", "-f", "none",
                                "-g", f"lab:run({_q(cmd_file.as_posix())})", "-t", "halt", (_WORK / "lab_driver.pl").as_posix()],
                               stdin=_subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        stdout, stderr = proc.stdout, proc.stderr
    except _subprocess.TimeoutExpired:
        stdout, stderr = "", "SWI-Prolog did not finish within 60 seconds."
    results, cur = [], None
    for line in stdout.splitlines():
        tag, _, rest = line.partition("\t")
        parts = rest.split("\t")
        if tag == "@CMD":
            cur = _Result()
            results.append(cur)
        elif cur is None:
            continue
        elif tag == "@MSG":
            cur.msgs.append((parts[0], parts[1] if len(parts) > 1 else ""))
        elif tag == "@ERR":
            cur.errors.append((parts[0], parts[1] if len(parts) > 1 else ""))
        elif tag == "@COUNT":
            cur.count = int(parts[0])
        elif tag == "@SOL":
            cur.sols.append(rest)
        elif tag == "@ROW":
            cur.rows.append(rest)
        elif tag == "@END":
            cur.complete = True
        elif tag == "@EV":
            cur.events.append({"port": parts[0], "id": int(parts[1]), "parent": int(parts[2]),
                               "goal": parts[3], "extra": parts[4] if len(parts) > 4 else ""})
        elif tag == "@RES":
            cur.res = parts[0] == "true"
            cur.res_bindings = parts[1] if len(parts) > 1 else ""
        elif tag == "@SPY":
            cur.spied.append(rest)
    while len(results) < len(cmds):
        r = _Result()
        r.errors.append(("crash", stderr.strip().splitlines()[-1] if stderr.strip() else "SWI-Prolog stopped."))
        results.append(r)
    return results


def _q(text):
    """A Prolog atom in quotes."""
    return "'" + str(text).replace("\\", "\\\\").replace("'", "\\'") + "'"


def _load_msgs(results, nfiles):
    return [m for r in results[:nfiles] for m in r.msgs]


# ------------------------------------------------------------------ the %%prolog cell: save, load, answer the ?- questions
_QUESTION = _re.compile(r"^\s*\?-\s*(.*?)\s*\.\s*(%.*)?$")


def _split_cell(text):
    """The clauses of the cell (saved in the file) and its questions (lines that begin with ?-)."""
    program, questions = ["% Written by the %%prolog cell of the notebook: line numbers are those of the cell."], []
    for line in text.splitlines():
        m = _QUESTION.match(line)
        if m:
            questions.append(m.group(1))
            program.append("")                   # keeps the line numbers of the file equal to those of the cell
        else:
            program.append(line)
    return "\n".join(program).rstrip() + "\n", questions


def _box(title, body, colour=INK):
    return (f"<div style='border-left:5px solid {colour};background:#f7f9fb;padding:8px 12px;margin:6px 0;"
            f"font:14px/1.45 system-ui,sans-serif;color:{INK}'><b>{title}</b>{body}</div>")


def _mono(text):
    return f"<pre style='margin:4px 0;font:14px/1.4 ui-monospace,Consolas,monospace;white-space:pre-wrap'>{text}</pre>"


def _explain(kind, text):
    """A Prolog error in plain words."""
    if kind == "unknown":
        m = _re.search(r"Unknown procedure: (\S+)", text)
        name = m.group(1) if m else "a predicate"
        return (f"Prolog does not know <code>{_esc(name)}</code>. Is the name spelt as in the facts, with the same number of "
                "arguments? Is the predicate written yet?")
    if kind == "stack":
        return ("The proof went deeper and deeper until the memory was full (stack overflow). Usually a rule calls itself "
                "<b>first</b>, before anything else (left recursion): put a fact or a smaller goal before the recursive call.")
    if kind == "timeout":
        return "The question ran for more than 3 seconds: probably an endless loop between your rules."
    if kind == "steps":
        return "The proof needed too many steps to animate."
    if kind == "instantiation":
        return ("Arguments are not sufficiently instantiated: a variable has no value yet where Prolog needs one, "
                "for example on the right of <code>is</code>. Compute the value before you use it.")
    return _esc(text)


def _show_answers(question, r, max_shown):
    lines = f"?- {_esc(question)}.\n"
    if r.error:
        kind, text = r.error
        return _box("", _mono(lines + f"<span style='color:{RED}'>ERROR: {_esc(text)}</span>") + f"<div>{_explain(kind, text)}</div>", RED)
    if r.count is None:
        return _box("", _mono(lines + "(no answer)"), AMBER)
    if r.count == 0:
        return _box("", _mono(lines + "<b>false.</b>"), SOFT)
    more = r.count > max_shown
    text = " ;\n".join(_pretty(s) for s in r.sols) + (" ;\n… (more answers)" if more else ".")
    return _box("", _mono(lines + f"<b>{_esc(text)}</b>"), GREEN)


def _pretty(sol):
    """['P'=ai,'Q'=x] as the prompt writes it: P = ai, Q = x"""
    inner = sol.strip()
    if inner in ("[]", ""):
        return "true"
    inner = inner[1:-1]
    parts, depth, cur = [], 0, ""
    for ch in inner:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    out = []
    for p in parts:
        name, _, value = p.partition("=")
        out.append(f"{name.strip().strip(chr(39))} = {value.strip()}")
    return ",\n".join(out)


_CHECKS = {}          # file name -> its check, filled below


def _prolog_cell(line, cell):
    """%%prolog name.pl   saves the cell as name.pl, loads it in SWI-Prolog, answers its ?- questions and checks it."""
    name = (line.split() or ["scratch.pl"])[0]
    if not name.endswith(".pl"):
        name += ".pl"
    program, questions = _split_cell(cell)
    path = _Path(name)
    path.write_text(program, encoding="utf-8")
    if _SWIPL is None:
        print("SWI-Prolog is not installed: run the first code cell and read what it says.")
        return
    results = _prolog([path], [f"ask({_q(q)}, 12)" for q in questions])
    load, answers = results[0], results[1:]
    if any(k == "error" for k, _ in load.msgs):
        questions = []                           # fix the file first: the answers of a half-loaded file only confuse
    parts = []
    for kind, text in load.msgs:
        text = text.replace(str(path.resolve().as_posix()), name).replace(str(path.resolve()), name)
        text = _re.sub(r"\S*[/\\]" + _re.escape(name), name, text)
        colour = RED if kind == "error" else AMBER
        hint = ""
        if "Singleton variables" in text:
            hint = "<br>A variable that occurs only once in a clause is usually a typing mistake. If you mean it, write <code>_</code> instead."
        elif "not together" in text:
            hint = "<br>Keep all clauses of one predicate together, one after the other."
        elif "Syntax error" in text:
            hint = "<br>Does every clause end with a full stop? Do constants begin with a small letter and variables with a capital?"
        parts.append(_box(f"{'Error' if kind == 'error' else 'Warning'} while loading {_esc(name)}: ", _esc(text) + hint, colour))
    if not load.msgs:
        parts.append(f"<div style='font:13px system-ui;color:{SOFT};margin:2px 0'>Saved and loaded <b>{_esc(name)}</b>"
                     f"{' · ' + _n(len(questions), 'question') if questions else ''}</div>")
    for q, r in zip(questions, answers):
        parts.append(_show_answers(q, r, 12))
    _show_html("".join(parts), "\n".join(_strip(p) for p in parts))
    check = _CHECKS.get(name)
    if check:
        check(path)


try:
    from IPython import get_ipython as _get_ipython
    if _get_ipython() is not None:
        _get_ipython().register_magic_function(_prolog_cell, "cell", "prolog")
except ImportError:
    pass


# ------------------------------------------------------------------ the animation of a proof: the goal tree, port by port
_PORT = {"call": ("CALL", "#1f63ad"), "exit": ("EXIT", GREEN), "fail": ("FAIL", RED), "redo": ("REDO", AMBER), "try": ("TRY", "#1f63ad")}


def _rename(events):
    """Prolog writes fresh variables as _123 or _G123. Name them _A, _B, ... in the order they appear."""
    names = {}

    def sub(m):
        if m.group(0) not in names:
            k = len(names)
            names[m.group(0)] = "_" + (chr(65 + k) if k < 26 else f"V{k}")
        return names[m.group(0)]
    pat = _re.compile(r"(?<![A-Za-z0-9_'])_G?\d+\b")
    for e in events:
        e["goal"] = pat.sub(sub, e["goal"])
        e["extra"] = pat.sub(sub, e["extra"])
    return events


def _clause_text(extra):
    """'2-(needs(a,b):-requires(a,_A),needs(_A,b))' -> (2, 'needs(a,b) :- requires(a,_A), needs(_A,b)')"""
    m = _re.match(r"(\d+)-\((.*)\)$", extra)
    if not m:
        return None, extra
    n, body = int(m.group(1)), m.group(2)
    head, sep, rest = body.partition(":-")
    if rest.strip() == "true":
        return n, head.strip()
    return n, f"{head.strip()} :- {rest.strip()}"


def _proof_frames(events, question, result):
    nodes, order = {}, []
    frames = [{"html": "", "info": f"<code>?- {_esc(question)}.</code> Press <b>Play</b>: Prolog proves the question goal by goal, "
                                    "from left to right, and tries the clauses from top to bottom."}]
    for k, e in enumerate(events):
        nid = e["id"]
        if e["port"] == "call":
            depth = nodes[e["parent"]]["depth"] + 1 if e["parent"] in nodes else 0
            nodes[nid] = {"goal": e["goal"], "state": "call", "depth": depth, "clause": "", "builtin": e["extra"] == "builtin"}
            order.append(nid)
            info = (f"<b>CALL</b> <code>{_esc(e['goal'])}</code>: " +
                    ("a built-in predicate, Prolog runs it directly." if e["extra"] == "builtin" else
                     "look for a clause whose head unifies with this goal."))
        elif e["port"] == "try":
            n, text = _clause_text(e["extra"])
            nodes[nid]["clause"] = f"clause {n}: {text}."
            nodes[nid]["state"] = "call"
            fact = ":-" not in text
            info = (f"<b>Unify</b> with clause {n}, θ applied: <code>{_esc(text)}.</code> " +
                    ("A fact: the goal is proved at once." if fact else "Its body becomes the new goals, left to right."))
        elif e["port"] == "exit":
            nodes[nid].update(goal=e["goal"], state="exit")
            info = f"<b>EXIT</b> <code>{_esc(e['goal'])}</code> is proved."
        elif e["port"] == "fail":
            nodes[nid]["state"] = "fail"
            if e["goal"].startswith("\\+"):
                info = f"<b>FAIL</b> <code>{_esc(e['goal'])}</code>: the goal inside <i>can</i> be proved, so \\+ fails."
            else:
                info = f"<b>FAIL</b> <code>{_esc(e['goal'])}</code>: no (more) clauses match. Prolog backtracks to the last choice."
        else:
            nodes[nid]["state"] = "redo"
            info = f"<b>REDO</b> <code>{_esc(e['goal'])}</code>: backtracking, look for another way to prove it."
        if e["port"] == "exit" and e["goal"].startswith("\\+"):
            info = f"<b>EXIT</b> <code>{_esc(e['goal'])}</code>: the goal inside cannot be proved, so \\+ succeeds (negation as failure)."
        rows = []
        for i in order:
            nd = nodes[i]
            label, colour = _PORT[nd["state"]]
            icon = {"exit": "✓", "fail": "✗", "redo": "↺", "call": "…"}[nd["state"]]
            now = i == nid
            clause = (f"<span style='color:{SOFT};font-size:12px;margin-left:10px'>{_esc(nd['clause'])}</span>"
                      if nd["clause"] else "")
            rows.append(f"<div style='padding:2px 6px;margin-left:{22 * nd['depth']}px;border-left:3px solid {colour};"
                        f"background:{'#dbe8f7' if now else 'transparent'};font:13px/1.5 ui-monospace,Consolas,monospace'>"
                        f"<b style='color:{colour}'>{icon}</b> {_esc(nd['goal'])}{clause}</div>")
        frames.append({"html": "".join(rows), "info": f"Step {k + 1}: " + info})
    if result is not None:
        frames[-1]["info"] += (" <b>The answer is true.</b>" if result else " <b>Nothing is left to try: the answer is false.</b>")
    legend = (f"<b style='color:#1f63ad'>…</b> being proved · <b style='color:{GREEN}'>✓</b> EXIT, proved · "
              f"<b style='color:{RED}'>✗</b> FAIL · <b style='color:{AMBER}'>↺</b> REDO, backtracking · "
              "indented: a goal of the body of the clause above")
    return frames, legend


def _animate_proof(path, question, max_steps=400):
    r = _prolog([path], [f"trace({_q(question)}, {max_steps})"])[1]
    events = _rename(r.events)
    if not events:
        return
    if r.error and r.error[0] == "steps":
        note = f" (the first {max_steps} steps)"
    else:
        note = ""
    frames, legend = _proof_frames(events, question, r.res if not r.error else None)
    if r.error and r.error[0] != "steps":
        frames[-1]["info"] += f" <b style='color:{RED}'>Stopped: {_explain(*r.error)}</b>"
    _player({"view": "frames", "title": f"?- {question}.   What Prolog did with your program{note}", "frames": frames,
             "legend": legend, "speed": "slow"})


# ------------------------------------------------------------------ the model answers, as Prolog text, one section per part
_REF_SOURCE = "REF_SOURCE"
_REF = {}
for _m in _re.finditer(r"^% =+ (\w+) =+\n(.*?)(?=^% =+ \w+ =+\n|\Z)", _REF_SOURCE, _re.S | _re.M):
    _REF[_m.group(1)] = _m.group(2).strip() + "\n"


def _with_reference(path, part):
    """The student's file with the student's own rules replaced by the model rules, to compute the right answers."""
    given = path.read_text(encoding="utf-8").split(_YOURS)[0]
    ref = _WORK / f"reference_{path.name}"
    ref.write_text(given + "\n" + _REF[part], encoding="utf-8")
    return ref


_YOURS = "% ---- your rules"


def _compare(path, part, questions, templates, setup=()):
    """Run the questions on the student's file and on the model; returns pairs (student result, model result)."""
    cmds = list(setup) + [f"rows({_q(q)}, {_q(t)})" for q, t in zip(questions, templates)]
    mine = _prolog([path], cmds)[1 + len(setup):]
    model = _prolog([_with_reference(path, part)], cmds)[1 + len(setup):]
    return list(zip(mine, model))


def _first_problem(report, path):
    """Errors while loading the file stop the check; warnings are only shown."""
    load = _prolog([path], [])[0]
    errors = [t for k, t in load.msgs if k == "error"]
    if errors:
        where = _re.sub(r"^\S*/", "", errors[0])
        report.fail(f"Your file has an error, so it was not fully loaded: {_esc(where[:200])}. Fix it first (see above).")
        return True
    return False


def _missing_rules(report, path, names):
    text = path.read_text(encoding="utf-8").split(_YOURS, 1)
    mine = text[1].split("\n", 1)[1] if len(text) > 1 and "\n" in text[1] else ""
    code_lines = [l for l in mine.splitlines() if l.strip() and not l.strip().startswith("%")]
    if not code_lines:
        report.missing(f"Write the rules for {', '.join(f'<code>{n}</code>' for n in names)} below the line "
                       f"<code>{_YOURS} ...</code>, then run the cell again.")
        return True
    return False


# ------------------------------------------------------------------ Part 1: Horn clauses and backward chaining
_P1_FACTS = ["lint", "unit", "review"]


def _p1_scenarios():
    """(what is changed, the commands that change it)"""
    return [("as given", []),
            ("with the fact freeze added", ["goal('assertz(freeze)')"]),
            ("without the fact review", ["goal('retract(review)')"]),
            ("without the fact unit", ["goal('retract(unit)')"])]


def check_release(path="release.pl"):
    """Asks your release rules four questions in four situations, then animates the proof of ?- deploy."""
    path = _Path(path)
    report = _Report("Part 1: the release rules")
    if _missing_rules(report, path, ["tests", "merge", "deploy"]) or _first_problem(report, path):
        return report.show()
    goals = ["tests", "merge", "deploy"]
    for situation, setup in _p1_scenarios():
        pairs = _compare(path, "release", [f"{g}, X = yes" for g in goals], ["X"] * 3, setup)
        for g, (mine, model) in zip(goals, pairs):
            if mine.error:
                report.fail(f"{situation}: <code>?- {g}.</code> gave an error. {_explain(*mine.error)}")
                return report.show()
            got, want = bool(mine.rows), bool(model.rows)
            if got != want:
                why = {("tests", True): "tests needs both lint and unit.",
                       ("merge", True): "merge needs tests <b>and</b> review: two goals in the body, joined by a comma.",
                       ("deploy", True): "deploy needs merge and <b>no</b> freeze: write <code>\\+ freeze</code>.",
                       }.get((g, got), f"{g} should follow from the other facts. Is the head of the rule spelt <code>{g}</code>?")
                if g == "deploy" and got and situation.startswith("with the fact freeze"):
                    why = "With freeze in the KB, deploy must fail. Did you write <code>\\+ freeze</code> in the body?"
                if got and setup and g != "deploy" and "retract" in setup[0]:
                    why = f"Is <code>{g}</code> written as a fact? It must be a rule: it holds only when its conditions hold."
                report.fail(f"{situation}: Prolog answers <b>{'true' if got else 'false'}</b> to <code>?- {g}.</code>, "
                            f"but it should be <b>{'true' if want else 'false'}</b>. {why}")
                return report.show()
        report.ok(f"{situation}: " + ", ".join(f"{g} {'✓' if bool(m.rows) else '✗'}" for g, (m, _) in zip(goals, pairs)))
    report.show()
    _animate_proof(path, "deploy")


_CHECKS["release.pl"] = check_release


# ------------------------------------------------------------------ Part 2: unification and recursion
def check_courses(path="courses.pl"):
    """Asks needs/2 and missing/3 eight questions, then animates the proof of ?- needs(neural_networks, calculus)."""
    path = _Path(path)
    report = _Report("Part 2: needs and missing")
    if _missing_rules(report, path, ["needs", "missing"]) or _first_problem(report, path):
        return report.show()
    tests = [("needs(programming_2, P)", "P", "needs"), ("needs(ai, P)", "P", "needs"),
             ("needs(neural_networks, calculus)", "yes", "needs"), ("needs(C, discrete_math)", "C", "needs"),
             ("needs(calculus, P)", "P", "needs"), ("needs(ai, ai)", "yes", "needs"),
             ("missing(bibek, ai, P)", "P", "missing"), ("missing(asha, neural_networks, P)", "P", "missing")]
    qs = [q if t != "yes" else f"{q}, Y = yes" for q, t, _ in tests]
    pairs = _compare(path, "courses", qs, [t if t != "yes" else "Y" for q, t, _ in tests])
    for (q, t, name), (mine, model) in zip(tests, pairs):
        if mine.error:
            kind, text = mine.error
            report.fail(f"<code>?- {_esc(q)}.</code> {_explain(kind, text)}")
            if kind in ("stack", "timeout"):
                report.info("Prolog proves the goals of a body from left to right. In <code>needs(C, P) :- needs(M, P), requires(C, M).</code> "
                            "the first goal is the same question again, so Prolog never gets to requires. Swap them.")
            return report.show()
        got, want = sorted(set(mine.rows)), sorted(set(model.rows))
        if t == "yes":
            got_s, want_s = ("true" if mine.rows else "false"), ("true" if model.rows else "false")
        else:
            got_s, want_s = ", ".join(got) or "false", ", ".join(want) or "false"
        if got != want:
            lost = [x for x in want if x not in got]
            extra = [x for x in got if x not in want]
            if name == "needs":
                why = ("Only the direct requirements? Add the recursive clause: C needs P if C requires M and M needs P."
                       if lost and not extra else "A course should not need itself or courses that are not below it.")
            else:
                why = (f"{_esc(', '.join(extra))} {'is' if len(extra) == 1 else 'are'} already passed: use <code>\\+ passed(S, P)</code>."
                       if extra else "Use needs/2, not requires/2: also the requirements of the requirements count.")
            report.fail(f"<code>?- {_esc(q)}.</code> Your answers: <b>{_esc(got_s)}</b>. Right: <b>{_esc(want_s)}</b>. {why}")
            return report.show()
        dup = len(mine.rows) - len(set(mine.rows))
        report.ok(f"<code>?- {_esc(q)}.</code> → {_esc(got_s)}" + (f" <span style='color:{SOFT}'>({dup} found twice)</span>" if dup else ""))
    report.show()
    _animate_proof(path, "needs(neural_networks, calculus)")


_CHECKS["courses.pl"] = check_courses


# ------------------------------------------------------------------ Part 3: a Bayesian network in Prolog
_VARS = ["burglary", "earthquake", "alarm", "john_calls", "mary_calls"]


def _floats(text):
    num = r"(?:(?<![\w)\]])-)?(?:\d+\.\d+(?:[eE][-+]?\d+)?|\d+[eE][-+]?\d+)"     # t-0.28 is a pair, not -0.28
    return [float(x) for x in _re.findall(num, text)]


def _assignment(values):
    return "[" + ",".join(f"{v}-{x}" for v, x in zip(_VARS, values)) + "]"


def check_bayes(path="alarm.pl"):
    """Checks joint/2 on two assignments and enumeration_ask/3 on three questions; animates the sum of the first one."""
    path = _Path(path)
    report = _Report("Part 3: joint and enumeration_ask")
    if _missing_rules(report, path, ["joint", "enumeration_ask"]) or _first_problem(report, path):
        return report.show()
    joint_tests = [["f", "f", "t", "t", "t"], ["t", "f", "t", "f", "t"]]
    pairs = _compare(path, "alarm", [f"joint({_assignment(a)}, P)" for a in joint_tests], ["P"] * 2)
    for a, (mine, model) in zip(joint_tests, pairs):
        text = ", ".join(("" if x == "t" else "¬") + v for v, x in zip(_VARS, a))
        if mine.error:
            report.fail(f"joint for P({text}): {_explain(*mine.error)}")
            return report.show()
        want = _floats(model.rows[0])[0]
        got = _floats(mine.rows[0]) if mine.rows else []
        if not got or abs(got[0] - want) > 1e-12:
            report.fail(f"P({text}) should be {want:.8f}, your joint/2 gave {_esc(mine.rows[0] if mine.rows else 'false')}. "
                        "Multiply <code>prob(V, X, A, PV)</code> for <b>every</b> variable V of <code>variables/1</code>, "
                        "with X its value in the assignment A.")
            return report.show()
        report.ok(f"P({text}) = {got[0]:.8f}")
    tests = [("burglary", "[john_calls-t, mary_calls-t]"), ("alarm", "[earthquake-t]"),
             ("earthquake", "[burglary-t, alarm-t]")]
    shown = None
    for X, e in tests:
        q = f"enumeration_ask({X}, {e}, D)"
        mine = _prolog([path], ["spy(joint/2)", f"rows({_q(q)}, 'D')"])[2]
        model = _prolog([_with_reference(path, "alarm")], [f"rows({_q(q)}, 'D')"])[1]
        terms = [s for s in mine.spied]
        if shown is None:
            shown = (X, e, terms, mine.rows[0] if mine.rows else "")
        if mine.error:
            report.fail(f"<code>?- {_esc(q)}.</code> {_explain(*mine.error)}")
            return report.show()
        want = _floats(model.rows[0])
        if not mine.rows:
            report.fail(f"<code>?- {_esc(q)}.</code> answered false. It should give D = {_esc(model.rows[0])}.")
            return report.show()
        row = mine.rows[0]
        got = _floats(row)
        if not _re.match(r"^\[t-.*,f-.*\]$", row.replace(" ", "")) or len(got) != 2:
            report.fail(f"<code>?- {_esc(q)}.</code> gave D = {_esc(row)}. Return the list <code>[t-PTrue, f-PFalse]</code>.")
            return report.show()
        if abs(got[0] - want[0]) > 1e-6:
            if abs(sum(got) - 1) > 1e-6:
                why = f"Your two numbers add up to {sum(got):.6f}, not 1: normalise, divide both by their sum."
            elif len(terms) < 2 ** (len(_VARS) - e.count("-")):
                why = "Sum the joint over <b>all</b> assignments of the hidden variables, once for X = t and once for X = f."
            else:
                why = "Each assignment must contain the evidence, the value of X and one assignment of the hidden variables."
            report.fail(f"<code>?- {_esc(q)}.</code> P({X} = t) is {got[0]:.4f} in your answer, but it is {want[0]:.4f}. {why}")
            shown = (X, e, terms, row)
            break
        report.ok(f"P({X} | {_esc(e[1:-1])}) = {got[0]:.4f}, from {_n(len(terms), 'call')} of your joint/2")
    report.show()
    if shown and shown[2]:
        X, e, terms, row = shown
        _animate_sum(X, e, terms)


def _animate_sum(X, e, terms):
    evidence = dict(p.split("-") for p in e.strip("[]").replace(" ", "").split(",") if p)
    hidden = [v for v in _VARS if v != X and v not in evidence]
    cols = "".join(f"<th>{h}</th>" for h in hidden)
    parsed = []
    for t in terms:
        m = _re.match(r"joint\(\[(.*)\],(.*)\)$", t.replace(" ", ""))
        if not m:
            continue
        a = dict(p.split("-", 1) for p in m.group(1).split(","))
        p = _floats(m.group(2))
        parsed.append((a, p[0] if p else 0.0))
    frames = []
    for k in range(len(parsed) + 2):
        sums, rows = {"t": 0.0, "f": 0.0}, []
        for i, (a, p) in enumerate(parsed[:k]):
            x = a.get(X, "?")
            if x in sums:
                sums[x] += p
            rows.append(f"<tr class='{'now' if i == k - 1 else ''}'><td><b>{x}</b></td>" +
                        "".join(f"<td>{a.get(h, '?')}</td>" for h in hidden) + f"<td>{p:.6f}</td></tr>")
        html = f"<table class='c3t'><tr><th>{X}</th>{cols}<th>P from your joint/2</th></tr>{''.join(rows)}</table>"
        html += f"<p>Σ for {X} = t: <b>{sums['t']:.6f}</b> · Σ for {X} = f: <b>{sums['f']:.6f}</b></p>"
        if k == len(parsed) + 1 and sums["t"] + sums["f"] > 0:
            tot = sums["t"] + sums["f"]
            html += f"<p>α = 1 / {tot:.6f} → P({X} = t | e) = <b>{sums['t'] / tot:.4f}</b>, P({X} = f | e) = <b>{sums['f'] / tot:.4f}</b></p>"
            info = "Normalise: divide both sums by their total."
        elif k == 0:
            info = "Press <b>Play</b>. Every row is one call of your joint/2: findall collected them by backtracking through assign/2."
        else:
            info = f"Call {min(k, len(parsed))} of {len(parsed)}"
        frames.append({"html": html, "info": info})
    _player({"view": "frames", "title": f"?- enumeration_ask({X}, {e}, D).   What your program summed", "frames": frames, "speed": "normal"})


_CHECKS["alarm.pl"] = check_bayes

_setup()
