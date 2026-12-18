/* Simulation 2: rational or just lucky? (2.2, 2.2.1, 2.2.2)
   A delivery robot chooses between three routes through a small town. For each route it imagines 20
   deliveries. Every imagined delivery is a dot: it travels the route on the map and lies on the score
   scale, and the point where the pile balances is the expected score. Fog covers what the agent cannot
   know. After a delivery the result goes on a board that keeps the decision and the outcome apart. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const R = Ch2.room;
  const {T, S, Ry, Rx, Rz, mul, srgb, linear, PAT} = R;
  const N = 20;
  const ROUTES = [
    {
      id: "A", name: "Main road", time: 12, battery: 16, density: 0.8, spot: [0, 0], tag: [1.45, 0.06, 0.5],
      conditions: [
        {name: "normal traffic", p: 0.7, delay: 0.15, incident: 0.04},
        {name: "festival crowd", p: 0.3, delay: 0.55, incident: 0.3},
      ],
    },
    {
      id: "B", name: "Park path", time: 16, battery: 28, density: 0.35, spot: [0, -1.95], tag: [-1.55, 0.2, -1.95],
      conditions: [
        {name: "dry path", p: 0.75, delay: 0.1, incident: 0.03},
        {name: "muddy after rain", p: 0.25, delay: 0.6, incident: 0.08},
      ],
    },
    {
      id: "C", name: "Service tunnel", time: 21, battery: 22, density: 0.05, spot: [0, 1.7], tag: [-1.95, 0.1, 1.95],
      conditions: [
        {name: "tunnel open", p: 0.9, delay: 0.08, incident: 0.01},
        {name: "maintenance cart inside", p: 0.1, delay: 0.7, incident: 0.05},
      ],
    },
  ];
  const OUTCOMES = [
    {id: "smooth", label: "on time", color: X.GOOD, extraTime: 0, extraBattery: 0},
    {id: "delay", label: "delayed", color: "#d98a00", extraTime: 9, extraBattery: 5},
    {id: "incident", label: "incident", color: X.ACT, extraTime: 12, extraBattery: 6},
  ];
  const CRITERIA = [
    {id: "safety", label: "Safety"},
    {id: "time", label: "Speed"},
    {id: "battery", label: "Battery"},
    {id: "comfort", label: "Comfort"},
  ];
  const MISSIONS = {
    parcel: {name: "Parcel", hint: "safety counts most", weights: [50, 25, 15, 10], deadline: 25},
    lunch: {name: "Hot lunch", hint: "speed counts most", weights: [10, 75, 10, 5], deadline: 25},
    medicine: {name: "Medicine", hint: "safe and within 20 minutes", weights: [55, 35, 5, 5], deadline: 20},
  };

  /* ---------- the decision model ---------- */
  /* Score of one outcome on one route, from the weighted performance measure (0 to 100). */
  const utility = (route, outcome, weights, deadline) => {
    const time = route.time + outcome.extraTime;
    const battery = route.battery + outcome.extraBattery;
    const scores = [
      outcome.id === "incident" ? 0 : 100 - 35 * route.density,
      time <= deadline ? 100 - (50 * time) / deadline : 0,
      Math.max(0, 100 - 2.2 * battery),
      100 - 100 * route.density,
    ];
    return {total: scores.reduce((sum, v, i) => sum + (v * weights[i]) / 100, 0), scores, late: time > deadline};
  };
  const prior = route => ({
    delay: route.conditions.reduce((s, c) => s + c.p * c.delay, 0),
    incident: route.conditions.reduce((s, c) => s + c.p * c.incident, 0),
  });
  const chances = b => [Math.max(0, 1 - b.delay - b.incident), b.delay, b.incident];
  const evaluate = (route, belief, weights, deadline) => {
    const p = chances(belief);
    const u = OUTCOMES.map(o => utility(route, o, weights, deadline));
    return {route, p, u, eu: p.reduce((s, v, i) => s + v * u[i].total, 0)};
  };
  const best = rows => rows.reduce((a, b) => (b.eu > a.eu ? b : a));
  /* Out of 20 imagined deliveries, how many go each way. */
  const counts = p => {
    const incident = Math.round(p[2] * N);
    const delay = Math.min(N - incident, Math.round(p[1] * N));
    return [N - incident - delay, delay, incident];
  };

  /* ---------- the town ---------- */
  const even = points => {
    const out = X.smooth(points, 14);
    return Array.from({length: 161}, (_, i) => {
      const e = X.along(out, i / 160);
      return [e.x, e.y];
    });
  };
  const PATHS = [
    even([[-2.5, 0], [-1.2, 0], [1.2, 0], [2.5, 0]]),
    even([[-2.5, 0], [-2.38, -1.05], [-1.5, -1.85], [0, -1.95], [1.5, -1.85], [2.38, -1.05], [2.5, 0]]),
    even([[-2.5, 0], [-2.35, 0.95], [-1.45, 1.66], [0, 1.7], [1.45, 1.66], [2.35, 0.95], [2.5, 0]]),
  ];
  const onPath = (r, k) => {
    const i = U.clamp(k, 0, 1) * 160;
    const a = PATHS[r][Math.floor(i)];
    const b = PATHS[r][Math.min(160, Math.floor(i) + 1)];
    const f = i % 1;
    const p = PATHS[r][Math.max(0, Math.floor(i) - 2)];
    const q = PATHS[r][Math.min(160, Math.floor(i) + 3)];
    return {x: X.lerp(a[0], b[0], f), z: X.lerp(a[1], b[1], f), angle: Math.atan2(q[1] - p[1], q[0] - p[0])};
  };
  const WHITE = {c: "#f3f5f9", gloss: 0.35};
  const SHELL = {c: "#f6f8fb", gloss: 0.8};
  const DARK = {c: "#20252f", gloss: 0.45};
  const LED = {pat: PAT.glow};
  const town = g => {
    const mesh = (name, make) => g.mesh(R.shape(`town.${name}`, make));
    const tree = (b, x, z, h) => {
      b.tube([x, 0, z], [x, h * 0.5, z], 0.028, {c: "#8a6a4b"}, 8);
      b.ball(x, h * 0.62, z, h * 0.27, h * 0.33, {c: ["#6f9a6b", "#5f8c62", "#82a876"][Math.floor(X.hash(x * 9 + z) * 3)], gloss: 0.05}, {seg: 14});
    };
    const house = (b, x, z, w, d, h, wall, roof) => {
      b.box(x, 0, z, w, h, d, 0.015, {c: wall, gloss: 0.1});
      for (let i = 0; i < Math.round(w / 0.17); i += 1) for (let j = 0; j < Math.round(h / 0.24); j += 1) b.box(x - w / 2 + 0.1 + i * 0.17, 0.1 + j * 0.23, z + d / 2, 0.075, 0.11, 0.012, 0.004, {c: (i + j) % 3 ? "#5d7aa3" : "#ffe3a3", gloss: 0.8, emit: (i + j) % 3 ? 0 : 0.5});
      if (roof) b.at(mul(T(x, h, z), Ry(Math.PI / 4), S(1)), q => q.lathe(0, 0, 0, [[Math.max(w, d) * 0.76, -0.01], [0, 0.26]], {c: roof, gloss: 0.15}, {seg: 4}));
      else b.box(x, h, z, w + 0.04, 0.035, d + 0.04, 0.01, {c: "#dfe4ea"});
    };
    const land = mesh("land", b => {
      b.box(0, -0.16, 0, 7.5, 0.16, 5.3, 0.08, {c: "#b7cda6", gloss: 0.05}, 4);
      b.box(0, -0.24, 0, 7.56, 0.1, 5.36, 0.05, WHITE);
      const tar = {c: "#8d97a6", gloss: 0.15};
      b.road(PATHS[0], 0.006, 0.86, {c: "#d9dde3", gloss: 0.1});
      b.road(PATHS[0], 0.01, 0.6, tar);
      b.road(PATHS[1], 0.008, 0.4, {c: "#dcc8a2", gloss: 0.02});
      b.road(PATHS[2], 0.008, 0.46, {c: "#aab3bf", gloss: 0.15});
      for (let i = 0; i < 13; i += 1) b.box(-2.1 + i * 0.35, 0.011, 0, 0.17, 0.002, 0.018, 0, {c: "#f4f6f9"});
      [-0.95, 0.95].forEach(x => {
        for (let i = 0; i < 5; i += 1) b.box(x, 0.011, -0.22 + i * 0.11, 0.2, 0.003, 0.06, 0, {c: "#f7f9fb"});
      });
      /* depot and client */
      b.box(-3.05, 0.004, 0, 0.98, 0.012, 1.7, 0.01, {c: "#cfd5dd"});
      b.box(-3.2, 0, 0, 0.72, 0.62, 1.5, 0.03, {c: "#e6eaf0", gloss: 0.3}, 3);
      b.box(-3.2, 0.62, 0, 0.78, 0.05, 1.56, 0.015, {c: "#35486f", gloss: 0.3});
      b.box(-2.838, 0.02, 0, 0.016, 0.42, 0.56, 0.004, {c: "#35486f", gloss: 0.5});
      [0.1, 0.2, 0.3].forEach(y => b.box(-2.829, y, 0, 0.01, 0.01, 0.54, 0, {c: "#7b8db3"}));
      house(b, 3.12, 0.05, 0.76, 0.86, 0.5, "#f2e8d8", "#7d5a4a");
      b.box(2.738, 0.01, 0.0, 0.012, 0.28, 0.18, 0.004, {c: "#7d5a4a", gloss: 0.4});
      b.box(2.66, 0.004, 0, 0.16, 0.014, 0.3, 0.004, {c: "#b98a5a"});
      /* town row behind the main road */
      [[-1.95, 0.44, 0.62, "#e7ddcf", null], [-1.42, 0.5, 0.42, "#cfd9e3", "#56657f"], [-0.82, 0.56, 0.7, "#efe3d0", null], [0.82, 0.56, 0.5, "#d7e0dc", "#6c7f8e"], [1.42, 0.5, 0.72, "#e9dcd3", null], [1.95, 0.42, 0.44, "#dce2ea", "#7d5a4a"]].forEach(([x, w, h, wall, roof]) => house(b, x, -0.82, w, 0.44, h, wall, roof));
      /* market square between the houses, low things in front */
      b.disc(0, 0, -0.86, 0.26, 0.05, 0.01, {c: "#d5dbe3", gloss: 0.4}, {seg: 32});
      b.disc(0, 0.04, -0.86, 0.22, 0.02, 0.005, {c: "#8fbce0", gloss: 0.95}, {seg: 32});
      b.tube([0, 0.05, -0.86], [0, 0.26, -0.86], 0.02, WHITE);
      b.ball(0, 0.28, -0.86, 0.05, 0.05, WHITE, {seg: 16});
      [[-1.8, 0.72, "#d9c27a"], [-0.75, 0.74, "#9fb39a"], [0.62, 0.76, "#9db4cf"]].forEach(([x, z, c]) => {
        b.box(x, 0, z, 0.34, 0.14, 0.2, 0.01, {c: "#b98a5a"});
        [-0.15, 0.15].forEach(dx => b.tube([x + dx, 0.1, z], [x + dx, 0.3, z], 0.01, DARK, 6));
        b.at(mul(T(x, 0.29, z), Rx(0.18)), q => q.box(0, 0, 0, 0.42, 0.02, 0.3, 0.005, {c}));
      });
      /* park */
      b.lathe(1.35, 0.002, -2.32, [[0.42, 0], [0.4, 0.012], [0, 0.012]], {c: "#8fbce0", gloss: 0.95}, {seg: 36});
      [[-3.2, -1.5, 0.8], [-2.7, -2.1, 0.95], [-2.2, -2.45, 0.7], [-1.2, -2.42, 0.85], [-0.5, -2.45, 0.7], [0.45, -2.45, 0.9], [2.3, -2.4, 0.9], [2.9, -1.95, 0.75], [3.3, -1.4, 0.9], [-1.75, -1.42, 0.5], [1.65, -1.42, 0.5], [0.85, -1.5, 0.42], [-0.75, -1.5, 0.45], [-3.35, 1.35, 0.7], [-2.9, 2.2, 0.8], [3.3, 1.5, 0.75], [2.8, 2.25, 0.85]].forEach(t => tree(b, ...t));
      [[-0.35, -1.62], [0.4, -2.22]].forEach(([x, z]) => b.box(x, 0.06, z, 0.26, 0.025, 0.08, 0.008, {c: "#b98a5a"}));
      /* the tunnel, cut open towards us */
      b.at(mul(T(-1.2, 0, 1.7), Rz(-Math.PI / 2)), q => {
        q.lathe(0, 0, 0, [[0.4, 0], [0.4, 2.4]], {c: "#59657a", gloss: 0.2}, {seg: 16, from: Math.PI * 0.9, to: Math.PI * 1.5});
        q.lathe(0, 0, 0, [[0.4, 0], [0.54, 0], [0.54, 2.4], [0.4, 2.4]], {c: "#a3bd92", gloss: 0.05}, {seg: 16, from: Math.PI * 0.9, to: Math.PI * 1.5});
        [-0.06, 2.32].forEach(y => q.lathe(0, y, 0, [[0.38, 0], [0.56, 0], [0.56, 0.14], [0.38, 0.14], [0.38, 0]], {c: "#e3e7ed", gloss: 0.25}, {seg: 28, from: Math.PI / 2, to: Math.PI * 1.5}));
        [0.6, 1.2, 1.8].forEach(y => q.lathe(0, y, 0, [[0.37, 0], [0.4, 0], [0.4, 0.035], [0.37, 0.035], [0.37, 0]], {c: "#aab5c6", gloss: 0.3}, {seg: 20, from: Math.PI * 0.9, to: Math.PI * 1.5}));
      });
      b.road([[-1.2, 1.7], [1.2, 1.7]], 0.0095, 0.62, {c: "#6f7b8e", gloss: 0.25});
      [-0.9, -0.3, 0.3, 0.9].forEach(x => b.box(x, 0.27, 1.365, 0.2, 0.025, 0.02, 0.005, {c: "#fff3cf", emit: 1}));
      [[-0.75, 0.5, 1.46], [0.45, 0.5, 1.42], [0.85, 0.48, 1.46], [-0.2, 0.5, 1.4]].forEach(([x, y, z]) => b.ball(x, y, z, 0.1, 0.08, {c: "#6f9a6b"}, {seg: 12}));
    });
    const robot = mesh("robot", b => {
      b.box(0, 0.08, 0, 0.44, 0.2, 0.31, 0.075, SHELL, 5);
      b.box(0, 0.065, 0, 0.4, 0.06, 0.28, 0.025, DARK, 3);
      b.box(0.212, 0.15, 0, 0.022, 0.075, 0.22, 0.011, {c: "#0c1018", gloss: 0.97}, 3);
      b.box(-0.02, 0.278, 0, 0.34, 0.008, 0.23, 0.004, {c: "#cfd7e2", gloss: 0.6});
      [-0.145, 0, 0.145].forEach(x => [-1, 1].forEach(side => b.at(mul(T(x, 0.058, side * 0.145), Rx((side * Math.PI) / 2)), q => {
        q.disc(0, 0, 0, 0.058, 0.045, 0.012, DARK, {seg: 20});
        q.disc(0, 0.04, 0, 0.028, 0.01, 0.003, {c: "#aeb9c8", gloss: 0.8}, {seg: 14});
      })));
      b.tube([-0.17, 0.27, 0.1], [-0.17, 0.62, 0.1], 0.006, DARK, 6);
      b.box(-0.225, 0.54, 0.1, 0.1, 0.07, 0.008, 0.003, {c: "#5a49c6"});
      [-0.055, 0.055].forEach(z => b.box(0.224, 0.168, z, 0.006, 0.038, 0.032, 0.003, LED));
      b.box(-0.02, 0.2865, 0, 0.2, 0.004, 0.05, 0.002, LED);
    });
    const person = mesh("person", b => b.lathe(0, 0, 0, [[0, 0], [0.032, 0], [0.05, 0.08], [0.042, 0.15], [0, 0.17]], {c: "#ffffff", gloss: 0.05}, {seg: 10}));
    const head = mesh("head", b => b.ball(0, 0.2, 0, 0.034, 0.036, {c: "#ffffff", gloss: 0.1}, {seg: 10}));
    const festival = mesh("festival", b => [-0.62, 0.62].forEach(x => {
      [-0.42, 0.42].forEach(z => b.tube([x, 0, z], [x, 0.62, z], 0.012, WHITE, 8));
      for (let i = 0; i < 9; i += 1) {
        const k = (i + 0.5) / 9;
        b.box(x, 0.5 - Math.sin(k * Math.PI) * 0.1, X.lerp(-0.42, 0.42, k), 0.008, 0.085, 0.066, 0.002, {c: ["#f0b23a", "#e8eef6", "#7d8fd1"][i % 3]});
      }
    }));
    const mud = mesh("mud", b => [[-0.35, -1.93, 0.2], [0.02, -1.99, 0.25], [0.36, -1.9, 0.18], [-0.1, -1.84, 0.13], [0.2, -2.06, 0.12]].forEach(([x, z, r]) => b.lathe(x, 0.008, z, [[r, 0], [r * 0.92, 0.008], [0, 0.01]], {c: "#6b4c31", gloss: 0.85}, {seg: 18})));
    const cart = mesh("cart", b => {
      b.box(0.05, 0.05, 1.66, 0.42, 0.12, 0.24, 0.02, {c: "#e9b23c", gloss: 0.4});
      b.box(0.16, 0.16, 1.66, 0.16, 0.15, 0.22, 0.02, {c: "#e9b23c", gloss: 0.4});
      b.box(0.245, 0.2, 1.66, 0.01, 0.08, 0.17, 0.003, {c: "#2b3448", gloss: 0.9});
      [-0.1, 0.18].forEach(x => [-0.12, 0.12].forEach(z => b.at(mul(T(x, 0.05, 1.66 + z), Rx(Math.PI / 2)), q => q.disc(0, -0.015, 0, 0.05, 0.03, 0.005, DARK, {seg: 14}))));
      b.disc(0.16, 0.31, 1.66, 0.03, 0.04, 0.01, LED, {seg: 14});
      [[-0.36, 1.6], [-0.36, 1.82], [0.46, 1.82]].forEach(([x, z]) => {
        b.box(x, 0.01, z, 0.09, 0.01, 0.09, 0, DARK);
        b.lathe(x, 0.015, z, [[0.034, 0], [0.008, 0.12]], {c: "#ee7a30"}, {seg: 12});
      });
    });
    const puff = mesh("puff", b => b.ball(0, 0, 0, 1, 0.82, {c: "#ffffff", gloss: 0}, {seg: 20}));
    const dot = mesh("dot", b => b.ball(0, 0, 0, 1, 1, {c: "#ffffff", gloss: 0.2}, {seg: 12}));
    const contact = g.contact([-3.75, -2.65, 3.75, 2.65], [[-3.2, 0, 0.72, 1.5, 0.45], [3.12, 0.05, 0.76, 0.86, 0.45], ...[-1.95, -1.42, -0.82, 0.82, 1.42, 1.95].map(x => [x, -0.82, 0.48, 0.44, 0.4]), [0, 1.36, 2.4, 0.2, 0.35]]);
    const crowd = Array.from({length: 34}, (_, i) => ({x: X.lerp(-0.6, 0.6, X.hash(i * 3 + 1)), z: X.lerp(-0.36, 0.36, X.hash(i * 5 + 2)), c: linear(["#5d7aa3", "#c98f5a", "#8a9a76", "#b7748a", "#e1d5c0", "#4d5b7d"][i % 6]), skin: linear(["#8d5a3b", "#c58c64", "#e2b48c", "#6b432c"][i % 4]), off: X.hash(i * 11) * 6}));
    const walkers = [[-1.9, 0.37], [-0.4, -0.37], [0.5, 0.37], [1.3, -0.37], [1.9, 0.37]].map(([x, z], i) => ({...crowd[i], x, z}));
    const cloud = Array.from({length: 13}, (_, i) => ({x: (X.hash(i + 3) - 0.5) * 1.15, y: 0.16 + X.hash(i + 40) * 0.26, z: (X.hash(i + 80) - 0.5) * 0.5, r: 0.17 + X.hash(i + 120) * 0.13}));
    return {
      main: {yaw: -0.1, pitch: 0.92, dist: 10, fov: 0.36},
      box: [-3.75, -0.2, -2.65, 3.75, 0.75, 2.65],
      window: [0.015, 0.03, 0.985, 0.98],
      frame(s, cam) {
        const bodies = [];
        const heads = [];
        const add = (p, size) => {
          const y = Math.abs(Math.sin(s.time * 4 + p.off)) * 0.018;
          bodies.push(p.x, y, p.z, size, ...p.c, 0);
          heads.push(p.x, y, p.z, size, ...p.skin, 0);
        };
        const clear = s.veil.map(v => 1 - v);
        walkers.forEach(p => add(p, 1));
        const items = [{mesh: land}];
        const pop = k => (k > 0.02 ? X.out(k) : 0);
        if (s.today[0] === 1 && pop(clear[0])) {
          crowd.forEach(p => add(p, pop(clear[0])));
          items.push({mesh: festival, m: S(1, pop(clear[0]), 1)});
        }
        if (s.today[1] === 1 && pop(clear[1])) items.push({mesh: mud, shadow: false});
        if (s.today[2] === 1 && pop(clear[2])) items.push({mesh: cart, m: S(1, pop(clear[2]), 1), glow: Math.sin(s.time * 7) > 0 ? [1, 0.75, 0.2] : [0.5, 0.33, 0.1]});
        items.push({mesh: person, inst: new Float32Array(bodies)}, {mesh: head, inst: new Float32Array(heads)});
        const puffs = s.veil.flatMap((v, r) => (v < 0.02 ? [] : cloud.flatMap((p, i) => {
          const [x, z] = ROUTES[r].spot;
          const drift = Math.sin(s.time * 0.5 + i) * 0.03;
          return [x + p.x * (1.5 - v * 0.5) + drift, p.y + (1 - v) * 0.35, z + p.z, p.r * X.ease(v), 1, 1, 1, 0.35];
        })));
        if (puffs.length) items.push({mesh: puff, inst: new Float32Array(puffs)});
        /* the imagined deliveries travel their routes */
        const dots = [];
        if (s.flow > 0.02) s.tokens.forEach((list, r) => list.forEach((kind, i) => {
          const q = (i / N + s.clock * 0.055 + r * 0.13) % 1;
          let k = q;
          let size = 0.052;
          if (kind === 1) k = q < 0.4 ? q * 1.2 : q < 0.65 ? 0.48 + (q - 0.4) * 0.08 : 0.5 + ((q - 0.65) / 0.35) * 0.5;
          if (kind === 2) {
            k = Math.min(q, 0.5);
            size *= q < 0.5 ? 1 : q < 0.6 ? 1 + Math.sin((q - 0.5) * 31.4) * 0.6 : Math.max(0, 1 - (q - 0.6) * 12);
          }
          size *= Math.min(1, q * 14, (1 - q) * 14) * s.flow;
          if (size < 0.004) return;
          const e = onPath(r, k);
          const side = (X.hash(i * 7 + r) - 0.5) * 0.2;
          dots.push(e.x - Math.sin(e.angle) * side, 0.075, e.z + Math.cos(e.angle) * side, size, ...linear(OUTCOMES[kind].color), 0.75);
        }));
        if (dots.length) items.push({mesh: dot, inst: new Float32Array(dots)});
        const d = s.drive;
        const e = d ? onPath(d.route, d.k) : {x: -2.52, z: 0, angle: 0};
        const led = srgb(d ? (d.mood ? OUTCOMES[d.mood].color : "#58d5c9") : "#58d5c9");
        const shake = d && d.mood === 1 ? Math.sin(s.time * 18) * 0.01 : 0;
        items.push({mesh: robot, glow: led, m: mul(T(e.x, 0.012, e.z), Ry(-e.angle + shake), Rx(d && d.tilt ? d.tilt * 0.9 : 0), S(1.2))});
        const effects = [];
        if (s.chosen >= 0) effects.push({mode: 2, data: R.ribbon(PATHS[s.chosen], 0.02, 0.2), colors: [srgb(X.BELIEVE)], p: [1, 0.75, 0, 0]});
        if (s.scan > 0 && s.scan < 1) ROUTES.forEach(r => effects.push({mode: 5, data: R.band([r.spot[0], 0.03, r.spot[1]], [1, 0, 0], [0, 0, 1], 0, 0.95), colors: [srgb(X.SENSE)], p: [-s.scan * 2.2, 0.9 * Math.sin(s.scan * Math.PI), 0, 0]}));
        if (d && d.mood) effects.push({mode: 4, data: R.glow([e.x, 0.3, e.z], cam, 0.7), colors: [led], p: [0, 0.5 + 0.2 * Math.sin(s.time * 8), 0, 0]});
        return {items, effects, contact, robot: [e.x, 0.5, e.z], light: {sun: [-0.55, 1, 0.5], sunColor: [1.02, 0.96, 0.86], sky: [0.46, 0.5, 0.58], bounce: [0.42, 0.43, 0.42], bg: srgb("#eef2f8"), centre: [0, 0.2, 0], reach: 4.7}};
      },
    };
  };

  /* ---------- the simulation ---------- */
  const MW = 640;
  const MH = 438;
  const SW = 452;
  const ROW = 104;
  const SH = ROW * 3 + 18;
  const scoreX = v => 16 + (v / 100) * (SW - 32);

  /* Pile dots on a scale: each sits as near to its score as the others allow. */
  const pile = (list, u) => {
    const placed = [];
    const order = [...list.keys()].sort((a, b) => list[b] - list[a]);
    order.forEach(i => {
      const x0 = scoreX(u[list[i]].total);
      let pick = null;
      for (let level = 0; level < 9; level += 1) for (let col = -8; col <= 8; col += 1) {
        const x = x0 + col * 10;
        const cost = col * col + level * level * 0.75;
        if ((pick && cost >= pick.cost) || x < 6 || x > SW - 6) continue;
        if (placed.every(p => p.level !== level || Math.abs(p.x - x) > 9.6)) pick = {x, level, cost};
      }
      pick = pick || {x: x0, level: 0};
      placed.push({...pick, i});
    });
    const out = [];
    placed.forEach(p => (out[p.i] = {x: p.x, y: -7 - p.level * 10}));
    return out;
  };

  Ch2.rationality = function (root) {
    root.classList.add("xr", "rt");
    root.innerHTML = `
      <div class="xr-tabs xr-tabs-two" role="group" aria-label="What the robot carries">${Object.entries(MISSIONS).map(([k, m]) => `<button type="button" data-mission="${k}"><span>${m.name}</span><small>${m.hint}</small></button>`).join("")}</div>
      <div class="rt-measure">
        <b>Performance measure</b>
        <div class="rt-bar" data-x="bar">${CRITERIA.map(c => `<span data-part="${c.id}"></span>`).join("")}${[0, 1, 2].map(i => `<i role="slider" tabindex="0" data-edge="${i}" aria-valuemin="0" aria-valuemax="100" aria-label="Border between ${CRITERIA[i].label} and ${CRITERIA[i + 1].label}"></i>`).join("")}</div>
        <label class="rt-deadline">Deadline <input type="range" min="15" max="35" data-x="deadline"><output data-x="deadline-out"></output></label>
      </div>
      <div class="rt-main">
        <div class="xr-stage rt-city" data-x="city"><canvas class="xr-room" data-x="room" style="aspect-ratio:${MW}/${MH}" aria-hidden="true"></canvas><canvas data-x="map" role="img" aria-label="A small town with three routes from the depot to the client: A main road, B park path, C service tunnel."></canvas></div>
        <div class="rt-side">
          <div class="xr-stage rt-scores"><canvas data-x="scores" role="img"></canvas></div>
          <table class="rt-board"><caption class="xr-hide">Results so far: decision against outcome</caption>
            <thead><tr><td></td><th scope="col">Went well</th><th scope="col">Went badly</th></tr></thead>
            <tbody>
              <tr><th scope="row">Rational choice</th><td data-cell="1-1"><small>deserved</small><p></p></td><td data-cell="1-0"><small>unlucky</small><p></p></td></tr>
              <tr><th scope="row">Other choice</th><td data-cell="0-1"><small>only lucky</small><p></p></td><td data-cell="0-0"><small>no surprise</small><p></p></td></tr>
            </tbody></table>
        </div>
      </div>
      <p class="xr-line" data-x="line" role="status"></p>
      <div class="xr-controls">
        <button type="button" class="xr-btn xr-btn-main" data-x="send">Send the robot</button>
        <span class="xr-choice rt-who" role="group" aria-label="Who chooses the route"><button type="button" data-who="agent">Agent chooses</button>${ROUTES.map(r => `<button type="button" data-who="${r.id}" aria-label="You choose route ${r.id}, ${r.name}">${r.id}</button>`).join("")}</span>
        <button type="button" class="xr-btn rt-look" data-x="look" aria-pressed="false">Look first</button>
        <button type="button" class="xr-btn" data-x="many">Send 500</button>
        <button type="button" class="xr-btn" data-x="day">New day</button>
      </div>
      <details class="xr-spec" data-x="spec"><summary>Show the calculation</summary>
        <div class="c2-table-wrap"><table class="c2-table" data-x="table"></table></div>
        <div class="c2-formula" data-x="formula"></div>
      </details>`;
    const $ = name => U.q(root, `[data-x="${name}"]`);
    const alive = !U.reducedMotion();
    const rand = U.rng(Date.now() % 100000);
    const engine = R.engine($("room"), {onLost: () => (dirty = true)});
    const scene = engine && town(engine);
    if (scene) scene.main = R.fit(engine, scene.main, scene.box, scene.window, MW / MH);
    const look = {yaw: 0, pitch: 0};
    const state = {
      mission: "parcel", weights: [...MISSIONS.parcel.weights], deadline: 25, feed: false, today: [0, 0, 0],
      beliefs: [], who: "agent", inspect: null, log: [], verdict: null, drive: null, many: null,
      veil: [1, 1, 1], known: [false, false, false], scan: 0, flow: 1, clock: 0, spots: [], hover: null,
    };
    let rows = [];
    let dirty = true;

    const today = r => {
      const c = ROUTES[r].conditions[state.today[r]];
      return {delay: c.delay, incident: c.incident};
    };
    const sample = probs => {
      const v = rand();
      return v < probs.incident ? 2 : v < probs.incident + probs.delay ? 1 : 0;
    };
    const syncBeliefs = () => (state.beliefs = ROUTES.map((route, r) => (state.feed ? today(r) : prior(route))));
    const newDay = () => {
      state.today = ROUTES.map(route => (rand() < route.conditions[0].p ? 0 : 1));
      state.known = ROUTES.map(() => state.feed);
      if (state.feed) state.scan = 0.001;
      syncBeliefs();
      forget();
    };
    /* Anything that changes the decision makes the last verdict and the 500 runs out of date. */
    const forget = () => {
      state.verdict = null;
      state.many = null;
      state.drive = null;
      update();
    };
    const chosen = () => (state.who === "agent" ? ROUTES.indexOf(best(rows).route) : ROUTES.findIndex(r => r.id === state.who));

    /* ---------- words and tables ---------- */
    const name = r => `${ROUTES[r].id}, the ${ROUTES[r].name.toLowerCase()}`;
    const say = (title, color, text) => {
      const html = `${title ? `<b style="color:${color}">${title}</b> ` : ""}${U.esc(text)}`;
      if ($("line").dataset.key !== html) {
        $("line").dataset.key = html;
        $("line").innerHTML = html;
      }
    };
    const speak = () => {
      if (state.drive && !state.verdict) return say("", "", "On its way. The decision is already made; the outcome is not.");
      if (state.verdict) return say(state.verdict.title, state.verdict.color, state.verdict.text);
      if (state.many) {
        const real = state.many.average;
        const top = real.indexOf(Math.max(...real));
        const pick = ROUTES.indexOf(best(rows).route);
        if (state.many.n < 500) return say("", "", `${state.many.n} deliveries on every route, under today's real conditions.`);
        return say("", "", top === pick
          ? `After 500 deliveries ${name(pick)}, really is the best on average today (${U.fmt(real[pick], 1)}). The agent's beliefs were good enough.`
          : `The agent prefers ${name(pick)}, but today ${name(top)}, does better on average: ${U.fmt(real[top], 1)} against ${U.fmt(real[pick], 1)}. It did not know. Press “Look first”.`);
      }
      const order = [...rows].sort((a, b) => b.eu - a.eu);
      const pick = ROUTES.indexOf(order[0].route);
      const why = state.feed ? "It has seen today's conditions." : "It knows only the usual odds; the fog hides today's conditions.";
      return state.who === "agent"
        ? say("", "", `The agent takes ${name(pick)}: its 20 imagined deliveries balance at ${U.fmt(order[0].eu, 1)}, against ${U.fmt(order[1].eu, 1)} for ${order[1].route.id}. ${why}`)
        : say("", "", `You send it along ${name(chosen())}. Its expected score is ${U.fmt(rows[chosen()].eu, 1)}; the agent would take ${order[0].route.id} (${U.fmt(order[0].eu, 1)}).`);
    };
    const drawBoard = () => {
      U.qa(root, "[data-cell]").forEach(cell => {
        const list = state.log.filter(l => l.cell === cell.dataset.cell).slice(-5);
        const last = state.log[state.log.length - 1];
        U.q(cell, "p").innerHTML = list.map(l => `<b${l === last && state.verdict ? ' class="now"' : ""}>${l.route}</b>`).join("");
        cell.classList.toggle("now", Boolean(state.verdict && last && last.cell === cell.dataset.cell));
      });
    };
    const drawTable = () => {
      const choice = best(rows);
      const inspect = rows.find(r => r.route.id === state.inspect) || choice;
      $("table").innerHTML = `
        <thead><tr><th>Route</th><th>P(delay)</th><th>P(incident)</th><th>P(on time)</th><th>U(on time)</th><th>U(delay)</th><th>U(incident)</th><th>EU</th></tr></thead>
        <tbody>${rows.map(r => `<tr data-row="${r.route.id}" class="${r === choice ? "c2-best" : ""}${r === inspect ? " c2-inspect" : ""}">
          <td>${r.route.id} · ${r.route.name}${r === choice ? " <b class='c2-tag'>highest EU</b>" : ""}</td>
          <td><input type="range" min="0" max="0.8" step="0.01" value="${r.p[1]}" data-belief="${r.route.id}:delay" aria-label="Belief P(delay) for route ${r.route.id}"><span>${U.fmt(r.p[1])}</span></td>
          <td><input type="range" min="0" max="0.6" step="0.01" value="${r.p[2]}" data-belief="${r.route.id}:incident" aria-label="Belief P(incident) for route ${r.route.id}"><span>${U.fmt(r.p[2])}</span></td>
          <td>${U.fmt(r.p[0])}</td>${r.u.map(u => `<td>${U.fmt(u.total, 1)}${u.late ? " <span class='c2-bad'>late</span>" : ""}</td>`).join("")}
          <td><b>${U.fmt(r.eu, 1)}</b></td></tr>`).join("")}</tbody>`;
      $("formula").innerHTML = `EU(${inspect.route.id}) = ${inspect.p.map((p, i) => `<span class="c2-term">${U.fmt(p)} × ${U.fmt(inspect.u[i].total, 1)}</span>`).join(" + ")} = <b>${U.fmt(inspect.eu, 1)}</b>
        <span class="c2-small"> · U(on time) = ${CRITERIA.map((c, i) => `${U.fmt(state.weights[i] / 100)}×${U.fmt(inspect.u[0].scores[i], 0)} ${c.label.toLowerCase()}`).join(" + ")}</span>`;
    };
    const drawMeasure = () => {
      let edge = 0;
      CRITERIA.forEach((c, i) => {
        const part = U.q(root, `[data-part="${c.id}"]`);
        const w = state.weights[i];
        part.style.width = `${w}%`;
        const room = ($("bar").clientWidth * w) / 100;
        part.textContent = room > c.label.length * 9 + 28 ? `${c.label} ${w}` : w >= 5 ? w : "";
        part.title = `${c.label}: ${w} of 100 points`;
        edge += w;
        if (i < 3) {
          const handle = U.q(root, `[data-edge="${i}"]`);
          handle.style.left = `${edge}%`;
          handle.setAttribute("aria-valuenow", edge);
          handle.setAttribute("aria-valuetext", `${c.label} ${w}, ${CRITERIA[i + 1].label} ${state.weights[i + 1]}`);
        }
      });
      $("deadline").value = state.deadline;
      $("deadline-out").textContent = `${state.deadline} min`;
      U.qa(root, "[data-mission]").forEach(b => {
        const on = b.dataset.mission === state.mission;
        b.classList.toggle("selected", on);
        b.setAttribute("aria-pressed", String(on));
      });
    };
    const update = () => {
      rows = ROUTES.map((route, r) => evaluate(route, state.beliefs[r], state.weights, state.deadline));
      state.tokens = rows.map(row => {
        const [, delay, incident] = counts(row.p);
        return Array.from({length: N}, (_, i) => (i < incident ? 2 : i < incident + delay ? 1 : 0));
      });
      state.goal = rows.map((row, r) => pile(state.tokens[r], row.u));
      state.goalEu = rows.map(r => r.eu);
      if (!state.spots.length || !alive) {
        state.spots = state.goal.map(list => list.map(p => ({...p})));
        state.eu = [...state.goalEu];
      }
      drawMeasure();
      drawTable();
      drawBoard();
      speak();
      U.qa(root, "[data-who]").forEach(b => {
        const on = b.dataset.who === state.who;
        b.classList.toggle("selected", on);
        b.setAttribute("aria-pressed", String(on));
      });
      $("look").setAttribute("aria-pressed", String(state.feed));
      $("look").textContent = state.feed ? "Seen today's conditions" : "Look first";
      const busy = Boolean(state.drive && !state.verdict);
      ["send", "many", "day", "look"].forEach(b => ($(b).disabled = busy));
      $("scores").setAttribute("aria-label", rows.map(r => `Route ${r.route.id}: expected score ${U.fmt(r.eu, 1)}`).join(". "));
      dirty = true;
      if (!alive) paint();
    };

    /* ---------- sending ---------- */
    const send = () => {
      const r = chosen();
      const rational = rows[r] === best(rows);
      const results = ROUTES.map((_, i) => sample(today(i)));
      const scores = results.map((o, i) => rows[i].u[o].total);
      state.many = null;
      state.verdict = null;
      state.known = ROUTES.map(() => state.feed);
      state.drive = {route: r, kind: results[r], t: 0, k: 0, mood: 0, tilt: 0, long: [3400, 5200, 3600][results[r]], done: () => {
        const good = results[r] === 0;
        const top = scores.indexOf(Math.max(...scores));
        const cause = state.today[r] === 1 ? ` Today: ${ROUTES[r].conditions[1].name}.` : "";
        const back = top !== r && scores[top] > scores[r] + 0.05 ? ` Looking back, ${ROUTES[top].id} would have scored ${U.fmt(scores[top], 1)}, but nobody could know that at the start.` : "";
        const lead = best(rows);
        state.verdict = rational
          ? {title: good ? "Rational, and it went well." : "Rational, but unlucky.", color: X.GOOD, text: good ? `${ROUTES[r].id} scored ${U.fmt(scores[r], 1)}.${back}` : `${ROUTES[r].id} had the best expected score with what the agent knew, so the decision was right. It ended ${results[r] === 2 ? "with an incident" : "with a delay"} and scored ${U.fmt(scores[r], 1)}.${cause}${back}`}
          : {title: good ? "Only lucky, not rational." : "A poor decision that went badly.", color: X.ACT, text: `${ROUTES[r].id} scored ${U.fmt(scores[r], 1)} today, but its expected score was ${U.fmt(rows[r].eu, 1)} and ${lead.route.id} offered ${U.fmt(lead.eu, 1)}.${cause}`};
        state.log.push({route: ROUTES[r].id, cell: `${rational ? 1 : 0}-${good ? 1 : 0}`});
        state.known = [true, true, true];
        update();
      }};
      if (!alive) {
        advance(1e6);
      }
      update();
    };
    const advance = ms => {
      const d = state.drive;
      if (!d || state.verdict) return;
      d.t = Math.min(1, d.t + ms / d.long);
      const go = x => X.ease(U.clamp(x, 0, 1));
      if (d.kind === 0) d.k = d.t < 0.5 ? 2 * d.t * d.t * 0.9 + d.t * 0.1 : 1 - (1 - d.t) * (1 - d.t) * 1.8 - (1 - d.t) * 0.1;
      else if (d.kind === 1) {
        d.k = d.t < 0.62 ? 0.44 * go(d.t / 0.36) : 0.44 + 0.56 * go((d.t - 0.62) / 0.38);
        d.mood = d.t > 0.32 && d.t < 0.68 ? 1 : 0;
      } else {
        d.k = 0.44 * go(d.t / 0.6);
        d.mood = d.t > 0.58 ? 2 : 0;
        d.tilt = X.ease(X.seg(d.t, 0.58, 0.7));
      }
      if (d.k > 0.2) state.known[d.route] = true;
      if (d.t >= 1) d.done();
    };
    const sendMany = () => {
      const runs = ROUTES.map((_, r) => Array.from({length: 500}, () => rows[r].u[sample(today(r))].total));
      state.verdict = null;
      state.drive = null;
      state.many = {runs, n: 0, average: [0, 0, 0]};
      grow(alive ? 1 : 500);
      update();
    };
    const grow = n => {
      const m = state.many;
      m.n = Math.min(500, Math.round(n));
      m.average = m.runs.map(list => list.slice(0, m.n).reduce((a, b) => a + b, 0) / m.n);
      speak();
    };

    /* ---------- pictures ---------- */
    const camera = () => {
      const main = scene.main;
      return engine.camera(look.yaw || look.pitch ? R.fit(engine, {...main, yaw: main.yaw + look.yaw, pitch: U.clamp(main.pitch + look.pitch, 0.35, 1.4)}, scene.box, scene.window, MW / MH) : main, MW / MH);
    };
    const map = X.stage($("map"), MW, MH, ctx => {
      if (!scene || engine.lost) {
        X.text(ctx, "The 3D town needs WebGL 2, which is not available here.", MW / 2, MH / 2 - 12, {size: 17, weight: 700, align: "center"});
        X.text(ctx, "The scores and the board still work.", MW / 2, MH / 2 + 16, {size: 15, align: "center", color: X.SOFT});
        return;
      }
      const cam = camera();
      const s = {time: alive ? performance.now() / 1000 : 1, clock: state.clock, veil: state.veil, today: state.today, tokens: state.tokens, flow: state.flow, chosen: chosen(), drive: state.drive, scan: state.scan};
      const frame = scene.frame(s, cam);
      engine.render({...frame, cam});
      const at = p => {
        const q = cam.project(p);
        return [q[0] * MW, q[1] * MH];
      };
      const tag = (text, [x, y], more) => X.tag(ctx, text, x, y, {W: MW, size: 14, weight: 700, stroke: "#c3cedd", ...more});
      tag("Depot", at([-3.2, 0.95, -0.3]), {size: 13.5});
      tag("Client", at([3.1, 1.0, 0]), {size: 13.5});
      ROUTES.forEach((route, r) => {
        const on = r === s.chosen;
        tag(`${route.id}  ${route.name}`, at(route.tag), on ? {fill: X.BELIEVE, color: "#fff", stroke: null, size: 15} : {size: 15});
        const [x, y] = at([route.spot[0], 0.38, route.spot[1]]);
        if (state.veil[r] > 0.05) X.text(ctx, "?", x, y, {size: 30, weight: 800, align: "center", color: "#6b7b94", alpha: state.veil[r]});
        const seen = X.seg(1 - state.veil[r], 0.6, 1);
        if (seen) tag(route.conditions[state.today[r]].name, at([route.spot[0] + 1.05, 0.5, route.spot[1]]), {alpha: seen, size: 13.5, fill: state.today[r] ? "#fff1d6" : "#e3f3ea", stroke: state.today[r] ? "#d98a00" : "#7fb99a"});
      });
      if (state.drive && state.drive.mood) tag(OUTCOMES[state.drive.mood].label, at(frame.robot).map((v, i) => v - (i ? 34 : 0)), {fill: OUTCOMES[state.drive.mood].color, color: "#fff", stroke: null, size: 15.5});
    });
    const scores = X.stage($("scores"), SW, SH, ctx => {
      const pick = ROUTES.indexOf(best(rows).route);
      rows.forEach((row, r) => {
        const top = r * ROW;
        const base = top + 78;
        if (r === pick) {
          ctx.fillStyle = "#f1effc";
          ctx.fillRect(0, top, SW, ROW);
          ctx.fillStyle = X.BELIEVE;
          ctx.fillRect(0, top, 5, ROW);
        }
        if (r) {
          ctx.fillStyle = "#d5deea";
          ctx.fillRect(0, top, SW, 1.2);
        }
        X.text(ctx, `${row.route.id}  ${row.route.name}`, 16, top + 18, {size: 15.5, weight: 750});
        if (r === pick) X.text(ctx, "best expected score", 16, top + 37, {size: 13, weight: 650, color: X.BELIEVE});
        X.line(ctx, [[scoreX(0), base], [scoreX(100), base]], {color: X.INK, width: 2.6});
        [0, 50, 100].forEach(v => X.line(ctx, [[scoreX(v), base - 4], [scoreX(v), base + 4]], {color: X.INK, width: 2}));
        state.spots[r].forEach((p, i) => {
          const kind = state.tokens[r][i];
          const on = state.hover && state.hover.r === r && state.hover.i === i;
          X.dot(ctx, p.x, base + p.y, on ? 6 : 4.6, OUTCOMES[kind].color, on ? X.INK : null, 2);
        });
        const x = scoreX(state.eu[r]);
        ctx.beginPath();
        ctx.moveTo(x, base + 2);
        ctx.lineTo(x - 8, base + 15);
        ctx.lineTo(x + 8, base + 15);
        ctx.closePath();
        ctx.fillStyle = r === pick ? X.BELIEVE : X.INK;
        ctx.fill();
        const real = state.many ? state.many.average[r] : null;
        const left = real !== null && real > state.eu[r];
        X.text(ctx, U.fmt(state.eu[r], 1), x + (left ? -12 : 12), base + 12, {size: 15.5, weight: 800, align: left ? "right" : "left", color: r === pick ? X.BELIEVE : X.INK});
        if (real !== null) {
          const rx = scoreX(real);
          X.line(ctx, [[rx, base - 12], [rx, base + 8]], {color: "#fff", width: 7});
          X.line(ctx, [[rx, base - 12], [rx, base + 8]], {color: X.SENSE, width: 3.6});
          const gap = Math.abs(rx - x) < 14 ? 14 - Math.abs(rx - x) : 0;
          X.text(ctx, `${U.fmt(real, 1)} real`, rx + (left ? 8 + gap * 0.4 : -8 - gap * 0.4), base + 14, {size: 14, weight: 750, align: left ? "left" : "right", color: X.SENSE});
        }
      });
      const foot = ROW * 3 + 8;
      X.text(ctx, "score 0", 10, foot, {size: 12.5, color: X.SOFT});
      X.text(ctx, "100", SW - 10, foot, {size: 12.5, color: X.SOFT, align: "right"});
      ctx.font = X.font(12.5, 600);
      let x = SW / 2 - (OUTCOMES.reduce((sum, o) => sum + ctx.measureText(o.label).width + 26, 0) - 18) / 2;
      OUTCOMES.forEach(o => {
        X.dot(ctx, x, foot, 4.6, o.color);
        X.text(ctx, o.label, x + 9, foot, {size: 12.5, color: X.INK});
        ctx.font = X.font(12.5, 600);
        x += ctx.measureText(o.label).width + 26;
      });
    });
    function paint() {
      dirty = false;
      if (!alive) {
        state.veil = state.known.map(k => (k ? 0 : 1));
        state.flow = state.drive ? 0 : 1;
      }
      map.paint();
      scores.paint();
    }
    let raf = null;
    let last = performance.now();
    const tick = now => {
      raf = requestAnimationFrame(tick);
      const dt = Math.min(80, now - last);
      const busy = dirty || state.drive || (state.many && state.many.n < 500) || state.scan;
      if (!busy && now - last < 30) return;
      if (engine && busy) engine.pace(now - last);
      last = now;
      state.clock += (dt / 1000) * (state.many && state.many.n < 500 ? 7 : 1);
      advance(dt);
      if (state.many && state.many.n < 500) grow(state.many.n + dt * 0.17 + 1);
      if (state.scan) state.scan = state.scan + dt / 1100 >= 1 ? 0 : state.scan + dt / 1100;
      const k = 1 - Math.exp(-dt / 130);
      let moving = false;
      state.veil = state.veil.map((v, r) => {
        const goal = state.known[r] && !(state.scan && state.scan < 0.35) ? 0 : 1;
        moving = moving || Math.abs(goal - v) > 0.01;
        return X.lerp(v, goal, 1 - Math.exp(-dt / 320));
      });
      state.flow = X.lerp(state.flow, state.drive ? 0 : 1, k);
      state.spots.forEach((list, r) => list.forEach((p, i) => {
        const goal = state.goal[r][i];
        moving = moving || Math.abs(goal.x - p.x) + Math.abs(goal.y - p.y) > 0.3;
        p.x = X.lerp(p.x, goal.x, k);
        p.y = X.lerp(p.y, goal.y, k);
      }));
      state.eu = state.eu.map((v, r) => X.lerp(v, state.goalEu[r], k));
      paint();
      dirty = moving;
    };

    /* ---------- controls ---------- */
    const setMission = key => {
      state.mission = key;
      state.weights = [...MISSIONS[key].weights];
      state.deadline = MISSIONS[key].deadline;
      forget();
    };
    const moveEdge = (i, value) => {
      const before = state.weights.slice(0, i).reduce((a, b) => a + b, 0);
      const pair = state.weights[i] + state.weights[i + 1];
      const w = U.clamp(Math.round((value - before) / 5) * 5, 0, pair);
      if (w === state.weights[i]) return;
      state.weights[i] = w;
      state.weights[i + 1] = pair - w;
      state.mission = null;
      forget();
    };
    const bar = $("bar");
    let grip = null;
    bar.addEventListener("pointerdown", e => {
      const box = bar.getBoundingClientRect();
      const at = ((e.clientX - box.left) / box.width) * 100;
      const edges = [0, 1, 2].map(i => state.weights.slice(0, i + 1).reduce((a, b) => a + b, 0));
      const near = Math.min(...edges.map(v => Math.abs(v - at)));
      const same = [0, 1, 2].filter(i => Math.abs(Math.abs(edges[i] - at) - near) < 0.01);
      grip = e.target.dataset.edge !== undefined && same.length === 1 ? Number(e.target.dataset.edge) : at > edges[same[0]] ? same[same.length - 1] : same[0];
      bar.setPointerCapture(e.pointerId);
    });
    bar.addEventListener("pointermove", e => {
      if (grip === null) return;
      const box = bar.getBoundingClientRect();
      moveEdge(grip, ((e.clientX - box.left) / box.width) * 100);
    });
    ["pointerup", "pointercancel"].forEach(type => bar.addEventListener(type, () => (grip = null)));
    bar.addEventListener("keydown", e => {
      const step = {ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5}[e.key];
      if (!step || e.target.dataset.edge === undefined) return;
      e.preventDefault();
      e.stopPropagation();
      const i = Number(e.target.dataset.edge);
      moveEdge(i, state.weights.slice(0, i + 1).reduce((a, b) => a + b, 0) + step);
    });
    root.addEventListener("input", event => {
      if (event.target === $("deadline")) {
        state.deadline = Number(event.target.value);
        state.mission = null;
        forget();
      }
      const belief = event.target.dataset.belief;
      if (!belief) return;
      const [id, kind] = belief.split(":");
      const r = ROUTES.findIndex(q => q.id === id);
      const b = (state.beliefs[r] = {...state.beliefs[r], [kind]: Number(event.target.value)});
      const other = kind === "delay" ? "incident" : "delay";
      if (b.delay + b.incident > 0.95) b[other] = Math.max(0, 0.95 - b[kind]);
      state.inspect = id;
      forget();
      const again = U.q(root, `[data-belief="${belief}"]`);
      if (again) again.focus();
    });
    root.addEventListener("click", event => {
      const hit = sel => event.target.closest(sel);
      if (hit("[data-mission]")) return setMission(hit("[data-mission]").dataset.mission);
      if (hit("[data-who]")) {
        state.who = hit("[data-who]").dataset.who;
        return forget();
      }
      if (hit("[data-row]") && event.target.tagName !== "INPUT") {
        state.inspect = hit("[data-row]").dataset.row;
        drawTable();
      }
    });
    $("send").addEventListener("click", send);
    $("many").addEventListener("click", sendMany);
    $("day").addEventListener("click", newDay);
    $("look").addEventListener("click", () => {
      state.feed = !state.feed;
      state.known = ROUTES.map(() => state.feed);
      state.scan = state.feed && alive ? 0.001 : 0;
      syncBeliefs();
      forget();
    });
    /* Click an imagined delivery to change what the agent expects from it. */
    const find = e => {
      const box = $("scores").getBoundingClientRect();
      const x = ((e.clientX - box.left) / box.width) * SW;
      const y = ((e.clientY - box.top) / box.height) * SH;
      let hit = null;
      state.spots.forEach((list, r) => list.forEach((p, i) => {
        const d = Math.hypot(p.x - x, r * ROW + 78 + p.y - y);
        if (d < 8 && (!hit || d < hit.d)) hit = {r, i, d};
      }));
      return hit;
    };
    $("scores").addEventListener("pointermove", e => {
      state.hover = find(e);
      $("scores").style.cursor = state.hover ? "pointer" : "default";
      dirty = true;
    });
    $("scores").addEventListener("pointerleave", () => {
      state.hover = null;
      dirty = true;
    });
    $("scores").addEventListener("click", e => {
      const hit = find(e);
      if (!hit || (state.drive && !state.verdict)) return;
      const n = [0, 1, 2].map(kind => state.tokens[hit.r].filter(v => v === kind).length);
      const kind = state.tokens[hit.r][hit.i];
      n[kind] -= 1;
      n[(kind + 1) % 3] += 1;
      state.beliefs[hit.r] = {delay: n[1] / N, incident: n[2] / N};
      state.inspect = ROUTES[hit.r].id;
      forget();
    });
    const top = $("map");
    let grab = null;
    top.addEventListener("pointerdown", e => {
      grab = {x: e.clientX, y: e.clientY, yaw: look.yaw, pitch: look.pitch};
      top.setPointerCapture(e.pointerId);
    });
    top.addEventListener("pointermove", e => {
      if (!grab) return;
      look.yaw = U.clamp(grab.yaw - (e.clientX - grab.x) * 0.005, -0.9, 0.9);
      if (e.pointerType !== "touch") look.pitch = U.clamp(grab.pitch + (e.clientY - grab.y) * 0.004, -0.5, 0.5);
      dirty = true;
      if (!alive) paint();
    });
    ["pointerup", "pointercancel"].forEach(type => top.addEventListener(type, () => (grab = null)));
    top.addEventListener("dblclick", () => {
      look.yaw = look.pitch = 0;
      dirty = true;
      if (!alive) paint();
    });

    newDay();
    if (alive) raf = requestAnimationFrame(tick);
    Ch2._rational = {state, evaluate, best, prior, ROUTES, MISSIONS, rows: () => rows};
    return () => {
      cancelAnimationFrame(raf);
      map.destroy();
      scores.destroy();
      if (engine) engine.destroy();
    };
  };
})();
