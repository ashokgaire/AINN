/* A climber in the fog: hill climbing and simulated annealing on one line of mountains.
   A state is a place from 0 to 100, its value is the height. The slides and Lab 3 of Chapter 3 use the same page. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const bump = (x, at, wide) => Math.exp(-(((x - at) / wide) ** 2));
  const LANDS = {
    one: {name: "One peak", h: x => 6 + 84 * bump(x, 62, 30)},
    three: {name: "Three peaks", h: x => 24 + 24 * bump(x, 14, 9) + 36 * bump(x, 42, 11) + 68 * bump(x, 80, 13)},
    plateau: {name: "A plateau", h: x => (x < 24 ? 8 + 1.5 * x : x <= 52 ? 44 : x <= 74 ? 67 - 23 * Math.cos(((x - 52) / 22) * Math.PI) : 50 + 40 * Math.cos(((x - 74) / 26) * Math.PI))},
    rough: {name: "Rough slope", h: x => 8 + 78 * bump(x, 70, 34) + 6 * Math.sin(x * 0.9)},
  };
  for (const land of Object.values(LANDS)) land.height = Array.from({length: 101}, (_, x) => Math.round(land.h(x) * 10) / 10);
  const W = 960, H = 330, GROUND = 300;
  const px = x => 20 + x * 9.2;
  const py = v => GROUND - v * 2.75;
  const REACH = 8;                  // annealing looks at a random place at most this far away
  const STOP = 0.5;                 // the temperature at which annealing ends

  /* One step of the two algorithms, without any drawing. */
  const A = (Ch2.climbLogic = {LANDS, STOP});
  A.hill = (h, x, sideways) => {
    const near = [x - 1, x + 1].filter(n => n >= 0 && n <= 100);
    const best = near.reduce((a, b) => (h[b] > h[a] ? b : a));
    if (h[best] > h[x]) return {to: best, kind: "up"};
    if (sideways && h[best] === h[x]) return {to: best, kind: "side"};
    return {to: x, kind: "stuck"};
  };
  A.anneal = (h, x, T, random) => {
    let to;
    do to = x + (1 + Math.floor(random() * REACH)) * (random() < 0.5 ? -1 : 1);
    while (to < 0 || to > 100);
    const delta = h[to] - h[x];
    const chance = delta > 0 ? 1 : Math.exp(delta / T);
    return {to, delta, chance, taken: delta > 0 || random() < chance};
  };
  A.runHill = (h, x, sideways = 0) => {
    let way = 1, left = sideways, steps = 0;
    for (;;) {
      let move = A.hill(h, x, false);
      if (move.kind === "stuck" && left > 0) {
        const on = [x + way, x - way].find(n => n >= 0 && n <= 100 && h[n] === h[x]);
        if (on === undefined) return {x, steps};
        move = {to: on};
        left -= 1;
      } else if (move.kind === "stuck") return {x, steps};
      else left = sideways;
      way = Math.sign(move.to - x);
      x = move.to;
      steps += 1;
    }
  };
  A.runAnneal = (h, x, T, cool, random) => {
    let steps = 0;
    for (; T > STOP; T *= cool, steps += 1) {
      const move = A.anneal(h, x, T, random);
      if (move.taken) x = move.to;
    }
    return {x, steps};
  };

  Ch2.climb = function (root) {
    const cfg = U.config(root);
    const algorithms = cfg.algorithms || ["hill", "anneal"];
    const lands = cfg.lands || Object.keys(LANDS);
    const host = document.createElement("div");
    host.innerHTML = `<div data-s="guide"></div>
      <div class="c2-toolbar">
        ${algorithms.length > 1 ? `<span class="c2-seg" role="group" aria-label="Algorithm"><button type="button" data-alg="hill" style="--agent:#2f7fd6" class="s-alg"><b>Hill climbing</b></button><button type="button" data-alg="anneal" style="--agent:#c0412b" class="s-alg"><b>Simulated annealing</b></button></span>` : ""}
        <label class="c2-field c2-inline">Mountains <select data-s="land">${lands.map(l => `<option value="${l}">${LANDS[l].name}</option>`).join("")}</select></label>
        <button type="button" class="button-primary" data-do="run">▶ Run</button><button type="button" data-do="step">One step</button><button type="button" data-do="again">Back to the start</button><button type="button" data-do="many">100 random starts</button>
        <label class="c2-check"><input type="checkbox" data-s="fog" checked> Fog</label>
      </div>
      <div class="cl-world"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="A line of mountains with a climber" data-s="svg"></svg></div>
      <div class="c2-cols cl-cols">
        <section class="c2-panel"><h4>What the climber knows</h4><div class="cl-log" data-s="log" aria-live="polite"></div></section>
        <section class="c2-panel" data-s="hill-panel"><h4>Steps to the side</h4><label class="c2-slider">Allowed in a row<input type="range" min="0" max="40" step="5" value="0" data-s="side"><output data-s="side-out">0</output></label><p class="c2-small">With 0, the climber stops as soon as no neighbour is higher.</p></section>
        <section class="c2-panel" data-s="heat-panel"><h4>Temperature</h4>
          <label class="c2-slider">Start T<input type="range" min="0" max="3" step="1" value="2" data-s="t0"><output data-s="t0-out"></output></label>
          <label class="c2-slider">T × … each step<input type="range" min="0" max="4" step="1" value="2" data-s="cool"><output data-s="cool-out"></output></label>
          <div class="cl-heat"><i data-s="bar"></i></div><p class="c2-small" data-s="heat-text"></p></section>
      </div>
      <div class="c2-panel" data-s="table-panel" hidden><h4>100 random starts: how many end on the highest peak?</h4><div class="c2-table-wrap"><table class="c2-table"><thead><tr><th>Mountains</th><th>Algorithm</th><th>On the highest peak</th><th>Steps of one run, on average</th></tr></thead><tbody data-s="rows"></tbody></table></div></div>`;
    root.appendChild(host);
    const $ = n => U.q(host, `[data-s="${n}"]`);
    const clock = U.ticker();
    const TEMPS = [2, 10, 40, 120];
    const COOLS = [0.7, 0.9, 0.98, 0.995, 0.999];
    let alg = algorithms[0], land = cfg.land || lands[0], start = cfg.start ?? 30, x, T, steps, left, way, over, trail, ends, random, rows = [], ran = new Set();
    const h = () => LANDS[land].height;
    const top = () => Math.max(...h());
    const onTop = at => h()[at] >= top() - 0.5;
    const t0 = () => TEMPS[Number($("t0").value)];
    const cool = () => COOLS[Number($("cool").value)];

    const scenery = () => {
      const line = h().map((v, i) => `${px(i).toFixed(1)} ${py(v).toFixed(1)}`).join("L");
      const snow = h().map((v, i) => [i, v]).filter(([, v]) => v > 62);
      const caps = [];
      snow.forEach(([i, v]) => (caps.length && caps.at(-1).at(-1)[0] === i - 1 ? caps.at(-1).push([i, v]) : caps.push([[i, v]])));
      $("svg").innerHTML = `<defs>
          <linearGradient id="cl-sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9dcf0"/><stop offset="1" stop-color="#f6f1e2"/></linearGradient>
          <linearGradient id="cl-rock" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6c8196"/><stop offset=".55" stop-color="#5f8a63"/><stop offset="1" stop-color="#3f6b4a"/></linearGradient>
          <radialGradient id="cl-hole"><stop offset=".55" stop-color="#000"/><stop offset="1" stop-color="#fff"/></radialGradient>
          <mask id="cl-mask"><rect width="${W}" height="${H}" fill="#fff"/><circle data-hole r="62" fill="url(#cl-hole)"/></mask></defs>
        <rect width="${W}" height="${H}" fill="url(#cl-sky)"/>
        <path d="M0 250L90 150L170 215L300 95L420 205L540 120L690 220L800 130L960 235V330H0Z" fill="#a9c3d3" opacity=".55"/>
        <path d="M${px(0)} ${H}L${line}L${px(100)} ${H}Z" fill="url(#cl-rock)"/>
        ${caps.map(c => `<path d="M${c.map(([i, v]) => `${px(i).toFixed(1)} ${py(v).toFixed(1)}`).join("L")}Z" fill="#fff" opacity=".93"/>`).join("")}
        <path d="M${line}" fill="none" stroke="#2d4a38" stroke-width="3" stroke-linejoin="round"/>
        <rect data-fog width="${W}" height="${H}" fill="#dfe6ec" mask="url(#cl-mask)"/>
        <g data-trail></g><g data-ends></g>
        <g data-climber class="cl-climber"><ellipse cy="1" rx="11" ry="3" fill="#13243a" opacity=".35"/><path d="M-5 0L-2 -11H3L7 0" stroke="#27365a" stroke-width="4" stroke-linecap="round" fill="none"/><rect x="-11" y="-25" width="8" height="14" rx="3" fill="#c98a06"/><path d="M-5 -10V-21Q0 -28 5 -21V-10Z" fill="#c0412b"/><circle cy="-30" r="6" fill="#c98f63"/><path d="M-7 -31Q0 -42 7 -31Z" fill="#27365a"/><path d="M4 -20L13 -15M13 -22V2" stroke="#27365a" stroke-width="2.5" stroke-linecap="round"/></g>
        <rect data-hit width="${W}" height="${H}" fill="transparent" style="cursor:pointer"/>`;
    };
    const draw = message => {
      const svg = $("svg");
      const at = [px(x), py(h()[x])];
      U.q(svg, "[data-climber]").style.transform = `translate(${at[0]}px, ${at[1]}px)`;
      const hole = U.q(svg, "[data-hole]");
      hole.setAttribute("cx", at[0]);
      hole.setAttribute("cy", at[1] - 12);
      U.q(svg, "[data-fog]").style.opacity = $("fog").checked && !ends ? 1 : 0;
      U.q(svg, "[data-trail]").innerHTML = trail.slice(-160).map((t, i, all) => `<circle cx="${px(t)}" cy="${py(h()[t])}" r="4" fill="${alg === "hill" ? "#2f7fd6" : "#c0412b"}" opacity="${(0.15 + 0.6 * (i / all.length)).toFixed(2)}"/>`).join("");
      U.q(svg, "[data-ends]").innerHTML = !ends ? "" : ends.map(e => `<g transform="translate(${px(e.x)} ${py(h()[e.x]) - 48})"><rect x="-27" y="-17" width="54" height="30" rx="15" fill="${onTop(e.x) ? "#11785a" : "#b53a25"}"/><path d="M-6 12L0 21L6 12Z" fill="${onTop(e.x) ? "#11785a" : "#b53a25"}"/><text y="4" text-anchor="middle" font-size="17" font-weight="800" fill="#fff">${e.n}</text></g>`).join("");
      U.q(svg, "[data-climber]").style.opacity = ends ? 0.25 : 1;
      if (message) $("log").innerHTML = message;
      U.qa(host, "[data-alg]").forEach(b => b.classList.toggle("selected", b.dataset.alg === alg));
      U.q(host, '[data-do="run"]').textContent = clock.running ? "❚❚ Pause" : "▶ Run";
      U.q(host, '[data-do="step"]').disabled = over;
      $("hill-panel").hidden = alg !== "hill";
      $("heat-panel").hidden = alg === "hill";
      $("side-out").textContent = $("side").value;
      $("t0-out").textContent = t0();
      $("cool-out").textContent = cool();
      $("bar").style.width = `${U.clamp((Math.log(T / STOP) / Math.log(120 / STOP)) * 100, 0, 100)}%`;
      $("heat-text").innerHTML = `T is now <b>${T > STOP ? U.fmt(T, 1) : "cold"}</b>. A step that goes down by 10 is accepted with a chance of <b>${Math.round(100 * Math.exp(-10 / Math.max(T, 0.01)))}%</b>.`;
      $("table-panel").hidden = !rows.length;
      $("rows").innerHTML = rows.map(r => `<tr><td>${r.land}</td><td>${r.alg}</td><td><b>${r.good}</b> of 100</td><td>${r.steps}</td></tr>`).join("");
    };
    const reset = (message = "") => {
      clock.stop();
      x = start;
      T = t0();
      steps = 0;
      left = Number($("side").value);
      way = 1;
      over = false;
      ends = null;
      trail = [x];
      random = U.rng(cfg.seed || 7);
      draw(message || `The climber stands at place <b>${x}</b>, height <b>${U.fmt(h()[x], 1)}</b>. Click on the mountains to choose another start.`);
    };
    const finish = () => {
      over = true;
      clock.stop();
      ran.add(alg);
      const good = onTop(x);
      draw(`${good ? `<b class="c2-good">The highest peak.</b>` : `<b class="c2-bad">Stuck at height ${U.fmt(h()[x], 1)}.</b>`} ${alg === "hill" ? `No neighbour of place ${x} is higher, so hill climbing stops after ${steps} steps.` : `T is cold after ${steps} steps. The climber stays at place ${x}.`} ${good ? "" : `The highest peak has ${U.fmt(top(), 1)}. The climber can not know that.`}`);
      settle();
    };
    const settle = () => {
      if ((guide.now?.need || []).every(n => ran.has(n))) guide.finish();
    };
    const step = quiet => {
      if (over) return;
      steps += 1;
      if (alg === "hill") {
        let move = A.hill(h(), x, false);
        if (move.kind === "stuck" && left > 0) {
          const on = [x + way, x - way].find(n => n >= 0 && n <= 100 && h()[n] === h()[x]);
          if (on !== undefined) {
            move = {to: on, kind: "side"};
            left -= 1;
          }
        }
        if (move.kind === "stuck") {
          steps -= 1;
          return finish();
        }
        if (move.kind === "up") left = Number($("side").value);
        way = Math.sign(move.to - x);
        const old = x;
        x = move.to;
        trail.push(x);
        return draw(`Left of it: ${old > 0 ? U.fmt(h()[old - 1], 1) : "nothing"}. Right of it: ${old < 100 ? U.fmt(h()[old + 1], 1) : "nothing"}. Here: ${U.fmt(h()[old], 1)}. ${move.kind === "up" ? `The climber goes <b>up</b> to ${U.fmt(h()[x], 1)}.` : `Nothing is higher, so it walks <b>to the side</b>. ${left} side steps are left.`}`);
      }
      const move = A.anneal(h(), x, T, random);
      const text = `A random place at most ${REACH} steps away: ${move.to}, height ${U.fmt(h()[move.to], 1)}, that is <b>${U.signed(move.delta)}</b>. ${move.delta > 0 ? "Better, so the climber always goes." : `Not better. The chance to go anyway is e<sup>${U.fmt(move.delta, 1)} ÷ ${U.fmt(T, 1)}</sup> = <b>${Math.round(move.chance * 100)}%</b>. This time it ${move.taken ? "<b>goes</b>" : "<b>stays</b>"}.`}`;
      if (move.taken) {
        x = move.to;
        trail.push(x);
      }
      T *= cool();
      if (T <= STOP) return finish();
      if (quiet !== true) draw(text);
    };
    const many = () => {
      reset();
      const pick = U.rng(2024);
      const found = {};
      let total = 0, good = 0;
      for (let i = 0; i < 100; i += 1) {
        const from = Math.floor(pick() * 101);
        const r = alg === "hill" ? A.runHill(h(), from, Number($("side").value)) : A.runAnneal(h(), from, t0(), cool(), pick);
        total += r.steps;
        good += onTop(r.x) ? 1 : 0;
        const near = Object.keys(found).map(Number).find(k => Math.abs(k - r.x) <= 4);
        if (near === undefined) found[r.x] = 1;
        else if (h()[r.x] > h()[near]) {
          found[r.x] = found[near] + 1;
          delete found[near];
        } else found[near] += 1;
      }
      ends = Object.entries(found).map(([at, n]) => ({x: Number(at), n}));
      over = true;
      rows = [{land: LANDS[land].name, alg: alg === "hill" ? `Hill climbing${Number($("side").value) ? `, ${$("side").value} side steps` : ""}` : `Annealing, T ${t0()}, × ${cool()}`, good, steps: Math.round(total / 100)}, ...rows].slice(0, 6);
      ran.add("many").add(`many-${alg}`).add(`many-${alg}-${alg === "hill" ? $("side").value : cool()}`);
      draw(`<b>${good} of 100</b> runs end on the highest peak. The numbers on the mountains show where the runs ended.`);
      settle();
    };
    const guide = U.guide($("guide"), {
      experiments: cfg.experiments || [],
      open(e) {
        ran = new Set();
        rows = [];
        if (e) {
          alg = e.alg || alg;
          land = e.land;
          start = e.start ?? start;
          $("side").value = e.side ?? 0;
          $("t0").value = TEMPS.indexOf(e.t0 ?? 40);
          $("cool").value = COOLS.indexOf(e.cool ?? 0.98);
          $("fog").checked = e.fog ?? true;
          $("land").value = land;
        }
        scenery();
        reset();
      },
    });
    host.addEventListener("click", event => {
      const b = event.target.closest("button");
      if (event.target.closest("[data-hit]")) {
        if (guide.now) return;
        const box = $("svg").getBoundingClientRect();
        start = U.clamp(Math.round((((event.clientX - box.left) / box.width) * W - 20) / 9.2), 0, 100);
        return reset();
      }
      if (!b) return;
      if (b.dataset.alg) {
        alg = b.dataset.alg;
        reset();
      } else if (b.dataset.do === "run") {
        if (clock.running) clock.stop();
        else if (guide.allow()) {
          if (over) reset();
          const rounds = alg === "hill" ? 1 : Math.max(1, Math.ceil(Math.log(STOP / t0()) / Math.log(cool()) / 260));       // slow cooling: several steps per picture
          clock.start(() => { for (let i = 0; i < rounds && !over; i += 1) step(i < rounds - 1); }, alg === "hill" ? 110 : 45);
        }
        draw();
      } else if (b.dataset.do === "step") {
        if (!guide.allow()) return;
        clock.stop();
        step();
      } else if (b.dataset.do === "again") reset();
      else if (b.dataset.do === "many" && guide.allow()) many();
    });
    $("land").addEventListener("change", e => {
      land = e.target.value;
      scenery();
      reset();
    });
    $("fog").addEventListener("change", () => draw());
    for (const n of ["side", "t0", "cool"]) $(n).addEventListener("input", () => reset());
    const first = guide.now;
    if (first) {
      alg = first.alg || alg;
      land = first.land;
      start = first.start ?? start;
      $("side").value = first.side ?? 0;
      if (first.t0) $("t0").value = TEMPS.indexOf(first.t0);
      if (first.cool) $("cool").value = COOLS.indexOf(first.cool);
      $("fog").checked = first.fog ?? true;
    }
    $("land").value = land;
    scenery();
    reset();
    return () => clock.stop();
  };
})();
