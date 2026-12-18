from parts import code, header, hints, md, question, stub, submission, task

NAME = "Lab_01_Expert_System_Forward_Backward_Chaining_Frames"
REF = "reference_expert.py"


def cells(solution):
    q = lambda label, text, answer: question(solution, label, text, answer)
    return [
        *header(1, "An expert system: forward chaining, backward chaining and frames",
                "The college help desk gets the same laptop problems every week. Its knowledge is written as **rules**: "
                "*IF the fan spins AND the screen is black AND an external monitor works THEN it is the display.* You write "
                "the **inference engine**, the part of an expert system that uses the rules, in its two directions, and then "
                "a second way to store knowledge: **frames** with inheritance.",
                [("0–8 min", "The knowledge base", "nothing: read the rules"),
                 ("8–30 min", "**Part 1** Forward chaining", "`forward_chain`"),
                 ("30–55 min", "**Part 2** Backward chaining", "`backward_chain`"),
                 ("55–72 min", "**Part 3** Frames and inheritance", "`get_value`, `is_kind_of`"),
                 ("72–75 min", "Finish", "your comparison")]),

        md("""---
## The knowledge base (0–8 min)

An expert system has three parts: the **knowledge base** (the rules, written by an expert), the **working memory** (the facts of this case) and the **inference engine** (your code).

| You use | It is |
|---|---|
| `rule.name`, `rule.conditions`, `rule.conclusion` | one rule: `R3`, a list of facts, one fact |
| `fact in memory` | is this fact known now? |
| `memory.add(fact, rule)` | write a new fact, and the rule that gave it |
| `memory.facts` | the list of all known facts |
| `RULES`, `CASES` | the 13 rules, and five cases with their observations |"""),
        code('''rules()
memory = WorkingMemory(CASES["black screen"])
print(memory.facts)
print("fan_spins" in memory, "display_fault" in memory)'''),

        # ---------------------------------------------------------------- Part 1
        md("""---
## Part 1: Forward chaining (8–30 min)

**Data-driven**: begin with the facts and see what follows.

**The steps** (match, act, repeat)

1. Go through the rules in order. A rule can **fire** if all its conditions are in memory and its conclusion is not.
2. When a rule fires, add its conclusion to memory.
3. If a whole pass over the rules fired nothing, stop and return the memory.
4. Otherwise go to step 1: a new fact can make an earlier rule true.

**Rule for your code**: add facts only with `memory.add(rule.conclusion, rule)`, so that the expert system can later explain *how* it found each fact."""),
        q("Q1 · predict.", "Case *slow after update*: boots, slow, disk_full, high_cpu, recent_update. Which advice will the system give? Rule R0 needs two facts that are not observations. Can it fire in the first pass?",
          "Free disk space (R7, R8), wait one hour after the update (R9, R10) and buy a larger disk (R0). R0 cannot fire in the first pass: when the pass reaches it, storage_problem and update_indexing are not known yet. It fires in the second pass. That is why step 4 repeats the passes."),
        task(solution, "# Part 1: write forward_chain. Then run this cell.",
             stub("forward_chain", "rules, memory", "Fire rules until nothing new can be added. Return the memory."),
             REF, ["forward_chain"], "check_forward(forward_chain)"),
        hints("""A `while True:` loop around a `for rule in rules:` loop. Keep a flag `fired = False` at the start of every pass.""",
              """The test is `rule.conclusion not in memory and all(c in memory for c in rule.conditions)`. After the `for` loop: `if not fired: return memory`."""),
        q("Q2 · explain.", "Play the animation of the case *black screen*. In which order did the rules fire? Why must the test *conclusion not in memory* be there?",
          "R3 (display_fault), then R4 (replace the screen cable), both in the first pass; the second pass fires nothing and the loop stops. Without the test, R3 would fire again in every pass, `fired` would always be True, and the loop would never end."),

        # ---------------------------------------------------------------- Part 2
        md("""---
## Part 2: Backward chaining (30–55 min)

**Goal-driven**: begin with a question, *should we replace the screen cable?*, and look only at the rules that can answer it.

**The steps** to prove a goal

1. If the goal is in memory, return **True**.
2. For every rule whose conclusion is the goal: try to prove **all** its conditions, each with backward chaining (the function calls itself). If all are proved, return **True**.
3. Return **False**.

**Rules for your code**

- `backward_chain(rules, memory, goal, seen=frozenset())` returns True or False.
- `seen` holds the goals that you are already trying. If the goal is in `seen`, return False: otherwise two rules *a needs b* and *b needs a* send the search round in a circle forever. Pass `seen | {goal}` to the conditions."""),
        q("Q3 · predict.", "Case *black screen*, goal *advice: reseat the RAM*. Which facts will backward chaining look up before it says False?",
          "The goal itself, then memory_fault (R6), then the conditions of R5: fan_spins and screen_black are known, beeps is not and no rule concludes it, so R5 fails, memory_fault fails, and the answer is False. It never looks at the wifi or the disk."),
        task(solution, "# Part 2: write backward_chain. Then run this cell.",
             stub("backward_chain", "rules, memory, goal, seen=frozenset()", "True if goal can be proved from memory with the rules."),
             REF, ["backward_chain"], "check_backward(backward_chain)"),
        hints("""The order matters: first `if goal in memory: return True`, then `if goal in seen: return False`.""",
              """For a rule with `rule.conclusion == goal`: `if all(backward_chain(rules, memory, c, seen | {goal}) for c in rule.conditions): return True`."""),
        q("Q4 · explain.", "Play the animation. The indentation shows which goal needed which. Compare with forward chaining: which one looked at fewer facts for this question, and when is each direction the better choice?",
          "Backward chaining looked up only the facts on the way to the goal; forward chaining derived everything that follows, also facts nobody asked about. Backward is better when there is one question and many rules (diagnosis: *is it the RAM?*); forward is better when new data arrives and we want all its consequences (monitoring, alarms)."),

        # ---------------------------------------------------------------- Part 3
        md("""---
## Part 3: Frames and inheritance (55–72 min)

Rules are one way to store knowledge. **Frames** are another: each thing is a frame with **slots**, and `is_a` points to a more general frame. A slot that a frame does not have is **inherited** from above. A slot written lower down **overrides** the one above: a Device can install apps, but a Chromebook cannot.

| You use | It is |
|---|---|
| `kb.slots(frame)` | the dict of slots written **in this frame only**, with `"is_a"` for its parent |

**The steps** to find the value of a slot

1. Look at the slots of the frame. If the slot is there, return its value.
2. Otherwise go to the frame named in `is_a` and go to step 1.
3. If there is no `is_a` any more, return **None**.

`is_kind_of(kb, frame, category)` follows the same chain and says whether `category` is on it."""),
        code('frames_net()\nkb = FrameBase()\nprint(kb.slots("Chromebook"))'),
        q("Q5 · predict.", "What is *Ram's laptop . can_install_apps*, and from which frame does the answer come? And *Sita's laptop . warranty_years*?",
          "False, from Chromebook: it is the nearest frame on the chain that has the slot, so it overrides True from Device. Sita's laptop has 2 years, from Gaming laptop, which overrides the 1 year of Device."),
        task(solution, "# Part 3: write get_value and is_kind_of. Then run this cell.",
             stub("get_value", "kb, frame, slot", "The value of slot for frame, inherited along is_a. None if no frame has it.") + "\n\n\n" +
             stub("is_kind_of", "kb, frame, category", "True if category is frame itself or on its is_a chain."),
             REF, ["get_value", "is_kind_of"], "check_frames(get_value, is_kind_of)"),
        hints("""A `while frame is not None:` loop. Inside: `slots = kb.slots(frame)`, the test, then `frame = slots.get("is_a")`.""",
              """`.get("is_a")` returns None at the top frame, so the loop ends by itself."""),
        q("Q6 · explain.", "Play the animation. How many frames did your code look at to answer *Ram's laptop . can_install_apps*? Why does the search stop at the first frame that has the slot instead of going on to Device?",
          "Three: Ram's laptop, Chromebook, and there it stops. The nearest value is the most specific knowledge, so it must win; Device only gives the default for devices that do not say anything else. Going on would return True, which is wrong for a Chromebook."),

        # ---------------------------------------------------------------- Finish
        md("---\n## Finish (72–75 min)"),
        q("Q7 · conclude.", "A real help desk system must also **explain** its advice (*why do you say that?*). Which information does your forward chaining already keep for this? Name one thing in this knowledge base that would be easier to write as frames than as rules, and one that is easier as rules.",
          "`memory.add(fact, rule)` stores the rule that gave every fact, so the system can answer *how*: replace the screen cable because of R4, because display_fault, because of R3 and the three observations. Frames are easier for facts about kinds of devices with defaults and exceptions (battery, keyboard, warranty); rules are easier for cause and effect: IF these symptoms THEN this fault."),
        submission([("Part 1: forward chaining works (Done), Q1, Q2", 8),
                    ("Part 2: backward chaining works, also with the circle (Done), Q3, Q4", 9),
                    ("Part 3: frames work (Done), Q5, Q6", 5),
                    ("Q7: explanation and representation", 3)]),
    ]
