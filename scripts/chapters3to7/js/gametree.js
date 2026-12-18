/* A game tree, one step at a time: minimax, and the same with alpha-beta pruning.
   MAX wants a large number and MIN a small one. The slides and Lab 4 of Chapter 3 use the same page. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const INF = Infinity;
  const show = v => (v === INF ? "+∞" : v === -INF ? "−∞" : String(v).replace("-", "−"));

  /* shape [3, 3]: the root has 3 moves and every answer 3 more. Nodes are numbered level by level. */
  const build = (shape, leaves) => {
    const nodes = [];
    let level = [{id: 0, depth: 0, kids: [], parent: null}];
    nodes.push(level[0]);
    shape.forEach((width, d) => {
      level = level.flatMap(node => Array.from({length: width}, () => {
        const kid = {id: nodes.length, depth: d + 1, kids: [], parent: node.id};
        nodes.push(kid);
        node.kids.push(kid.id);
        return kid;
      }));
    });
    level.forEach((leaf, i) => Object.assign(leaf, {leaf: i, value: leaves[i]}));
    return nodes;
  };
  /* Every step of the search as a list of snapshots, so that the class can also go back. */
  const trace = (nodes, pruning) => {
    const name = id => (id === 0 ? "the root" : `node ${letter(nodes, id)}`);
    const values = {}, windows = {}, cut = new Set(), seen = new Set(), best = {}, out = [], partial = {}, done = [];
    const snap = (at, text, kind = "") => out.push({at, text, kind, values: {...values}, windows: {...windows}, cut: new Set(cut), seen: new Set(seen), best: {...best},
      partial: JSON.parse(JSON.stringify(partial)), done: done.slice()});
    /* "max(3, 2, 2) = 3", or with cuts "min(2, ✂, ✂) ≤ 2": the calculation written beside a triangle */
    const finish = (id, max, value, pruned) => {
      const got = partial[id];
      done.push({id, max, text: `${max ? "max" : "min"}(${got.join(", ")})`, value, bound: pruned ? (max ? "≥" : "≤") : "="});
    };
    const drop = id => {
      cut.add(id);
      nodes[id].kids.forEach(drop);
    };
    const visit = (id, alpha, beta) => {
      const node = nodes[id];
      if (node.leaf !== undefined) {
        seen.add(id);
        values[id] = node.value;
        snap(id, `The game ends here. Its value is <b>${show(node.value)}</b>.`);
        return node.value;
      }
      const max = node.depth % 2 === 0;
      let value = max ? -INF : INF;
      if (pruning) windows[id] = [alpha, beta];
      partial[id] = [];
      snap(id, pruning ? `Enter ${name(id)}, <b>${max ? "MAX" : "MIN"}</b> chooses. Window: α = ${show(alpha)}, β = ${show(beta)}.` : `Enter ${name(id)}. Here <b>${max ? "MAX" : "MIN"}</b> chooses, so it will take the <b>${max ? "largest" : "smallest"}</b> value below.`);
      for (const [i, kid] of node.kids.entries()) {
        const got = visit(kid, alpha, beta);
        partial[id].push(show(got));
        const better = max ? got > value : got < value;
        if (better) {
          value = got;
          best[id] = kid;
        }
        values[id] = value;
        if (pruning) {
          if (max) alpha = Math.max(alpha, value);
          else beta = Math.min(beta, value);
          windows[id] = [alpha, beta];
        }
        const rest = node.kids.slice(i + 1);
        if (pruning && alpha >= beta && rest.length) {
          rest.forEach(drop);
          rest.forEach(() => partial[id].push("✂"));
          finish(id, max, value, true);
          snap(id, max
            ? `Back at ${name(id)}: MAX has <b>${show(value)}</b> already. MIN has a better choice higher up (β = ${show(beta)}) and will never come here. <b>Cut.</b>`
            : `Back at ${name(id)}: MIN can push the value down to <b>${show(value)}</b>. MAX already has ${show(alpha)} higher up and will never come here. <b>Cut.</b>`, "cut");
          return value;
        }
        if (!rest.length) finish(id, max, value, false);
        snap(id, `Back at ${name(id)} with ${show(got)}. ${better ? `The best for <b>${max ? "MAX" : "MIN"}</b> is now <b>${show(value)}</b>.` : `${show(value)} stays the best for <b>${max ? "MAX" : "MIN"}</b>.`}${rest.length ? "" : ` All moves are known: <b>${max ? "max" : "min"}(${partial[id].join(", ")}) = ${show(value)}</b>.`}`);
      }
      return value;
    };
    const value = visit(0, -INF, INF);
    snap(0, `Finished. With best play of both sides the value is <b>${show(value)}</b>. MAX plays <b>${letter(nodes, best[0])}</b>. ${seen.size} of ${nodes.filter(n => n.leaf !== undefined).length} leaves were looked at.`, "end");
    return out;
  };
  const letter = (nodes, id) => (nodes[id].leaf === undefined ? "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[id - 1] : `${letter(nodes, nodes[id].parent)}${nodes[nodes[id].parent].kids.indexOf(id) + 1}`);
  Ch2.gametreeLogic = {build, trace};

  Ch2.gametree = function (root) {
    const cfg = U.config(root);
    const trees = cfg.trees;
    const host = document.createElement("div");
    const modes = cfg.modes || ["minimax", "alphabeta"];
    host.innerHTML = `<div data-s="guide"></div>
      <div class="c2-toolbar">
        ${modes.length > 1 ? `<span class="c2-seg" role="group" aria-label="Algorithm"><button type="button" data-mode="minimax" style="--agent:#2f7fd6" class="s-alg"><b>Minimax</b></button><button type="button" data-mode="alphabeta" style="--agent:#0f9d76" class="s-alg"><b>With alpha–beta</b></button></span>` : ""}
        <button type="button" class="button-primary" data-do="run">▶ Run</button><button type="button" data-do="back">◀ Back</button><button type="button" data-do="step">Step ▶</button><button type="button" data-do="reset">Start again</button>
      </div>
      <div class="c2-toolbar" data-s="tools"><label class="c2-field c2-inline">Tree <select data-s="tree">${Object.keys(trees).map(t => `<option>${t}</option>`).join("")}</select></label>
        <button type="button" data-do="random">New random numbers</button><button type="button" data-do="best">Best moves first</button><button type="button" data-do="worst">Worst moves first</button>
        <span data-s="edit" hidden><label class="c2-field c2-inline"><span data-s="edit-name"></span> <input type="number" min="-99" max="99" data-s="value" class="gt-input"></label></span></div>
      <div class="gt-world"><svg data-s="svg" role="img" aria-label="Game tree"></svg></div>
      <section class="c2-panel gt-trace"><h4>Trace: the values travel up <small>(in the order they become known)</small></h4><div class="c2-table-wrap"><table class="c2-table"><thead><tr><th>#</th><th>Node</th><th>Chooses</th><th>Calculation</th></tr></thead><tbody data-s="trace"></tbody></table></div></section>
      <div class="c2-cols gt-cols">
        <section class="c2-panel"><h4>This step</h4><div class="cl-log" data-s="log" aria-live="polite"></div></section>
        <section class="c2-panel"><h4>Leaves that were looked at</h4><div class="c2-table-wrap"><table class="c2-table"><thead><tr><th>Tree</th><th>Search</th><th>Value</th><th>Move</th><th>Leaves</th></tr></thead><tbody data-s="rows"></tbody></table></div></section>
      </div>`;
    root.appendChild(host);
    const $ = n => U.q(host, `[data-s="${n}"]`);
    const clock = U.ticker();
    let mode = modes[0], tree = cfg.tree || Object.keys(trees)[0], leaves = [...trees[tree].leaves], nodes, shots, at, rows = [], picked = null, ran = new Set(), seed = 1, label = "";

    const make = () => {
      clock.stop();
      nodes = build(trees[tree].shape, leaves);
      shots = trace(nodes, mode === "alphabeta");
      at = -1;
      draw();
    };
    const place = () => {
      const bottom = nodes.filter(n => n.leaf !== undefined);
      const depth = trees[tree].shape.length;
      const W = 1000, gap = W / bottom.length, rowH = depth > 2 ? 92 : 124;
      const pos = {};
      bottom.forEach((n, i) => (pos[n.id] = [gap * (i + 0.5), 46 + depth * rowH]));
      for (let d = depth - 1; d >= 0; d -= 1) nodes.filter(n => n.depth === d).forEach(n => (pos[n.id] = [n.kids.reduce((s, k) => s + pos[k][0], 0) / n.kids.length, 46 + d * rowH]));
      return {pos, W, H: 46 + depth * rowH + 46, depth, rowH};
    };
    const draw = () => {
      const {pos, W, H, depth, rowH} = place();
      /* room for the calculation beside a triangle: the gap to the next node of the same level */
      const room = {};
      for (let d = 0; d < depth; d += 1) {
        const level = nodes.filter(n => n.depth === d).map(n => pos[n.id][0]).sort((a, b) => a - b);
        const gap = level.length > 1 ? Math.min(...level.slice(1).map((x, i) => x - level[i])) : W;
        nodes.filter(n => n.depth === d).forEach(n => (room[n.id] = gap));
      }
      const now = at < 0 ? {values: {}, windows: {}, cut: new Set(), seen: new Set(), best: {}, at: null, text: "Nothing is known yet. MAX moves first and wants a large number. Press <b>Step</b>, or guess the value of the root first.", kind: ""} : shots[at];
      const ended = now.kind === "end";
      const line = new Set();
      if (ended) for (let id = 0; now.best[id] !== undefined; id = now.best[id]) line.add(now.best[id]);
      const svg = $("svg");
      svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
      const edges = nodes.filter(n => n.parent !== null).map(n => {
        const [x1, y1] = pos[n.parent], [x2, y2] = pos[n.id];
        const cut = now.cut.has(n.id);
        const first = cut && !now.cut.has(n.parent);
        const mx = x1 + (x2 - x1) * 0.55, my = y1 + (y2 - y1) * 0.55;
        return `<path d="M${x1} ${y1 + 18}L${x2} ${y2 - 18}" class="gt-edge ${cut ? "cut" : ""} ${line.has(n.id) ? "line" : ""}"/>${first ? `<path d="M${mx - 15} ${my + 5}L${mx + 15} ${my - 5}" class="gt-knife"/>` : ""}`;
      }).join("");
      const dots = nodes.map(n => {
        const [x, y] = pos[n.id];
        const v = now.values[n.id];
        const state = `${now.at === n.id && !ended ? "now" : ""} ${now.cut.has(n.id) ? "cut" : ""} ${line.has(n.id) || (ended && n.id === 0) ? "line" : ""}`;
        if (n.leaf !== undefined) return `<g class="gt-leaf ${state} ${now.seen.has(n.id) ? "seen" : ""} ${picked === n.id ? "picked" : ""}" data-leaf="${n.id}" transform="translate(${x} ${y})"><rect x="-21" y="-18" width="42" height="36" rx="7"/><text y="7">${show(n.value)}</text></g>`;
        const max = n.depth % 2 === 0;
        const win = now.windows[n.id];
        return `<g class="gt-node ${max ? "max" : "min"} ${state}" transform="translate(${x} ${y})"><path d="${max ? "M0 -27L33 20H-33Z" : "M0 25L33 -20H-33Z"}"/><text y="${max ? 13 : 2}">${v === undefined ? "?" : show(v)}</text>${n.id && depth < 4 || n.id && n.depth < 3 ? `<text class="name" x="-38" y="${max ? 4 : -4}">${letter(nodes, n.id)}</text>` : ""}${win ? `<text class="win" x="40" y="-3">α ${show(win[0])}</text><text class="win" x="40" y="14">β ${show(win[1])}</text>` : ""}${calc(n, now, max, win, room[n.id])}</g>`;
      }).join("");
      const who = Array.from({length: depth}, (_, d) => `<text class="gt-who ${d % 2 ? "min" : "max"}" x="6" y="${46 + d * rowH + 6}">${d % 2 ? "MIN" : "MAX"}</text>`).join("");
      svg.innerHTML = edges + who + dots;
      $("log").innerHTML = `<span class="${now.kind === "cut" ? "gt-cutnote" : ""}">${now.text}</span>`;
      const done = now.done || [];
      $("trace").innerHTML = done.map((r, i) => `<tr class="${i === done.length - 1 && now.at === r.id ? "gt-last" : ""}"><td>${i + 1}</td><td>${r.id === 0 ? "root" : letter(nodes, r.id)}</td><td>${r.max ? "MAX" : "MIN"}</td><td><b>${r.text} ${r.bound} ${show(r.value)}</b></td></tr>`).join("") || `<tr><td colspan="4">No node is finished yet. A node is finished when all its children are known.</td></tr>`;
      $("rows").innerHTML = rows.map(r => `<tr><td>${r.tree}</td><td>${r.mode}</td><td><b>${show(r.value)}</b></td><td>${r.move}</td><td><b>${r.seen}</b> of ${r.all}</td></tr>`).join("") || `<tr><td colspan="5">No search is finished yet.</td></tr>`;
      U.qa(host, "[data-mode]").forEach(b => b.classList.toggle("selected", b.dataset.mode === mode));
      U.q(host, '[data-do="run"]').textContent = clock.running ? "❚❚ Pause" : "▶ Run";
      U.q(host, '[data-do="back"]').disabled = at < 0;
      U.q(host, '[data-do="step"]').disabled = at === shots.length - 1;
      $("edit").hidden = picked === null;
      if (picked !== null) {
        $("edit-name").textContent = `Leaf ${letter(nodes, picked)} =`;
        if (document.activeElement !== $("value")) $("value").value = nodes[picked].value;
      }
    };
    const calc = (n, now, max, win, gap) => {
      const got = now.partial && now.partial[n.id];
      if (!got || gap < 200) return "";
      const fin = (now.done || []).find(r => r.id === n.id);
      const open = n.kids.length - got.length;
      const text = fin ? `${fin.text} ${fin.bound} ${show(fin.value)}` : `${max ? "max" : "min"}(${got.concat(Array(open).fill("…")).join(", ")})`;
      return `<text class="calc ${max ? "max" : "min"} ${fin ? "fin" : ""}" x="40" y="${win ? 33 : max ? 10 : 0}">${text}</text>`;
    };
    const step = () => {
      if (at >= shots.length - 1) return clock.stop();
      at += 1;
      if (shots[at].kind === "end") {
        clock.stop();
        const s = shots[at];
        const row = {tree: tree + label, mode: mode === "minimax" ? "Minimax" : "Alpha–beta", value: s.values[0], move: letter(nodes, s.best[0]), seen: s.seen.size, all: leaves.length};
        if (!rows.some(r => r.tree === row.tree && r.mode === row.mode && r.seen === row.seen && r.value === row.value)) rows = [row, ...rows].slice(0, 6);
        ran.add(mode).add(`${mode}${label}`);
        draw();
        if ((guide.now?.need || []).every(n => ran.has(n))) guide.finish();
        return;
      }
      draw();
    };
    /* Sort the moves of every node by their true value. Good order first gives many cuts. */
    const sort = good => {
      const value = (id, flip) => {
        const n = nodes[id];
        if (n.leaf !== undefined) return {v: n.value, leaves: [n.value]};
        const max = n.depth % 2 === 0;
        const kids = n.kids.map(k => value(k, flip)).sort((a, b) => (max === flip ? b.v - a.v : a.v - b.v));
        return {v: kids.map(k => k.v).reduce((a, b) => (max ? Math.max(a, b) : Math.min(a, b))), leaves: kids.flatMap(k => k.leaves)};
      };
      leaves = value(0, good).leaves;
      label = good ? ", best first" : ", worst first";
      picked = null;
      make();
    };
    const load = (name, e = {}) => {
      tree = name;
      leaves = [...trees[tree].leaves];
      label = "";
      picked = null;
      $("tree").value = tree;
      mode = e.mode || mode;
      make();
      if (e.sort) sort(e.sort === "best");
    };
    const guide = U.guide($("guide"), {
      experiments: cfg.experiments || [],
      open(e) {
        ran = new Set();
        rows = [];
        load(e ? e.tree : tree, e || {});
      },
    });
    host.addEventListener("click", event => {
      const leaf = event.target.closest("[data-leaf]");
      const b = event.target.closest("button");
      if (leaf && !guide.now) {
        picked = Number(leaf.dataset.leaf);
        draw();
        $("value").value = nodes[picked].value;
        $("value").focus();
        $("value").select();
        return;
      }
      if (!b) return;
      if (b.dataset.mode) {
        mode = b.dataset.mode;
        make();
      } else if (b.dataset.do === "run") {
        if (clock.running) clock.stop();
        else if (guide.allow()) {
          if (at === shots.length - 1) at = -1;
          clock.start(step, nodes.length > 20 ? 330 : 700);
        }
        draw();
      } else if (b.dataset.do === "step") {
        if (!guide.allow()) return;
        clock.stop();
        step();
      } else if (b.dataset.do === "back") {
        clock.stop();
        at -= 1;
        draw();
      } else if (b.dataset.do === "reset") make();
      else if (b.dataset.do === "random") {
        seed += 1;
        const random = U.rng(seed);
        leaves = leaves.map(() => Math.floor(random() * 20));
        label = `, random ${seed - 1}`;
        picked = null;
        make();
      } else if (b.dataset.do === "best") sort(true);
      else if (b.dataset.do === "worst") sort(false);
    });
    $("value").addEventListener("input", e => {
      const v = Number(e.target.value);
      if (e.target.value === "" || !Number.isFinite(v)) return;
      leaves[nodes[picked].leaf] = U.clamp(Math.round(v), -99, 99);
      label = ", changed";
      make();
    });
    $("tree").addEventListener("change", e => load(e.target.value));
    const first = guide.now;
    load(first ? first.tree : tree, first || {});
    return () => clock.stop();
  };
})();
