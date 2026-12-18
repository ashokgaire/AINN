/* Inside minimax and alpha–beta (data from chapter3_inside.py): the tree, the call stack and the α–β window, step by step.
   Every call is a row on the stack. α and β are copied DOWN into a child; v comes back UP. MAX raises α, MIN lowers β.
   When α ≥ β the other children are cut. The rule that applies in each frame lights up. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const BLUE = "#1f63ad", ORANGE = "#b34a14", GREEN = "#1d8a5b", RED = "#b3261e", INK = "#21374e", RING = "#d68a00", GREY = "#9fb3c4";
  const INF = Infinity;
  const num = v => (v === INF ? "+∞" : v === -INF ? "−∞" : String(v).replace("-", "−"));

  const RULES = {
    alphabeta: [
      ["↓", "<b>Call</b> a child: it gets a <b>copy</b> of α and β."],
      ["■", "<b>Leaf</b>: the game is over, return its value."],
      ["↑", "<b>Back</b> with a value r. MAX: v = max(v, r), α = max(α, v). MIN: v = min(v, r), β = min(β, v)."],
      ["✂", "<b>α ≥ β</b>: the window is empty. Skip the other children."],
      ["⇡", "<b>Finished</b>: return v to the caller."],
    ],
    minimax: [
      ["↓", "<b>Call</b> a child: this call waits."],
      ["■", "<b>Leaf</b>: the game is over, return its value."],
      ["↑", "<b>Back</b> with a value r. MAX: v = max(v, r). MIN: v = min(v, r)."],
      ["⇡", "<b>Finished</b>: all children answered, return v to the caller."],
    ],
  };

  function solve(nodes, ab) {
    const N = {};
    nodes.forEach(n => (N[n.id] = n));
    const F = [], stack = [], info = {}, pruned = new Set(), cutAt = {}, seen = [];
    const R = ab ? {call: 0, leaf: 1, back: 2, cut: 3, ret: 4} : {call: 0, leaf: 1, back: 2, ret: 3};
    const leaves = nodes.filter(n => n.kind === "leaf").length;
    const snap = (cur, rule, say, extra = {}) => F.push(Object.assign({
      cur, rule, say, stack: stack.map(r => ({...r, got: r.got ? r.got.slice() : r.got})), info: Object.fromEntries(Object.entries(info).map(([k, v]) => [k, {...v}])),
      pruned: [...pruned], cutAt: {...cutAt}, seen: seen.length, leaves,
    }, extra));
    const mark = id => { pruned.add(id); N[id].kids.forEach(mark); };
    const who = n => (n.kind === "max" ? "MAX" : "MIN");

    const visit = (id, a, b, caller) => {
      const n = N[id];
      if (n.kind === "leaf") {
        seen.push(id);
        stack.push({id, name: `leaf ${n.name}`, kind: "leaf", a, b, v: n.value});
        info[id] = {state: "seen"};
        snap(id, R.leaf, `Leaf <b>${n.name}</b>: the game is over. Return <b>${num(n.value)}</b> to ${caller}.`, {win: ab ? {a, b, of: caller} : null});
        stack.pop();
        return n.value;
      }
      const row = {id, name: n.name, kind: n.kind, a, b, v: n.kind === "max" ? -INF : INF, got: []};
      stack.push(row);
      info[id] = {state: "open", a, b, v: row.v};
      snap(id, R.call, caller
        ? (ab ? `${caller} calls <b>${n.name}</b> and hands down a copy: α = ${num(a)}, β = ${num(b)}. ${who(n)} is to move, so v starts at ${num(row.v)}.`
              : `${caller} calls <b>${n.name}</b> and waits. ${who(n)} is to move here, so v starts at ${num(row.v)}.`)
        : (ab ? `Start at the <b>root</b> with α = −∞ and β = +∞: nothing is known, every value still matters.`
              : `Start at the <b>root</b>. It can not answer yet: it needs the values of its children.`),
        {win: ab ? {a, b, of: n.name} : null});
      for (let j = 0; j < n.kids.length; j++) {
        const r = visit(n.kids[j], row.a, row.b, n.name);
        const oldV = row.v;
        row.got.push(r);
        let txt;
        if (n.kind === "max") {
          row.v = Math.max(row.v, r);
          txt = `v = max(${num(oldV)}, ${num(r)}) = <b>${num(row.v)}</b>`;
          if (ab) { const o = row.a; row.a = Math.max(row.a, row.v); txt += `, α = max(${num(o)}, ${num(row.v)}) = <b>${num(row.a)}</b>`; }
        } else {
          row.v = Math.min(row.v, r);
          txt = `v = min(${num(oldV)}, ${num(r)}) = <b>${num(row.v)}</b>`;
          if (ab) { const o = row.b; row.b = Math.min(row.b, row.v); txt += `, β = min(${num(o)}, ${num(row.v)}) = <b>${num(row.b)}</b>`; }
        }
        Object.assign(info[id], {a: row.a, b: row.b, v: row.v});
        const rest = n.kids.slice(j + 1);
        const closed = ab && row.a >= row.b;
        snap(id, R.back, `Back in <b>${n.name}</b> (${who(n)}) with ${num(r)}: ${txt}.` +
          (ab ? (closed ? ` Now α ${num(row.a)} ≥ β ${num(row.b)}.` : ` The window (${num(row.a)}, ${num(row.b)}) is still open.`) : "") +
          (rest.length && !closed ? " Next child." : ""), {up: [n.kids[j], id, r], win: ab ? {a: row.a, b: row.b, of: n.name} : null});
        if (closed && rest.length) {
          rest.forEach(mark);
          cutAt[id] = rest;
          const skipped = rest.map(k => (N[k].kind === "leaf" ? `leaf ${N[k].name}` : `${N[k].name} with all below it`)).join(", ");
          const why = n.kind === "max"
            ? `${n.name} is worth <b>${num(row.v)} or more</b> (MAX can only raise it). But the MIN caller above already has β = ${num(row.b)} and will never let MAX get here.`
            : `${n.name} is worth <b>${num(row.v)} or less</b> (MIN can only lower it). But MAX above already has α = ${num(row.a)}, so MAX will never choose ${n.name}.`;
          info[id].bound = n.kind === "max" ? "≥" : "≤";
          snap(id, R.cut, `<b>Cut:</b> skip ${skipped}. ${why} Nothing below can change the decision.`, {win: {a: row.a, b: row.b, of: n.name}, cut: id});
          break;
        }
        if (closed && !rest.length) {
          // nothing left to skip
        }
      }
      info[id].state = "done";
      snap(id, R.ret, caller
        ? `<b>${n.name}</b> is finished: return <b>${info[id].bound || ""}${num(row.v)}</b> to ${caller}.` + (ab ? ` (Its own α and β are thrown away; only v goes up.)` : ` The row leaves the stack.`)
        : "", {win: ab ? {a: row.a, b: row.b, of: n.name} : null, returning: true});
      if (!caller) F.pop();
      stack.pop();
      return row.v;
    };
    const v = visit(0, -INF, INF, null);
    const root = N[0];
    const best = root.kids.find(k => info[k] && info[k].state === "done" && info[k].v === v && !info[k].bound);
    const line = [];
    for (let id = 0, k = best; k !== undefined;) {
      line.push([id, k]);
      id = k;
      const n = N[id];
      if (n.kind === "leaf") break;
      k = n.kids.find(c => !pruned.has(c) && (N[c].kind === "leaf" ? N[c].value === info[id].v : info[c] && info[c].v === info[id].v && !info[c].bound));
    }
    info[0].state = "done";
    snap(null, R.ret, `Finished. The root returns <b>${num(v)}</b>: MAX plays <b>${N[best].name}</b>. ` +
      (ab ? `Leaves looked at: <b>${seen.length} of ${leaves}</b>. Minimax would look at all ${leaves}, and it gives the same value.`
          : `Every one of the ${leaves} leaves was looked at. The stack was never deeper than the tree.`), {line, end: true});
    return F;
  }

  Sims["k3-abstack"] = function (root) {
    const D = JSON.parse(U.q(root, "script[data-abs]").textContent);
    let treeKey = "deep", mode = D.mode, frames = [], at = 0;
    const clock = U.ticker();
    const seg = (name, items, cur) => `<span class="c2-seg" data-seg="${name}">${items.map(([k, t]) => `<button type="button" data-v="${k}" class="${k === cur ? "selected" : ""}">${t}</button>`).join("")}</span>`;
    root.innerHTML = `
      <div class="c2-toolbar pq-bar">
        <span class="k3-abs-sel">${seg("tree", Object.entries(D.trees).map(([k, t]) => [k, t.label]), treeKey)}
        ${D.modes.length > 1 ? seg("mode", D.modes.map(m => [m, m === "alphabeta" ? "Alpha–beta" : "Minimax"]), mode) : ""}</span>
        <span class="pq-nav"><button type="button" data-a="first" aria-label="Back to the start">⏮</button><button type="button" data-a="back">◀ Back</button>
        <button type="button" class="button-primary" data-a="next">Next step ▶</button><button type="button" data-a="play">▶ Play</button><b data-a="count"></b></span></div>
      <div class="k3-abs-grid">
        <div class="k3-abs-tree"><svg viewBox="0 0 1000 392" data-a="svg" role="img" aria-label="Game tree"></svg>
          <div class="pq-legend"><span><i class="pq-ring" style="border-color:${RING}"></i>this call</span><span><i style="background:#e3effc;border-color:${BLUE}"></i>MAX</span><span><i style="background:#fdeadf;border-color:${ORANGE}"></i>MIN</span><span><i style="background:#fff;border-color:${GREEN}"></i>value going up</span><span data-a="cutleg"><i style="background:#f1f4f7;border-color:#c5d0da;border-style:dashed"></i>cut, never looked at</span></div></div>
        <div class="k3-abs-side">
          <h4>Call stack <small>(top = the call working now)</small></h4>
          <div class="table-wrap"><table class="k3-abs-stack"><thead data-a="head"></thead><tbody data-a="stack"></tbody></table></div>
          <div data-a="winbox"><h4>The window of <span data-a="winof"></span> <span data-a="winst" style="text-transform:none;letter-spacing:0"></span></h4><svg viewBox="0 0 380 78" data-a="win" role="img" aria-label="Number line with alpha and beta"></svg></div>
          <ol class="k3-abs-rules" data-a="rules"></ol>
        </div>
      </div>
      <section class="c2-panel pq-say k3-abs-say" style="--pq:${RING}"><h4 data-a="phase"></h4><div data-a="say" aria-live="polite"></div></section>`;
    const $ = n => U.q(root, `[data-a="${n}"]`);

    const tri = (n, text, colour, fill, faded) => {
      const s = 30, x = n.x, y = n.y;
      const pts = n.kind === "max" ? `${x},${y - s} ${x - s * 1.15},${y + s * 0.72} ${x + s * 1.15},${y + s * 0.72}`
                                   : `${x - s * 1.15},${y - s * 0.72} ${x + s * 1.15},${y - s * 0.72} ${x},${y + s}`;
      return `<polygon points="${pts}" fill="${fill}" stroke="${colour}" stroke-width="3" stroke-linejoin="round" opacity="${faded ? 0.35 : 1}"/>` +
             `<text x="${x}" y="${y + (n.kind === "max" ? 12 : 2)}" class="k3-abs-n" style="fill:${colour}">${text}</text>`;
    };

    function draw() {
      const T = D.trees[treeKey].nodes, f = frames[at], ab = mode === "alphabeta";
      const N = {};
      T.forEach(n => (N[n.id] = n));
      const pr = new Set(f.pruned), onStack = new Set(f.stack.map(r => r.id));
      const line = new Set((f.line || []).map(([a, b]) => `${a}|${b}`));
      const out = [];
      T.forEach(n => n.kids.forEach(k => {
        const c = N[k], cut = pr.has(k), path = onStack.has(n.id) && onStack.has(k), best = line.has(`${n.id}|${k}`);
        const up = f.up && f.up[0] === k && f.up[1] === n.id;
        const y1 = n.y + (n.kind === "max" ? 22 : 30), y2 = c.y - (c.kind === "leaf" ? 19 : c.kind === "max" ? 30 : 22);
        out.push(`<line x1="${n.x}" y1="${y1}" x2="${c.x}" y2="${y2}" stroke="${best || up ? GREEN : path ? RING : cut ? "#d3dbe3" : GREY}" stroke-width="${best || up ? 6 : path ? 4.5 : 2.5}" stroke-dasharray="${cut ? "7 6" : ""}" stroke-linecap="round"/>`);
        if (up) {
          const mx = (n.x + c.x) / 2, my = (y1 + y2) / 2;
          out.push(`<g><circle cx="${mx}" cy="${my}" r="17" fill="#fff" stroke="${GREEN}" stroke-width="3"/><text x="${mx}" y="${my + 6}" class="k3-abs-up">${num(f.up[2])}</text>` +
                   `<path d="M${mx + 22} ${my + 8} l0 -16 m-6 6 l6 -6 l6 6" stroke="${GREEN}" stroke-width="3" fill="none"/></g>`);
        }
      }));
      Object.entries(f.cutAt).forEach(([id, rest]) => {
        const n = N[id], c = N[rest[0]];
        const mx = n.x + (c.x - n.x) * 0.45, my = n.y + (c.y - n.y) * 0.45;
        out.push(`<text x="${mx + 4}" y="${my + 8}" class="k3-abs-scissor">✂</text>`);
      });
      T.forEach(n => {
        const i = f.info[n.id], cut = pr.has(n.id);
        if (n.kind === "leaf") {
          const seen = i && i.state === "seen", best = [...line].some(e => e.endsWith(`|${n.id}`));
          out.push(`<rect x="${n.x - 23}" y="${n.y - 19}" width="46" height="38" rx="7" fill="${cut ? "#f1f4f7" : "#fff"}" stroke="${best ? GREEN : cut ? "#c5d0da" : seen ? INK : "#b8c6d3"}" stroke-width="${best ? 4 : seen ? 2.5 : 1.8}" stroke-dasharray="${cut ? "5 4" : ""}"/>` +
                   `<text x="${n.x}" y="${n.y + 7}" class="k3-abs-leaf" style="fill:${cut ? "#a9b6c2" : seen ? INK : "#8ea1b3"};${cut ? "text-decoration:line-through" : ""}">${num(n.value)}</text>` +
                   `<text x="${n.x}" y="${n.y + 36}" class="k3-abs-name">${n.name}</text>`);
          return;
        }
        const colour = n.kind === "max" ? BLUE : ORANGE, fill = n.kind === "max" ? "#e3effc" : "#fdeadf";
        const text = !i ? "" : i.state === "done" ? (i.bound || "") + num(i.v) : i.v === INF || i.v === -INF ? "?" : num(i.v);
        out.push(tri(n, text, colour, i ? fill : "#fff", cut));
        out.push(`<text x="${n.x - 42}" y="${n.y + 6}" class="k3-abs-lab" style="fill:${colour}">${n.name}</text>`);
        if (ab && i) {
          const lx = n.x + 40;
          out.push(`<text x="${lx}" y="${n.y - 6}" class="k3-abs-ab" style="fill:${BLUE}">α ${num(i.a)}</text><text x="${lx}" y="${n.y + 13}" class="k3-abs-ab" style="fill:${ORANGE}">β ${num(i.b)}</text>`);
        }
      });
      if (f.cur !== null) {
        const n = N[f.cur];
        out.push(`<circle cx="${n.x}" cy="${n.y + (n.kind === "leaf" ? 0 : n.kind === "max" ? 4 : -4)}" r="${n.kind === "leaf" ? 31 : 42}" fill="none" stroke="${RING}" stroke-width="4" stroke-dasharray="${f.returning ? "6 5" : ""}"/>`);
      }
      const levels = [...new Set(T.filter(n => n.kind !== "leaf").map(n => n.y + "|" + n.kind))].map(s => s.split("|"));
      levels.forEach(([y, k]) => out.push(`<text x="8" y="${+y + 6}" class="k3-abs-lvl" style="fill:${k === "max" ? BLUE : ORANGE}">${k.toUpperCase()}</text>`));
      $("svg").innerHTML = out.join("");

      // the stack, top row first
      $("head").innerHTML = ab ? "<tr><th>call</th><th>to move</th><th>α</th><th>β</th><th>v</th></tr>" : "<tr><th>call</th><th>to move</th><th>children so far</th><th>v</th></tr>";
      const rows = f.stack.slice().reverse();
      $("stack").innerHTML = rows.length ? rows.map((r, i) => {
        const mv = r.kind === "leaf" ? "game over" : r.kind === "max" ? `<b style="color:${BLUE}">MAX</b>` : `<b style="color:${ORANGE}">MIN</b>`;
        const v = num(r.v);
        return `<tr class="${i === 0 ? "top" : ""}"><td>${r.name}</td><td>${mv}</td>` +
          (ab ? `<td style="color:${BLUE}">${r.kind === "leaf" ? "" : num(r.a)}</td><td style="color:${ORANGE}">${r.kind === "leaf" ? "" : num(r.b)}</td>`
              : `<td>${r.kind === "leaf" ? "" : (r.got || []).map(num).join(", ") || "none yet"}</td>`) + `<td><b>${v}</b></td></tr>`;
      }).join("") : `<tr><td colspan="5" class="k3-abs-empty">empty: the search is over</td></tr>`;

      // the window
      $("winbox").hidden = !ab;
      $("cutleg").hidden = !ab;
      if (ab) drawWindow(f, T);

      const rules = RULES[mode];
      $("rules").innerHTML = rules.map(([ic, t], i) => `<li class="${i === f.rule ? "on" : ""}${ab && i === 3 ? " cut" : ""}"><i>${ic}</i><span>${t}</span></li>`).join("");
      $("say").innerHTML = f.say;
      const names = ab ? ["Call: copy α, β down", "Leaf", "Back: update v and the bound", "Cut", "Finished: v goes up"] : ["Call", "Leaf", "Back: update v", "Finished: v goes up"];
      $("phase").textContent = f.end ? "Result" : names[f.rule];
      $("count").textContent = `step ${at + 1} / ${frames.length} · leaves seen ${f.seen} of ${f.leaves}`;
      U.q(root, '[data-a="play"]').textContent = clock.running ? "❚❚ Pause" : "▶ Play";
    }

    function drawWindow(f, T) {
      const w = f.win;
      const vals = T.filter(n => n.kind === "leaf").map(n => n.value);
      const lo = Math.min(...vals) - 1, hi = Math.max(...vals) + 1;
      const X = v => (v === -INF ? 18 : v === INF ? 362 : 48 + 284 * (v - lo) / (hi - lo));
      const out = [`<line x1="10" y1="40" x2="370" y2="40" stroke="${INK}" stroke-width="2"/>`];
      for (let v = lo; v <= hi; v++) {
        out.push(`<line x1="${X(v)}" x2="${X(v)}" y1="36" y2="44" stroke="${INK}" stroke-width="1"/>`);
        if ((v - lo) % 2 === 0) out.push(`<text x="${X(v)}" y="58" class="k3-abs-tick">${num(v)}</text>`);
      }
      out.push(`<text x="18" y="58" class="k3-abs-tick">−∞</text><text x="362" y="58" class="k3-abs-tick">+∞</text>`);
      if (!w) {
        $("winof").textContent = "the root";
        $("winst").innerHTML = "";
        $("win").innerHTML = out.join("");
        return;
      }
      $("winof").textContent = w.of;
      const xa = X(w.a), xb = X(w.b), open = w.a < w.b;
      out.unshift(open
        ? `<rect x="${xa}" y="30" width="${Math.max(2, xb - xa)}" height="20" rx="4" fill="${GREEN}" opacity=".22"/>`
        : `<rect x="${xb}" y="30" width="${Math.max(4, xa - xb)}" height="20" rx="4" fill="${RED}" opacity=".25"/>`);
      $("winst").innerHTML = open ? `<b style="color:${GREEN}">open: green values still matter</b>` : `<b style="color:${RED}">α ≥ β: empty → cut</b>`;
      out.push(`<path d="M${xa} 46 l-8 14 h16z" fill="${BLUE}"/><text x="${xa}" y="76" class="k3-abs-tick" style="fill:${BLUE};font-weight:800">α ${num(w.a)}</text>`);
      out.push(`<path d="M${xb} 34 l-8 -14 h16z" fill="${ORANGE}"/><text x="${Math.min(350, Math.max(30, xb))}" y="12" class="k3-abs-tick" style="fill:${ORANGE};font-weight:800">β ${num(w.b)}</text>`);
      $("win").innerHTML = out.join("");
    }

    function rebuild() {
      clock.stop();
      frames = solve(D.trees[treeKey].nodes, mode === "alphabeta");
      at = 0;
      U.qa(root, ".c2-seg button").forEach(b => b.classList.toggle("selected", b.dataset.v === (b.parentNode.dataset.seg === "tree" ? treeKey : mode)));
      draw();
    }
    const go = to => { at = U.clamp(to, 0, frames.length - 1); draw(); };
    const tick = () => { if (at >= frames.length - 1) { clock.stop(); draw(); return; } go(at + 1); };

    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      const s = b.parentNode.dataset.seg;
      if (s === "tree") { treeKey = b.dataset.v; rebuild(); return; }
      if (s === "mode") { mode = b.dataset.v; rebuild(); return; }
      const a = b.dataset.a;
      if (a === "first") { clock.stop(); go(0); }
      if (a === "back") { clock.stop(); go(at - 1); }
      if (a === "next") { clock.stop(); go(at + 1); }
      if (a === "play") {
        if (clock.running) clock.stop();
        else { if (at >= frames.length - 1) at = 0; clock.start(tick, U.reducedMotion() ? 2400 : 1500); }
        draw();
      }
    });
    rebuild();
    return () => clock.stop();
  };
})();
