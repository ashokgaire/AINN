/* Simulation 5 — Learning agent: learn through experience (2.5).
   A Q-learning agent explores a maze. The four classical learning-agent components are highlighted
   as each step runs: performance element, critic, learning element and problem generator. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const MAZES = {
    simple: {name: "Simple 5 × 5", rows: ["S....", ".#.#.", ".#...", "...#.", ".#..G"]},
    medium: {name: "Medium 7 × 7", rows: ["S..#...", ".#.#.#.", ".#...#.", ".####..", ".....#.", "##.#.#.", "...#..G"]},
    complex: {name: "Complex 9 × 9", rows: ["S.#......", "..#.###.#", ".##...#..", "....#.#.#", "###.#...#", "....###..", ".##...#.#", ".#..#.#..", "...##...G"]},
  };

  Ch2.learning = function (root) {
    root.innerHTML = `
      <div class="c2-cols">
        <div>
          <div class="c2-toolbar">
            <label class="c2-field c2-inline">Maze <select data-l="maze">${Object.entries(MAZES).map(([k, m]) => `<option value="${k}"${k === "medium" ? " selected" : ""}>${m.name}</option>`).join("")}</select></label>
            <span class="c2-seg" role="group" aria-label="Overlay"><span class="c2-seg-label">Show:</span>
              <button type="button" data-overlay="policy" class="selected">policy arrows</button><button type="button" data-overlay="value">value heat</button><button type="button" data-overlay="visits">visited cells</button></span>
          </div>
          <div class="c2-grid-host" data-l="grid"></div>
          <div class="c2-toolbar">
            <button type="button" class="button-primary" data-l="watch">▶ Watch one episode</button>
            <button type="button" data-l="train10">Train ×10</button>
            <button type="button" data-l="train100">Train ×100</button>
            <button type="button" data-l="greedy">Show learned route</button>
            <button type="button" data-l="reset">Reset learning</button>
            <label class="c2-field c2-inline">Speed <select data-l="speed"><option value="260">Slow</option><option value="110" selected>Normal</option><option value="30">Fast</option></select></label>
          </div>
          <div class="c2-status" data-l="status"></div>
        </div>
        <div class="c2-stack">
          <section class="c2-panel"><h4>Learning-agent components (live)</h4>
            <div class="c2-learn-loop">
              <div class="c2-comp" data-comp="pg"><small>PROBLEM GENERATOR</small><b>ε-exploration</b><span data-l="pg">—</span></div>
              <div class="c2-comp" data-comp="pe"><small>PERFORMANCE ELEMENT</small><b>chooses action</b><span data-l="pe">—</span></div>
              <div class="c2-comp" data-comp="env"><small>ENVIRONMENT</small><b>new state</b><span data-l="env">—</span></div>
              <div class="c2-comp" data-comp="critic"><small>CRITIC</small><b>reward from standard</b><span data-l="critic">—</span></div>
              <div class="c2-comp" data-comp="le"><small>LEARNING ELEMENT</small><b>updates Q</b><span data-l="le">—</span></div>
            </div>
            <div class="c2-formula" data-l="formula">Q(s,a) ← Q(s,a) + α [ r + γ · max<sub>a′</sub> Q(s′,a′) − Q(s,a) ]</div>
            <p class="c2-small">With γ = 0 this becomes the simplified update Q(s,a) ← Q(s,a) + α[r − Q(s,a)]. Q-learning is one way to build a learning element; the learning-agent architecture is broader than reinforcement learning.</p>
          </section>
          <section class="c2-panel"><h4>Parameters</h4>
            <label class="c2-slider">Learning rate α<input type="range" min="0.05" max="1" step="0.05" value="0.5" data-p="alpha"><output></output></label>
            <label class="c2-slider">Discount γ<input type="range" min="0" max="0.99" step="0.01" value="0.9" data-p="gamma"><output></output></label>
            <label class="c2-slider">Exploration ε<input type="range" min="0" max="0.5" step="0.05" value="0.2" data-p="epsilon"><output></output></label>
            <label class="c2-slider">Goal reward<input type="range" min="5" max="50" step="5" value="20" data-p="goal"><output></output></label>
            <label class="c2-slider">Bump penalty<input type="range" min="-10" max="0" step="1" value="-5" data-p="bump"><output></output></label>
            <label class="c2-slider">Step penalty<input type="range" min="-2" max="0" step="0.1" value="-1" data-p="step"><output></output></label>
          </section>
        </div>
      </div>
      <div class="c2-cols c2-cols-3">
        <section class="c2-panel"><h4>Reward per episode</h4><svg class="c2-chart c2-chart-small" data-l="reward-chart"></svg></section>
        <section class="c2-panel"><h4>Steps per episode</h4><svg class="c2-chart c2-chart-small" data-l="steps-chart"></svg></section>
        <section class="c2-panel"><h4>Before vs after learning (greedy run)</h4><div data-l="compare" class="c2-compare"></div></section>
      </div>
      <details class="c2-experiments"><summary>Try these experiments</summary><ol>
        <li>Set ε = 0 and reset. Train ×100. Does the agent always find the goal? Why is exploration needed?</li>
        <li>Set the step penalty to 0. Does the learned route get longer or stay short? Which parameter makes shorter routes better?</li>
        <li>Set γ = 0. Train again: can the agent learn a route when only the final step is rewarded?</li>
        <li>Set α = 1 vs α = 0.1: which learns faster, and which is steadier?</li>
      </ol></details>`;

    const $ = name => U.q(root, `[data-l="${name}"]`);
    const params = {alpha: 0.5, gamma: 0.9, epsilon: 0.2, goal: 20, bump: -5, step: -1};
    const ticker = U.ticker();
    let maze;
    let view;
    let token;
    let routeLine;
    let Q;
    let visits;
    let rewards;
    let stepsHistory;
    let before;
    let overlay = "policy";
    let watch = null;
    const rand = U.rng(12345);

    function loadMaze(key) {
      stopWatch();
      const rows = MAZES[key].rows;
      maze = {w: rows[0].length, h: rows.length, walls: new Set(), start: null, goal: null};
      rows.forEach((row, y) =>
        [...row].forEach((ch, x) => {
          if (ch === "#") maze.walls.add(U.key(x, y));
          if (ch === "S") maze.start = {x, y};
          if (ch === "G") maze.goal = {x, y};
        }),
      );
      maze.cap = maze.w * maze.h * 4;
      if (view) view.destroy();
      const size = Math.floor(420 / Math.max(maze.w, maze.h));
      view = U.gridView($("grid"), {w: maze.w, h: maze.h, size, label: "Maze for the learning agent"});
      routeLine = U.svg("polyline", {class: "c2-plan-line", fill: "none", stroke: "#c98a06"}, view.layers.overlay);
      token = U.token(view.layers.tokens, {color: "#c98a06", letter: "L", radius: Math.max(8, size * 0.28)});
      resetLearning();
    }

    function resetLearning() {
      stopWatch();
      Q = new Map();
      visits = new Map();
      rewards = [];
      stepsHistory = [];
      before = greedyRun();
      routeLine.setAttribute("points", "");
      placeToken(maze.start);
      $("status").textContent = "No experience yet: every Q-value is 0, so the agent's choices are random.";
      render();
    }

    const sKey = s => U.key(s.x, s.y);
    const row = s => {
      const k = sKey(s);
      if (!Q.has(k)) Q.set(k, [0, 0, 0, 0]);
      return Q.get(k);
    };
    const argmaxRandom = values => {
      const best = Math.max(...values);
      const ties = values.map((v, i) => (v === best ? i : -1)).filter(i => i >= 0);
      return ties[Math.floor(rand() * ties.length)];
    };

    function envStep(s, a) {
      const nx = s.x + U.DIRS[U.MOVES[a]].dx;
      const ny = s.y + U.DIRS[U.MOVES[a]].dy;
      if (!U.inside(maze.w, maze.h, nx, ny) || maze.walls.has(U.key(nx, ny))) return {next: {...s}, reward: params.step + params.bump, done: false, bump: true};
      const next = {x: nx, y: ny};
      const done = nx === maze.goal.x && ny === maze.goal.y;
      return {next, reward: params.step + (done ? params.goal : 0), done, bump: false};
    }

    /* One full learning-agent cycle. Returns a record for the visualization. */
    function learnStep(s) {
      const explore = rand() < params.epsilon;
      const q = row(s);
      const a = explore ? Math.floor(rand() * 4) : argmaxRandom(q);
      const result = envStep(s, a);
      const nextMax = result.done ? 0 : Math.max(...row(result.next));
      const old = q[a];
      const target = result.reward + params.gamma * nextMax;
      q[a] = old + params.alpha * (target - old);
      visits.set(sKey(result.next), (visits.get(sKey(result.next)) || 0) + 1);
      return {s, a, explore, ...result, old, nextMax, target, updated: q[a]};
    }

    function runEpisode() {
      let s = {...maze.start};
      let total = 0;
      let steps = 0;
      let done = false;
      visits.set(sKey(s), (visits.get(sKey(s)) || 0) + 1);
      while (!done && steps < maze.cap) {
        const r = learnStep(s);
        total += r.reward;
        steps += 1;
        s = r.next;
        done = r.done;
      }
      rewards.push(total);
      stepsHistory.push(steps);
      return {total, steps, done};
    }

    function greedyRun() {
      let s = {...maze.start};
      let total = 0;
      const path = [s];
      for (let steps = 0; steps < maze.cap; steps += 1) {
        const q = Q.get(sKey(s)) || [0, 0, 0, 0];
        const r = envStep(s, argmaxRandom(q));
        total += r.reward;
        s = r.next;
        path.push(s);
        if (r.done) return {reached: true, steps: steps + 1, total, path};
      }
      return {reached: false, steps: maze.cap, total, path};
    }

    function placeToken(s) {
      const [cx, cy] = view.center(s.x, s.y);
      token.place(cx, cy);
    }

    function render() {
      U.clear(view.layers.heat);
      U.clear(view.layers.marks);
      const values = [];
      for (let y = 0; y < maze.h; y += 1) {
        for (let x = 0; x < maze.w; x += 1) {
          const k = U.key(x, y);
          view.cells[y][x].setAttribute("class", `c2-cell${maze.walls.has(k) ? " wall" : ""}`);
          if (Q.has(k)) values.push(Math.max(...Q.get(k)));
        }
      }
      const vmax = Math.max(1e-6, ...values.map(Math.abs));
      const maxVisits = Math.max(1, ...visits.values());
      const size = view.size;
      for (let y = 0; y < maze.h; y += 1) {
        for (let x = 0; x < maze.w; x += 1) {
          const k = U.key(x, y);
          if (maze.walls.has(k)) continue;
          const [cx, cy] = view.center(x, y);
          if (overlay === "value" && Q.has(k)) {
            const v = Math.max(...Q.get(k)) / vmax;
            U.svg("rect", {x: x * size + 2, y: y * size + 2, width: size - 4, height: size - 4, rx: 5, fill: v >= 0 ? "#0f9d76" : "#e4572e", opacity: Math.min(0.75, Math.abs(v) * 0.75 + 0.05)}, view.layers.heat);
          }
          if (overlay === "visits" && visits.has(k)) {
            U.svg("rect", {x: x * size + 2, y: y * size + 2, width: size - 4, height: size - 4, rx: 5, fill: "#566be0", opacity: 0.08 + 0.62 * Math.sqrt(visits.get(k) / maxVisits)}, view.layers.heat);
          }
          if (overlay === "policy" && Q.has(k) && !Q.get(k).every(v => v === 0) && !(x === maze.goal.x && y === maze.goal.y)) {
            const q = Q.get(k);
            U.svg("text", {x: cx, y: cy, class: "c2-policy-arrow big", "text-anchor": "middle", dy: "0.35em"}, view.layers.heat).textContent = U.DIRS[U.MOVES[q.indexOf(Math.max(...q))]].arrow;
          }
        }
      }
      U.mark(view.layers.marks, "start", ...view.center(maze.start.x, maze.start.y));
      U.mark(view.layers.marks, "goal", ...view.center(maze.goal.x, maze.goal.y));
      U.lineChart($("reward-chart"), {series: [{values: rewards, color: "#c98a0655", width: 1}, {values: U.movingAverage(rewards, 10), color: "#c98a06", width: 2.5}], width: 300, height: 130, xLabel: "episode", yLabel: "total reward"});
      U.lineChart($("steps-chart"), {series: [{values: stepsHistory, color: "#566be055", width: 1}, {values: U.movingAverage(stepsHistory, 10), color: "#566be0", width: 2.5}], width: 300, height: 130, xLabel: "episode", yLabel: "steps", yZero: true});
      const after = greedyRun();
      const shortest = U.bfs({w: maze.w, h: maze.h, start: maze.start, isGoal: (x, y) => x === maze.goal.x && y === maze.goal.y, blocked: (x, y) => maze.walls.has(U.key(x, y))});
      const cell = r => (r.reached ? `<b class="c2-good">reached ★</b> in ${r.steps} steps` : `<b class="c2-bad">did not reach ★</b> in ${r.steps} steps`);
      $("compare").innerHTML = `<p><b>Before</b> (0 episodes): ${cell(before)} · reward ${U.fmt(before.total, 1)}</p>
        <p><b>Now</b> (${rewards.length} episodes): ${cell(after)} · reward ${U.fmt(after.total, 1)}</p>
        <p class="c2-small">Shortest possible route: ${shortest ? shortest.length - 1 : "—"} steps. Learned Q-values cover ${Q.size} of ${maze.w * maze.h - maze.walls.size} cells.</p>`;
    }

    function setActive(comp) {
      U.qa(root, "[data-comp]").forEach(c => c.classList.toggle("active", c.dataset.comp === comp));
    }

    /* Watch mode: one learning-agent cycle is shown in four phases. */
    function startWatch() {
      if (watch) return stopWatch();
      routeLine.setAttribute("points", "");
      watch = {s: {...maze.start}, phase: 0, total: 0, steps: 0, record: null};
      visits.set(sKey(watch.s), (visits.get(sKey(watch.s)) || 0) + 1);
      placeToken(watch.s);
      $("watch").textContent = "Ⅱ Stop";
      ticker.start(watchTick, Number($("speed").value));
    }
    function watchTick() {
      const w = watch;
      if (!w) return;
      if (w.phase === 0) {
        w.record = learnStepPreview(w.s);
        setActive(w.record.explore ? "pg" : "pe");
        $("pg").textContent = w.record.explore ? `explore! random ${U.MOVES[w.record.a]}` : `exploit (ε = ${params.epsilon})`;
        $("pe").textContent = `in (${w.s.x},${w.s.y}) choose ${U.MOVES[w.record.a]}`;
      } else if (w.phase === 1) {
        setActive("env");
        placeToken(w.record.next);
        if (w.record.bump) token.pulse("c2-bump");
        $("env").textContent = w.record.bump ? "bumped a wall" : `moved to (${w.record.next.x},${w.record.next.y})`;
      } else if (w.phase === 2) {
        setActive("critic");
        $("critic").textContent = `r = ${U.fmt(w.record.reward, 1)}${w.record.done ? " (goal!)" : w.record.bump ? " (bump)" : ""}`;
      } else {
        setActive("le");
        const r = commitPreview(w.record);
        $("le").textContent = `Q ${U.fmt(r.old, 2)} → ${U.fmt(r.updated, 2)}`;
        $("formula").innerHTML = `Q((${r.s.x},${r.s.y}),${U.MOVES[r.a]}) ← ${U.fmt(r.old, 2)} + ${params.alpha} × [ ${U.fmt(r.reward, 1)} + ${params.gamma} × ${U.fmt(r.nextMax, 2)} − ${U.fmt(r.old, 2)} ] = <b>${U.fmt(r.updated, 2)}</b>`;
        w.total += r.reward;
        w.steps += 1;
        w.s = r.next;
        render();
        $("status").textContent = `Episode ${rewards.length + 1} · step ${w.steps} · reward so far ${U.fmt(w.total, 1)}`;
        if (r.done || w.steps >= maze.cap) {
          rewards.push(w.total);
          stepsHistory.push(w.steps);
          $("status").textContent = r.done ? `Episode finished: reached the goal in ${w.steps} steps (reward ${U.fmt(w.total, 1)}).` : `Episode cut off after ${w.steps} steps.`;
          stopWatch();
          render();
          return;
        }
      }
      w.phase = (w.phase + 1) % 4;
    }
    /* Split learnStep so the update can be displayed after the move and the reward. */
    function learnStepPreview(s) {
      const explore = rand() < params.epsilon;
      const a = explore ? Math.floor(rand() * 4) : argmaxRandom(row(s));
      return {s, a, explore, ...envStep(s, a)};
    }
    function commitPreview(r) {
      const q = row(r.s);
      const nextMax = r.done ? 0 : Math.max(...row(r.next));
      const old = q[r.a];
      q[r.a] = old + params.alpha * (r.reward + params.gamma * nextMax - old);
      visits.set(sKey(r.next), (visits.get(sKey(r.next)) || 0) + 1);
      return {...r, old, nextMax, updated: q[r.a]};
    }
    function stopWatch() {
      ticker.stop();
      watch = null;
      setActive(null);
      const button = $("watch");
      if (button) button.textContent = "▶ Watch one episode";
    }

    function train(n) {
      stopWatch();
      let reached = 0;
      for (let i = 0; i < n; i += 1) if (runEpisode().done) reached += 1;
      routeLine.setAttribute("points", "");
      placeToken(maze.start);
      $("status").textContent = `Trained ${n} more episodes: the goal was reached in ${reached} of them. Total experience: ${rewards.length} episodes.`;
      render();
    }

    function showGreedy() {
      stopWatch();
      const r = greedyRun();
      const path = r.path.slice(0, 200);
      routeLine.setAttribute("points", path.map(s => view.center(s.x, s.y).join(",")).join(" "));
      placeToken(path[path.length - 1]);
      $("status").textContent = r.reached ? `Learned route: ${r.steps} steps to the goal (exploration off).` : `With exploration off, the current policy does not reach the goal within ${maze.cap} steps. Train more.`;
    }

    root.addEventListener("click", event => {
      const o = event.target.closest("[data-overlay]");
      if (o) {
        overlay = o.dataset.overlay;
        U.qa(root, "[data-overlay]").forEach(b => b.classList.toggle("selected", b === o));
        render();
      }
    });
    U.qa(root, "[data-p]").forEach(input => {
      const out = input.parentElement.querySelector("output");
      const show = () => (out.textContent = input.value);
      show();
      input.addEventListener("input", () => {
        params[input.dataset.p] = Number(input.value);
        show();
      });
    });
    $("maze").addEventListener("change", e => loadMaze(e.target.value));
    $("watch").addEventListener("click", startWatch);
    $("train10").addEventListener("click", () => train(10));
    $("train100").addEventListener("click", () => train(100));
    $("greedy").addEventListener("click", showGreedy);
    $("reset").addEventListener("click", resetLearning);
    $("speed").addEventListener("change", () => {
      if (watch) ticker.start(watchTick, Number($("speed").value));
    });

    loadMaze("medium");
    return () => {
      ticker.stop();
      if (view) view.destroy();
    };
  };
})();
