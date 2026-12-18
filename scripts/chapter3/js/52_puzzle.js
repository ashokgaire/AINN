/* Simulation 6, the 8-puzzle: what is a good guess worth? Three tabs on one board.
   1 Solve it yourself (h1, h2 and the real number of moves).
   2 How A* chooses: every expansion of A* with h2, step by step (board taken, g + h = f, children, frontier by f).
   3 Why BFS is lost: a real BFS against A*, the boards at each distance from the start, and the 15-puzzle. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch3Logic;
  const STARTS = {"Easy · 4": [1, 2, 3, 5, 0, 6, 4, 7, 8], "Medium · 12": [0, 1, 3, 5, 4, 6, 7, 2, 8], "Hard · 20": [3, 2, 7, 1, 6, 8, 5, 4, 0], "Very hard · 26": [2, 8, 7, 6, 3, 1, 0, 5, 4]};
  const ALL = 181440;
  const key = s => s.join("");
  const GOALKEY = key(L.PGOAL);
  const fmt = n => n.toLocaleString("en-US");

  /* A* with a heap: number of visits, largest memory (all boards it knows), visits at each g, the way. */
  const astar = (start, h) => {
    const g = new Map([[key(start), 0]]), before = new Map([[key(start), null]]), done = new Set(), level = [];
    let n = 0, memory = 1;
    const open = L.heap((a, b) => a.f < b.f || (a.f === b.f && (a.h < b.h || (a.h === b.h && a.n < b.n))));
    open.push({s: start, f: h(start), h: h(start), n: 0});
    while (open.size) {
      const {s} = open.pop(), k = key(s);
      if (done.has(k)) continue;
      done.add(k);
      level[g.get(k)] = (level[g.get(k)] || 0) + 1;
      if (k === GOALKEY) {
        const way = [];
        for (let at = k; at; at = before.get(at)) way.unshift([...at].map(Number));
        return {visits: done.size, memory, level, way};
      }
      for (const t of L.puzzleMoves(s)) {
        const tk = key(t), c = g.get(k) + 1;
        if (g.has(tk) && g.get(tk) <= c) continue;
        g.set(tk, c);
        before.set(tk, k);
        const ht = h(t);
        open.push({s: t, f: c + ht, h: ht, n: (n += 1)});
      }
      memory = Math.max(memory, g.size);
    }
    return null;
  };

  /* BFS with a queue, goal test when a board leaves the queue (as everywhere in this chapter). Also counts the boards at each distance. */
  const bfs = start => {
    const depth = new Map([[key(start), 0]]), queue = [start], layer = [1];
    let head = 0, memory = 1;
    while (head < queue.length) {
      const s = queue[head++], k = key(s);
      if (k === GOALKEY) {
        const d = depth.get(k);
        // finish counting the goal level, only for the chart (BFS itself stops here)
        const count = new Map(depth);
        for (let i = head; i < queue.length; i += 1) {
          const q = queue[i], dq = count.get(key(q));
          if (dq >= d) continue;
          for (const t of L.puzzleMoves(q)) if (!count.has(key(t))) { count.set(key(t), dq + 1); queue.push(t); }
        }
        const full = [];
        for (const v of count.values()) if (v <= d) full[v] = (full[v] || 0) + 1;
        return {visits: head, memory, d, layer: full};
      }
      for (const t of L.puzzleMoves(s)) {
        const tk = key(t);
        if (depth.has(tk)) continue;
        depth.set(tk, depth.get(k) + 1);
        queue.push(t);
      }
      memory = Math.max(memory, depth.size);
    }
    return null;
  };

  /* A* with h2, recording every expansion for the step player. The frontier keeps the best entry of each board. */
  const traceAstar = start => {
    const h = L.taxi, frames = [], open = new Map(), best = new Map(), done = new Set();
    let n = 0, bound = 0;
    open.set(key(start), {s: start, g: 0, h: h(start), f: h(start), n: 0});
    best.set(key(start), 0);
    const less = (a, b) => a.f < b.f || (a.f === b.f && (a.h < b.h || (a.h === b.h && a.n < b.n)));
    const sorted = () => [...open.values()].sort((a, b) => (less(a, b) ? -1 : 1));
    frames.push({phase: "start", cur: open.get(key(start)), children: [], frontier: sorted(), visits: 0, bound: 0});
    while (open.size) {
      let cur = null;
      for (const e of open.values()) if (!cur || less(e, cur)) cur = e;
      const k = key(cur.s);
      open.delete(k);
      done.add(k);
      const ties = [...open.values()].filter(e => e.f === cur.f).length;
      bound = Math.max(bound, cur.f);
      if (k === GOALKEY) {
        frames.push({phase: "goal", cur, children: [], frontier: sorted(), visits: done.size, bound, ties});
        break;
      }
      const gap = cur.s.indexOf(0);
      const children = L.puzzleMoves(cur.s).map(t => {
        const tk = key(t), c = cur.g + 1, ht = h(t), e = {s: t, g: c, h: ht, f: c + ht, moved: gap};
        if (done.has(tk) || (best.has(tk) && best.get(tk) <= c)) return Object.assign(e, {status: "skip"});
        const status = best.has(tk) ? "better" : "new";
        best.set(tk, c);
        n += 1;
        open.set(tk, {s: t, g: c, h: ht, f: c + ht, n});
        return Object.assign(e, {status});
      });
      frames.push({phase: "expand", cur, children, frontier: sorted(), visits: done.size, bound, ties});
    }
    return frames;
  };

  const mini = (s, cls = "", moved = -1) => `<div class="p3-mini ${cls}">${s.map((t, i) => `<i class="${t ? (t === L.PGOAL[i] ? "home" : "") : "gap"} ${i === moved ? "moved" : ""}">${t || ""}</i>`).join("")}</div>`;

  Sims["k3-puzzle"] = function (root) {
    root.innerHTML = `
      <div class="c2-toolbar p3-top"><span class="p3-label">Board, with the length of its best solution:</span>${Object.keys(STARTS).map(k => `<button type="button" data-start="${k}">${k}</button>`).join("")}<button type="button" data-p="mix">Mix</button></div>
      <div class="c2-seg p3-tabs" role="tablist">
        <button type="button" role="tab" data-tab="play">① Solve it yourself</button>
        <button type="button" role="tab" data-tab="astar">② How A* chooses</button>
        <button type="button" role="tab" data-tab="bfs">③ Why BFS is lost</button>
      </div>

      <div class="p3-pane" data-pane="play">
        <div class="p3-cols">
          <div><div class="p3-board" data-p="board" role="group" aria-label="Sliding puzzle"></div></div>
          <div class="c2-stack">
            <section class="c2-panel"><h4>Two guesses for this board, and the truth</h4>
              <div class="p3-h"><div><b data-p="h1"></b><span><strong>h₁</strong> tiles in a wrong place</span></div><div><b data-p="h2"></b><span><strong>h₂</strong> steps of all tiles, if they could pass through each other</span></div><div><b data-p="real"></b><span>moves that are <strong>really</strong> needed</span></div></div>
              <label class="c2-check"><input type="checkbox" data-p="arrows"> Show the steps of h₂ on the tiles</label>
              <p class="c2-small">Both guesses are never too large: every wrong tile needs at least one move, and at least as many moves as its steps home. So both are <strong>admissible</strong>.</p></section>
            <section class="c2-panel"><div class="c2-toolbar"><button type="button" class="button-primary" data-p="solve">Solve with A* (h₂)</button><button type="button" data-p="play" disabled>▶ Play the solution</button></div></section>
            <p class="p3-say" data-p="say" aria-live="polite"></p>
          </div>
        </div>
      </div>

      <div class="p3-pane" data-pane="astar">
        <div class="c2-toolbar"><button type="button" data-a="first" aria-label="Back to the start">⏮</button><button type="button" data-a="back">◀ Back</button><button type="button" class="button-primary" data-a="next">Next step ▶</button><button type="button" data-a="run">▶ Play</button><button type="button" data-a="end">To the goal ⏭</button><b class="p3-count" data-a="count"></b></div>
        <div class="p3-acols">
          <section class="c2-panel p3-now"><h4 data-a="head"></h4><div data-a="cur"></div>
            <div class="p3-fgh"><span><small>g</small><b data-a="g"></b><em>moves made</em></span><span>+</span><span><small>h₂</small><b data-a="h"></b><em>steps still needed, at least</em></span><span>=</span><span class="f"><small>f</small><b data-a="f"></b><em>moves of a solution through it, at least</em></span></div>
            <p class="p3-bound" data-a="bound"></p></section>
          <div class="c2-stack">
            <section class="c2-panel"><h4>This step</h4><p class="t3-say p3-asay" data-a="say" aria-live="polite"></p></section>
            <section class="c2-panel"><h4>Its children: one move each</h4><div class="p3-kids" data-a="kids"></div></section>
          </div>
        </div>
        <section class="c2-panel"><h4>Frontier, smallest f first: <span data-a="fsize"></span></h4><div class="p3-front" data-a="front"></div></section>
      </div>

      <div class="p3-pane" data-pane="bfs">
        <div class="c2-toolbar"><button type="button" class="button-primary" data-b="run">Run BFS and A* on this board</button><span class="c2-small">Guess first: how many boards will BFS look at?</span></div>
        <div class="p3-race" data-b="race"></div>
        <section class="c2-panel"><h4>Boards at each distance from the start</h4><svg class="p3-levels" data-b="levels" viewBox="0 0 960 300" role="img" aria-label="Number of boards at each distance from the start, for BFS and for A*"></svg>
          <p class="t3-say" data-b="say"></p></section>
        <section class="c2-panel p3-scale"><h4>One size bigger: the 15-puzzle</h4>
          <div class="table-wrap"><table class="k3-roomy"><thead><tr><th></th><th>8-puzzle (3 × 3)</th><th>15-puzzle (4 × 4)</th></tr></thead><tbody>
            <tr><td>Different boards</td><td>181,440</td><td>10,461,394,944,000</td></tr>
            <tr><td>BFS at one million boards per second</td><td>under 0.2 seconds</td><td>up to 121 days</td></tr>
            <tr><td>Memory, only 8 bytes for each board</td><td>1.5 MB</td><td>84 TB</td></tr></tbody></table></div>
          <p class="c2-small">On the 8-puzzle BFS still finishes, because the whole puzzle has only 181,440 boards; on a hard board it simply looks at nearly all of them. On the 15-puzzle there is no such escape. A* with a good h is how such puzzles are solved in practice.</p></section>
      </div>`;
    const $ = (a, n) => U.q(root, `[data-${a}="${n}"]`);
    const clock = U.ticker();
    let s, moves = 0, name = "Easy · 4", seed = 1, tab = "play", way = null, frames = null, at = 0, race = null;

    /* ---------- tab 1 ---------- */
    const drawPlay = text => {
      const arrows = $("p", "arrows").checked;
      $("p", "board").innerHTML = s.map((t, i) => {
        if (!t) return "";
        const dx = ((t - 1) % 3) - (i % 3), dy = Math.floor((t - 1) / 3) - Math.floor(i / 3), n = Math.abs(dx) + Math.abs(dy);
        const movable = L.puzzleMoves(s).some(m => m[i] === 0);
        return `<button type="button" data-tile="${i}" class="${n ? "off" : "home"} ${movable ? "can" : ""}" style="left:${(i % 3) * 33.333}%;top:${Math.floor(i / 3) * 33.333}%" aria-label="Tile ${t}${n ? `, ${n} steps from home` : ", at home"}"><span>${t}</span>${arrows && n ? `<em>${dx ? (dx > 0 ? "→" : "←").repeat(Math.abs(dx)) : ""}${dy ? (dy > 0 ? "↓" : "↑").repeat(Math.abs(dy)) : ""}</em>` : ""}</button>`;
      }).join("");
      $("p", "h1").textContent = L.misplaced(s);
      $("p", "h2").textContent = L.taxi(s);
      $("p", "real").textContent = way ? way.length - 1 : "?";
      $("p", "play").disabled = !way;
      $("p", "play").textContent = clock.running && tab === "play" ? "❚❚ Pause" : "▶ Play the solution";
      if (text) $("p", "say").innerHTML = text;
    };

    /* ---------- tab 2 ---------- */
    const drawAstar = () => {
      if (!frames) { frames = traceAstar(s); at = 0; }
      const f = frames[at], c = f.cur, last = frames.length - 1;
      $("a", "head").textContent = f.phase === "start" ? "The start board waits in the frontier" : f.phase === "goal" ? `Visit ${f.visits}: A* takes the goal` : `Visit ${f.visits}: A* takes this board`;
      $("a", "cur").innerHTML = mini(c.s, "big " + (f.phase === "goal" ? "goal" : ""));
      $("a", "g").textContent = c.g;
      $("a", "h").textContent = c.h;
      $("a", "f").textContent = c.f;
      $("a", "bound").innerHTML = f.phase === "start" ? "" : `Proved so far: <b>no solution has fewer than ${f.bound} moves.</b>`;
      let say;
      if (f.phase === "start") say = `Put the board into the frontier with <b>g = 0</b> (no move made) and <b>h₂ = ${c.h}</b>, so <b>f = ${c.f}</b>. A* will always take the board with the <b>smallest f</b> next.`;
      else if (f.phase === "goal") say = `This board is the goal: h = 0, so <b>f = g = ${c.g}</b>. Every board still in the frontier has f ≥ ${c.g}, and h never guesses too much, so <b>no shorter solution exists</b>. A* looked at only <b>${fmt(f.visits)}</b> boards. BFS needs ${race ? fmt(race.bfs.visits) : "far more (see tab ③)"}.`;
      else {
        const nNew = f.children.filter(k => k.status !== "skip").length, nSkip = f.children.length - nNew;
        say = `It has the smallest f in the frontier: ${c.g} moves made + at least ${c.h} still needed = <b>${c.f}</b>.${f.ties ? ` ${f.ties} other board${f.ties > 1 ? "s" : ""} also ha${f.ties > 1 ? "ve" : "s"} f = ${c.f}; A* takes the one with the smaller h, the one that looks closer.` : ""} Its ${f.children.length} children: <b>${nNew} go into the frontier</b>${nSkip ? `, ${nSkip} ${nSkip > 1 ? "are" : "is"} skipped because ${nSkip > 1 ? "they are" : "it is"} already known with fewer or equal moves (usually the move back)` : ""}.`;
      }
      $("a", "say").innerHTML = say;
      $("a", "kids").innerHTML = f.children.length ? f.children.map(k => `<div class="p3-kid ${k.status}">${mini(k.s, "", k.moved)}<span>${k.g} + ${k.h} = <b>${k.f}</b></span><small>${k.status === "new" ? "new → frontier" : k.status === "better" ? "shorter way → replace" : "known → skip"}</small></div>`).join("") : `<p class="c2-small">${f.phase === "goal" ? "The goal is not expanded: A* stops." : "Press Next step."}</p>`;
      const show = f.frontier.slice(0, 10);
      $("a", "fsize").textContent = `${f.frontier.length} board${f.frontier.length === 1 ? "" : "s"} waiting · ${fmt(f.visits)} visited`;
      $("a", "front").innerHTML = show.length ? show.map((e, i) => `<div class="p3-fr ${i === 0 ? "next" : ""}">${i === 0 ? "<em>next</em>" : ""}${mini(e.s)}<span>f <b>${e.f}</b></span><small>${e.g} + ${e.h}</small></div>`).join("") + (f.frontier.length > 10 ? `<div class="p3-more">+ ${f.frontier.length - 10} more, all with f ≥ ${show[9].f}</div>` : "") : `<p class="c2-small">empty</p>`;
      $("a", "count").textContent = `step ${at + 1} / ${frames.length}`;
      $("a", "back").disabled = $("a", "first").disabled = at === 0;
      $("a", "next").disabled = $("a", "end").disabled = at === last;
      $("a", "run").textContent = clock.running && tab === "astar" ? "❚❚ Pause" : "▶ Play";
    };

    /* ---------- tab 3 ---------- */
    const drawBfs = () => {
      if (!race) {
        $("b", "race").innerHTML = `<p class="c2-small">Press the button. On the hardest boards BFS needs a moment.</p>`;
        $("b", "levels").innerHTML = "";
        $("b", "say").innerHTML = "";
        return;
      }
      const rows = [["BFS (queue, no guess)", race.bfs, "#2f7fd6"], ["A* with h₁", race.h1, "#c98a06"], ["A* with h₂", race.h2, "#0f9d76"]];
      const most = race.bfs.visits || 1;
      $("b", "race").innerHTML = `<div class="p3-rgrid"><span></span><span>boards looked at</span><span></span><span>largest memory</span><span>moves found</span>${rows.map(([n, r, c]) => `<b style="color:${c}">${n}</b><i><em style="width:${Math.max(0.5, (r.visits / most) * 100)}%;background:${c}"></em></i><strong>${fmt(r.visits)}</strong><span>${fmt(r.memory)} boards</span><span>${race.d}</span>`).join("")}</div>
        <p class="c2-small">All three find the same ${race.d} moves. BFS looked at <b>${(race.bfs.visits / ALL * 100).toFixed(race.bfs.visits / ALL < 0.01 ? 2 : 0)}%</b> of all ${fmt(ALL)} boards of the puzzle; A* with h₂ at ${(race.h2.visits / ALL * 100).toFixed(2)}%.</p>`;
      // the chart: one column for each distance 0..d
      const d = race.d, layer = race.bfs.layer, lv = race.h2.level, top = Math.max(...layer, 1);
      const X0 = 70, W = 870, cw = W / (d + 1), Y0 = 210, HH = 180;
      let out = `<text x="4" y="16" class="p3-ax">boards</text><line x1="${X0}" x2="${X0 + W}" y1="${Y0}" y2="${Y0}" stroke="#9fb3c4"/>`;
      for (let k = 0; k <= d; k += 1) {
        const x = X0 + k * cw, hb = (layer[k] || 0) / top * HH, ha = Math.max((lv[k] || 0) / top * HH, lv[k] ? 2 : 0);
        out += `<rect x="${x + cw * 0.1}" y="${Y0 - hb}" width="${cw * 0.8}" height="${hb}" fill="${k < d ? "#b9d3ec" : "url(#p3hatch)"}" stroke="#7fa7cf"/>`;
        out += `<rect x="${x + cw * 0.28}" y="${Y0 - ha}" width="${cw * 0.44}" height="${ha}" fill="#0f9d76"/>`;
        out += `<text x="${x + cw / 2}" y="${Y0 + 16}" class="p3-ax" text-anchor="middle">${k}</text>`;
        out += `<text x="${x + cw / 2}" y="${Y0 + 40}" class="p3-num" text-anchor="middle" style="fill:#2f6aa8">${(layer[k] || 0) >= 1000 ? `${Math.round(layer[k] / 1000)}k` : layer[k] || 0}</text>`;
        out += `<text x="${x + cw / 2}" y="${Y0 + 62}" class="p3-num" text-anchor="middle" style="fill:#0b6f50">${lv[k] || 0}</text>`;
      }
      out += `<text x="${X0 - 8}" y="${Y0 + 16}" class="p3-ax" text-anchor="end">moves</text><text x="${X0 - 8}" y="${Y0 + 40}" class="p3-num" text-anchor="end" style="fill:#2f6aa8">BFS</text><text x="${X0 - 8}" y="${Y0 + 62}" class="p3-num" text-anchor="end" style="fill:#0b6f50">A*</text>`;
      out = `<defs><pattern id="p3hatch" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="8" fill="#dbe8f5"/><rect width="3" height="8" fill="#b9d3ec"/></pattern></defs>` + out;
      $("b", "levels").innerHTML = out;
      const before = layer.slice(0, d).reduce((a, b) => a + b, 0);
      const grow = d >= 4 ? (layer[d - 1] / layer[Math.max(1, d - 5)]) ** (1 / Math.min(4, d - 2)) : 2;
      $("b", "say").innerHTML = `<b>Blue</b>: all boards that are exactly that many moves from the start. <b>Green</b>: the boards A* (h₂) took at that distance.<br>BFS knows nothing about the goal, so it must take <b>every</b> board 0, 1, 2, … ${d - 1} moves away before it reaches a board ${d} moves away: that is <b>${fmt(before)}</b> boards before the first one at distance ${d} (hatched). Near the start each level is about ${U.fmt(grow, 1)} times larger than the one before. A* takes only the few boards whose <b>f = g + h</b> stays small, at most ${Math.max(...lv.filter(Boolean))} per level; the big blue crowds are never opened because their h says they are far from the goal.`;
    };

    const draw = text => {
      U.qa(root, "[data-start]").forEach(b => b.classList.toggle("selected", b.dataset.start === name));
      U.qa(root, "[data-tab]").forEach(b => { b.classList.toggle("selected", b.dataset.tab === tab); b.setAttribute("aria-selected", b.dataset.tab === tab); });
      U.qa(root, "[data-pane]").forEach(p => { p.hidden = p.dataset.pane !== tab; });
      if (tab === "play") drawPlay(text);
      else if (tab === "astar") drawAstar();
      else drawBfs();
    };
    const load = (board, text) => {
      clock.stop();
      s = [...board];
      moves = 0;
      way = frames = race = null;
      at = 0;
      draw(text);
      if (tab === "play" && text) $("p", "say").innerHTML = text;
    };

    root.addEventListener("click", e => {
      const tb = e.target.closest("[data-tab]");
      if (tb) { clock.stop(); tab = tb.dataset.tab; return draw(); }
      const b = e.target.closest("[data-start]");
      if (b) { name = b.dataset.start; return load(STARTS[name], "Slide a tile into the gap with a click. The goal is 1 to 8 in order, with the gap at the end."); }
      const t = e.target.closest("[data-tile]");
      if (t) {
        clock.stop();
        const next = L.puzzleMoves(s).find(m => m[Number(t.dataset.tile)] === 0);
        if (!next) return;
        s = next;
        moves += 1;
        way = frames = race = null;
        name = "";
        return draw(L.misplaced(s) ? `Your move ${moves}. h₂ is now ${L.taxi(s)}.` : `<b class="c2-good">Solved, with ${moves} moves.</b>`);
      }
      const a = e.target.closest("[data-a]");
      if (a && frames) {
        const k = a.dataset.a, last = frames.length - 1;
        if (k === "run") {
          if (clock.running) clock.stop();
          else {
            if (at === last) at = 0;
            clock.start(() => { at = Math.min(at + 1, last); if (at === last) clock.stop(); drawAstar(); }, U.reducedMotion() ? 2200 : 1300);
          }
          return drawAstar();
        }
        clock.stop();
        at = k === "first" ? 0 : k === "end" ? last : U.clamp(at + (k === "next" ? 1 : -1), 0, last);
        return drawAstar();
      }
    });
    $("p", "mix").addEventListener("click", () => {
      const random = U.rng((seed += 1) * 77);
      let board = L.PGOAL, old = "";
      for (let i = 0; i < 80; i += 1) {
        const list = L.puzzleMoves(board).filter(m => m.join() !== old);
        old = board.join();
        board = list[Math.floor(random() * list.length)];
      }
      name = "";
      load(board, "A new board. It was mixed with legal moves, so a solution exists.");
    });
    $("p", "solve").addEventListener("click", () => {
      way = astar(s, L.taxi).way;
      drawPlay(way.length > 1 ? `<b>${way.length - 1} moves</b> are really needed. h₂ said ${L.taxi(s)}: a little too small, never too large. Open tab ② to see how A* found this, or tab ③ to see what BFS would do.` : "The board is solved already.");
    });
    $("p", "play").addEventListener("click", () => {
      if (clock.running) { clock.stop(); return drawPlay(); }
      let i = 0;
      const path = way;
      s = path[0];
      clock.start(() => {
        i += 1;
        if (i < path.length) s = path[i];
        if (i >= path.length - 1) clock.stop();
        drawPlay(`Move ${Math.min(i, path.length - 1)} of ${path.length - 1}. h₂ = ${L.taxi(s)}.`);
      }, 520);
      drawPlay();
    });
    $("p", "arrows").addEventListener("change", () => drawPlay());
    $("b", "run").addEventListener("click", () => {
      $("b", "run").disabled = true;
      $("b", "race").innerHTML = `<p class="c2-small">BFS is working…</p>`;
      setTimeout(() => {
        const r = bfs(s);
        race = {bfs: r, d: r.d, h1: astar(s, L.misplaced), h2: astar(s, L.taxi)};
        $("b", "run").disabled = false;
        drawBfs();
      }, 30);
    });
    load(STARTS[name], "Slide a tile into the gap with a click. The goal is 1 to 8 in order, with the gap at the end.");
    return () => clock.stop();
  };

  window.Ch3Puzzle = {astar, bfs, traceAstar};   // for checks outside the page
})();
