/* Search on the campus, one square at a time: BFS, DFS, iterative deepening, lowest cost first, greedy and A*.
   Iterative deepening (ids) runs depth-limited DFS with limit 0, 1, 2, ... and starts again from S in every round.
   In a round it remembers the smallest depth at which it reached each square, so that a round stays small on a grid.
   The order of the directions (N, E, S, W) and the rule for equal numbers are the same as in the Python code of the notebooks. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const WATER = 5; // price of a square with water, all others cost 1
  const ALL = {
    bfs: {name: "BFS", long: "Breadth-first", colour: "#2f7fd6", box: "Queue", rule: "The <b>oldest</b> square leaves first."},
    dfs: {name: "DFS", long: "Depth-first", colour: "#8e5bd8", box: "Stack", rule: "The <b>newest</b> square leaves first."},
    ids: {name: "IDS", long: "Iterative deepening", colour: "#d6336c", box: "Stack", rule: "Depth-first, but <b>never deeper than the limit</b>. Then forget everything and start again with limit + 1."},
    cost: {name: "Lowest cost", long: "Uniform-cost", colour: "#c98a06", box: "Priority queue", rule: "The square with the lowest <b>g</b> leaves first.", heap: true, p: g => g},
    greedy: {name: "Greedy", long: "Greedy best-first", colour: "#e4572e", box: "Priority queue", rule: "The square with the lowest <b>h</b> leaves first.", heap: true, p: (g, h) => h},
    astar: {name: "A*", long: "A star", colour: "#0f9d76", box: "Priority queue", rule: "The square with the lowest <b>g + h</b> leaves first.", heap: true, p: (g, h) => g + h},
  };

  Ch2.search = function (root) {
    const cfg = U.config(root);
    const names = cfg.algorithms;
    const prices = Boolean(cfg.prices);
    const host = document.createElement("div");
    host.innerHTML = `<div data-s="guide"></div>
      <div class="c2-cols">
        <div>
          <div class="c2-toolbar" role="group" aria-label="Algorithm">${names.map(a => `<button type="button" data-alg="${a}" style="--agent:${ALL[a].colour}" class="s-alg"><b>${ALL[a].name}</b></button>`).join("")}<span class="c2-small" style="margin:0" data-s="rule"></span></div>
          <div class="c2-toolbar"><button type="button" class="button-primary" data-do="run">▶ Run</button><button type="button" data-do="step">Step</button><button type="button" data-do="round" hidden>⏭ Finish this round</button><button type="button" data-do="reset">Reset</button>
            <label class="c2-field c2-inline">Speed <select data-s="speed"><option value="420">Slow</option><option value="110" selected>Normal</option><option value="14">Fast</option></select></label>
            <label class="c2-check"><input type="checkbox" data-s="mine"> I am the algorithm</label></div>
          <div class="c2-grid-host" data-s="grid"></div>
          <div class="c2-legend"><span><i class="c2-sw" style="background:#f4c86a"></i>frontier: known, not visited yet</span><span><i class="c2-sw" style="background:#8fcfcb"></i>visited, with its number</span>${prices ? `<span><i class="c2-sw" style="background:#4b9fc9"></i>water: this square costs ${WATER}, all others 1</span>` : ""}</div>
          <div class="c2-toolbar" data-s="tools"><label class="c2-field c2-inline">Campus <select data-s="maps">${Object.keys(cfg.maps).map(m => `<option>${m}</option>`).join("")}</select></label>
            <span class="c2-seg" role="group" aria-label="Paint">${[["#", "Wall"], ...(prices ? [["~", "Water"]] : []), [".", "Free"], ["S", "Start"], ["G", "Goal"]].map(([s, n], i) => `<button type="button" data-paint="${s}" class="${i ? "" : "selected"}">${n}</button>`).join("")}</span><button type="button" data-do="copy">Map for Python</button></div>
          <textarea class="lg-manual" rows="10" data-s="text" hidden readonly aria-label="The map as text"></textarea>
        </div>
        <div class="c2-stack">
          <section class="c2-panel"><h4 data-s="box">Frontier</h4><div class="s-chips" data-s="chips"></div><div data-s="rounds" class="s-rounds" hidden></div></section>
          <section class="c2-panel"><h4>The last step</h4><div data-s="log" style="min-height:66px"></div></section>
          ${names.some(a => a === "astar") ? `<section class="c2-panel"><h4>The estimate h</h4><label class="c2-slider">h × <input type="range" min="0" max="5" step="0.5" value="1" data-s="factor"><output data-s="factor-out">1</output></label><p class="c2-small">h is the distance to the goal without walls. Multiply it to make the robot too careful or too hopeful.</p></section>` : ""}
          <section class="c2-panel"><h4>Results on this campus</h4><div class="c2-table-wrap"><table class="c2-table"><thead><tr><th>Search</th><th>Steps</th>${prices ? "<th>Cost</th>" : ""}<th>Visited</th><th>Largest frontier</th></tr></thead><tbody data-s="results"></tbody></table></div></section>
        </div>
      </div>`;
    root.appendChild(host);
    const $ = n => U.q(host, `[data-s="${n}"]`);
    const clock = U.ticker();
    let grid, w, h, start, goal, view, run, token, alg = names[0], tool = "#", factor = 1, results = {}, score = [0, 0];

    const load = text => {
      const rows = text.trim().split("\n");
      grid = rows.map(r => r.split(""));
      w = rows[0].length;
      h = rows.length;
      grid.forEach((row, y) => row.forEach((c, x) => {
        if (c === "S") start = {x, y};
        if (c === "G") goal = {x, y};
      }));
      results = {};
      view?.destroy();
      view = U.gridView($("grid"), {w, h, size: 44, onPaint: paint, label: "Campus with the squares that the search has visited"});
      reset();
    };
    const text = () => grid.map(r => r.join("")).join("\n");
    const at = (x, y) => grid[y][x];
    const price = c => (at(c.x, c.y) === "~" ? WATER : 1);
    const guess = c => factor * U.manhattan(c, goal);
    const key = c => U.key(c.x, c.y);

    function reset() {
      clock.stop();
      score = [0, 0];
      const far = guess(start);
      run = {frontier: [{...start, g: 0, h: far, d: 0, p: ALL[alg].heap ? ALL[alg].p(0, far) : 0}], before: new Map([[key(start), null]]), g: new Map([[key(start), 0]]), visited: [], done: new Set(), path: null, over: false, largest: 1,
        limit: 0, depth: new Map([[key(start), 0]]), cut: false, total: 0, rounds: []};
      draw(alg === "ids" ? "Round 1 with <b>limit 0</b>: the robot may look only at S itself. Only the start is on the stack." : "Nothing is visited yet. Only the start is known.");
    }
    /* The square that this algorithm takes next. */
    const next = () => {
      const f = run.frontier;
      if (!f.length) return -1;
      if (alg === "bfs") return 0;
      if (alg === "dfs" || alg === "ids") return f.length - 1;
      let best = 0;
      f.forEach((c, i) => {
        const b = f[best];
        if (c.p < b.p || (c.p === b.p && (c.x < b.x || (c.x === b.x && c.y < b.y)))) best = i;
      });
      return best;
    };
    function step(index = next()) {
      if (run.over) return;
      if (alg === "ids") return stepIds(index);
      const a = ALL[alg];
      const here = run.frontier.splice(index, 1)[0];
      run.done.add(key(here));
      run.visited.push(here);
      run.frontier = run.frontier.filter(c => !run.done.has(key(c)));
      if (here.x === goal.x && here.y === goal.y) return end(true);
      const fresh = [];
      for (const d of U.MOVES) {
        const there = {x: here.x + U.DIRS[d].dx, y: here.y + U.DIRS[d].dy};
        if (!U.inside(w, h, there.x, there.y) || at(there.x, there.y) === "#") continue;
        const k = key(there);
        const g = run.g.get(key(here)) + price(there);
        if (a.heap ? run.g.has(k) && g >= run.g.get(k) : run.before.has(k)) continue;
        run.g.set(k, g);
        run.before.set(k, key(here));
        if (run.done.has(k)) continue;
        if (a.heap) run.frontier = run.frontier.filter(c => key(c) !== k);
        run.frontier.push({...there, g, h: guess(there), p: a.heap ? a.p(g, guess(there)) : 0});
        fresh.push(`(${there.x}, ${there.y})`);
      }
      run.largest = Math.max(run.largest, run.frontier.length);
      if (!run.frontier.length) return end(false, here);
      draw(`Visited <b>(${here.x}, ${here.y})</b>, number ${run.visited.length}. ${fresh.length ? `New in the frontier: ${fresh.join(", ")}.` : "No new neighbour. The search goes on with another square of the frontier."}`);
    }
    /* One visit of iterative deepening. When the stack is empty, the round ends: cutoff -> next limit, else no way. */
    function stepIds(index) {
      const here = run.frontier.splice(index, 1)[0];
      run.visited.push(here);
      run.total += 1;
      if (here.x === goal.x && here.y === goal.y) {
        run.rounds.push({limit: run.limit, visits: run.visited.length});
        return end(true);
      }
      const fresh = [];
      let atLimit = false;
      for (const d of U.MOVES) {
        const there = {x: here.x + U.DIRS[d].dx, y: here.y + U.DIRS[d].dy};
        if (!U.inside(w, h, there.x, there.y) || at(there.x, there.y) === "#") continue;
        const k = key(there), nd = here.d + 1;
        if (run.depth.has(k) && run.depth.get(k) <= nd) continue;
        if (here.d >= run.limit) { atLimit = true; continue; }
        run.depth.set(k, nd);
        run.before.set(k, key(here));
        run.frontier = run.frontier.filter(c => key(c) !== k);
        run.frontier.push({...there, d: nd, g: nd, h: guess(there), p: 0});
        fresh.push(`(${there.x}, ${there.y})`);
      }
      if (atLimit) run.cut = true;
      run.largest = Math.max(run.largest, run.frontier.length);
      const said = `Visited <b>(${here.x}, ${here.y})</b> at depth ${here.d}. ` + (atLimit
        ? `This is the <b>limit ${run.limit}</b>: its neighbours are not added. This is a <b>cutoff</b>.`
        : fresh.length ? `Pushed on the stack: ${fresh.join(", ")}.` : "No new neighbour.");
      if (run.frontier.length) return draw(said);
      run.rounds.push({limit: run.limit, visits: run.visited.length});
      if (!run.cut) return end(false);
      const old = run.limit;
      run.limit += 1;
      run.cut = false;
      run.visited = [];
      run.depth = new Map([[key(start), 0]]);
      run.before = new Map([[key(start), null]]);
      run.frontier = [{...start, g: 0, h: guess(start), d: 0, p: 0}];
      draw(`${said}<br><b>Round with limit ${old} is over</b>: the stack is empty and the limit cut the search off. Forget all marks and <b>start again at S with limit ${run.limit}</b>.`);
    }
    function end(found) {
      run.over = true;
      clock.stop();
      const steps = [];
      if (found) for (let k = key(goal); k; k = run.before.get(k)) steps.unshift(U.unkey(k));
      run.path = steps;
      const cost = steps.slice(1).reduce((s, [x, y]) => s + price({x, y}), 0);
      const label = alg === "astar" && factor !== 1 ? `A* with h × ${factor}` : ALL[alg].name;
      const visits = alg === "ids" ? run.total : run.visited.length;
      results[label] = {colour: ALL[alg].colour, steps: found ? steps.length - 1 : "no way", cost: found ? cost : "–", visited: visits, largest: run.largest};
      draw(found ? `The goal is found after <b>${visits}</b> visited squares${alg === "ids" ? ` in ${run.rounds.length} rounds (limit 0 to ${run.limit})` : ""}. The way has <b>${steps.length - 1}</b> steps${prices ? ` and costs <b>${cost}</b>` : ""}. The robot drives.` : `The frontier is empty after <b>${visits}</b> squares. So there is <b>no way</b> to the goal.`);
      const need = guide.now?.need || [];
      if (need.every(n => results[n])) guide.finish();
    }
    function draw(message) {
      const heap = ALL[alg].heap;
      const {heat, marks, trails, tokens} = view.layers;
      [heat, marks, trails, tokens].forEach(U.clear);
      for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) {
        view.cells[y][x].classList.toggle("wall", at(x, y) === "#");
        view.cells[y][x].classList.toggle("hazard", at(x, y) === "~");
      }
      const square = (c, fill, opacity) => U.svg("rect", {x: c.x * 44 + 2, y: c.y * 44 + 2, width: 40, height: 40, rx: 7, fill, opacity}, heat);
      const write = (c, value, dx, dy, size, fill, anchor = "middle") => {
        U.svg("text", {x: c.x * 44 + dx, y: c.y * 44 + dy, "font-size": size, "font-weight": 800, "text-anchor": anchor, fill, "paint-order": "stroke", stroke: "#ffffffcc", "stroke-width": 2.5}, heat).textContent = value;
      };
      const round = v => (Number.isInteger(v) ? v : v.toFixed(1));
      U.mark(marks, "start", ...view.center(start.x, start.y));
      run.visited.forEach((c, i) => {
        square(c, "#3fb1ab", 0.34 + 0.3 * (i / Math.max(1, run.visited.length)));
        write(c, i + 1, 22, 27, 13, "#0b5256");
      });
      const chosen = run.over ? -1 : next();
      if (alg === "ids") {
        run.depth.forEach((d, k) => {
          if (d !== run.limit) return;
          const [x, y] = U.unkey(k);
          U.svg("rect", {x: x * 44 + 3, y: y * 44 + 3, width: 38, height: 38, rx: 7, fill: "none", stroke: "#d6336c", "stroke-width": 2.5, "stroke-dasharray": "5 3"}, heat);
        });
      }
      run.frontier.forEach((c, i) => {
        square(c, "#f2b632", i === chosen && !$("mine").checked ? 0.95 : 0.6);
        if (alg === "ids") write(c, `d${c.d}`, 22, 28, 12, "#5a3c00");
        if (heap) {
          write(c, round(c.p), 22, 28, 15, "#5a3c00");
          if (alg === "astar") write(c, `${round(c.g)}+${round(c.h)}`, 22, 40, 9.5, "#5a3c00");
        }
      });
      U.mark(marks, "goal", ...view.center(goal.x, goal.y));
      const colour = ALL[alg].colour;
      if (run.path?.length) {
        U.svg("polyline", {points: run.path.map(([x, y]) => view.center(x, y).join(",")).join(" "), fill: "none", stroke: colour, "stroke-width": 6, "stroke-linejoin": "round", "stroke-linecap": "round", opacity: 0.85}, trails);
      }
      token = U.token(tokens, {color: colour, letter: "", radius: 12});
      token.place(...view.center(start.x, start.y), 0);
      if (run.path?.length) {
        const line = run.path.map(([x, y]) => view.center(x, y));
        const wait = U.reducedMotion() ? 0 : Math.min(160, 2600 / line.length);
        const mine = token;
        line.forEach((p, i) => setTimeout(() => mine.place(...p), 300 + i * wait));
      }
      $("log").innerHTML = message;
      $("rule").innerHTML = ALL[alg].rule;
      $("box").textContent = `${ALL[alg].box}: the frontier (${run.frontier.length})` + (alg === "ids" ? ` · limit ${run.limit}` : "");
      $("rounds").hidden = alg !== "ids";
      if (alg === "ids") {
        const parts = run.rounds.map(r => `<span>limit ${r.limit}: <b>${r.visits}</b></span>`);
        if (!run.over) parts.push(`<span class="now">limit ${run.limit}: <b>${run.visited.length}</b> so far</span>`);
        $("rounds").innerHTML = `<p>Visits per round <small>(each round starts again at S)</small></p>${parts.join("")}<p>Total: <b>${run.total}</b> visits. <span style="color:#d6336c">Dashed squares</span> are at depth = limit: the search stops there.</p>`;
      }
      const order = run.frontier.map((c, i) => ({c, i}));
      if (heap) order.sort((a, b) => a.c.p - b.c.p || a.c.x - b.c.x || a.c.y - b.c.y);
      if (alg === "dfs") order.reverse();
      const hide = $("mine").checked;
      $("chips").innerHTML = order.slice(0, 18).map(({c}, n) => `<span class="s-chip ${n || hide ? "" : "first"}">${c.x}, ${c.y}${heap ? ` <b>${round(c.p)}</b>` : alg === "ids" ? ` <b>d${c.d}</b>` : ""}</span>`).join("") + (order.length > 18 ? `<span class="c2-small" style="margin:0">and ${order.length - 18} more</span>` : "") || "<span class='c2-small' style='margin:0'>empty</span>";
      if (!hide && order.length) $("chips").insertAdjacentHTML("afterbegin", "<span class='c2-small' style='margin:0 2px 0 0'>next</span>");
      $("results").innerHTML = Object.entries(results).map(([n, r]) => `<tr><td><i class="c2-dot" style="background:${r.colour}"></i>${n}</td><td>${r.steps}</td>${prices ? `<td><b>${r.cost}</b></td>` : ""}<td>${r.visited}</td><td>${r.largest}</td></tr>`).join("") || `<tr><td colspan="5">No search is finished yet.</td></tr>`;
      U.qa(host, "[data-alg]").forEach(b => b.classList.toggle("selected", b.dataset.alg === alg));
      U.q(host, '[data-do="round"]').hidden = alg !== "ids";
      U.q(host, '[data-do="run"]').textContent = clock.running ? "❚❚ Pause" : "▶ Run";
    }
    /* Free play: draw a campus. "I am the algorithm": choose the next square yourself. */
    function paint(x, y, first) {
      if ($("mine").checked && first) return choose(x, y);
      if (guide.now || (tool !== "S" && tool !== "G" && ["S", "G"].includes(at(x, y)))) return;
      if (tool === "S" || tool === "G") {
        if (!first || at(x, y) !== ".") return;
        const old = tool === "S" ? start : goal;
        grid[old.y][old.x] = ".";
        if (tool === "S") start = {x, y};
        else goal = {x, y};
      }
      grid[y][x] = tool;
      results = {};
      reset();
    }
    function choose(x, y) {
      if (run.over) return;
      const index = run.frontier.findIndex(c => c.x === x && c.y === y);
      const right = next();
      const good = index >= 0 && (ALL[alg].heap ? run.frontier[index].p === run.frontier[right].p : index === right);
      score[1] += 1;
      if (good) {
        score[0] += 1;
        step(index);
        $("log").innerHTML += `<p class="c2-good" style="margin:6px 0 0">Right. ${score[0]} of ${score[1]} choices.</p>`;
      } else {
        $("log").innerHTML = `<span style="color:#c0412b;font-weight:700">${index < 0 ? "This square is not in the frontier." : "Not this one."}</span> ${ALL[alg].rule} Look at the panel above and try again. <b>${score[0]} of ${score[1]}</b> choices were right.`;
      }
    }
    const guide = U.guide($("guide"), {
      experiments: cfg.experiments || [],
      open(e) {
        clock.stop();
        if (e) {
          $("maps").value = e.map;
          alg = e.alg || names[0];
          factor = 1;
          if ($("factor")) $("factor").value = 1, ($("factor-out").textContent = 1);
          load(cfg.maps[e.map]);
        } else reset();
        $("tools").hidden = Boolean(e);
        $("text").hidden = true;
      },
    });
    host.addEventListener("click", event => {
      const b = event.target.closest("button");
      if (!b) return;
      if (b.dataset.alg) {
        alg = b.dataset.alg;
        reset();
      } else if (b.dataset.paint) {
        tool = b.dataset.paint;
        U.qa(host, "[data-paint]").forEach(x => x.classList.toggle("selected", x === b));
      } else if (b.dataset.do === "run") {
        if (clock.running) clock.stop();
        else if (guide.allow()) {
          $("mine").checked = false;
          if (run.over) reset();
          clock.start(() => step(), Number($("speed").value));
        }
        draw($("log").innerHTML);
      } else if (b.dataset.do === "step") {
        if (!guide.allow()) return;
        clock.stop();
        if (run.over) reset();
        else step();
      } else if (b.dataset.do === "round") {
        if (!guide.allow()) return;
        clock.stop();
        if (run.over) return reset();
        const limit = run.limit;
        for (let n = 0; !run.over && run.limit === limit && n < 100000; n += 1) step();
      } else if (b.dataset.do === "reset") reset();
      else if (b.dataset.do === "copy") {
        $("text").hidden = !$("text").hidden;
        $("text").value = text();
        $("text").select();
      }
    });
    $("maps").addEventListener("change", () => load(cfg.maps[$("maps").value]));
    $("speed").addEventListener("change", () => clock.running && clock.start(() => step(), Number($("speed").value)));
    $("mine").addEventListener("change", () => {
      clock.stop();
      reset();
    });
    $("factor")?.addEventListener("input", event => {
      factor = Number(event.target.value);
      $("factor-out").textContent = factor;
      reset();
    });
    const first = guide.now;
    alg = first?.alg || names[0];
    $("maps").value = first?.map || Object.keys(cfg.maps)[0];
    $("tools").hidden = Boolean(first);
    load(cfg.maps[$("maps").value]);
    Ch2.search.test = {run: () => { let n = 0; while (!run.over && n++ < 200000) step(); return {...Object.values(results).at(-1)}; }, set: (m, a, k = 1) => { alg = a; factor = k; load(cfg.maps[m]); }};
  };
})();
