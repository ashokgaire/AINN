/* Simulation 4 — Five agent architectures in the same environment (2.4.1, 2.4.2, 2.5).
   Simple reflex, model-based reflex, goal-based, utility-based and learning agents act in identical
   copies of one editable world. A decision inspector shows each agent's percept, knowledge and reason. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const W = 10;
  const H = 7;
  const MAX_STEPS = 60;
  const GOAL_REWARD = 50;
  const BUMP = 5;
  const HAZARD = 4;
  const FALL = 20;
  const TYPES = [
    {id: "reflex", name: "Simple reflex", letter: "R", color: "#e4572e"},
    {id: "model", name: "Model-based", letter: "M", color: "#8e5bd8"},
    {id: "goal", name: "Goal-based", letter: "G", color: "#2f7fd6"},
    {id: "utility", name: "Utility-based", letter: "U", color: "#0f9d76"},
    {id: "learning", name: "Learning", letter: "L", color: "#c98a06"},
  ];
  const OFFSETS = [[-9, -9], [9, -9], [0, 0], [-9, 9], [9, 9]];
  const RULES = {
    reflex: "R0 at goal → STOP\nR1 coin in an adjacent cell → step onto it\nR2 beacon's main direction is free → move that way\nR3 beacon's other direction is free → move that way\nR4 otherwise → first free direction clockwise",
    model: "State: remembered walls + visit count per cell\nR0 at goal → STOP\nR1 coin adjacent → step onto it\nR2 choose free move minimizing 3 × visits(next) + distance(next, goal)",
    goal: "Goal test: position = goal\nPlan: breadth-first search over the believed map (fewest steps)\nReplan every step; unknown cells are assumed free\nIgnores coins, hazards and action costs",
    utility: "U(plan) = 50 + coins collected − Σ expected step costs\nstep = cost ÷ (1 − slip); hazard = 4 + 20 × P(fall)\nCompare direct plan with plans via known coins (Dijkstra)\nChoose the plan with the highest utility; replan every step",
    learning: "State s = (position, coins collected)\nAct: greedy on Q(s, a); ties broken at random\nCritic: reward = the performance-measure change for that step\nLearn: Q(s,a) ← Q(s,a) + α[r + γ·max Q(s′,·) − Q(s,a)], α = 0.5, γ = 0.95\nProblem generator (training): ε = 0.2 random actions",
  };
  const PRESETS = {
    trap: {name: "U-shaped trap", start: [1, 3], goal: [8, 3], walls: ["5,1", "5,2", "5,3", "5,4", "5,5", "3,1", "4,1", "3,5", "4,5"], hazards: [], coins: {}},
    coins: {name: "Coin detour", start: [0, 3], goal: [9, 3], walls: ["3,2", "3,3", "3,4", "6,2", "6,3", "6,4"], hazards: [], coins: {"4,0": 15, "7,6": 15}},
    hazard: {name: "Hazard shortcut", start: [0, 3], goal: [9, 3], walls: ["3,2", "4,2", "5,2", "6,2", "3,4", "4,4", "5,4", "6,4"], hazards: ["4,3", "5,3"], coins: {}},
    maze: {name: "Small maze", start: [0, 0], goal: [9, 6], walls: ["1,0", "1,1", "1,2", "1,3", "3,1", "3,2", "3,3", "3,4", "3,5", "3,6", "5,0", "5,1", "5,2", "5,3", "5,4", "7,2", "7,3", "7,4", "7,5", "7,6", "8,2"], hazards: ["4,6", "6,5"], coins: {"2,6": 15, "6,0": 15}},
    open: {name: "Open room", start: [0, 0], goal: [9, 6], walls: ["4,2", "4,3", "4,4"], hazards: ["6,5", "7,4"], coins: {"2,5": 15, "8,1": 15}},
  };
  const CHALLENGES = [
    {id: "trap", text: "Trap the simple reflex agent: it fails while the goal-based agent succeeds.", test: (a, p) => !a.reflex.reached && a.goal.reached},
    {id: "detour", text: "Make a detour pay: the utility-based agent collects a coin and outscores the goal-based agent.", test: (a, p) => a.utility.coins > 0 && a.utility.score > a.goal.score},
    {id: "safety", text: "Safety under uncertainty: with slip ≥ 20 %, the utility agent avoids every hazard while the goal agent enters one.", test: (a, p) => p.slip >= 0.2 && a.utility.hazards === 0 && a.goal.hazards > 0},
    {id: "learn", text: "Learning catches up: the learning agent reaches the goal with a score at least equal to the goal-based agent.", test: (a, p) => a.learning.reached && a.learning.score >= a.goal.score},
    {id: "cost", text: "Costs change rationality: on a coin map, raise the action cost until the utility agent skips a coin it collected at a lower cost.", test: (a, p, memory) => memory.coinBest.layoutId === memory.layoutId && p.cost > memory.coinBest.cost && a.utility.coins < memory.coinBest.coins},
  ];

  Ch2["five-agents"] = function (root) {
    const achieved = (Ch2._achievedArch = Ch2._achievedArch || new Set());
    root.innerHTML = `
      <div class="lg" data-a="guide"></div>
      <div class="c2-toolbar" data-a="editbar">
        <label class="c2-field" data-a="world">World <select data-a="preset">${Object.entries(PRESETS).map(([k, p]) => `<option value="${k}">${p.name}</option>`).join("")}</select></label>
        <span class="c2-seg" role="group" aria-label="Edit tool"><span class="c2-seg-label">Edit:</span>
          <button type="button" data-tool="wall" class="selected">▦ Wall</button><button type="button" data-tool="hazard">≈ Hazard</button><button type="button" data-tool="coin">● Coin</button><button type="button" data-tool="goal">★ Goal</button><button type="button" data-tool="start">⌂ Start</button><button type="button" data-tool="erase">⌫ Erase</button></span>
      </div>
      <div class="c2-cols">
        <div>
          <div class="c2-toolbar">
            <button type="button" class="button-primary" data-a="run">▶ Run all five</button>
            <button type="button" data-a="step">Step</button>
            <button type="button" data-a="reset">Reset</button>
            <label class="c2-field c2-inline">Speed <select data-a="speed"><option value="700">Slow</option><option value="360" selected>Normal</option><option value="140">Fast</option></select></label>
            <label class="c2-check"><input type="checkbox" data-a="trails" checked> trails</label>
          </div>
          <div class="c2-grid-host" data-a="grid"></div>
          <div class="c2-legend">${TYPES.map(t => `<span><i class="c2-sw" style="background:${t.color}"></i>${t.letter} ${t.name}</span>`).join("")}<span><i class="c2-sw hazard"></i>hazard</span><span><i class="c2-sw coin"></i>coin +15</span></div>
          <div class="c2-panel c2-params">
            <label class="c2-slider">Action cost<input type="range" min="0.5" max="5" step="0.5" value="1" data-a="cost"><output data-a="cost-out"></output></label>
            <label class="c2-slider">Slip probability<input type="range" min="0" max="0.3" step="0.05" value="0" data-a="slip"><output data-a="slip-out"></output></label>
            <label class="c2-field c2-inline">Agents' information <select data-a="sensing"><option value="full">Known map (fully observable)</option><option value="local">Local sensors only (partially observable)</option></select></label>
            <div class="c2-small">Score: +50 goal · +15 coin · −cost per action · −5 bump · hazard −4, and on a slippery floor a fall (−20) with P = 2 × slip. Max 60 actions.</div>
          </div>
        </div>
        <div class="c2-stack">
          <div class="c2-agent-chips" data-a="chips">${TYPES.map(t => `<button type="button" data-agent="${t.id}" style="--agent:${t.color}"><b>${t.letter}</b> ${t.name}<small data-chip-status="${t.id}">ready</small></button>`).join("")}</div>
          <section class="c2-panel c2-inspector"><h4>Decision inspector · <span data-a="inspect-name"></span></h4><div data-a="inspector" class="c2-inspect"></div>
            <details class="c2-rules"><summary>Agent program (rules this agent follows)</summary><pre data-a="rules"></pre></details></section>
          <section class="c2-panel"><h4>Learning agent</h4>
            <div class="c2-toolbar"><button type="button" data-a="train">Train ×100 episodes</button><button type="button" data-a="forget">Forget</button><span class="c2-status" data-a="episodes"></span></div>
            <svg class="c2-chart c2-chart-small" data-a="learn-chart"></svg>
          </section>
        </div>
      </div>
      <div class="c2-cols c2-cols-even">
        <section class="c2-panel"><h4>This run</h4><div class="c2-table-wrap"><table class="c2-table" data-a="board"></table></div></section>
        <section class="c2-panel"><h4>Comparison over 20 trials (random slips)</h4><div class="c2-toolbar"><button type="button" data-a="trials">Run 20 trials</button><span class="c2-small">Learning agent is frozen during trials.</span></div><svg class="c2-chart" data-a="trial-chart"></svg><div class="c2-small" data-a="trial-note"></div></section>
      </div>
      <section class="c2-panel lg-results" data-a="results"></section>
      <section class="c2-panel c2-challenges" data-a="challenge-list"><h4>Challenges</h4><ul data-a="challenges"></ul>
        <p class="c2-small">These results depend on the rules implemented here. A different reflex rule or utility function can change the ranking: compare designs for a stated environment and measure, not architectures in general.</p></section>`;

    const $ = name => U.q(root, `[data-a="${name}"]`);
    const view = U.gridView($("grid"), {w: W, h: H, size: 44, onPaint: (x, y, first) => paint(x, y, first), label: "Shared grid world for five agents"});
    const planLine = U.svg("polyline", {class: "c2-plan-line", fill: "none"}, view.layers.overlay);
    const markLayer = view.layers.marks;
    const policyLayer = view.layers.heat;
    const ticker = U.ticker();
    const params = {cost: 1, slip: 0, sensing: "full"};
    const memory = {layoutId: 0, coinBest: {layoutId: -1, cost: 0, coins: 0}};
    let layout;
    let layoutId = 0;
    let agents = {};
    let selected = "reflex";
    let tool = "wall";
    let tokens = {};
    let trails = {};
    let Q = new Map();
    let episodesTrained = 0;
    let learnHistory = [];
    let runSeed = 1;
    let guide = null; // guided experiments, challenge mode and saved results (41_lab_guide.js)

    for (const t of TYPES) {
      trails[t.id] = U.svg("polyline", {class: "c2-trail", stroke: t.color, fill: "none"}, view.layers.trails);
      tokens[t.id] = U.token(view.layers.tokens, {color: t.color, letter: t.letter, radius: 9});
    }

    const loadPreset = key => useMap(PRESETS[key]);
    const useMap = p => {
      layout = {
        start: {x: p.start[0], y: p.start[1]},
        goal: {x: p.goal[0], y: p.goal[1]},
        walls: new Set(p.walls),
        hazards: new Set(p.hazards),
        coins: new Map(Object.entries(p.coins)),
      };
      newLayout();
    };
    const newLayout = () => {
      layoutId += 1;
      memory.layoutId = layoutId;
      Q = new Map();
      episodesTrained = 0;
      learnHistory = [];
      resetRun();
    };
    const coinIndex = () => [...layout.coins.keys()].sort();
    /* Falls need a slippery floor: at slip 0 the world is deterministic. */
    const fallProbability = () => Math.min(0.9, 2 * params.slip);

    function createAgent(type, seed) {
      const know = {walls: new Set(), hazards: new Set(), coins: new Map()};
      if (params.sensing === "full") {
        layout.walls.forEach(k => know.walls.add(k));
        layout.hazards.forEach(k => know.hazards.add(k));
        layout.coins.forEach((v, k) => know.coins.set(k, v));
      }
      return {
        type, x: layout.start.x, y: layout.start.y, mask: 0, score: 0, steps: 0, bumps: 0, hazards: 0, falls: 0, coins: 0,
        done: false, reached: false, bumped: false, rng: U.rng(seed), know, visits: new Map([[U.key(layout.start.x, layout.start.y), 1]]),
        trail: [[layout.start.x, layout.start.y]], record: null, plan: null,
      };
    }

    function perceive(agent) {
      for (let dy = -1; dy <= 1; dy += 1) {
        for (let dx = -1; dx <= 1; dx += 1) {
          const x = agent.x + dx;
          const y = agent.y + dy;
          if (!U.inside(W, H, x, y)) continue;
          const k = U.key(x, y);
          if (layout.walls.has(k)) agent.know.walls.add(k);
          if (layout.hazards.has(k)) agent.know.hazards.add(k);
          if (layout.coins.has(k) && !collected(agent, k)) agent.know.coins.set(k, layout.coins.get(k));
        }
      }
      const adj = {};
      for (const m of U.MOVES) {
        const x = agent.x + U.DIRS[m].dx;
        const y = agent.y + U.DIRS[m].dy;
        const k = U.key(x, y);
        adj[m] = {
          blocked: !U.inside(W, H, x, y) || layout.walls.has(k),
          hazard: layout.hazards.has(k),
          coin: layout.coins.has(k) && !collected(agent, k),
        };
      }
      return {dx: layout.goal.x - agent.x, dy: layout.goal.y - agent.y, adj, bump: agent.bumped, atGoal: agent.x === layout.goal.x && agent.y === layout.goal.y};
    }
    const collected = (agent, key) => {
      const i = coinIndex().indexOf(key);
      return i >= 0 && Boolean(agent.mask & (1 << i));
    };
    const perceptText = p =>
      `beacon: goal is ${Math.abs(p.dx)}${p.dx >= 0 ? "E" : "W"} ${Math.abs(p.dy)}${p.dy >= 0 ? "S" : "N"} · ` +
      U.MOVES.map(m => `${m}: ${p.adj[m].blocked ? "wall" : p.adj[m].coin ? "coin" : p.adj[m].hazard ? "hazard" : "free"}`).join(" · ") +
      ` · bump: ${p.bump ? "YES" : "no"}`;

    const beaconDirs = p => {
      const primary = Math.abs(p.dx) >= Math.abs(p.dy) ? (p.dx > 0 ? "E" : "W") : p.dy > 0 ? "S" : "N";
      let secondary = null;
      if (primary === "E" || primary === "W") secondary = p.dy > 0 ? "S" : p.dy < 0 ? "N" : null;
      else secondary = p.dx > 0 ? "E" : p.dx < 0 ? "W" : null;
      return {primary, secondary};
    };

    /* ---- the five agent programs ---- */
    function decideReflex(agent, p) {
      const coin = U.MOVES.find(m => p.adj[m].coin && !p.adj[m].blocked);
      if (coin) return {move: coin, reason: `R1 fired: coin perceived to the ${U.DIRS[coin].name} → step onto it.`, extra: "Uses only the current percept — no memory, no plan."};
      const {primary, secondary} = beaconDirs(p);
      if (!p.adj[primary].blocked) return {move: primary, reason: `R2 fired: beacon's main direction (${primary}) is free → move ${U.DIRS[primary].name}.`, extra: "Uses only the current percept — no memory, no plan."};
      if (secondary && !p.adj[secondary].blocked) return {move: secondary, reason: `R3 fired: ${primary} is a wall; the beacon's other direction (${secondary}) is free.`, extra: "Uses only the current percept — no memory, no plan."};
      let dir = primary;
      for (let i = 0; i < 4; i += 1) {
        dir = U.clockwise(dir);
        if (!p.adj[dir].blocked) return {move: dir, reason: `R4 fired: beacon directions blocked → first free direction clockwise from ${primary} is ${dir}.`, extra: "It cannot remember that it has tried this before, so it may repeat a loop forever."};
      }
      return {move: null, reason: "Every direction is a wall → no action possible."};
    }

    function decideModel(agent, p) {
      const coin = U.MOVES.find(m => p.adj[m].coin && !p.adj[m].blocked);
      const visitsOf = (x, y) => agent.visits.get(U.key(x, y)) || 0;
      if (coin) return {move: coin, reason: `R1 fired: coin perceived to the ${U.DIRS[coin].name}.`, extra: stateText()};
      const options = U.MOVES.filter(m => !p.adj[m].blocked).map(m => {
        const x = agent.x + U.DIRS[m].dx;
        const y = agent.y + U.DIRS[m].dy;
        const v = visitsOf(x, y);
        const d = Math.abs(layout.goal.x - x) + Math.abs(layout.goal.y - y);
        return {m, v, d, s: 3 * v + d};
      });
      if (!options.length) return {move: null, reason: "No free move."};
      options.sort((a, b) => a.s - b.s);
      return {
        move: options[0].m,
        reason: `R2: lowest score is ${options[0].m} (3×${options[0].v} visits + ${options[0].d} distance = ${options[0].s}).`,
        extra: `${stateText()}\nCandidates: ${options.map(o => `${o.m}=${o.s}`).join(" · ")}`,
      };
      function stateText() {
        return `Internal state: ${agent.visits.size} cells visited · this cell visited ${visitsOf(agent.x, agent.y)}× · walls remembered ${agent.know.walls.size}`;
      }
    }

    function decideGoal(agent) {
      const path = U.bfs({w: W, h: H, start: agent, isGoal: (x, y) => x === layout.goal.x && y === layout.goal.y, blocked: (x, y) => agent.know.walls.has(U.key(x, y))});
      agent.plan = path;
      if (!path || path.length < 2) return {move: null, reason: "No path to the goal in the believed map."};
      const move = U.moveBetween(path[0], path[1]);
      const hz = path.filter(c => agent.know.hazards.has(U.key(c.x, c.y))).length;
      return {
        move,
        reason: `Goal: reach ★(${layout.goal.x},${layout.goal.y}). BFS plan has ${path.length - 1} steps → next ${move}.`,
        extra: `Plan crosses ${hz} known hazard cell(s) — the goal test cares only about arriving, not about cost or risk.`,
      };
    }

    function utilityPlans(agent) {
      const stepCost = params.cost / (1 - params.slip);
      const hazardCost = HAZARD + FALL * fallProbability();
      const cost = (x, y) => {
        const k = U.key(x, y);
        if (agent.know.walls.has(k)) return Infinity;
        return stepCost + (agent.know.hazards.has(k) ? hazardCost : 0);
      };
      const coins = [...agent.know.coins.entries()].filter(([k]) => !collected(agent, k)).slice(0, 4).map(([k, v]) => ({k, v, x: U.unkey(k)[0], y: U.unkey(k)[1]}));
      const from = {start: U.dijkstra({w: W, h: H, start: agent, cost})};
      coins.forEach(c => (from[c.k] = U.dijkstra({w: W, h: H, start: c, cost})));
      const plans = [];
      const recurse = (order, remaining) => {
        let total = 0;
        let value = GOAL_REWARD;
        let prev = "start";
        for (const c of order) {
          total += from[prev].at(c.x, c.y);
          value += c.v;
          prev = c.k;
        }
        total += from[prev].at(layout.goal.x, layout.goal.y);
        if (Number.isFinite(total)) plans.push({order: [...order], utility: value - total, cost: total});
        remaining.forEach((c, i) => recurse([...order, c], remaining.filter((_, j) => j !== i)));
      };
      recurse([], coins);
      plans.sort((a, b) => b.utility - a.utility);
      const best = plans[0];
      let path = null;
      if (best) {
        path = [];
        let prev = "start";
        for (const target of [...best.order, {x: layout.goal.x, y: layout.goal.y, k: "goal"}]) {
          const seg = from[prev].pathTo(target.x, target.y);
          path.push(...(path.length ? seg.slice(1) : seg));
          prev = target.k;
        }
      }
      return {plans, best, path, stepCost, hazardCost};
    }

    function decideUtility(agent) {
      const {plans, best, path, stepCost, hazardCost} = utilityPlans(agent);
      agent.plan = path;
      if (!best || !path || path.length < 2) return {move: null, reason: "No plan with finite cost reaches the goal."};
      const label = plan => (plan.order.length ? "via " + plan.order.map(c => `●(${c.k})`).join(" → ") : "direct to ★");
      const move = U.moveBetween(path[0], path[1]);
      return {
        move,
        reason: `Best plan: ${label(best)} with utility ${U.fmt(best.utility, 1)} → next ${move}.`,
        extra: `Expected step cost ${U.fmt(stepCost, 2)} · hazard cost ${U.fmt(hazardCost, 1)}\n` + plans.slice(0, 4).map(pl => `U(${label(pl)}) = ${U.fmt(pl.utility, 1)}`).join("\n"),
      };
    }

    const stateKey = agent => `${agent.x},${agent.y},${agent.mask}`;
    const qRow = key => {
      if (!Q.has(key)) Q.set(key, [0, 0, 0, 0]);
      return Q.get(key);
    };
    function greedy(row, rng) {
      const best = Math.max(...row);
      const ties = row.map((v, i) => (v === best ? i : -1)).filter(i => i >= 0);
      return ties[Math.floor(rng() * ties.length)];
    }
    function decideLearning(agent, epsilon = 0) {
      const key = stateKey(agent);
      const row = qRow(key);
      const explore = agent.rng() < epsilon;
      const index = explore ? Math.floor(agent.rng() * 4) : greedy(row, agent.rng);
      const move = U.MOVES[index];
      const untouched = row.every(v => v === 0);
      return {
        move,
        reason: explore
          ? `Problem generator: exploring with a random action (${move}).`
          : untouched
            ? `No experience in this state yet (all Q = 0) → random tie-break: ${move}.`
            : `Greedy on learned values: Q(s, ${move}) = ${U.fmt(row[index], 2)} is the highest.`,
        extra: `Episodes of experience: ${episodesTrained}\nQ(s,·): ${U.MOVES.map((m, i) => `${m} ${U.fmt(row[i], 2)}`).join(" · ")}`,
      };
    }

    /* Environment dynamics shared by display runs, training and trials. */
    function envStep(agent, move) {
      const slipDraw = agent.rng();
      const sideDraw = agent.rng();
      const fallDraw = agent.rng();
      let dir = move;
      let slipped = false;
      if (move && params.slip > 0 && slipDraw < params.slip) {
        const perpendicular = move === "N" || move === "S" ? ["E", "W"] : ["N", "S"];
        dir = perpendicular[sideDraw < 0.5 ? 0 : 1];
        slipped = true;
      }
      let reward = -params.cost;
      const events = [];
      agent.bumped = false;
      if (dir) {
        const nx = agent.x + U.DIRS[dir].dx;
        const ny = agent.y + U.DIRS[dir].dy;
        const k = U.key(nx, ny);
        if (!U.inside(W, H, nx, ny) || layout.walls.has(k)) {
          reward -= BUMP;
          agent.bumps += 1;
          agent.bumped = true;
          if (U.inside(W, H, nx, ny)) agent.know.walls.add(k);
          events.push("bump");
        } else {
          agent.x = nx;
          agent.y = ny;
          agent.visits.set(k, (agent.visits.get(k) || 0) + 1);
          if (layout.hazards.has(k)) {
            reward -= HAZARD;
            agent.hazards += 1;
            if (fallDraw < fallProbability()) {
              reward -= FALL;
              agent.falls += 1;
              events.push("fall");
            } else events.push("hazard");
          }
          const ci = coinIndex().indexOf(k);
          if (ci >= 0 && !(agent.mask & (1 << ci))) {
            agent.mask |= 1 << ci;
            reward += layout.coins.get(k);
            agent.coins += 1;
            agent.know.coins.delete(k);
            events.push("coin");
          }
          if (nx === layout.goal.x && ny === layout.goal.y) {
            reward += GOAL_REWARD;
            agent.reached = true;
            agent.done = true;
            events.push("goal");
          }
        }
      }
      agent.steps += 1;
      agent.score += reward;
      if (agent.steps >= MAX_STEPS) agent.done = true;
      agent.trail.push([agent.x, agent.y]);
      return {reward, dir, slipped, events};
    }

    function qUpdate(agent, key, index, reward) {
      const row = qRow(key);
      // Only the goal is terminal; hitting the 60-action limit is truncation, so keep bootstrapping.
      const next = agent.reached ? 0 : Math.max(...qRow(stateKey(agent)));
      const before = row[index];
      row[index] = before + 0.5 * (reward + 0.95 * next - before);
      return {before, after: row[index], next};
    }

    function agentStep(agent, {learn = true, epsilon = 0} = {}) {
      if (agent.done) return null;
      const p = perceive(agent);
      let decision;
      if (agent.type === "reflex") decision = decideReflex(agent, p);
      else if (agent.type === "model") decision = decideModel(agent, p);
      else if (agent.type === "goal") decision = decideGoal(agent);
      else if (agent.type === "utility") decision = decideUtility(agent);
      else decision = decideLearning(agent, epsilon);
      const before = {x: agent.x, y: agent.y, step: agent.steps, score: agent.score};
      const key = stateKey(agent);
      const outcome = envStep(agent, decision.move);
      let learnText = "";
      if (agent.type === "learning" && learn && decision.move) {
        const u = qUpdate(agent, key, U.MOVES.indexOf(decision.move), outcome.reward);
        learnText = `Critic: r = ${U.fmt(outcome.reward, 1)} · Learning element: Q ${U.fmt(u.before, 2)} → ${U.fmt(u.after, 2)}`;
      }
      agent.record = {before, percept: perceptText(p), decision, outcome, learnText, available: U.MOVES.map(m => (p.adj[m].blocked ? `${m}✗` : m)).join(" ")};
      return outcome;
    }

    function resetRun() {
      stopRun();
      runSeed += 1;
      agents = Object.fromEntries(TYPES.map(t => [t.id, createAgent(t.id, runSeed * 7919)]));
      TYPES.forEach(t => perceive(agents[t.id]));
      agents.learning.practice = episodesTrained;
      render();
      renderChallenges();
      if (guide) guide.changed();
    }

    function stepAll() {
      let any = false;
      for (const t of TYPES) {
        const outcome = agentStep(agents[t.id], {learn: true});
        if (outcome) {
          any = true;
          if (outcome.events.includes("bump")) tokens[t.id].pulse("c2-bump");
          if (outcome.events.includes("fall")) tokens[t.id].pulse("c2-fall");
          if (outcome.events.includes("coin") || outcome.events.includes("goal")) tokens[t.id].pulse("c2-pop");
        }
      }
      if (!any || TYPES.every(t => agents[t.id].done)) finishEpisode();
      render();
    }

    function finishEpisode() {
      stopRun();
      if (!agents.learning.counted) {
        agents.learning.counted = true;
        episodesTrained += 1;
        learnHistory.push(agents.learning.score);
      }
      // Remember the most coins the utility agent has collected on this map (and at what cost).
      const best = memory.coinBest;
      const coins = agents.utility.coins;
      if (best.layoutId !== layoutId) Object.assign(best, {layoutId, cost: params.cost, coins});
      else if (coins > best.coins || (coins === best.coins && params.cost < best.cost)) Object.assign(best, {cost: params.cost, coins});
      for (const c of CHALLENGES) if (!achieved.has(c.id) && c.test(agents, params, memory)) achieved.add(c.id);
      renderChallenges();
      if (guide) guide.finished();
    }

    function trainLearner(n) {
      for (let e = 0; e < n; e += 1) {
        const agent = createAgent("learning", 100000 + episodesTrained * 31 + e);
        while (!agent.done) agentStep(agent, {learn: true, epsilon: 0.2});
        episodesTrained += 1;
        learnHistory.push(agent.score);
      }
      resetRun();
    }

    function trialTotals() {
      const totals = Object.fromEntries(TYPES.map(t => [t.id, {score: 0, success: 0, steps: 0}]));
      const savedQ = new Map([...Q.entries()].map(([k, v]) => [k, [...v]]));
      for (let trial = 0; trial < 20; trial += 1) {
        for (const t of TYPES) {
          const agent = createAgent(t.id, 500 + trial * 977);
          while (!agent.done) agentStep(agent, {learn: false});
          totals[t.id].score += agent.score;
          totals[t.id].success += agent.reached ? 1 : 0;
          totals[t.id].steps += agent.steps;
        }
      }
      Q = savedQ;
      return totals;
    }
    function runTrials() {
      const totals = trialTotals();
      U.barChart($("trial-chart"), {items: TYPES.map(t => ({label: t.name, value: totals[t.id].score / 20, color: t.color})), width: 420, title: "average score"});
      $("trial-note").innerHTML = TYPES.map(t => `${t.letter}: ${totals[t.id].success * 5}% reached goal · ${U.fmt(totals[t.id].steps / 20, 1)} actions`).join("<br>");
    }

    function render() {
      for (let y = 0; y < H; y += 1) {
        for (let x = 0; x < W; x += 1) {
          const k = U.key(x, y);
          let cls = "c2-cell";
          if (layout.walls.has(k)) cls += " wall";
          else if (layout.hazards.has(k)) cls += " hazard";
          if (params.sensing === "local" && selected !== "learning" && agents[selected] && !agents[selected].know.walls.has(k) && layout.walls.has(k)) cls += " unseen";
          view.cells[y][x].setAttribute("class", cls);
        }
      }
      U.clear(markLayer);
      U.mark(markLayer, "start", ...view.center(layout.start.x, layout.start.y));
      U.mark(markLayer, "goal", ...view.center(layout.goal.x, layout.goal.y));
      const sel = agents[selected];
      layout.coins.forEach((v, k) => {
        const [x, y] = U.unkey(k);
        const taken = sel && collected(sel, k);
        U.mark(markLayer, "coin", ...view.center(x, y), taken ? "taken" : "");
      });
      const showTrails = $("trails").checked;
      TYPES.forEach((t, i) => {
        const a = agents[t.id];
        const [ox, oy] = OFFSETS[i];
        const [cx, cy] = view.center(a.x, a.y);
        tokens[t.id].place(cx + ox, cy + oy);
        tokens[t.id].group.classList.toggle("c2-dim-token", t.id !== selected);
        trails[t.id].setAttribute("points", showTrails ? a.trail.map(([x, y]) => view.center(x, y).map((v, j) => v + OFFSETS[i][j] * 0.5).join(",")).join(" ") : "");
        trails[t.id].classList.toggle("selected", t.id === selected);
        const status = a.reached ? `★ ${U.fmt(a.score, 0)}` : a.done ? `stopped ${U.fmt(a.score, 0)}` : a.steps ? `${a.steps} · ${U.fmt(a.score, 0)}` : "ready";
        U.q(root, `[data-chip-status="${t.id}"]`).textContent = status;
      });
      U.qa(root, "[data-agent]").forEach(b => b.classList.toggle("selected", b.dataset.agent === selected));
      const plan = sel && (selected === "goal" || selected === "utility") ? sel.plan : null;
      planLine.setAttribute("points", plan ? plan.map(c => view.center(c.x, c.y).join(",")).join(" ") : "");
      planLine.setAttribute("stroke", TYPES.find(t => t.id === selected).color);
      renderPolicy();
      renderInspector();
      renderBoard();
      $("episodes").textContent = `${episodesTrained} episode${episodesTrained === 1 ? "" : "s"} of experience`;
      U.lineChart($("learn-chart"), {
        series: [
          {values: learnHistory, color: "#c98a0655", width: 1},
          {values: U.movingAverage(learnHistory, 10), color: "#c98a06", width: 2.5},
        ],
        width: 420, height: 120, yLabel: "score per episode", xLabel: "episodes",
      });
    }

    function renderPolicy() {
      U.clear(policyLayer);
      if (selected !== "learning") return;
      const mask = agents.learning.mask;
      for (let y = 0; y < H; y += 1) {
        for (let x = 0; x < W; x += 1) {
          const row = Q.get(`${x},${y},${mask}`);
          if (!row || row.every(v => v === 0) || layout.walls.has(U.key(x, y))) continue;
          const best = row.indexOf(Math.max(...row));
          const [cx, cy] = view.center(x, y);
          U.svg("text", {x: cx, y: cy + 12, class: "c2-policy-arrow", "text-anchor": "middle"}, policyLayer).textContent = U.DIRS[U.MOVES[best]].arrow;
        }
      }
    }

    function renderInspector() {
      const t = TYPES.find(type => type.id === selected);
      const a = agents[selected];
      $("inspect-name").textContent = t.name;
      $("rules").textContent = RULES[selected];
      const r = a.record;
      if (!r) {
        const p = perceive(a);
        $("inspector").innerHTML = `<dl class="c2-inspect-dl"><dt>CURRENT STATE</dt><dd>Position (${a.x},${a.y}) · step 0</dd><dt>CURRENT PERCEPT</dt><dd>${U.esc(perceptText(p))}</dd><dt>DECISION</dt><dd>Press Step to see this agent decide.</dd></dl>`;
        return;
      }
      const d = r.decision;
      $("inspector").innerHTML = `<dl class="c2-inspect-dl">
        <dt>CURRENT STATE</dt><dd>Position (${r.before.x},${r.before.y}) · step ${r.before.step} · score ${U.fmt(r.before.score, 1)}</dd>
        <dt>CURRENT PERCEPT</dt><dd>${U.esc(r.percept)}</dd>
        ${d.extra ? `<dt>${{reflex: "NOTE", model: "INTERNAL STATE", goal: "GOAL & PLAN", utility: "UTILITY COMPARISON", learning: "EXPERIENCE"}[selected]}</dt><dd><pre>${U.esc(d.extra)}</pre></dd>` : ""}
        <dt>AVAILABLE ACTIONS</dt><dd>${r.available}</dd>
        <dt>DECISION</dt><dd><b>${d.move || "STOP"}</b>${r.outcome && r.outcome.slipped ? ` <span class="c2-bad">→ slipped ${r.outcome.dir}</span>` : ""}</dd>
        <dt>REASON</dt><dd>${U.esc(d.reason)}</dd>
        ${r.learnText ? `<dt>FEEDBACK</dt><dd>${U.esc(r.learnText)}</dd>` : ""}
        <dt>RESULT</dt><dd>${r.outcome ? `reward ${U.signed(r.outcome.reward, 1)}${r.outcome.events.length ? " · " + r.outcome.events.join(", ") : ""}` : ""}</dd></dl>`;
    }

    function renderBoard() {
      $("board").innerHTML = `<thead><tr><th>Agent</th><th>Status</th><th>Actions</th><th>Coins</th><th>Hazards</th><th>Bumps</th><th>Score</th></tr></thead><tbody>${TYPES.map(t => {
        const a = agents[t.id];
        return `<tr><td><i class="c2-dot" style="background:${t.color}"></i>${t.name}</td><td>${a.reached ? "<span class='c2-good'>reached goal</span>" : a.done ? "<span class='c2-bad'>stopped</span>" : "running"}</td><td>${a.steps}</td><td>${a.coins}</td><td>${a.hazards}${a.falls ? ` (${a.falls} fall)` : ""}</td><td>${a.bumps}</td><td><b>${U.fmt(a.score, 1)}</b></td></tr>`;
      }).join("")}</tbody>`;
    }

    function renderChallenges() {
      $("challenges").innerHTML = CHALLENGES.map(c => `<li class="${achieved.has(c.id) ? "done" : ""}">${achieved.has(c.id) ? "✅" : "⬜"} ${U.esc(c.text)}</li>`).join("");
    }

    function paint(x, y, first) {
      if (ticker.running) return;
      const k = U.key(x, y);
      const isStart = x === layout.start.x && y === layout.start.y;
      const isGoal = x === layout.goal.x && y === layout.goal.y;
      if (tool === "start" || tool === "goal") {
        if (!first || layout.walls.has(k)) return;
        if (tool === "start" && !isGoal) layout.start = {x, y};
        if (tool === "goal" && !isStart) layout.goal = {x, y};
      } else {
        if (isStart || isGoal) return;
        layout.walls.delete(k);
        layout.hazards.delete(k);
        layout.coins.delete(k);
        if (tool === "wall") layout.walls.add(k);
        if (tool === "hazard") layout.hazards.add(k);
        if (tool === "coin") {
          if (layout.coins.size >= 4) return renderStatusOnce();
          layout.coins.set(k, 15);
        }
      }
      newLayout();
    }
    function renderStatusOnce() {
      $("episodes").textContent = "At most 4 coins (keeps planning fast).";
    }

    function stopRun() {
      ticker.stop();
      const button = $("run");
      if (button) button.textContent = "▶ Run all five";
    }

    root.addEventListener("click", event => {
      const t = event.target.closest("[data-tool]");
      if (t) {
        tool = t.dataset.tool;
        U.qa(root, "[data-tool]").forEach(b => b.classList.toggle("selected", b === t));
      }
      const a = event.target.closest("[data-agent]");
      if (a) {
        selected = a.dataset.agent;
        render();
      }
    });
    $("preset").addEventListener("change", e => loadPreset(e.target.value));
    $("step").addEventListener("click", () => {
      stopRun();
      if (!guide.guard()) return;
      if (TYPES.every(t => agents[t.id].done)) resetRun();
      stepAll();
    });
    $("reset").addEventListener("click", resetRun);
    $("run").addEventListener("click", () => {
      if (ticker.running) return stopRun();
      if (!guide.guard()) return;
      if (TYPES.every(t => agents[t.id].done)) resetRun();
      $("run").textContent = "Ⅱ Pause";
      ticker.start(stepAll, Number($("speed").value));
    });
    $("speed").addEventListener("change", () => {
      if (ticker.running) ticker.start(stepAll, Number($("speed").value));
    });
    $("trails").addEventListener("change", render);
    const showParams = () => {
      $("cost").value = params.cost;
      $("slip").value = params.slip;
      $("sensing").value = params.sensing;
      $("cost-out").textContent = U.fmt(params.cost, 1);
      $("slip-out").textContent = `${Math.round(params.slip * 100)}%`;
    };
    $("cost").addEventListener("input", e => {
      params.cost = Number(e.target.value);
      showParams();
      resetRun();
    });
    $("slip").addEventListener("input", e => {
      params.slip = Number(e.target.value);
      showParams();
      resetRun();
    });
    $("sensing").addEventListener("change", e => {
      params.sensing = e.target.value;
      resetRun();
    });
    $("train").addEventListener("click", () => trainLearner(100));
    $("forget").addEventListener("click", () => {
      Q = new Map();
      episodesTrained = 0;
      learnHistory = [];
      resetRun();
    });
    $("trials").addEventListener("click", runTrials);

    showParams();
    loadPreset("trap");
    guide = Ch2.labGuide($("guide"), $("results"), {
      mode: root.dataset.mode || "", // a notebook can ask for challenge mode
      types: TYPES,
      params,
      agents: () => agents,
      episodes: () => episodesTrained,
      done: () => TYPES.every(t => agents[t.id].done),
      solved: id => TYPES.every(t => agents[t.id].done) && CHALLENGES.find(c => c.id === id).test(agents, params, memory),
      mapName: () => $("preset").selectedOptions[0].textContent,
      /* Prepare a world. It replaces the map, so the learning agent starts without experience. */
      setup({preset, layout: map, cost, slip, sensing, select}) {
        Object.assign(params, {cost, slip, sensing});
        showParams();
        selected = select;
        if (preset) $("preset").value = preset;
        useMap(map || PRESETS[preset]);
        U.clear($("trial-chart"));
        $("trial-note").textContent = "";
      },
      show({world, edit, list}) {
        $("world").hidden = !world;
        $("editbar").hidden = !edit;
        $("challenge-list").hidden = !list;
      },
      /* The four agents that do not learn, run at once with other settings. Nothing on the screen changes. */
      silent(other) {
        const saved = {...params};
        Object.assign(params, other);
        const result = {};
        for (const t of TYPES.slice(0, 4)) {
          const agent = createAgent(t.id, 7919);
          while (!agent.done) agentStep(agent, {learn: false});
          result[t.id] = agent;
        }
        Object.assign(params, saved);
        return result;
      },
      trials: () => Object.fromEntries(Object.entries(trialTotals()).map(([id, total]) => [id, total.score / 20])),
    });
    return () => {
      ticker.stop();
      view.destroy();
    };
  };
})();
