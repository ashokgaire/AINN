/* Descent with futures: the opening lunar lander.
   Before every burn the agent imagines nine burns (engine off, steady or full; push left, none or right)
   and follows each one to the best landing that is still possible. Left is the painted world. Right is a
   drawn chart of the same altitudes against speed, where the hatched region means "too fast to stop".
   Units: metres and seconds. One decision lasts 4 seconds. Simplified 2D physics. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const W = 1000;
  const H = 500;
  const SPLIT = 676;
  const TICKS = 4;
  const GRAVITY = 1.5;
  const BRAKE = 3; // net slowing with the full engine
  const SLOWEST = 2; // the engine never lifts the craft
  const SOFT = 5;
  const PAD = 60;
  const TANK = 100;
  const BURN = {off: 0, steady: 1, full: 3};
  const ENGINES = ["off", "steady", "full"];
  const SIDES = [-1, 0, 1];
  const PUSH_FUEL = 0.5;
  const AMBER = "#f0a530";
  const limit = alt => Math.sqrt(SOFT * SOFT + 2 * BRAKE * Math.max(0, alt));

  const begin = () => ({x: -300, alt: 920, vx: 4, vy: 2, fuel: TANK, time: 0, landed: false});
  /* One second of flight. */
  const tick = (s, act, jam = 0) => {
    if (s.landed) return s;
    const engine = s.fuel > 0 ? act.engine : "off";
    const side = s.fuel > 0 ? act.side : 0;
    const vx = s.vx + side + jam;
    const vy = engine === "off" ? s.vy + GRAVITY : engine === "steady" ? s.vy : Math.max(SLOWEST, s.vy - BRAKE);
    const alt = s.alt - vy;
    return {x: s.x + vx, vx, vy, alt: Math.max(0, alt), fuel: Math.max(0, s.fuel - BURN[engine] - Math.abs(side) * PUSH_FUEL), time: s.time + 1, landed: alt <= 0};
  };
  const fly = (s, act, jam) => {
    const states = [s];
    for (let i = 0; i < TICKS && !s.landed; i += 1) {
      s = tick(s, act, jam);
      states.push(s);
    }
    return states;
  };
  const judge = s => {
    if (!s.landed) return "flying";
    if (s.vy > SOFT) return "crash";
    if (Math.abs(s.vx) > SOFT) return "tipped";
    return Math.abs(s.x) <= PAD ? "safe" : "missed";
  };

  /* ---------- planning: cheapest safe braking and steering for every possible flight time ---------- */
  const HORIZON = 18;
  const down = new Map();
  const braking = (alt, vy, left) => {
    if (left <= 0) return null;
    const k = `${alt},${vy},${left}`;
    if (down.has(k)) return down.get(k);
    let best = null;
    for (const engine of ENGINES) {
      if (engine === "full" && vy <= SLOWEST) continue;
      const end = fly({x: 0, alt, vx: 0, vy, fuel: 1e6, time: 0, landed: false}, {engine, side: 0});
      const last = end[end.length - 1];
      let option = null;
      if (last.landed) {
        if (left === 1 && last.vy <= SOFT) option = {cost: 0, plan: [], ticks: end.length - 1};
      } else if (last.vy <= limit(last.alt)) option = braking(last.alt, last.vy, left - 1);
      if (!option) continue;
      const near = last.landed ? 0 : Math.max(0, last.vy / limit(last.alt) - 0.82) * 30;
      const cost = option.cost + TICKS + BURN[engine] * TICKS * 0.3 + near;
      if (!best || cost < best.cost) best = {cost, plan: [engine, ...option.plan], ticks: option.ticks};
    }
    down.set(k, best);
    return best;
  };
  const steering = new Map();
  const steer = (x, vx, left, lastTicks) => {
    if (!left) return {cost: Math.abs(x) * 0.08 + Math.max(0, Math.abs(x) - PAD + 10) * 4 + Math.abs(vx) * 3 + (Math.abs(vx) > SOFT ? 400 : 0), plan: []};
    const k = `${x},${vx},${left},${lastTicks}`;
    if (steering.has(k)) return steering.get(k);
    let best = null;
    for (const side of SIDES) {
      const n = left === 1 ? lastTicks : TICKS;
      if (Math.abs(vx + side * n) > 28) continue;
      const rest = steer(x + vx * n + (side * n * (n + 1)) / 2, vx + side * n, left - 1, lastTicks);
      const cost = rest.cost + Math.abs(side) * n * 0.3;
      if (!best || cost < best.cost) best = {cost, plan: [side, ...rest.plan]};
    }
    steering.set(k, best);
    return best;
  };
  /* The best landing that is still possible if the next burn is `first`. */
  const future = (s, first) => {
    const after = fly(s, first);
    const end = after[after.length - 1];
    let best = null;
    if (!end.landed) for (let k = 1; k <= HORIZON; k += 1) {
      const v = braking(end.alt, end.vy, k);
      if (!v) continue;
      const h = steer(end.x, end.vx, k, v.ticks);
      if (!best || v.cost + h.cost < best.cost) best = {cost: v.cost + h.cost, plan: v.plan.map((engine, i) => ({engine, side: h.plan[i]}))};
    }
    const plan = [first, ...(best ? best.plan : end.landed ? [] : Array.from({length: HORIZON}, () => ({engine: "full", side: 0})))];
    const path = [s];
    let at = s;
    for (const act of plan) {
      for (const n of fly(at, act).slice(1)) path.push(n);
      at = path[path.length - 1];
      if (at.landed) break;
    }
    const outcome = judge(at);
    return {first, plan, path, end: at, outcome, cost: (outcome === "safe" ? 0 : 1000) + (best ? best.cost : 500 + end.vy) + BURN[first.engine] * TICKS * 0.3 + Math.abs(first.side) * TICKS * 0.3 + (end.landed ? 0 : Math.max(0, end.vy / limit(end.alt) - 0.82) * 30)};
  };
  const predict = s => {
    const all = [];
    ENGINES.forEach(engine => SIDES.forEach(side => all.push(future(s, {engine, side}))));
    const best = all.reduce((a, b) => (b.cost < a.cost ? b : a));
    return {all, best};
  };

  const POLICIES = {
    agent: {name: "The agent lands", kinds: () => ["sense", "predict", "act"]},
    blind: {name: "One plan, eyes closed", kinds: c => (c ? ["act"] : ["sense", "predict", "act"])},
    you: {name: "You land", kinds: () => ["act"]},
    none: {name: "No engine", kinds: () => ["act"]},
  };
  const JAM = -2;
  const simulate = (policy, jamAt = -1) => {
    const frames = [];
    let s = begin();
    let plan = null;
    while (!s.landed && frames.length < 60) {
      const f = {s, jam: frames.length === jamAt ? JAM : 0};
      if (policy === "agent" || (policy === "blind" && !frames.length)) {
        Object.assign(f, predict(s));
        plan = f.best.plan;
      }
      f.act = policy === "agent" ? f.best.first : policy === "blind" ? plan[frames.length] || {engine: "off", side: 0} : {engine: "off", side: 0};
      f.states = fly(s, f.act, f.jam);
      frames.push(f);
      s = f.states[f.states.length - 1];
    }
    return frames;
  };

  /* ---------- drawing ---------- */
  const px = x => 404 + x * 0.94;
  const py = alt => 430 - alt * 0.36;
  const vxOf = v => SPLIT + 40 + v * 4.45;
  const ridge = (x, base, size, seed) => base - size * (0.5 + 0.28 * Math.sin(x * 0.011 + seed) + 0.16 * Math.sin(x * 0.029 + seed * 2) + 0.06 * Math.sin(x * 0.09 + seed));
  const moon = ctx => {
    const sky = ctx.createLinearGradient(0, 0, 0, 430);
    sky.addColorStop(0, "#0d1730");
    sky.addColorStop(1, "#2a3c66");
    ctx.fillStyle = sky;
    ctx.fillRect(0, 0, SPLIT, H);
    for (let i = 0; i < 80; i += 1) X.dot(ctx, X.hash(i) * SPLIT, X.hash(i + 200) * 330, 0.6 + X.hash(i + 90) * 1.3, i % 7 ? "#c9d6ee" : "#ffe2ae");
    ctx.save();
    ctx.beginPath();
    ctx.arc(592, 108, 40, 0, 7);
    ctx.fillStyle = "#3f86c9";
    ctx.fill();
    ctx.clip();
    ctx.fillStyle = "#6fae74";
    [[578, 92, 20, 12, 0.5], [606, 122, 17, 10, -0.4], [572, 134, 12, 6, 0.1]].forEach(([x, y, a, b, r]) => {
      ctx.beginPath();
      ctx.ellipse(x, y, a, b, r, 0, 7);
      ctx.fill();
    });
    ctx.strokeStyle = "#ffffffd0";
    ctx.lineWidth = 5;
    ctx.lineCap = "round";
    [[560, 104, 30], [588, 80, 26], [592, 118, 30]].forEach(([x, y, l]) => {
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.quadraticCurveTo(x + l / 2, y - 6, x + l, y + 2);
      ctx.stroke();
    });
    ctx.beginPath();
    ctx.arc(622, 90, 46, 0, 7);
    ctx.rect(660, 40, -140, 140);
    ctx.fillStyle = "#0d173088";
    ctx.fill("evenodd");
    ctx.restore();
    [["#4b5c82", 428, 70, 1.4], ["#7786a3", 434, 34, 4.1]].forEach(([fill, base, size, seed]) => {
      ctx.fillStyle = fill;
      ctx.beginPath();
      ctx.moveTo(0, H);
      for (let x = 0; x <= SPLIT + 8; x += 8) ctx.lineTo(x, ridge(x, base, size, seed));
      ctx.lineTo(SPLIT, H);
      ctx.fill();
    });
    ctx.fillStyle = "#b9c2d0";
    ctx.fillRect(0, 430, SPLIT, H - 430);
    ctx.fillStyle = "#d9dfe8";
    ctx.fillRect(0, 430, SPLIT, 3);
    [[64, 462, 44, 9], [196, 480, 30, 6], [240, 448, 20, 4], [560, 472, 52, 10], [628, 446, 20, 4], [130, 444, 14, 3]].forEach(([x, y, a, b]) => {
      ctx.fillStyle = "#e3e8ef";
      ctx.beginPath();
      ctx.ellipse(x, y + 2, a, b, 0, 0, 7);
      ctx.fill();
      ctx.fillStyle = "#8d99ae";
      ctx.beginPath();
      ctx.ellipse(x + 2, y, a * 0.9, b * 0.78, 0, 0, 7);
      ctx.fill();
    });
    const left = px(-PAD);
    const wide = px(PAD) - left;
    ctx.fillStyle = "#3b4a68";
    X.rr(ctx, left, 427, wide, 10, 4);
    ctx.fill();
    for (let i = 0; i < 6; i += 1) {
      ctx.fillStyle = i % 2 ? "#f4f7fb" : "#e0a12c";
      ctx.fillRect(left + 6 + (i * (wide - 12)) / 6, 428.5, (wide - 12) / 6, 4);
    }
    X.text(ctx, "Landing pad", px(0), 458, {size: 15, weight: 750, align: "center"});
  };
  const craft = (ctx, x, y, {engine, side, jam, glow, tilt, broken}) => {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(broken ? 0.5 : tilt);
    if (glow > 0 && engine !== "off") {
      const long = (engine === "full" ? 46 : 22) * glow;
      [["#f08a24", 1], ["#ffe9a8", 0.55]].forEach(([fill, k]) => {
        ctx.fillStyle = fill;
        ctx.beginPath();
        ctx.moveTo(-8 * k, 0);
        ctx.quadraticCurveTo(-7 * k, long * 0.6 * k, 0, long * k);
        ctx.quadraticCurveTo(7 * k, long * 0.6 * k, 8 * k, 0);
        ctx.fill();
      });
    }
    const jet = (dir, size, fill) => {
      ctx.fillStyle = fill;
      ctx.beginPath();
      ctx.moveTo(-dir * 16, -19);
      ctx.lineTo(-dir * (16 + size), -16);
      ctx.lineTo(-dir * 16, -12);
      ctx.fill();
    };
    if (glow > 0 && side) jet(side, 24 * glow, "#bfe3ff");
    if (glow > 0 && jam) jet(Math.sign(jam), 38 * glow, "#ff6d7d");
    ctx.strokeStyle = "#dfe6f1";
    ctx.lineWidth = 2.6;
    ctx.beginPath();
    [-1, 1].forEach(d => {
      ctx.moveTo(d * 11, -7);
      ctx.lineTo(d * 21, 6);
      ctx.moveTo(d * 16, 6);
      ctx.lineTo(d * 26, 6);
      ctx.moveTo(d * 14, -14);
      ctx.lineTo(d * 18, 2);
    });
    ctx.stroke();
    ctx.fillStyle = "#d9a441";
    X.rr(ctx, -16, -17, 32, 15, 3);
    ctx.fill();
    ctx.strokeStyle = "#f6d48b";
    ctx.lineWidth = 1.4;
    ctx.beginPath();
    for (let i = -12; i < 14; i += 6) {
      ctx.moveTo(i, -16);
      ctx.lineTo(i + 4, -3);
    }
    ctx.stroke();
    ctx.fillStyle = "#eef2f8";
    ctx.beginPath();
    ctx.moveTo(-12, -17);
    ctx.lineTo(-15, -27);
    ctx.lineTo(-7, -36);
    ctx.lineTo(7, -36);
    ctx.lineTo(15, -27);
    ctx.lineTo(12, -17);
    ctx.fill();
    ctx.fillStyle = "#27365a";
    ctx.beginPath();
    ctx.moveTo(1, -32);
    ctx.lineTo(8, -31);
    ctx.lineTo(10, -25);
    ctx.lineTo(2, -25);
    ctx.fill();
    X.line(ctx, [[-6, -36], [-9, -45]], {color: "#eef2f8", width: 2});
    X.dot(ctx, -9, -46, 2.6, X.ACT);
    ctx.restore();
  };
  const SAY = {
    engine: {off: "engine off", steady: "engine steady", full: "engine full"},
    side: {"-1": "push left", 0: "no push", 1: "push right"},
  };
  const word = act => `${SAY.engine[act.engine]}, ${SAY.side[act.side]}`;
  const drift = v => (v ? `drifting ${Math.abs(v)} m/s ${v > 0 ? "right" : "left"}` : "no drift");

  Ch2.lander = function (root) {
    root.classList.add("xr");
    root.innerHTML = `
      <div class="xr-tabs xr-tabs-two" role="group" aria-label="Choose who flies">${Object.entries(POLICIES).map(([k, p]) => `<button type="button" data-policy="${k}"><span>${p.name}</span><small data-result="${k}">not flown yet</small></button>`).join("")}</div>
      <div class="xr-stage xr-whole" style="--ar:${W / H}"><canvas data-x="canvas" role="img"></canvas></div>
      <p class="xr-line" data-x="line" role="status"></p>
      <div class="xr-pilot" data-x="pilot" hidden>
        <span>Engine</span><span class="xr-choice" role="group" aria-label="Engine">${ENGINES.map(e => `<button type="button" data-engine="${e}">${{off: "Off", steady: "Steady", full: "Full"}[e]}</button>`).join("")}</span>
        <span>Push</span><span class="xr-choice" role="group" aria-label="Sideways push">${SIDES.map(d => `<button type="button" data-side="${d}">${{"-1": "Left", 0: "None", 1: "Right"}[d]}</button>`).join("")}</span>
        <small>Keys: W and S change the engine, A and D push. Press Play to fly live, or Step for 4 seconds at a time.</small>
      </div>
      ${X.controls({extra: `<button type="button" class="xr-btn xr-twist" data-x="jam">Jam a side thruster</button>`})}
      <p class="xr-end" data-x="end" hidden></p>`;
    const $ = name => U.q(root, `[data-x="${name}"]`);
    let policy = "agent";
    let frames = [];
    let jamAt = -1;
    let hand = {engine: "off", side: 0};
    const results = new Map();
    const kinds = c => POLICIES[policy].kinds(c);
    const player = X.player({
      cycles: () => frames.length,
      phases: c => kinds(c).length,
      duration: (c, p) => ({sense: 500, predict: 1100, act: policy === "you" ? 900 : 700}[kinds(c)[p]]),
      onChange: () => {
        if (policy === "you" && player.t === 0) commit();
        render();
      },
    });
    /* Manual flight: the burn is fixed when its 4 seconds start, and the next decision is added. */
    const commit = () => {
      const c = player.cycle;
      const f = frames[c];
      f.jam = c === jamAt ? JAM : 0;
      f.act = {...hand};
      f.states = fly(f.s, f.act, f.jam);
      frames.length = c + 1;
      const s = f.states[f.states.length - 1];
      if (!s.landed) frames.push({s, act: {...hand}, jam: 0, states: [s]});
    };
    const now = () => {
      const f = frames[player.cycle];
      const kind = kinds(player.cycle)[player.phase];
      const t = kind === "act" ? player.t : 0;
      const at = t * (f.states.length - 1);
      const a = f.states[Math.floor(at)];
      const b = f.states[Math.min(f.states.length - 1, Math.floor(at) + 1)];
      const k = at - Math.floor(at);
      const mix = name => X.lerp(a[name], b[name], k);
      return {f, kind, t, s: {x: mix("x"), alt: mix("alt"), vx: mix("vx"), vy: mix("vy"), fuel: mix("fuel"), time: mix("time"), landed: a.landed || (t >= 1 && b.landed)}, sensed: kind === "act" && t >= 1 ? f.states[f.states.length - 1] : f.s};
    };
    const held = s => {
      /* "You land": where the current setting leads if you never change it. */
      const path = [s];
      while (!path[path.length - 1].landed && path.length < 200) path.push(tick(path[path.length - 1], hand));
      return path;
    };

    const stage = X.stage($("canvas"), W, H, ctx => {
      const {f, kind, t, s} = now();
      ctx.save();
      ctx.beginPath();
      ctx.rect(0, 0, SPLIT, H);
      ctx.clip();
      moon(ctx);
      const trail = [];
      frames.slice(0, player.cycle).forEach(g => trail.push(...g.states.slice(0, -1)));
      trail.push(...f.states.slice(0, Math.floor(t * (f.states.length - 1)) + 1));
      const been = trail.filter((_, i) => i % 2 === 0);
      been.forEach(p => X.dot(ctx, px(p.x), py(p.alt) - 12, 2, "#9fb6dd"));

      /* Imagined futures, in both panels. */
      const imagined = policy === "agent" ? f : policy === "blind" ? frames[0] : null;
      const grow = kind === "predict" ? player.t : kind === "act" ? 1 : 0;
      const fade = kind === "act" ? 1 - 0.65 * X.seg(t, 0, 0.3) : 1;
      const ghosts = [];
      if (imagined && policy === "agent" && grow) imagined.all.forEach((g, i) => ghosts.push({path: g.path, ok: g.outcome === "safe", best: g === imagined.best, grow: X.seg(grow, i * 0.06, 0.4 + i * 0.06), pick: X.seg(grow, 0.82, 1), fade}));
      if (policy === "blind" && grow) ghosts.push({path: imagined.best.path, ok: true, best: true, grow: X.seg(grow, 0, 0.8), pick: 1, fade: 1});
      if (policy === "you" && !s.landed) ghosts.push({path: held(t >= 1 ? f.states[f.states.length - 1] : f.s), ok: null, best: true, grow: 1, pick: 1, fade: 1});
      ghosts.forEach(g => {
        const end = g.path[g.path.length - 1];
        g.ok = g.ok === null ? judge(end) === "safe" : g.ok;
        g.color = g.ok ? AMBER : "#ff6d7d";
      });
      ghosts.sort((a, b) => a.best - b.best);
      ghosts.forEach(g => {
        const strong = g.best ? X.lerp(0.5, 1, g.pick) : X.lerp(0.6, 0.34, g.pick);
        const points = g.path.map(p => [px(p.x), py(p.alt) - 12]);
        X.line(ctx, X.part(points, g.grow), {color: g.color, width: g.best ? X.lerp(2, 4, g.pick) : 2, dash: g.best && policy !== "blind" ? null : [5, 6], alpha: strong * g.fade});
        if (g.grow >= 1) {
          const [ex, ey] = points[points.length - 1];
          if (g.ok) X.dot(ctx, ex, ey + 12, g.best ? 6 : 4, g.color, "#fff", 1.5);
          else X.cross(ctx, U.clamp(ex, 10, SPLIT - 10), ey + 8, 7, "#ff6d7d");
        }
      });
      const outcome = s.landed ? judge(s) : "flying";
      craft(ctx, px(s.x), py(s.alt) - 6, {engine: f.act.engine, side: f.act.side, jam: f.jam, glow: kind === "act" && t < 1 ? Math.min(1, X.seg(t, 0, 0.12) * (1.2 - 0.2 * Math.sin(t * 60))) : 0, tilt: U.clamp(s.vx * 0.012, -0.25, 0.25), broken: outcome === "crash" || outcome === "tipped"});
      ctx.restore();
      X.line(ctx, [[px(s.x) + 30, py(s.alt)], [SPLIT, py(s.alt)]], {color: "#9fb6dd", width: 1.6, dash: [3, 5]});

      /* Percepts, read from the craft. */
      const lit = kind === "sense" ? X.seg(player.t, 0, 0.6) : 1;
      const facts = [`${Math.round(s.alt)} m up`, `falling ${U.fmt(s.vy, 0)} m/s`, drift(Math.round(s.vx)).replace("drifting", "drift"), Math.abs(s.x) <= PAD ? "over the pad" : `pad ${Math.round(Math.abs(s.x))} m ${s.x < 0 ? "right" : "left"}`];
      const blind = policy === "blind" && player.cycle > 0;
      let fx = 16;
      facts.forEach((fact, i) => {
        const shown = blind ? "not looking" : fact;
        if (blind && i) return;
        ctx.globalAlpha = X.seg(lit, i * 0.15, 0.4 + i * 0.15);
        X.text(ctx, shown, fx, 26, {size: 16, weight: 700, color: blind ? "#8fa0c2" : "#8fe3e0"});
        ctx.font = X.font(Math.max(16, 11.5 / X.cssScale), 700);
        fx += ctx.measureText(shown).width + 20;
        ctx.globalAlpha = 1;
      });

      /* Fuel. */
      X.text(ctx, `Fuel ${Math.round(s.fuel)}`, 590, 26, {size: 15, weight: 700, align: "right", color: "#e7edf8"});
      ctx.fillStyle = "#ffffff30";
      ctx.fillRect(598, 21, 64, 9);
      ctx.fillStyle = s.fuel < 20 ? "#ff6d7d" : "#e7edf8";
      ctx.fillRect(598, 21, (64 * s.fuel) / TANK, 9);

      /* Right: the same descent as a speed chart. */
      ctx.fillStyle = X.PAPER;
      ctx.fillRect(SPLIT, 0, W - SPLIT, H);
      ctx.save();
      ctx.beginPath();
      ctx.rect(SPLIT, 0, W - SPLIT, H);
      ctx.clip();
      ctx.beginPath();
      ctx.moveTo(vxOf(limit(0)), py(0));
      for (let alt = 0; alt <= 1000; alt += 20) ctx.lineTo(vxOf(limit(alt)), py(alt));
      ctx.lineTo(W + 80, py(1000));
      ctx.lineTo(W + 80, py(0));
      ctx.closePath();
      ctx.fillStyle = "#fdeef0";
      ctx.fill();
      X.hatch(ctx, {x: SPLIT, y: 0, w: W - SPLIT, h: py(0)}, {color: "#efb3bd", gap: 11});
      const edge = [];
      for (let alt = 0; alt <= 1000; alt += 20) edge.push([vxOf(limit(alt)), py(alt)]);
      X.line(ctx, edge, {color: X.ACT, width: 2.5});
      X.line(ctx, [[vxOf(0), 40], [vxOf(0), py(0)], [W - 10, py(0)]], {color: X.INK, width: 2});
      [0, 20, 40, 60].forEach(v => {
        X.line(ctx, [[vxOf(v), py(0)], [vxOf(v), py(0) + 6]], {color: X.INK, width: 2});
        X.text(ctx, String(v), vxOf(v), py(0) + 20, {size: 14, align: "center", color: X.SOFT});
      });
      X.text(ctx, "Falling speed, m/s", vxOf(30), py(0) + 44, {size: 15, weight: 700, align: "center"});
      X.text(ctx, "Same altitude, as a speed chart", vxOf(0) - 8, 24, {size: 15, weight: 700});
      ghosts.forEach(g => X.line(ctx, X.part(g.path.map(p => [vxOf(p.vy), py(p.alt)]), g.grow), {color: g.ok ? "#d98a12" : X.ACT, width: g.best ? X.lerp(2, 3.5, g.pick) : 1.8, dash: g.best && policy !== "blind" ? null : [5, 6], alpha: (g.best ? 1 : X.lerp(0.7, 0.4, g.pick)) * g.fade}));
      X.line(ctx, [...trail.map(p => [vxOf(p.vy), py(p.alt)]), [vxOf(s.vy), py(s.alt)]], {color: X.INK, width: 3});
      X.line(ctx, [[SPLIT, py(s.alt)], [vxOf(s.vy), py(s.alt)]], {color: "#8ea3c4", width: 1.6, dash: [3, 5]});
      X.text(ctx, "Too fast", W - 14, py(150), {size: 17, weight: 800, color: X.ACT, align: "right", halo: "#fdeef0"});
      X.text(ctx, "to stop", W - 14, py(150) + 21, {size: 17, weight: 800, color: X.ACT, align: "right", halo: "#fdeef0"});
      X.dot(ctx, vxOf(s.vy), py(s.alt), 7, X.INK, "#fff", 2.5);
      ctx.restore();
      ctx.fillStyle = "#d5deea";
      ctx.fillRect(SPLIT, 0, 1.5, H);
    });

    const VERDICT = {safe: "landed safely", crash: "crashed", tipped: "tipped over", missed: "missed the pad"};
    const report = () => {
      const s = frames[frames.length - 1].states[frames[frames.length - 1].states.length - 1];
      const o = judge(s);
      const facts = `${o === "crash" ? "It hit the ground" : "Touchdown"} at ${U.fmt(s.vy, 1).replace(".0", "")} m/s, ${Math.round(Math.abs(s.x))} m from the middle of the pad, with ${Math.round(s.fuel)} fuel left after ${s.time} seconds.`;
      const jammed = jamAt >= 0;
      const why = {
        agent: o === "safe" ? (jammed ? "The jam pushed it off course. It sensed the new drift at the next decision and planned again." : "It did not trust its first plan. Every 4 seconds it sensed the craft again and planned again.") : "The jam came too late: no burn could still reach the pad softly. A rational agent can still fail.",
        blind: o === "safe" ? "The plan was good and nothing unexpected happened, so it worked. Now jam a side thruster and fly it again." : "The plan was the same good plan, but the world changed and this agent never looked again.",
        you: o === "safe" ? "You sensed, predicted and acted. That makes you the agent here." : "Watch the speed chart: start braking before the line reaches the red region.",
        none: "Without an action there is no agent, only physics. This is the baseline to beat.",
      }[policy];
      return {o, text: `${{safe: "Safe landing.", crash: "Crash.", tipped: "It tipped over: too much sideways speed.", missed: "It missed the pad."}[o]} ${facts} ${why}`};
    };
    const bar = X.bindControls(root, player);
    function render() {
      if (!frames.length) return;
      stage.paint();
      const {f, kind, sensed} = now();
      const good = f.all ? f.all.filter(g => g.outcome === "safe").length : 0;
      let lead = "";
      let text;
      if (player.atStart) text = {
        agent: "Every 4 seconds the agent senses, imagines nine possible burns, and fires the best one. Press Step.",
        blind: "This one plans the whole flight once, then never looks again. Press Step.",
        you: "You are the agent. The line shows where your setting leads if you never change it.",
        none: "Nobody acts. Press Play.",
      }[policy];
      else if (kind === "sense") [lead, text] = ["Sense", `${Math.round(f.s.alt)} m up, falling ${U.fmt(f.s.vy, 0)} m/s, ${drift(f.s.vx)}.${frames[player.cycle - 1] && frames[player.cycle - 1].jam && policy === "agent" ? " That drift is not what it predicted." : ""}`];
      else if (kind === "predict") [lead, text] = ["Predict", good ? `${good === 9 ? "all 9 burns" : `${good} of the 9 burns`} can still end in a safe landing. The best is ${word(f.best.first)}.` : `no burn can still end in a safe landing. The least bad is ${word(f.best.first)}.`];
      else [lead, text] = ["Act", `${word(f.act)}, for 4 seconds.${f.jam ? " A side thruster is stuck and shoves it left." : ""}`];
      const key = lead + text;
      if ($("line").dataset.key !== key) {
        $("line").dataset.key = key;
        $("line").innerHTML = `${lead ? `<b style="color:${{Sense: X.SENSE, Predict: X.WEIGH, Act: X.ACT}[lead]}">${lead}:</b> ` : ""}${U.esc(text.charAt(0).toUpperCase() + text.slice(1))}`;
        $("canvas").setAttribute("aria-label", `Lunar lander. Altitude ${Math.round(sensed.alt)} metres, falling ${U.fmt(sensed.vy, 0)} metres per second, ${drift(sensed.vx)}, fuel ${Math.round(sensed.fuel)}. ${text}`);
      }
      const over = player.atEnd && sensed.landed;
      $("end").hidden = !over;
      if (over) {
        const r = report();
        $("end").textContent = r.text;
        $("end").classList.toggle("bad", r.o !== "safe");
        results.set(policy, r.o);
        U.qa(root, "[data-result]").forEach(node => {
          const o = results.get(node.dataset.result);
          node.textContent = o ? VERDICT[o] : "not flown yet";
          node.classList.toggle("won", o === "safe");
          node.classList.toggle("lost", Boolean(o) && o !== "safe");
        });
      }
      $("jam").disabled = jamAt >= 0 || over;
      $("jam").textContent = jamAt >= 0 ? "Thruster jams" : "Jam a side thruster";
      bar.sync(false);
    }
    const start = () => {
      jamAt = -1;
      hand = {engine: "off", side: 0};
      frames = policy === "you" ? [{s: begin(), act: hand, jam: 0, states: [begin()]}] : simulate(policy);
      U.qa(root, "[data-policy]").forEach(b => {
        b.classList.toggle("selected", b.dataset.policy === policy);
        b.setAttribute("aria-pressed", String(b.dataset.policy === policy));
      });
      $("pilot").hidden = policy !== "you";
      syncHand();
      player.go(0, 0, 0);
    };
    const syncHand = () => {
      U.qa(root, "[data-engine]").forEach(b => {
        b.classList.toggle("selected", b.dataset.engine === hand.engine);
        b.setAttribute("aria-pressed", String(b.dataset.engine === hand.engine));
      });
      U.qa(root, "[data-side]").forEach(b => {
        b.classList.toggle("selected", Number(b.dataset.side) === hand.side);
        b.setAttribute("aria-pressed", String(Number(b.dataset.side) === hand.side));
      });
    };
    const setHand = change => {
      hand = {...hand, ...change};
      syncHand();
      render();
    };
    root.addEventListener("click", event => {
      const b = event.target.closest("[data-policy],[data-engine],[data-side]");
      if (!b) return;
      if (b.dataset.policy) {
        policy = b.dataset.policy;
        start();
      } else if (b.dataset.engine) setHand({engine: b.dataset.engine});
      else setHand({side: Number(b.dataset.side)});
    });
    $("restart").addEventListener("click", start);
    $("jam").addEventListener("click", () => {
      const {kind, t} = now();
      jamAt = Math.min(player.cycle + (kind === "act" && t > 0 ? 1 : 0), policy === "you" ? 999 : frames.length - 1);
      if (policy !== "you") frames = simulate(policy, jamAt);
      render();
    });
    const pilotKeys = event => {
      if (policy !== "you" || event.ctrlKey || event.metaKey || event.altKey || ["INPUT", "SELECT", "TEXTAREA"].includes(event.target.tagName)) return;
      const k = event.key.toLowerCase();
      const gear = ENGINES.indexOf(hand.engine);
      if (k === "w") setHand({engine: ENGINES[Math.min(2, gear + 1)]});
      else if (k === "s") setHand({engine: ENGINES[Math.max(0, gear - 1)]});
      else if (k === "a") setHand({side: Math.max(-1, hand.side - 1)});
      else if (k === "d") setHand({side: Math.min(1, hand.side + 1)});
    };
    document.addEventListener("keydown", pilotKeys);
    const unbind = X.keys(player);
    start();
    return () => {
      player.destroy();
      stage.destroy();
      unbind();
      document.removeEventListener("keydown", pilotKeys);
    };
  };
  Ch2._descent = {simulate, judge, begin, predict, fly};
})();
