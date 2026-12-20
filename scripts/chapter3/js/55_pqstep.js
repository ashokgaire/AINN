/* Lowest cost first, greedy best-first and A*, step by step, on the same graph.
   One frame = one thing a student writes on paper: the start, "take the smallest out", "look at the children", "goal".
   The graph (positions, road costs, h) comes from chapter3_algorithms.py as JSON, so slide and simulation agree. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const MODES = {
    ucs: {name: "Lowest cost first", key: "g", colour: "#c98a06", dark: "#8a5a00", soft: "#fdeecb", asks: "What did the way cost so far?"},
    greedy: {name: "Greedy best-first", key: "h", colour: "#e4572e", dark: "#b34a14", soft: "#fde3d6", asks: "How far does the goal still seem?"},
    astar: {name: "A*", key: "f", colour: "#0f9d76", dark: "#0b6f50", soft: "#dcf4ea", asks: "Cost so far plus the guess ahead?"},
  };
  const TEAL = ["#8fcfcb", "#2f8f89"], YELLOW = ["#f2b632", "#9c6509"], GOALC = ["#bfe8cf", "#1d8a5b"], PLAIN = ["#ffffff", "#9fb3c4"];

  /* Run the search and record every frame. All modes track the real cost g; ucs sorts by g, greedy by h, A* by f = g + h. */
  function run(mode, G) {
    const adj = {};
    G.edges.forEach(([a, b, c]) => {
      (adj[a] = adj[a] || []).push([b, c]);
      (adj[b] = adj[b] || []).push([a, c]);
    });
    const order = Object.keys(G.pos);
    Object.values(adj).forEach(list => list.sort((x, y) => order.indexOf(x[0]) - order.indexOf(y[0])));
    const g = {[G.start]: 0}, parent = {[G.start]: null}, born = {[G.start]: 0};
    const queue = [G.start], explored = [];
    const val = n => (mode === "ucs" ? g[n] : mode === "greedy" ? G.h[n] : g[n] + G.h[n]);
    let tick = 1, visits = 0;
    const frames = [];
    const snap = extra => frames.push(Object.assign({
      g: Object.assign({}, g), parent: Object.assign({}, parent), explored: explored.slice(),
      queue: queue.slice().sort((a, b) => val(a) - val(b) || born[a] - born[b]).map(n => ({n, v: val(n), via: parent[n]})),
      visits,
    }, extra));
    const pathTo = n => {
      const p = [];
      for (let x = n; x !== null; x = parent[x]) p.unshift(x);
      return p;
    };
    snap({phase: "init", step: 1});
    while (queue.length) {
      queue.sort((a, b) => val(a) - val(b) || born[a] - born[b]);
      const cur = queue[0];
      snap({phase: "pick", cur, step: 3});
      queue.shift();
      visits += 1;
      if (cur === G.goal) {
        snap({phase: "goal", cur, step: 4, path: pathTo(cur), row: visits - 1});
        break;
      }
      explored.push(cur);
      const checks = [];
      (adj[cur] || []).forEach(([n, c]) => {
        const ng = g[cur] + c;
        if (explored.includes(n)) checks.push({n, kind: "explored"});
        else if (!queue.includes(n)) {
          g[n] = ng; parent[n] = cur; born[n] = tick++; queue.push(n);
          checks.push({n, kind: "new", base: g[cur], c, ng});
        } else if (mode !== "greedy" && ng < g[n]) {
          checks.push({n, kind: "better", base: g[cur], c, ng, old: g[n]});
          g[n] = ng; parent[n] = cur;
        } else checks.push({n, kind: mode === "greedy" ? "inqueue" : "worse", base: g[cur], c, ng, old: g[n]});
      });
      snap({phase: "expand", cur, checks, step: 5, row: visits - 1});
    }
    return frames;
  }

  function factory(defaultMode) {
    return function (root) {
      const G = JSON.parse(U.q(root, "script[data-graph]").textContent);
      const slide = root.closest(".slide") || document;
      const algoSteps = U.qa(slide, ".k3-algo li");
      const traceRows = U.qa(slide, ".k3-trace tbody tr");
      const results = {};
      root.innerHTML = `
        <div class="c2-toolbar pq-bar">
          <span class="c2-seg" role="group" aria-label="Search">${Object.entries(MODES).map(([k, m]) => `<button type="button" data-mode="${k}"><i style="background:${m.colour}"></i>${m.name} <small>sorts by ${m.key}</small></button>`).join("")}</span>
          <span class="pq-nav"><button type="button" data-pq="first" aria-label="Back to the start">⏮</button><button type="button" data-pq="back">◀ Back</button>
          <button type="button" class="button-primary" data-pq="next">Next step ▶</button><button type="button" data-pq="play">▶ Play</button><b data-pq="count"></b></span>
        </div>
        <div class="pq-cols">
          <div class="pq-graph"><svg viewBox="0 0 960 ${G.height || 340}" data-pq="svg" role="img"></svg>
            <div class="pq-legend"><span><i style="background:${PLAIN[0]};border-color:${PLAIN[1]}"></i>not seen</span><span><i style="background:${YELLOW[0]};border-color:${YELLOW[1]}"></i>in the queue</span><span><i style="background:${TEAL[0]};border-color:${TEAL[1]}"></i>explored</span><span><i class="pq-ring"></i>now</span><span data-pq="tagkey"></span></div></div>
          <div class="pq-panels">
            <section class="c2-panel pq-qpanel"><h4 data-pq="qhead"></h4><div class="pq-queue" data-pq="queue" aria-live="polite"></div>
              <div class="pq-explored"><span>Explored:</span> <span data-pq="explored"></span></div></section>
            <section class="c2-panel pq-say"><h4 data-pq="phase"></h4><div data-pq="say" aria-live="polite"></div></section>
            <div class="pq-score" data-pq="score"></div>
          </div>
        </div>`;
      const $ = n => U.q(root, `[data-pq="${n}"]`);
      const clock = U.ticker();
      let mode = defaultMode, frames, at = 0;

      const tag = (n, x, y, f, M, dx = 0) => {
        if (mode === "greedy") {
          /* h sorts the queue (orange); g, the cost so far, is recorded once the node is reached (grey-gold). */
          if (!(n in f.g)) return `<rect x="${x - 33}" y="${y - 14}" width="66" height="28" rx="14" fill="#fdf1e6" stroke="${M.colour}" stroke-width="2"/><text x="${x}" y="${y + 6}" class="pq-t" style="fill:${M.dark}">h = ${G.h[n]}</text>`;
          const parts = [[`h${G.h[n]}`, M.dark], ["  ·  ", "#8a9bab"], [`g${f.g[n]}`, "#8a6d2a"]];
          const w = parts.map(q => q[0]).join("").length * 9 + 18;
          x += Math.sign(dx) * Math.max(0, w / 2 - 33);
          return `<rect x="${x - w / 2}" y="${y - 14}" width="${w}" height="28" rx="14" fill="#fdf1e6" stroke="${M.colour}" stroke-width="2"/>`
            + `<text x="${x}" y="${y + 6}" class="pq-t" xml:space="preserve">${parts.map(([t, c]) => `<tspan style="fill:${c}">${t}</tspan>`).join("")}</text>`;
        }
        if (mode === "astar" && !(n in f.g)) {
          /* Not reached yet: g is unknown, but h is a fixed property of the place, so show it from the start. */
          return `<rect x="${x - 33}" y="${y - 14}" width="66" height="28" rx="14" fill="#fdf1e6" stroke="#e4572e" stroke-width="2" stroke-dasharray="5 3"/><text x="${x}" y="${y + 6}" class="pq-t" style="fill:#b34a14">h = ${G.h[n]}</text>`;
        }
        if (!(n in f.g)) return "";
        const ch = f.phase === "expand" && f.checks.find(c => c.n === n && c.kind === "better");
        if (mode === "astar") {
          /* g + h = f, each number in its own colour: g gold (as in lowest cost first), h orange (as in greedy), f green. */
          const h = G.h[n], gv = f.g[n];
          const parts = ch
            ? [[`f${ch.old + h} → `, "#60748a"], [`g${gv}`, "#8a5a00"], ["+", "#60748a"], [`h${h}`, "#b34a14"], ["=", "#60748a"], [`${gv + h}`, M.dark]]
            : [[`g${gv}`, "#8a5a00"], [" + ", "#60748a"], [`h${h}`, "#b34a14"], [" = ", "#60748a"], [`${gv + h}`, M.dark]];
          const text = parts.map(p => p[0]).join(""), w = text.length * 9 + 22;
          x += Math.sign(dx) * Math.max(0, w / 2 - 33); /* a side tag grows away from the node, not over it */
          return `<rect x="${x - w / 2}" y="${y - 14}" width="${w}" height="28" rx="14" fill="${ch ? "#e5f6ec" : M.soft}" stroke="${ch ? "#1d8a5b" : M.colour}" stroke-width="2"/>`
            + `<text x="${x}" y="${y + 6}" class="pq-t">${parts.map(([s, c]) => `<tspan style="fill:${c}">${s}</tspan>`).join("")}</text>`;
        }
        const w = ch ? 96 : 66, text = ch ? `g ${ch.old} → ${f.g[n]}` : `g = ${f.g[n]}`;
        return `<rect x="${x - w / 2}" y="${y - 14}" width="${w}" height="28" rx="14" fill="${ch ? "#e5f6ec" : M.soft}" stroke="${ch ? "#1d8a5b" : M.colour}" stroke-width="2"/>`
          + `<text x="${x}" y="${y + 6}" class="pq-t" style="fill:${ch ? "#0b6f50" : M.dark}">${text}</text>`;
      };
      const checkText = (c, M) => {
        if (c.kind === "explored") return "explored";
        if (mode === "greedy") return c.kind === "new" ? `new: h ${G.h[c.n]}, g ${c.ng}` : "in queue";
        if (mode === "astar") {
          const h = G.h[c.n], f = c.ng + h;
          return c.kind === "new" ? `${c.ng}+${h}=${f} new` : c.kind === "better" ? `f ${f} < ${c.old + h}` : `f ${f} ≥ ${c.old + h}`;
        }
        const sum = `${c.base}+${c.c}=${c.ng}`;
        return c.kind === "new" ? `${sum} new` : c.kind === "better" ? `${sum} < ${c.old}` : `${sum} ≥ ${c.old}`;
      };
      const drawGraph = (f, M) => {
        const P = G.pos, out = [];
        const onPath = new Set((f.path || []).slice(1).map((n, i) => `${f.path[i]}|${n}`));
        const tree = new Set(Object.entries(f.parent).filter(([, p]) => p).map(([n, p]) => `${p}|${n}`));
        const checked = new Set(f.phase === "expand" ? f.checks.map(c => `${f.cur}|${c.n}`) : []);
        const has = (set, a, b) => set.has(`${a}|${b}`) || set.has(`${b}|${a}`);
        G.edges.forEach(([a, b, c]) => {
          const [x1, y1] = P[a], [x2, y2] = P[b];
          let stroke = "#c9d5df", w = 3, dash = "";
          if (has(onPath, a, b)) { stroke = M.colour; w = 9; }
          else if (has(checked, a, b)) { stroke = M.colour; w = 4; dash = 'stroke-dasharray="9 7"'; }
          else if (has(tree, a, b)) { stroke = M.colour; w = 4; dash = 'stroke-opacity=".45"'; }
          out.push(`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" stroke-width="${w}" stroke-linecap="round" ${dash}/>`);
          const mx = (x1 + x2) / 2, my = (y1 + y2) / 2, faint = false;
          out.push(`<rect x="${mx - 15}" y="${my - 14}" width="30" height="26" rx="6" fill="${faint ? "#f4f7f9" : "#fff"}" stroke="${faint ? "#d3dde5" : "#c5d4e0"}" ${faint ? 'stroke-dasharray="3 3"' : ""}/><text x="${mx}" y="${my + 5}" class="pq-t" style="fill:${faint ? "#8a9bab" : "#21374e"}">${c}</text>`);
        });
        const inQ = new Set(f.queue.map(q => q.n));
        Object.entries(P).forEach(([n, [x, y]]) => {
          let col = PLAIN;
          if (f.phase === "goal" && n === G.goal) col = GOALC;
          else if (f.explored.includes(n)) col = TEAL;
          else if (inQ.has(n) || (n === f.cur)) col = YELLOW;
          else if (n === G.goal) col = ["#eef9f2", "#1d8a5b"];
          if (n === f.cur) out.push(`<circle cx="${x}" cy="${y}" r="34" fill="none" stroke="${M.colour}" stroke-width="5" class="pq-pulse"/>`);
          out.push(`<circle cx="${x}" cy="${y}" r="25" fill="${col[0]}" stroke="${col[1]}" stroke-width="3"/><text x="${x}" y="${y + 7}" class="pq-n">${n}</text>`);
          const [dx, dy] = G.side[n];
          out.push(tag(n, x + dx, y + dy, f, M, dx));
          const c = f.phase === "expand" && f.checks.find(k => k.n === n);
          if (c) {
            const [cx, cy] = G.check[n], text = checkText(c, M), w = text.length * 9.4 + 20;
            const good = c.kind === "new" || c.kind === "better";
            out.push(`<rect x="${x + cx - w / 2}" y="${y + cy - 14}" width="${w}" height="27" rx="6" fill="${good ? "#21374e" : "#eef2f5"}"/><text x="${x + cx}" y="${y + cy + 5}" class="pq-c" style="fill:${good ? "#fff" : "#60748a"}">${text}</text>`);
          }
        });
        if (f.phase === "goal") {
          const [gx, gy] = P[G.goal];
          out.push(`<text x="${gx}" y="${gy + 92}" class="pq-n" style="fill:${M.dark};font-size:22px">cost ${f.g[G.goal]}</text>`);
        }
        $("svg").innerHTML = out.join("");
        $("svg").setAttribute("aria-label", `${M.name}, step ${at + 1}. ${$("say").textContent}`);
      };
      const way = p => p.join(" → ");
      const sumOf = p => p.slice(1).map((n, i) => G.edges.find(([a, b]) => (a === p[i] && b === n) || (b === p[i] && a === n))[2]);
      const explain = (f, M) => {
        const fv = n => `f = ${f.g[n]} + ${G.h[n]} = <b>${f.g[n] + G.h[n]}</b>`;
        if (mode === "astar") {
          if (f.phase === "init") return ["Start", `Put <b>${G.start}</b> into the queue with g = 0 and h = ${G.h[G.start]}, so <b>f = ${G.h[G.start]}</b>. The queue will always give out the node with the <b>smallest f = g + h</b>: the cost of the way behind plus the guess of the way ahead.`];
          if (f.phase === "pick") {
            const others = f.queue.slice(1).map(q => `${q.n} ${q.v}`).join(", ");
            return [`Visit ${f.visits + 1}: take the smallest f out`, `<b>${f.cur}</b>: ${fv(f.cur)} is the smallest f${others ? `, smaller than or equal to ${others}` : ""}. The best way through ${f.cur} costs at least ${f.g[f.cur] + G.h[f.cur]}.`];
          }
          if (f.phase === "goal") {
            const p = f.path, costs = sumOf(p);
            const rest = f.queue.filter(q => q.n !== f.cur).map(q => `${q.n} ${q.v}`).join(", ");
            return ["Goal: stop", `<b>${G.goal}</b> comes out of the queue with f = ${f.g[G.goal]} + 0 = ${f.g[G.goal]}.${rest ? ` Every node still waiting has f ≥ ${f.g[G.goal]} (${rest}), and h never overestimates, so <b>no cheaper way exists</b>.` : ""}<br><b>${way(p)}</b> = ${costs.join(" + ")} = <b>${f.g[G.goal]}</b>, after ${f.visits} visits.`];
          }
          const lines = f.checks.map(c => {
            if (c.kind === "explored") return `<li class="pq-skip"><b>${c.n}</b>: already explored → skip</li>`;
            const h = G.h[c.n], sum = `g = ${c.base} + ${c.c} = ${c.ng}, f = ${c.ng} + ${h} = <b>${c.ng + h}</b>`;
            if (c.kind === "new") return `<li><b>${c.n}</b>: ${sum} → new, add it${c.n === G.goal ? ". G is in the queue, but we <b>do not stop yet</b>: a node with a smaller f may still lead to a cheaper way." : ""}</li>`;
            if (c.kind === "better") return `<li class="pq-better"><b>${c.n}</b>: ${sum}, smaller than ${c.old + h} → <b>replace</b> it</li>`;
            return `<li class="pq-skip"><b>${c.n}</b>: ${sum}, not smaller than ${c.old + h} → keep ${c.old + h}</li>`;
          }).join("");
          return [`Visit ${f.visits}: look at the neighbours of ${f.cur}`, `<ul class="pq-list">${lines}</ul>`];
        }
        if (f.phase === "init") return ["Start", mode === "ucs"
          ? `Put <b>S</b> into the queue with <b>g = 0</b>: nothing is paid yet. The queue will always give out the node with the <b>smallest g</b>, the cheapest way found so far.`
          : `Put <b>S</b> into the queue with <b>h = ${G.h[G.start]}</b> and <b>g = 0</b>. Greedy sorts by <b>f(n) = h(n)</b>: the queue always gives out the node with the <b>smallest h</b>, the one that <em>looks</em> nearest to G. g is the cost of the way so far; greedy writes it down only to know what the path costs at the end.`];
        if (f.phase === "pick") {
          const others = f.queue.slice(1).map(q => `${q.n} ${q.v}`).join(", ");
          return [`Visit ${f.visits + 1}: take the smallest out`, mode === "ucs"
            ? `<b>${f.cur} (g = ${f.g[f.cur]})</b> has the smallest g${others ? `, smaller than ${others}` : ""}. It is the cheapest place that we know and have not explored.`
            : `<b>${f.cur} (h = ${G.h[f.cur]})</b> has the smallest h${others ? `, smaller than ${others}` : ""}. It <em>seems</em> nearest to G. Its g = ${f.g[f.cur]} (the cost of the way to ${f.cur}) is known, but greedy does not use g to choose.`];
        }
        if (f.phase === "goal") {
          const p = f.path, costs = sumOf(p);
          return ["Goal: stop", mode === "ucs"
            ? `<b>G</b> comes out of the queue with g = ${f.g[G.goal]}. Every other node in the queue costs at least as much, so <b>no cheaper way exists</b>.<br><b>${way(p)}</b> = ${costs.join(" + ")} = <b>${f.g[G.goal]}</b>, after ${f.visits} visits.`
            : `<b>G</b> comes out of the queue: h = 0. Greedy stops at once.<br><b>${way(p)}</b>: g(G) = ${costs.join(" + ")} = <b>${f.g[G.goal]}</b>, after only ${f.visits} visits. It had g all along but never used it to choose, so it cannot know whether a cheaper way exists.`];
        }
        const lines = f.checks.map(c => {
          if (c.kind === "explored") return `<li class="pq-skip"><b>${c.n}</b>: already explored → skip</li>`;
          if (mode === "greedy") return c.kind === "new"
            ? `<li><b>${c.n}</b>: new → add with <b>h = ${G.h[c.n]}</b> <span class="pq-aside">(g = g(${f.cur}) + ${c.c} = ${c.base} + ${c.c} = ${c.ng}: recorded, not used to sort)</span></li>`
            : `<li class="pq-skip"><b>${c.n}</b>: already in the queue → skip. Greedy never changes a value.</li>`;
          const sum = `g(${f.cur}) + ${c.c} = ${c.base} + ${c.c} = <b>${c.ng}</b>`;
          if (c.kind === "new") return `<li><b>${c.n}</b>: ${sum} → new, add it${c.n === G.goal ? ". G is in the queue, but we <b>do not stop yet</b>: a cheaper way may still come." : ""}</li>`;
          if (c.kind === "better") return `<li class="pq-better"><b>${c.n}</b>: ${sum}, cheaper than ${c.old} → <b>replace</b> ${c.old} by ${c.ng}</li>`;
          return `<li class="pq-skip"><b>${c.n}</b>: ${sum}, not cheaper than ${c.old} → keep ${c.old}</li>`;
        }).join("");
        return [`Visit ${f.visits}: look at the neighbours of ${f.cur}`, `<ul class="pq-list">${lines}</ul>`];
      };
      const draw = () => {
        const f = frames[at], M = MODES[mode];
        root.style.setProperty("--pq", M.colour);
        root.style.setProperty("--pq-soft", M.soft);
        root.style.setProperty("--pq-dark", M.dark);
        const [phase, say] = explain(f, M);
        $("phase").textContent = phase;
        $("say").innerHTML = say;
        drawGraph(f, M);
        $("qhead").innerHTML = `Priority queue, smallest <b>${M.key}</b> first`;
        const fresh = new Map(f.phase === "expand" ? f.checks.map(c => [c.n, c.kind]) : []);
        const q = f.phase === "goal" ? [{n: f.cur, v: mode === "ucs" ? f.g[f.cur] : mode === "greedy" ? G.h[f.cur] : f.g[f.cur] + G.h[f.cur], via: f.parent[f.cur]}].concat(f.queue.filter(x => x.n !== f.cur)) : f.queue;
        $("queue").innerHTML = q.length ? q.map((x, i) => {
          const out = (f.phase === "pick" || f.phase === "goal") && i === 0;
          const k = fresh.get(x.n), old = k === "better" ? f.checks.find(c => c.n === x.n).old : null;
          return `<div class="pq-chip ${out ? "out" : ""} ${k === "new" || k === "better" ? "fresh" : ""}">${out ? '<em>comes out</em>' : ""}<b>${x.n}</b><span>${M.key} ${old !== null ? `<s>${old}</s> ` : ""}${x.v}${mode === "greedy" && x.n in f.g ? ` <small class="pq-g">g ${f.g[x.n]}</small>` : ""}</span>${x.via ? `<small>via ${x.via}</small>` : "<small>start</small>"}</div>`;
        }).join("") : `<p class="c2-small">empty</p>`;
        $("explored").textContent = f.explored.length ? f.explored.join(", ") : "nothing yet";
        $("tagkey").innerHTML = mode === "ucs" ? `<b style="color:${M.dark}">g</b> = cost of the cheapest way found so far` : mode === "greedy" ? `<b style="color:${M.dark}">h</b> = guess of the cost still to G (sorts the queue) · <b style="color:#8a6d2a">g</b> = cost so far (recorded, not used to sort)` : `<b style="color:#8a5a00">g</b> cost so far + <b style="color:#b34a14">h</b> guess ahead = <b style="color:${M.dark}">f</b> priority; dashed tag: h of a place not reached yet`;
        $("count").textContent = `step ${at + 1} / ${frames.length}`;
        $("back").disabled = $("first").disabled = at === 0;
        $("next").disabled = at === frames.length - 1;
        $("play").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
        U.qa(root, "[data-mode]").forEach(b => b.classList.toggle("selected", b.dataset.mode === mode));
        if (f.phase === "goal") results[mode] = {cost: f.g[G.goal], visits: f.visits, path: way(f.path)};
        $("score").innerHTML = Object.entries(MODES).map(([k, m]) => `<div style="--c:${m.colour}"><span>${m.name}</span>${results[k] ? `<b>cost ${results[k].cost}</b><small>${results[k].visits} visits · ${results[k].path}</small>` : `<b>?</b><small>run it to the goal</small>`}</div>`).join("");
        const mine = mode === defaultMode;
        algoSteps.forEach((li, i) => li.classList.toggle("pq-on", mine && i + 1 === f.step));
        traceRows.forEach((tr, i) => tr.classList.toggle("pq-on", mine && i === f.row));
      };
      const load = m => {
        clock.stop();
        mode = m;
        frames = run(mode, G);
        at = 0;
        draw();
      };
      const go = d => {
        at = U.clamp(at + d, 0, frames.length - 1);
        if (at === frames.length - 1) clock.stop();
        draw();
      };
      root.addEventListener("click", e => {
        const m = e.target.closest("[data-mode]");
        const b = e.target.closest("[data-pq]");
        if (m) return load(m.dataset.mode);
        if (!b) return;
        const k = b.dataset.pq;
        if (k === "next") { clock.stop(); go(1); }
        else if (k === "back") { clock.stop(); go(-1); }
        else if (k === "first") { clock.stop(); at = 0; draw(); }
        else if (k === "play") {
          if (clock.running) clock.stop();
          else {
            if (at === frames.length - 1) at = 0;
            clock.start(() => go(1), U.reducedMotion() ? 2600 : 1900);
            go(0);
          }
          draw();
        }
      });
      load(defaultMode);
      return () => {
        clock.stop();
        algoSteps.forEach(li => li.classList.remove("pq-on"));
        traceRows.forEach(tr => tr.classList.remove("pq-on"));
      };
    };
  }

  Sims["k3-ucs"] = factory("ucs");
  Sims["k3-greedy"] = factory("greedy");
  Sims["k3-astar"] = factory("astar");
})();
