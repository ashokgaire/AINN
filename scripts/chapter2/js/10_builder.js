/* Simulation 1 — Build your own intelligent agent (2.1 Agents and environments, 2.4 structure).
   Students edit the world, the sensors and the actuators, then watch percepts, memory and decisions. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const W = 8;
  const H = 8;
  const MAX_STEPS = 120;
  const PRESETS = {
    trap: {
      name: "Hidden obstacle trap",
      agent: {x: 0, y: 3, heading: "E"},
      walls: ["2,1", "2,2", "5,5", "5,6", "6,5", "1,6"],
      hidden: ["3,3"],
      dirt: ["6,3", "1,7", "6,0", "4,6"],
    },
    rooms: {
      name: "Two rooms, one doorway",
      agent: {x: 1, y: 1, heading: "E"},
      walls: ["4,0", "4,1", "4,2", "4,3", "4,4", "4,6", "4,7"],
      hidden: [],
      dirt: ["6,1", "7,6", "2,6", "6,4"],
    },
    open: {
      name: "Open floor",
      agent: {x: 0, y: 0, heading: "E"},
      walls: [],
      hidden: [],
      dirt: ["7,7", "3,4", "6,1", "1,5"],
    },
  };

  Ch2.builder = function (root) {
    root.innerHTML = `
      <div class="c2-toolbar">
        <label class="c2-field">World
          <select data-b="preset">${Object.entries(PRESETS).map(([k, p]) => `<option value="${k}">${p.name}</option>`).join("")}</select></label>
        <span class="c2-seg" role="group" aria-label="Edit tool">
          <span class="c2-seg-label">Edit:</span>
          <button type="button" data-tool="agent" title="Place the agent">🤖 Agent</button>
          <button type="button" data-tool="wall" class="selected" title="Visible obstacle">▦ Wall</button>
          <button type="button" data-tool="hidden" title="Obstacle the sensors cannot detect">◌ Hidden obstacle</button>
          <button type="button" data-tool="dirt" title="Dirt to clean">● Dirt</button>
          <button type="button" data-tool="erase">⌫ Erase</button>
        </span>
      </div>
      <div class="c2-cols">
        <div>
          <div class="c2-view-switch c2-toolbar">
            <span class="c2-seg" role="group" aria-label="View">
              <span class="c2-seg-label">View:</span>
              <button type="button" data-view="world" class="selected">World (what is true)</button>
              <button type="button" data-view="agent">Agent's view (what it believes)</button>
            </span>
          </div>
          <div class="c2-grid-host" data-b="grid"></div>
          <div class="c2-legend"><span><i class="c2-sw wall"></i>wall</span><span><i class="c2-sw hidden"></i>hidden obstacle</span><span><i class="c2-sw dirt"></i>dirt</span><span><i class="c2-sw sense"></i>sensor range</span><span><i class="c2-sw unknown"></i>unknown to agent</span></div>
          <div class="c2-toolbar">
            <button type="button" class="button-primary" data-b="run">▶ Run</button>
            <button type="button" data-b="step">Step</button>
            <button type="button" data-b="reset">Reset run</button>
            <label class="c2-field c2-inline">Speed <select data-b="speed"><option value="650">Slow</option><option value="330" selected>Normal</option><option value="120">Fast</option></select></label>
            <span class="c2-status" data-b="status">Ready · edit the world or press Step</span>
          </div>
        </div>
        <div class="c2-stack">
          <section class="c2-panel">
            <h4>Agent design (change it!)</h4>
            <label class="c2-slider">Sensor range <input type="range" min="0" max="3" value="2" data-b="range"><output data-b="range-out">2 cells</output></label>
            <label class="c2-check"><input type="checkbox" data-b="memory" checked> Internal state (memory of the map)</label>
            <div class="c2-actions-config"><span>Actuators:</span>
              ${["N", "E", "S", "W"].map(m => `<label class="c2-check"><input type="checkbox" data-act="${m}" checked> ${U.DIRS[m].arrow}</label>`).join("")}
              <label class="c2-check"><input type="checkbox" data-act="SUCK" checked> SUCK</label>
            </div>
          </section>
          <section class="c2-panel c2-flash-target" data-b="percept-panel"><h4>1 · Current percept</h4><div data-b="percept" class="c2-mono">—</div></section>
          <section class="c2-panel"><h4>2 · Percept history (newest first)</h4><ol data-b="history" class="c2-history"></ol></section>
          <section class="c2-panel"><h4>3 · Internal state</h4><div class="c2-belief-row"><div data-b="belief-mini" class="c2-mini-host"></div><div data-b="state" class="c2-mono">—</div></div></section>
          <section class="c2-panel c2-decision"><h4>4 · Available actions → decision</h4><div data-b="actions" class="c2-chips"></div><div data-b="decision" class="c2-decision-text">—</div></section>
        </div>
      </div>
      <div class="c2-cols c2-cols-even">
        <section class="c2-panel"><h4>Performance measure</h4><div data-b="score" class="c2-score">—</div><p class="c2-small">+10 per dirt cleaned · −1 per action · −5 per collision. Judge the agent by outcomes in the world.</p></section>
        <section class="c2-panel"><h4>Execution history</h4><ol data-b="log" class="c2-log"></ol></section>
      </div>
      <details class="c2-experiments" open><summary>Try these experiments</summary>
        <ol>
          <li>Run the <em>Hidden obstacle trap</em>. Why does the agent hit the obstacle at (3,3) even with a 3-cell sensor range?</li>
          <li>Reduce sensor range from 3 → 1 → 0. Count the actions needed to clean all dirt each time.</li>
          <li>Switch memory off. In the trap world, does the agent hit the same obstacle again? What does memory change?</li>
          <li>Untick SUCK. The agent can still <em>perceive</em> dirt — but can it change the world? (percept ≠ actuator)</li>
          <li>Switch to <em>Agent's view</em> mid-run: where are the agent's beliefs wrong?</li>
        </ol></details>`;

    const $ = name => U.q(root, `[data-b="${name}"]`);
    const view = U.gridView($("grid"), {w: W, h: H, size: 46, onPaint: (x, y, first) => paint(x, y, first), label: "Editable grid world"});
    const mini = U.gridView($("belief-mini"), {w: W, h: H, size: 12, gap: 1, label: "Agent belief map"});
    const sense = U.svg("rect", {class: "c2-sense", rx: 8}, view.layers.overlay);
    const agentToken = U.token(view.layers.tokens, {color: "#108d91", letter: "A"});
    const ticker = U.ticker();
    let tool = "wall";
    let viewMode = "world";
    let layout;
    let sim;
    const config = {range: 2, memory: true, actions: {N: true, E: true, S: true, W: true, SUCK: true}};

    const loadPreset = key => {
      const p = PRESETS[key];
      layout = {agent: {...p.agent}, walls: new Set(p.walls), hidden: new Set(p.hidden), dirt: new Set(p.dirt)};
      resetRun();
    };

    const resetRun = () => {
      ticker.stop();
      $("run").textContent = "▶ Run";
      sim = {
        pos: {x: layout.agent.x, y: layout.agent.y},
        heading: layout.agent.heading,
        dirt: new Set(layout.dirt),
        t: 0,
        score: 0,
        cleaned: 0,
        bumps: 0,
        bumpedInto: null,
        belief: new Map(),
        visits: new Map([[U.key(layout.agent.x, layout.agent.y), 1]]),
        history: [],
        log: [],
        done: false,
        lastDecision: null,
        lastPercept: null,
      };
      sim.lastPercept = perceive();
      if (config.memory) updateBelief(sim.lastPercept);
      setStatus("Ready · edit the world or press Step");
      render();
    };

    const blockedTruth = (x, y) => !U.inside(W, H, x, y) || layout.walls.has(U.key(x, y)) || layout.hidden.has(U.key(x, y));

    /* Sensors: report visible walls and dirt within the sensor range (Chebyshev distance), plus bump. */
    function perceive() {
      const cells = [];
      const r = config.range;
      for (let y = sim.pos.y - r; y <= sim.pos.y + r; y += 1) {
        for (let x = sim.pos.x - r; x <= sim.pos.x + r; x += 1) {
          if (!U.inside(W, H, x, y)) continue;
          const key = U.key(x, y);
          cells.push({x, y, key, wall: layout.walls.has(key), dirt: sim.dirt.has(key)});
        }
      }
      return {
        t: sim.t,
        pos: {...sim.pos},
        dirtHere: sim.dirt.has(U.key(sim.pos.x, sim.pos.y)),
        bump: Boolean(sim.bumpedInto),
        bumpedInto: sim.bumpedInto,
        cells,
        walls: cells.filter(c => c.wall).map(c => c.key),
        dirt: cells.filter(c => c.dirt).map(c => c.key),
      };
    }

    function updateBelief(percept) {
      for (const cell of percept.cells) {
        const known = sim.belief.get(cell.key);
        if (cell.wall) sim.belief.set(cell.key, "wall");
        else if (cell.dirt) sim.belief.set(cell.key, "dirt");
        else if (known !== "wall") sim.belief.set(cell.key, "free");
      }
      if (percept.bump && percept.bumpedInto && U.inside(W, H, ...U.unkey(percept.bumpedInto))) sim.belief.set(percept.bumpedInto, "wall");
    }

    const moveTarget = (pos, move) => ({x: pos.x + U.DIRS[move].dx, y: pos.y + U.DIRS[move].dy});

    /* The agent program. With memory it is model-based (belief map + BFS); without memory it is a simple reflex agent. */
    function decide(percept) {
      const moves = U.MOVES.filter(m => config.actions[m]);
      const available = [...moves, ...(config.actions.SUCK ? ["SUCK"] : []), "NOOP"];
      const knownWall = (x, y) => {
        if (!U.inside(W, H, x, y)) return true;
        const key = U.key(x, y);
        if (config.memory) return sim.belief.get(key) === "wall";
        return percept.walls.includes(key) || (percept.bump && percept.bumpedInto === key);
      };
      if (percept.dirtHere && config.actions.SUCK) return {action: "SUCK", available, reason: "Condition–action rule: dirt in my cell → SUCK."};
      const note = percept.dirtHere ? "Dirt here, but there is no SUCK actuator. " : "";
      const targets = config.memory
        ? [...sim.belief.entries()].filter(([, v]) => v === "dirt").map(([k]) => k).filter(k => k !== U.key(sim.pos.x, sim.pos.y))
        : percept.dirt.filter(k => k !== U.key(sim.pos.x, sim.pos.y));
      if (targets.length && moves.length) {
        if (config.memory) {
          const goalSet = new Set(targets);
          const path = U.bfs({w: W, h: H, start: sim.pos, isGoal: (x, y) => goalSet.has(U.key(x, y)), blocked: knownWall, moves});
          if (path && path.length > 1) {
            const move = U.moveBetween(path[0], path[1]);
            const goal = path[path.length - 1];
            return {action: move, available, reason: `${note}Memory says dirt at (${goal.x},${goal.y}). BFS over my belief map: ${path.length - 1} step(s) → move ${U.DIRS[move].name}.`};
          }
        } else {
          const goal = targets.map(U.unkey).sort((a, b) => U.manhattan({x: a[0], y: a[1]}, sim.pos) - U.manhattan({x: b[0], y: b[1]}, sim.pos))[0];
          const options = moves.filter(m => {
            const t = moveTarget(sim.pos, m);
            return !knownWall(t.x, t.y) && U.manhattan(t, {x: goal[0], y: goal[1]}) < U.manhattan(sim.pos, {x: goal[0], y: goal[1]});
          });
          if (options.length) return {action: options[0], available, reason: `${note}Rule: dirt visible at (${goal[0]},${goal[1]}) → step ${U.DIRS[options[0]].name} toward it.`};
        }
      }
      if (!moves.length) return {action: "NOOP", available, reason: `${note}No movement actuators are enabled — the agent cannot change its position.`};
      if (config.memory) {
        // Frontier exploration: head for the nearest cell the sensors have never observed.
        const path = U.bfs({w: W, h: H, start: sim.pos, isGoal: (x, y) => !sim.belief.has(U.key(x, y)), blocked: knownWall, moves});
        if (path && path.length > 1) {
          const move = U.moveBetween(path[0], path[1]);
          const goal = path[path.length - 1];
          return {action: move, available, reason: `${note}No dirt remembered. Exploring the nearest unobserved cell (${goal.x},${goal.y}) → move ${U.DIRS[move].name}.`};
        }
        return {action: "NOOP", available, done: true, reason: `${note}Every reachable cell has been observed and no dirt is remembered → stop.`};
      }
      const ahead = moveTarget(sim.pos, sim.heading);
      if (config.actions[sim.heading] && !knownWall(ahead.x, ahead.y)) return {action: sim.heading, available, reason: `${note}Rule: nothing visible to clean and the way ${U.DIRS[sim.heading].name} looks clear → keep going.`};
      let dir = sim.heading;
      for (let i = 0; i < 4; i += 1) {
        dir = U.clockwise(dir);
        const t = moveTarget(sim.pos, dir);
        if (config.actions[dir] && !knownWall(t.x, t.y)) return {action: dir, available, reason: `${note}Rule: ${percept.bump ? "I just bumped" : "obstacle or edge ahead"} → turn clockwise and move ${U.DIRS[dir].name}.`};
      }
      return {action: "NOOP", available, reason: `${note}Every direction looks blocked → wait.`};
    }

    function step() {
      if (sim.done) return;
      const percept = perceive();
      sim.lastPercept = percept;
      if (config.memory) updateBelief(percept);
      sim.history.unshift(summarizePercept(percept));
      sim.history = sim.history.slice(0, 7);
      const decision = decide(percept);
      sim.lastDecision = decision;
      sim.bumpedInto = null;
      let result = "";
      const action = decision.action;
      if (action === "SUCK") {
        const key = U.key(sim.pos.x, sim.pos.y);
        if (sim.dirt.delete(key)) {
          sim.cleaned += 1;
          sim.score += 10;
          result = "cleaned this cell (+10)";
          if (config.memory) sim.belief.set(key, "free");
          burst(sim.pos);
        } else result = "nothing to clean";
        sim.score -= 1;
      } else if (U.DIRS[action]) {
        sim.heading = action;
        const t = moveTarget(sim.pos, action);
        if (blockedTruth(t.x, t.y)) {
          sim.bumps += 1;
          sim.score -= 6;
          sim.bumpedInto = U.key(t.x, t.y);
          const hiddenHit = layout.hidden.has(U.key(t.x, t.y));
          result = hiddenHit ? `COLLISION with a hidden obstacle at (${t.x},${t.y}) (−5)` : `bumped into ${U.inside(W, H, t.x, t.y) ? "a wall" : "the boundary"} (−5)`;
          agentToken.pulse("c2-bump");
          flash($("percept-panel"));
        } else {
          sim.pos = t;
          sim.visits.set(U.key(t.x, t.y), (sim.visits.get(U.key(t.x, t.y)) || 0) + 1);
          sim.score -= 1;
          result = `moved to (${t.x},${t.y})`;
        }
      } else {
        result = "no operation";
        if (decision.done) sim.done = true;
      }
      sim.t += 1;
      sim.log.unshift(`t=${sim.t} · ${action} · ${result}`);
      sim.log = sim.log.slice(0, 40);
      if (!sim.dirt.size) {
        sim.done = true;
        setStatus(`All dirt cleaned in ${sim.t} actions · score ${sim.score}`);
      } else if (sim.done) setStatus(`Agent stopped after ${sim.t} actions with ${sim.dirt.size} dirt left (it believes it is finished).`);
      else if (sim.t >= MAX_STEPS) {
        sim.done = true;
        setStatus(`Step limit reached · ${sim.dirt.size} dirt left · a sign of a design or sensing problem`);
      } else setStatus(`t=${sim.t} · ${action} · ${result}`);
      if (sim.done) stop();
      sim.lastPercept = perceive();
      render();
    }

    const summarizePercept = p =>
      `t=${p.t}: pos(${p.pos.x},${p.pos.y}) · dirt-here:${p.dirtHere ? "yes" : "no"} · bump:${p.bump ? "YES" : "no"} · walls:${p.walls.length} · dirt seen:${p.dirt.length}`;

    function burst(pos) {
      const [cx, cy] = view.center(pos.x, pos.y);
      const ring = U.svg("circle", {cx, cy, r: 6, class: "c2-burst"}, view.layers.fx);
      setTimeout(() => ring.remove(), 700);
    }

    function flash(node) {
      node.classList.remove("c2-flash");
      void node.offsetWidth;
      node.classList.add("c2-flash");
    }

    function render() {
      const believe = viewMode === "agent";
      for (let y = 0; y < H; y += 1) {
        for (let x = 0; x < W; x += 1) {
          const key = U.key(x, y);
          const rect = view.cells[y][x];
          let cls = "c2-cell";
          if (believe) {
            const b = config.memory ? sim.belief.get(key) : beliefFromPercept(key);
            cls += b === "wall" ? " wall" : b === "dirt" ? " dirt" : b === "free" ? " free" : " unknown";
          } else {
            if (layout.walls.has(key)) cls += " wall";
            else if (layout.hidden.has(key)) cls += " hidden";
            else if (sim.dirt.has(key)) cls += " dirt";
            if (sim.visits.get(key)) cls += " visited";
          }
          rect.setAttribute("class", cls);
          const m = mini.cells[y][x];
          const b = config.memory ? sim.belief.get(key) : beliefFromPercept(key);
          m.setAttribute("class", `c2-cell ${b || "unknown"}${sim.pos.x === x && sim.pos.y === y ? " here" : ""}`);
        }
      }
      const r = config.range;
      const size = view.size;
      const x0 = Math.max(0, sim.pos.x - r);
      const y0 = Math.max(0, sim.pos.y - r);
      const x1 = Math.min(W - 1, sim.pos.x + r);
      const y1 = Math.min(H - 1, sim.pos.y + r);
      sense.setAttribute("x", x0 * size + 1);
      sense.setAttribute("y", y0 * size + 1);
      sense.setAttribute("width", (x1 - x0 + 1) * size - 2);
      sense.setAttribute("height", (y1 - y0 + 1) * size - 2);
      const [cx, cy] = view.center(sim.pos.x, sim.pos.y);
      agentToken.place(cx, cy, U.headingAngle(sim.heading));

      const p = sim.lastPercept;
      $("percept").innerHTML = p
        ? `<b>Position</b> (${p.pos.x},${p.pos.y}) · <b>dirt here</b> ${p.dirtHere ? "yes" : "no"} · <b>bump</b> ${p.bump ? "<span class='c2-bad'>YES</span>" : "no"}<br>
           <b>Walls seen</b> ${p.walls.length ? p.walls.map(k => `(${k})`).join(" ") : "none"}<br>
           <b>Dirt seen</b> ${p.dirt.length ? p.dirt.map(k => `(${k})`).join(" ") : "none"}<br>
           <span class="c2-small">Hidden obstacles never appear in a percept.</span>`
        : "—";
      $("history").innerHTML = sim.history.length ? sim.history.map(h => `<li>${U.esc(h)}</li>`).join("") : "<li class='c2-small'>The percept sequence grows here as the agent acts.</li>";
      const beliefCounts = {wall: 0, dirt: 0, free: 0};
      for (const v of sim.belief.values()) beliefCounts[v] = (beliefCounts[v] || 0) + 1;
      $("state").innerHTML = config.memory
        ? `Remembered walls: <b>${beliefCounts.wall}</b><br>Remembered dirt: <b>${beliefCounts.dirt}</b><br>Cells known: <b>${sim.belief.size}</b>/64<br>Visited: <b>${sim.visits.size}</b><br>Heading: ${U.DIRS[sim.heading].arrow}`
        : `<b>No internal state.</b><br>The agent forgets everything except the current percept.<br>Heading: ${U.DIRS[sim.heading].arrow}`;
      const d = sim.lastDecision;
      const all = ["N", "E", "S", "W", "SUCK", "NOOP"];
      $("actions").innerHTML = all
        .map(a => {
          const enabled = a === "NOOP" || config.actions[a];
          const chosen = d && d.action === a;
          return `<span class="c2-chip${enabled ? "" : " off"}${chosen ? " chosen" : ""}">${U.DIRS[a] ? U.DIRS[a].arrow + " " + a : a}</span>`;
        })
        .join("");
      $("decision").innerHTML = d ? `<b>Selected:</b> ${d.action}<br><b>Reason:</b> ${U.esc(d.reason)}` : "Press <b>Step</b> to run one perceive → decide → act cycle.";
      $("score").innerHTML = `<b>${sim.score}</b> points · cleaned ${sim.cleaned}/${layout.dirt.size} · actions ${sim.t} · collisions <span class="${sim.bumps ? "c2-bad" : ""}">${sim.bumps}</span>`;
      $("log").innerHTML = sim.log.length ? sim.log.map(l => `<li>${U.esc(l)}</li>`).join("") : "<li class='c2-small'>No actions yet.</li>";
    }

    function beliefFromPercept(key) {
      const p = sim.lastPercept;
      if (!p) return undefined;
      const cell = p.cells.find(c => c.key === key);
      if (!cell) return undefined;
      return cell.wall ? "wall" : cell.dirt ? "dirt" : "free";
    }

    function paint(x, y, first) {
      if (ticker.running) return;
      const key = U.key(x, y);
      if (tool === "agent") {
        if (!first) return;
        layout.walls.delete(key);
        layout.hidden.delete(key);
        layout.agent = {x, y, heading: layout.agent.heading};
      } else {
        if (x === layout.agent.x && y === layout.agent.y) return;
        layout.walls.delete(key);
        layout.hidden.delete(key);
        layout.dirt.delete(key);
        if (tool === "wall") layout.walls.add(key);
        if (tool === "hidden") layout.hidden.add(key);
        if (tool === "dirt") layout.dirt.add(key);
      }
      resetRun();
      setStatus("World edited · run restarted from the new layout");
    }

    function setStatus(text) {
      $("status").textContent = text;
    }

    function stop() {
      ticker.stop();
      $("run").textContent = "▶ Run";
    }

    root.addEventListener("click", event => {
      const toolButton = event.target.closest("[data-tool]");
      if (toolButton) {
        tool = toolButton.dataset.tool;
        U.qa(root, "[data-tool]").forEach(b => b.classList.toggle("selected", b === toolButton));
      }
      const viewButton = event.target.closest("[data-view]");
      if (viewButton) {
        viewMode = viewButton.dataset.view;
        U.qa(root, "[data-view]").forEach(b => b.classList.toggle("selected", b === viewButton));
        root.classList.toggle("c2-agent-view", viewMode === "agent");
        render();
      }
    });
    $("preset").addEventListener("change", e => loadPreset(e.target.value));
    $("step").addEventListener("click", () => {
      stop();
      if (sim.done) resetRun();
      step();
    });
    $("reset").addEventListener("click", resetRun);
    $("run").addEventListener("click", () => {
      if (ticker.running) return stop();
      if (sim.done) resetRun();
      $("run").textContent = "Ⅱ Pause";
      ticker.start(step, Number($("speed").value));
    });
    $("speed").addEventListener("change", () => {
      if (ticker.running) ticker.start(step, Number($("speed").value));
    });
    $("range").addEventListener("input", e => {
      config.range = Number(e.target.value);
      $("range-out").textContent = `${config.range} cell${config.range === 1 ? "" : "s"}`;
      resetRun();
    });
    $("memory").addEventListener("change", e => {
      config.memory = e.target.checked;
      resetRun();
    });
    U.qa(root, "[data-act]").forEach(box =>
      box.addEventListener("change", () => {
        config.actions[box.dataset.act] = box.checked;
        resetRun();
      }),
    );

    loadPreset("trap");
    return () => {
      ticker.stop();
      view.destroy();
      mini.destroy();
    };
  };
})();
