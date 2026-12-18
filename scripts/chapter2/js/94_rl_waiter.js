/* Reinforcement learning playground: the waiter robot (2.5).
   A robot carries momo from the kitchen to a table and learns only from points. Each floor square stands
   as high as the value the robot gives it, so learning builds a hill and the robot walks uphill.
   The floor plan and the rewards are the ones of the restaurant extension lab (FrozenLake-v1 with this map).
   Also used by the stand-alone page; it needs only Ch2.util. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const MAP = ["SFFFF", "FHFHF", "FFFHF", "HFFFF", "FFHFG"];
  const N = 5;
  const START = 0;
  const GOAL = 24;
  const MOVES = [{dx: -1, dy: 0, name: "left"}, {dx: 0, dy: 1, name: "down"}, {dx: 1, dy: 0, name: "right"}, {dx: 0, dy: -1, name: "up"}];
  const ALPHA = 0.5;
  const GAMMA = 0.9;
  const LIMIT = 100;
  const PRESETS = {
    sensible: {name: "Sensible", goal: 20, puddle: -10, step: -1},
    hurt: {name: "Steps hurt", goal: 20, puddle: -10, step: -6},
    sparse: {name: "Only the table counts", goal: 20, puddle: 0, step: 0},
  };
  const SPEEDS = {slow: {name: "Slow", ms: 430}, fast: {name: "Fast", ms: 45}, turbo: {name: "Very fast", ms: 0}};
  const lerp = (a, b, t) => a + (b - a) * t;
  const mix = (a, b, t) => `rgb(${a.map((v, i) => Math.round(lerp(v, b[i], t))).join(",")})`;
  const num = v => (Math.abs(v) < 0.05 ? "0" : (v < 0 ? "−" : "") + U.fmt(Math.abs(v), Number.isInteger(v) ? 0 : 1));
  const plus = v => (v > 0 ? "+" : "") + num(v);

  Ch2["rl-waiter"] = function (root) {
    const calm = U.reducedMotion();
    root.classList.add("rl");
    root.innerHTML = `
      <div class="rl-main">
        <div class="rl-stage">
          <canvas tabindex="0" role="img" aria-label="Restaurant floor with five by five squares. The height of a square is the value the robot gives it. Use the arrow keys to choose a square and Enter to spill or dry water."></canvas>
          <p class="rl-tip">Click a square to spill or dry water</p>
          <label class="rl-check"><input type="checkbox" data-r="numbers"> Show the values</label>
        </div>
        <div class="rl-side">
          <section>
            <h4>The points it gets</h4>
            <div class="rl-rewards">${[["goal", "Reaching the table"], ["puddle", "Slipping in a puddle"], ["step", "Every other step"]].map(([k, label]) => `
              <div><span>${label}</span><span class="rl-stepper"><button type="button" data-less="${k}" aria-label="Fewer points for ${label.toLowerCase()}">−</button><output data-v="${k}"></output><button type="button" data-more="${k}" aria-label="More points for ${label.toLowerCase()}">+</button></span></div>`).join("")}
            </div>
            <div class="rl-presets" role="group" aria-label="Reward presets">${Object.entries(PRESETS).map(([k, p]) => `<button type="button" data-preset="${k}">${p.name}</button>`).join("")}</div>
          </section>
          <section>
            <h4>The last surprise</h4>
            <svg class="rl-nudge" viewBox="0 0 400 92" role="img" aria-label="Old value, what happened, and the new value"></svg>
            <p class="rl-say" data-r="say"></p>
          </section>
          <section>
            <h4>Its deliveries</h4>
            <svg class="rl-log" viewBox="0 0 400 62" role="img" aria-label="Points of the last sixty tries"></svg>
            <p class="rl-count" data-r="count"></p>
          </section>
        </div>
      </div>
      <div class="rl-bar">
        <button type="button" class="button-primary" data-r="run">Let it learn</button>
        <button type="button" data-r="one">One step</button>
        <span class="rl-seg" role="group" aria-label="Speed">${Object.entries(SPEEDS).map(([k, s]) => `<button type="button" data-speed="${k}">${s.name}</button>`).join("")}</span>
        <button type="button" data-r="show">Show its route</button>
        <button type="button" data-r="forget">Forget everything</button>
        <label class="rl-eps">Curiosity <input type="range" min="0" max="0.6" step="0.05" value="0.2" data-r="eps"><output data-r="epsv"></output></label>
      </div>
      <p class="rl-status" role="status" data-r="status"></p>`;
    const $ = name => root.querySelector(`[data-r="${name}"]`);
    const canvas = root.querySelector(".rl-stage canvas");
    const g = canvas.getContext("2d");

    /* ---------- the world and the learner ---------- */
    let worldVersion = 0, changedAt = 0;
    let map, Q, tried, rewards, best, known, episodes, deliveries, state, steps, total, last, mode, speed, rand, learned, told;
    const isPuddle = s => map[s] === "H";
    const value = s => (s === GOAL ? (known ? rewards.goal : 0) : isPuddle(s) ? 0 : Math.max(Q[s * 4], Q[s * 4 + 1], Q[s * 4 + 2], Q[s * 4 + 3]));
    const maxQ = s => (s === GOAL || isPuddle(s) ? 0 : value(s));
    const move = (s, a) => {
      const x = U.clamp((s % N) + MOVES[a].dx, 0, N - 1);
      const y = U.clamp(Math.floor(s / N) + MOVES[a].dy, 0, N - 1);
      return y * N + x;
    };
    const bestMove = s => {
      const top = maxQ(s);
      const equal = [0, 1, 2, 3].filter(a => Math.abs(Q[s * 4 + a] - top) < 1e-9);
      return equal[Math.floor(rand() * equal.length)];
    };
    const clearMind = () => {
      Q = new Float64Array(N * N * 4);
      tried = new Uint8Array(N * N);
      episodes = [];
      deliveries = 0;
      known = false;
      learned = false;
      last = null;
      told = {};
      worldVersion = 0;
      changedAt = 0;
      rand = U.rng(11);
      begin();
    };
    const begin = () => {
      state = START;
      steps = 0;
      total = 0;
    };
    /* One turn of the loop: sense, decide, act, learn. */
    const turn = (learning = true) => {
      const from = state;
      const curious = learning && rand() < Number($("eps").value);
      const a = curious ? Math.floor(rand() * 4) : bestMove(from);
      const to = move(from, a);
      const end = to === GOAL || isPuddle(to);
      const r = to === GOAL ? rewards.goal : isPuddle(to) ? rewards.puddle : rewards.step;
      steps += 1;
      total += r;
      if (learning) {
        const old = Q[from * 4 + a];
        const target = r + GAMMA * maxQ(to);
        Q[from * 4 + a] = old + ALPHA * (target - old);
        tried[from] = 1;
        last = {from, to, a, r, old, target, fresh: Q[from * 4 + a], curious, next: maxQ(to), end};
      }
      state = to;
      const gaveUp = !end && steps >= LIMIT;
      return {from, to, a, r, end, gaveUp, curious};
    };
    const finish = result => {
      episodes.push({total, ok: result.to === GOAL, gaveUp: result.gaveUp, steps});
      if (result.to === GOAL) {
        deliveries += 1;
        known = true;
      }
    };
    /* Where would it go without curiosity? */
    const route = () => {
      const path = [START];
      let s = START;
      while (path.length < 30) {
        const top = maxQ(s);
        if (!tried[s]) return {path, end: "unknown"};
        const a = [0, 1, 2, 3].find(i => Math.abs(Q[s * 4 + i] - top) < 1e-9);
        s = move(s, a);
        path.push(s);
        if (s === GOAL) return {path, end: "table"};
        if (isPuddle(s)) return {path, end: "puddle"};
      }
      return {path, end: "lost"};
    };

    /* Moves on the shortest dry way; 0 when water blocks every way. */
    const shortest = () => {
      const far = {[START]: 0};
      const queue = [START];
      while (queue.length) {
        const s = queue.shift();
        if (s === GOAL) return far[s];
        for (let a = 0; a < 4; a += 1) {
          const to = move(s, a);
          if (!isPuddle(to) && far[to] === undefined) { far[to] = far[s] + 1; queue.push(to); }
        }
      }
      return 0;
    };

    /* ---------- what the robot's teacher says ---------- */
    const say = text => ($("status").innerHTML = text);
    const tell = (key, text) => {
      if (told[key]) return;
      told[key] = true;
      say(text);
    };
    const comment = result => {
      const way = route();
      const tries = episodes.length;
      if (result.to === GOAL && deliveries === 1) {
        tell("first", `<b>First delivery, on try ${tries}.</b> ${rewards.step <= -4
          ? "That was luck. The long walk cost more points than a slip, so the robot does not repeat it."
          : rewards.step === 0 && rewards.puddle === 0
            ? "Only now does one square have a value. The robot must find that square again, by luck, before the next one can learn."
            : "Now one square next to the table has a value. The next tries carry it back towards the kitchen, one square at a time."}`);
      } else if (isPuddle(result.to) && !known) {
        tell("splash", "<b>Splash.</b> The move into the water gets a lower value. Nobody told the robot what a puddle is.");
      }
      if (way.end === "table" && way.path.length - 1 === shortest() && !learned) {
        learned = true;
        tell("route" + worldVersion, worldVersion
          ? `<b>${tries - changedAt === 1 ? "One try" : `${tries - changedAt} tries`} later it has a shortest route again:</b> ${way.path.length - 1} moves. The hill has moved.`
          : `<b>After ${tries} tries it knows a shortest route:</b> ${way.path.length - 1} moves from the kitchen to the table. At every square it only has to look for the highest neighbour.`);
      } else if (way.end === "puddle" && tries >= 40) {
        tell("dive", rewards.step <= -4
          ? "<b>It runs into the nearest puddle, and it does so on purpose.</b> Many expensive steps cost more than one slip. The robot is right. The rewards are wrong."
          : "<b>It ends its shift in a puddle.</b> With these points, that is the best plan it has found so far.");
      } else if (rewards.puddle === 0 && rewards.step === 0 && !known && tries >= 60) {
        tell("sparse", "<b>Still no value anywhere.</b> Only the table gives points, and the robot has never reached it. It has nothing to learn from.");
      }
    };

    /* ---------- panel on the right ---------- */
    const nudge = root.querySelector(".rl-nudge");
    const log = root.querySelector(".rl-log");
    const drawPanel = () => {
      for (const k of ["goal", "puddle", "step"]) root.querySelector(`[data-v="${k}"]`).textContent = plus(rewards[k]);
      U.qa(root, "[data-preset]").forEach(b => {
        const p = PRESETS[b.dataset.preset];
        b.classList.toggle("selected", ["goal", "puddle", "step"].every(k => p[k] === rewards[k]));
      });
      const low = Math.min(-12, rewards.puddle - 2, rewards.step * 5);
      const high = Math.max(12, rewards.goal + 2);
      const X = v => 14 + ((U.clamp(v, low, high) - low) / (high - low)) * 372;
      const zero = `<line x1="${X(0)}" x2="${X(0)}" y1="36" y2="60" class="rl-zero"/><text x="${X(0)}" y="76" class="rl-tick" text-anchor="middle">0</text>`;
      let marks = "";
      if (last) {
        const [a, b, c] = [X(last.old), X(last.target), X(last.fresh)];
        const near = Math.abs(a - b) < 92;
        const side = b >= a ? 1 : -1;
        const place = x => U.clamp(x, 46, 354);
        const middle = U.clamp((a + b) / 2, 92, 308);
        marks = `
          <line x1="${a}" x2="${b}" y1="48" y2="48" class="rl-gap"/>
          <line x1="${a}" x2="${c}" y1="48" y2="48" class="rl-done"/>
          <circle cx="${a}" cy="48" r="7" class="rl-old"/><path d="M${b} 37 l9 11 l-9 11 l-9 -11 z" class="rl-got"/><circle cx="${c}" cy="48" r="6" class="rl-new"/>
          <text x="${near ? middle - side * 46 : place(a)}" y="24" text-anchor="middle">old ${num(last.old)}</text>
          <text x="${near ? middle + side * 46 : place(b)}" y="24" text-anchor="middle" class="rl-got-text">it got ${num(last.target)}</text>
          <text x="${place(c)}" y="88" text-anchor="middle" class="rl-new-text">new ${num(last.fresh)}</text>`;
        if (Math.abs(X(0) - place(c)) < 46) marks += `<rect x="${X(0) - 8}" y="62" width="16" height="16" class="rl-mask"/>`;
        const surprise = last.target - last.old;
        const what = last.to === GOAL ? "It reaches the table" : isPuddle(last.to) ? "It slips" : last.from === last.to ? "It bumps into the wall" : `It goes ${MOVES[last.a].name}`;
        $("say").innerHTML = `${what}${last.curious ? " out of curiosity" : ""}: ${plus(last.r)}${last.end ? "" : `, and the next square is worth ${num(last.next)}`}. <b>${Math.abs(surprise) < 0.05 ? "No surprise" : `Surprise ${plus(Math.round(surprise * 10) / 10)}`}.</b> ${Math.abs(surprise) < 0.05 ? "Nothing changes." : "It believes half of it."}`;
      } else $("say").textContent = "Before every move it makes a guess. After the move it corrects the guess.";
      nudge.innerHTML = `<line x1="14" x2="386" y1="48" y2="48" class="rl-axis"/>${zero}${marks}`;
      const shown = episodes.slice(-60);
      const top = Math.max(1, rewards.goal);
      const floor = Math.max(20, ...shown.map(e => -e.total));
      log.innerHTML = `<line x1="2" x2="398" y1="31" y2="31" class="rl-axis"/>` + shown.map((e, i) => {
        const h = e.total >= 0 ? Math.max(3, (e.total / top) * 27) : Math.max(3, (-e.total / floor) * 27);
        return `<rect x="${3 + i * 6.6}" width="4.8" y="${e.total >= 0 ? 31 - h : 31}" height="${h}" rx="1.4" class="${e.ok ? "rl-ok" : "rl-bad"}"/>`;
      }).join("");
      const recent = episodes.slice(-20);
      $("count").innerHTML = episodes.length
        ? `Try ${episodes.length}. Delivered <b>${recent.filter(e => e.ok).length} of the last ${recent.length}</b>.`
        : "No tries yet. Up means delivered with points, down means points lost.";
      $("epsv").textContent = `${Math.round(Number($("eps").value) * 100)}%`;
    };

    /* ---------- the picture ---------- */
    const height = new Float32Array(N * N).fill(0.28);
    let width = 0, tall = 0, dpr = 1, tw = 100, ox = 0, oy = 0, rise = 100;
    let hover = -1, focus = -1;
    let hop = null; // {from, to, t0, ms, curious}
    const pops = [];
    let showing = null; // the learned route, walked without learning
    const css = name => getComputedStyle(root).getPropertyValue(name).trim();
    let C = {};
    const readColours = () => {
      C = {ink: css("--rl-ink"), soft: css("--rl-soft"), ground: css("--rl-ground"), got: css("--rl-got"), bad: css("--rl-bad")};
    };
    const targetHeight = s => {
      if (isPuddle(s)) return 0.2;
      return U.clamp(0.28 + (value(s) / Math.max(1, rewards.goal)) * 0.72, 0.05, 1.04);
    };
    const iso = (x, y, z) => [ox + (x - y) * tw * 0.5, oy + (x + y) * tw * 0.29 - z * rise];
    const cell = s => [s % N, Math.floor(s / N)];
    const poly = (points, fill, stroke, line = 1) => {
      g.beginPath();
      points.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
      g.closePath();
      if (fill) { g.fillStyle = fill; g.fill(); }
      if (stroke) { g.strokeStyle = stroke; g.lineWidth = line; g.stroke(); }
    };
    const WOOD = [240, 224, 198], WOOD2 = [232, 212, 181], DEEP = [84, 68, 190], PALE = [190, 180, 240];
    const topColour = (s, h) => {
      const [x, y] = cell(s);
      const base = (x + y) % 2 ? WOOD2 : WOOD;
      const t = (h - 0.28) / 0.72;
      if (t <= 0.01) return t < -0.02 ? base.map(v => v * (1 + t * 0.6)) : base;
      return t < 0.25 ? base.map((v, i) => lerp(v, PALE[i], t * 4)) : PALE.map((v, i) => lerp(v, DEEP[i], (t - 0.25) / 0.75));
    };
    const rgb = (c, k = 1) => `rgb(${c.map(v => Math.round(U.clamp(v * k, 0, 255))).join(",")})`;

    const drawTile = (s, now) => {
      const [x, y] = cell(s);
      const h = height[s];
      const gap = 0.035;
      const a = iso(x + gap, y + gap, h), b = iso(x + 1 - gap, y + gap, h), c = iso(x + 1 - gap, y + 1 - gap, h), d = iso(x + gap, y + 1 - gap, h);
      const drop = p => [p[0], p[1] + h * rise + tw * 0.07];
      const water = isPuddle(s);
      const colour = water ? [214, 198, 170] : topColour(s, h);
      poly([d, c, drop(c), drop(d)], rgb(colour, 0.74));
      poly([c, b, drop(b), drop(c)], rgb(colour, 0.6));
      poly([a, b, c, d], rgb(colour), rgb(colour, 1.1), 1);
      const [mx, my] = iso(x + 0.5, y + 0.5, h);
      if (water) {
        const wob = calm ? 0 : Math.sin(now / 700 + s) * 0.012;
        const blob = (k, fill) => {
          g.beginPath();
          for (let i = 0; i <= 40; i += 1) {
            const t = (i / 40) * Math.PI * 2;
            const r = (0.36 + 0.05 * Math.sin(t * 3 + s) + wob * Math.sin(t * 5)) * k;
            const p = iso(x + 0.5 + r * Math.cos(t), y + 0.5 + r * Math.sin(t), h);
            i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]);
          }
          g.fillStyle = fill;
          g.fill();
        };
        blob(1.12, "rgba(38,92,150,.28)");
        blob(1, "#5fb0e6");
        blob(0.66, "#86c8f1");
        g.beginPath();
        g.ellipse(mx - tw * 0.07, my - tw * 0.04, tw * 0.07, tw * 0.022, -0.35, 0, 7);
        g.fillStyle = "rgba(255,255,255,.85)";
        g.fill();
      } else if (s !== GOAL && tried[s]) {
        const best = maxQ(s);
        const list = [0, 1, 2, 3].filter(i => Math.abs(Q[s * 4 + i] - best) < 1e-9);
        const known = list.length === 1;
        if ($("numbers").checked) {
          g.save();
          g.font = `700 ${Math.round(tw * 0.19)}px ${css("--rl-font")}`;
          g.textAlign = "center";
          g.fillStyle = h > 0.6 ? "#fff" : "#1c2b4b";
          g.fillText(num(best), mx, my + tw * 0.07);
          g.restore();
        } else if (known) {
          const m = MOVES[list[0]];
          const P = (u, v) => iso(x + 0.5 + m.dx * u - m.dy * v, y + 0.5 + m.dy * u + m.dx * v, h);
          poly([P(-0.24, -0.055), P(0.03, -0.055), P(0.03, -0.16), P(0.27, 0), P(0.03, 0.16), P(0.03, 0.055), P(-0.24, 0.055)], h > 0.5 ? "#ffffff" : "rgba(60,48,150,.82)");
        }
      }
      if (s === hover || s === focus) poly([a, b, c, d], "rgba(255,255,255,.22)", C.ink, 2);
      if (showing && showing.path.includes(s) && !water && s !== GOAL) poly([a, b, c, d], null, C.got, 3);
    };
    const label = (text, x, y, align = "center") => {
      g.font = `700 ${Math.max(12, Math.round(tw * 0.155))}px ${css("--rl-font")}`;
      g.textAlign = align;
      g.lineJoin = "round";
      g.strokeStyle = C.ground;
      g.lineWidth = 5;
      g.strokeText(text, x, y);
      g.fillStyle = C.ink;
      g.fillText(text, x, y);
    };
    const bowl = (x, y, k, now, steam = true) => {
      g.save();
      g.translate(x, y);
      g.scale(k, k);
      if (steam && !calm) {
        g.strokeStyle = "rgba(120,130,150,.5)";
        g.lineWidth = 2;
        for (const i of [-1, 0, 1]) {
          const t = now / 520 + i;
          g.beginPath();
          g.moveTo(i * 7, -15);
          g.quadraticCurveTo(i * 7 + Math.sin(t) * 5, -23, i * 7 + Math.cos(t) * 3, -32);
          g.stroke();
        }
      }
      for (const [mx, my] of [[-9, -9], [9, -9], [0, -13]]) {
        g.beginPath();
        g.ellipse(mx, my, 8.5, 6.5, 0, 0, 7);
        g.fillStyle = "#fdf3df";
        g.fill();
        g.strokeStyle = "#d9c094";
        g.lineWidth = 1.3;
        g.beginPath();
        g.moveTo(mx - 4, my - 3);
        g.quadraticCurveTo(mx, my - 7, mx + 4, my - 3);
        g.moveTo(mx, my - 6);
        g.lineTo(mx, my - 1);
        g.stroke();
      }
      g.beginPath();
      g.moveTo(-20, -7);
      g.bezierCurveTo(-18, 9, 18, 9, 20, -7);
      g.closePath();
      g.fillStyle = "#c93a2b";
      g.fill();
      g.beginPath();
      g.moveTo(-17, -2);
      g.bezierCurveTo(-8, 4, 8, 4, 17, -2);
      g.strokeStyle = "#f6c9a8";
      g.lineWidth = 2;
      g.stroke();
      g.restore();
    };
    const drawTable = now => {
      const h = height[GOAL];
      const [x, y] = iso(4.5, 4.5, h);
      const k = tw / 100;
      g.save();
      g.translate(x, y);
      g.scale(k, k);
      /* guest */
      g.fillStyle = "rgba(28,43,75,.18)";
      g.beginPath(); g.ellipse(2, 8, 38, 17, 0, 0, 7); g.fill();
      g.fillStyle = "#2f7f86";
      g.beginPath(); g.moveTo(-15, -22); g.bezierCurveTo(-15, -46, 15, -46, 15, -22); g.lineTo(15, -8); g.lineTo(-15, -8); g.closePath(); g.fill();
      g.fillStyle = "#d9a077"; g.beginPath(); g.arc(0, -52, 11.5, 0, 7); g.fill();
      g.fillStyle = "#2a1d18"; g.beginPath(); g.arc(0, -55, 12, Math.PI * 1.02, Math.PI * 1.98); g.quadraticCurveTo(6, -54, -11.5, -55); g.fill();
      g.fillStyle = "#2a1d18"; g.beginPath(); g.arc(-4, -50, 1.5, 0, 7); g.arc(4, -50, 1.5, 0, 7); g.fill();
      g.strokeStyle = "#2a1d18"; g.lineWidth = 1.5; g.beginPath();
      if (known) g.arc(0, -48, 4.6, 0.25, Math.PI - 0.25); else { g.moveTo(-3, -44.5); g.lineTo(3, -44.5); }
      g.stroke();
      /* table */
      g.fillStyle = "#6b4a33"; g.fillRect(-4, -14, 8, 20);
      g.beginPath(); g.ellipse(0, 6, 15, 6, 0, 0, 7); g.fill();
      g.fillStyle = "#d8d2c7"; g.beginPath(); g.ellipse(0, -13, 33, 15, 0, 0, 7); g.fill();
      g.fillStyle = "#ffffff"; g.beginPath(); g.ellipse(0, -17, 33, 15, 0, 0, 7); g.fill();
      g.strokeStyle = "#c93a2b"; g.lineWidth = 2; g.beginPath(); g.ellipse(0, -17, 28, 12, 0, 0, 7); g.stroke();
      g.restore();
      if (served > 0) bowl(x, y - 17 * k, k * 0.62, now);
      label("Table", x, y + tw * 0.42);
    };
    const drawKitchen = () => {
      const [x, y] = iso(0, 0, height[START]);
      const k = tw / 100;
      g.save();
      g.translate(x, y + 4 * k);
      g.scale(k, k);
      g.fillStyle = "#35486f"; g.beginPath(); g.roundRect(-40, -66, 80, 68, [12, 12, 2, 2]); g.fill();
      g.fillStyle = "#fff3cf"; g.beginPath(); g.roundRect(-30, -55, 60, 46, 6); g.fill();
      g.fillStyle = "#e9b23c"; g.beginPath(); g.arc(0, -32, 15, Math.PI, 0); g.fill();
      g.fillStyle = "#fff"; g.beginPath(); g.arc(-8, -42, 7, 0, 7); g.arc(8, -42, 7, 0, 7); g.arc(0, -46, 8, 0, 7); g.fill(); g.fillRect(-11, -42, 22, 9);
      g.fillStyle = "#8d6a4f"; g.fillRect(-36, -12, 72, 8);
      g.restore();
      label("Kitchen", x, y - tw * 0.72);
    };
    let served = 0, tip = 0, face = 1;
    const drawRobot = now => {
      let x, y, z, lift = 0;
      const [sx, sy] = cell(state);
      if (hop) {
        const t = U.clamp((now - hop.t0) / hop.ms, 0, 1);
        const e = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
        const [ax, ay] = cell(hop.from);
        const [bx, by] = cell(hop.to);
        const bump = hop.from === hop.to;
        const push = bump ? Math.sin(t * Math.PI) * 0.16 : 0;
        x = bump ? ax + MOVES[hop.a].dx * push : lerp(ax, bx, e);
        y = bump ? ay + MOVES[hop.a].dy * push : lerp(ay, by, e);
        z = lerp(height[hop.from], height[hop.to], e);
        lift = bump ? 0 : Math.sin(t * Math.PI) * 0.2;
        if (t >= 1) hop = null;
      } else [x, y, z] = [sx, sy, height[state]];
      const [px, py] = iso(x + 0.5, y + 0.5, z);
      const k = (tw / 100) * 0.98;
      const atTable = state === GOAL && !hop;
      const wet = isPuddle(state) && !hop;
      g.save();
      g.translate(px + (atTable ? -tw * 0.27 : 0), py + (atTable ? tw * 0.13 : 0));
      g.fillStyle = "rgba(28,30,60,.26)";
      g.beginPath(); g.ellipse(0, 3 * k, 23 * k * (1 - lift), 10 * k * (1 - lift), 0, 0, 7); g.fill();
      g.translate(0, -lift * rise);
      tip = lerp(tip, wet ? 1 : 0, calm ? 1 : 0.22);
      g.rotate(tip * 0.5);
      g.scale(k, k);
      g.fillStyle = "#27365a"; g.beginPath(); g.ellipse(0, 0, 19, 8.5, 0, 0, 7); g.fill();
      const body = g.createLinearGradient(-20, 0, 22, 0);
      body.addColorStop(0, "#ffffff"); body.addColorStop(0.55, "#eef2f8"); body.addColorStop(1, "#b9c6d8");
      g.fillStyle = body;
      g.beginPath(); g.moveTo(-18, -3); g.bezierCurveTo(-23, -34, -19, -52, 0, -52); g.bezierCurveTo(19, -52, 23, -34, 18, -3); g.bezierCurveTo(10, 4, -10, 4, -18, -3); g.fill();
      g.strokeStyle = "#8b9bb4"; g.lineWidth = 1.2; g.stroke();
      g.fillStyle = "#131c30"; g.beginPath(); g.roundRect(-14.5, -45, 29, 19, 8); g.fill();
      const look = hop ? MOVES[hop.a].dx - MOVES[hop.a].dy : 0;
      face = lerp(face, look * 3, 0.2);
      g.fillStyle = wet ? "#ff9aa6" : "#58d5c9";
      if (wet) { g.fillRect(-9, -37, 6, 2.4); g.fillRect(3, -37, 6, 2.4); }
      else { g.beginPath(); g.roundRect(-9 + face, -41, 5.5, 9, 2.6); g.roundRect(3.5 + face, -41, 5.5, 9, 2.6); g.fill(); }
      g.fillStyle = "#c93a2b"; g.beginPath(); g.moveTo(0, -21); g.lineTo(-8, -25); g.lineTo(-8, -17); g.closePath(); g.moveTo(0, -21); g.lineTo(8, -25); g.lineTo(8, -17); g.closePath(); g.fill();
      if (!atTable) {
        g.strokeStyle = "#8b9bb4"; g.lineWidth = 4; g.lineCap = "round";
        g.beginPath(); g.moveTo(18, -27); g.quadraticCurveTo(30, -34, 25, -58); g.stroke();
        g.fillStyle = "#7f8fa8"; g.beginPath(); g.ellipse(14, -59, 26, 7.5, 0, 0, 7); g.fill();
        g.fillStyle = "#dfe6f0"; g.beginPath(); g.ellipse(14, -61, 26, 7.5, 0, 0, 7); g.fill();
        g.restore();
        if (!wet) bowl(px + 14 * k, py - lift * rise - 63 * k, k * 0.78, now);
      } else g.restore();
      if (wet) {
        g.save(); g.translate(px + tw * 0.34, py + tw * 0.05); g.rotate(1.9); bowl(0, 0, k * 0.7, now, false); g.restore();
      }
    };
    const pop = (s, text, colour) => {
      pops.push({s, text, colour, t0: performance.now()});
      if (pops.length > 6) pops.shift();
    };
    const drawPops = now => {
      for (let i = pops.length - 1; i >= 0; i -= 1) {
        const p = pops[i];
        const t = (now - p.t0) / 1100;
        if (t >= 1) { pops.splice(i, 1); continue; }
        const [cx, cy] = cell(p.s);
        const [x, y] = iso(cx + 0.5, cy + 0.5, height[p.s]);
        g.globalAlpha = t > 0.65 ? (1 - t) / 0.35 : 1;
        g.font = `800 ${Math.round(tw * (Math.abs(p.size || 0) + 0.24))}px ${css("--rl-font")}`;
        g.textAlign = "center";
        g.lineJoin = "round";
        g.strokeStyle = "#fff"; g.lineWidth = 6; g.strokeText(p.text, x - tw * 0.3, y - tw * 0.62 - t * tw * 0.4);
        g.fillStyle = p.colour; g.fillText(p.text, x - tw * 0.3, y - tw * 0.62 - t * tw * 0.4);
        g.globalAlpha = 1;
      }
    };
    const order = Array.from({length: N * N}, (_, s) => s).sort((a, b) => (a % N) + Math.floor(a / N) - (b % N) - Math.floor(b / N));
    const paint = now => {
      let moving = false;
      for (let s = 0; s < N * N; s += 1) {
        const want = targetHeight(s);
        if (Math.abs(want - height[s]) > 0.002) { height[s] = calm ? want : lerp(height[s], want, 0.16); moving = true; } else height[s] = want;
      }
      g.setTransform(dpr, 0, 0, dpr, 0, 0);
      g.clearRect(0, 0, width, tall);
      drawKitchen();
      const at = hop ? (hop.from % N) + Math.floor(hop.from / N) > (hop.to % N) + Math.floor(hop.to / N) ? hop.from : hop.to : state;
      const depth = (at % N) + Math.floor(at / N);
      let robot = false;
      for (const s of order) {
        const d = (s % N) + Math.floor(s / N);
        if (!robot && d > depth) { drawRobot(now); robot = true; }
        drawTile(s, now);
        if (s === GOAL) drawTable(now);
      }
      if (!robot) drawRobot(now);
      drawPops(now);
      return moving || hop || pops.length;
    };

    /* ---------- time ---------- */
    let frame = 0, next = 0, waiting = 0, panelAt = 0;
    const play = (learning, now) => {
      const animated = speed === "slow" && !calm;
      const result = turn(learning);
      if (animated) hop = {from: result.from, to: result.to, a: result.a, t0: now, ms: 300};
      const done = result.end || result.gaveUp;
      if (speed !== "turbo") {
        if (result.to === GOAL) pop(GOAL, plus(result.r), C.got);
        else if (isPuddle(result.to)) pop(result.to, plus(result.r), C.bad);
        else if (animated) pop(result.to, plus(result.r), C.soft);
      }
      if (done) {
        if (learning) { finish(result); comment(result); }
        served = result.to === GOAL ? 1 : 0;
      }
      return done;
    };
    const loop = now => {
      frame = 0;
      if (mode && now >= next) {
        if (waiting) {
          waiting = 0;
          served = 0;
          if (showing && mode === "show") { stop(); begin(); showing = null; }
          else begin();
          next = now + (speed === "slow" ? 220 : 0);
        } else if (mode === "learn" && speed === "turbo") {
          for (let i = 0; i < 2; i += 1) {
            let guard = 0;
            while (!play(true, now) && guard < 200) guard += 1;
            begin();
          }
          next = now + 30;
        } else {
          const done = play(mode === "learn", now);
          const slow = speed === "slow" || mode === "show";
          if (done) waiting = 1;
          else if (mode === "show" && steps >= 30) waiting = 1;
          next = now + (done ? (slow ? 1100 : 160) : mode === "show" ? 430 : SPEEDS[speed].ms);
        }
        if (now - panelAt > 90 || speed === "slow") { drawPanel(); panelAt = now; }
      }
      const busy = paint(now);
      if (mode || busy || !calm) ask();
    };
    const ask = () => { if (!frame && alive) frame = requestAnimationFrame(loop); };
    let alive = true;
    const stop = () => {
      mode = null;
      $("run").textContent = "Let it learn";
      drawPanel();
    };
    const start = kind => {
      if (kind === "learn") showing = null;
      if (waiting || state === GOAL || isPuddle(state)) { waiting = 0; served = 0; begin(); }
      mode = kind;
      next = 0;
      $("run").textContent = kind === "learn" ? "Pause" : "Let it learn";
      ask();
    };
    const setSpeed = k => {
      speed = k;
      U.qa(root, "[data-speed]").forEach(b => b.classList.toggle("selected", b.dataset.speed === k));
    };
    const newRewards = text => {
      clearMind();
      showing = null;
      served = 0;
      drawPanel();
      say(text);
      ask();
    };

    /* ---------- controls ---------- */
    $("run").addEventListener("click", () => (mode === "learn" ? stop() : start("learn")));
    $("one").addEventListener("click", () => {
      stop();
      showing = null;
      if (state === GOAL || isPuddle(state) || waiting) { waiting = 0; served = 0; begin(); }
      const keep = speed;
      speed = "slow";
      play(true, performance.now());
      speed = keep;
      drawPanel();
      ask();
    });
    $("show").addEventListener("click", () => {
      const way = route();
      begin();
      waiting = 0;
      served = 0;
      showing = way;
      if (way.end === "unknown") { showing = null; say("<b>It has no route yet.</b> Let it learn first."); ask(); return; }
      say(way.end === "table" ? `<b>No curiosity now, only the best known move:</b> ${way.path.length - 1} moves to the table.`
        : way.end === "puddle" ? `<b>No curiosity now, only the best known move:</b> ${way.path.length - 1} moves, straight into a puddle. Compare the points of both plans.`
          : "<b>Without curiosity it walks in circles.</b> It has not learned enough yet.");
      setSpeed("slow");
      start("show");
    });
    $("forget").addEventListener("click", () => { stop(); newRewards("The robot knows nothing again. Every square has the value 0."); });
    $("eps").addEventListener("input", drawPanel);
    $("numbers").addEventListener("change", ask);
    root.querySelector(".rl-rewards").addEventListener("click", event => {
      const b = event.target.closest("button");
      if (!b) return;
      const k = b.dataset.less || b.dataset.more;
      const by = (b.dataset.more ? 1 : -1) * (k === "step" ? 1 : 5);
      const limits = {goal: [5, 50], puddle: [-50, 0], step: [-10, 0]}[k];
      rewards[k] = U.clamp(rewards[k] + by, ...limits);
      newRewards("New points, new job: the robot starts again from zero. What will it learn this time?");
    });
    U.qa(root, "[data-preset]").forEach(b => b.addEventListener("click", () => {
      const {goal, puddle, step} = PRESETS[b.dataset.preset];
      rewards = {goal, puddle, step};
      newRewards({
        sensible: "The table gives points, water costs points, and every step costs a little. The robot starts again from zero.",
        hurt: "<b>Now every step costs 6.</b> Predict first: what will the robot do? Then let it learn.",
        sparse: "<b>Now only the table gives points.</b> Predict first: will it learn faster or slower? Then let it learn.",
      }[b.dataset.preset]);
    }));
    U.qa(root, "[data-speed]").forEach(b => b.addEventListener("click", () => { setSpeed(b.dataset.speed); next = 0; }));
    const toggleWater = s => {
      if (s === START || s === GOAL || s < 0) { if (s >= 0) say("The kitchen and the table stay where they are. Choose another square."); return; }
      const wasRoute = route();
      map[s] = isPuddle(s) ? "F" : "H";
      for (let a = 0; a < 4; a += 1) Q[s * 4 + a] = 0;
      tried[s] = 0;
      if (state === s) begin();
      const hit = wasRoute.end === "table" && wasRoute.path.includes(s);
      if (hit || !isPuddle(s)) learned = false;
      worldVersion += 1;
      changedAt = episodes.length;
      told.dive = false;
      showing = null;
      say(!shortest() ? "<b>Now water blocks every way to the table.</b> Dry a square, or the robot can never deliver." : isPuddle(s)
        ? hit ? "<b>Water on its route.</b> The robot does not know it yet. Let it learn and watch the hill move." : "New water on the floor. The robot finds out only when it steps in."
        : "The square is dry again. It finds out only if it is curious enough to try it.");
      drawPanel();
      ask();
    };
    const find = event => {
      const box = canvas.getBoundingClientRect();
      const px = event.clientX - box.left;
      const py = event.clientY - box.top;
      for (const s of order.slice().reverse()) {
        const [x, y] = cell(s);
        const [cx, cy] = iso(x + 0.5, y + 0.5, height[s]);
        if (Math.abs(px - cx) / (tw * 0.5) + Math.abs(py - cy) / (tw * 0.29) <= 1) return s;
      }
      return -1;
    };
    canvas.addEventListener("pointermove", e => { const s = find(e); if (s !== hover) { hover = s; canvas.style.cursor = s > 0 && s !== GOAL ? "pointer" : "default"; ask(); } });
    canvas.addEventListener("pointerleave", () => { hover = -1; ask(); });
    canvas.addEventListener("click", e => toggleWater(find(e)));
    canvas.addEventListener("keydown", e => {
      const a = {ArrowLeft: 0, ArrowDown: 1, ArrowRight: 2, ArrowUp: 3}[e.key];
      if (a !== undefined) focus = move(focus < 0 ? START : focus, a);
      else if ((e.key === "Enter" || e.key === " ") && focus >= 0) toggleWater(focus);
      else return;
      e.preventDefault();
      e.stopPropagation();
      ask();
    });
    canvas.addEventListener("blur", () => { focus = -1; ask(); });

    /* ---------- size ---------- */
    const fit = () => {
      const box = canvas.parentElement.getBoundingClientRect();
      if (!box.width) return;
      width = box.width;
      tall = box.height;
      dpr = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(tall * dpr);
      tw = Math.min(width / 5.35, tall / 4.62);
      rise = tw * 1.05;
      ox = width / 2;
      oy = (tall - N * tw * 0.58) / 2 + rise * 0.52;
      readColours();
      ask();
    };
    const watcher = new ResizeObserver(fit);
    watcher.observe(canvas.parentElement);

    map = MAP.join("").split("");
    const first = PRESETS.sensible;
    rewards = {goal: first.goal, puddle: first.puddle, step: first.step};
    setSpeed("slow");
    clearMind();
    drawPanel();
    say("The robot knows nothing: every square has the value 0. It must carry the momo to the table, and the only teacher is the points.");
    fit();
    if (root.dataset.autoplay !== undefined && !calm) { setSpeed("fast"); start("learn"); }
    const theme = new MutationObserver(() => { readColours(); ask(); });
    theme.observe(document.documentElement, {attributes: true, attributeFilter: ["data-theme"]});
    const night = window.matchMedia("(prefers-color-scheme: dark)");
    const recolour = () => { readColours(); ask(); };
    night.addEventListener("change", recolour);
    /* For tests and for the stand-alone page. */
    root.rl = {toggle: toggleWater, train: n => { for (let i = 0; i < n; i += 1) { begin(); let r; do r = turn(true); while (!r.end && !r.gaveUp); finish(r); comment(r); } begin(); drawPanel(); ask(); return episodes.length; }, route, values: () => Array.from({length: 25}, (_, s) => value(s)), episodes: () => episodes};
    return () => {
      alive = false;
      if (frame) cancelAnimationFrame(frame);
      watcher.disconnect();
      theme.disconnect();
      night.removeEventListener("change", recolour);
    };
  };
})();
