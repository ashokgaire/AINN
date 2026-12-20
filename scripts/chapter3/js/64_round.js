/* A vaccine round through eleven health posts (data from chapter3_applied.py): hill climbing with 2-opt, random restarts
   and simulated annealing on the same map, as a step player.

   Every view is one decision on one round. The table lists all 55 reversals (2-opt moves) of that round with the two
   roads each one removes, the two it adds and the change in length; the map draws the move that is taken (or, for
   annealing, the random pick). ◀ ▶ walk through the decisions; the slider, +10 / +100 and Play move faster. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const BLUE = "#1f63ad", ORANGE = "#b34a14", GREEN = "#1d8a5b", PURPLE = "#8e5bd8", INK = "#21374e", RED = "#c0392b", SEG = "#f5c04a";

  function rng(seed) {                    /* mulberry32: the same numbers in every browser */
    return () => {
      seed = (seed + 0x6D2B79F5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  Sims["k3-round"] = function (root) {
    const D = JSON.parse(U.q(root, "script[data-round]").textContent);
    const P = D.pts, n = P.length, NM = D.names, NMOVES = (n - 2) * (n - 1) / 2;
    const dist = (a, b) => Math.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1]);
    const len = t => t.reduce((s, c, i) => s + dist(c, t[(i + 1) % n]), 0);
    const km = v => `${(v * D.km).toFixed(1)} km`;
    const dkm = v => `${v > 0 ? "+" : v < 0 ? "−" : "±"}${Math.abs(v * D.km).toFixed(2)} km`;
    const pct = v => v <= D.opt + 1e-6 ? "best" : `+${((v / D.opt - 1) * 100).toFixed(1)} %`;
    const nm = i => i === 0 ? "Depot" : NM[i];
    const road = (a, b) => `${nm(a)}–${nm(b)}`;
    let rand = rng(42), start = D.start.slice(), runs = [];
    let method = null, views = [], pos = 0, preview = null, cache = new Map();

    const shuffled = () => [0, ...Array.from({length: n - 1}, (_, i) => i + 1).sort(() => rand() - 0.5)];
    const ends = (t, i, j) => ({a: t[i - 1], b: t[i], c: t[j], e: t[(j + 1) % n]});
    const delta = (t, i, j) => { const {a, b, c, e} = ends(t, i, j); return dist(a, c) + dist(b, e) - dist(a, b) - dist(c, e); };
    const reverse = (t, i, j) => { const s = t.slice(i, j + 1).reverse(); t.splice(i, j - i + 1, ...s); };
    const bestStep = t => {                 /* the same order and rule as hill_climb() in Python */
      let best = 0, mv = null;
      for (let i = 1; i < n - 1; i++) for (let j = i + 1; j < n; j++) {
        const d = delta(t, i, j);
        if (d < best - 1e-9) { best = d; mv = [i, j]; }
      }
      return mv;
    };
    const climb = t => { t = t.slice(); let mv, steps = 0; while ((mv = bestStep(t))) { reverse(t, ...mv); steps++; } return {t, steps}; };
    const options = t => {                  /* all 55 reversals of round t, shortest first */
      const out = [];
      for (let i = 1; i < n - 1; i++) for (let j = i + 1; j < n; j++) out.push({i, j, d: delta(t, i, j)});
      return out.sort((x, y) => x.d - y.d || x.i - y.i || x.j - y.j);
    };

    /* ---------------------------------------------------------------- the three runs, as lists of views */
    const hillViews = () => {
      const t = start.slice(), v = [];
      let mv;
      while ((mv = bestStep(t))) { v.push({kind: "hill", tour: t.slice(), mv, d: delta(t, ...mv), L: len(t)}); reverse(t, ...mv); }
      v.push({kind: "stop", tour: t.slice(), L: len(t)});
      return v;
    };
    const annealViews = () => {
      const t = start.slice(), v = [];
      let T = 150, cur = len(t), best = t.slice(), bestL = cur, worse = 0;
      while (T > 0.05) {
        for (let s = 0; s < 60; s++) {
          const i = 1 + Math.floor(rand() * (n - 2)), j = i + 1 + Math.floor(rand() * (n - 1 - i));
          const d = delta(t, i, j), p = d < 0 ? 1 : Math.exp(-d / T), r = d < 0 ? null : rand(), ok = d < 0 || r < p;
          v.push({kind: "anneal", tour: t.slice(), mv: [i, j], d, T, p, r, ok, L: cur, worse});
          if (ok) { reverse(t, i, j); cur += d; if (d > 0) worse++; if (cur < bestL - 1e-9) { bestL = cur; best = t.slice(); } }
        }
        T *= 0.96;
      }
      v.push({kind: "annealEnd", tour: best, L: bestL, last: cur, worse});
      return v;
    };
    const restartViews = () => {
      const v = [];
      let best = null;
      for (let r = 0; r < 10; r++) {
        const s = r === 0 ? start.slice() : shuffled(), res = climb(s), L = len(res.t);
        if (!best || L < best.L) best = {t: res.t, L, run: r + 1};
        v.push({kind: "run", run: r + 1, from: len(s), tour: res.t, L, steps: res.steps, best: {...best}});
      }
      v.push({kind: "restartEnd", tour: best.t, L: best.L, run: best.run, all: v.slice()});
      return v;
    };

    root.innerHTML = `
      <div class="c2-toolbar pq-bar k3-rd-bar"><span class="pq-nav">
        <button type="button" data-r="new">🎲 New random round</button>
        <button type="button" data-r="hill" style="--m:${BLUE}">Hill climbing</button>
        <button type="button" data-r="anneal" style="--m:${ORANGE}">Simulated annealing</button>
        <button type="button" data-r="restart" style="--m:${PURPLE}">Random restarts ×10</button></span>
        <label class="k3-round-best"><input type="checkbox" data-r="best"> show the best round</label></div>
      <div class="c2-toolbar k3-rd-step">
        <button type="button" data-s="first" title="Back to the first step">⏮</button>
        <button type="button" data-s="-1" class="k3-rd-big">◀ Step back</button>
        <button type="button" data-s="1" class="k3-rd-big button-primary">Step ▶</button>
        <button type="button" data-s="play">▶ Play</button>
        <button type="button" data-s="10" data-many>+10</button><button type="button" data-s="100" data-many>+100</button>
        <button type="button" data-s="last" title="Jump to the end">⏭</button>
        <input type="range" min="0" max="0" value="0" data-s="slider" aria-label="Step">
        <b data-s="count"></b></div>
      <div class="k3-round-grid">
        <div class="k3-round-left">
          <figure class="k3-round-map"><svg viewBox="0 0 620 420" data-r="map" role="img"></svg><figcaption data-r="cap"></figcaption></figure>
          <div class="k3-rd-strip" data-r="strip"></div>
          <div class="k3-rd-key"><span><i style="background:${SEG}"></i>part that is reversed</span><span><i class="dash" style="border-color:${RED}"></i>road removed</span><span><i class="dash" style="border-color:${GREEN}"></i>road added</span></div>
        </div>
        <div class="k3-round-right">
          <section class="c2-panel pq-say" style="--pq:${INK}" data-r="saybox"><h4 data-r="phase">Start</h4><div data-r="say" aria-live="polite"></div></section>
          <div data-r="optbox"></div>
        </div></div>
      <div class="k3-round-bottom">
        <div class="k3-round-chart"><svg viewBox="0 0 420 150" data-r="chart" role="img" aria-label="Length of the round, step by step"></svg></div>
        <div class="table-wrap"><table class="k3-roomy k3-round-table"><thead><tr><th>Run</th><th>Length</th><th>vs best</th><th>Steps</th></tr></thead><tbody data-r="runs"></tbody></table></div>
      </div>`;
    const $ = k => U.q(root, `[data-r="${k}"]`), S = k => U.q(root, `[data-s="${k}"]`);
    const clock = U.ticker();
    let showBest = false;
    const colour = () => ({hill: BLUE, anneal: ORANGE, restart: PURPLE}[method] || INK);
    const label = () => ({hill: "Hill climbing", anneal: "Simulated annealing", restart: "Random restarts"}[method] || "Random start");

    /* ---------------------------------------------------------------- drawing */
    const mapSvg = (t, mv) => {
      const out = [`<rect width="620" height="420" rx="12" fill="#f2f7ee"/>`,
        `<path d="M0 300 C120 260 200 330 320 290 S520 250 620 280" stroke="#9cc3e6" stroke-width="10" fill="none" opacity=".55"/>`];
      if (showBest) out.push(`<polygon points="${D.optTour.map(i => P[i].join(",")).join(" ")}" fill="none" stroke="${GREEN}" stroke-width="12" opacity=".22" stroke-linejoin="round"/>`);
      const line = (a, b, st) => `<line x1="${P[a][0]}" y1="${P[a][1]}" x2="${P[b][0]}" y2="${P[b][1]}" ${st}/>`;
      const inSeg = k => mv && k >= mv[0] && k < mv[1];
      for (let k = 0; k < n; k++) {
        const a = t[k], b = t[(k + 1) % n];
        if (mv && (k === mv[0] - 1 || k === mv[1])) continue;            /* the two roads that are removed */
        if (inSeg(k)) out.push(line(a, b, `stroke="${SEG}" stroke-width="13" stroke-linecap="round" opacity=".8"`));
        out.push(line(a, b, `stroke="${colour()}" stroke-width="3.5" stroke-linecap="round"`));
      }
      if (mv) {
        const {a, b, c, e} = ends(t, ...mv);
        for (const [x, y] of [[a, b], [c, e]]) {
          out.push(line(x, y, `stroke="${RED}" stroke-width="3.5" stroke-dasharray="7 6" opacity=".85"`));
          const mx = (P[x][0] + P[y][0]) / 2, my = (P[x][1] + P[y][1]) / 2;
          out.push(`<path d="M${mx - 7} ${my - 7}l14 14M${mx + 7} ${my - 7}l-14 14" stroke="${RED}" stroke-width="3.5"/>`);
        }
        for (const [x, y] of [[a, c], [b, e]]) out.push(line(x, y, `stroke="${GREEN}" stroke-width="4" stroke-dasharray="10 5"`));
      }
      P.forEach((p, i) => {
        out.push(i === 0 ? `<rect x="${p[0] - 15}" y="${p[1] - 15}" width="30" height="30" rx="6" fill="${INK}"/><text x="${p[0]}" y="${p[1] + 5}" class="k3-round-lb" style="fill:#fff;font-size:12px">🚐</text>`
                         : `<circle cx="${p[0]}" cy="${p[1]}" r="14" fill="#fff" stroke="${INK}" stroke-width="2.5"/><text x="${p[0]}" y="${p[1] + 5}" class="k3-round-lb">${NM[i]}</text>`);
      });
      return out.join("");
    };
    const strip = (t, mv) => {
      const seq = (tt, hi) => [...tt, tt[0]].map((c, k) => {
        const s = `<span class="${hi && k >= hi[0] && k <= hi[1] ? "seg" : ""}">${c === 0 ? "🚐" : NM[c]}</span>`;
        return s;
      }).join("<em>→</em>");
      if (!mv) return `<div><small>Round</small>${seq(t)}</div>`;
      const after = t.slice(); reverse(after, ...mv);
      return `<div><small>Now</small>${seq(t, mv)}</div><div><small>After</small>${seq(after, mv)}</div>`;
    };
    const optRows = (v, list, pick) => list.map((o, k) => {
      const {a, b, c, e} = ends(v.tour, o.i, o.j), isPick = pick && o.i === pick[0] && o.j === pick[1];
      const isPrev = preview && o.i === preview[0] && o.j === preview[1];
      const seg = `${NM[v.tour[o.i]]} … ${NM[v.tour[o.j]]}`;
      const tag = isPick ? (v.kind === "anneal" ? "🎲 picked" : "✓ taken") : "";
      return `<tr data-o="${o.i},${o.j}" class="${o.d < -1e-9 ? "sh" : "lo"}${isPick ? " pick" : ""}${isPrev ? " prev" : ""}">` +
        `<td>${k + 1}</td><td>${seg} <small>${o.j - o.i + 1} stops</small></td>` +
        `<td class="rd"><span class="rm">✗ ${road(a, b)}, ${road(c, e)}</span><span class="ad">+ ${road(a, c)}, ${road(b, e)}</span></td>` +
        `<td class="d">${dkm(o.d)}${tag ? `<span class="t">${tag}</span>` : ""}</td></tr>`;
    }).join("");
    const optTable = v => {
      if (!["hill", "stop", "anneal"].includes(v.kind)) return "";
      if (!cache.has(v)) cache.set(v, options(v.tour));
      const list = cache.get(v), shorter = list.filter(o => o.d < -1e-9).length;
      const head = `<div class="k3-rd-opthead"><b>All ${NMOVES} options from this round</b> <span class="c2-good">${shorter} shorter</span> · <span class="c2-bad">${NMOVES - shorter} longer or equal</span><small>Click a row to see it on the map.</small></div>`;
      return head + `<div class="table-wrap k3-rd-opts"><table class="k3-roomy"><thead><tr><th>#</th><th>Reverse</th><th>Roads ✗ out, + in</th><th>Change</th></tr></thead><tbody>${optRows(v, list, v.mv)}</tbody></table></div>`;
    };
    const runTable = v => {
      const all = v.kind === "restartEnd" ? v.all : views.slice(0, pos + 1);
      return `<div class="k3-rd-opthead"><b>Ten hill-climbing runs</b><small>Each run starts from a new random round and climbs until no reversal helps.</small></div>` +
        `<div class="table-wrap k3-rd-opts"><table class="k3-roomy"><thead><tr><th>Run</th><th>Start</th><th>Stopped at</th><th>Steps</th><th>vs best</th></tr></thead><tbody>` +
        all.map(r => `<tr class="${r === v ? "pick" : ""}"><td>${r.run}</td><td>${km(r.from)}</td><td>${km(r.L)}</td><td>${r.steps}</td><td class="${r.L <= D.opt + 1e-6 ? "c2-good" : "c2-bad"}">${pct(r.L)}</td></tr>`).join("") +
        "</tbody></table></div>";
    };
    const explain = v => {
      const L = len(v.tour);
      if (!v.kind) return ["Start", `A random round: <b>${km(L)}</b>. The best possible round is ${km(D.opt)}. Choose a method above, then press <b>Step ▶</b> to go one decision at a time.`];
      if (v.kind === "hill") {
        const {a, b, c, e} = ends(v.tour, ...v.mv);
        return [`Step ${pos + 1} · look at all ${NMOVES} reversals`,
          `The round is <b>${km(L)}</b>. Hill climbing computes the change for every reversal (table) and takes the <b>most negative</b> one: ` +
          `reverse <b>${NM[v.tour[v.mv[0]]]} … ${NM[v.tour[v.mv[1]]]}</b>. Remove ${road(a, b)} (${km(dist(a, b))}) and ${road(c, e)} (${km(dist(c, e))}), ` +
          `add ${road(a, c)} (${km(dist(a, c))}) and ${road(b, e)} (${km(dist(b, e))}). Change <b class="c2-good">${dkm(v.d)}</b> → ${km(L + v.d)}.`];
      }
      if (v.kind === "stop") return ["Stop · local optimum",
        `The round is <b>${km(L)}</b>. Every one of the ${NMOVES} reversals is <b>longer or equal</b> (all rows red), so hill climbing stops. ` +
        (L <= D.opt + 1e-6 ? "This time it is the best round." : `But the best round is ${km(D.opt)} (${pct(L)}): it is stuck in a <b>local optimum</b>. To get better it would first have to accept a longer round.`)];
      if (v.kind === "anneal") {
        const {a, b, c, e} = ends(v.tour, ...v.mv), Tk = v.T * D.km;
        const rule = v.d < 0 ? `It is <b class="c2-good">shorter</b>, so it is always accepted.` :
          `It is <b class="c2-bad">longer</b>. P = e<sup>−Δ/T</sup> = e<sup>−${(v.d * D.km).toFixed(2)} / ${Tk.toFixed(2)}</sup> = <b>${v.p.toFixed(2)}</b>. ` +
          `Random number r = ${v.r.toFixed(2)} ${v.ok ? "&lt;" : "≥"} ${v.p.toFixed(2)} → ${v.ok ? "<b>accepted</b>, the round gets longer on purpose." : "<b>rejected</b>, the round stays as it is."}`;
        return [`Try ${pos + 1} of ${views.length - 1} · T = ${Tk.toFixed(2)} km`,
          `Round: <b>${km(L)}</b>. Annealing does <b>not</b> look for the best option: it picks <b>one at random</b> 🎲. ` +
          `Reverse <b>${NM[v.tour[v.mv[0]]]} … ${NM[v.tour[v.mv[1]]]}</b>: remove ${road(a, b)} and ${road(c, e)}, add ${road(a, c)} and ${road(b, e)}. ` +
          `Change Δ = <b>${dkm(v.d)}</b>. ${rule}`];
      }
      if (v.kind === "annealEnd") return ["Finished · T is cold",
        `Best round seen: <b>${km(v.L)}</b> (${pct(v.L)}). On the way it accepted <b>${v.worse}</b> longer rounds, most of them early while T was high: ` +
        "that is how it walks out of local optima. In the chart: up and down first, then only down."];
      if (v.kind === "run") return [`Run ${v.run} of 10`,
        `A new random round of ${km(v.from)}. Hill climbing takes ${v.steps} steps and stops at <b>${km(v.L)}</b> (${pct(v.L)}). ` +
        `Best so far: ${km(v.best.L)} from run ${v.best.run}.`];
      const stuck = v.all.filter(r => r.L > D.opt + 1e-6).length;
      return ["Keep the best of the ten", `<b>${stuck} of 10</b> runs got stuck above the best. We keep run ${v.run}: <b>${km(v.L)}</b> (${pct(v.L)}).`];
    };

    const cur = () => views[pos] || {tour: start};
    const draw = () => {
      const v = cur(), mv = preview || v.mv, t = v.tour;
      $("map").innerHTML = mapSvg(t, ["hill", "anneal", "stop"].includes(v.kind) || preview ? mv : null);
      $("map").setAttribute("aria-label", `Map of the depot and eleven health posts. ${label()}: ${km(len(t))}.`);
      $("strip").innerHTML = strip(t, mv && v.kind !== "stop" || preview ? mv : null);
      const L = len(t);
      $("cap").innerHTML = `<b style="color:${colour()}">${label()}</b>: ${km(L)} (${pct(L)}) · best possible: <b style="color:${GREEN}">${km(D.opt)}</b>` +
        (preview ? ` · <span class="k3-rd-prevnote">previewing an option</span>` : "");
      const [ph, say] = explain(v);
      $("phase").textContent = ph; $("say").innerHTML = say;
      $("saybox").style.setProperty("--pq", colour());
      $("optbox").innerHTML = v.kind === "run" || v.kind === "restartEnd" ? runTable(v) : optTable(v);
      const pr = U.q(root, ".k3-rd-opts tr.pick"); if (pr && !preview) pr.scrollIntoView({block: "nearest"});
      /* chart: the whole run faint, the part up to this step solid */
      const H = views.length ? views.map(x => x.L) : [len(start)], max = Math.max(...H, D.opt * 1.05), min = D.opt * 0.97;
      const X = i => 40 + 370 * i / Math.max(1, H.length - 1), Y = val => 130 - 112 * (val - min) / (max - min);
      const pts = a => a.map((val, i) => `${X(i)},${Y(val)}`).join(" ");
      $("chart").innerHTML = `<line x1="40" x2="410" y1="${Y(D.opt)}" y2="${Y(D.opt)}" stroke="${GREEN}" stroke-dasharray="6 4" stroke-width="2"/>` +
        `<text x="44" y="${Y(D.opt) - 6}" class="k3-round-ax" style="text-anchor:start;fill:${GREEN}">best possible ${km(D.opt)}</text>` +
        `<polyline points="${pts(H)}" fill="none" stroke="${colour()}" stroke-width="1.5" opacity=".25"/>` +
        `<polyline points="${pts(H.slice(0, pos + 1))}" fill="none" stroke="${colour()}" stroke-width="2.5"/>` +
        `<circle cx="${X(Math.min(pos, H.length - 1))}" cy="${Y(H[Math.min(pos, H.length - 1)])}" r="5" fill="${colour()}"/>` +
        `<text x="40" y="12" class="k3-round-ax" style="text-anchor:start">length of the round</text>` +
        `<text x="410" y="146" class="k3-round-ax" style="text-anchor:end">${method === "restart" ? "run" : method === "anneal" ? "try" : "step"} →</text>` +
        `<text x="36" y="${Y(H[0]) + 4}" class="k3-round-ax" style="text-anchor:end">${(H[0] * D.km).toFixed(0)}</text>`;
      $("runs").innerHTML = runs.map(r => `<tr><td style="color:${r.c};font-weight:700">${r.name}</td><td>${km(r.L)}</td><td class="${r.L <= D.opt + 1e-6 ? "c2-good" : "c2-bad"}">${pct(r.L)}</td><td>${r.steps}</td></tr>`).join("") ||
        `<tr><td colspan="4" style="color:#60748a">No run finished yet.</td></tr>`;
      /* step bar */
      const last = Math.max(0, views.length - 1), sl = S("slider");
      sl.max = last; sl.value = pos; sl.disabled = !views.length;
      S("count").textContent = views.length ? `${method === "anneal" ? "try" : method === "restart" ? "view" : "step"} ${pos + 1} / ${views.length}` : "choose a method";
      root.querySelectorAll("[data-s]").forEach(b => { if (b.tagName === "BUTTON") b.disabled = !views.length; });
      root.querySelectorAll("[data-many]").forEach(b => { b.hidden = method !== "anneal"; });
      S("play").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
      root.querySelectorAll("button[data-r]").forEach(b => b.classList.toggle("on", b.dataset.r === method));
    };

    const finish = () => {
      const v = views[views.length - 1];
      if (!v || v.logged) return;
      v.logged = true;
      if (method === "hill") runs.unshift({name: "Hill climbing", L: v.L, steps: views.length - 1, c: BLUE});
      if (method === "anneal") runs.unshift({name: "Annealing", L: v.L, steps: views.length - 1, c: ORANGE});
      if (method === "restart") runs.unshift({name: "Restarts ×10", L: v.L, steps: v.all.reduce((s, r) => s + r.steps, 0), c: PURPLE});
    };
    const go = to => {
      preview = null;
      pos = Math.max(0, Math.min(views.length - 1, to));
      if (pos === views.length - 1) { finish(); clock.stop(); }
      draw();
    };
    const choose = m => {
      clock.stop(); method = m; preview = null; cache = new Map(); pos = 0;
      views = m === "hill" ? hillViews() : m === "anneal" ? annealViews() : restartViews();
      if (views.length === 1) finish();
      draw();
    };

    root.addEventListener("change", e => { if (e.target.matches('[data-r="best"]')) { showBest = e.target.checked; draw(); } });
    root.addEventListener("input", e => { if (e.target.matches('[data-s="slider"]')) { clock.stop(); go(+e.target.value); } });
    root.addEventListener("click", e => {
      const row = e.target.closest("tr[data-o]");
      if (row) {
        const [i, j] = row.dataset.o.split(",").map(Number);
        preview = preview && preview[0] === i && preview[1] === j ? null : [i, j];
        draw(); return;
      }
      const s = e.target.closest("button[data-s]");
      if (s) {
        const k = s.dataset.s;
        if (k === "play") {
          if (clock.running) clock.stop();
          else {
            if (pos >= views.length - 1) pos = 0;
            const every = method === "anneal" ? 15 : 1;
            clock.start(() => go(pos + every), method === "anneal" ? 60 : U.reducedMotion() ? 2200 : 1300);
          }
          draw(); return;
        }
        clock.stop();
        go(k === "first" ? 0 : k === "last" ? views.length - 1 : pos + Number(k));
        return;
      }
      const b = e.target.closest("button[data-r]");
      if (!b) return;
      const k = b.dataset.r;
      if (k === "new") { clock.stop(); start = shuffled(); method = null; views = []; pos = 0; preview = null; draw(); }
      else choose(k);
    });
    draw();
    return () => clock.stop();
  };
})();
