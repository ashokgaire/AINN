/* Load the relief truck: a genetic algorithm on a 0/1 knapsack problem (data from chapter3_truck.py).
   Mode "Pack it yourself": click the goods; the truck, the weight bar and the score follow.
   Mode "Genetic algorithm": a population of loads (rows of 16 genes) evolves. "Next step" walks through one generation:
   selection (two tournaments) → crossover (cut point) → mutation (flipped genes) → the new generation.
   The chart shows the best and the average fitness per generation against the best possible load and the greedy load. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const BLUE = "#1f63ad", ORANGE = "#b34a14", GREEN = "#1d8a5b", PURPLE = "#8e5bd8", RED = "#b3261e", INK = "#21374e", TEAL = "#0f8a7e";

  function rng(seed) {
    return () => {
      seed = (seed + 0x6D2B79F5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  Sims["k3-truck"] = function (root) {
    const D = JSON.parse(U.q(root, "script[data-truck]").textContent);
    const I = D.items, G = I.length;
    const kg = b => b.reduce((s, x, i) => s + (x ? I[i].kg : 0), 0);
    const val = b => b.reduce((s, x, i) => s + (x ? I[i].value : 0), 0);
    const fit = b => { const w = kg(b), v = val(b); return w <= D.cap ? v : Math.max(0, v - D.penalty * (w - D.cap)); };

    let mode = "hand", hand = Array(G).fill(0), seed = 1, rand, pop, gen, hist, phase, detail, timer = null, runs = [], handTries = 0;
    const set = {size: D.default.size, mutation: D.default.mutation, crossover: D.default.crossover, elite: D.default.elite};
    let showBest = false;

    const reset = () => {
      stop();
      rand = rng(seed);
      pop = Array.from({length: set.size}, () => Array.from({length: G}, () => (rand() < 0.3 ? 1 : 0)));
      gen = 0; phase = 0; detail = null; hist = [stats(pop)];
    };
    function stats(p) { const f = p.map(fit); return {best: Math.max(...f), avg: f.reduce((a, b) => a + b, 0) / f.length}; }
    const bestOf = p => p.reduce((a, b) => (fit(b) > fit(a) ? b : a));

    /* one generation; the first pair of children is recorded in detail, for the step-by-step view */
    const breed = () => {
      const f = pop.map(fit), next = [], det = {};
      if (set.elite) { const e = pop.indexOf(bestOf(pop)); next.push(pop[e].slice()); det.elite = e; }
      const tour = () => { const c = []; while (c.length < 3) c.push(Math.floor(rand() * set.size)); const w = c.reduce((a, b) => (f[b] > f[a] ? b : a)); return {c, w}; };
      let first = true;
      while (next.length < set.size) {
        const t1 = tour(), t2 = tour(), a = pop[t1.w], b = pop[t2.w];
        let cut = null, kids;
        if (set.crossover) { cut = 1 + Math.floor(rand() * (G - 1)); kids = [a.slice(0, cut).concat(b.slice(cut)), b.slice(0, cut).concat(a.slice(cut))]; }
        else kids = [a.slice(), b.slice()];
        const before = kids[0].slice(), flips = [];
        kids.forEach((k, ki) => { for (let i = 0; i < G; i++) if (rand() < set.mutation) { k[i] ^= 1; if (ki === 0) flips.push(i); } });
        if (first) { Object.assign(det, {t1, t2, cut, before, after: kids[0].slice(), flips, p1: a.slice(), p2: b.slice()}); first = false; }
        kids.forEach(k => { if (next.length < set.size) next.push(k); });
      }
      return {next, det};
    };
    let pending = null;
    const step = () => {          /* phases: 0 = population, 1 = selection, 2 = crossover, 3 = mutation, then the new generation */
      if (phase === 0) { pending = breed(); detail = pending.det; phase = 1; }
      else if (phase < 3) phase++;
      else { pop = pending.next; gen++; hist.push(stats(pop)); phase = 0; pending = null; }
    };
    const generation = () => { if (phase === 0) pending = breed(); pop = pending.next; detail = pending.det; gen++; hist.push(stats(pop)); phase = 0; pending = null; };
    const stop = () => { if (timer) { clearInterval(timer); timer = null; } };
    const record = () => {
      const b = bestOf(pop), found = hist.findIndex(h => h.best === D.opt);
      runs.unshift({who: `GA seed ${seed}`, set: `${set.size} loads, mut. ${set.mutation === 0 ? "0" : set.mutation === 1 / 16 ? "1/16" : "3/16"}, ${set.crossover ? "cross" : "no cross"}, ${set.elite ? "elite" : "no elite"}`,
                    v: fit(b), w: kg(b), gen: found < 0 ? "—" : found, c: PURPLE});
    };

    root.innerHTML = `
      <div class="c2-toolbar pq-bar">
        <span class="c2-seg"><button type="button" data-t="mode" data-v="hand">✋ Pack it yourself</button><button type="button" data-t="mode" data-v="ga">🧬 Genetic algorithm</button></span>
        <label class="k3-round-best"><input type="checkbox" data-t="best"> show the best possible load</label></div>
      <div class="k3-truck-grid">
        <div class="k3-truck-left">
          <svg viewBox="0 0 520 210" data-t="truck" role="img"></svg>
          <div class="k3-truck-gauge"><div data-t="bar"></div><i style="left:${100 * D.cap / 800}%"></i><span data-t="gauge"></span></div>
          <div class="k3-truck-items" data-t="items"></div>
        </div>
        <div class="k3-truck-right">
          <div data-t="gapanel"></div>
          <section class="c2-panel pq-say" style="--pq:${TEAL}"><h4 data-t="phase"></h4><div data-t="say" aria-live="polite"></div></section>
          <div class="table-wrap"><table class="k3-roomy k3-round-table"><thead><tr><th>Who</th><th>Setting</th><th>Priority</th><th>kg</th><th>Best at gen.</th></tr></thead><tbody data-t="runs"></tbody></table></div>
        </div></div>`;
    const $ = k => U.q(root, `[data-t="${k}"]`);

    const shown = () => (showBest ? D.optBits : mode === "hand" ? hand : bestOf(pop));
    const drawTruck = () => {
      const b = shown(), w = kg(b), over = w > D.cap, out = [];
      out.push(`<rect x="0" y="0" width="520" height="210" rx="12" fill="#eef5fb"/><rect x="0" y="178" width="520" height="32" fill="#cfd8c4"/>`);
      out.push(`<rect x="18" y="46" width="360" height="118" rx="6" fill="#fff" stroke="${over ? RED : INK}" stroke-width="3"/>`,
               `<path d="M380 82 h70 l40 40 v42 h-110z" fill="${TEAL}" stroke="${INK}" stroke-width="3"/><rect x="392" y="92" width="50" height="30" rx="4" fill="#d9f2ef"/>`,
               `<circle cx="90" cy="172" r="20" fill="${INK}"/><circle cx="300" cy="172" r="20" fill="${INK}"/><circle cx="440" cy="172" r="20" fill="${INK}"/>`);
      let x = 22;
      const loaded = I.map((it, i) => ({it, i})).filter(o => b[o.i]);
      const scale = Math.min(352 / Math.max(D.cap, w), 352 / D.cap);
      loaded.forEach(({it}) => {
        const wpx = it.kg * scale;
        out.push(`<rect x="${x}" y="52" width="${Math.max(wpx - 2, 2)}" height="106" rx="4" fill="${x + wpx > 374 ? "#f6d3cf" : "#e3f3ef"}" stroke="#9fc9c2"/>`);
        if (wpx > 16) out.push(`<text x="${x + wpx / 2 - 1}" y="${112}" class="k3-truck-ic">${it.icon}</text>`);
        x += wpx;
      });
      out.push(`<text x="20" y="30" class="k3-truck-tt">${showBest ? "The best possible load" : mode === "hand" ? "Your load" : `Best load of generation ${gen}`}: ` +
               `<tspan style="fill:${over ? RED : TEAL}">${w} kg</tspan> · priority <tspan style="fill:${INK}">${val(b)}</tspan>${over ? ` · fitness ${fit(b)} (too heavy)` : ""}</text>`);
      $("truck").innerHTML = out.join("");
      $("truck").setAttribute("aria-label", `Truck with ${loaded.map(o => o.it.name).join(", ") || "nothing"}: ${w} kg, priority ${val(b)}.`);
      $("bar").style.width = `${Math.min(100, 100 * w / 800)}%`;
      $("bar").style.background = over ? RED : TEAL;
      $("gauge").textContent = `${w} / ${D.cap} kg`;
      U.qa(root, "[data-item]").forEach(el => el.classList.toggle("on", !!b[+el.dataset.item]));
    };

    const row = (b, cls = "", label = "", marks = {}) => `<div class="k3-gene-row ${cls}">${label ? `<em>${label}</em>` : ""}<span class="k3-genes">${b.map((x, i) =>
      `<i class="${x ? "g1" : "g0"}${marks.cut !== undefined && marks.cut !== null && i === marks.cut ? " cut" : ""}${marks.flips && marks.flips.includes(i) ? " flip" : ""}${marks.from ? (i < (marks.cut ?? G) ? " fa" : " fb") : ""}" title="${I[i].name}: ${x ? "loaded" : "left"}"></i>`).join("")}</span>` +
      `<b style="color:${kg(b) > D.cap ? RED : INK}">${fit(b)}</b><small>${kg(b)} kg</small></div>`;

    const drawGA = () => {
      if (mode !== "ga") { $("gapanel").innerHTML = ""; return; }
      const f = pop.map(fit), order = pop.map((_, i) => i).sort((a, b) => f[b] - f[a]);
      const hi = new Set(phase >= 1 && detail ? [...detail.t1.c, ...detail.t2.c] : []), win = phase >= 1 && detail ? [detail.t1.w, detail.t2.w] : [];
      const rows = order.slice(0, 20).map(i => row(pop[i], `${win.includes(i) ? "win" : hi.has(i) ? "tour" : ""}${i === detail?.elite && phase >= 1 ? " elite" : ""}`, `${i + 1}`)).join("") +
                   (order.length > 20 ? `<div class="k3-gene-more">… ${order.length - 20} more loads</div>` : "");
      let breed = "";
      if (detail && phase >= 1) {
        breed = `<div class="k3-breed">` + row(detail.p1, "p1", "parent 1") + row(detail.p2, "p2", "parent 2") +
          (phase >= 2 ? row(detail.before, "kid", set.crossover ? "child" : "copy", {cut: detail.cut, from: set.crossover}) : "") +
          (phase >= 3 ? row(detail.after, "kid", "mutated", {flips: detail.flips}) : "") + `</div>`;
      }
      const H = hist, X = i => 40 + 370 * i / Math.max(10, H.length - 1), lo = 400, Y = v => 150 - 130 * (Math.max(v, lo) - lo) / (D.opt + 20 - lo);
      const chart = `<svg viewBox="0 0 420 170" class="k3-truck-chart" role="img" aria-label="Best and average fitness per generation">
        <line x1="40" x2="410" y1="${Y(D.opt)}" y2="${Y(D.opt)}" stroke="${GREEN}" stroke-dasharray="6 4" stroke-width="2"/><text x="44" y="${Y(D.opt) - 5}" class="k3-round-ax" style="fill:${GREEN};text-anchor:start">best possible ${D.opt}</text>
        <line x1="40" x2="410" y1="${Y(D.greedy)}" y2="${Y(D.greedy)}" stroke="${ORANGE}" stroke-dasharray="3 4" stroke-width="2"/><text x="410" y="${Y(D.greedy) + 14}" class="k3-round-ax" style="fill:${ORANGE};text-anchor:end">greedy ${D.greedy}</text>
        <polyline points="${H.map((h, i) => `${X(i)},${Y(h.avg)}`).join(" ")}" fill="none" stroke="#9fb3c4" stroke-width="2"/>
        <polyline points="${H.map((h, i) => `${X(i)},${Y(h.best)}`).join(" ")}" fill="none" stroke="${PURPLE}" stroke-width="3"/>
        <text x="40" y="166" class="k3-round-ax" style="text-anchor:start"><tspan style="fill:${PURPLE}">— best</tspan>  <tspan style="fill:#7d93a8">— average</tspan>  (below ${lo} not shown)</text>
        <text x="410" y="166" class="k3-round-ax" style="text-anchor:end">generation → ${gen}</text></svg>`;
      const opt = (k, vals) => vals.map(([v, l]) => `<button type="button" data-t="set" data-k="${k}" data-v="${v}" class="${String(set[k]) === String(v) ? "selected" : ""}">${l}</button>`).join("");
      $("gapanel").innerHTML = `
        <div class="k3-truck-set"><span>Loads <span class="c2-seg">${opt("size", [[8, "8"], [20, "20"], [40, "40"]])}</span></span>
          <span>Mutation <span class="c2-seg">${opt("mutation", [[0, "0"], [1 / 16, "1/16"], [3 / 16, "3/16"]])}</span></span>
          <span>Crossover <span class="c2-seg">${opt("crossover", [[true, "on"], [false, "off"]])}</span></span>
          <span>Elitism <span class="c2-seg">${opt("elite", [[true, "on"], [false, "off"]])}</span></span></div>
        <div class="pq-nav"><button type="button" class="button-primary" data-t="step">Next step ▶</button><button type="button" data-t="gen">+1 generation</button>
          <button type="button" data-t="run">${timer ? "❚❚ Pause" : "▶ Run to generation 60"}</button><button type="button" data-t="seed">🎲 New seed</button><b class="k3-truck-gen">generation ${gen} · seed ${seed}</b></div>
        ${chart}
        <div class="k3-pop"><div class="k3-breed-box"><h4>${phase ? ["", "1 · Selection", "2 · Crossover", "3 · Mutation"][phase] : "One child, step by step"}</h4>${breed || '<p class="k3-gene-more">Press <b>Next step</b> to follow one child from its parents.</p>'}</div><div><h4>Population, fittest first</h4>${rows}</div></div>`;
    };

    const say = () => {
      if (showBest) return [`The best possible load`, `<b>${D.opt}</b> points, calculated exactly by dynamic programming. It takes the heavy rice sacks and leaves the radio set and the stretchers at home, and fills the truck to the last kilogram. Greedy (best priority per kg first) gives ${D.greedy}.`];
      if (mode === "hand") {
        const w = kg(hand), v = val(hand);
        return ["Pack it yourself", w === 0 ? `Click the goods to load them. The truck carries <b>${D.cap} kg</b>. Try to reach the largest priority.` :
          w > D.cap ? `<b style="color:${RED}">Too heavy by ${w - D.cap} kg!</b> The truck can not go. Take something off.` :
          `Your load: <b>${v}</b> points, ${D.cap - w} kg free. ${v >= D.opt ? "<b>That is the best possible load!</b>" : v >= D.greedy ? "Better than greedy loading. Can you find more?" : "Can you find more? Press <b>Save my load</b> to put it in the table."}`];
      }
      const b = bestOf(pop), fb = fit(b);
      if (phase === 1) return ["1 · Selection", `Two <b>tournaments</b>: three loads are drawn at random (yellow), the fittest of each three becomes a parent (purple): load ${detail.t1.w + 1} and load ${detail.t2.w + 1}. Fitter loads win more often, but weak ones can still be drawn.` + (set.elite ? ` <b>Elitism</b> already copied load ${detail.elite + 1} unchanged (green outline).` : "")];
      if (phase === 2) return ["2 · Crossover", set.crossover ? `Cut both parents after gene <b>${detail.cut}</b>. The child takes genes 1–${detail.cut} from parent 1 (blue) and the rest from parent 2 (orange): the first items of one load with the last items of the other.` : "Crossover is off: the child is a copy of parent 1."];
      if (phase === 3) return ["3 · Mutation", (detail.flips.length ? `Gene${detail.flips.length > 1 ? "s" : ""} ${detail.flips.map(i => `<b>${I[i].icon} ${I[i].name}</b>`).join(", ")} flipped (red frame): an item is added or taken off. Mutation brings in what no parent had.` : `Each gene flips with a small probability; nothing flipped in this child.`) + " Press <b>Next step</b>: the whole new generation is made in this way."];
      return [`Generation ${gen}`, gen === 0 ? `${set.size} random loads. The best is worth <b>${fb}</b>. Press <b>Next step</b> to follow one child, or <b>Run</b>.` :
        `Best load: <b>${fb}</b> (${kg(b)} kg), average ${Math.round(hist[hist.length - 1].avg)}. ${fb === D.opt ? "<b>It found the best possible load.</b>" : fb >= D.greedy ? "Already better than greedy loading." : ""}`];
    };

    const draw = () => {
      U.qa(root, '[data-t="mode"]').forEach(b => b.classList.toggle("selected", b.dataset.v === mode));
      if (!$("items").innerHTML) {
        $("items").innerHTML = I.map((it, i) => `<button type="button" data-item="${i}" class="k3-item"><span>${it.icon}</span><b>${it.name}</b><small>${it.kg} kg · ${it.value}</small></button>`).join("") +
          `<div class="k3-item-act"><button type="button" data-t="clear">Empty the truck</button><button type="button" data-t="save">💾 Save my load</button></div>`;
      }
      root.classList.toggle("is-ga", mode === "ga");
      drawTruck(); drawGA();
      const [h, s] = say();
      $("phase").textContent = h; $("say").innerHTML = s;
      $("runs").innerHTML = runs.map(r => `<tr><td style="color:${r.c};font-weight:700">${r.who}</td><td>${r.set}</td><td class="${r.v >= D.opt ? "c2-good" : ""}">${r.v}</td><td>${r.w}</td><td>${r.gen}</td></tr>`).join("") ||
        `<tr><td colspan="5" style="color:#60748a">No result yet. Best possible: ${D.opt}, greedy: ${D.greedy}.</td></tr>`;
    };

    root.addEventListener("change", e => { if (e.target.matches('[data-t="best"]')) { showBest = e.target.checked; draw(); } });
    root.addEventListener("click", e => {
      const item = e.target.closest("[data-item]");
      if (item) {
        if (mode !== "hand") { mode = "hand"; stop(); }
        hand[+item.dataset.item] ^= 1; showBest = false; $("best") && ($("best").checked = false);
        return draw();
      }
      const b = e.target.closest("[data-t]");
      if (!b || !b.matches("button")) return;
      const t = b.dataset.t;
      if (t === "mode") { mode = b.dataset.v; stop(); }
      else if (t === "clear") hand = Array(G).fill(0);
      else if (t === "save") { if (kg(hand)) runs.unshift({who: `You, try ${++handTries}`, set: "by hand", v: fit(hand), w: kg(hand), gen: "—", c: BLUE}); }
      else if (t === "set") {
        const k = b.dataset.k, v = b.dataset.v;
        set[k] = k === "size" ? +v : k === "mutation" ? +v : v === "true";
        reset();
      }
      else if (t === "seed") { seed++; reset(); }
      else if (t === "step") { stop(); step(); }
      else if (t === "gen") { stop(); generation(); }
      else if (t === "run") {
        if (timer) stop();
        else {
          if (gen >= 60) reset();
          timer = setInterval(() => {
            generation();
            if (gen >= 60) { stop(); record(); }
            draw();
          }, U.reducedMotion() ? 20 : 140);
        }
      }
      draw();
    });
    reset();
    draw();
    return stop;
  };
})();
