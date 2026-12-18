/* Watch a population evolve (data from chapter3_inside.py): 16 individuals, each a 64-bit chromosome drawn as an 8 × 8 picture.
   Fitness = pixels that match the target. One generation: parents (generation g) → children (generation g + 1).
   Click a child: its two parents light up, and the child shows which pixel came from which parent and which mutated.
   The consensus picture shows the diversity: grey = the population disagrees, red frame = everybody is wrong (lost gene).
   The chart shows every individual of every generation as a dot, with the best, the average and the diversity. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const BLUE = "#1f63ad", ORANGE = "#b34a14", GREEN = "#1d8a5b", RED = "#b3261e", INK = "#21374e", PURPLE = "#8e5bd8", RING = "#d68a00";
  const N = 16, L = 64, MAXG = 400;

  function rng(seed) {
    return () => {
      seed = (seed + 0x6D2B79F5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  Sims["k3-population"] = function (root) {
    const D = JSON.parse(U.q(root, "script[data-pop]").textContent);
    let target = D.targets[0].bits, seed = 7, R, pop, prev, kids, gen, hist, sel, showWrong = false;
    const opt = {sel: "tour", cross: "one", mut: 1, elite: true};
    const clock = U.ticker();
    const fit = g => g.reduce((s, b, i) => s + (b === target[i] ? 1 : 0), 0);
    const seg = (name, items, cur) => `<span class="c2-seg" data-seg="${name}">${items.map(([k, t]) => `<button type="button" data-v="${k}" class="${String(k) === String(cur) ? "selected" : ""}">${t}</button>`).join("")}</span>`;

    root.innerHTML = `
      <div class="c2-toolbar k3-pop-bar">
        <label>Target ${seg("target", D.targets.map((t, i) => [i, t.name]), 0)}</label>
        <label>Selection ${seg("sel", [["tour", "tournament of 3"], ["wheel", "roulette wheel"]], opt.sel)}</label>
        <label>Crossover ${seg("cross", [["one", "one-point"], ["uni", "uniform"], ["none", "none"]], opt.cross)}</label>
        <label>Mutation per pixel ${seg("mut", [[0, "0"], [1, "1/64"], [3, "3/64"], [10, "10/64"]], opt.mut)}</label>
        <label class="k3-pop-chk"><input type="checkbox" data-p="elite" checked> keep the best (elitism)</label>
        <label class="k3-pop-chk"><input type="checkbox" data-p="wrong"> show wrong pixels</label></div>
      <div class="c2-toolbar pq-bar"><span class="pq-nav"><button type="button" class="button-primary" data-p="next">Next generation ▶</button>
        <button type="button" data-p="play">▶ Play</button><button type="button" data-p="run">Run to a perfect picture</button><button type="button" data-p="new">🎲 New population</button></span><b data-p="count" class="k3-pop-count"></b></div>
      <div class="k3-pop-grid">
        <section><h4 data-p="gtitle"></h4><svg viewBox="0 0 340 380" data-p="parents" role="img" aria-label="Parent generation"></svg></section>
        <section><h4 data-p="ktitle"></h4><svg viewBox="0 0 340 380" data-p="kids" role="img" aria-label="Child generation"></svg></section>
        <section class="k3-pop-right"><h4>How the chosen child was made</h4><svg viewBox="0 0 340 190" data-p="detail" role="img" aria-label="Parents and child"></svg>
          <div data-p="dsay" class="k3-pop-dsay"></div>
          <h4>The population as one picture <small>(target · consensus)</small></h4><svg viewBox="0 0 340 120" data-p="cons" role="img" aria-label="Target and consensus"></svg></section>
      </div>
      <div class="k3-pop-chart"><svg viewBox="0 0 1000 190" data-p="chart" role="img" aria-label="Fitness of every individual per generation"></svg></div>
      <section class="c2-panel pq-say" style="--pq:${RING}"><h4 data-p="phase"></h4><div data-p="say" aria-live="polite"></div></section>`;
    const $ = n => U.q(root, `[data-p="${n}"]`);

    function fresh() {
      clock.stop();
      R = rng(seed);
      pop = Array.from({length: N}, () => { const g = Array.from({length: L}, () => (R() < 0.5 ? 1 : 0)); return {g, f: fit(g)}; });
      pop.sort((a, b) => b.f - a.f);
      prev = null; kids = null; gen = 0; sel = null; hist = [stats(pop)];
      draw();
    }
    function stats(P) {
      const fs = P.map(p => p.f);
      let mixed = 0;
      for (let i = 0; i < L; i++) { const c = P.reduce((s, p) => s + p.g[i], 0); if (c > 0 && c < P.length) mixed++; }
      return {best: Math.max(...fs), avg: fs.reduce((a, b) => a + b, 0) / fs.length, div: mixed / L, fs};
    }
    function pick(P) {
      if (opt.sel === "tour") {
        let b = Math.floor(R() * P.length);
        for (let k = 1; k < 3; k++) { const c = Math.floor(R() * P.length); if (P[c].f > P[b].f) b = c; }
        return b;
      }
      const S = P.reduce((s, p) => s + p.f, 0);
      let r = R() * S, i = 0;
      for (; i < P.length - 1; i++) { r -= P[i].f; if (r < 0) break; }
      return i;
    }
    function step() {
      if (hist[hist.length - 1].best === L && kids) return false;
      const P = pop, out = [];
      if (opt.elite) out.push({g: P[0].g.slice(), elite: true, pa: 0, pb: null, src: P[0].g.map(() => "a"), mut: []});
      while (out.length < N) {
        const pa = pick(P), pb = pick(P), A = P[pa].g, B = P[pb].g;
        let src, cut = null;
        if (opt.cross === "one") { cut = 1 + Math.floor(R() * (L - 1)); src = A.map((_, i) => (i < cut ? "a" : "b")); }
        else if (opt.cross === "uni") src = A.map(() => (R() < 0.5 ? "a" : "b"));
        else src = A.map(() => "a");
        const g = src.map((s, i) => (s === "a" ? A[i] : B[i])), mut = [];
        for (let i = 0; i < L; i++) if (R() < opt.mut / 64) { g[i] ^= 1; mut.push(i); }
        out.push({g, pa, pb: opt.cross === "none" ? null : pb, src, mut, cut});
      }
      out.forEach(k => (k.f = fit(k.g)));
      out.sort((a, b) => b.f - a.f || (b.elite ? 1 : 0) - (a.elite ? 1 : 0));
      prev = P; kids = out; gen++;
      hist.push(stats(out));
      sel = out.findIndex(k => !k.elite && k.pb !== null && k.pa !== k.pb);
      if (sel < 0) sel = out.findIndex(k => !k.elite);
      return true;
    }
    function advance() {
      // the children become the parents of the next generation
      if (kids) { pop = kids; }
      return step();
    }

    const img = (g, x, y, c, opts = {}) => {
      const o = [];
      for (let i = 0; i < L; i++) {
        const cx = x + (i % 8) * c, cy = y + Math.floor(i / 8) * c;
        const wrong = opts.wrong && g[i] !== target[i];
        let fill = g[i] ? INK : "#fff";
        if (opts.shade) fill = `rgba(33,55,78,${opts.shade[i]})`;
        o.push(`<rect x="${cx}" y="${cy}" width="${c}" height="${c}" fill="${fill}"${wrong ? ` stroke="${RED}" stroke-width="${Math.max(1, c / 6)}"` : ""}/>`);
        if (opts.src) {
          const col = opts.mut && opts.mut.includes(i) ? RED : opts.src[i] === "a" ? BLUE : ORANGE;
          o.push(`<rect x="${cx + 1}" y="${cy + 1}" width="${c - 2}" height="${c - 2}" fill="none" stroke="${col}" stroke-width="${opts.mut && opts.mut.includes(i) ? 3 : 1.6}" opacity="${opts.mut && opts.mut.includes(i) ? 1 : 0.85}"/>`);
        }
        if (opts.lost && opts.lost[i]) o.push(`<rect x="${cx + 1}" y="${cy + 1}" width="${c - 2}" height="${c - 2}" fill="none" stroke="${RED}" stroke-width="2.5"/>`);
      }
      o.push(`<rect x="${x}" y="${y}" width="${8 * c}" height="${8 * c}" fill="none" stroke="#9fb3c4" stroke-width="1.2"/>`);
      return o.join("");
    };

    function tiles(P, svg, kind) {
      const out = [], c = 7.5;
      const used = {};
      if (kind === "parents" && kids) kids.forEach(k => { used[k.pa] = (used[k.pa] || 0) + 1; if (k.pb !== null) used[k.pb] = (used[k.pb] || 0) + 1; });
      const sk = sel !== null && kids ? kids[sel] : null;
      P.forEach((p, i) => {
        const x = 8 + (i % 4) * 83, y = 6 + Math.floor(i / 4) * 94;
        let ring = null;
        if (kind === "parents" && sk) ring = i === sk.pa ? BLUE : i === sk.pb ? ORANGE : null;
        if (kind === "kids" && i === sel) ring = RING;
        const faded = kind === "parents" && kids && !used[i];
        out.push(`<g data-i="${i}" class="${kind === "kids" ? "k3-pop-pick" : ""}" opacity="${faded ? 0.35 : 1}">`);
        out.push(`<rect x="${x - 4}" y="${y - 4}" width="${8 * c + 8}" height="${8 * c + 26}" rx="7" fill="${ring ? "#fffaf0" : "#fff"}" stroke="${ring || "#dbe5ed"}" stroke-width="${ring ? 3.5 : 1}"/>`);
        out.push(img(p.g, x, y, c, {wrong: showWrong}));
        out.push(`<text x="${x}" y="${y + 8 * c + 15}" class="k3-pop-f">${p.f}/64</text>`);
        if (kind === "parents" && kids) out.push(`<text x="${x + 8 * c}" y="${y + 8 * c + 15}" class="k3-pop-used" style="fill:${used[i] ? GREEN : "#8ea1b3"}">${used[i] ? "×" + used[i] : "no child"}</text>`);
        if (kind === "kids" && p.elite) out.push(`<text x="${x + 8 * c}" y="${y + 8 * c + 15}" class="k3-pop-used" style="fill:${PURPLE}">elite</text>`);
        out.push(`</g>`);
      });
      svg.innerHTML = out.join("");
    }

    function detail() {
      const sk = sel !== null && kids ? kids[sel] : null;
      if (!sk) {
        $("detail").innerHTML = `<text x="170" y="95" class="k3-pop-hint">Press “Next generation”.</text>`;
        $("dsay").innerHTML = "Each child is made from two parents of the generation on the left.";
        return;
      }
      const A = prev[sk.pa], B = sk.pb !== null ? prev[sk.pb] : null, out = [];
      const frame = (x, y, col) => `<rect x="${x - 3}" y="${y - 3}" width="70" height="70" rx="4" fill="none" stroke="${col}" stroke-width="3.5"/>`;
      out.push(img(A.g, 10, 24, 8), frame(10, 24, BLUE), `<text x="42" y="14" class="k3-pop-pl" style="fill:${BLUE}">parent A · ${A.f}</text>`);
      if (B) out.push(img(B.g, 10, 114, 8), frame(10, 114, ORANGE), `<text x="42" y="106" class="k3-pop-pl" style="fill:${ORANGE}">parent B · ${B.f}</text>`);
      out.push(`<path d="M84 62 C120 62 120 90 150 92 M84 150 C120 150 120 96 150 94" stroke="#9fb3c4" stroke-width="3" fill="none"/><path d="M150 93 l-9 -6 v12z" fill="#9fb3c4"/>`);
      out.push(img(sk.g, 162, 22, 19, {src: sk.src, mut: sk.mut}), `<text x="238" y="14" class="k3-pop-pl">child · ${sk.f}/64</text>`);
      $("detail").innerHTML = out.join("");
      const from = sk.src.filter(s => s === "a").length;
      $("dsay").innerHTML = sk.elite ? `<b style="color:${PURPLE}">Elite:</b> the best parent is copied unchanged, so the best picture can never get lost.`
        : (sk.cut !== null && sk.cut !== undefined ? `<b>One-point crossover</b> after pixel ${sk.cut} (row ${Math.floor(sk.cut / 8) + 1}): the top comes from <b style="color:${BLUE}">A</b>, the rest from <b style="color:${ORANGE}">B</b>. `
          : B ? `<b>Uniform crossover:</b> each pixel from <b style="color:${BLUE}">A</b> (${from}) or <b style="color:${ORANGE}">B</b> (${L - from}) by a coin. ` : `<b>No crossover:</b> a copy of parent A. `) +
          (sk.mut.length ? `<b style="color:${RED}">${sk.mut.length} pixel${sk.mut.length > 1 ? "s" : ""} mutated</b> (red frame).` : "No mutation this time.") +
          ` Fitness: parents ${A.f}${B ? " and " + B.f : ""}, child <b>${sk.f}</b>${sk.f > Math.max(A.f, B ? B.f : 0) ? ", better than both" : sk.f < Math.min(A.f, B ? B.f : 64) ? ", worse than both" : ""}.`;
    }

    function consensus() {
      const P = kids || pop, out = [];
      const share = target.map((_, i) => P.reduce((s, p) => s + p.g[i], 0) / P.length);
      const lost = target.map((t, i) => (t ? share[i] === 0 : share[i] === 1));
      out.push(img(target, 20, 18, 11), `<text x="64" y="12" class="k3-pop-pl">target</text>`);
      out.push(img(target, 150, 18, 11, {shade: share, lost}), `<text x="194" y="12" class="k3-pop-pl">consensus</text>`);
      const nl = lost.filter(Boolean).length, d = hist[hist.length - 1].div;
      out.push(`<text x="250" y="40" class="k3-pop-cs">grey: the</text><text x="250" y="54" class="k3-pop-cs">population</text><text x="250" y="68" class="k3-pop-cs">disagrees</text>` +
               `<text x="250" y="90" class="k3-pop-cs" style="fill:${RED}">${nl} lost pixel${nl === 1 ? "" : "s"}</text><text x="250" y="104" class="k3-pop-cs" style="fill:${PURPLE}">diversity ${Math.round(100 * d)} %</text>`);
      $("cons").innerHTML = out.join("");
      return nl;
    }

    function chart() {
      const out = [], x0 = 52, x1 = 940, y0 = 152, y1 = 16;
      const span = Math.max(40, hist.length - 1);
      const X = g => x0 + (x1 - x0) * g / span, Y = f => y0 - (y0 - y1) * (f - 20) / 44;
      [20, 32, 48, 64].forEach(f => out.push(`<line x1="${x0}" x2="${x1}" y1="${Y(f)}" y2="${Y(f)}" stroke="#e4ebf1"/><text x="${x0 - 6}" y="${Y(f) + 4}" class="k3-pop-ax" style="text-anchor:end">${f}</text>`));
      out.push(`<text x="${x0}" y="184" class="k3-pop-ax" style="text-anchor:start">generation 0</text><text x="${x1}" y="184" class="k3-pop-ax" style="text-anchor:end">${span}</text>`);
      out.push(`<text x="${x1 + 8}" y="${Y(64) + 4}" class="k3-pop-ax" style="text-anchor:start;fill:${PURPLE}">100 %</text><text x="${x1 + 8}" y="${y0 + 4}" class="k3-pop-ax" style="text-anchor:start;fill:${PURPLE}">0 %</text>`);
      const step = Math.max(1, Math.ceil(hist.length / 200));
      hist.forEach((h, g) => { if (g % step === 0 || g === hist.length - 1) h.fs.forEach(f => out.push(`<circle cx="${X(g)}" cy="${Y(Math.max(20, f))}" r="2.2" fill="${BLUE}" opacity=".18"/>`)); });
      const line = (k, col, w, scale) => `<polyline points="${hist.map((h, g) => `${X(g)},${scale ? y0 - (y0 - y1) * h[k] : Y(Math.max(20, h[k]))}`).join(" ")}" fill="none" stroke="${col}" stroke-width="${w}"/>`;
      out.push(line("div", PURPLE, 2, true), line("avg", "#8ea1b3", 2.5), line("best", GREEN, 3.5));
      out.push(`<text x="500" y="184" class="k3-pop-ax" style="text-anchor:middle"><tspan style="fill:${GREEN};font-weight:800">— best</tspan>  <tspan style="fill:#8ea1b3;font-weight:800">— average</tspan>  <tspan style="fill:${BLUE};font-weight:800">• every individual</tspan>  <tspan style="fill:${PURPLE};font-weight:800">— diversity (right axis)</tspan></text>`);
      $("chart").innerHTML = out.join("");
    }

    function draw() {
      tiles(kids ? prev : pop, $("parents"), "parents");
      if (kids) tiles(kids, $("kids"), "kids");
      else $("kids").innerHTML = `<text x="170" y="180" class="k3-pop-hint">The children appear here.</text>`;
      $("gtitle").innerHTML = kids ? `Generation ${gen - 1}: the parents <small>(faded = no child)</small>` : `Generation 0: random pictures`;
      $("ktitle").innerHTML = kids ? `Generation ${gen}: the children <small>(click one)</small>` : `Generation 1`;
      detail();
      const nl = consensus();
      chart();
      const h = hist[hist.length - 1];
      $("count").textContent = `generation ${gen} · best ${h.best}/64 · average ${h.avg.toFixed(1)}`;
      $("play").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
      $("phase").textContent = h.best === L ? `A perfect picture after ${gen} generations` : gen === 0 ? "A random population" : `Generation ${gen}`;
      $("say").innerHTML = h.best === L
        ? `The best individual matches all 64 pixels. The dots in the chart show how the whole population rose and how the cloud became narrow: the population now looks alike (diversity ${Math.round(100 * h.div)} %).`
        : gen === 0 ? "Sixteen random 8 × 8 pictures: each one is a chromosome of 64 bits. A random picture matches about half of the pixels, so the fitness is near 32. Press <b>Next generation</b>."
        : nl && opt.mut === 0 ? `<b>${nl} pixel${nl > 1 ? "s are" : " is"} lost:</b> every individual has the wrong colour there. Crossover only mixes what exists, so without mutation the target can not be reached any more.`
        : h.div < 0.08 ? "The population has become almost one picture. Progress now comes from <b>mutation</b> alone, which is slow."
        : "Fit pictures have more children (×2, ×3); weak ones often have none (faded). Watch the consensus picture: grey pixels become black or white as the population agrees.";
    }

    const tick = () => { if (!advance()) { clock.stop(); } draw(); };

    root.addEventListener("click", e => {
      const g = e.target.closest(".k3-pop-pick");
      if (g) { sel = +g.dataset.i; draw(); return; }
      const b = e.target.closest("button");
      if (!b) return;
      const s = b.parentNode.dataset.seg;
      if (s) {
        U.qa(b.parentNode, "button").forEach(x => x.classList.toggle("selected", x === b));
        if (s === "target") { target = D.targets[+b.dataset.v].bits; fresh(); return; }
        opt[s] = s === "mut" ? +b.dataset.v : b.dataset.v;
        return;
      }
      const a = b.dataset.p;
      if (a === "next") { clock.stop(); advance(); draw(); }
      if (a === "play") { if (clock.running) clock.stop(); else clock.start(tick, U.reducedMotion() ? 900 : 350); draw(); }
      if (a === "run") { clock.stop(); for (let i = 0; i < MAXG && advance(); i++) if (hist[hist.length - 1].best === L) break; draw(); }
      if (a === "new") { seed = (seed * 7919 + 13) % 100003; fresh(); }
    });
    root.addEventListener("change", e => {
      if (e.target.dataset.p === "elite") opt.elite = e.target.checked;
      if (e.target.dataset.p === "wrong") { showWrong = e.target.checked; draw(); }
    });
    fresh();
    return () => clock.stop();
  };
})();
