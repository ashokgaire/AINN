/* Chapter 4 reasoning core: pure functions without any page access, so they can be tested in Node.
   Propositional parser, truth tables, clause form, resolution, the courtyard maps, Bayes networks. */
(function () {
  "use strict";
  const root = typeof window === "undefined" ? globalThis : window;
  const L = (root.Ch4Logic = {});

  /* ---------- Propositional logic: text -> tree ---------- */
  const TOKENS = [
    ["iff", /^(↔|<->|<=>)/],
    ["imp", /^(→|->|=>)/],
    ["not", /^(¬|~|!|not\b)/i],
    ["and", /^(∧|&&?|\^|and\b)/i],
    ["or", /^(∨|\|\|?|or\b)/i],
    ["(", /^\(/],
    [")", /^\)/],
    ["var", /^[A-Za-z][A-Za-z0-9_]*/],
  ];
  L.SYMBOL = {iff: "↔", imp: "→", or: "∨", and: "∧", not: "¬"};
  const RANK = {iff: 1, imp: 2, or: 3, and: 4, not: 5, var: 6};

  L.tokenize = text => {
    const out = [];
    let at = 0;
    while (at < text.length) {
      const rest = text.slice(at);
      const space = /^\s+/.exec(rest);
      if (space) {
        at += space[0].length;
        continue;
      }
      const hit = TOKENS.map(([type, re]) => [type, re.exec(rest)]).find(([, m]) => m);
      if (!hit) throw {at, message: `“${rest[0]}” is not a symbol of this language.`};
      out.push({type: hit[0], text: hit[1][0], at});
      at += hit[1][0].length;
    }
    return out;
  };

  L.parse = text => {
    const tokens = L.tokenize(text);
    if (!tokens.length) throw {at: 0, message: "Write a sentence first."};
    let i = 0;
    const peek = () => (tokens[i] ? tokens[i].type : null);
    const end = text.length;
    const atom = () => {
      const t = tokens[i];
      if (!t) throw {at: end, message: "The sentence stops too early. A symbol such as P is missing at the end."};
      if (t.type === "not") {
        i += 1;
        return {op: "not", a: atom()};
      }
      if (t.type === "(") {
        i += 1;
        const inner = level(1);
        if (peek() !== ")") throw {at: tokens[i] ? tokens[i].at : end, message: "A closing bracket ) is missing."};
        i += 1;
        return inner;
      }
      if (t.type === "var") {
        i += 1;
        return {op: "var", name: t.text};
      }
      if (t.type === ")") throw {at: t.at, message: "This closing bracket has no partner, or it is empty inside."};
      throw {at: t.at, message: `“${t.text}” needs a sentence on its left side.`};
    };
    const OPS = {1: "iff", 2: "imp", 3: "or", 4: "and"};
    const level = n => {
      if (n > 4) return atom();
      const a = level(n + 1);
      if (n === 2) {
        if (peek() !== "imp") return a;
        i += 1;
        return {op: "imp", a, b: level(2)};
      }
      let left = a;
      while (peek() === OPS[n]) {
        i += 1;
        left = {op: OPS[n], a: left, b: level(n + 1)};
      }
      return left;
    };
    const tree = level(1);
    if (i < tokens.length) {
      const t = tokens[i];
      throw {at: t.at, message: t.type === ")" ? "This closing bracket has no partner." : `A connective is missing before “${t.text}”.`};
    }
    return tree;
  };

  L.show = (t, parent = 0, right = false) => {
    if (t.op === "var") return t.name;
    if (t.op === "not") return "¬" + L.show(t.a, RANK.not);
    const rank = RANK[t.op];
    const s = `${L.show(t.a, rank, t.op === "imp")} ${L.SYMBOL[t.op]} ${L.show(t.b, rank, t.op !== "imp" && t.op !== "and" && t.op !== "or")}`;
    const mixed = t.op === "and" && parent === RANK.or; // not needed, but easier to read
    return mixed || rank < parent || (rank === parent && right) ? `(${s})` : s;
  };

  L.vars = (t, set = new Set()) => {
    if (t.op === "var") set.add(t.name);
    else {
      L.vars(t.a, set);
      if (t.b) L.vars(t.b, set);
    }
    return [...set].sort();
  };

  L.value = (t, world) => {
    switch (t.op) {
      case "var": return !!world[t.name];
      case "not": return !L.value(t.a, world);
      case "and": return L.value(t.a, world) && L.value(t.b, world);
      case "or": return L.value(t.a, world) || L.value(t.b, world);
      case "imp": return !L.value(t.a, world) || L.value(t.b, world);
      default: return L.value(t.a, world) === L.value(t.b, world);
    }
  };

  /* All worlds over the given names, the all-true world first, as in a hand-written table. */
  L.worlds = names =>
    Array.from({length: 2 ** names.length}, (_, row) =>
      Object.fromEntries(names.map((name, i) => [name, !((row >> (names.length - 1 - i)) & 1)])));

  L.entails = (kb, query, names) => {
    const models = L.worlds(names).filter(w => kb.every(s => L.value(s, w)));
    const against = models.filter(w => !L.value(query, w));
    return {models, against, follows: against.length === 0};
  };

  /* ---------- Clause form, one step after the other ---------- */
  const map = (t, f) => (t.op === "var" ? t : f({...t, a: map(t.a, f), ...(t.b ? {b: map(t.b, f)} : {})}));
  const imp = (a, b) => ({op: "imp", a, b});
  const not = a => ({op: "not", a});
  const noIff = t => map(t, x => (x.op === "iff" ? {op: "and", a: imp(x.a, x.b), b: imp(x.b, x.a)} : x));
  const noImp = t => map(t, x => (x.op === "imp" ? {op: "or", a: not(x.a), b: x.b} : x));
  const nnf = t => {
    if (t.op === "var") return t;
    if (t.op !== "not") return {...t, a: nnf(t.a), b: nnf(t.b)};
    const x = t.a;
    if (x.op === "var") return t;
    if (x.op === "not") return nnf(x.a);
    return {op: x.op === "and" ? "or" : "and", a: nnf(not(x.a)), b: nnf(not(x.b))};
  };
  const distribute = t => {
    if (t.op === "var" || t.op === "not") return t;
    const a = distribute(t.a);
    const b = distribute(t.b);
    if (t.op === "and") return {op: "and", a, b};
    if (a.op === "and") return {op: "and", a: distribute({op: "or", a: a.a, b}), b: distribute({op: "or", a: a.b, b})};
    if (b.op === "and") return {op: "and", a: distribute({op: "or", a, b: b.a}), b: distribute({op: "or", a, b: b.b})};
    return {op: "or", a, b};
  };
  const negate = l => (l[0] === "¬" ? l.slice(1) : "¬" + l);
  L.negate = negate;
  L.tidy = literals => {
    const set = [...new Set(literals)].sort((p, q) => p.replace("¬", "").localeCompare(q.replace("¬", "")) || p.length - q.length);
    return set;
  };
  L.isTautology = clause => clause.some(l => clause.includes(negate(l)));
  const literalsOf = t => (t.op === "or" ? [...literalsOf(t.a), ...literalsOf(t.b)] : [L.show(t)]);
  const clausesOf = t => (t.op === "and" ? [...clausesOf(t.a), ...clausesOf(t.b)] : [L.tidy(literalsOf(t))]);
  L.clauseSteps = t => {
    const steps = [{name: "Start", rule: "The sentence as you wrote it.", tree: t}];
    const add = (name, rule, tree) => {
      const changed = L.show(tree) !== L.show(steps[steps.length - 1].tree);
      steps.push({name, rule, tree, changed});
    };
    const last = () => steps[steps.length - 1].tree;
    add("Remove ↔", "A ↔ B becomes (A → B) ∧ (B → A)", noIff(last()));
    add("Remove →", "A → B becomes ¬A ∨ B", noImp(last()));
    add("Move ¬ inwards", "¬(A ∧ B) becomes ¬A ∨ ¬B,  ¬(A ∨ B) becomes ¬A ∧ ¬B,  ¬¬A becomes A", nnf(last()));
    add("Distribute ∨ over ∧", "A ∨ (B ∧ C) becomes (A ∨ B) ∧ (A ∨ C)", distribute(last()));
    const seen = new Set();
    const clauses = clausesOf(last()).filter(c => !L.isTautology(c) && !seen.has(c.join()) && seen.add(c.join()));
    return {steps, clauses};
  };

  /* ---------- Resolution ---------- */
  L.resolve = (p, q) => {
    const pivots = p.filter(l => q.includes(negate(l)));
    if (!pivots.length) return {pivots};
    const pivot = pivots[0];
    const clause = L.tidy([...p.filter(l => l !== pivot), ...q.filter(l => l !== negate(pivot))]);
    return {pivots, pivot, clause, tautology: L.isTautology(clause)};
  };
  /* Short clauses first. Returns the steps of a refutation, or null after everything has been tried. */
  L.refute = start => {
    const list = start.map((clause, i) => ({clause, id: i}));
    const known = new Set(list.map(c => c.clause.join()));
    let closed = list.find(c => !c.clause.length);
    const tried = new Set();
    while (!closed) {
      let best = null;
      for (let i = 0; i < list.length; i += 1)
        for (let j = i + 1; j < list.length; j += 1) {
          if (tried.has(`${i},${j}`)) continue;
          const r = L.resolve(list[i].clause, list[j].clause);
          if (!r.pivot || r.tautology || known.has(r.clause.join())) {
            tried.add(`${i},${j}`);
            continue;
          }
          const size = r.clause.length * 100 + list[i].clause.length + list[j].clause.length;
          if (!best || size < best.size) best = {size, i, j, r};
        }
      if (!best || list.length > 400) return null;
      const made = {clause: best.r.clause, id: list.length, from: [best.i, best.j], pivot: best.r.pivot};
      list.push(made);
      known.add(made.clause.join());
      if (!made.clause.length) closed = made;
    }
    const used = new Set();
    const visit = c => {
      if (used.has(c.id)) return;
      used.add(c.id);
      (c.from || []).forEach(id => visit(list[id]));
    };
    visit(closed);
    return list.filter(c => c.from && used.has(c.id));
  };

  /* ---------- The courtyard: which maps fit what the robot has heard? ---------- */
  const N = (L.YARD = 5);
  L.name = k => "ABCDE"[k % N] + (Math.floor(k / N) + 1);
  L.neighbours = k => {
    const x = k % N;
    const y = Math.floor(k / N);
    return [[x, y + 1], [x + 1, y], [x, y - 1], [x - 1, y]].filter(([a, b]) => a >= 0 && b >= 0 && a < N && b < N).map(([a, b]) => b * N + a);
  };
  const BESIDE = Array.from({length: N * N}, (_, k) => L.neighbours(k));
  L.START = 0;
  L.GOAL = N * N - 1;
  L.gurgles = (drains, k) => BESIDE[k].some(n => drains.includes(n));

  /* visited: Map(square -> did it gurgle). prior: chance of an open drain on any unknown square. */
  L.yard = (visited, prior = 0.2) => {
    const known = k => visited.has(k) || k === L.START || k === L.GOAL;
    const frontier = [...new Set([...visited.keys()].flatMap(k => BESIDE[k]))].filter(k => !known(k));
    const index = new Map(frontier.map((k, i) => [k, i]));
    const tests = [...visited].map(([k, loud]) => [BESIDE[k].reduce((m, n) => (index.has(n) ? m | (1 << index.get(n)) : m), 0), loud]);
    const hits = new Array(frontier.length).fill(0);
    const weightHits = new Array(frontier.length).fill(0);
    let fitting = 0;
    let weight = 0;
    for (let mask = 0; mask < 1 << frontier.length; mask += 1) {
      if (!tests.every(([m, loud]) => ((mask & m) !== 0) === loud)) continue;
      let w = 1;
      for (let i = 0; i < frontier.length; i += 1) w *= mask & (1 << i) ? prior : 1 - prior;
      fitting += 1;
      weight += w;
      for (let i = 0; i < frontier.length; i += 1)
        if (mask & (1 << i)) {
          hits[i] += 1;
          weightHits[i] += w;
        }
    }
    const far = Array.from({length: N * N}, (_, k) => k).filter(k => !known(k) && !index.has(k));
    const cells = {};
    frontier.forEach((k, i) => {
      cells[k] = {frontier: true, chance: weightHits[i] / weight, status: hits[i] === 0 ? "safe" : hits[i] === fitting ? "drain" : "unknown"};
    });
    far.forEach(k => (cells[k] = {frontier: false, chance: prior, status: "unknown"}));
    const goalReached = visited.has(L.GOAL);
    if (!goalReached) cells[L.GOAL] = {frontier: BESIDE[L.GOAL].some(n => visited.has(n)), chance: 0, status: "safe", given: true};
    return {cells, frontier, maps: fitting * 2 ** far.length, fitting};
  };
  L.why = (k, visited, view) => {
    const cell = view.cells[k];
    const n = L.name;
    if (visited.has(k)) return `${n(k)}: the robot stood here. It ${visited.get(k) ? "heard water, so at least one neighbour is an open drain" : "heard nothing, so no neighbour is an open drain"}.`;
    if (cell.given) return `${n(k)}: the library. The rules say that it has no open drain.`;
    if (!cell.frontier) return `${n(k)}: unknown. The robot has not been next to this square, so it has no evidence.`;
    const beside = BESIDE[k].filter(v => visited.has(v));
    if (cell.status === "safe") {
      const quiet = beside.find(v => !visited.get(v));
      return quiet !== undefined
        ? `${n(k)} is safe: ${n(quiet)} is quiet, so none of its neighbours is an open drain.`
        : `${n(k)} is safe in every map that fits the evidence.`;
    }
    if (cell.status === "drain") {
      const witness = beside.find(v => visited.get(v) && BESIDE[v].every(o => o === k || visited.has(o) || (view.cells[o] && view.cells[o].status === "safe") || o === L.START));
      return witness !== undefined
        ? `${n(k)} is an open drain: ${n(witness)} gurgles, and all its other neighbours are safe. Only ${n(k)} is left.`
        : `${n(k)} is an open drain in every map that fits the evidence.`;
    }
    return `${n(k)}: unknown. Some maps that fit the evidence have an open drain here, and others do not.`;
  };
  /* The next square of a careful robot: the nearest proved-safe one, the library first. */
  L.nextSafe = (visited, at, view) => {
    const open = Object.keys(view.cells).map(Number).filter(k => view.cells[k].status === "safe" && view.cells[k].frontier);
    if (open.includes(L.GOAL)) return L.GOAL;
    const d = k => Math.abs((k % N) - (at % N)) + Math.abs(Math.floor(k / N) - Math.floor(at / N));
    return open.length ? open.sort((a, b) => d(a) - d(b) || b - a)[0] : null;
  };

  /* ---------- Bayes ---------- */
  L.bayes = (prior, hit, alarm, positive = true) => {
    const a = (positive ? hit : 1 - hit) * prior;
    const b = (positive ? alarm : 1 - alarm) * (1 - prior);
    return {joint: a, other: b, evidence: a + b, posterior: a + b === 0 ? NaN : a / (a + b)};
  };
  L.NET = {
    rain: {name: "Rain", parents: [], table: {"": 0.2}},
    sprinkler: {name: "Sprinkler", parents: [], table: {"": 0.3}},
    sensor: {name: "Sensor", parents: ["rain"], table: {T: 0.9, F: 0.1}},
    wet: {name: "Wet ground", parents: ["rain", "sprinkler"], table: {TT: 0.99, TF: 0.9, FT: 0.8, FF: 0.05}},
  };
  L.netQuery = (net, evidence) => {
    const ids = Object.keys(net);
    const sums = Object.fromEntries(ids.map(id => [id, 0]));
    let total = 0;
    for (const world of L.worlds(ids)) {
      if (ids.some(id => evidence[id] !== undefined && evidence[id] !== world[id])) continue;
      let p = 1;
      for (const id of ids) {
        const yes = net[id].table[net[id].parents.map(q => (world[q] ? "T" : "F")).join("")];
        p *= world[id] ? yes : 1 - yes;
      }
      total += p;
      ids.forEach(id => world[id] && (sums[id] += p));
    }
    return {evidence: total, p: Object.fromEntries(ids.map(id => [id, total ? sums[id] / total : NaN]))};
  };
})();
