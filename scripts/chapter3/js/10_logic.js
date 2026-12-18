/* Chapter 3: all reasoning of the simulations, without page access, so that it can be tested on its own. */
(function () {
  "use strict";
  const U = window.Ch2Sims.util;
  const L = (window.Ch3Logic = {});

  /* ---------- a small binary heap: the priority queue of every best-first search ---------- */
  L.heap = less => {
    const a = [];
    return {
      get size() {
        return a.length;
      },
      push(v) {
        let i = a.push(v) - 1;
        while (i > 0) {
          const up = (i - 1) >> 1;
          if (!less(a[i], a[up])) break;
          [a[i], a[up]] = [a[up], a[i]];
          i = up;
        }
      },
      pop() {
        const top = a[0];
        const last = a.pop();
        if (a.length) {
          a[0] = last;
          for (let i = 0; ; ) {
            let best = i;
            for (const k of [2 * i + 1, 2 * i + 2]) if (k < a.length && less(a[k], a[best])) best = k;
            if (best === i) break;
            [a[i], a[best]] = [a[best], a[i]];
            i = best;
          }
        }
        return top;
      },
    };
  };

  /* ---------- the relief truck ---------- */
  L.RELIEF = {
    cost: {r: 1, b: 1, S: 1, G: 1, f: 3, t: 5, h: 8},
    name: {r: "road", b: "bridge", S: "depot", G: "health post", f: "rice field", t: "forest", h: "steep hill", "~": "river", x: "bridge washed away"},
    map: [
      "hhtfffff~ffhhhh",
      "htfrrrrrbrrrrrh",
      "tffrfftt~tfhhrh",
      "fffrfttt~rrrrrh",
      "Srrrfttt~rhhhfh",
      "fffrffft~rrrrrG",
      "tffrrfff~hhhhff",
      "tthfrrrrbrrffff",
      "hhttffff~ftrrrt",
    ],
    flood: [8, 1],
  };
  L.reliefGrid = blocked => L.RELIEF.map.map((row, y) => [...row].map((c, x) => (blocked && x === L.RELIEF.flood[0] && y === L.RELIEF.flood[1] ? "x" : c)));
  L.reliefCost = (grid, x, y) => L.RELIEF.cost[grid[y][x]] ?? Infinity;
  L.reliefSolve = grid => {
    const find = c => {
      for (let y = 0; y < grid.length; y += 1) for (let x = 0; x < grid[0].length; x += 1) if (grid[y][x] === c) return {x, y};
      return null;
    };
    const start = find("S"), goal = find("G");
    const d = U.dijkstra({w: grid[0].length, h: grid.length, start, cost: (x, y) => L.reliefCost(grid, x, y)});
    return {start, goal, at: d.at, best: d.at(goal.x, goal.y), path: d.pathTo(goal.x, goal.y)};
  };

  /* ---------- the two jugs as a production system ---------- */
  L.JUG = {big: 5, small: 3, goal: 4};
  L.JUGRULES = [
    {text: "Fill the big jug", when: "a < 5", then: "a ← 5", ok: ([a]) => a < 5, go: ([, b]) => [5, b]},
    {text: "Fill the small jug", when: "b < 3", then: "b ← 3", ok: ([, b]) => b < 3, go: ([a]) => [a, 3]},
    {text: "Empty the big jug", when: "a > 0", then: "a ← 0", ok: ([a]) => a > 0, go: ([, b]) => [0, b]},
    {text: "Empty the small jug", when: "b > 0", then: "b ← 0", ok: ([, b]) => b > 0, go: ([a]) => [a, 0]},
    {text: "Pour big into small", when: "a > 0 and b < 3", then: "move min(a, 3 − b)", ok: ([a, b]) => a > 0 && b < 3, go: ([a, b]) => [a - Math.min(a, 3 - b), b + Math.min(a, 3 - b)]},
    {text: "Pour small into big", when: "b > 0 and a < 5", then: "move min(b, 5 − a)", ok: ([a, b]) => b > 0 && a < 5, go: ([a, b]) => [a + Math.min(b, 5 - a), b - Math.min(b, 5 - a)]},
  ];
  L.jugPlan = from => {
    const key = s => s.join();
    const before = new Map([[key(from), null]]);
    const queue = [from];
    for (const s of queue) {
      if (s[0] === L.JUG.goal) {
        const plan = [];
        for (let k = key(s); before.get(k); k = key(before.get(k).from)) plan.unshift(before.get(k).rule);
        return plan;
      }
      L.JUGRULES.forEach((r, rule) => {
        if (!r.ok(s)) return;
        const to = r.go(s);
        if (before.has(key(to))) return;
        before.set(key(to), {from: s, rule});
        queue.push(to);
      });
    }
    return null;
  };

  /* ---------- BFS, DFS and iterative deepening on a small tree, as a list of snapshots ---------- */
  L.TREE = {names: "ABCDEFGHIJKLMNO", kids: i => [2 * i + 1, 2 * i + 2].filter(k => k < 15), depth: i => Math.floor(Math.log2(i + 1))};
  L.treeTrace = (kind, goal) => {
    const T = L.TREE;
    const n = i => T.names[i];
    const out = [];
    const count = Array(15).fill(0);
    let order = [];
    let peak = 1;
    let total = 0;
    const snap = (now, frontier, text, more = {}) => {
      peak = Math.max(peak, frontier.length);
      out.push({now, frontier: [...frontier], order: [...order], count: [...count], peak, total, text, ...more});
    };
    const round = limit => {
      const frontier = [0];
      order = [];
      snap(null, frontier, limit === undefined ? "Only the root A is known. It waits in the frontier." : `<b>Round with limit ${limit}.</b> The search forgets everything and starts again at A.`, {limit});
      while (frontier.length) {
        const here = kind === "bfs" ? frontier.shift() : frontier.pop();
        order.push(here);
        count[here] += 1;
        total += 1;
        if (here === goal) {
          snap(here, frontier, `${n(here)} is the goal. ${total} nodes were visited${kind === "ids" ? ", the repeated ones included" : ""}. The largest frontier had ${peak} nodes.`, {limit, found: true});
          return true;
        }
        const kids = limit !== undefined && T.depth(here) >= limit ? [] : T.kids(here);
        if (kind === "bfs") frontier.push(...kids);
        else frontier.push(...[...kids].reverse());
        const cut = limit !== undefined && T.depth(here) >= limit && T.kids(here).length;
        snap(here, frontier, kids.length ? `Visit ${n(here)}. It is not the goal. ${kids.map(n).join(" and ")} ${kind === "bfs" ? "go to the <b>end</b> of the queue" : "go <b>on top</b> of the stack, the left one last, so it leaves first"}.` : cut ? `Visit ${n(here)}. The limit is ${limit}, so its children are not opened.` : `Visit ${n(here)}. It is a leaf, so the search goes on with the next node of the frontier.`, {limit});
      }
      return false;
    };
    if (kind !== "ids") round();
    else for (let limit = 0; limit <= 3 && !round(limit); limit += 1);
    return out;
  };

  /* ---------- how fast the trees grow ---------- */
  L.growth = (b, d, m) => {
    let bfs = 0, dfs = 0, ids = 0;
    for (let i = 0; i <= d; i += 1) bfs += b ** i;
    for (let i = 0; i <= m; i += 1) dfs += b ** i;
    for (let i = 0; i <= d; i += 1) ids += (d + 1 - i) * b ** i;
    return {bfs: {nodes: bfs, memory: bfs}, dfs: {nodes: dfs, memory: b * m + 1}, ids: {nodes: ids, memory: b * d + 1}};
  };

  /* ---------- the 8-puzzle. 0 is the gap, the goal is 1 2 3 / 4 5 6 / 7 8 _ ---------- */
  L.PGOAL = [1, 2, 3, 4, 5, 6, 7, 8, 0];
  L.misplaced = s => s.reduce((n, t, i) => n + (t && t !== L.PGOAL[i] ? 1 : 0), 0);
  L.taxi = s => s.reduce((n, t, i) => (t ? n + Math.abs(((t - 1) % 3) - (i % 3)) + Math.abs(Math.floor((t - 1) / 3) - Math.floor(i / 3)) : n), 0);
  L.puzzleMoves = s => {
    const g = s.indexOf(0);
    return [[0, -1], [1, 0], [0, 1], [-1, 0]].map(([dx, dy]) => [(g % 3) + dx, Math.floor(g / 3) + dy]).filter(([x, y]) => x >= 0 && x < 3 && y >= 0 && y < 3).map(([x, y]) => {
      const t = [...s];
      t[g] = t[y * 3 + x];
      t[y * 3 + x] = 0;
      return t;
    });
  };
  L.solvePuzzle = (start, h) => {
    const key = s => s.join("");
    const g = new Map([[key(start), 0]]);
    const before = new Map([[key(start), null]]);
    const done = new Set();
    let order = 0;
    const open = L.heap((a, b) => a.f < b.f || (a.f === b.f && (a.h < b.h || (a.h === b.h && a.n < b.n))));
    open.push({s: start, f: h(start), h: h(start), n: 0});
    const goal = key(L.PGOAL);
    while (open.size) {
      const {s} = open.pop();
      const k = key(s);
      if (done.has(k)) continue;
      done.add(k);
      if (k === goal) {
        const way = [];
        for (let at = k; at; at = before.get(at)) way.unshift([...at].map(Number));
        return {way, visited: done.size};
      }
      for (const t of L.puzzleMoves(s)) {
        const tk = key(t);
        const cost = g.get(k) + 1;
        if (g.has(tk) && g.get(tk) <= cost) continue;
        g.set(tk, cost);
        before.set(tk, k);
        const ht = h(t);
        open.push({s: t, f: cost + ht, h: ht, n: (order += 1)});
      }
    }
    return null;
  };

  /* ---------- the highways. Positions are real, the lengths are rounded and the map has only a few roads. ---------- */
  L.CITIES = {
    Kathmandu: [27.717, 85.324], Naubise: [27.73, 85.12], Mugling: [27.855, 84.558], Gorkha: [28.0, 84.63], Dumre: [27.97, 84.41], Besisahar: [28.23, 84.375],
    Pokhara: [28.21, 83.985], Baglung: [28.27, 83.59], Narayangadh: [27.7, 84.42], Hetauda: [27.428, 85.032], Butwal: [27.7, 83.45], Tansen: [27.867, 83.547],
  };
  L.HIGHWAYS = [
    ["Kathmandu", "Naubise", 26], ["Naubise", "Mugling", 84], ["Naubise", "Hetauda", 107], ["Mugling", "Gorkha", 32], ["Mugling", "Dumre", 25], ["Mugling", "Narayangadh", 36], ["Dumre", "Besisahar", 42],
    ["Dumre", "Pokhara", 65], ["Pokhara", "Baglung", 72], ["Pokhara", "Tansen", 120], ["Tansen", "Butwal", 39], ["Hetauda", "Narayangadh", 78], ["Narayangadh", "Butwal", 114],
  ];
  L.km = (a, b) => {
    const [p, q] = [L.CITIES[a], L.CITIES[b]];
    return Math.hypot((p[0] - q[0]) * 111.2, (p[1] - q[1]) * 98.5);
  };
  /* Best-first search on the highways as snapshots. rule: (g, h) => number. */
  L.roadTrace = (start, goal, rule, closed = null) => {
    const roads = L.HIGHWAYS.filter(([a, b]) => !closed || !(closed.includes(a) && closed.includes(b)));
    const near = p => roads.filter(r => r.includes(p)).map(([a, b, km]) => [a === p ? b : a, km]);
    const h = p => Math.round(L.km(p, goal));
    const g = {[start]: 0}, before = {[start]: null}, done = [], out = [];
    let open = [start];
    const p = c => rule(g[c], h(c));
    const snap = (now, text, more = {}) => out.push({now, g: {...g}, before: {...before}, done: [...done], open: [...open].sort((a, b) => p(a) - p(b)), text, ...more});
    snap(null, `Only ${start} is known. Its straight line to ${goal} is ${h(start)} km.`);
    while (open.length) {
      open.sort((a, b) => p(a) - p(b));
      const here = open.shift();
      done.push(here);
      if (here === goal) {
        const way = [];
        for (let at = goal; at; at = before[at]) way.unshift(at);
        snap(here, `${goal} leaves the frontier, so the search ends. The way has <b>${g[goal]} km</b>, and ${done.length} places were visited.`, {way, km: g[goal]});
        return out;
      }
      const news = [];
      for (const [there, km] of near(here)) {
        const cost = g[here] + km;
        if (there in g && cost >= g[there]) continue;
        const better = there in g;
        g[there] = cost;
        before[there] = here;
        const back = done.indexOf(there);
        if (back >= 0) done.splice(back, 1);
        if (!open.includes(there)) open.push(there);
        news.push(`${there} (${better ? "a <b>cheaper</b> way: " : ""}g = ${cost}, h = ${h(there)})`);
      }
      snap(here, `Visit <b>${here}</b>, the smallest number. ${news.length ? `New: ${news.join(", ")}.` : "It brings nothing new."}`);
    }
    snap(null, `The frontier is empty. There is no way to ${goal}.`, {way: [], km: null});
    return out;
  };

  /* ---------- eight queens: q[column] = row, 0 at the top ---------- */
  L.attacks = q => {
    let n = 0;
    for (let a = 0; a < q.length; a += 1) for (let b = a + 1; b < q.length; b += 1) if (q[a] === q[b] || Math.abs(q[a] - q[b]) === b - a) n += 1;
    return n;
  };
  L.queenTable = q => q.map((_, c) => Array.from({length: 8}, (_, r) => {
    const t = [...q];
    t[c] = r;
    return L.attacks(t);
  }));
  /* The best move of one queen in its column, or null. Equal values are broken by chance. */
  L.queenStep = (q, random, sideways = false) => {
    const now = L.attacks(q), table = L.queenTable(q), best = [];
    let low = Infinity;
    table.forEach((col, c) => col.forEach((v, r) => {
      if (r === q[c] || v > low) return;
      if (v < low) best.length = 0;
      low = v;
      best.push([c, r]);
    }));
    if (low > now || (low === now && !sideways)) return null;
    return {move: best[Math.floor(random() * best.length)], value: low, side: low === now};
  };
  L.randomQueens = random => Array.from({length: 8}, () => Math.floor(random() * 8));
  L.queenClimb = (q, random, sideways = 0) => {
    let steps = 0, left = sideways;
    q = [...q];
    while (L.attacks(q)) {
      const s = L.queenStep(q, random, left > 0);
      if (!s) break;
      left = s.side ? left - 1 : sideways;
      q[s.move[0]] = s.move[1];
      steps += 1;
    }
    return {q, steps, solved: L.attacks(q) === 0};
  };

  /* ---------- a genetic algorithm for the same board. Fitness: pairs that do not attack each other, at most 28. ---------- */
  L.fitness = q => 28 - L.attacks(q);
  L.generation = (people, random, mutation, keep = 0) => {
    const fit = people.map(L.fitness);
    const sum = fit.reduce((a, b) => a + b, 0);
    const pick = () => {
      let r = random() * sum;
      for (let i = 0; i < people.length; i += 1) {
        r -= fit[i];
        if (r <= 0) return i;
      }
      return people.length - 1;
    };
    const pairs = [];
    while (pairs.length * 2 < people.length) {
      const a = pick();
      let b = pick();
      for (let i = 0; b === a && i < 8; i += 1) b = pick();
      const cut = 1 + Math.floor(random() * 7);
      const kids = [[...people[a].slice(0, cut), ...people[b].slice(cut)], [...people[b].slice(0, cut), ...people[a].slice(cut)]];
      const clean = kids.map(k => [...k]);
      const changed = kids.map(k => {
        if (random() >= mutation) return null;
        const at = Math.floor(random() * 8);
        k[at] = Math.floor(random() * 8);
        return at;
      });
      pairs.push({a, b, cut, clean, kids, changed});
    }
    const elite = [...people].sort((a, b) => L.fitness(b) - L.fitness(a)).slice(0, keep);
    return {fit, sum, pairs, next: [...elite, ...pairs.flatMap(p => p.kids)].slice(0, people.length)};
  };

  /* ---------- tic-tac-toe. Cells are "", "X" or "O". Values are seen from X. ---------- */
  const ROWS = [[0, 1, 2], [3, 4, 5], [6, 7, 8], [0, 3, 6], [1, 4, 7], [2, 5, 8], [0, 4, 8], [2, 4, 6]];
  L.line = b => ROWS.find(([i, j, k]) => b[i] && b[i] === b[j] && b[i] === b[k]) || null;
  L.tictac = (b, turn, pruning, count = {n: 0}, alpha = -2, beta = 2) => {
    count.n += 1;
    const won = L.line(b);
    if (won) return b[won[0]] === "X" ? 1 : -1;
    if (b.every(Boolean)) return 0;
    let value = turn === "X" ? -2 : 2;
    for (let i = 0; i < 9; i += 1) {
      if (b[i]) continue;
      b[i] = turn;
      const got = L.tictac(b, turn === "X" ? "O" : "X", pruning, count, alpha, beta);
      b[i] = "";
      if (turn === "X") {
        value = Math.max(value, got);
        alpha = Math.max(alpha, value);
      } else {
        value = Math.min(value, got);
        beta = Math.min(beta, value);
      }
      if (pruning && alpha >= beta) break;
    }
    return value;
  };

  /* ---------- Bagh-Chal: four tigers, twenty goats, 25 points. 1 is a tiger, 2 a goat. ---------- */
  const B = (L.bagh = {});
  B.near = Array.from({length: 25}, (_, p) => {
    const r = Math.floor(p / 5), c = p % 5;
    const ways = [[0, 1], [1, 0], [0, -1], [-1, 0], ...((r + c) % 2 ? [] : [[1, 1], [1, -1], [-1, 1], [-1, -1]])];
    const at = (y, x) => (y >= 0 && y < 5 && x >= 0 && x < 5 ? y * 5 + x : -1);
    return ways.map(([dy, dx]) => [at(r + dy, c + dx), at(r + 2 * dy, c + 2 * dx)]).filter(([one]) => one >= 0);
  });
  B.start = () => {
    const b = Array(25).fill(0);
    [0, 4, 20, 24].forEach(p => (b[p] = 1));
    return {b, left: 20, eaten: 0, turn: 2};
  };
  B.moves = s => {
    const out = [];
    if (s.turn === 2 && s.left > 0) {
      for (let p = 0; p < 25; p += 1) if (!s.b[p]) out.push({from: -1, to: p, over: -1});
      return out;
    }
    const calm = [];
    for (let p = 0; p < 25; p += 1) {
      if (s.b[p] !== s.turn) continue;
      for (const [one, two] of B.near[p]) {
        if (!s.b[one]) calm.push({from: p, to: one, over: -1});
        else if (s.turn === 1 && s.b[one] === 2 && two >= 0 && !s.b[two]) out.push({from: p, to: two, over: one});
      }
    }
    return out.concat(calm);          // captures first: good order means more cuts
  };
  B.play = (s, m) => {
    const b = [...s.b];
    if (m.from >= 0) b[m.from] = 0;
    b[m.to] = s.turn;
    if (m.over >= 0) b[m.over] = 0;
    return {b, left: s.left - (m.from < 0 ? 1 : 0), eaten: s.eaten + (m.over >= 0 ? 1 : 0), turn: 3 - s.turn};
  };
  B.trapped = s => {
    let n = 0;
    for (let p = 0; p < 25; p += 1) if (s.b[p] === 1 && !B.near[p].some(([one, two]) => !s.b[one] || (s.b[one] === 2 && two >= 0 && !s.b[two]))) n += 1;
    return n;
  };
  B.danger = s => {
    const hit = new Set();
    for (let p = 0; p < 25; p += 1) if (s.b[p] === 1) for (const [one, two] of B.near[p]) if (s.b[one] === 2 && two >= 0 && !s.b[two]) hit.add(one);
    return hit.size;
  };
  /* The estimate at the depth limit, seen from the tigers. */
  B.estimate = s => 100 * s.eaten + 12 * B.danger(s) - 40 * B.trapped(s);
  B.over = s => (s.eaten >= 5 ? "tigers" : s.turn === 1 && B.trapped(s) === 4 ? "goats" : "");
  B.search = (s, depth, pruning, count, alpha = -Infinity, beta = Infinity) => {
    count.n += 1;
    const end = B.over(s);
    if (end) return end === "tigers" ? 10000 + depth : -10000 - depth;
    if (!depth) return B.estimate(s);
    const moves = B.moves(s);
    if (!moves.length) return B.estimate(s);
    const max = s.turn === 1;
    let value = max ? -Infinity : Infinity;
    for (const m of moves) {
      const got = B.search(B.play(s, m), depth - 1, pruning, count, alpha, beta);
      if (max) {
        value = Math.max(value, got);
        alpha = Math.max(alpha, value);
      } else {
        value = Math.min(value, got);
        beta = Math.min(beta, value);
      }
      if (pruning && alpha >= beta) break;
    }
    return value;
  };
  /* The best move. Moves with the same value are broken by chance, so every game is different. */
  B.think = (s, depth, random, pruning = true) => {
    const count = {n: 0};
    const max = s.turn === 1;
    let best = [], value = max ? -Infinity : Infinity;
    for (const m of B.moves(s)) {
      const got = B.search(B.play(s, m), depth - 1, pruning, count, max ? value - 1 : -Infinity, max ? Infinity : value + 1);
      if (max ? got > value : got < value) {
        value = got;
        best = [m];
      } else if (got === value) best.push(m);
    }
    return {move: best[Math.floor(random() * best.length)], value, nodes: count.n};
  };
})();
