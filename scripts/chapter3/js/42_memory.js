/* What is in memory at once? BFS, DFS and iterative deepening on one real tree (3 children, depth 3, 40 nodes).
   One rule for all three: a node stays in memory while it is waiting in the frontier, or while something below it is
   still waiting (it is needed to give back the way). Every other node is thrown away. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const KINDS = {bfs: ["Breadth-first", "#2f7fd6", "Queue: the oldest node leaves first"], dfs: ["Depth-first", "#8e5bd8", "Stack: the newest node leaves first"], ids: ["Iterative deepening", "#0b858c", "Stack, with a limit that grows"]};
  const B = 3, DEPTH = 3, N = 40;                      // 1 + 3 + 9 + 27 nodes
  const depth = i => (i === 0 ? 0 : i < 4 ? 1 : i < 13 ? 2 : 3);
  const parent = i => Math.floor((i - 1) / B);
  const kids = i => (depth(i) < DEPTH ? [B * i + 1, B * i + 2, B * i + 3] : []);
  const name = i => (i < 13 ? "ABCDEFGHIJKLM"[i] : String(i - 12)); // letters above, leaves 1–27
  const list = ns => ns.map(name).join(", ");
  const firstAt = [0, 1, 4, 13];

  /* Every step of one search: which node is visited, what waits, what is kept, what was just thrown away. */
  const trace = (kind, goal) => {
    const shots = [];
    let visits = 0, peak = 0;
    const kept = frontier => {
      const s = new Set();
      for (const f of frontier) for (let i = f; ; i = parent(i)) {
        if (s.has(i)) break;
        s.add(i);
        if (i === 0) break;
      }
      return s;
    };
    const round = limit => {
      let frontier = [0], before = new Set([0]);
      const visited = [];
      peak = Math.max(peak, 1);
      shots.push({now: null, frontier: [0], kept: [0], visited: [], gone: [], visits, peak, limit, found: false,
        text: limit === undefined ? "Start: only the root A is in memory. It waits in the frontier."
          : limit === 0 ? "Round 1, limit 0: only A is in memory." : `Round ${limit + 1}, limit ${limit}. The search <b>starts again</b> from A. Nothing from the last round was kept.`});
      while (frontier.length) {
        const here = kind === "bfs" ? frontier.shift() : frontier.pop();
        visits += 1;
        visited.push(here);
        if (here === goal) {
          const path = [];
          for (let i = here; ; i = parent(i)) { path.unshift(i); if (i === 0) break; }
          const k = kept([...frontier, here]);
          shots.push({now: here, frontier: [...frontier], kept: [...k], visited: [...visited], gone: [], visits, peak, limit, found: true, path,
            text: `Visit ${name(here)}: <b>the goal</b>. The way back is still in memory: ${path.map(name).join(" → ")}. Largest memory during the search: <b>${peak} nodes</b>.`});
          return true;
        }
        const ks = limit === undefined || depth(here) < limit ? kids(here) : [];
        if (kind === "bfs") frontier.push(...ks);
        else frontier.push(...[...ks].reverse());
        const k = kept(frontier);
        const gone = [...before].filter(n => !k.has(n));
        before = k;
        peak = Math.max(peak, k.size);
        let text = `Visit ${name(here)}. `;
        if (ks.length) text += `Its children ${list(ks)} join the frontier ${kind === "bfs" ? "at the <b>end of the queue</b>" : "on <b>top of the stack</b>"}. `;
        else if (depth(here) < DEPTH) text += `The limit is ${limit}, so its children are not made. `;
        else text += "It is a leaf and not the goal. ";
        if (gone.length) text += `Thrown away: <b>${list(gone)}</b>, because nothing below ${gone.length > 1 ? "them" : "it"} is still waiting.`;
        else if (k.has(here)) text += `${name(here)} stays in memory: its children need it to give back the way.`;
        shots.push({now: here, frontier: [...frontier], kept: [...k], visited: [...visited], gone, visits, peak, limit, found: false, text});
      }
      return false;
    };
    if (kind !== "ids") round();
    else for (let limit = 0; limit <= DEPTH && !round(limit); limit += 1);
    if (!shots[shots.length - 1].found) shots[shots.length - 1].text += ` The frontier is empty: no goal. Largest memory: <b>${peak} nodes</b>.`;
    return shots;
  };

  Sims["k3-memory"] = function (root) {
    root.innerHTML = `
      <div class="c2-toolbar"><span class="c2-seg" role="group" aria-label="Algorithm">${Object.entries(KINDS).map(([k, [n, c]]) => `<button type="button" data-kind="${k}" style="--agent:${c}" class="s-alg"><b>${n}</b></button>`).join("")}</span>
        <button type="button" class="button-primary" data-m="run">▶ Run</button><button type="button" data-m="back">◀ Back</button><button type="button" data-m="step">Step ▶</button><button type="button" data-m="end">To the end ⏭</button><button type="button" data-m="reset">Start again</button></div>
      <div class="m3-legend"><span class="m3-k wait">waiting in the frontier</span><span class="m3-k keep">kept: needed for the way back</span><span class="m3-k gone">visited, then thrown away</span><span class="m3-k none">not made yet</span><span class="m3-k now">visited now</span><span class="c2-small">Click a node to make it the goal.</span></div>
      <div class="t3-world"><svg viewBox="0 0 980 300" data-m="svg" role="group" aria-label="A tree with 3 children for each node and 40 nodes"></svg></div>
      <section class="m3-ram"><div class="m3-ram-head"><h4>Memory: one box for each node of the tree</h4><p><span>in memory now</span><b data-m="count"></b><span>largest so far</span><b data-m="peak"></b><span>visits</span><b data-m="visits"></b></p></div>
        <div class="m3-cells" data-m="cells"></div></section>
      <div class="m3-cols">
        <section class="c2-panel"><h4>This step</h4><p class="t3-say" data-m="say" aria-live="polite"></p><h4 data-m="box"></h4><div class="t3-chips" data-m="chips"></div></section>
        <section class="c2-panel"><h4>Memory over time</h4><svg class="m3-chart" viewBox="0 0 440 190" data-m="chart" role="img" aria-label="Nodes in memory after each visit"></svg>
          <div class="m3-peaks" data-m="peaks"></div></section>
      </div>`;
    const $ = n => U.q(root, `[data-m="${n}"]`);
    const clock = U.ticker();
    let kind = "bfs", goal = N - 1, shots, at;
    const done = {};                                    // kind -> finished trace, for the chart and the peaks
    const pos = i => {
      const d = depth(i), n = B ** d, k = i - firstAt[d];
      return [20 + (940 / n) * (k + 0.5), [34, 112, 190, 268][d]];
    };
    const R = [21, 18, 15, 13];

    const drawChart = () => {
      const W = 440, H = 190, X0 = 34, Y0 = 160, XW = 392, YH = 140;
      const longest = Math.max(shots.length, ...Object.values(done).map(t => t.length), 2) - 1;
      const xy = (t, i) => `${X0 + (i / longest) * XW},${Y0 - (t[i].kept.length / N) * YH}`;
      const line = (t, upto, colour, faint) => `<polyline points="${t.slice(0, upto + 1).map((_, i) => xy(t, i)).join(" ")}" fill="none" stroke="${colour}" stroke-width="${faint ? 2 : 3.5}" opacity="${faint ? 0.35 : 1}" stroke-linejoin="round"/>`;
      let out = [0, 10, 20, 30, 40].map(v => `<line x1="${X0}" x2="${X0 + XW}" y1="${Y0 - (v / N) * YH}" y2="${Y0 - (v / N) * YH}" stroke="#e3eaf0"/><text x="${X0 - 6}" y="${Y0 - (v / N) * YH + 4}" text-anchor="end" class="m3-ax">${v}</text>`).join("");
      out += `<text x="${X0 + XW}" y="${H - 8}" text-anchor="end" class="m3-ax">step →</text><text x="4" y="12" class="m3-ax">nodes in memory</text>`;
      for (const [k, t] of Object.entries(done)) if (k !== kind) out += line(t, t.length - 1, KINDS[k][1], true);
      out += line(shots, at, KINDS[kind][1], false);
      const [cx, cy] = xy(shots, at).split(",");
      out += `<circle cx="${cx}" cy="${cy}" r="5.5" fill="${KINDS[kind][1]}" stroke="#fff" stroke-width="2"/>`;
      $("chart").innerHTML = out;
      $("peaks").innerHTML = Object.keys(KINDS).map(k => `<span style="--agent:${KINDS[k][1]}"><b>${KINDS[k][0]}</b>${done[k] ? `largest memory <strong>${done[k][done[k].length - 1].peak}</strong> · ${done[k][done[k].length - 1].visits} visits` : "<i>run it to the end to keep its line here</i>"}</span>`).join("");
    };

    const draw = () => {
      const s = shots[at];
      if (at === shots.length - 1) done[kind] = shots;
      const wait = new Set(s.frontier), keep = new Set(s.kept), seen = new Set(s.visited), path = new Set(s.path || []);
      const state = i => (keep.has(i) ? (wait.has(i) ? "wait" : "keep") : seen.has(i) ? "gone" : "none");
      const edges = [];
      for (let i = 1; i < N; i += 1) {
        const [x1, y1] = pos(parent(i)), [x2, y2] = pos(i);
        const live = keep.has(i);
        edges.push(`<path d="M${x1} ${y1 + R[depth(i) - 1]}L${x2} ${y2 - R[depth(i)]}" class="m3-edge ${path.has(i) ? "path" : live ? "live" : ""}"/>`);
      }
      const nodes = Array.from({length: N}, (_, i) => {
        const [x, y] = pos(i);
        return `<g class="m3-node ${state(i)} ${s.now === i ? "now" : ""} ${path.has(i) ? "path" : ""}" data-node="${i}" tabindex="0" role="button" aria-label="Node ${name(i)}${i === goal ? ", the goal" : ""}" transform="translate(${x} ${y})"><circle r="${R[depth(i)]}"/><text y="${depth(i) === 3 ? 5 : 7}" style="font-size:${depth(i) === 3 ? 13 : 18}px">${name(i)}</text>${i === goal ? `<path d="M${R[depth(i)] - 4} -${R[depth(i)] + 18}V-${R[depth(i)] - 2}M${R[depth(i)] - 4} -${R[depth(i)] + 18}L${R[depth(i)] + 12} -${R[depth(i)] + 12}L${R[depth(i)] - 4} -${R[depth(i)] + 6}Z" fill="#1d8a5b" stroke="#1d8a5b" stroke-width="2.5" stroke-linejoin="round"/>` : ""}</g>`;
      }).join("");
      const band = s.limit !== undefined ? `<rect x="4" y="4" width="972" height="${[64, 142, 220, 292][s.limit]}" rx="16" fill="#0b858c" opacity=".08"/><text x="16" y="24" class="t3-limit">limit ${s.limit}</text>` : "";
      $("svg").innerHTML = band + edges.join("") + nodes;

      // the memory: path nodes first (dark), then the waiting ones in the order they leave
      const order = kind === "bfs" ? s.frontier : [...s.frontier].reverse();
      const kept = s.kept.filter(i => !wait.has(i)).sort((a, b) => a - b);
      $("cells").innerHTML = [...kept.map(i => `<i class="keep">${name(i)}</i>`), ...order.map(i => `<i class="wait">${name(i)}</i>`), ...Array.from({length: N - s.kept.length}, () => "<i></i>")].join("");
      $("count").textContent = s.kept.length;
      $("peak").textContent = s.peak;
      $("visits").textContent = s.visits;
      $("say").innerHTML = s.text;
      $("box").textContent = KINDS[kind][2];
      $("chips").innerHTML = order.length ? `<small>next</small>${order.map((n, i) => `<span class="${i ? "" : "first"}">${name(n)}</span>`).join("")}` : "<small>empty</small>";
      U.qa(root, "[data-kind]").forEach(b => b.classList.toggle("selected", b.dataset.kind === kind));
      $("run").textContent = clock.running ? "❚❚ Pause" : "▶ Run";
      $("back").disabled = at === 0;
      $("step").disabled = $("end").disabled = at === shots.length - 1;
      drawChart();
    };
    const make = () => {
      clock.stop();
      shots = trace(kind, goal);
      at = 0;
      draw();
    };
    const step = () => {
      if (at < shots.length - 1) at += 1;
      if (at === shots.length - 1) clock.stop();
      draw();
    };
    const aim = e => {
      const n = e.target.closest("[data-node]");
      if (!n) return;
      goal = Number(n.dataset.node);
      for (const k in done) delete done[k];
      make();
      U.q(root, `[data-node="${goal}"]`).focus({preventScroll: true});
    };
    $("svg").addEventListener("click", aim);
    $("svg").addEventListener("keydown", e => {
      if (e.key !== "Enter" && e.key !== " ") return;
      e.preventDefault();
      aim(e);
    });
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-kind]");
      if (!b) return;
      kind = b.dataset.kind;
      make();
    });
    $("run").addEventListener("click", () => {
      if (clock.running) clock.stop();
      else {
        if (at === shots.length - 1) at = 0;
        clock.start(step, 650);
      }
      draw();
    });
    $("step").addEventListener("click", () => { clock.stop(); step(); });
    $("back").addEventListener("click", () => { clock.stop(); at -= 1; draw(); });
    $("end").addEventListener("click", () => { clock.stop(); at = shots.length - 1; draw(); });
    $("reset").addEventListener("click", make);
    make();
    return () => clock.stop();
  };

  window.Ch3Memory = {trace};   // for checks outside the page
})();
