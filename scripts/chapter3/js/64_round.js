/* A vaccine round through eleven health posts (data from chapter3_applied.py): hill climbing with 2-opt, random restarts
   and simulated annealing on the same map. The map shows the current round, the chart its length step by step, and the
   table every run against the best possible round (calculated exactly in Python). */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const BLUE = "#1f63ad", ORANGE = "#b34a14", GREEN = "#1d8a5b", PURPLE = "#8e5bd8", INK = "#21374e";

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
    const P = D.pts, n = P.length;
    const dist = (a, b) => Math.hypot(P[a][0] - P[b][0], P[a][1] - P[b][1]);
    const len = t => t.reduce((s, c, i) => s + dist(c, t[(i + 1) % n]), 0);
    const km = v => `${(v * D.km).toFixed(1)} km`;
    const pct = v => v <= D.opt + 1e-6 ? "best" : `+${((v / D.opt - 1) * 100).toFixed(1)} %`;
    let rand = rng(42), tour = D.start.slice(), history = [len(tour)], runs = [], timer = null, colour = INK, label = "Random start", showBest = false;

    const shuffled = () => { const r = [0, ...Array.from({length: n - 1}, (_, i) => i + 1).sort(() => rand() - 0.5)]; return r; };
    const delta = (t, i, j) => {
      const a = t[i - 1], b = t[i], c = t[j], e = t[(j + 1) % n];
      return dist(a, c) + dist(b, e) - dist(a, b) - dist(c, e);
    };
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

    root.innerHTML = `
      <div class="c2-toolbar pq-bar"><span class="pq-nav">
        <button type="button" data-r="new">🎲 New random round</button>
        <button type="button" class="button-primary" data-r="hill" style="background:${BLUE};border-color:${BLUE}">Hill climbing</button>
        <button type="button" data-r="restart">Random restarts ×10</button>
        <button type="button" data-r="anneal">Simulated annealing</button>
        <label class="k3-round-best"><input type="checkbox" data-r="best"> show the best round</label></span></div>
      <div class="k3-round-grid">
        <figure class="k3-round-map"><svg viewBox="0 0 620 420" data-r="map" role="img"></svg><figcaption data-r="cap"></figcaption></figure>
        <div class="k3-round-right">
          <div class="k3-round-chart"><svg viewBox="0 0 420 170" data-r="chart" role="img" aria-label="Length of the round, step by step"></svg></div>
          <section class="c2-panel pq-say" style="--pq:${BLUE}"><h4 data-r="phase">Start</h4><div data-r="say" aria-live="polite"></div></section>
          <div class="table-wrap"><table class="k3-roomy k3-round-table"><thead><tr><th>Run</th><th>Length</th><th>vs best</th><th>Steps</th></tr></thead><tbody data-r="runs"></tbody></table></div>
        </div></div>`;
    const $ = k => U.q(root, `[data-r="${k}"]`);

    const draw = say => {
      const out = [`<rect width="620" height="420" rx="12" fill="#f2f7ee"/>`,
        `<path d="M0 300 C120 260 200 330 320 290 S520 250 620 280" stroke="#9cc3e6" stroke-width="10" fill="none" opacity=".55"/>`];
      if (showBest) out.push(`<polygon points="${D.optTour.map(i => P[i].join(",")).join(" ")}" fill="none" stroke="${GREEN}" stroke-width="12" opacity=".25" stroke-linejoin="round"/>`);
      out.push(`<polygon points="${tour.map(i => P[i].join(",")).join(" ")}" fill="none" stroke="${colour}" stroke-width="3.5" stroke-linejoin="round"/>`);
      P.forEach((p, i) => {
        out.push(i === 0 ? `<rect x="${p[0] - 15}" y="${p[1] - 15}" width="30" height="30" rx="6" fill="${INK}"/><text x="${p[0]}" y="${p[1] + 5}" class="k3-round-lb" style="fill:#fff;font-size:12px">🚐</text>`
                         : `<circle cx="${p[0]}" cy="${p[1]}" r="14" fill="#fff" stroke="${INK}" stroke-width="2.5"/><text x="${p[0]}" y="${p[1] + 5}" class="k3-round-lb">${D.names[i]}</text>`);
      });
      $("map").innerHTML = out.join("");
      const L = len(tour);
      $("cap").innerHTML = `<b style="color:${colour}">${label}</b>: ${km(L)} (${pct(L)}) · best possible: <b style="color:${GREEN}">${km(D.opt)}</b>`;
      $("map").setAttribute("aria-label", `Map of the depot and eleven health posts. ${label}: ${km(L)}.`);
      /* chart */
      const H = history, max = Math.max(...H, D.opt * 1.05), min = D.opt * 0.97, X = i => 40 + 370 * i / Math.max(1, H.length - 1), Y = v => 150 - 130 * (v - min) / (max - min);
      $("chart").innerHTML = `<line x1="40" x2="410" y1="${Y(D.opt)}" y2="${Y(D.opt)}" stroke="${GREEN}" stroke-dasharray="6 4" stroke-width="2"/>` +
        `<text x="44" y="${Y(D.opt) - 6}" class="k3-round-ax" style="text-anchor:start;fill:${GREEN}">best possible ${km(D.opt)}</text>` +
        `<polyline points="${H.map((v, i) => `${X(i)},${Y(v)}`).join(" ")}" fill="none" stroke="${colour}" stroke-width="2.5"/>` +
        `<text x="40" y="14" class="k3-round-ax" style="text-anchor:start">length of the round</text><text x="410" y="166" class="k3-round-ax" style="text-anchor:end">${label === "Random restarts" ? "run" : "step"} → ${H.length - 1}</text>` +
        `<text x="36" y="${Y(H[0]) + 4}" class="k3-round-ax" style="text-anchor:end">${(H[0] * D.km).toFixed(0)}</text>`;
      if (say) { $("say").innerHTML = say; $("phase").textContent = label; }
      $("runs").innerHTML = runs.map(r => `<tr><td style="color:${r.c};font-weight:700">${r.name}</td><td>${km(r.L)}</td><td class="${r.L <= D.opt + 1e-6 ? "c2-good" : "c2-bad"}">${pct(r.L)}</td><td>${r.steps}</td></tr>`).join("") ||
        `<tr><td colspan="4" style="color:#60748a">No run yet.</td></tr>`;
    };
    const stop = () => { if (timer) { clearInterval(timer); timer = null; } };
    const animate = (frames, every, done) => {
      stop();
      let k = 0;
      const fast = U.reducedMotion();
      if (fast) { frames.forEach(f => f()); return done(); }
      timer = setInterval(() => {
        for (let s = 0; s < every && k < frames.length; s++) frames[k++]();
        draw();
        if (k >= frames.length) { stop(); done(); }
      }, 60);
    };

    root.addEventListener("change", e => { if (e.target.matches('[data-r="best"]')) { showBest = e.target.checked; draw(); } });
    root.addEventListener("click", e => {
      const b = e.target.closest("button[data-r]");
      if (!b) return;
      const k = b.dataset.r;
      if (k === "new") {
        stop(); tour = shuffled(); history = [len(tour)]; colour = INK; label = "Random start";
        draw(`A new random round: ${km(len(tour))}. Look for roads that cross: each crossing can be removed by one reversal.`);
      } else if (k === "hill") {
        stop(); colour = BLUE; label = "Hill climbing";
        const startL = len(tour), t = tour.slice(), frames = [];
        let mv, steps = 0;
        history = [startL];
        while ((mv = bestStep(t))) { reverse(t, ...mv); steps++; const snap = t.slice(); frames.push(() => { tour = snap; history.push(len(snap)); }); }
        frames.push(() => {});
        draw(`Hill climbing: in each step try all ${(n - 2) * (n - 1) / 2} reversals and take the one that shortens the round most…`);
        animate(frames, 1, () => {
          const L = len(tour);
          runs.unshift({name: "Hill climbing", L, steps, c: BLUE});
          draw(steps === 0 ? `No reversal makes this round shorter: it is already a local optimum (${km(L)}).` :
            `Stopped after <b>${steps}</b> steps at <b>${km(L)}</b>. No single reversal makes it shorter. ` +
            (L <= D.opt + 1e-6 ? "This time it is the best round." : `But the best round is ${km(D.opt)}: hill climbing is stuck in a <b>local optimum</b>.`));
        });
      } else if (k === "restart") {
        stop(); colour = PURPLE; label = "Random restarts";
        let best = null, stuck = 0, steps = 0;
        history = [];
        for (let r = 0; r < 10; r++) {
          const s = r === 0 ? tour.slice() : shuffled(), res = climb(s), L = len(res.t);
          steps += res.steps; history.push(L);
          if (L > D.opt + 1e-6) stuck++;
          if (!best || L < len(best)) best = res.t;
        }
        tour = best;
        runs.unshift({name: "Restarts ×10", L: len(best), steps, c: PURPLE});
        draw(`Ten runs of hill climbing from ten random rounds (the chart shows where each one stopped). <b>${stuck} of 10</b> got stuck above the best. ` +
             `We keep the shortest: <b>${km(len(best))}</b> (${pct(len(best))}).`);
      } else if (k === "anneal") {
        stop(); colour = ORANGE; label = "Simulated annealing";
        const t = tour.slice(), frames = [];
        let T = 150, cur = len(t), steps = 0, worse = 0, best = t.slice(), bestL = cur;
        history = [cur];
        while (T > 0.05) {
          for (let s = 0; s < 60; s++) {
            const i = 1 + Math.floor(rand() * (n - 2)), j = i + 1 + Math.floor(rand() * (n - 1 - i));
            const d = delta(t, i, j);
            if (d < 0 || rand() < Math.exp(-d / T)) { reverse(t, i, j); cur += d; steps++; if (d > 0) worse++; if (cur < bestL - 1e-9) { bestL = cur; best = t.slice(); } }
          }
          T *= 0.96;
          const snap = t.slice(), c = cur;
          frames.push(() => { tour = snap; history.push(c); });
        }
        frames.push(() => { tour = best; });
        draw("Annealing: a random reversal; shorter is always kept, longer is kept with probability e<sup>−Δ/T</sup>. T falls slowly…");
        animate(frames, 3, () => {
          runs.unshift({name: "Annealing", L: bestL, steps, c: ORANGE});
          draw(`Finished: <b>${km(bestL)}</b> (${pct(bestL)}). It accepted <b>${worse}</b> longer rounds on the way, most of them early, while T was high: ` +
               "that is how it walks out of local optima. Look at the chart: up and down first, then only down.");
        });
      }
    });
    draw(`A random round: <b>${km(len(tour))}</b>. The best possible round is ${km(D.opt)}. Press <b>Hill climbing</b>.`);
    return stop;
  };
})();
