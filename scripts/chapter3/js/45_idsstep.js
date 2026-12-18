/* Iterative deepening, step by step, on the example tree of the slide (positions and children come from Python).
   Every round is a depth-limited DFS with a stack; when a round ends with a cutoff, the limit grows by one and
   everything starts again at S. Next to it: the visit orders of BFS, DFS and IDS on the same tree. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const PINK = "#d6336c", BLUE = "#2f7fd6", VIOLET = "#8e5bd8";
  const TEAL = ["#8fcfcb", "#2f8f89"], YELLOW = ["#f2b632", "#9c6509"], GOALC = ["#bfe8cf", "#1d8a5b"], PLAIN = ["#ffffff", "#9fb3c4"], FADED = ["#f1f4f7", "#d3dbe3"];

  function orders(T) {
    const bfs = [], q = [T.root];
    while (q.length) { const n = q.shift(); bfs.push(n); if (n === T.goal) break; q.push(...(T.kids[n] || [])); }
    const dfs = [], st = [T.root];
    while (st.length) { const n = st.pop(); dfs.push(n); if (n === T.goal) break; st.push(...(T.kids[n] || []).slice().reverse()); }
    return {bfs, dfs};
  }

  function run(T) {
    const frames = [], rounds = [];
    for (let limit = 0; limit < 10; limit += 1) {
      const order = [], stack = [{n: T.root, d: 0, path: [T.root]}];
      let cut = false;
      const snap = extra => frames.push(Object.assign({limit, order: order.slice(), stack: stack.map(s => ({n: s.n, d: s.d})), rounds: rounds.map(r => r.slice())}, extra));
      snap({phase: "start", step: limit === 0 ? 1 : 2});
      while (stack.length) {
        const {n, d, path} = stack.pop();
        order.push(n);
        const kids = T.kids[n] || [];
        if (n === T.goal) {
          rounds.push(order.slice());
          snap({phase: "found", cur: n, d, path, step: 3, rounds: rounds.map(r => r.slice())});
          return frames;
        }
        let what;
        if (!kids.length) what = "leaf";
        else if (d >= limit) { what = "cutoff"; cut = true; }
        else {
          what = "push";
          kids.slice().reverse().forEach(k => stack.push({n: k, d: d + 1, path: path.concat(k)}));
        }
        snap({phase: "visit", cur: n, d, kids, what, step: 2});
      }
      rounds.push(order.slice());
      snap({phase: "end", cut, step: cut ? 4 : 3, rounds: rounds.map(r => r.slice())});
      if (!cut) return frames;
    }
    return frames;
  }

  Sims["k3-ids"] = function (root) {
    const T = JSON.parse(U.q(root, "script[data-tree]").textContent);
    T.kids = {};
    T.edges.forEach(([a, b]) => (T.kids[a] = T.kids[a] || []).push(b));
    T.depth = {[T.root]: 0};
    T.edges.forEach(([a, b]) => { T.depth[b] = T.depth[a] + 1; });
    const slide = root.closest(".slide") || document;
    const algoSteps = U.qa(slide, ".k3-algo li");
    const traceRows = U.qa(slide, ".k3-trace tbody tr");
    const {bfs, dfs} = orders(T);
    const frames = run(T);
    let at = 0;
    const clock = U.ticker();
    root.innerHTML = `
      <div class="c2-toolbar pq-bar"><span class="ids-kind"><b>Uninformed search.</b> Inside a round: DFS with a stack. Around it: a loop over the limit 0, 1, 2, …</span>
        <span class="pq-nav"><button type="button" data-pq="first" aria-label="Back to the start">⏮</button><button type="button" data-pq="back">◀ Back</button>
        <button type="button" class="button-primary" data-pq="next">Next step ▶</button><button type="button" data-pq="round">⏭ Next round</button><button type="button" data-pq="play">▶ Play</button><b data-pq="count"></b></span></div>
      <div class="ids-cols">
        <div class="pq-graph"><svg viewBox="0 0 960 380" data-pq="svg" role="img"></svg>
          <div class="pq-legend"><span><i style="background:${YELLOW[0]};border-color:${YELLOW[1]}"></i>on the stack</span><span><i style="background:${TEAL[0]};border-color:${TEAL[1]}"></i>visited in this round</span><span><i style="background:${FADED[0]};border-color:${FADED[1]}"></i>below the limit: not allowed</span><span><i class="pq-ring" style="border-color:${PINK}"></i>now</span></div></div>
        <div class="ids-panels">
          <section class="c2-panel"><h4>Stack <small>(top first)</small></h4><div class="ids-stack" data-pq="stack"></div></section>
          <section class="c2-panel pq-say" style="--pq:${PINK}"><h4 data-pq="phase"></h4><div data-pq="say" aria-live="polite"></div></section>
        </div>
      </div>
      <section class="c2-panel ids-orders"><h4>Same tree, three searches: the order of the visits</h4>
        <div class="ids-row" style="--c:${BLUE}"><span><b>BFS</b> queue</span><div>${bfs.map(n => `<i>${n}</i>`).join("")}</div><em>${bfs.length} visits · memory: a whole level</em></div>
        <div class="ids-row" style="--c:${VIOLET}"><span><b>DFS</b> stack</span><div>${dfs.map(n => `<i>${n}</i>`).join("")}</div><em>${dfs.length} visits · memory: one path</em></div>
        <div class="ids-row" style="--c:${PINK}"><span><b>IDS</b> stack + limit</span><div data-pq="idsrow"></div><em data-pq="idsinfo"></em></div>
      </section>`;
    const $ = n => U.q(root, `[data-pq="${n}"]`);
    const Y = d => 52 + 88 * d;

    const draw = () => {
      const f = frames[at], P = T.pos, out = [];
      const inStack = new Set(f.stack.map(s => s.n)), done = new Set(f.order);
      const path = f.phase === "found" ? new Set(f.path.slice(1).map((n, i) => `${f.path[i]}|${n}`)) : new Set();
      T.edges.forEach(([a, b]) => {
        const below = T.depth[b] > f.limit;
        const on = path.has(`${a}|${b}`);
        out.push(`<line x1="${P[a][0]}" y1="${P[a][1]}" x2="${P[b][0]}" y2="${P[b][1]}" stroke="${on ? "#1d8a5b" : below ? "#dfe5eb" : "#9fb3c4"}" stroke-width="${on ? 8 : 3}" stroke-linecap="round" ${below ? 'stroke-dasharray="5 6"' : ""}/>`);
      });
      const ly = Y(f.limit) + 44;
      out.push(`<rect x="0" y="${ly}" width="960" height="${380 - ly}" fill="#fbe7ee" opacity=".45"/>`);
      out.push(`<line x1="10" y1="${ly}" x2="950" y2="${ly}" stroke="${PINK}" stroke-width="3" stroke-dasharray="10 7"/>`);
      out.push(`<text x="16" y="${ly - 10}" class="pq-t" style="fill:${PINK};text-anchor:start">limit ${f.limit}</text><text x="16" y="372" class="pq-c" style="fill:${PINK};text-anchor:start">${f.limit < 3 ? "below the line: not visited in this round" : ""}</text>`);
      for (let d = 0; d <= 3; d += 1) out.push(`<text x="952" y="${Y(d) + 6}" class="pq-c" style="fill:#8a9bab;text-anchor:end">depth ${d}</text>`);
      Object.entries(P).forEach(([n, [x, y]]) => {
        let col = PLAIN;
        if (T.depth[n] > f.limit) col = FADED;
        if (inStack.has(n)) col = YELLOW;
        if (done.has(n)) col = TEAL;
        if (f.phase === "found" && n === T.goal) col = GOALC;
        if (n === f.cur && f.phase !== "end") out.push(`<circle cx="${x}" cy="${y}" r="33" fill="none" stroke="${PINK}" stroke-width="5" class="pq-pulse"/>`);
        out.push(`<circle cx="${x}" cy="${y}" r="24" fill="${col[0]}" stroke="${col[1]}" stroke-width="3"/><text x="${x}" y="${y + 7}" class="pq-n" style="${col === FADED ? "fill:#a7b3bf" : ""}">${n}</text>`);
        const i = f.order.indexOf(n);
        if (i >= 0) out.push(`<circle cx="${x + 23}" cy="${y - 22}" r="12" fill="${PINK}"/><text x="${x + 23}" y="${y - 17}" class="pq-c" style="fill:#fff;font-size:13px">${i + 1}</text>`);
        if (n === T.goal && f.phase !== "found") out.push(`<text x="${x}" y="${y + 46}" class="pq-c" style="fill:#1d8a5b">goal</text>`);
      });
      $("svg").innerHTML = out.join("");

      const roundNo = f.rounds.length + (f.phase === "found" || f.phase === "end" ? 0 : 1);
      let phase, say;
      if (f.phase === "start") {
        phase = `Round ${roundNo}: limit ${f.limit}`;
        say = f.limit === 0
          ? `Start with <b>limit 0</b>: the search may look only at S itself. Put S on the stack.`
          : `<b>Forget everything</b> from the last round and start again at S, now with <b>limit ${f.limit}</b>. The pink line moved one level down, so one more level is allowed.`;
      } else if (f.phase === "visit") {
        phase = `Round ${roundNo} (limit ${f.limit}): visit ${f.order.length}`;
        const head = `Pop <b>${f.cur}</b> from the top of the stack. Depth ${f.d}. It is not the goal.`;
        say = f.what === "push" ? `${head}<br>Depth ${f.d} &lt; limit ${f.limit}, so push its children <b>${f.kids.slice().reverse().join(", ")}</b> (the left child ends on top).`
          : f.what === "cutoff" ? `${head}<br>Depth ${f.d} = limit ${f.limit}: <b>cutoff</b>. Its children ${f.kids.join(", ")} lie below the line and are not pushed. Remember: a deeper round may find more.`
          : `${head}<br>It has no children: nothing to push.`;
      } else if (f.phase === "end") {
        phase = `Round ${roundNo} is over`;
        say = f.cut ? `The stack is empty, but there was a <b>cutoff</b>: the limit stopped us. So the goal may be deeper. Set <b>limit = ${f.limit + 1}</b> and start again.`
          : `The stack is empty and nothing was cut off: there is <b>no goal</b> in this tree. Return failure.`;
      } else {
        phase = "Goal found: stop";
        const total = f.rounds.reduce((s, r) => s + r.length, 0);
        say = `Pop <b>${f.cur}</b>: it is the goal. Path <b>${f.path.join(" → ")}</b>, ${f.path.length - 1} steps: the shortest, as with BFS, because the first round that reaches G has limit = depth of G.<br>Visits: ${f.rounds.map(r => r.length).join(" + ")} = <b>${total}</b>. BFS needed ${bfs.length}, DFS ${dfs.length}. The extra visits are the price for a stack that holds only one path.`;
      }
      $("phase").textContent = phase;
      $("say").innerHTML = say;
      $("stack").innerHTML = f.stack.length ? f.stack.slice().reverse().map((s, i) => `<div class="ids-item ${i ? "" : "top"}"><b>${s.n}</b><span>depth ${s.d}</span>${i ? "" : "<em>top: leaves next</em>"}</div>`).join("") : `<p class="c2-small">empty</p>`;
      const current = f.phase === "found" || f.phase === "end" ? null : f.order;
      const done2 = f.rounds.map((r, k) => `<span class="ids-round"><small>limit ${k}</small>${r.map(n => `<i>${n}</i>`).join("")}</span>`);
      if (current) done2.push(`<span class="ids-round now"><small>limit ${f.limit}</small>${current.map(n => `<i>${n}</i>`).join("") || "<i class=ghost>…</i>"}</span>`);
      $("idsrow").innerHTML = done2.join("");
      const total = f.rounds.reduce((s, r) => s + r.length, 0) + (current ? current.length : 0);
      $("idsinfo").textContent = `${total} visits so far · memory: one path`;
      $("count").textContent = `step ${at + 1} / ${frames.length}`;
      $("back").disabled = $("first").disabled = at === 0;
      $("next").disabled = $("round").disabled = at === frames.length - 1;
      $("play").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
      $("svg").setAttribute("aria-label", `Iterative deepening, ${phase}. ${$("say").textContent}`);
      algoSteps.forEach((li, i) => li.classList.toggle("pq-on", i + 1 === f.step));
      traceRows.forEach((tr, i) => tr.classList.toggle("pq-on", i === f.limit));
    };
    const go = d => {
      at = U.clamp(at + d, 0, frames.length - 1);
      if (at === frames.length - 1) clock.stop();
      draw();
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-pq]");
      if (!b) return;
      const k = b.dataset.pq;
      if (k !== "play") clock.stop();
      if (k === "next") go(1);
      else if (k === "back") go(-1);
      else if (k === "first") { at = 0; draw(); }
      else if (k === "round") {
        const L = frames[at].limit;
        while (at < frames.length - 1 && (frames[at].limit === L)) at += 1;
        draw();
      } else if (k === "play") {
        if (clock.running) clock.stop();
        else {
          if (at === frames.length - 1) at = 0;
          clock.start(() => go(1), U.reducedMotion() ? 2600 : 1700);
        }
        draw();
      }
    });
    draw();
    return () => {
      clock.stop();
      algoSteps.forEach(li => li.classList.remove("pq-on"));
      traceRows.forEach(tr => tr.classList.remove("pq-on"));
    };
  };
})();
