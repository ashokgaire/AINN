/* The exploded mind (2.4.2): five agent programs as plates stacked over the same world.
   Each architecture is the set of plates it owns. A missing plate stays visible as an empty outline,
   because what an agent lacks explains how it fails. A thread runs up through the plates and back down
   to the world as an action. All plates show live data from the agent's own program. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const W = 1000;
  const H = 528;
  const GW = 9;
  const GH = 6;
  const WALLS = new Set(["2,1", "3,1", "4,1", "4,2", "4,3", "2,4", "3,4", "4,4"]);
  const PUDDLE = new Set(["3,0"]);
  const COIN = "6,5";
  const START = {x: 0, y: 2};
  const GOAL = {x: 8, y: 2};
  const LIMIT = 30;
  const SCORE = {goal: 50, coin: 10, step: -1, puddle: -15};
  const free = (x, y) => U.inside(GW, GH, x, y) && !WALLS.has(U.key(x, y));
  const isGoal = (x, y) => x === GOAL.x && y === GOAL.y;

  /* One move in the world. Every agent lives under exactly these rules. */
  const move = (s, dir) => {
    const n = {...s, steps: s.steps + 1, score: s.score + SCORE.step, event: ""};
    const x = s.x + U.DIRS[dir].dx;
    const y = s.y + U.DIRS[dir].dy;
    if (!free(x, y)) return {...n, event: "bump"};
    n.x = x;
    n.y = y;
    const k = U.key(x, y);
    if (PUDDLE.has(k)) {
      n.score += SCORE.puddle;
      n.event = "puddle";
    }
    if (k === COIN && !s.coin) {
      n.coin = true;
      n.score += SCORE.coin;
      n.event = "coin";
    }
    if (isGoal(x, y)) {
      n.done = true;
      n.score += SCORE.goal;
      n.event = "goal";
    }
    return n;
  };
  const begin = () => ({...START, steps: 0, score: 0, coin: false, done: false, event: ""});
  const look = s => Object.fromEntries(U.MOVES.map(m => [m, free(s.x + U.DIRS[m].dx, s.y + U.DIRS[m].dy)]));
  const compass = s => {
    const dx = GOAL.x - s.x;
    const dy = GOAL.y - s.y;
    const first = Math.abs(dx) >= Math.abs(dy) ? (dx > 0 ? "E" : "W") : dy > 0 ? "S" : "N";
    const second = first === "E" || first === "W" ? (dy > 0 ? "S" : dy < 0 ? "N" : null) : dx > 0 ? "E" : dx < 0 ? "W" : null;
    return {first, second};
  };
  const NAMES = {N: "north", E: "east", S: "south", W: "west"};

  /* Value of every cell for the utility agent: best achievable score from here (value iteration). */
  const valueMap = coin => {
    const v = new Map();
    const reward = (x, y) => SCORE.step + (PUDDLE.has(U.key(x, y)) ? SCORE.puddle : 0) + (!coin && U.key(x, y) === COIN ? SCORE.coin : 0) + (isGoal(x, y) ? SCORE.goal : 0);
    const after = !coin ? valueMap(true) : null;
    for (let round = 0; round < 80; round += 1) {
      for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) {
        if (!free(x, y)) continue;
        if (isGoal(x, y)) {
          v.set(U.key(x, y), 0);
          continue;
        }
        let best = -Infinity;
        for (const m of U.MOVES) {
          const nx = x + U.DIRS[m].dx;
          const ny = y + U.DIRS[m].dy;
          if (!free(nx, ny)) continue;
          const k = U.key(nx, ny);
          best = Math.max(best, reward(nx, ny) + ((!coin && k === COIN ? after.get(k) : v.get(k)) ?? -60));
        }
        v.set(U.key(x, y), best);
      }
    }
    return v;
  };
  const VALUES = {false: valueMap(false), true: valueMap(true)};
  /* What stepping onto a tile is worth, including what happens on arrival. The terrain shows this,
     so the puddle is a pit and the best neighbour is always the highest one. */
  const arrival = (x, y, coin) => {
    const k = U.key(x, y);
    const picks = !coin && k === COIN;
    return SCORE.step + (PUDDLE.has(k) ? SCORE.puddle : 0) + (picks ? SCORE.coin : 0) + (isGoal(x, y) ? SCORE.goal : VALUES[coin || picks].get(k));
  };
  const SPAN = [false, true].map(coin => {
    const all = [];
    for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) if (free(x, y) && !PUDDLE.has(U.key(x, y))) all.push(arrival(x, y, coin));
    return [Math.min(...all), Math.max(...all)];
  });

  /* ---------- the five agent programs ---------- */
  const PROGRAMS = {
    reflex(s) {
      const open = look(s);
      const {first, second} = compass(s);
      if (open[first]) return {dir: first, why: `The goal is ${NAMES[first]} and that tile is free, so go ${NAMES[first]}.`};
      if (second && open[second]) return {dir: second, why: `Wall to the ${NAMES[first]}. The goal is also ${NAMES[second]}, so go ${NAMES[second]}.`};
      let dir = first;
      do dir = U.clockwise(dir); while (!open[dir]);
      return {dir, why: `Wall to the ${NAMES[first]}, so turn clockwise and go ${NAMES[dir]}.`};
    },
    model(s, mind) {
      const open = look(s);
      const rated = U.MOVES.filter(m => open[m]).map(m => {
        const x = s.x + U.DIRS[m].dx;
        const y = s.y + U.DIRS[m].dy;
        const visits = mind.visits.get(U.key(x, y)) || 0;
        return {m, visits, cost: visits * 3 + Math.abs(GOAL.x - x) + Math.abs(GOAL.y - y)};
      }).sort((a, b) => a.cost - b.cost);
      return {dir: rated[0].m, why: rated[0].visits ? `Every way out is familiar, and ${NAMES[rated[0].m]} is the least worn.` : `The tile to the ${NAMES[rated[0].m]} is new, so go there.`};
    },
    goal(s) {
      const path = U.bfs({w: GW, h: GH, start: s, isGoal, blocked: (x, y) => !free(x, y)});
      return {dir: U.moveBetween(path[0], path[1]), path, why: `The plan says ${NAMES[U.moveBetween(path[0], path[1])]}. ${X.plural(path.length - 1, "step")} to the flag${path.slice(1).some(c => PUDDLE.has(U.key(c.x, c.y))) ? ", through the puddle" : ""}.`};
    },
    utility(s) {
      const path = [{x: s.x, y: s.y}];
      let at = {...s};
      while (!at.done && path.length < 40) {
        const best = U.MOVES.filter(m => free(at.x + U.DIRS[m].dx, at.y + U.DIRS[m].dy)).map(m => {
          const next = move(at, m);
          return {m, next, q: next.score - at.score + (next.done ? 0 : VALUES[next.coin].get(U.key(next.x, next.y)))};
        }).sort((a, b) => b.q - a.q)[0];
        at = best.next;
        path.push({x: at.x, y: at.y});
      }
      const value = VALUES[s.coin].get(U.key(s.x, s.y));
      return {dir: U.moveBetween(path[0], path[1]), path, note: `Uphill is ${NAMES[U.moveBetween(path[0], path[1])]}, with ${Math.round(value)} points to earn.`, why: `Uphill is ${NAMES[U.moveBetween(path[0], path[1])]}. From here it can still earn ${Math.round(value)} points.`};
    },
  };

  /* Q-learning: the learner gets no map and no rules, only reward. */
  const trained = new Map();
  const train = episodes => {
    if (trained.has(episodes)) return trained.get(episodes);
    const rng = U.rng(4);
    const q = new Map();
    const row = s => {
      const k = `${s.x},${s.y},${s.coin ? 1 : 0}`;
      if (!q.has(k)) q.set(k, [0, 0, 0, 0]);
      return q.get(k);
    };
    for (let e = 0; e < episodes; e += 1) {
      let s = begin();
      const eps = Math.max(0.05, 0.6 * (1 - e / 400));
      while (!s.done && s.steps < 80) {
        const r = row(s);
        const top = Math.max(...r);
        const ties = [0, 1, 2, 3].filter(i => r[i] === top);
        const i = rng() < eps ? Math.floor(rng() * 4) : ties[Math.floor(rng() * ties.length)];
        const n = move(s, U.MOVES[i]);
        r[i] += 0.4 * (n.score - s.score + (n.done ? 0 : 0.97 * Math.max(...row(n))) - r[i]);
        s = n;
      }
    }
    trained.set(episodes, {q, row, rng: U.rng(77)});
    return trained.get(episodes);
  };

  const TYPES = [
    {id: "reflex", name: "Simple reflex", plates: ["percept"], good: "Fast and easy to check.", fails: "It loops when the current percept is not enough.", example: "a smoke alarm"},
    {id: "model", name: "Model-based", plates: ["percept", "memory"], good: "It handles what it cannot see right now.", fails: "It never looks ahead, so it wanders.", example: "a vacuum that remembers cleaned rooms"},
    {id: "goal", name: "Goal-based", plates: ["percept", "memory", "plan"], good: "Change the goal and the behaviour follows.", fails: "Every plan that arrives looks equally good, puddle or not.", example: "route finding"},
    {id: "utility", name: "Utility-based", plates: ["percept", "memory", "plan", "value"], good: "It trades speed against risk and reward.", fails: "A badly chosen utility gives confidently bad behaviour.", example: "a delivery robot weighing safety and time"},
    {id: "learning", name: "Learning", plates: ["percept", "value"], good: "Nobody has to write the rules or the map.", fails: "It is poor until it has made many mistakes.", example: "a spam filter that retrains"},
  ];
  const PLATES = {
    percept: {level: 1, color: X.SENSE},
    memory: {level: 2, color: X.BELIEVE},
    plan: {level: 3, color: X.WEIGH},
    value: {level: 4, color: "#1d8a5b"},
  };
  const ORDER = ["percept", "memory", "plan", "value"];
  const MISSING = {memory: ["No memory", "Every moment is the first moment."], plan: ["No plan", "It never looks ahead."], value: ["No values", "It cannot say which outcome is better."]};

  const simulate = (id, episodes) => {
    let s = begin();
    const mind = {visits: new Map([[U.key(s.x, s.y), 1]]), walls: new Set()};
    const frames = [];
    const learner = id === "learning" ? train(episodes) : null;
    const rng = U.rng(77);
    while (!s.done && s.steps < LIMIT) {
      U.MOVES.forEach(m => {
        const k = U.key(s.x + U.DIRS[m].dx, s.y + U.DIRS[m].dy);
        if (WALLS.has(k)) mind.walls.add(k);
      });
      let choice;
      if (learner) {
        const r = learner.row(s);
        const top = Math.max(...r);
        const ties = [0, 1, 2, 3].filter(i => r[i] === top);
        const dir = U.MOVES[ties[Math.floor(rng() * ties.length)]];
        const blank = r.every(v => v === 0);
        choice = {dir, note: blank ? "Nothing learned about this tile yet." : `${NAMES[dir].charAt(0).toUpperCase() + NAMES[dir].slice(1)} is worth ${Math.round(top)} points from here.`, why: blank ? "It has no experience here, so it guesses." : `Experience says ${NAMES[dir]} is worth ${Math.round(top)} points from here.`};
      } else choice = PROGRAMS[id](s, mind);
      const next = move(s, choice.dir);
      const plates = TYPES.find(t => t.id === id).plates;
      frames.push({s, next, choice, plates, visits: new Map(mind.visits), walls: new Set(mind.walls), open: look(s)});
      mind.visits.set(U.key(next.x, next.y), (mind.visits.get(U.key(next.x, next.y)) || 0) + 1);
      s = next;
    }
    const seen = new Set(frames.map(f => U.key(f.s.x, f.s.y)));
    return {frames, end: s, stuck: !s.done && !learner && seen.size < 12, puddle: frames.some(f => f.next.event === "puddle")};
  };

  /* ---------- isometric drawing ---------- */
  const AX = 33;
  const AY = 11.5;
  const OX = 226;
  const OY = 332;
  const rise = level => (level ? 100 + (level - 1) * 64 : 0);
  const iso = (x, y, level = 0, up = 0) => [OX + (x - y) * AX, OY + (x + y) * AY - rise(level) - up];
  const quad = (ctx, x, y, level, inset = 0, up = 0) => {
    ctx.beginPath();
    [[x + inset, y + inset], [x + 1 - inset, y + inset], [x + 1 - inset, y + 1 - inset], [x + inset, y + 1 - inset]].forEach(([a, b], i) => {
      const [px, py] = iso(a, b, level, up);
      if (i) ctx.lineTo(px, py);
      else ctx.moveTo(px, py);
    });
    ctx.closePath();
  };
  const block = (ctx, x, y, level, h, top, left, right, inset = 0.02) => {
    const p = (a, b, u) => iso(a, b, level, u);
    const x1 = x + 1 - inset;
    const y1 = y + 1 - inset;
    const face = (points, fill) => {
      ctx.beginPath();
      points.forEach(([px, py], i) => (i ? ctx.lineTo(px, py) : ctx.moveTo(px, py)));
      ctx.closePath();
      ctx.fillStyle = fill;
      ctx.fill();
    };
    face([p(x + inset, y1, 0), p(x1, y1, 0), p(x1, y1, h), p(x + inset, y1, h)], left);
    face([p(x1, y + inset, 0), p(x1, y1, 0), p(x1, y1, h), p(x1, y + inset, h)], right);
    quad(ctx, x, y, level, inset, h);
    ctx.fillStyle = top;
    ctx.fill();
  };
  const slab = (ctx, level, color, {ghost = false, fill = 1} = {}) => {
    ctx.save();
    ctx.beginPath();
    [[0, 0], [GW, 0], [GW, GH], [0, GH]].forEach(([a, b], i) => {
      const [x, y] = iso(a, b, level);
      if (i) ctx.lineTo(x, y);
      else ctx.moveTo(x, y);
    });
    ctx.closePath();
    if (ghost) {
      ctx.setLineDash([5, 7]);
      ctx.strokeStyle = "#b3c0d3";
      ctx.lineWidth = 1.5;
    } else {
      ctx.fillStyle = `rgba(255,255,255,${0.1 + fill * 0.84})`;
      ctx.shadowColor = `rgba(28,43,75,${fill * 0.2})`;
      ctx.shadowBlur = 16;
      ctx.shadowOffsetY = 8;
      ctx.fill();
      ctx.shadowColor = "transparent";
      ctx.strokeStyle = color;
      ctx.lineWidth = 2.2;
    }
    ctx.stroke();
    if (!ghost) {
      ctx.strokeStyle = `rgba(190,202,220,${0.15 + fill * 0.4})`;
      ctx.lineWidth = 0.9;
      ctx.beginPath();
      for (let x = 1; x < GW; x += 1) {
        ctx.moveTo(...iso(x, 0, level));
        ctx.lineTo(...iso(x, GH, level));
      }
      for (let y = 1; y < GH; y += 1) {
        ctx.moveTo(...iso(0, y, level));
        ctx.lineTo(...iso(GW, y, level));
      }
      ctx.stroke();
    }
    ctx.restore();
  };
  const mid = (x, y, level, up = 0) => iso(x + 0.5, y + 0.5, level, up);
  const arrow = (ctx, x, y, dir, level, color, width, reach = 0.34) => {
    const a = iso(x + 0.5 - U.DIRS[dir].dx * reach, y + 0.5 - U.DIRS[dir].dy * reach, level);
    const b = iso(x + 0.5 + U.DIRS[dir].dx * reach, y + 0.5 + U.DIRS[dir].dy * reach, level);
    X.line(ctx, [a, b], {color, width});
    X.head(ctx, a, b, 4 + width * 1.6, color);
  };
  const robot = (ctx, x, y) => {
    const [px, py] = mid(x, y, 0);
    ctx.fillStyle = "#1c2b4b33";
    ctx.beginPath();
    ctx.ellipse(px + 3, py + 3, 16, 7, 0, 0, 7);
    ctx.fill();
    ctx.fillStyle = "#27365a";
    ctx.beginPath();
    ctx.ellipse(px, py, 14, 6.5, 0, 0, 7);
    ctx.fill();
    ctx.fillStyle = X.ACT;
    ctx.beginPath();
    ctx.ellipse(px, py - 3, 12.5, 6, 0, 0, Math.PI);
    ctx.lineTo(px - 12.5, py - 15);
    ctx.ellipse(px, py - 15, 12.5, 6, 0, Math.PI, 0, true);
    ctx.lineTo(px + 12.5, py - 3);
    ctx.fill();
    ctx.fillStyle = "#e56a79";
    ctx.beginPath();
    ctx.ellipse(px, py - 15, 12.5, 6, 0, 0, 7);
    ctx.fill();
    X.dot(ctx, px, py - 19, 6, "#f7f9fc", "#27365a", 2);
    X.dot(ctx, px + 2, py - 18, 2, "#27365a");
  };

  Ch2["arch-diagrams"] = function (root) {
    root.classList.add("xr");
    root.innerHTML = `
      <div class="xr-tabs xr-tabs-two" role="group" aria-label="Choose an agent type">${TYPES.map(t => `<button type="button" data-type="${t.id}"><span>${t.name}</span><small data-result="${t.id}">not run yet</small></button>`).join("")}</div>
      <div class="xr-stage xr-whole" style="--ar:${W / H}"><canvas data-x="canvas" role="img"></canvas></div>
      <p class="xr-line" data-x="line" role="status"></p>
      ${X.controls({extra: `<label class="xr-practice" data-x="practice" hidden>Practice runs <select data-x="episodes"><option value="0">none</option><option value="40">40</option><option value="150" selected>150</option><option value="600">600</option></select></label><button type="button" class="xr-btn xr-all" data-x="all">Show all five results</button>`})}
      <p class="xr-end" data-x="end" hidden></p>`;
    const $ = name => U.q(root, `[data-x="${name}"]`);
    let type = TYPES[0];
    let episodes = 150;
    let run = null;
    const results = new Map();
    let shift = 1; // progress of the plates sliding into place
    let raf = null;

    /* Phases are the plates this agent owns, then the action. */
    const player = X.player({
      cycles: () => run.frames.length,
      phases: () => type.plates.length + 1,
      duration: (_, phase) => (phase < type.plates.length ? 900 : 650),
      onChange: () => render(),
    });
    const frame = () => run.frames[Math.min(player.cycle, run.frames.length - 1)];
    const acting = () => player.of(type.plates.length);
    const describe = {
      percept: f => {
        const walls = U.MOVES.filter(m => !f.open[m]).map(m => NAMES[m]);
        return ["Percept: what is next to me", `${walls.length ? `Blocked: ${walls.join(", ")}.` : "Nothing blocked."} The goal signal points ${NAMES[compass(f.s).first]}.`];
      },
      memory: f => (type.id === "model" ? ["Memory: where I have been", `${X.plural(f.visits.size, "tile")} visited, ${X.plural(f.walls.size, "wall")} remembered.`] : ["Model: a map of the world", "Walls, puddle and coin are known in advance."]),
      plan: f => ["Plan: what happens if", type.id === "goal" ? `Shortest route: ${X.plural(f.choice.path.length - 1, "step")}${f.choice.path.slice(1).some(c => PUDDLE.has(U.key(c.x, c.y))) ? ", through the puddle" : ""}.` : `Best route: ${X.plural(f.choice.path.length - 1, "step")}, ${f.s.coin ? "coin already collected" : f.choice.path.some(c => U.key(c.x, c.y) === COIN) ? "with the coin on the way" : "skipping the coin"}.`],
      value: f => (type.id === "learning" ? ["Experience: what paid off before", f.choice.note] : ["Utility: how good is each tile", f.choice.note]),
    };

    const stage = X.stage($("canvas"), W, H, ctx => {
      const f = frame();
      ctx.fillStyle = "#f1f5fa";
      ctx.fillRect(0, 0, W, H);
      const act = X.ease(acting());
      const owned = new Set(type.plates);
      const at = {x: X.lerp(f.s.x, f.next.x, act), y: X.lerp(f.s.y, f.next.y, act)};

      /* World, painted. */
      ctx.save();
      ctx.beginPath();
      [[0, 0], [GW, 0], [GW, GH], [0, GH]].forEach(([a, b], i) => (i ? ctx.lineTo(...iso(a, b, 0, -9)) : ctx.moveTo(...iso(a, b, 0, -9))));
      ctx.closePath();
      ctx.fillStyle = "#8f7a5c";
      ctx.shadowColor = "#1c2b4b40";
      ctx.shadowBlur = 18;
      ctx.shadowOffsetY = 9;
      ctx.fill();
      ctx.restore();
      for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) {
        quad(ctx, x, y, 0);
        ctx.fillStyle = (x + y) % 2 ? "#dccfb2" : "#e7dcc3";
        ctx.fill();
        if (PUDDLE.has(U.key(x, y))) {
          const [px, py] = mid(x, y, 0);
          ctx.fillStyle = "#3f93bd";
          ctx.beginPath();
          ctx.ellipse(px, py, 23, 8.5, 0, 0, 7);
          ctx.ellipse(px + 8, py + 2, 14, 6, 0, 0, 7);
          ctx.fill();
          ctx.fillStyle = "#b9e2f2";
          ctx.beginPath();
          ctx.ellipse(px - 6, py - 2, 8, 2.4, 0, 0, 7);
          ctx.fill();
        }
      }
      const trail = run.frames.slice(0, player.cycle + 1).map(g => mid(g.s.x, g.s.y, 0));
      X.line(ctx, [...trail, mid(at.x, at.y, 0)], {color: X.ACT, width: 3, alpha: 0.4});
      for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) {
        const k = U.key(x, y);
        if (WALLS.has(k)) block(ctx, x, y, 0, 13, "#7f8ea6", "#5c6b85", "#4a5870");
        if (k === COIN && !f.s.coin && !(f.next.coin && act > 0.8)) {
          const [px, py] = mid(x, y, 0);
          ctx.fillStyle = "#a9771b";
          ctx.beginPath();
          ctx.ellipse(px, py - 2, 11, 5.4, 0, 0, 7);
          ctx.fill();
          ctx.fillStyle = "#f2bf3d";
          ctx.beginPath();
          ctx.ellipse(px, py - 6, 11, 5.4, 0, 0, 7);
          ctx.fill();
        }
        if (isGoal(x, y)) {
          const [px, py] = mid(x, y, 0);
          X.line(ctx, [[px, py], [px, py - 34]], {color: X.INK, width: 2.6});
          ctx.fillStyle = X.GOOD;
          ctx.beginPath();
          ctx.moveTo(px, py - 35);
          ctx.lineTo(px + 22, py - 28);
          ctx.lineTo(px, py - 20);
          ctx.fill();
        }
        if (Math.round(at.x) === x && Math.round(at.y) === y) robot(ctx, at.x, at.y);
      }

      [["N", GW - 1.6, -0.5], ["E", GW + 0.5, GH / 2], ["S", GW / 2, GH + 0.85], ["W", -0.5, GH / 2]].forEach(([letter, x, y]) => X.text(ctx, letter, ...iso(x, y, 0, -5), {size: 15, weight: 800, color: X.SOFT, align: "center"}));

      /* Plates, bottom to top. A plate turns solid when the thought reaches it and clears again for the action. 
         The thread is drawn between them, so it passes through each one. */
      const thread = (from, to, strength) => {
        if (strength <= 0) return;
        const a = mid(f.s.x, f.s.y, from, from ? 0 : 22);
        const b = mid(f.s.x, f.s.y, to);
        X.line(ctx, X.part([a, b], strength), {color: X.INK, width: 3});
      };
      let below = 0;
      ORDER.forEach(name => {
        const {level, color} = PLATES[name];
        const has = owned.has(name);
        const lift = has ? X.out(X.seg(shift, 0.1 * level - 0.1, 0.5 + 0.1 * level)) : 1;
        const index = type.plates.indexOf(name);
        const on = has ? player.of(index) : 0;
        if (has) thread(below, level, X.seg(on, 0, 0.35));
        ctx.save();
        ctx.translate(0, (1 - lift) * rise(level));
        const solid = player.atStart ? 0.45 : X.seg(on, 0, 0.3) * (1 - 0.85 * X.seg(act, 0, 0.25));
        const clear = 1 - 0.6 * X.seg(act, 0, 0.25);
        slab(ctx, level, color, {ghost: !has, fill: solid});
        if (has && lift > 0.9) {
          const show = player.atStart ? 0 : X.seg(on, 0.25, 1);
          drawPlate[name](ctx, f, level, show, clear);
          if (on > 0) {
            const [px, py] = mid(f.s.x, f.s.y, level);
            X.dot(ctx, px, py, 6.5, "#fff", X.INK, 3);
          }
        }
        ctx.restore();
        const [rx, ry] = iso(GW, 0, level);
        const current = has && player.phase === index && !player.atStart;
        const label = has ? (player.atStart || on === 0 ? [describe[name](f)[0], ""] : describe[name](f)) : MISSING[name];
        X.line(ctx, [[rx + 6, ry], [rx + 46, ry]], {color: has ? color : "#b7c3d5", width: current ? 3.5 : 1.6, dash: has ? null : [4, 5]});
        X.text(ctx, label[0], rx + 56, ry - (label[1] ? 1 : 0), {size: 18, weight: has ? 800 : 600, color: has ? color : "#8795ab"});
        if (label[1]) X.text(ctx, label[1], rx + 56, ry + 22, {size: 15, weight: 550, color: has ? X.INK : "#8795ab"});
        if (has) below = level;
      });
      /* The decision falls back through the stack and becomes an action. */
      const [wx, wy] = iso(GW, 0, 0);
      X.line(ctx, [[wx + 6, wy], [wx + 46, wy]], {color: X.ACT, width: acting() > 0 ? 3.5 : 1.6});
      X.text(ctx, "World", wx + 56, wy - 1, {size: 18, weight: 800, color: X.ACT});
      X.text(ctx, acting() > 0 ? `Action: go ${NAMES[f.choice.dir]}. ${{bump: "Bumps into a wall.", puddle: "Splash: 15 points lost.", coin: "Coin: 10 points.", goal: "Goal: 50 points.", "": ""}[f.next.event]}` : `Step ${f.s.steps + 1}, score ${f.s.score}`, wx + 56, wy + 22, {size: 15, weight: 550});
      if (acting() > 0 && acting() < 1) {
        const top = mid(f.s.x, f.s.y, below);
        const base = mid(f.next.x, f.next.y, 0, 12);
        const p = X.along([top, [base[0], top[1] + 20], base], X.ease(acting()));
        X.dot(ctx, p.x, p.y, 8, X.ACT, "#fff", 2.5);
      }
    });

    const drawPlate = {
      percept(ctx, f, level, show, clear) {
        if (!show) return;
        ctx.globalAlpha = show * clear;
        U.MOVES.forEach(m => {
          const x = f.s.x + U.DIRS[m].dx;
          const y = f.s.y + U.DIRS[m].dy;
          if (!U.inside(GW, GH, x, y)) return;
          quad(ctx, x, y, level, 0.06);
          ctx.fillStyle = f.open[m] ? "#bfe6e4" : "#5c6b85";
          ctx.fill();
        });
        quad(ctx, f.s.x, f.s.y, level, 0.06);
        ctx.fillStyle = "#0b858c";
        ctx.fill();
        arrow(ctx, f.s.x, f.s.y, compass(f.s).first, level, X.SENSE, 4.5, 1.25);
      },
      memory(ctx, f, level, show, clear) {
        ctx.globalAlpha = (0.3 + 0.7 * show) * clear;
        const known = type.id === "model" ? f.walls : WALLS;
        known.forEach(k => {
          const [x, y] = U.unkey(k);
          quad(ctx, x, y, level, 0.05);
          ctx.fillStyle = "#8f85d6";
          ctx.fill();
        });
        if (type.id === "model") {
          f.visits.forEach((n, k) => {
            const [x, y] = U.unkey(k);
            for (let i = 0; i < Math.min(n, 6); i += 1) {
              const [px, py] = iso(x + 0.3 + (i % 3) * 0.2, y + 0.35 + Math.floor(i / 3) * 0.3, level);
              X.dot(ctx, px, py, 3.4, X.BELIEVE);
            }
          });
        } else {
          PUDDLE.forEach(k => {
            const [x, y] = U.unkey(k);
            quad(ctx, x, y, level, 0.14);
            ctx.strokeStyle = "#3f93bd";
            ctx.lineWidth = 2.5;
            ctx.stroke();
          });
          const [cx, cy] = U.unkey(COIN);
          if (!f.s.coin) X.dot(ctx, ...mid(cx, cy, level), 5, "#f2bf3d", "#a9771b", 1.6);
          X.dot(ctx, ...mid(GOAL.x, GOAL.y, level), 6, X.GOOD, "#fff", 1.6);
        }
      },
      plan(ctx, f, level, show, clear) {
        if (!show || !f.choice.path) return;
        ctx.globalAlpha = clear;
        const points = f.choice.path.map(c => mid(c.x, c.y, level));
        X.line(ctx, X.part(points, show), {color: X.WEIGH, width: 5});
        if (show >= 1) X.head(ctx, points[points.length - 2], points[points.length - 1], 12, X.WEIGH);
        f.choice.path.forEach(c => PUDDLE.has(U.key(c.x, c.y)) && X.dot(ctx, ...mid(c.x, c.y, level), 8, "#fff", "#3f93bd", 3));
      },
      value(ctx, f, level, show, clear) {
        ctx.globalAlpha = (0.3 + 0.7 * show) * clear;
        /* Height is worth: the agent simply walks uphill. */
        const learner = type.id === "learning" ? train(episodes) : null;
        for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) {
          if (!learner && !free(x, y)) continue;
          let v;
          let dir = null;
          if (learner) {
            const r = learner.q.get(`${x},${y},${f.s.coin ? 1 : 0}`);
            if (!r || isGoal(x, y) || r.every(n => n === 0)) continue;
            v = Math.max(...r);
            dir = U.MOVES[r.indexOf(v)];
          } else v = arrival(x, y, f.s.coin);
          const [low, high] = learner ? [8, 52] : SPAN[f.s.coin ? 1 : 0];
          const t = U.clamp((v - low) / (high - low), 0, 1);
          const h = (learner || v >= low ? 5 + t * 40 : 1) * (0.35 + 0.65 * show);
          const mix = (a, b) => Math.round(X.lerp(a, b, t));
          const tone = k => `rgb(${Math.round(mix(214, 29) * k)},${Math.round(mix(230, 138) * k)},${Math.round(mix(221, 91) * k)})`;
          block(ctx, x, y, level, h, tone(1), tone(0.84), tone(0.7), 0.07);
          if (dir && show > 0.5) {
            const a = iso(x + 0.5 - U.DIRS[dir].dx * 0.25, y + 0.5 - U.DIRS[dir].dy * 0.25, level, h);
            const b = iso(x + 0.5 + U.DIRS[dir].dx * 0.25, y + 0.5 + U.DIRS[dir].dy * 0.25, level, h);
            X.line(ctx, [a, b], {color: "#fff", width: 2.4});
            X.head(ctx, a, b, 7, "#fff");
          }
        }
      },
    };

    const verdict = r => {
      const e = r.end;
      if (e.done) return `goal, ${e.score} points`;
      return r.stuck ? "stuck in a loop" : "lost";
    };
    const explain = () => {
      const e = run.end;
      const story = {
        reflex: "It walks into the dead end and repeats the same two moves forever. Each move is correct for the current percept.",
        model: `Memory breaks the loop. It ${e.done ? `arrives after ${e.steps} steps` : "still does not arrive in time"}, with a detour, because it can only avoid old ground.`,
        goal: `The shortest plan arrives in ${e.steps} steps and goes straight through the puddle. The goal test never asked about puddles.`,
        utility: `It takes ${e.steps} steps, more than the goal-based agent, and scores higher: it stays dry and picks up the coin.`,
        learning: e.done ? `After ${episodes} practice runs it arrives in ${e.steps} steps with ${e.score} points, although nobody gave it a map or a rule.` : `With ${episodes || "no"} practice runs it has too little experience to find the goal. Give it more practice.`,
      }[type.id];
      return `${story} Strength: ${type.good} Weakness: ${type.fails} Example: ${type.example}.`;
    };
    const showResults = () => U.qa(root, "[data-result]").forEach(node => {
      const r = results.get(node.dataset.result);
      node.textContent = r ? verdict(r) : "not run yet";
      node.classList.toggle("won", Boolean(r && r.end.done));
      node.classList.toggle("lost", Boolean(r && !r.end.done));
    });
    const slide = () => {
      if (raf) cancelAnimationFrame(raf);
      if (U.reducedMotion()) {
        shift = 1;
        return stage.paint();
      }
      const start = performance.now();
      shift = 0;
      const tick = now => {
        shift = U.clamp((now - start) / 800, 0, 1);
        stage.paint();
        raf = shift < 1 ? requestAnimationFrame(tick) : null;
      };
      raf = requestAnimationFrame(tick);
    };
    const choose = id => {
      type = TYPES.find(t => t.id === id);
      run = simulate(id, episodes);
      $("practice").hidden = id !== "learning";
      U.qa(root, "[data-type]").forEach(b => {
        b.classList.toggle("selected", b.dataset.type === id);
        b.setAttribute("aria-pressed", String(b.dataset.type === id));
      });
      player.go(0, 0, 0);
      slide();
    };
    const bar = X.bindControls(root, player);
    function render() {
      stage.paint();
      const f = frame();
      const intro = {
        reflex: "One plate: the current percept. Dashed plates are abilities this agent does not have.",
        model: "A second plate appears: memory of visited tiles and walls.",
        goal: "A third plate appears: the agent imagines a whole route before it moves.",
        utility: "A fourth plate appears: every tile gets a worth, and the agent walks uphill.",
        learning: "No map and no plan. Its value plate was filled in by trial and error.",
      }[type.id];
      const step = {
        percept: "It senses the four tiles around it and the direction of the goal. Nothing else reaches it.",
        memory: type.id === "model" ? "It adds this moment to its memory, so it knows which tiles it has already worn out." : "It looks at its map, which also covers places it cannot see from here.",
        plan: type.id === "goal" ? "It imagines routes on the map and keeps the shortest one to the flag." : "It imagines where each route leads and what it meets on the way.",
        value: type.id === "learning" ? "It looks up what this tile paid before. Height is the score it expects, arrows are its habits." : "It scores the outcomes. Height is what a tile can still earn, so the best move is uphill.",
      };
      const text = player.atStart ? intro : player.phase < type.plates.length ? step[type.plates[player.phase]] : f.choice.why;
      if ($("line").dataset.key !== text) {
        $("line").dataset.key = text;
        $("line").textContent = text;
        $("canvas").setAttribute("aria-label", `${type.name} agent, step ${f.s.steps + 1}. ${text} Next action: go ${NAMES[f.choice.dir]}.`);
      }
      if (player.atEnd && !(results.get(type.id) === run)) {
        results.set(type.id, run);
        showResults();
      }
      $("end").hidden = !player.atEnd;
      if (player.atEnd) {
        $("end").textContent = explain();
        $("end").classList.toggle("bad", !run.end.done);
      }
      bar.sync(false);
    }
    root.addEventListener("click", event => {
      const b = event.target.closest("[data-type]");
      if (b) choose(b.dataset.type);
    });
    $("episodes").addEventListener("change", event => {
      episodes = Number(event.target.value);
      choose("learning");
    });
    $("all").addEventListener("click", () => {
      TYPES.forEach(t => results.set(t.id, simulate(t.id, episodes)));
      showResults();
    });
    const unbind = X.keys(player);
    choose("reflex");
    return () => {
      if (raf) cancelAnimationFrame(raf);
      player.destroy();
      stage.destroy();
      unbind();
    };
  };
  Ch2._exploded = {simulate, TYPES};
})();
