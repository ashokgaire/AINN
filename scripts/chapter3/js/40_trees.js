/* The order of BFS, DFS and iterative deepening on one small tree, and what the growth of a tree costs. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch3Logic;
  const T = L.TREE;
  const KINDS = {bfs: ["Breadth-first", "#2f7fd6", "Queue: the oldest node leaves first"], dfs: ["Depth-first", "#8e5bd8", "Stack: the newest node leaves first"], ids: ["Iterative deepening", "#0b858c", "Stack, with a limit that grows"]};

  Sims["k3-tree"] = function (root) {
    root.innerHTML = `
      <div class="c2-toolbar"><span class="c2-seg" role="group" aria-label="Algorithm">${Object.entries(KINDS).map(([k, [n, c]]) => `<button type="button" data-kind="${k}" style="--agent:${c}" class="s-alg"><b>${n}</b></button>`).join("")}</span>
        <button type="button" class="button-primary" data-t="run">▶ Run</button><button type="button" data-t="back">◀ Back</button><button type="button" data-t="step">Step ▶</button><button type="button" data-t="reset">Start again</button></div>
      <div class="t3-cols">
        <div class="t3-world"><svg viewBox="0 0 900 400" data-t="svg" role="group" aria-label="Tree with 15 nodes"></svg></div>
        <div class="c2-stack">
          <section class="c2-panel"><h4 data-t="box"></h4><div class="t3-chips" data-t="chips"></div></section>
          <section class="c2-panel"><h4>This step</h4><p class="t3-say" data-t="say" aria-live="polite"></p></section>
          <section class="c2-panel"><h4>Order of the visits</h4><div class="t3-order" data-t="order"></div>
            <div class="t3-kpi"><span><b data-t="total"></b> visits</span><span><b data-t="peak"></b> nodes in the largest frontier</span></div></section>
        </div>
      </div>`;
    const $ = n => U.q(root, `[data-t="${n}"]`);
    const clock = U.ticker();
    let kind = "bfs", goal = 11, shots, at;
    const pos = i => {
      const d = T.depth(i), n = 2 ** d, k = i - (n - 1);
      return [(900 / n) * (k + 0.5), 44 + d * 104];
    };
    const draw = () => {
      const s = shots[at];
      const seen = new Map(s.order.map((n, i) => [n, i + 1]));
      const wait = new Set(s.frontier);
      const line = new Set();
      if (s.found) for (let i = goal; i >= 0; i = i ? Math.floor((i - 1) / 2) : -1) line.add(i);
      $("svg").innerHTML = `${s.limit !== undefined ? `<rect x="4" y="4" width="892" height="${80 + s.limit * 104}" rx="18" fill="#0b858c" opacity=".09"/><text x="20" y="28" class="t3-limit">limit ${s.limit}</text>` : ""}
        ${Array.from({length: 14}, (_, i) => i + 1).map(i => {
          const [x1, y1] = pos(Math.floor((i - 1) / 2)), [x2, y2] = pos(i);
          return `<path d="M${x1} ${y1 + 24}L${x2} ${y2 - 24}" class="t3-edge ${line.has(i) ? "line" : ""}"/>`;
        }).join("")}
        ${Array.from({length: 15}, (_, i) => {
          const [x, y] = pos(i);
          return `<g class="t3-node ${s.now === i ? "now" : seen.has(i) ? "seen" : wait.has(i) ? "wait" : ""} ${line.has(i) ? "line" : ""}" data-node="${i}" tabindex="0" role="button" aria-label="Node ${T.names[i]}${i === goal ? ", the goal" : ""}" transform="translate(${x} ${y})"><circle r="24"/><text y="8">${T.names[i]}</text>${i === goal ? `<path d="M18 -42V-16M18 -42L38 -35L18 -28Z" fill="#1d8a5b" stroke="#1d8a5b" stroke-width="3" stroke-linejoin="round"/>` : ""}${seen.has(i) ? `<text class="n" x="-27" y="-17">${seen.get(i)}</text>` : ""}${kind === "ids" && s.count[i] > 1 ? `<text class="c" x="0" y="43">${s.count[i]} times</text>` : ""}</g>`;
        }).join("")}`;
      const list = kind === "bfs" ? s.frontier : [...s.frontier].reverse();
      $("box").textContent = KINDS[kind][2];
      $("chips").innerHTML = list.length ? `<small>next</small>${list.map((n, i) => `<span class="${i ? "" : "first"}">${T.names[n]}</span>`).join("")}` : "<small>empty</small>";
      $("say").innerHTML = s.text;
      $("order").textContent = s.order.map(i => T.names[i]).join(" ") || "–";
      $("total").textContent = s.total;
      $("peak").textContent = s.peak;
      U.qa(root, "[data-kind]").forEach(b => b.classList.toggle("selected", b.dataset.kind === kind));
      $("run").textContent = clock.running ? "❚❚ Pause" : "▶ Run";
      $("back").disabled = at === 0;
      $("step").disabled = at === shots.length - 1;
    };
    const make = () => {
      clock.stop();
      shots = L.treeTrace(kind, goal);
      at = 0;
      draw();
    };
    const step = () => {
      if (at >= shots.length - 1) clock.stop();
      else at += 1;
      if (at === shots.length - 1) clock.stop();
      draw();
    };
    const aim = e => {
      const n = e.target.closest("[data-node]");
      if (!n) return;
      goal = Number(n.dataset.node);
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
        clock.start(step, 750);
      }
      draw();
    });
    $("step").addEventListener("click", () => {
      clock.stop();
      step();
    });
    $("back").addEventListener("click", () => {
      clock.stop();
      at -= 1;
      draw();
    });
    $("reset").addEventListener("click", make);
    make();
    return () => clock.stop();
  };

  /* ---------- growth ---------- */
  const big = n => (n < 1e6 ? Math.round(n).toLocaleString("en-US") : `${(n / 10 ** Math.floor(Math.log10(n))).toFixed(1)} × 10<sup>${Math.floor(Math.log10(n))}</sup>`);
  const time = s => (s < 1e-3 ? "under 1 ms" : s < 1 ? `${Math.round(s * 1000)} ms` : s < 120 ? `${U.fmt(s, 1)} s` : s < 7200 ? `${Math.round(s / 60)} minutes` : s < 172800 ? `${Math.round(s / 3600)} hours` : s < 6.3e7 ? `${Math.round(s / 86400)} days` : s < 3.15e13 ? `${big(s / 3.15e7)} years` : "longer than a million years");
  const bytes = b => {
    const names = ["bytes", "kB", "MB", "GB", "TB", "PB", "EB"];
    let i = 0;
    while (b >= 1000 && i < 6) {
      b /= 1000;
      i += 1;
    }
    return b > 1e4 ? `${big(b)} ${names[i]}` : `${b < 10 && i ? U.fmt(b, 1) : Math.round(b)} ${names[i]}`;
  };
  Sims["k3-growth"] = function (root) {
    root.innerHTML = `
      <div class="g3-controls">
        ${[["b", "Branching factor b: moves in each state", 2, 12, 10], ["d", "Depth d of the nearest goal", 2, 16, 6], ["m", "Greatest depth m of the tree", 2, 30, 12]].map(([k, n, lo, hi, v]) => `<label class="c2-slider">${n}<input type="range" min="${lo}" max="${hi}" value="${v}" data-g="${k}"><output data-g="${k}-out">${v}</output></label>`).join("")}
      </div>
      <div class="g3-cards" data-g="cards"></div>
      <div class="c2-toolbar"><button type="button" data-set="10,6,12">A small puzzle</button><button type="button" data-set="3,16,30">Narrow, but deep</button><button type="button" data-set="10,12,12">Goal at the bottom</button></div>
      <p class="c2-small">Worst case. Assumptions: one million nodes per second, 1 kB of memory for each stored node. DFS and iterative deepening store only one path and the nodes waiting beside it; Simulation 4a shows this step by step.</p>`;
    const $ = n => U.q(root, `[data-g="${n}"]`);
    const draw = () => {
      const b = Number($("b").value), d = Number($("d").value);
      if (Number($("m").value) < d) $("m").value = d;
      const m = Number($("m").value);
      for (const k of ["b", "d", "m"]) $(`${k}-out`).textContent = $(k).value;
      const g = L.growth(b, d, m);
      const scale = v => U.clamp((Math.log10(v + 1) / 20) * 100, 1.5, 100);
      $("cards").innerHTML = ["bfs", "dfs", "ids"].map(k => {
        const memory = g[k].memory * 1000;
        const note = {bfs: memory > 1.6e10 ? "The memory is full long before the time is over." : "It finds a shortest way, and the memory still fits.", dfs: m > d ? "Unlucky, it searches everything below wrong nodes first." : "Little memory, and here not more work than BFS.", ids: `It repeats the upper levels, but that is only ${Math.round((g.ids.nodes / g.bfs.nodes - 1) * 100)}% more work than BFS.`}[k];
        return `<article style="--agent:${KINDS[k][1]}"><h5>${KINDS[k][0]}</h5>
          <div><span>Time</span><b>${time(g[k].nodes / 1e6)}</b><i><em style="width:${scale(g[k].nodes)}%"></em></i><small>${big(g[k].nodes)} nodes</small></div>
          <div><span>Memory</span><b class="${memory > 1.6e10 ? "c2-bad" : ""}">${bytes(memory)}</b><i><em style="width:${scale(g[k].memory)}%"></em></i><small>${big(g[k].memory)} stored nodes</small></div><p>${note}</p></article>`;
      }).join("");
    };
    root.addEventListener("input", draw);
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-set]");
      if (!b) return;
      const [x, y, z] = b.dataset.set.split(",");
      $("b").value = x;
      $("m").value = z;
      $("d").value = y;
      draw();
    });
    draw();
    return () => {};
  };
})();
