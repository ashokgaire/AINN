/* Diagrams of the five agent programs (2.4.2): for each agent its structure (parts and arrows) and the
   states it passes through, stepped together. One cleaning robot does the same job in every diagram.
   Slides use data-demo="diagram-reflex", "-model", "-goal", "-utility" and "-learning".
   "diagram-coding" places a coding assistant (Claude Code, Codex) in the same picture. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;

  /* ---------- geometry shared by the five structure diagrams ---------- */
  const K = {x: 32, w: 186};          /* left column: what the agent knows */
  const C = {x: 300, w: 288};         /* right column: from sensors to actuators */
  const MID = C.x + C.w / 2;
  const AGENT = {x: 12, right: 612};
  const ENV = {x: 704, w: 144};
  const know = (y, t, kind, idle, extra = {}) => ({x: K.x, w: K.w, y, h: 46, t, kind, idle, ...extra});
  const chain = (y, t, kind, idle, extra = {}) => ({x: C.x, w: C.w, y, h: 54, t, kind, idle, ...extra});
  const port = (y, t) => ({x: C.x, w: C.w, y, h: 34, t, kind: "io"});
  const down = (id, a, b) => ({id, d: `M${MID} ${a} L${MID} ${b - 3}`});
  const across = (id, a, b, both) => ({id, both, d: `M${K.x + K.w + (both ? 3 : 0)} ${a} C262 ${a} 256 ${b} ${C.x - 3} ${b}`});
  const percepts = y => ({id: "percepts", d: `M${ENV.x} ${y} L${C.x + C.w + 3} ${y}`, label: ["percepts"], lx: 658, ly: y - 8});
  const action = y => ({id: "action", d: `M${C.x + C.w} ${y} L${ENV.x - 3} ${y}`, label: ["action"], lx: 658, ly: y - 8});

  /* ---------- geometry of the row of states ---------- */
  const SX = [14, 239, 464, 689];
  const SW = 156;
  const state = (i, t, sub, extra = {}) => ({x: SX[i], y: 67, w: SW, h: 56, t, sub, ...extra});
  const mid = i => SX[i] + SW / 2;
  const next = (id, i, label) => ({id, d: `M${SX[i] + SW} 95 L${SX[i + 1] - 3} 95`, label, lx: SX[i] + SW + 34, ly: label.length > 1 ? 72 : 86});
  const over = (id, i, j, label) => ({id, d: `M${mid(i)} 67 C${mid(i)} 20 ${mid(j)} 20 ${mid(j)} 64`, label, lx: (mid(i) + mid(j)) / 2, ly: 26});
  const under = (id, i, j, label) => ({id, d: `M${mid(i)} 123 C${mid(i)} 170 ${mid(j)} 170 ${mid(j)} 126`, label, lx: (mid(i) + mid(j)) / 2, ly: 174});
  const loop = (id, i, label) => ({id, d: `M${mid(i) - 18} 67 C${mid(i) - 36} 22 ${mid(i) + 36} 22 ${mid(i) + 18} 64`, label, lx: mid(i), ly: 26});

  const INFO = {
    sensors: "<b>Sensors</b> turn the environment into a percept. Here: which room the robot is in, and whether that room is dirty.",
    actuators: "<b>Actuators</b> turn the chosen action into a change in the environment. Here: wheels and suction.",
    now: "<b>What the world is like now</b> is the agent's picture of the current situation. Without memory it is only the current percept.",
    rules: "<b>Condition–action rules</b> say “if the situation looks like this, do that”. The first rule that matches fires.",
    decide: "<b>What action I should do now</b> is the decision. The agents differ in what they base it on: rules, a goal, a utility or experience.",
    state: "<b>Internal state</b> is memory. It keeps what the sensors cannot see at this moment, and every new percept updates it.",
    evolves: "<b>How the world evolves</b> is the transition model without the agent: what changes, or stays, on its own.",
    effects: "<b>What my actions do</b> is knowledge of effects. With it the agent can update its memory, and can imagine an action before doing it.",
    predict: "<b>What happens if I do action A</b> is imagination. The agent follows a chain of actions in its head before it moves.",
    goals: "<b>Goals</b> describe the situations that are wanted. A goal answers only yes or no: reached or not reached.",
    happy: "<b>How good that outcome is</b> puts a number on each imagined outcome, so that two ways of reaching the goal can be compared.",
    utility: "<b>The utility function</b> gives each outcome a number. Under uncertainty the agent takes the action with the highest expected utility.",
    standard: "<b>The performance standard</b> is fixed and outside the agent. Otherwise the agent could “improve” by lowering it.",
    critic: "<b>The critic</b> compares what happened with the performance standard and sends feedback. It does not choose actions.",
    learner: "<b>The learning element</b> uses the feedback to change the performance element.",
    problem: "<b>The problem generator</b> suggests something new to try, even if it does not look best today. That is how new experience arrives.",
    performer: "<b>The performance element</b> chooses the action. It can be any of the four agents before this one.",
    none: "<b>No internal state.</b> This agent forgets every percept as soon as it has acted.",
  };

  const A0 = {at: 0, dirt: [5, 5]};
  const spec = {};

  /* ---------- 1. simple reflex ---------- */
  spec.reflex = () => {
    const steps = [];
    [
      [A0, "[A, Dirty]", "if Dirty → Suck", "Suck", "s1", "e1", "s2", {at: 0, dirt: [0, 5]}, "Room A is clean now."],
      [null, "[A, Clean]", "if in A → Right", "Right", "s2", "e2", "s3", {at: 1, dirt: [0, 5]}, "The robot is in room B, and B is dirty."],
      [null, "[B, Dirty]", "if Dirty → Suck", "Suck", "s3", "e3", "s4", {at: 1, dirt: [0, 0]}, "Both rooms are clean. The job is done, but the robot cannot know it."],
      [null, "[B, Clean]", "if in B → Left", "Left", "s4", "e4", "s2", {at: 0, dirt: [0, 0]}, "It drives back to a room that it has cleaned before."],
      [null, "[A, Clean]", "if in A → Right", "Right", "s2", "e5", "s4", {at: 1, dirt: [0, 0]}, "Left, right, left, right. Without memory this loop never ends."],
    ].forEach(([world, percept, rule, act, from, edge, to, after, end]) => {
      steps.push({on: ["sensors", "now"], edges: ["percepts", "e-now"], vals: {now: `percept = ${percept}`, rules: "", decide: ""}, world, state: from, say: `<b>Sense.</b> The percept is ${percept}. That is all the robot knows.`});
      steps.push({on: ["rules", "decide"], edges: ["e-rules", "e-decide"], vals: {rules: rule, decide: act}, state: from, say: `<b>Match a rule.</b> “${rule}” fits this percept, so the action is ${act}.`});
      steps.push({on: ["actuators"], edges: ["e-act", "action"], world: after, state: to, trans: edge, say: `<b>Act: ${act}.</b> ${end}`});
    });
    return {
      h: 322,
      nodes: {
        sensors: port(40, "Sensors"),
        none: know(104, "No memory", "ghost", "the past is forgotten"),
        now: chain(100, "What the world is like now", "sense", "only the current percept"),
        rules: know(188, "Condition–action rules", "rule", "if this → do that", {isNew: true}),
        decide: chain(184, "What action I should do now", "decide", "the first rule that matches"),
        actuators: port(268, "Actuators"),
      },
      edges: [percepts(57), down("e-now", 74, 100), down("e-decide", 154, 184), across("e-rules", 211, 211), down("e-act", 238, 268), action(285)],
      rooms: ["Room A", "Room B"],
      start: A0,
      statesTitle: "States it can tell apart: only percepts",
      states: {
        h: 184,
        nodes: {s1: state(0, "[A, Dirty]", "percept", {start: true}), s2: state(1, "[A, Clean]", "percept"), s3: state(2, "[B, Dirty]", "percept"), s4: state(3, "[B, Clean]", "percept")},
        edges: [next("e1", 0, ["Suck"]), next("e2", 1, ["Right"]), next("e3", 2, ["Suck"]), over("e5", 1, 3, ["Right, if B is already clean"]), under("e4", 3, 1, ["Left"])],
      },
      steps,
      facts: [["Decides with", "the current percept and fixed rules"], ["Works when", "one percept is enough to choose well"], ["Fails when", "the past matters: it loops for ever"]],
    };
  };

  /* ---------- 2. model-based reflex ---------- */
  spec.model = () => {
    const steps = [];
    [
      [A0, "[A, Dirty]", "A dirty · B unknown", "if room dirty → Suck", "Suck", "b1", "e1", "b2", {at: 0, dirt: [0, 5]}, "It knows what Suck does, so it remembers that A is clean."],
      [null, "[A, Clean]", "A clean · B unknown", "if a room is unknown → go there", "Right", "b2", "e2", "b3", {at: 1, dirt: [0, 5]}, "The new percept fills the gap in its memory: B is dirty."],
      [null, "[B, Dirty]", "A clean · B dirty", "if room dirty → Suck", "Suck", "b3", "e3", "b4", {at: 1, dirt: [0, 0]}, "Now it believes that both rooms are clean."],
      [null, "[B, Clean]", "A clean · B clean", "if all rooms clean → Stop", "Stop", "b4", "e4", "b4", null, "It cannot see room A from here, but it remembers it. So it can stop."],
    ].forEach(([world, percept, belief, rule, act, from, edge, to, after, end]) => {
      steps.push({on: ["sensors", "now"], edges: ["percepts", "e-now"], vals: {now: `percept = ${percept}`, rules: "", decide: ""}, world, state: from, say: `<b>Sense.</b> The percept is ${percept}. The other room is out of sight.`});
      steps.push({on: ["state", "evolves", "effects", "now"], edges: ["e-state", "e-evolves", "e-effects"], vals: {state: belief, now: belief}, state: from, say: `<b>Update the state.</b> Old memory, the model and the new percept together give: ${belief}.`});
      steps.push({on: ["rules", "decide"], edges: ["e-rules", "e-decide"], vals: {rules: rule, decide: act}, state: from, say: `<b>Match a rule.</b> The rule reads the remembered state, not only the percept: ${rule}.`});
      steps.push({on: ["actuators"], edges: ["e-act", "action"], world: after, state: to, trans: edge, say: `<b>Act: ${act}.</b> ${end}`});
    });
    return {
      h: 372,
      nodes: {
        sensors: port(40, "Sensors"),
        state: know(44, "State (memory)", "believe", "what it remembers", {isNew: true}),
        evolves: know(106, "How the world evolves", "believe", "clean rooms stay clean", {isNew: true}),
        effects: know(168, "What my actions do", "believe", "Suck makes a room clean", {isNew: true}),
        now: chain(100, "What the world is like now", "sense", "percept + memory + model"),
        rules: know(238, "Condition–action rules", "rule", "if this → do that"),
        decide: chain(234, "What action I should do now", "decide", "the first rule that matches"),
        actuators: port(318, "Actuators"),
      },
      edges: [percepts(57), down("e-now", 74, 100), across("e-state", 67, 112, true), across("e-evolves", 129, 127), across("e-effects", 191, 143), down("e-decide", 154, 234), across("e-rules", 261, 261), down("e-act", 288, 318), action(335)],
      rooms: ["Room A", "Room B"],
      start: A0,
      statesTitle: "States it can tell apart: what it believes about both rooms",
      states: {
        h: 184,
        nodes: {b1: state(0, "A dirty · B ?", "robot in A", {start: true}), b2: state(1, "A clean · B ?", "robot in A"), b3: state(2, "A clean · B dirty", "robot in B"), b4: state(3, "A clean · B clean", "robot in B", {final: true})},
        edges: [next("e1", 0, ["Suck"]), next("e2", 1, ["Right,", "sees dirt"]), next("e3", 2, ["Suck"]), loop("e4", 3, ["Stop"]), under("e5", 1, 3, ["Right, sees a clean room"])],
      },
      steps,
      facts: [["New part", "internal state and a model of the world"], ["Works when", "important things are out of sight"], ["Fails when", "it must look ahead: rules do not plan"]],
    };
  };

  /* ---------- 3. goal-based ---------- */
  spec.goal = () => {
    const start = {at: 0, dirt: [0, 5]};
    const plan = ["Right", "Suck", "Left"];
    const steps = [];
    [
      [start, "[A, Clean]", "in A · B dirty", 0, "g1", {at: 1, dirt: [0, 5]}, "One step of the plan is done."],
      [null, "[B, Dirty]", "in B · B dirty", 1, "g2", {at: 1, dirt: [0, 0]}, "All rooms are clean, but the robot is not home. The goal is not reached yet."],
      [null, "[B, Clean]", "in B · all clean", 2, "g3", {at: 0, dirt: [0, 0]}, "All clean and back home. The goal test says yes."],
    ].forEach(([world, percept, belief, k, edge, after, end]) => {
      const rest = plan.slice(k);
      const ids = ["g1", "g2", "g3"].slice(k);
      steps.push({on: ["sensors", "state", "evolves", "effects", "now"], edges: ["percepts", "e-now", "e-state", "e-evolves", "e-effects"], vals: {now: belief, state: belief, predict: "", goals: "", decide: ""}, world, state: `s${k}`, say: `<b>Sense and update.</b> The percept is ${percept}. Together with its memory: ${belief}.`});
      steps.push({on: ["predict", "evolves", "effects"], edges: ["e-predict", "e-evolves2", "e-effects2"], vals: {predict: `${rest.join(" → ")} → goal`}, state: `s${k}`, imagine: ids, say: `<b>Imagine.</b> Before it moves, it follows the arrows in its head: ${rest.join(", then ")} leads to the goal.`});
      steps.push({on: ["goals", "decide"], edges: ["e-goals", "e-decide"], vals: {goals: "all clean and home in A", decide: `${plan[k]}, the first step of the plan`}, state: `s${k}`, imagine: ids, say: `<b>Compare with the goal.</b> This plan reaches it, so the robot takes the first step: ${plan[k]}.`});
      steps.push({on: ["actuators"], edges: ["e-act", "action"], world: after, state: `s${k + 1}`, trans: edge, say: `<b>Act: ${plan[k]}.</b> ${end}`});
    });
    return {
      h: 426,
      nodes: {
        sensors: port(40, "Sensors"),
        state: know(44, "State (memory)", "believe", "what it remembers"),
        evolves: know(112, "How the world evolves", "believe", "clean rooms stay clean"),
        effects: know(180, "What my actions do", "believe", "Suck makes a room clean"),
        now: chain(100, "What the world is like now", "sense", "percept + memory + model"),
        predict: chain(194, "What happens if I do action A", "weigh", "try it in the head first", {isNew: true}),
        goals: know(292, "Goals", "weigh", "all clean and home in A", {isNew: true}),
        decide: chain(288, "What action I should do now", "decide", "the first step of a plan that works"),
        actuators: port(372, "Actuators"),
      },
      edges: [percepts(57), down("e-now", 74, 100), across("e-state", 67, 112, true), across("e-evolves", 129, 127), across("e-effects", 197, 143), across("e-evolves2", 141, 212), across("e-effects2", 209, 230), down("e-predict", 154, 194), down("e-decide", 248, 288), across("e-goals", 315, 315), down("e-act", 342, 372), action(389)],
      rooms: ["Room A (home)", "Room B"],
      start,
      statesTitle: "State space: the map that it searches for a path to the goal",
      states: {
        h: 184,
        nodes: {s0: state(0, "in A · B dirty", "start", {start: true}), s1: state(1, "in B · B dirty", "on the way"), s2: state(2, "in B · all clean", "goal? not yet"), s3: state(3, "in A · all clean", "GOAL", {final: true})},
        edges: [loop("x0", 0, ["Suck: nothing changes"]), next("g1", 0, ["Right"]), next("g2", 1, ["Suck"]), next("g3", 2, ["Left"]), under("x1", 1, 0, ["Left: back again"]), under("x2", 3, 2, ["Right: away from the goal"])],
      },
      steps,
      facts: [["New part", "goals, and looking ahead to reach them"], ["Works when", "the goal can change: same program, new plan"], ["Fails when", "several plans work: a goal cannot rank them"]],
    };
  };

  /* ---------- 4. utility-based ---------- */
  spec.utility = ({p = 20} = {}) => {
    const start = {at: 1, dirt: [0, 5], baby: "asleep"};
    const turbo = (10 * (100 - p) - 20 * p) / 100;
    const quiet = 7;
    const tie = Math.abs(turbo - quiet) < 1e-9;
    const pickTurbo = turbo > quiet && !tie;
    const num = v => U.signed(v, 1).replace("+", "");
    const best = pickTurbo ? "Turbo" : "Quiet";
    const chance = `${100 - p}% +10, ${p}% −20`;
    const steps = [
      {on: ["sensors", "state", "evolves", "effects", "now"], edges: ["percepts", "e-now", "e-state", "e-evolves", "e-effects"], vals: {now: "in B · dirty · baby asleep", state: "baby asleep since 13:00", predict: "", happy: "", decide: ""}, world: start, state: "s0", say: "<b>Sense and update.</b> Room B is dirty and the baby is asleep. Both cleaning modes would reach the goal “room clean”."},
      {on: ["predict", "evolves", "effects"], edges: ["e-predict", "e-evolves2", "e-effects2"], vals: {predict: `Quiet: 1 outcome · Turbo: ${p === 0 ? 1 : 2} outcome${p === 0 ? "" : "s"}`}, state: "s0", imagine: ["q", "t", "t1", ...(p ? ["t2"] : [])], say: `<b>Imagine.</b> Quiet mode is slow but safe. Turbo is fast, ${p ? `and wakes the baby in ${p}% of the cases` : "and at 0% it never wakes the baby"}.`},
      {on: ["utility", "happy"], edges: ["e-utility", "e-happy"], vals: {happy: `Quiet ${num(quiet)} · Turbo ${num(turbo)}`}, state: "s0", imagine: ["q", "t", "t1", ...(p ? ["t2"] : [])], say: `<b>Value the outcomes.</b> Quiet is worth 7. Turbo: ${100 - p}% × 10 + ${p}% × (−20) = ${num(turbo)} on average.`},
      {on: ["decide"], edges: ["e-decide"], vals: {decide: tie ? "a tie: both are equally good" : `${best}: highest expected utility`}, state: "s0", imagine: pickTurbo ? ["t"] : ["q"], say: tie ? "<b>Choose.</b> Both expect 7, so either choice is rational. This robot takes Quiet." : `<b>Choose.</b> ${best} has the higher expected utility${pickTurbo ? ": at this low risk the speed pays off" : ": the risk costs more than the speed gains"}.`},
      pickTurbo
        ? {on: ["actuators"], edges: ["e-act", "action"], world: {at: 1, dirt: [0, 0], baby: "asleep"}, state: "t1", trans: ["t", "t1"], say: `<b>Act: Turbo.</b> This time the baby sleeps on.${p ? " A bad outcome was possible, and the choice would still have been rational." : ""}`}
        : {on: ["actuators"], edges: ["e-act", "action"], world: {at: 1, dirt: [0, 0], baby: "asleep"}, state: "q1", trans: ["q"], say: "<b>Act: Quiet.</b> The room is clean after 30 minutes and the baby is still asleep."},
    ];
    const out = (y, t, sub, value) => ({x: 548, y, w: 222, h: 50, t, sub, value, final: true});
    return {
      h: 492,
      nodes: {
        sensors: port(40, "Sensors"),
        state: know(44, "State (memory)", "believe", "what it remembers"),
        evolves: know(112, "How the world evolves", "believe", "noise can wake a baby"),
        effects: know(180, "What my actions do", "believe", "Turbo is fast but loud"),
        now: chain(100, "What the world is like now", "sense", "percept + memory + model"),
        predict: chain(188, "What happens if I do action A", "weigh", "every outcome and its chance"),
        utility: know(280, "Utility function", "value", "one number per outcome", {isNew: true}),
        happy: chain(276, "How good that outcome is", "value", "compare numbers, not yes or no", {isNew: true}),
        decide: chain(360, "What action I should do now", "decide", "the highest expected utility"),
        actuators: port(438, "Actuators"),
      },
      edges: [percepts(57), down("e-now", 74, 100), across("e-state", 67, 112, true), across("e-evolves", 129, 127), across("e-effects", 197, 143), across("e-evolves2", 141, 206), across("e-effects2", 209, 224), down("e-predict", 154, 188), down("e-happy", 242, 276), across("e-utility", 303, 303), down("e-decide", 330, 360), down("e-act", 414, 438), action(455)],
      rooms: ["Room A", "Room B"],
      start,
      statesTitle: "Possible next states: all three are clean, but not equally good",
      states: {
        h: 236,
        nodes: {
          s0: {x: 14, y: 90, w: SW, h: 56, t: "B dirty", sub: "baby asleep", start: true},
          c: {x: 300, y: 138, w: 46, h: 46, chance: true, t: "?", sub: ""},
          q1: out(10, "Clean after 30 min", "baby asleep", "7"),
          t1: out(92, "Clean after 10 min", "baby asleep", "10"),
          t2: out(174, "Clean after 10 min", "baby awake", "−20"),
        },
        edges: [
          {id: "q", d: "M170 108 C250 108 250 35 545 35", label: [`Quiet: certain, expected ${num(quiet)}`], lx: 420, ly: 26},
          {id: "t", d: "M170 128 C230 128 230 161 297 161", label: [`Turbo: expected ${num(turbo)}`], lx: 212, ly: 186},
          {id: "t1", d: "M346 156 C430 150 430 117 545 117", label: [`${100 - p}%`], lx: 492, ly: 110},
          {id: "t2", d: "M346 166 C430 172 430 199 545 199", label: [`${p}%`], lx: 492, ly: 216},
        ],
      },
      steps,
      facts: [["New part", "a number for every outcome"], ["Works when", "goals conflict or outcomes are uncertain"], ["Fails when", "the numbers do not say what people really want"]],
    };
  };

  /* ---------- 5. learning ---------- */
  spec.learning = () => {
    const start = {at: null, dirt: [3, 8]};
    const steps = [];
    let guess = 0;
    for (let day = 1; day <= 3; day += 1) {
      const old = guess;
      guess = old + (8 - old) / 2;
      const knows = `hall 3 · kitchen ${old}`;
      steps.push(day === 1
        ? {on: ["problem", "performer"], edges: ["l-goal", "l-try"], vals: {performer: knows, problem: "try the kitchen first", critic: "", learner: ""}, world: start, state: "k0", say: "<b>Day 1, explore.</b> The hall looks better (3 against 0), but the kitchen was never tried. The problem generator says: try it."}
        : {on: ["performer"], edges: [], vals: {performer: knows, problem: "nothing new today", critic: "", learner: ""}, world: start, state: `k${day - 1}`, say: `<b>Day ${day}, choose.</b> The kitchen is now the better guess (${old} against 3), so the performance element picks it by itself.`});
      steps.push({on: ["actuators"], edges: ["l-act", "action"], world: {at: 1, dirt: [3, 0]}, state: `k${day - 1}`, say: "<b>Act.</b> The robot cleans the kitchen first and picks up 8 spots of dirt."});
      steps.push({on: ["sensors", "standard", "critic"], edges: ["percepts", "l-sense", "l-percept", "l-standard"], vals: {critic: `8 points, surprise +${8 - old}`}, state: `k${day - 1}`, say: `<b>Assess.</b> The critic applies the fixed standard, 1 point per spot: 8 points. The guess was ${old}, so the surprise is +${8 - old}.`});
      steps.push({on: ["learner", "performer"], edges: ["l-feedback", "l-change", "l-know"], vals: {learner: `${old} + ½ × ${8 - old} = ${guess}`, performer: `hall 3 · kitchen ${guess}`}, state: `k${day}`, trans: `u${day}`, say: `<b>Improve.</b> The learning element moves the guess half of the way: ${old} → ${guess}. ${day === 3 ? "The surprise gets smaller every day: the robot has learned." : "Nobody told the robot where to start."}`});
    }
    return {
      h: 470,
      agentTop: 62,
      nodes: {
        standard: {x: K.x, w: K.w, y: 8, h: 38, t: "Performance standard", kind: "rule", idle: "", isNew: true},
        sensors: port(92, "Sensors"),
        critic: know(92, "Critic", "critic", "how well did that go?", {h: 54, isNew: true}),
        learner: know(216, "Learning element", "value", "changes the program", {h: 60, isNew: true}),
        problem: know(366, "Problem generator", "weigh", "suggests something new", {h: 54, isNew: true}),
        performer: chain(205, "Performance element", "decide", "chooses the action (agents 1 to 4)", {h: 82}),
        actuators: port(400, "Actuators"),
      },
      edges: [
        percepts(109), action(417),
        {id: "l-standard", d: "M125 46 L125 89"},
        {id: "l-percept", d: "M300 109 L221 109"},
        {id: "l-sense", d: `M${MID} 126 L${MID} 202`},
        {id: "l-feedback", d: "M125 146 L125 213", label: ["feedback"], lx: 132, ly: 184, anchor: "start"},
        {id: "l-change", d: "M218 232 L297 232", label: ["changes"], lx: 258, ly: 224},
        {id: "l-know", d: "M300 262 L221 262", label: ["knowledge"], lx: 259, ly: 279},
        {id: "l-goal", d: "M125 276 L125 363", label: ["learning goals"], lx: 132, ly: 324, anchor: "start"},
        {id: "l-try", d: "M218 393 C290 393 350 370 350 290", label: ["try this"], lx: 357, ly: 350, anchor: "start"},
        {id: "l-act", d: `M${MID} 287 L${MID} 397`},
      ],
      rooms: ["Hall", "Kitchen"],
      start,
      statesTitle: "States of its knowledge: the guess for “kitchen first”",
      states: {
        h: 140,
        nodes: {k0: state(0, "kitchen 0", "hall 3 looks better", {start: true}), k1: state(1, "kitchen 4", "now the best guess"), k2: state(2, "kitchen 6", "closer to the truth"), k3: state(3, "kitchen 7", "the truth is 8", {final: true})},
        edges: [loop("x0", 0, ["Hall again: no new facts"]), next("u1", 0, ["day 1", "+4"]), next("u2", 1, ["day 2", "+2"]), next("u3", 2, ["day 3", "+1"]), loop("x3", 3, ["next days: closer to 8"])],
      },
      steps,
      facts: [["New part", "a critic and a learning element around the agent"], ["Works when", "nobody can write the rules in advance"], ["Fails when", "feedback is wrong, or it never explores"]],
    };
  };

  /* ---------- 6. a coding assistant in the same picture ---------- */
  spec.coding = () => {
    const red = {files: ["cart.py", "test_cart.py"], test: "1 test fails", ok: false};
    const edited = {files: ["cart.py (edited)", "test_cart.py"], test: "not run yet", ok: null};
    const green = {files: ["cart.py (edited)", "test_cart.py"], test: "all tests pass", ok: true};
    const steps = [];
    [
      [red, "your request + project notes", "a test fails, cause unknown", "reading the test shows the cause", "read test_cart.py and cart.py", "c0", "c1", red, "k1", "It has found the cause: the discount is applied twice."],
      [null, "the text of both files", "cause: discount applied twice", "removing one line fixes it", "edit cart.py", "c1", "c2", edited, "k2", "The file is changed. Whether that was right is still unknown."],
      [null, "the edit was saved", "code changed, not tested", "the tests will show if it works", "run the tests", "c2", "c3", green, "k3", "The tests pass, so the goal test says yes. It stops and reports to you."],
    ].forEach(([world, percept, belief, imagined, act, from, to, after, edge, end], i) => {
      steps.push({on: ["sensors", "state", "now"], edges: ["percepts", "e-now", "e-state"], vals: {now: belief, state: percept, predict: "", goals: "", decide: ""}, world, state: from, say: `<b>Round ${i + 1}, sense and update.</b> New in its context: ${percept}. So the situation is: ${belief}.`});
      steps.push({on: ["predict", "evolves", "effects"], edges: ["e-predict", "e-evolves", "e-effects", "e-evolves2", "e-effects2"], vals: {predict: imagined}, state: from, imagine: ["k1", "k2", "k3"].slice(i), say: `<b>Look ahead.</b> The language model proposes a next step: ${imagined}.`});
      steps.push({on: ["goals", "decide"], edges: ["e-goals", "e-decide"], vals: {goals: "“fix the failing test”", decide: act}, state: from, say: `<b>Choose for the goal.</b> Your request is the goal. The chosen tool call is: ${act}.`});
      steps.push({on: ["actuators"], edges: ["e-act", "action"], world: after, state: to, trans: edge, say: `<b>Act: ${act}.</b> ${end}`});
    });
    return {
      h: 426,
      nodes: {
        sensors: port(40, "Sensors: tool results, your messages"),
        state: know(44, "State: the context", "believe", "conversation, files, notes"),
        evolves: know(112, "How software behaves", "believe", "learned in training"),
        effects: know(180, "What my tools do", "believe", "tool descriptions"),
        now: chain(100, "What the project is like now", "sense", "from everything in the context"),
        predict: chain(194, "What happens if I do action A", "weigh", "proposed by the language model"),
        goals: know(292, "Goal: your request", "weigh", "“fix the failing test”"),
        decide: chain(288, "What action I should do now", "decide", "the next tool call"),
        actuators: port(372, "Actuators: edit files, run commands"),
      },
      edges: spec.goal().edges,
      start: red,
      statesTitle: "States of the task: it goes round until the goal test passes",
      states: {
        h: 184,
        nodes: {c0: state(0, "test fails", "cause unknown", {start: true}), c1: state(1, "cause found", "code unchanged"), c2: state(2, "code edited", "not tested"), c3: state(3, "tests pass", "GOAL", {final: true})},
        edges: [loop("x0", 0, ["reads more files"]), next("k1", 0, ["read"]), next("k2", 1, ["edit"]), next("k3", 2, ["run tests"]), under("x1", 2, 1, ["tests still fail: think again"])],
      },
      steps,
      info: {
        sensors: "<b>Sensors.</b> It does not see your screen. Its percepts are text: your messages, the content of files that it opens, and the output of commands.",
        state: "<b>State: the context.</b> The conversation so far, the files it has read, and project notes such as CLAUDE.md (Claude Code) or AGENTS.md (Codex).",
        evolves: "<b>How software behaves.</b> This knowledge is inside the language model. It was learned in training and can be wrong or out of date.",
        effects: "<b>What my tools do.</b> Each tool comes with a description, for example “run a command and return its output”.",
        now: "<b>What the project is like now</b> is its best estimate. If you change a file in your editor, the estimate is wrong until it reads the file again.",
        predict: "<b>What happens if I do action A.</b> The language model writes a plan or a next step. It is a prediction in words, not an exact search like BFS.",
        goals: "<b>Goal: your request.</b> Change the sentence and the same program does something different. That is the sign of a goal-based agent.",
        decide: "<b>The decision</b> is the next tool call. Depending on your settings, it asks for your approval first.",
        actuators: "<b>Actuators</b> are tools that change the environment: edit a file, run a command, make a commit.",
      },
      facts: [["Main type", "goal-based, with an internal state"], ["Decision part", "a language model, trained before you use it"], ["Fails when", "the goal is unclear or no test can check it"]],
    };
  };

  /* ---------- real systems of each type: [name, senses, decides, acts] ---------- */
  const REAL = {
    reflex: [
      ["Smoke alarm", "smoke in the air", "above the limit?", "sounds the alarm"],
      ["Sensor tap", "a hand under the tap", "hand there or not", "opens or closes the water"],
      ["Mail rule", "sender and subject", "“if from the bank → Finance”", "moves the mail"],
    ],
    model: [
      ["Lift controller", "buttons and floor sensors", "remembers open calls and its direction", "moves and opens the doors"],
      ["Emergency braking in a car", "camera and radar", "keeps track of a cyclist behind a bus", "warns or brakes"],
      ["Robot vacuum with a map", "bumper, laser, wheel turns", "remembers a map of cleaned areas", "drives to a part not cleaned yet"],
    ],
    goal: [
      ["Navigation app", "GPS position and map", "searches a route to the destination", "shows the next turn"],
      ["Warehouse robot", "its position, blocked aisles", "plans a path to the ordered shelf", "brings the shelf"],
      ["Exam timetable planner", "courses, rooms, students", "searches a plan without clashes", "publishes the timetable"],
    ],
    utility: [
      ["Ride app", "drivers, distances, traffic", "weighs waiting time, price and distance", "offers the ride to one driver"],
      ["Self-driving car", "cameras, radar, speed", "weighs safety, time and comfort", "changes lane or stays"],
      ["Cloud autoscaler", "load and response time", "weighs server cost against slow pages", "adds or removes servers"],
    ],
    learning: [
      ["Spam filter", "new mail", "learns from “this is spam” clicks", "sorts the mail"],
      ["Video recommendations", "what you watch and skip", "learns what keeps your interest", "chooses the next videos"],
      ["Robot arm in a factory", "camera and grip force", "learns from grips that failed", "picks up a new part"],
    ],
  };
  const TYPES = [
    ["Simple reflex", "Only small parts", "Fixed rules around it, for example “always run the formatter after an edit” or “never allow this command”."],
    ["Model-based", "Yes", "It remembers the conversation, the files it has read, and the project notes."],
    ["Goal-based", "Yes, the main type", "Your request is the goal. It plans, acts, checks the result and continues until the goal is reached."],
    ["Utility-based", "Partly", "It compares options, such as a small fix against a rewrite. But there is no utility function that you can open and read."],
    ["Learning", "Before you use it", "The language model learned in training. While it works for you the model does not change. A saved note is memory, not a better model."],
  ];
  const realWorld = id =>
    REAL[id]
      ? `<h3 class="ad-real-title">In the real world</h3><div class="ad-real">${REAL[id].map(([name, sense, decide, act]) => `<section><h4>${name}</h4><dl><dt>Senses</dt><dd>${sense}</dd><dt>Decides</dt><dd>${decide}</dd><dt>Acts</dt><dd>${act}</dd></dl></section>`).join("")}</div>`
      : `<h3 class="ad-real-title">Which of the five types is it?</h3><table class="ad-which"><thead><tr><th>Type</th><th>Does it fit?</th><th>Why</th></tr></thead><tbody>${TYPES.map(([type, fit, why]) => `<tr${fit.includes("main") ? ' class="ad-main"' : ""}><th scope="row">${type}</th><td>${fit}</td><td>${why}</td></tr>`).join("")}</tbody></table>`;

  /* ---------- drawing ---------- */
  let serial = 0;
  const text = (parent, x, y, value, cls, anchor = "middle") => {
    const node = U.svg("text", {x, y, class: cls, "text-anchor": anchor}, parent);
    node.textContent = value;
    return node;
  };
  const drawEdge = (svg, e, ids) => {
    const g = U.svg("g", {class: "ad-edge", "data-edge": e.id}, svg);
    const path = U.svg("path", {d: e.d, "marker-end": `url(#${ids.idle})`}, g);
    if (e.both) path.setAttribute("marker-start", `url(#${ids.idle})`);
    (e.label || []).forEach((line, i) => text(g, e.lx, e.ly + i * 14, line, "ad-edge-label", e.anchor || "middle"));
  };
  const markers = (svg, name) => {
    const defs = U.svg("defs", {}, svg);
    const ids = {};
    [["idle", "#7d90a5"], ["on", "#0b858c"], ["dream", "#b96c00"]].forEach(([key, fill]) => {
      ids[key] = `${name}-${key}`;
      const m = U.svg("marker", {id: ids[key], viewBox: "0 0 10 10", refX: 8, refY: 5, markerWidth: 9, markerHeight: 9, markerUnits: "userSpaceOnUse", orient: "auto-start-reverse"}, defs);
      U.svg("path", {d: "M0 0 L10 5 L0 10 z", fill}, m);
    });
    return ids;
  };
  const light = (g, mode, ids) => {
    g.classList.toggle("on", mode === "on");
    g.classList.toggle("dream", mode === "dream");
    const path = g.querySelector("path");
    const url = `url(#${ids[mode || "idle"]})`;
    path.setAttribute("marker-end", url);
    if (path.hasAttribute("marker-start")) path.setAttribute("marker-start", url);
  };

  const SPOTS = [[16, 20], [42, 12], [64, 24], [30, 34], [8, 4], [54, 38], [60, 2], [8, 40]];
  const drawWorld = (g, sp, world) => {
    U.clear(g);
    const top = 34;
    const gap = 12;
    const bottom = (sp.nodes.actuators.y + 4);
    const first = sp.nodes.sensors.y + 30;
    const from = Math.max(top, first);
    const height = Math.min(112, (bottom - from - gap) / 2);
    const offset = from + (bottom - from - gap - 2 * height) / 2;
    if (world.files) {
      world.files.forEach((name, i) => {
        U.svg("rect", {x: ENV.x + 10, y: offset + i * 42, width: ENV.w - 20, height: 32, rx: 6, class: `ad-room${name.includes("edited") ? " here" : ""}`}, g);
        text(g, ENV.x + 19, offset + i * 42 + 21, name, "ad-room-name", "start");
      });
      U.svg("rect", {x: ENV.x + 10, y: offset + 104, width: ENV.w - 20, height: 70, rx: 6, class: "ad-terminal"}, g);
      text(g, ENV.x + 19, offset + 128, "$ pytest", "ad-term", "start");
      text(g, ENV.x + 19, offset + 152, world.test, `ad-term${world.ok === null ? "" : world.ok ? " good" : " bad"}`, "start");
      return;
    }
    sp.rooms.forEach((name, i) => {
      const y = offset + i * (height + gap);
      const here = world.at === i;
      U.svg("rect", {x: ENV.x + 10, y, width: ENV.w - 20, height, rx: 9, class: `ad-room${here ? " here" : ""}`}, g);
      text(g, ENV.x + 19, y + 17, name, "ad-room-name", "start");
      SPOTS.slice(0, world.dirt[i]).forEach(([dx, dy]) => U.svg("circle", {cx: ENV.x + 22 + dx, cy: y + height - 50 + dy, r: 3.6, class: "ad-dirt"}, g));
      if (here) {
        const cx = ENV.x + ENV.w - 38;
        const cy = y + height - 25;
        U.svg("circle", {cx, cy, r: 16, class: "ad-robot"}, g);
        U.svg("circle", {cx, cy, r: 9.5, class: "ad-robot-lid"}, g);
        U.svg("circle", {cx: cx - 3.5, cy: cy - 1, r: 1.8, class: "ad-robot-eye"}, g);
        U.svg("circle", {cx: cx + 3.5, cy: cy - 1, r: 1.8, class: "ad-robot-eye"}, g);
      }
      if (world.baby && i === 1) text(g, ENV.x + 19, y + 34, "baby asleep, zzz", "ad-baby", "start");
      if (!world.dirt[i]) text(g, ENV.x + 19, y + height - 14, "clean", "ad-clean", "start");
    });
  };

  const drawStructure = (svg, sp, ids, names) => {
    svg.setAttribute("viewBox", `0 0 860 ${sp.h}`);
    const top = sp.agentTop || 8;
    U.svg("rect", {x: AGENT.x, y: top, width: AGENT.right - AGENT.x, height: sp.h - top - 6, rx: 18, class: "ad-agent"}, svg);
    text(svg, K.x, top + 22, "Agent", "ad-zone", "start");
    U.svg("rect", {x: ENV.x, y: 8, width: ENV.w, height: sp.h - 14, rx: 18, class: "ad-env"}, svg);
    text(svg, ENV.x + ENV.w / 2, 30, "Environment", "ad-zone");
    const world = U.svg("g", {}, svg);
    sp.edges.forEach(e => drawEdge(svg, e, ids));
    Object.entries(sp.nodes).forEach(([id, n]) => {
      const g = U.svg("g", {class: `ad-node ad-${n.kind}`, "data-node": id, tabindex: 0, role: "button", "aria-label": `${n.t}. Explain this part.`}, svg);
      const rx = n.kind === "io" ? 17 : 11;
      U.svg("rect", {x: n.x, y: n.y, width: n.w, height: n.h, rx}, g);
      const single = n.kind === "io" || n.idle === "";
      const cx = n.x + n.w / 2;
      const cy = n.y + n.h / 2;
      text(g, cx, single ? cy + 5 : cy - 4, n.t, "ad-title");
      if (!single) text(g, cx, cy + 15, n.idle, "ad-value").setAttribute("data-value", id);
      if (n.isNew) {
        U.svg("rect", {x: n.x + n.w - 42, y: n.y - 11, width: 34, height: 16, rx: 8, class: "ad-new"}, g);
        text(g, n.x + n.w - 25, n.y + 1, "new", "ad-new-text");
      }
    });
    return world;
  };

  const drawStates = (svg, sp, ids) => {
    U.clear(svg);
    const marks = markers(svg, ids);
    svg.setAttribute("viewBox", `0 0 860 ${sp.states.h}`);
    sp.states.edges.forEach(e => drawEdge(svg, e, marks));
    Object.entries(sp.states.nodes).forEach(([id, n]) => {
      const g = U.svg("g", {class: `ad-state${n.final ? " final" : ""}${n.chance ? " chance" : ""}`, "data-state": id}, svg);
      if (n.chance) {
        U.svg("circle", {cx: n.x + n.w / 2, cy: n.y + n.h / 2, r: n.w / 2}, g);
        text(g, n.x + n.w / 2, n.y + n.h / 2 + 6, n.t, "ad-title");
        return;
      }
      U.svg("rect", {x: n.x, y: n.y, width: n.w, height: n.h, rx: n.h / 2}, g);
      if (n.final) U.svg("rect", {x: n.x + 4, y: n.y + 4, width: n.w - 8, height: n.h - 8, rx: n.h / 2 - 4, class: "ad-inner"}, g);
      text(g, n.x + n.w / 2, n.y + n.h / 2 - 3, n.t, "ad-title");
      text(g, n.x + n.w / 2, n.y + n.h / 2 + 14, n.sub, "ad-sub");
      if (n.value) text(g, n.x + n.w + 12, n.y + n.h / 2 + 7, n.value, `ad-score${n.value.startsWith("−") ? " bad" : ""}`, "start");
    });
    return marks;
  };

  const mount = (root, id) => {
    const name = `ad${(serial += 1)}`;
    let options = {};
    let sp = spec[id](options);
    let index = -1;
    const ticker = U.ticker();
    root.classList.add("ad");
    root.innerHTML = `
      <svg class="ad-svg" data-ad="structure" role="group" aria-label="Structure of the agent: its parts and the arrows between them"></svg>
      <div class="ad-bar">
        <button type="button" class="button-primary" data-ad="play">▶ Play</button>
        <button type="button" data-ad="back" aria-label="One step back">←</button>
        <button type="button" data-ad="step">Step →</button>
        <button type="button" data-ad="reset">Reset</button>
        <span class="ad-count" data-ad="count"></span>
        ${id === "utility" ? `<label class="ad-slider">Turbo wakes the baby <input type="range" min="0" max="40" step="5" value="20" data-ad="p"><output data-ad="p-out">20%</output></label>` : ""}
      </div>
      <p class="ad-say" data-ad="say" aria-live="polite"></p>
      <p class="ad-states-title" data-ad="states-title"></p>
      <svg class="ad-svg" data-ad="states" role="img" aria-label="State diagram of the same agent"></svg>
      <dl class="ad-facts">${sp.facts.map(([k, v]) => `<div><dt>${k}</dt><dd>${v}</dd></div>`).join("")}</dl>
      ${realWorld(id)}`;
    const $ = key => U.q(root, `[data-ad="${key}"]`);
    const structure = $("structure");
    const marks = markers(structure, `${name}s`);
    const world = drawStructure(structure, sp, marks);
    let stateMarks = drawStates($("states"), sp, `${name}t`);
    $("states-title").textContent = sp.statesTitle;

    const render = () => {
      const step = sp.steps[index];
      const vals = {};
      let now = sp.start;
      sp.steps.slice(0, index + 1).forEach(s => {
        Object.assign(vals, s.vals);
        if (s.world) now = s.world;
      });
      drawWorld(world, sp, now);
      structure.classList.toggle("running", Boolean(step));
      U.qa(structure, "[data-node]").forEach(g => g.classList.toggle("on", Boolean(step) && step.on.includes(g.dataset.node)));
      U.qa(structure, "[data-value]").forEach(t => {
        const value = vals[t.dataset.value];
        t.textContent = value || sp.nodes[t.dataset.value].idle;
        t.classList.toggle("live", Boolean(value));
      });
      U.qa(structure, "[data-edge]").forEach(g => light(g, step && step.edges.includes(g.dataset.edge) ? "on" : "", marks));
      const trans = step ? [].concat(step.trans || []) : [];
      U.qa($("states"), "[data-edge]").forEach(g => light(g, trans.includes(g.dataset.edge) ? "on" : step && step.imagine && step.imagine.includes(g.dataset.edge) ? "dream" : "", stateMarks));
      U.qa($("states"), "[data-state]").forEach(g => g.classList.toggle("on", g.dataset.state === (step ? step.state : Object.keys(sp.states.nodes).find(k => sp.states.nodes[k].start))));
      $("count").textContent = step ? `Step ${index + 1} of ${sp.steps.length}` : `${sp.steps.length} steps`;
      $("say").innerHTML = step ? step.say : "Press Play, or Step to go at your own speed. Click any part of the agent to see what it does.";
      $("back").disabled = index < 0;
      $("step").disabled = index >= sp.steps.length - 1;
    };
    const stop = () => {
      ticker.stop();
      $("play").textContent = "▶ Play";
    };
    const go = i => {
      index = U.clamp(i, -1, sp.steps.length - 1);
      render();
      if (index >= sp.steps.length - 1) stop();
    };
    $("play").addEventListener("click", () => {
      if (ticker.running) return stop();
      if (index >= sp.steps.length - 1) index = -1;
      $("play").textContent = "❚❚ Pause";
      go(index + 1);
      ticker.start(() => go(index + 1), 3200);
    });
    $("step").addEventListener("click", () => (stop(), go(index + 1)));
    $("back").addEventListener("click", () => (stop(), go(index - 1)));
    $("reset").addEventListener("click", () => (stop(), go(-1)));
    const explain = e => {
      const g = e.target.closest("[data-node]");
      if (!g) return;
      stop();
      $("say").innerHTML = (sp.info || INFO)[g.dataset.node];
      U.qa(structure, "[data-node]").forEach(n => n.classList.toggle("on", n === g));
    };
    structure.addEventListener("click", explain);
    structure.addEventListener("keydown", e => {
      if (e.key !== "Enter" && e.key !== " ") return;
      e.preventDefault();
      explain(e);
    });
    if ($("p")) {
      $("p").addEventListener("input", () => {
        stop();
        options = {p: Number($("p").value)};
        $("p-out").textContent = `${options.p}%`;
        sp = spec[id](options);
        stateMarks = drawStates($("states"), sp, `${name}t`);
        render();
      });
    }
    render();
    return () => ticker.stop();
  };

  Object.keys(spec).forEach(id => {
    Ch2[`diagram-${id}`] = root => mount(root, id);
  });
})();
