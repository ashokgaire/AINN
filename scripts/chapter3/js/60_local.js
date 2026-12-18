/* Eight queens twice: with one board that climbs, and with a population of boards. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch3Logic;
  const queen = `<path d="M-15 12H15L19 -8L9 1L0 -15L-9 1L-19 -8Z" /><path d="M-15 16H15" stroke-width="4" stroke-linecap="round"/><circle cx="0" cy="-17" r="3.4"/><circle cx="-19" cy="-10" r="3"/><circle cx="19" cy="-10" r="3"/>`;

  /* Hill climbing on eight queens, with the algorithm visible: every step is "look" (56 neighbours scored, best chosen)
     and then "move" or "stop". Optional random restart. 1000 attempts with a histogram, and replay of a solved run. */
  const ALGO = [
    "<b>current</b> ← a random board: one queen in each column",
    "look at all <b>56 neighbours</b>: move one queen inside its column, count the attacking pairs <b>h</b>",
    "<b>best</b> ← the neighbour with the smallest h (if several are equal: pick one by chance)",
    "if h(best) ≥ h(current): <b>stop</b>, no neighbour is better (local minimum or plateau)",
    "<b>current</b> ← best, and go back to line 2",
    "<i>random restart:</i> if it stopped with h &gt; 0, go back to line 1",
  ];
  const climb = (q, random, side) => {        // one attempt, recorded: [{q, h}] after every move
    q = [...q];
    const path = [{q: [...q], h: L.attacks(q)}];
    let left = side;
    while (L.attacks(q)) {
      const s = L.queenStep(q, random, left > 0);
      if (!s) break;
      left = s.side ? left - 1 : side;
      q[s.move[0]] = s.move[1];
      path.push({q: [...q], h: s.value});
    }
    return path;
  };

  Sims["k3-queens"] = function (root) {
    root.innerHTML = `
      <div class="q3-cols">
        <div>
          <div class="q3-board"><svg viewBox="0 0 480 480" data-q8="svg" role="group" aria-label="Chess board with eight queens"></svg></div>
          <p class="c2-small">Small number on a square = h if the queen of that column moved there. Green = the smallest h. Red lines = pairs that attack each other. Click a square to move a queen yourself.</p>
        </div>
        <div class="c2-stack">
          <div class="q3-score"><b data-q8="now"></b><span><b class="q3-hname">h</b> = pairs of queens that attack each other. Goal: <b>0</b>.<br><small data-q8="where"></small></span></div>
          <div class="c2-toolbar"><button type="button" class="button-primary" data-q8="step">Next step ▶</button><button type="button" data-q8="run">▶ Play</button><button type="button" data-q8="new">New random board</button></div>
          <div class="q3-opts"><label class="c2-check"><input type="checkbox" data-q8="restart"> Random restart when stuck</label><label class="c2-check"><input type="checkbox" data-q8="side"> Allow up to 100 steps to the side</label></div>
          <section class="c2-panel"><h4>The algorithm: hill climbing (going down to h = 0)</h4><ol class="q3-algo" data-q8="algo">${ALGO.map(a => `<li>${a}</li>`).join("")}</ol></section>
          <section class="c2-panel"><h4>This step</h4><p class="t3-say q3-say" data-q8="say" aria-live="polite"></p></section>
          <section class="c2-panel"><h4>h after every move</h4><svg class="q3-chart" viewBox="0 0 460 150" data-q8="chart" role="img" aria-label="h after every move"></svg></section>
        </div>
      </div>
      <section class="c2-panel q3-many"><h4>1000 random boards</h4>
        <div class="c2-toolbar"><button type="button" data-q8="many">Test hill climbing 1000 times</button><button type="button" data-q8="replay" disabled>▶ Play a solved run</button><span class="c2-small">Guess first: how many of the 1000 reach h = 0?</span></div>
        <div class="q3-mcols"><div class="c2-table-wrap"><table class="c2-table"><thead><tr><th>Hill climbing</th><th>Solved</th><th>Steps if solved</th><th>Steps if stuck</th></tr></thead><tbody data-q8="rows"></tbody></table></div>
          <div><svg class="q3-hist" viewBox="0 0 360 170" data-q8="hist" role="img" aria-label="Where the 1000 attempts ended"></svg></div></div></section>`;
    const $ = n => U.q(root, `[data-q8="${n}"]`);
    const clock = U.ticker();
    let random = U.rng(12), seed = 40;
    let q, steps, left, attempt, phase, look, hist, rows = [], ends = null, solvedRuns = [], replay = null;
    const C = 60;
    const side = () => $("side").checked;
    const restart = () => $("restart").checked;

    const drawChart = () => {
      const all = hist.flat(), n = Math.max(all.length - 1, 1), top = Math.max(...all.map(x => x.h), 4);
      const X0 = 30, W = 420, Y0 = 125, H = 110, xy = (i, h) => [X0 + (i / n) * W, Y0 - (h / top) * H];
      let out = [0, Math.round(top / 2), top].map(v => `<line x1="${X0}" x2="${X0 + W}" y1="${xy(0, v)[1]}" y2="${xy(0, v)[1]}" stroke="#e3eaf0"/><text x="${X0 - 5}" y="${xy(0, v)[1] + 4}" text-anchor="end" class="q3-ax">${v}</text>`).join("");
      let i = 0;
      hist.forEach((run, k) => {
        if (k) out += `<line x1="${xy(i, 0)[0]}" x2="${xy(i, 0)[0]}" y1="${Y0 - H}" y2="${Y0}" stroke="#c0412b" stroke-dasharray="4 3"/><text x="${xy(i, 0)[0] + 3}" y="${Y0 - H + 10}" class="q3-ax" style="fill:#c0412b">restart</text>`;
        const pts = run.map((p, j) => xy(i + j, p.h).join(","));
        out += `<polyline points="${pts.join(" ")}" fill="none" stroke="#21374e" stroke-width="2.5"/>` + run.map((p, j) => `<circle cx="${xy(i + j, p.h)[0]}" cy="${xy(i + j, p.h)[1]}" r="3.5" fill="${p.h ? "#21374e" : "#11785a"}"/>`).join("");
        i += run.length;
      });
      out += `<text x="${X0 + W}" y="145" text-anchor="end" class="q3-ax">moves →</text><text x="2" y="10" class="q3-ax">h</text>`;
      $("chart").innerHTML = out;
    };
    const drawHist = () => {
      if (!ends) { $("hist").innerHTML = ""; return; }
      const keys = ["0", "1", "2", "3", "4+"], counts = keys.map((k, i) => (i < 4 ? ends[i] || 0 : Object.entries(ends).filter(([h]) => Number(h) >= 4).reduce((a, [, v]) => a + v, 0)));
      const top = Math.max(...counts, 1);
      $("hist").innerHTML = `<text x="4" y="14" class="q3-ax">where the attempts ended (h at the stop)</text>` + counts.map((v, i) => {
        const x = 30 + i * 66, hh = (v / top) * 100;
        return `<rect x="${x}" y="${132 - hh}" width="48" height="${hh}" rx="4" fill="${i ? "#d9826e" : "#3aa57a"}"/><text x="${x + 24}" y="${126 - hh}" text-anchor="middle" class="q3-ax" style="font-weight:700">${v}</text><text x="${x + 24}" y="150" text-anchor="middle" class="q3-ax">h = ${keys[i]}</text>`;
      }).join("") + `<text x="30" y="166" class="q3-ax">green: solved · red: stuck in a local minimum</text>`;
    };
    let lastLine = 1;
    const draw = (text, line = lastLine) => {
      lastLine = line;
      const table = L.queenTable(q), now = L.attacks(q);
      const showBest = phase === "look" || phase === "stuck";
      const low = look ? look.low : null;
      const pairs = [];
      for (let a = 0; a < 8; a += 1) for (let b = a + 1; b < 8; b += 1) if (q[a] === q[b] || Math.abs(q[a] - q[b]) === b - a) pairs.push(`<path d="M${a * C + 30} ${q[a] * C + 30}L${b * C + 30} ${q[b] * C + 30}"/>`);
      let arrow = "";
      if (phase === "look" && look.move) {
        const [c, r] = look.move;
        arrow = `<g class="q3-arrow"><path d="M${c * C + 30} ${q[c] * C + 30}L${c * C + 30} ${r * C + (r > q[c] ? 12 : 48)}"/><rect x="${c * C + 3}" y="${r * C + 3}" width="${C - 6}" height="${C - 6}" rx="6"/></g>`;
      }
      $("svg").innerHTML = table.map((col, c) => col.map((v, r) => {
        const here = q[c] === r;
        const best = showBest && !here && v === low;
        return `<g data-sq="${c},${r}" class="q3-sq ${(c + r) % 2 ? "dark" : ""} ${best ? (low < now ? "best" : "even") : ""}" transform="translate(${c * C} ${r * C})"><rect width="${C}" height="${C}"/>${here ? "" : `<text x="30" y="37">${v}</text>`}</g>`;
      }).join("")).join("") + `<g class="q3-attack">${pairs.join("")}</g>` + arrow + q.map((r, c) => `<g class="q3-queen ${now ? "" : "won"}" style="transform:translate(${c * C + 30}px,${r * C + 31}px)">${queen}</g>`).join("");
      $("now").textContent = now;
      $("now").className = now ? "" : "zero";
      $("where").textContent = replay ? `Replay of a solved run · attempt ${attempt} · move ${steps}` : `Attempt ${attempt} · ${steps} move${steps === 1 ? "" : "s"} in this attempt`;
      $("run").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
      U.qa(root, ".q3-algo li").forEach((li, i) => li.classList.toggle("on", i + 1 === line));
      $("rows").innerHTML = rows.map(r => `<tr><td>${r.n}</td><td><b>${U.fmt(r.ok / 10, 1)}%</b></td><td>${r.a}</td><td>${r.b}</td></tr>`).join("") || `<tr><td colspan="4">Press the button.</td></tr>`;
      $("replay").disabled = !solvedRuns.length;
      if (text !== undefined) $("say").innerHTML = text;
      drawChart();
      drawHist();
    };
    const begin = (board, text) => {
      q = [...board];
      steps = 0;
      left = 100;
      look = null;
      phase = "ready";
      hist.push([{q: [...q], h: L.attacks(q)}]);
      draw(text, 1);
    };
    const start = (board, text) => {
      clock.stop();
      replay = null;
      attempt = 1;
      hist = [];
      begin(board, text);
    };

    /* one click of "Next step" */
    const step = () => {
      const now = L.attacks(q);
      if (replay) return replayStep();
      if (phase === "solved" || (phase === "stuck" && !restart())) { clock.stop(); return draw(); }
      if (phase === "stuck") {
        attempt += 1;
        const board = L.randomQueens(random);
        return begin(board, `<b>Random restart.</b> Attempt ${attempt} starts on a new random board with h = ${L.attacks(board)}. Line 1 again.`);
      }
      if (phase === "ready") {
        if (!now) { phase = "solved"; clock.stop(); return draw(`<b class="c2-good">h = 0: no queen attacks another. Solved</b> in attempt ${attempt}, after ${steps} moves.`, 4); }
        const s = L.queenStep(q, random, side() && left > 0);
        const table = L.queenTable(q);
        const low = Math.min(...table.flatMap((col, c) => col.filter((_, r) => r !== q[c])));
        const count = table.flatMap((col, c) => col.filter((v, r) => r !== q[c] && v === low)).length;
        look = {low, move: s ? s.move : null, side: s && s.side};
        if (!s) {
          phase = "stuck";
          if (!restart()) clock.stop();
          return draw(`Looked at all 56 neighbours. The smallest h is <b>${low}</b>${low === now ? `, the same as now (${now})${side() ? ", and no side steps are left" : ""}` : `, worse than now (${now})`}. <b class="c2-bad">Stop: stuck with h = ${now}.</b> ${low === now ? "This is a plateau: every move keeps h or makes it worse." : "This is a local minimum: every single move makes it worse."}${restart() ? " Next: random restart." : " Switch on “Random restart” to try again automatically."}`, 4);
        }
        phase = "look";
        return draw(`Looked at all 56 neighbours (7 squares in each of 8 columns). The smallest h is <b>${low}</b>, on ${count} square${count > 1 ? "s" : ""} (green)${count > 1 ? `; one is picked by chance` : ""}: column ${s.move[0] + 1}, row ${s.move[1] + 1}. ${s.side ? `It is not better than ${now}, only equal: a <b>step to the side</b> (${left - 1} left).` : `${low} &lt; ${now}, so it is better.`}`, 3);
      }
      // phase look → move
      const [c, r] = look.move;
      left = look.side ? left - 1 : 100;
      const old = L.attacks(q);
      q = q.map((v, i) => (i === c ? r : v));
      steps += 1;
      hist[hist.length - 1].push({q: [...q], h: L.attacks(q)});
      phase = "ready";
      const h = L.attacks(q);
      if (!h) { phase = "solved"; clock.stop(); return draw(`Move ${steps}: the queen of column ${c + 1} goes to row ${r + 1}. h ${old} → <b>0</b>. <b class="c2-good">Solved</b> in attempt ${attempt}.`, 5); }
      return draw(`Move ${steps}: the queen of column ${c + 1} goes to row ${r + 1}. h ${old} → <b>${h}</b>. Back to line 2.`, 5);
    };

    /* replay of a recorded solved run: failed attempts fast, the solved one move by move */
    const replayStep = () => {
      const R = replay;
      const run = R.runs[R.k];
      if (R.k === R.runs.length - 1 && R.j === run.length - 1) { clock.stop(); return draw(); }
      if (R.j < run.length - 1) {
        R.j += 1;
        q = run[R.j].q;
        steps = R.j;
        hist[hist.length - 1].push({q: [...q], h: run[R.j].h});
        const last = R.k === R.runs.length - 1;
        if (last && R.j === run.length - 1) {
          clock.stop();
          return draw(`<b class="c2-good">Solved: h = 0.</b> Rows from column 1 to 8: <b>${q.map(r => r + 1).join(" ")}</b>. ${R.runs.length > 1 ? `It needed ${R.runs.length} attempts: ${R.runs.length - 1} got stuck first.` : "The first attempt worked."} Every queen is alone in its row and on its diagonals.`, 5);
        }
        return draw(`Attempt ${attempt}, move ${R.j}: h = ${run[R.j].h}.`, 5);
      }
      // this attempt is over and stuck: restart
      R.k += 1;
      R.j = 0;
      attempt += 1;
      q = R.runs[R.k][0].q;
      steps = 0;
      hist.push([{q: [...q], h: R.runs[R.k][0].h}]);
      return draw(`Attempt ${attempt - 1} got stuck with h = ${R.runs[R.k - 1].at(-1).h}. <b>Random restart</b>: a new board with h = ${R.runs[R.k][0].h}.`, 6);
    };

    $("step").addEventListener("click", () => { clock.stop(); step(); });
    $("run").addEventListener("click", () => {
      if (clock.running) clock.stop();
      else {
        if (phase === "solved" && !replay) start(L.randomQueens(random), "A new random board.");
        clock.start(step, U.reducedMotion() ? 1600 : (replay ? 650 : 900));
      }
      draw();
    });
    $("new").addEventListener("click", () => {
      const board = L.randomQueens(random);
      start(board, `A new random board: one queen in each column, each in a random row. h = ${L.attacks(board)}.`);
    });
    $("side").addEventListener("change", () => start(q, "Side steps changed. The same board starts again."));
    $("restart").addEventListener("change", () => draw());
    $("many").addEventListener("click", () => {
      const sideN = side() ? 100 : 0;
      let ok = 0, a = 0, b = 0;
      ends = {};
      const found = [];
      for (let i = 0; i < 1000; i += 1) {
        const r = U.rng(9000 + i * 7 + sideN), board = L.randomQueens(r);
        const path = climb(board, r, sideN), end = path.at(-1).h;
        ends[end] = (ends[end] || 0) + 1;
        if (!end) { ok += 1; a += path.length - 1; } else b += path.length - 1;
        found.push(path);
      }
      // the first solved attempt, together with the stuck attempts before it, as one random-restart run
      const first = found.findIndex(p => !p.at(-1).h);
      solvedRuns = first >= 0 ? found.slice(Math.max(0, first - 4), first + 1) : [];
      const name = sideN ? "with side steps" : "only downhill";
      rows = [...rows.filter(x => x.n !== name), {n: name, ok, a: ok ? Math.round(a / ok) : "–", b: ok < 1000 ? Math.round(b / (1000 - ok)) : "–"}];
      draw(sideN ? `With side steps <b>${U.fmt(ok / 10, 1)}%</b> of the boards reach h = 0. Plateaus often have an exit. The price: more moves.` : `Only <b>${U.fmt(ok / 10, 1)}%</b> reach h = 0. Look at the histogram: most attempts stop at h = 1 or 2, a local minimum, after only a few moves. A failure is cheap, so random restart simply tries again: about ${Math.round(1000 / Math.max(ok, 1))} attempts on average.`);
    });
    $("replay").addEventListener("click", () => {
      clock.stop();
      replay = {runs: solvedRuns, k: 0, j: 0};
      attempt = 1;
      hist = [];
      q = solvedRuns[0][0].q;
      steps = 0;
      phase = "ready";
      look = null;
      hist.push([{q: [...q], h: solvedRuns[0][0].h}]);
      draw(`Replay of random-restart hill climbing from the test: ${solvedRuns.length > 1 ? `${solvedRuns.length - 1} attempt${solvedRuns.length > 2 ? "s" : ""} that got stuck, then` : ""} one that reaches h = 0. Press ▶ Play or Next step.`, 1);
      clock.start(step, U.reducedMotion() ? 1600 : 650);
      draw();
    });
    $("svg").addEventListener("click", e => {
      const s = e.target.closest("[data-sq]");
      if (!s) return;
      clock.stop();
      replay = null;
      const [c, r] = s.dataset.sq.split(",").map(Number);
      q = q.map((v, i) => (i === c ? r : v));
      phase = "ready";
      look = null;
      hist[hist.length - 1].push({q: [...q], h: L.attacks(q)});
      draw(`You moved the queen of column ${c + 1}. h = ${L.attacks(q)}.`, 2);
    });
    start([4, 5, 6, 3, 4, 5, 6, 5], "The board has 17 attacking pairs. Press <b>Next step</b>: the algorithm first looks at all 56 neighbours.");
    return () => clock.stop();
  };

  /* ---------- the genetic algorithm ---------- */
  const MUT = [0, 0.1, 0.3, 0.6, 0.9];
  Sims["k3-genetic"] = function (root) {
    root.innerHTML = `
      <div class="c2-toolbar"><button type="button" class="button-primary" data-e="next">Next stage ▶</button><button type="button" data-e="gen">One generation</button><button type="button" data-e="run">▶ Run to a solution</button><button type="button" data-e="new">New population</button>
        <label class="c2-slider e3-slider">Children that mutate<input type="range" min="0" max="4" value="3" data-e="mut"><output data-e="mut-out"></output></label>
        <label class="c2-check"><input type="checkbox" data-e="elite" checked> Keep the two best boards</label></div>
      <div class="e3-stages" data-e="stages"></div>
      <div class="e3-cols">
        <section class="c2-panel e3-table" data-e="table"></section>
        <div class="c2-stack"><section class="c2-panel"><h4>The best board</h4><div class="e3-best"><svg viewBox="0 0 160 160" data-e="mini"></svg><div data-e="best"></div></div></section>
          <section class="c2-panel"><h4>Fitness over the generations</h4><svg class="c2-chart" data-e="chart"></svg><div class="c2-legend"><span><i class="c2-sw" style="background:#0f9d76"></i>best board</span><span><i class="c2-sw" style="background:#8395a7"></i>average</span></div></section></div>
      </div>`;
    const $ = n => U.q(root, `[data-e="${n}"]`);
    const clock = U.ticker();
    const STAGES = [["1", "Fitness", "Count the pairs that do not attack each other. 28 is perfect."], ["2", "Selection", "A fitter board becomes a parent more often."], ["3", "Crossover", "Cut two parents at the same place and swap the tails."], ["4", "Mutation", "Change one digit of some children by chance."]];
    const SIZE = 20;
    let seed = 2, random, people, gen, stage, round, history, over;
    const mut = () => MUT[Number($("mut").value)];
    const best = () => people.reduce((a, b) => (L.fitness(b) > L.fitness(a) ? b : a));
    const prepare = () => {
      round = L.generation(people, random, mut(), $("elite").checked ? 2 : 0);
    };
    const digits = (q, cut, flip, changed = null) => `<code>${q.map((r, i) => `<i class="${cut === undefined ? "" : (i < cut) !== flip ? "a" : "b"} ${changed === i ? "m" : ""}">${r + 1}</i>`).join("")}</code>`;
    const draw = () => {
      $("mut-out").textContent = `${Math.round(mut() * 100)}%`;
      $("stages").innerHTML = STAGES.map(([n, t, d], i) => `<div class="${i === stage ? "on" : ""}"><b>${n} ${t}</b><span>${d}</span></div>`).join("");
      const fit = people.map(L.fitness), sum = fit.reduce((a, b) => a + b, 0);
      if (stage === 0) {
        const order = people.map((_, i) => i).sort((a, b) => fit[b] - fit[a]);
        $("table").innerHTML = `<h4>Generation ${gen}: ${SIZE} boards, the best ten are shown</h4><div class="e3-list">${order.slice(0, 10).map(i => `<div>${digits(people[i])}<span class="bar"><em style="width:${(fit[i] / 28) * 100}%"></em></span><b>${fit[i]}</b><small>${U.fmt((fit[i] / sum) * 100, 1)}%</small></div>`).join("")}</div><p class="c2-small">One digit for each column: the row of its queen, counted from the top. The percentage is the chance to be chosen as a parent.</p>`;
      } else {
        $("table").innerHTML = `<h4>${["", "Pairs of parents", "Parents, the cut, and their children", "The children after the mutation"][stage]} (5 of ${SIZE / 2} pairs)</h4><div class="e3-pairs">${round.pairs.slice(0, 5).map(p => `<div><div>${digits(people[p.a], stage > 1 ? p.cut : undefined, false)}<small>${fit[p.a]}</small>${digits(people[p.b], stage > 1 ? p.cut : undefined, true)}<small>${fit[p.b]}</small></div>${stage > 1 ? `<span>→</span><div>${[0, 1].map(k => `${digits(stage > 2 ? p.kids[k] : p.clean[k], p.cut, k === 1, stage > 2 ? p.changed[k] : null)}<small>${L.fitness(stage > 2 ? p.kids[k] : p.clean[k])}</small>`).join("")}</div>` : ""}</div>`).join("")}</div><p class="c2-small">${stage === 1 ? "The same board can be a parent several times." : stage === 2 ? "Blue comes from the first parent, orange from the second." : "A digit with a frame was changed by chance."}</p>`;
      }
      const b = best();
      $("mini").innerHTML = Array.from({length: 64}, (_, i) => `<rect x="${(i % 8) * 20}" y="${Math.floor(i / 8) * 20}" width="20" height="20" fill="${((i % 8) + Math.floor(i / 8)) % 2 ? "#c9b08a" : "#f3ead8"}"/>`).join("") + b.map((r, c) => `<g transform="translate(${c * 20 + 10} ${r * 20 + 11}) scale(.42)" class="q3-queen">${queen}</g>`).join("");
      $("best").innerHTML = `<b>${L.fitness(b)}</b> of 28<br>${L.attacks(b)} attacks<br>generation ${gen}${over ? `<br><strong class="c2-good">Solved!</strong>` : ""}`;
      U.lineChart($("chart"), {series: [{values: history.map(h => h[1]), color: "#8395a7"}, {values: history.map(h => h[0]), color: "#0f9d76", width: 3}], height: 165, xLabel: "generation"});
      $("run").textContent = clock.running ? "❚❚ Pause" : "▶ Run to a solution";
      for (const n of ["next", "gen", "run"]) $(n).disabled = over;
    };
    const advance = () => {
      people = round.next;
      gen += 1;
      stage = 0;
      const fit = people.map(L.fitness);
      history.push([Math.max(...fit), fit.reduce((a, b) => a + b, 0) / fit.length]);
      over = Math.max(...fit) === 28;
      prepare();
    };
    const reset = () => {
      clock.stop();
      random = U.rng(seed);
      people = Array.from({length: SIZE}, () => L.randomQueens(random));
      gen = 0;
      stage = 0;
      over = false;
      const fit = people.map(L.fitness);
      history = [[Math.max(...fit), fit.reduce((a, b) => a + b, 0) / fit.length]];
      prepare();
      draw();
    };
    $("next").addEventListener("click", () => {
      clock.stop();
      if (stage < 3) stage += 1;
      else advance();
      draw();
    });
    $("gen").addEventListener("click", () => {
      clock.stop();
      advance();
      draw();
    });
    $("run").addEventListener("click", () => {
      if (clock.running) clock.stop();
      else clock.start(() => {
        for (let i = 0; i < (gen < 20 ? 1 : 4) && !over; i += 1) advance();
        if (over || gen >= 3000) clock.stop();
        draw();
      }, 60);
      draw();
    });
    $("new").addEventListener("click", () => {
      seed += 1;
      reset();
    });
    $("mut").addEventListener("input", () => {
      stage = 0;
      prepare();
      draw();
    });
    $("elite").addEventListener("change", () => {
      stage = 0;
      prepare();
      draw();
    });
    reset();
    return () => clock.stop();
  };
})();
