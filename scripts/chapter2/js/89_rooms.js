/* Three virtual rooms for the perceive-act loop (2.1), one per agent.
   Each room is a pure function of the computed episode: room.frame(s) places every object for
   (cycle, phase, progress), so stepping back shows exactly what stepping forward showed.
   Only decoration (snow, spinning sensor, hovering) uses the clock. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const R = Ch2.room;
  const {T, S, Rx, Ry, Rz, mul, srgb, linear, PAT} = R;
  const PHASE = [X.SENSE, X.WEIGH, X.ACT, "#4b5a6d"].map(srgb);
  const WHITE = {c: "#f3f5f9", gloss: 0.35};
  const SHELL = {c: "#f6f8fb", gloss: 0.8};
  const DARK = {c: "#20252f", gloss: 0.45};
  const GLASS = {c: "#0c1018", gloss: 0.97};
  const OAK = {c: "#b98a5a", gloss: 0.3};
  const LED = {pat: PAT.glow};
  const FLAT = [[1, 0, 0], [0, 0, 1]];
  const mix = (a, b, t) => a.map((v, i) => X.lerp(v, b[i], t));
  /* Speed up, cruise, slow down. */
  const drive = (x, a = 0.12) => (x < a ? (x * x) / (2 * a * (1 - a)) : x < 1 - a ? (x - a / 2) / (1 - a) : 1 - ((1 - x) * (1 - x)) / (2 * a * (1 - a)));
  const turnTo = (a, b, k) => a + Math.atan2(Math.sin(b - a), Math.cos(b - a)) * k;

  /* Corners of a route become short curves, then the route is cut into even steps. */
  const route = (points, r = 0.3) => {
    const out = [points[0]];
    points.slice(1, -1).forEach((p, i) => {
      const a = points[i];
      const b = points[i + 2];
      const la = Math.hypot(a[0] - p[0], a[1] - p[1]);
      const lb = Math.hypot(b[0] - p[0], b[1] - p[1]);
      const k = Math.min(r, la / 2, lb / 2);
      const from = [0, 1].map(j => p[j] + ((a[j] - p[j]) / la) * k);
      const to = [0, 1].map(j => p[j] + ((b[j] - p[j]) / lb) * k);
      for (let q = 0; q <= 8; q += 1) {
        const t = q / 8;
        out.push([0, 1].map(j => (1 - t) * (1 - t) * from[j] + 2 * t * (1 - t) * p[j] + t * t * to[j]));
      }
    });
    out.push(points[points.length - 1]);
    return Array.from({length: 161}, (_, i) => {
      const e = X.along(out, i / 160);
      return [e.x, e.y];
    });
  };
  const heading = (path, i) => {
    const a = path[Math.max(0, i - 2)];
    const b = path[Math.min(path.length - 1, i + 2)];
    return Math.atan2(b[1] - a[1], b[0] - a[0]);
  };

  /* ---------- shared furniture ---------- */
  const plant = (b, x, z, size, seed = 1) => {
    b.lathe(x, 0, z, [[0, 0], [0.13 * size, 0], [0.17 * size, 0.3 * size], [0.15 * size, 0.3 * size], [0.14 * size, 0.26 * size], [0, 0.26 * size]], {c: "#e7e1d6", gloss: 0.3});
    for (let i = 0; i < 17; i += 1) b.leaf(x, 0.26 * size, z, i * 2.4 + seed, (0.55 + X.hash(i + seed) * 0.55) * size, (0.05 + X.hash(i * 3 + seed) * 0.035) * size, 0.9 + X.hash(i * 7 + seed) * 1.2, {c: ["#4f7a52", "#648f61", "#3f6847"][i % 3], gloss: 0.35});
  };
  const lamp = (b, x, z) => {
    b.disc(x, 0, z, 0.16, 0.03, 0.01, DARK);
    b.tube([x, 0.02, z], [x, 1.35, z], 0.012, DARK);
    b.lathe(x, 1.22, z, [[0.2, 0], [0.13, 0.28], [0.12, 0.28], [0.19, 0.005]], {c: "#fff0d2", emit: 0.55});
  };
  const pillow = (b, x, y, z, w, tilt, c) => b.at(mul(T(x, y, z), Rx(tilt)), q => q.box(0, 0, 0, w, w * 0.86, 0.14, 0.07, {c, pat: PAT.cloth}, 4));
  const books = (b, x, y, z, n, seed) => {
    let left = x;
    for (let i = 0; i < n; i += 1) {
      const w = 0.03 + X.hash(seed + i) * 0.025;
      b.box(left + w / 2, y, z, w * 0.92, 0.17 + X.hash(seed + i * 5) * 0.08, 0.15, 0.004, {c: ["#35486f", "#d9cdb8", "#8fa6a0", "#6b7690", "#efe9dd", "#a9795a"][Math.floor(X.hash(seed + i * 3) * 6)]});
      left += w;
    }
  };

  /* ---------- 1. two-room flat with a robot vacuum ---------- */
  const flat = g => {
    const HOME = [[-1.75, 0.75], [1.45, 0.75]];
    const ROOMS = [{x0: -4.05, x1: -0.06, z0: -1.85, z1: 1.85}, {x0: 0.06, x1: 4.05, z0: -1.85, z1: 1.85}];
    const SWEEP = [
      route([HOME[0], [-0.85, 1.22], [-3.2, 1.22], [-3.2, 0.5], [-0.75, 0.5], [-0.75, -0.2], [-3.1, -0.2], [-2.7, 0.75], HOME[0]]),
      route([HOME[1], [2.35, 1.22], [0.65, 1.22], [0.65, 0.5], [2.35, 0.5], [2.35, -0.2], [0.65, -0.2], [0.75, 0.75], HOME[1]]),
    ];
    const solid = [
      [-2.45, -1.38, 1.95, 0.82], [-0.95, -1.5, 0.42, 0.42], [-3.72, -1.45, 0.36, 0.36], [-3.82, 0.78, 0.34, 0.44],
      [1.75, -1.52, 2.5, 0.62], [3.55, -1.48, 0.8, 0.72], [3.2, 0.62, 0.95, 0.95], [3.2, -0.25, 0.42, 0.42], [2.95, 1.42, 0.42, 0.42],
    ];
    const house = g.mesh(R.shape("flat.house", b => {
      b.floor(-4.1, -1.9, 0, 1.9, 0, {c: "#c9a67c", gloss: 0.42, pat: PAT.wood});
      b.floor(0, -1.9, 4.1, 1.9, 0, {c: "#dde1e4", gloss: 0.5, pat: PAT.tile});
      b.box(0, -0.12, 0, 8.36, 0.115, 4.06, 0.02, WHITE);
      const paint = {c: "#e8ecf2", gloss: 0.08};
      b.wall(-4.18, 0, 1.6, -1.95, 0.1, paint, [[-3.35, 0.8, -1.55, 1.4]]);
      b.box(-2.45, 0.78, -2.02, 1.86, 0.66, 0.01, 0, {c: "#cfe4f6", emit: 0.9});
      b.wall(0, 4.18, 1.6, -1.95, 0.1, {c: "#d3e0dd", gloss: 0.08});
      [-4.13, 4.13].forEach(x => b.box(x, 0, -0.35, 0.1, 1.6, 3.2, 0.005, paint));
      b.box(0, 0, -0.98, 0.1, 1.6, 1.85, 0.005, paint);
      b.box(0, 0, 1.68, 0.1, 1.6, 0.45, 0.005, paint);
      /* window */
      b.box(-2.45, 0.77, -1.94, 1.86, 0.04, 0.17, 0.005, WHITE);
      b.box(-2.45, 1.39, -1.95, 1.86, 0.04, 0.14, 0.005, WHITE);
      [-3.36, -2.45, -1.54].forEach(x => b.box(x, 0.79, -1.95, 0.035, 0.62, 0.12, 0.004, WHITE));
      /* skirting */
      [[-2.05, 3.98], [2.05, 3.98]].forEach(([x, w]) => b.box(x, 0, -1.885, w, 0.09, 0.025, 0.005, WHITE));
      /* living room */
      b.box(-2.45, 0.004, -0.72, 2.3, 0.012, 1.1, 0.006, {c: "#c8d0da", pat: PAT.carpet, gloss: 0});
      const sofa = {c: "#3d5279", pat: PAT.cloth, gloss: 0.05};
      b.box(-2.45, 0.1, -1.38, 1.9, 0.2, 0.8, 0.05, sofa);
      b.box(-2.45, 0.22, -1.68, 1.9, 0.48, 0.2, 0.08, sofa, 4);
      [-3.33, -1.57].forEach(x => b.box(x, 0.14, -1.38, 0.18, 0.38, 0.8, 0.07, sofa, 4));
      [-2.85, -2.05].forEach(x => b.box(x, 0.28, -1.28, 0.78, 0.15, 0.6, 0.06, {c: "#465d88", pat: PAT.cloth, gloss: 0.05}, 4));
      pillow(b, -3.0, 0.42, -1.4, 0.36, -0.3, "#e9dfcc");
      pillow(b, -1.9, 0.42, -1.42, 0.34, -0.3, "#9fb39a");
      [[-3.2, -1.05], [-1.7, -1.05], [-3.2, -1.7], [-1.7, -1.7]].forEach(([x, z]) => b.tube([x, 0, z], [x, 0.12, z], 0.02, OAK));
      b.disc(-0.95, 0.42, -1.5, 0.22, 0.03, 0.01, OAK);
      b.tube([-0.95, 0, -1.5], [-0.95, 0.42, -1.5], 0.02, DARK);
      b.disc(-0.95, 0, -1.5, 0.15, 0.02, 0.008, DARK);
      b.lathe(-0.95, 0.45, -1.5, [[0, 0], [0.07, 0.01], [0.085, 0.08], [0.06, 0.16], [0.02, 0.2]], {c: "#eef0ee", gloss: 0.7});
      b.lathe(-0.95, 0.66, -1.5, [[0.15, 0], [0.1, 0.18], [0.095, 0.18], [0.14, 0.004]], {c: "#fff0d2", emit: 0.5});
      plant(b, -3.72, -1.45, 1.05, 3);
      /* the charging station */
      b.box(-3.84, 0, 0.78, 0.3, 0.46, 0.42, 0.05, SHELL, 4);
      b.box(-3.685, 0.14, 0.78, 0.012, 0.26, 0.3, 0.006, GLASS);
      b.box(-3.62, 0, 0.78, 0.3, 0.025, 0.42, 0.01, DARK);
      b.box(-3.676, 0.35, 0.78, 0.008, 0.016, 0.1, 0.003, {c: "#7fe0d8", emit: 1});
      /* kitchen */
      const front = {c: "#f1f3f5", gloss: 0.35};
      b.box(1.75, 0.08, -1.58, 2.5, 0.66, 0.56, 0.01, front);
      b.box(1.75, 0, -1.62, 2.44, 0.09, 0.5, 0, DARK);
      b.box(1.75, 0.74, -1.57, 2.54, 0.045, 0.62, 0.012, OAK);
      [0.5, 1.125, 1.75, 2.375, 3].forEach(x => b.box(x, 0.1, -1.298, 0.01, 0.62, 0.006, 0, {c: "#aab4c0"}));
      [0.81, 1.44, 2.06, 2.69].forEach(x => b.box(x, 0.63, -1.29, 0.26, 0.014, 0.02, 0.005, DARK));
      b.box(2.35, 0.786, -1.57, 0.62, 0.01, 0.46, 0.005, GLASS);
      [[2.2, -1.67], [2.5, -1.67], [2.2, -1.47], [2.5, -1.47]].forEach(([x, z]) => b.lathe(x, 0.797, z, [[0.075, 0], [0.085, 0.001]], {c: "#8fa0b5", emit: 0.4}));
      b.lathe(2.2, 0.8, -1.67, [[0, 0], [0.085, 0], [0.09, 0.12], [0.084, 0.12], [0.08, 0.02], [0, 0.02]], {c: "#b9c2cd", gloss: 0.85});
      b.tube([1.1, 0.78, -1.74], [1.1, 1.02, -1.74], 0.012, {c: "#b9c2cd", gloss: 0.9});
      b.tube([1.1, 1.02, -1.74], [1.1, 1.0, -1.56], 0.012, {c: "#b9c2cd", gloss: 0.9});
      b.box(1.1, 0.78, -1.54, 0.46, 0.012, 0.32, 0.005, {c: "#98a3b0", gloss: 0.8});
      b.lathe(1.6, 0.785, -1.6, [[0, 0], [0.06, 0], [0.12, 0.06], [0.115, 0.06], [0.06, 0.012], [0, 0.012]], {c: "#e9dfcc", gloss: 0.5});
      [[1.57, -1.6, "#d9a441"], [1.64, -1.62, "#c7b23d"], [1.6, -1.55, "#d98f41"]].forEach(([x, z, c]) => b.ball(x, 0.85, z, 0.042, 0.04, {c, gloss: 0.3}, {seg: 14}));
      b.box(1.75, 1.16, -1.8, 1.9, 0.035, 0.22, 0.008, OAK);
      books(b, 0.95, 1.195, -1.8, 5, 9);
      [1.5, 1.68, 1.86].forEach((x, i) => b.disc(x, 1.195, -1.8, 0.055, 0.13 + i * 0.02, 0.01, {c: ["#e7e1d6", "#8fa6a0", "#35486f"][i], gloss: 0.5}, {seg: 20}));
      b.box(3.55, 0.02, -1.52, 0.74, 1.46, 0.66, 0.03, {c: "#c9d0d8", gloss: 0.75});
      b.box(3.55, 0.94, -1.186, 0.72, 0.012, 0.01, 0, DARK);
      [[0.55, 0.3], [1.03, 0.3]].forEach(([y, h]) => b.box(3.27, y, -1.175, 0.02, h, 0.025, 0.008, DARK));
      b.disc(3.2, 0.68, 0.62, 0.5, 0.035, 0.012, OAK, {seg: 56});
      b.tube([3.2, 0.02, 0.62], [3.2, 0.68, 0.62], 0.035, WHITE);
      b.lathe(3.2, 0, 0.62, [[0, 0], [0.27, 0], [0.26, 0.02], [0.05, 0.06], [0, 0.06]], WHITE);
      [[3.2, -0.25], [2.95, 1.42]].forEach(([x, z]) => {
        b.disc(x, 0.42, z, 0.2, 0.05, 0.02, {c: "#3d5279", pat: PAT.cloth});
        for (let k = 0; k < 4; k += 1) b.tube([x + Math.cos(k * 1.57 + 0.78) * 0.12, 0.42, z + Math.sin(k * 1.57 + 0.78) * 0.12], [x + Math.cos(k * 1.57 + 0.78) * 0.19, 0, z + Math.sin(k * 1.57 + 0.78) * 0.19], 0.014, OAK, 8);
      });
      b.lathe(3.22, 0.715, 0.6, [[0, 0], [0.05, 0], [0.065, 0.09], [0.035, 0.2], [0.045, 0.22], [0.04, 0.22], [0, 0.19]], {c: "#dfe6e6", gloss: 0.7});
      for (let i = 0; i < 7; i += 1) b.leaf(3.22, 0.92, 0.6, i * 0.9, 0.26, 0.03, 1.1, {c: i % 2 ? "#648f61" : "#7d9a6c"});
    }));
    const body = g.mesh(R.shape("flat.body", b => {
      b.disc(0, 0.03, 0, 0.335, 0.05, 0.012, DARK, {seg: 64});
      b.disc(0, 0.058, 0, 0.36, 0.112, 0.034, SHELL, {seg: 72});
      b.lathe(0, 0, 0, [[0.356, 0.076], [0.365, 0.084], [0.365, 0.128], [0.356, 0.136]], GLASS, {seg: 40, from: -0.95, to: 0.95});
      b.lathe(0, 0, 0, [[0.2, 0.1705], [0.262, 0.1725], [0.268, 0.1715]], GLASS, {seg: 64});
      b.disc(0, 0.165, 0, 0.252, 0.008, 0.003, GLASS, {seg: 64});
      b.lathe(0, 0, 0, [[0.266, 0.17], [0.27, 0.1745], [0.288, 0.1745], [0.292, 0.17]], LED, {seg: 64});
      [-0.3, 0.3].forEach(a => b.at(mul(Ry(-a), T(0.366, 0.089, 0)), q => q.box(0, 0, 0, 0.008, 0.034, 0.085, 0.004, LED)));
      b.box(0.17, 0.1735, 0, 0.05, 0.004, 0.018, 0.002, {c: "#8fa0b5", emit: 0.7});
    }));
    const turret = g.mesh(R.shape("flat.turret", b => {
      b.disc(0, 0, 0, 0.098, 0.022, 0.004, DARK, {seg: 40});
      b.disc(0, 0.02, 0, 0.086, 0.026, 0.002, GLASS, {seg: 40});
      b.disc(0, 0.044, 0, 0.1, 0.022, 0.009, SHELL, {seg: 40});
      b.box(0.084, 0.024, 0, 0.008, 0.016, 0.05, 0.003, LED);
      b.box(0.045, 0.0665, 0, 0.05, 0.003, 0.016, 0.001, {c: "#9aa7b8"});
    }));
    const brush = g.mesh(R.shape("flat.brush", b => {
      b.disc(0, 0, 0, 0.03, 0.02, 0.005, DARK, {seg: 16});
      for (let k = 0; k < 3; k += 1) for (let j = -2; j <= 2; j += 1) {
        const a = k * 2.094 + j * 0.06;
        b.tube([Math.cos(a) * 0.02, 0.01, Math.sin(a) * 0.02], [Math.cos(a + j * 0.03) * 0.17, 0.004, Math.sin(a + j * 0.03) * 0.17], 0.0035, {c: "#6b7690"}, 5);
      }
    }));
    const speck = g.mesh(R.shape("flat.speck", b => b.lathe(0, 0, 0, [[0, -0.5], [0.8, -0.3], [1, 0.1], [0.6, 0.5], [0, 0.6]], {c: "#ffffff", gloss: 0}, {seg: 7})));
    const contact = g.contact([-4.1, -1.9, 4.1, 1.9], [...solid.map(r => [...r, 0.5]), [0, -0.98, 0.1, 1.85, 0.4], [0, 1.68, 0.1, 0.45, 0.4], [0, -1.95, 8.4, 0.1, 0.45], [-4.13, -0.35, 0.1, 3.2, 0.45], [4.13, -0.35, 0.1, 3.2, 0.45]]);

    /* dust: where it lies, and when the robot's route reaches it */
    const dust = [0, 1].map(r => Array.from({length: 210}, (_, i) => {
      const h = k => X.hash(i * 3.7 + k * 17.3 + r * 91);
      const x = r ? X.lerp(0.5, 2.55, h(1)) : X.lerp(-3.45, -0.55, h(1));
      const z = X.lerp(-0.45, 1.5, h(2));
      let when = 0;
      let best = 9;
      for (let k = 0; k < SWEEP[r].length; k += 1) {
        const d = Math.hypot(SWEEP[r][k][0] - x, SWEEP[r][k][1] - z);
        if (d < best) [best, when] = [d, k];
        if (d < 0.38) break;
      }
      return {x, z, when: when / 160, size: 0.009 + Math.pow(h(3), 3) * 0.026, color: linear(["#4a4038", "#6f6252", "#3b3f48", "#8a7a62"][Math.floor(h(4) * 4)]), angle: Math.atan2(z - HOME[r][1], x - HOME[r][0]), drop: h(5)};
    }));
    /* What the scanner can reach from each home position: rays stop at walls and furniture. */
    const scan = ROOMS.map((room, r) => Array.from({length: 181}, (_, i) => {
      const a = (i / 180) * Math.PI * 2;
      const [ox, oz] = HOME[r];
      const dx = Math.sin(a);
      const dz = -Math.cos(a);
      let reach = Math.min(dx > 0 ? (room.x1 - ox) / dx : dx < 0 ? (room.x0 - ox) / dx : 9, dz > 0 ? (room.z1 - oz) / dz : dz < 0 ? (room.z0 - oz) / dz : 9);
      solid.forEach(([cx, cz, w, d]) => {
        const tx = [(cx - w / 2 - ox) / dx, (cx + w / 2 - ox) / dx].sort((p, q) => p - q);
        const tz = [(cz - d / 2 - oz) / dz, (cz + d / 2 - oz) / dz].sort((p, q) => p - q);
        const near = Math.max(tx[0], tz[0]);
        if (near > 0 && near < Math.min(tx[1], tz[1])) reach = Math.min(reach, near);
      });
      return {a, reach};
    }));
    const fan = r => {
      const [ox, oz] = HOME[r];
      return scan[r].slice(1).flatMap((ray, i) => {
        const p = scan[r][i];
        const at = (q, k) => [ox + Math.sin(q.a) * q.reach * k, 0.02, oz - Math.cos(q.a) * q.reach * k, q.a / (Math.PI * 2), k, q.reach * k, 0];
        return [...at(p, 0), ...at(p, 1), ...at(ray, 1), ...at(p, 0), ...at(ray, 1), ...at(ray, 0)];
      });
    };
    let moves = [];
    return {
      env: "two rooms",
      agent: "Agent: robot vacuum",
      hero: {at: [-1.7, 0.16, 0.72], yaw: 0.42, pitch: 0.34, dist: 2.7, fov: 0.46},
      main: {yaw: -0.07, pitch: 0.56, dist: 12, fov: 0.36},
      box: [-4.18, -0.12, -2, 4.18, 1.6, 2.03],
      window: [0.015, 0.155, 0.985, 0.985],
      callouts: [
        {kind: 0, text: "Sensor: position", at: [-1.83, 0.24, 0.72], to: [-150, -62]},
        {kind: 0, text: "Sensor: dirt", at: [-1.56, 0.11, 1.05], to: [-210, 22]},
        {kind: 2, text: "Actuator: suction", at: [-1.55, 0.04, 0.98], to: [150, 46]},
        {kind: 2, text: "Actuator: wheels", at: [-1.46, 0.07, 0.6], to: [175, -38]},
      ],
      duration: lap => [1150, 1150, lap.action === "Suck" ? 5400 : /^(Stop|Wait)$/.test(lap.action) ? 800 : 2100, 1150],
      load(run) {
        let angle = 1.02;
        moves = run.laps.map((lap, i) => {
          const at = run.worlds[i].at;
          const to = run.worlds[i + 1].at;
          const path = lap.action === "Suck" ? SWEEP[at] : /^(Stop|Wait)$/.test(lap.action) ? null : route([HOME[at], [X.lerp(HOME[at][0], 0, 0.6), 0.75], HOME[to]]);
          const move = {at, to, path, from: angle, start: path ? heading(path, 0) : angle};
          angle = path ? heading(path, 160) : angle;
          move.end = angle;
          return move;
        });
      },
      pose(s) {
        const move = moves[s.cycle];
        const k = s.phase < 2 ? 0 : s.phase > 2 ? 1 : s.t;
        if (!move.path) return {x: HOME[move.at][0], z: HOME[move.at][1], angle: move.from, along: 0};
        const turning = 0.1;
        if (k < turning) return {x: move.path[0][0], z: move.path[0][1], angle: turnTo(move.from, move.start, X.ease(k / turning)), along: 0};
        const along = drive((k - turning) / (1 - turning), move.path === SWEEP[move.at] ? 0.06 : 0.25);
        const e = X.along(move.path, along);
        return {x: e.x, z: e.y, angle: along >= 1 ? move.end : heading(move.path, Math.round(along * 160)), along};
      },
      frame(s, cam) {
        const pose = this.pose(s);
        const move = moves[s.cycle];
        const sucking = s.lap.action === "Suck";
        const color = PHASE[s.phase];
        const place = mul(T(pose.x, 0, pose.z), Ry(-pose.angle));
        const specks = [];
        [0, 1].forEach(r => {
          const lying = s.phase === 3 ? s.b.dirt[r] : s.a.dirt[r];
          const fresh = s.phase === 3 && s.b.dirt[r] > s.a.dirt[r];
          const here = r === s.a.at;
          const sweeping = sucking && here && s.phase === 2;
          const count = lying === 2 ? 210 : lying === 1 ? 110 : 0;
          const seen = here && s.phase < 2 ? (s.phase === 0 ? 1 : 1 - X.seg(s.t, 0.6, 1)) : 0;
          for (let i = 0; i < count; i += 1) {
            const d = dust[r][i];
            let {x, z, size} = d;
            let y = size * 0.5;
            if (fresh) {
              const fall = X.seg(s.t, d.drop * 0.45, d.drop * 0.45 + 0.5);
              if (!fall) continue;
              y += (1 - fall * fall) * 1.6;
              x += Math.sin(fall * 6 + i) * 0.08 * (1 - fall);
            }
            if (sweeping) {
              if (pose.along >= d.when && pose.along > 0) continue;
              const pull = X.seg(pose.along, d.when - 0.018, d.when);
              x = X.lerp(x, pose.x, pull * pull);
              z = X.lerp(z, pose.z, pull * pull);
              size *= 1 - pull * 0.7;
            }
            const turn = ((d.angle + Math.PI / 2) / (Math.PI * 2) + 1) % 1;
            const lit = seen * (s.phase === 0 ? X.seg(s.t * 1.2 - turn, 0, 0.06) : 1);
            const c = mix(d.color, linear("#12b5bd"), lit);
            specks.push(x, y, z, size * (1 + lit * 0.3 + (1 - s.hero) * 0.35), c[0], c[1], c[2], lit * 0.9);
          }
        });
        const spin = s.time * 5;
        const turning = s.phase === 2 && !/^(Stop|Wait)$/.test(s.lap.action) ? s.time * 16 : 0.4;
        const asleep = /^(Stop|Wait)$/.test(s.lap.action) && s.phase >= 2;
        const led = asleep ? mix(color, [0.6, 0.66, 0.74], 0.7) : mix(color, [1, 1, 1], 0.12);
        const items = [
          {mesh: house},
          {mesh: body, m: place, glow: led},
          {mesh: turret, m: mul(place, T(-0.09, 0.172, 0), Ry(-spin)), glow: led},
          {mesh: brush, m: mul(place, T(0.23, 0.022, 0.25), Ry(-turning))},
        ];
        if (specks.length) items.push({mesh: speck, inst: new Float32Array(specks), shadow: false});
        const effects = [];
        if (s.phase < 2 && s.hero < 1) effects.push({mode: 1, data: fan(s.a.at), colors: [PHASE[0]], p: [s.phase === 0 ? s.t * 1.2 : 1.2 + s.t, (s.phase === 0 ? 1 : 1 - X.seg(s.t, 0, 0.5)) * (1 - s.hero), 0, 0]});
        if (s.phase >= 2 && move.path) effects.push({mode: 2, data: R.ribbon(move.path, 0.016, sucking ? 0.66 : 0.1), colors: [sucking ? [1, 1, 1] : PHASE[2]], p: [pose.along, (sucking ? 0.26 : 0.6) * (s.phase === 3 ? 1 - X.seg(s.t, 0.2, 1) : 1), 0, 0]});
        if (s.phase === 3 && sucking) effects.push({mode: 5, data: R.band([HOME[s.a.at][0], 0.02, HOME[s.a.at][1]], ...FLAT, 0, 1.7), colors: [[1, 1, 1]], p: [-s.t * 1.1, 0.75 * Math.sin(s.t * Math.PI), 0, 0]});
        effects.push({mode: 0, data: R.band([pose.x, 0.024, pose.z], [cam.right[0], 0, cam.right[2]], [cam.right[2], 0, -cam.right[0]], 0.45, 0.53), colors: PHASE, p: [s.phase + Math.max(0.02, s.t), 1 - s.hero, 0, 0]});
        const dusty = s.phase === 3 && s.b.dirt[0] > s.a.dirt[0];
        return {items, effects, contact, anchor: [pose.x, 0.3, pose.z], note: dusty && s.t > 0.08 ? {text: "New dust", at: [-2, 0.75, 0.5]} : null, light: {sun: [-0.5, 1, 0.42], sunColor: [0.98, 0.92, 0.82], sky: [0.47, 0.5, 0.56], bounce: [0.47, 0.46, 0.45], bg: srgb("#eef2f8"), centre: [0, 0.4, 0], reach: 4.9, lamp: [-0.95, 0.8, -1.4], lampColor: [0.4, 0.28, 0.13]}};
      },
      labels(ctx, at, s, alpha) {
        [0, 1].forEach(r => {
          const now = s.phase === 3 && s.t > 0.5 ? s.b : s.a;
          const dirty = now.dirt[r] > 0 && !(s.phase >= 2 && s.lap.action === "Suck" && s.a.at === r && (s.phase === 3 || s.t > 0.95));
          const [x, y] = at([r ? 2.05 : -2.05, 1.6, -1.95]);
          X.tag(ctx, `Room ${"AB"[r]}: ${dirty ? "dusty" : "clean"}`, x, y + 2, {size: 15.5, weight: 700, alpha, stroke: dirty ? "#a08a6b" : "#8fb8a2", color: dirty ? "#5f4a2c" : "#155c3d"});
        });
      },
    };
  };

  /* ---------- 2. winter living room with a smart thermostat ---------- */
  const lounge = g => {
    const DIAL = [0.95, 1.42, -1.585];
    const WIRE = [[0.95, 0.96, -1.6], [0.95, 0.3, -1.6], [-0.42, 0.3, -1.6]];
    const COLD = linear("#6ea6dc");
    const WARM = linear("#f0873a");
    const house = g.mesh(R.shape("lounge.house", b => {
      b.floor(-3.4, -1.7, 3.4, 1.7, 0, {c: "#c49a6c", gloss: 0.4, pat: PAT.wood});
      b.box(0, -0.12, 0, 7, 0.115, 3.66, 0.02, WHITE);
      const paint = {c: "#e6e9ee", gloss: 0.08};
      b.wall(-3.48, 3.48, 2.3, -1.75, 0.12, paint, [[-2.45, 0.92, -0.35, 2.0]]);
      [-3.44, 3.44].forEach(x => b.box(x, 0, -0.32, 0.1, 2.3, 2.95, 0.005, paint));
      b.box(0, 0, -1.68, 6.8, 0.09, 0.025, 0.005, WHITE);
      /* window */
      b.box(-1.4, 0.88, -1.7, 2.24, 0.05, 0.26, 0.01, WHITE);
      b.box(-1.4, 1.98, -1.75, 2.18, 0.06, 0.16, 0.005, WHITE);
      [-2.45, -1.4, -0.35].forEach(x => b.box(x, 0.92, -1.75, 0.05, 1.08, 0.14, 0.005, WHITE));
      [[-2.72, 0.42], [-0.08, 0.42]].forEach(([x, w]) => {
        for (let i = 0; i < 6; i += 1) b.box(x - w / 2 + (i + 0.5) * (w / 6), 0.5, -1.6 + (i % 2) * 0.025, w / 6 + 0.012, 1.64, 0.05, 0.024, {c: "#b9c6d6", pat: PAT.cloth, gloss: 0}, 3);
      });
      b.tube([-3.05, 2.15, -1.58], [0.25, 2.15, -1.58], 0.016, DARK);
      /* the wire from the thermostat to the heater */
      WIRE.slice(1).forEach((p, i) => b.tube(WIRE[i], p, 0.018, {c: "#c3cbd6", gloss: 0.4}));
      b.ball(...WIRE[1], 0.02, 0.02, {c: "#c3cbd6"}, {seg: 10});
      b.disc(-2.45, 0.1, -1.56, 0.02, 0.16, 0.005, DARK, {seg: 12});
      /* thermostat housing */
      b.at(mul(T(DIAL[0], DIAL[1], -1.69), Rx(Math.PI / 2)), q => q.disc(0, 0, 0, 0.43, 0.085, 0.03, {c: "#dfe4ea", gloss: 0.92}, {seg: 72}));
      /* furniture */
      b.box(0.25, 0.004, 0.25, 3.1, 0.014, 1.8, 0.007, {c: "#cfd6df", pat: PAT.carpet, gloss: 0});
      const chair = {c: "#3d5279", pat: PAT.cloth, gloss: 0.05};
      b.at(mul(T(2.0, 0, -0.45), Ry(-0.6)), q => {
        q.box(0, 0.14, 0, 0.86, 0.2, 0.78, 0.07, chair, 4);
        q.box(0, 0.2, -0.33, 0.86, 0.66, 0.2, 0.09, chair, 4);
        [-0.38, 0.38].forEach(x => q.box(x, 0.16, 0.02, 0.16, 0.42, 0.74, 0.07, chair, 4));
        q.box(0, 0.32, 0.06, 0.6, 0.14, 0.6, 0.06, {c: "#4a628f", pat: PAT.cloth}, 4);
        pillow(q, 0, 0.44, -0.16, 0.36, -0.32, "#e9dfcc");
        [[-0.34, -0.3], [0.34, -0.3], [-0.34, 0.3], [0.34, 0.3]].forEach(([x, z]) => q.tube([x, 0.16, z], [x * 1.08, 0, z * 1.08], 0.018, OAK));
      });
      lamp(b, 2.85, -1.2);
      b.disc(0.35, 0.34, 0.25, 0.46, 0.04, 0.014, OAK, {seg: 56});
      [0, 2.1, 4.2].forEach(a => b.tube([0.35 + Math.cos(a) * 0.28, 0.35, 0.25 + Math.sin(a) * 0.28], [0.35 + Math.cos(a) * 0.36, 0, 0.25 + Math.sin(a) * 0.36], 0.018, OAK));
      b.lathe(0.5, 0.38, 0.3, [[0, 0], [0.045, 0], [0.05, 0.09], [0.044, 0.09], [0.04, 0.015], [0, 0.015]], {c: "#f3f5f9", gloss: 0.7}, {seg: 24});
      b.at(mul(T(0.2, 0.38, 0.18), Ry(0.4)), q => {
        q.box(0, 0, 0, 0.26, 0.03, 0.19, 0.005, {c: "#35486f"});
        q.box(0.01, 0.03, 0.01, 0.23, 0.025, 0.17, 0.005, {c: "#d9cdb8"});
      });
      b.box(-2.95, 0, 0.1, 0.36, 0.62, 1.3, 0.02, OAK);
      [0.08, 0.35].forEach(y => b.box(-2.77, y, 0.1, 0.01, 0.23, 1.22, 0.004, {c: "#a87a4c"}));
      b.at(mul(T(-2.95, 0.62, 0.45), Ry(Math.PI / 2)), q => books(q, -0.2, 0, 0, 8, 21));
      b.lathe(-2.95, 0.62, -0.25, [[0, 0], [0.07, 0], [0.1, 0.1], [0.05, 0.26], [0.06, 0.28], [0.05, 0.28], [0, 0.24]], {c: "#8fa6a0", gloss: 0.6});
      plant(b, 1.95, -1.4, 0.95, 5);
    }));
    const heater = g.mesh(R.shape("lounge.heater", b => {
      for (let i = 0; i < 14; i += 1) b.box(-2.2 + i * 0.123, 0.16, -1.56, 0.1, 0.62, 0.12, 0.035, {c: "#ffffff", gloss: 0.4}, 3);
      [0.2, 0.68].forEach(y => b.box(-1.4, y, -1.56, 1.66, 0.05, 0.07, 0.02, {c: "#ffffff", gloss: 0.4}));
      b.box(-0.47, 0.26, -1.56, 0.1, 0.1, 0.1, 0.03, {c: "#e4e8ee", gloss: 0.6}, 3);
    }));
    const outside = g.mesh(R.shape("lounge.outside", b => {
      [[-4.3, -3.6, 1.5], [-3.1, -4.4, 2.1], [-2.2, -3.2, 1.15], [-1.1, -4.0, 1.75], [-0.2, -3.3, 1.2], [1.0, -4.6, 2.2], [2.3, -3.5, 1.5], [3.9, -4.1, 2.0], [5.0, -2.8, 1.3], [-5.3, -2.3, 1.2], [4.9, 0.6, 0.85], [-4.9, 0.5, 0.95]].forEach(([x, z, h], i) => {
        b.tube([x, -0.12, z], [x, h * 0.3, z], 0.05 * h, {c: "#6d5037"}, 8);
        [0, 1, 2].forEach(k => {
          const w = h * (0.36 - k * 0.09);
          const y = h * (0.16 + k * 0.25);
          b.lathe(x, y, z, [[0, 0.02], [w, 0], [w * 0.55, h * 0.17]], {c: ["#4d7563", "#456c5e", "#587f6b"][i % 3], gloss: 0.05}, {seg: 12});
          b.lathe(x, y, z, [[w * 0.56, h * 0.168], [w * 0.3, h * 0.27], [0, h * 0.4]], {c: "#f5f9ff", gloss: 0.1}, {seg: 12});
        });
      });
    }));
    const dial = g.mesh(R.shape("lounge.dial", b => b.dial(0.385)));
    const screen = g.display(512, 512, (ctx, text, on, t) => {
      ctx.fillStyle = "#dfe4ea";
      ctx.fillRect(0, 0, 512, 512);
      X.dot(ctx, 256, 256, 252, "#0d131f");
      const angle = v => Math.PI * (0.75 + (1.5 * (U.clamp(v, 15, 25) - 15)) / 10);
      ctx.lineCap = "round";
      for (let i = 0; i <= 50; i += 1) {
        const a = angle(15 + i / 5);
        const past = t !== null && 15 + i / 5 <= t;
        ctx.strokeStyle = past ? `hsl(${X.lerp(205, 22, i / 50)} 85% 62%)` : "#3a465c";
        ctx.lineWidth = 7;
        ctx.beginPath();
        ctx.moveTo(256 + Math.cos(a) * 196, 256 + Math.sin(a) * 196);
        ctx.lineTo(256 + Math.cos(a) * 224, 256 + Math.sin(a) * 224);
        ctx.stroke();
      }
      const aim = angle(20);
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = 11;
      ctx.beginPath();
      ctx.moveTo(256 + Math.cos(aim) * 182, 256 + Math.sin(aim) * 182);
      ctx.lineTo(256 + Math.cos(aim) * 234, 256 + Math.sin(aim) * 234);
      ctx.stroke();
      const face = getComputedStyle(document.body).fontFamily;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillStyle = "#fff";
      ctx.font = `750 158px ${face}`;
      ctx.fillText(text, 262, 262);
      ctx.font = `650 46px ${face}`;
      ctx.fillStyle = "#b9c6da";
      ctx.fillText("aim 20°", 256, 136);
      ctx.fillStyle = on === null ? "#7d8aa1" : on ? "#ffab6b" : "#8fc2f2";
      ctx.font = `700 48px ${face}`;
      ctx.fillText(on === null ? "" : on ? "Heater on" : "Heater off", 256, 378);
    });
    const ball = g.mesh(R.shape("lounge.ball", b => b.lathe(0, 0, 0, [[0, -1], [0.7, -0.7], [1, 0], [0.7, 0.7], [0, 1]], {c: "#ffffff", gloss: 0}, {seg: 8})));
    const contact = g.contact([-3.4, -1.7, 3.4, 1.7], [[2, -0.45, 1, 0.9, 0.5], [2.85, -1.2, 0.3, 0.3, 0.4], [0.35, 0.25, 0.5, 0.5, 0.22], [-2.95, 0.1, 0.36, 1.3, 0.5], [1.95, -1.4, 0.3, 0.3, 0.45], [-1.4, -1.56, 1.7, 0.14, 0.35], [0, -1.75, 7, 0.1, 0.45], [-3.44, -0.32, 0.1, 2.95, 0.45], [3.44, -0.32, 0.1, 2.95, 0.45]]);
    const flakes = Array.from({length: 420}, (_, i) => ({x: X.lerp(-7.5, 7.5, X.hash(i)), z: X.lerp(-6, 2.6, X.hash(i + 500)), y: X.hash(i + 900), v: 0.75 + X.hash(i + 77) * 0.5, r: 0.014 + X.hash(i + 33) * 0.016})).filter(f => Math.abs(f.x) > 3.65 || f.z < -2);
    const air = Array.from({length: 150}, (_, i) => ({off: X.hash(i + 5), lane: X.hash(i + 60), z: X.hash(i + 120), r: 0.6 + X.hash(i + 210) * 0.8}));
    const LOOP = X.smooth([[0, 0.85], [0.02, 1.5], [0.12, 2.0], [0.5, 2.12], [0.88, 1.85], [1, 1.15], [0.93, 0.5], [0.55, 0.24], [0.15, 0.22], [0.03, 0.45], [0, 0.85]], 6);
    let flow = 0;
    let last = 0;
    return {
      env: "room air, with winter outside",
      agent: "Agent: smart thermostat",
      hero: {at: [0.35, 1.06, -1.6], yaw: 0.24, pitch: 0.12, dist: 4.5, fov: 0.46},
      main: {yaw: 0.1, pitch: 0.4, dist: 10, fov: 0.36},
      box: [-3.5, -0.12, -1.8, 3.5, 2.3, 1.83],
      window: [0.01, 0.13, 0.79, 0.985],
      callouts: [
        {kind: 0, text: "Sensor: thermometer", at: [1.3, 1.58, -1.58], to: [160, -34]},
        {kind: 2, text: "Actuator: heater switch", at: [-0.45, 0.34, -1.5], to: [190, 26]},
      ],
      duration: () => [1000, 1000, 1100, 1400],
      load() {},
      frame(s, cam) {
        const k = s.phase === 3 ? X.ease(s.t) : 0;
        const t = X.lerp(s.a.t, s.b.t, k);
        const heat = X.lerp(s.a.heat, s.b.heat, k);
        const warm = U.clamp((t - 16) / 6.5, 0, 1);
        flow += U.clamp(s.time - last, 0, 0.1) * (0.025 + heat * 0.11);
        last = s.time;
        const sensed = s.phase > 0 || s.t > 0.7;
        const before = s.laps[s.cycle - 1];
        const reading = sensed ? s.lap.percept : before ? before.percept : null;
        const said = s.phase >= 2 ? s.lap.action : before ? before.action : null;
        const on = said === null ? null : said === "Heater on";
        const value = reading === null ? null : parseFloat(reading);
        const tex = screen.show(`${reading}|${on}`, value === null ? "--" : `${U.fmt(value, 1)}°`, on, value);
        const snow = flakes.flatMap(f => [f.x + Math.sin(s.time * 0.7 + f.y * 20) * 0.12, 3.4 - ((f.y * 3.5 + s.time * f.v * 0.55) % 3.5), f.z, f.r, 1, 1, 1, 0.85]);
        const puffs = air.flatMap(p => {
          const q = (p.off + flow) % 1;
          const [u, y] = LOOP[Math.min(LOOP.length - 1, Math.floor(q * (LOOP.length - 1)))];
          const [u2, y2] = LOOP[Math.min(LOOP.length - 1, Math.floor(q * (LOOP.length - 1)) + 1)];
          const f = (q * (LOOP.length - 1)) % 1;
          const x = X.lerp(X.lerp(-2.2, -0.6, p.lane), X.lerp(1.2, 2.9, p.lane), X.lerp(u, u2, f));
          const c = mix(COLD, WARM, U.clamp(warm * 0.85 + heat * (1 - q) * 0.55 - q * 0.2, 0, 1));
          return [x, X.lerp(y, y2, f) + (p.lane - 0.5) * 0.12, X.lerp(-1.45, -0.2 + 1.3 * Math.sin(q * Math.PI), p.z), p.r * (0.012 + heat * 0.012 + warm * 0.004) * (1 - s.hero * 0.55), c[0], c[1], c[2], 0.85];
        });
        const iron = mix(linear("#e9edf2"), linear("#ee4a12"), 1 - Math.pow(1 - heat, 2.2));
        const items = [
          {mesh: house},
          {mesh: outside},
          {mesh: heater, inst: new Float32Array([0, 0, 0, 1, ...iron, heat * 0.55])},
          {mesh: dial, m: T(...DIAL), tex, shadow: false},
          {mesh: ball, inst: new Float32Array(snow), shadow: false},
          {mesh: ball, inst: new Float32Array(puffs), shadow: false},
        ];
        const face = [DIAL[0], DIAL[1], DIAL[2] + 0.012];
        const effects = [];
        if (heat > 0.03) effects.push({mode: 4, data: R.glow([-1.4, 0.5, -1.4], cam, 1.25), colors: [srgb("#ff8a45")], p: [0, heat * 0.42, 0, 0]});
        if (s.phase === 0 && s.hero < 1) effects.push({mode: 5, data: R.band(face, [1, 0, 0], [0, 1, 0], 0, 1.35), colors: [PHASE[0]], p: [s.t * 2.4, 0.75 * Math.sin(Math.min(1, s.t * 1.1) * Math.PI) * (1 - s.hero), 0, 0]});
        if (s.phase === 2) effects.push({mode: 3, data: R.beam([...route([[0, 0], [1, 0]]).slice(0, 2).map((_, i) => [0.95, 0.98 - i * 0.02, -1.56]), [0.95, 0.3, -1.56], [0.9, 0.3, -1.56], [-0.42, 0.3, -1.52]], cam, 0.13, 0.4), colors: [PHASE[2]], p: [s.t * 5, 1 - X.seg(s.t, 0.88, 1) * 0.6, X.seg(s.t, 0, 0.75), 0]});
        effects.push({mode: 0, data: R.band(face, [1, 0, 0], [0, 1, 0], 0.46, 0.54), colors: PHASE, p: [s.phase + Math.max(0.02, s.t), 1 - s.hero, 0, 0]});
        return {items, effects, contact, anchor: [DIAL[0], 1.96, DIAL[2]], light: {sun: [-0.42, 0.9, 0.62], sunColor: mix([0.66, 0.74, 0.88], [0.95, 0.82, 0.64], warm), sky: mix([0.38, 0.46, 0.6], [0.52, 0.46, 0.41], warm), bounce: mix([0.32, 0.37, 0.47], [0.47, 0.38, 0.3], warm), bg: srgb("#dfe9f4"), centre: [0, 0.6, -0.4], reach: 5.4, lamp: [-1.4, 0.5, -1.1], lampColor: [2.2 * heat, 0.8 * heat, 0.22 * heat]}, t};
      },
      /* The true temperature, which only we can see all at once. */
      labels(ctx, at, s, alpha, frame) {
        const [x, y, w, h] = [784, 52, 204, 124];
        ctx.save();
        ctx.globalAlpha *= alpha;
        X.rr(ctx, x, y, w, h, 10);
        ctx.fillStyle = "#fff";
        ctx.fill();
        ctx.strokeStyle = "#c3cedd";
        ctx.lineWidth = 1.5;
        ctx.stroke();
        X.text(ctx, "Real temperature", x + 12, y + 18, {size: 13.5, weight: 700, color: X.SOFT});
        X.text(ctx, `${U.fmt(frame.t, 1)}°`, x + w - 12, y + 18, {size: 17, weight: 800, align: "right"});
        const px = i => x + 14 + (i / s.laps.length) * (w - 84);
        const py = v => y + h - 10 - ((v - 16) / 7) * (h - 44);
        X.line(ctx, [[px(0), py(20)], [px(s.laps.length), py(20)]], {color: "#8b9bb4", width: 1.6, dash: [5, 4]});
        X.text(ctx, "aim 20°", x + w - 8, py(20), {size: 12, align: "right", color: X.SOFT});
        const line = s.worlds.slice(0, s.cycle + 1).map((q, i) => [px(i), py(q.t)]);
        if (s.phase === 3) line.push([px(s.cycle + X.ease(s.t)), py(frame.t)]);
        X.line(ctx, line, {color: "#d8612c", width: 3});
        X.dot(ctx, ...line[line.length - 1], 4.5, "#d8612c", "#fff", 2);
        ctx.restore();
      },
    };
  };

  /* ---------- 3. test lab with a software agent ---------- */
  const lab = g => {
    const HOME = [-0.62, 0.86, 0.62];
    const PR = [-2.55, 1.42, -1.5];
    const DESK = [2.82, 0.98, 0.1];
    const spot = t => [0.5 + ((t % 10) - 4.5) * 0.335, 1.92 - Math.floor(t / 10) * 0.335, -1.55];
    const house = g.mesh(R.shape("lab.house", b => {
      b.floor(-3.7, -1.7, 3.7, 1.7, 0, {c: "#cdd4de", gloss: 0.62});
      b.box(0, -0.12, 0, 7.6, 0.115, 3.66, 0.02, WHITE);
      const paint = {c: "#dfe5ee", gloss: 0.08};
      b.box(0, 0, -1.75, 7.56, 2.35, 0.12, 0.005, paint);
      [-3.74, 3.74].forEach(x => b.box(x, 0, -0.32, 0.1, 2.35, 2.95, 0.005, paint));
      b.box(0, 0, -1.68, 7.4, 0.07, 0.02, 0.004, WHITE);
      /* test wall */
      b.box(0.5, 0.68, -1.645, 3.66, 1.5, 0.09, 0.05, {c: "#1b2740", gloss: 0.6}, 4);
      /* pull-request screen */
      b.box(-2.55, 0.8, -1.63, 1.86, 1.26, 0.08, 0.04, {c: "#1b2740", gloss: 0.7}, 4);
      /* light strip */
      b.box(0, 2.28, -1.66, 7.2, 0.03, 0.05, 0.01, {c: "#ffffff", emit: 1});
      /* round mat where the agent waits */
      b.disc(HOME[0], 0.002, HOME[2], 0.72, 0.01, 0.004, {c: "#b7c1cf", pat: PAT.carpet, gloss: 0}, {seg: 64});
      /* build server */
      b.box(3.3, 0, -1.35, 0.62, 1.62, 0.6, 0.02, {c: "#27324a", gloss: 0.6});
      for (let i = 0; i < 8; i += 1) {
        b.box(3.3, 0.1 + i * 0.18, -1.045, 0.54, 0.14, 0.02, 0.006, {c: "#161e2e", gloss: 0.8});
        for (let k = 0; k < 3; k += 1) b.box(3.1 + k * 0.05, 0.16 + i * 0.18, -1.03, 0.022, 0.014, 0.01, 0.003, {c: ["#57d39b", "#6fb6ff", "#57d39b"][(i + k) % 3], emit: 1});
        b.box(3.42, 0.16 + i * 0.18, -1.03, 0.2, 0.012, 0.008, 0.002, {c: "#4c5d80"});
      }
      /* developer's desk, seen from the side */
      b.box(2.85, 0.7, 0.1, 0.78, 0.045, 1.5, 0.015, OAK);
      [[2.55, -0.56], [3.15, -0.56], [2.55, 0.76], [3.15, 0.76]].forEach(([x, z]) => b.tube([x, 0, z], [x, 0.7, z], 0.02, DARK));
      b.at(mul(T(2.9, 0.745, 0.1), Ry(-Math.PI / 2 + 0.25)), q => {
        q.box(0, 0, 0.02, 0.46, 0.02, 0.32, 0.008, {c: "#aeb8c6", gloss: 0.8});
        q.box(0, 0.021, 0.0, 0.4, 0.003, 0.16, 0.001, {c: "#2b3448"});
        q.at(mul(T(0, 0.02, -0.14), Rx(-0.28)), r => {
          r.box(0, 0, 0, 0.46, 0.31, 0.014, 0.006, {c: "#aeb8c6", gloss: 0.8});
          r.box(0, 0.015, 0.008, 0.43, 0.28, 0.004, 0.001, {c: "#e8f1ff", emit: 0.9});
          for (let i = 0; i < 6; i += 1) r.box(-0.17 + X.hash(i) * 0.04 + (0.08 + X.hash(i + 4) * 0.1), 0.06 + i * 0.036, 0.011, 0.14 + X.hash(i + 9) * 0.12, 0.013, 0.002, 0, {c: ["#35486f", "#6d82b5", "#35486f"][i % 3], emit: 1});
        });
      });
      b.lathe(2.75, 0.745, 0.58, [[0, 0], [0.042, 0], [0.046, 0.085], [0.04, 0.085], [0.036, 0.012], [0, 0.012]], {c: "#f3f5f9", gloss: 0.7}, {seg: 22});
      b.at(T(3.0, 0.745, -0.42), q => books(q, -0.12, 0, 0, 6, 44));
      /* chair */
      b.disc(2.12, 0.44, 0.15, 0.24, 0.07, 0.03, {c: "#3d5279", pat: PAT.cloth});
      b.at(mul(T(2.12, 0, 0.15), Ry(Math.PI / 2 + 0.2)), q => q.box(0, 0.56, -0.24, 0.4, 0.42, 0.06, 0.03, {c: "#3d5279", pat: PAT.cloth}, 4));
      b.tube([2.12, 0.1, 0.15], [2.12, 0.45, 0.15], 0.025, DARK);
      for (let i = 0; i < 5; i += 1) b.tube([2.12, 0.1, 0.15], [2.12 + Math.cos(i * 1.257) * 0.24, 0.03, 0.15 + Math.sin(i * 1.257) * 0.24], 0.016, DARK, 8);
      plant(b, -3.3, 0.35, 0.95, 8);
      b.box(-3.3, 0, 1.05, 0.5, 0.34, 0.5, 0.05, {c: "#8fa6a0", pat: PAT.cloth}, 4);
    }));
    const bot = g.mesh(R.shape("lab.bot", b => {
      b.ball(0, 0, 0, 0.29, 0.31, SHELL, {seg: 56});
      const arc = Array.from({length: 9}, (_, i) => {
        const a = X.lerp(-0.34, 0.62, i / 8);
        return [Math.cos(a) * 0.296, Math.sin(a) * 0.317];
      });
      b.lathe(0, 0, 0, arc, GLASS, {seg: 44, from: -0.98, to: 0.98});
      [-1, 1].forEach(side => b.at(mul(T(0, 0.02, side * 0.275), Rx((side * Math.PI) / 2)), q => {
        q.disc(0, 0, 0, 0.1, 0.045, 0.014, {c: "#d4dbe5", gloss: 0.8}, {seg: 32});
        q.lathe(0, 0.046, 0, [[0.05, 0], [0.052, 0.003], [0.066, 0.003], [0.068, 0]], LED, {seg: 32});
      }));
      b.lathe(0, -0.315, 0, [[0.05, 0], [0.09, 0.0], [0.13, 0.04], [0.12, 0.045]], DARK, {seg: 32});
      b.lathe(0, -0.31, 0, [[0.02, -0.006], [0.07, -0.006]], LED, {seg: 24});
      /* the back, which we see while it works: seam, light ring and cooling slots */
      b.lathe(0, 0, 0, [[0.2755, -0.1], [0.279, -0.098], [0.279, -0.09], [0.2785, -0.088]], {c: "#aeb9c8", gloss: 0.4}, {seg: 48, from: 1.05, to: Math.PI * 2 - 1.05});
      b.at(mul(T(-0.268, 0.06, 0), Rz(Math.PI / 2 - 0.2)), q => {
        q.disc(0, 0.0, 0, 0.12, 0.022, 0.008, {c: "#d4dbe5", gloss: 0.8}, {seg: 40});
        q.lathe(0, 0.0225, 0, [[0.074, 0], [0.076, 0.004], [0.1, 0.004], [0.102, 0]], LED, {seg: 40});
        q.disc(0, 0.016, 0, 0.066, 0.01, 0.004, GLASS, {seg: 32});
      });
    }));
    const eyes = g.mesh(R.shape("lab.eyes", b => [-0.33, 0.33].forEach(a => b.at(mul(Ry(-a), T(0.297, -0.045, 0)), q => q.box(0, 0, 0, 0.014, 0.1, 0.05, 0.007, LED, 3)))));
    const hand = g.mesh(R.shape("lab.hand", b => b.ball(0, 0, 0, 0.055, 0.085, SHELL, {seg: 22})));
    const tile = g.mesh(R.shape("lab.tile", b => b.box(0, -0.14, 0, 0.28, 0.28, 0.07, 0.03, {c: "#ffffff", gloss: 0.5}, 3)));
    const parcel = g.mesh(R.shape("lab.parcel", b => {
      b.box(0, -0.09, 0, 0.18, 0.18, 0.18, 0.03, {c: "#f6f8fb", gloss: 0.6}, 3);
      b.box(0, -0.092, 0, 0.05, 0.184, 0.184, 0.01, {c: "#35486f"});
    }));
    const board = g.mesh(R.shape("lab.board", b => b.screen(0, -0.57, 0, 1.74, 1.14)));
    const page = g.display(870, 570, (ctx, d) => {
      const face = getComputedStyle(document.body).fontFamily;
      const text = (v, x, y, size, color, weight = 700, align = "left") => {
        ctx.font = `${weight} ${size}px ${face}`;
        ctx.textAlign = align;
        ctx.textBaseline = "middle";
        ctx.fillStyle = color;
        ctx.fillText(v, x, y);
      };
      ctx.fillStyle = "#f7f9fc";
      ctx.fillRect(0, 0, 870, 570);
      ctx.fillStyle = "#1c2b4b";
      ctx.fillRect(0, 0, 870, 112);
      text("Pull request", 40, 58, 58, "#fff", 750);
      text(`Version ${d.version + 1}`, 830, 58, 46, "#c9d6ee", 650, "right");
      const bad = d.note.includes("failing");
      const good = d.note === "Passing" || d.note === "Ready for review";
      X.rr(ctx, 40, 152, 790, 124, 22);
      ctx.fillStyle = bad ? "#fde6ea" : good ? "#dff4e9" : "#e6ecf6";
      ctx.fill();
      X.dot(ctx, 104, 214, 34, bad ? "#d23c50" : good ? "#1d8a5b" : "#6d82b5");
      if (bad) X.cross(ctx, 104, 214, 13, "#fff", 9);
      else if (good) X.tick(ctx, 103, 213, 17, "#fff", 9);
      else X.dot(ctx, 104, 214, 11, "#fff");
      text(d.note, 164, 216, 56, bad ? "#8f1c30" : good ? "#0f5638" : "#1c2b4b", 750);
      if (d.comment) {
        X.rr(ctx, 40, 316, 790, 206, 22);
        ctx.fillStyle = "#fff";
        ctx.fill();
        ctx.strokeStyle = d.freshComment ? X.ACT : "#c3cedd";
        ctx.lineWidth = d.freshComment ? 7 : 4;
        ctx.stroke();
        text("Comment from the test agent", 74, 366, 36, "#5c6c86", 650);
        text(d.comment, 74, 446, 54, "#1c2b4b", 700);
      } else [0, 1, 2].forEach(i => {
        ctx.fillStyle = "#dbe3ee";
        X.rr(ctx, 40, 330 + i * 62, [700, 780, 520][i], 26, 13);
        ctx.fill();
      });
    });
    const contact = g.contact([-3.7, -1.7, 3.7, 1.7], [[3.3, -1.35, 0.62, 0.6, 0.55], [2.12, 0.15, 0.3, 0.3, 0.25], [-3.3, 0.35, 0.3, 0.3, 0.45], [-3.3, 1.05, 0.5, 0.5, 0.5], [0, -1.75, 7.6, 0.1, 0.45], [-3.74, -0.32, 0.1, 2.95, 0.45], [3.74, -0.32, 0.1, 2.95, 0.45]]);
    const OFF = linear("#41527a");
    const RUN = linear("#d7e6ff");
    const PASS = linear("#2fb37c");
    const FAIL = linear("#f0485c");
    const kind = lap => (lap.action.startsWith("Run") ? "run" : lap.action.startsWith("Comment") ? "comment" : "mark");
    const order = s => s.b.shown.map(q => q[0]).sort((p, q) => (s.b.shown.length === 40 ? (p % 10) - (q % 10) || p - q : p - q));
    /* Where the agent floats, and what it points at, during its action. */
    const act = s => {
      const what = kind(s.lap);
      const k = s.phase === 2 ? s.t : s.phase > 2 ? 1 : 0;
      const work = X.seg(k, 0.2, 0.8);
      let there;
      let targets = [];
      let done = [];
      if (what === "run") {
        const list = order(s);
        if (list.length === 40) {
          const x = X.lerp(spot(0)[0], spot(9)[0], work) - 0.55;
          there = [x, 0.9, -0.2];
          const col = Math.min(9, Math.floor(work * 10));
          if (k > 0.2 && k < 0.8) targets = [0, 1, 2, 3].map(r => spot(r * 10 + col));
          done = list.filter(t => k > 0.2 && t % 10 <= (work >= 1 ? 9 : col));
        } else {
          const i = Math.min(list.length - 1, Math.floor(work * list.length));
          const from = spot(list[Math.max(0, i - 1)]);
          const to = spot(list[i]);
          const f = list.length > 1 ? X.ease(X.seg(work * list.length - i, 0, 0.45)) : 1;
          there = [X.lerp(from[0], to[0], f), X.lerp(from[1], to[1], f) * 0.3 + 0.48, -0.3];
          if (k > 0.2 && k < 0.8 && f > 0.6) targets = [to];
          done = list.filter((_, j) => k > 0.2 && (j < i || (j === i && (f > 0.6 || work >= 1))));
        }
      } else {
        there = [PR[0] + 0.75, 0.92, -0.3];
        if (k > 0.25 && k < 0.8) targets = [[PR[0] + 0.1, PR[1] - 0.25, PR[2]]];
      }
      const go = X.ease(X.seg(k, 0, 0.2)) * (1 - X.ease(X.seg(k, 0.8, 1)));
      const pos = mix(HOME, there, go);
      const aim = targets.length ? targets.reduce((q, t) => q + t[0] / targets.length, 0) : there[0];
      const face = Math.atan2(-1.55 - pos[2], (what === "run" ? aim : PR[0]) - pos[0]);
      return {what, pos, targets, done, angle: turnTo(1.32, face, go), work};
    };
    return {
      env: "a code repository, drawn as a test lab",
      agent: "Agent: software, drawn as a robot",
      hero: {at: [-0.55, 0.84, 0.5], yaw: 0.2, pitch: 0.16, dist: 3.3, fov: 0.46},
      main: {yaw: -0.08, pitch: 0.4, dist: 10, fov: 0.36},
      box: [-3.8, -0.12, -1.8, 3.8, 2.35, 1.83],
      window: [0.02, 0.12, 0.98, 0.985],
      callouts: [
        {kind: 0, text: "Sensor: repository events", at: [-0.72, 0.9, 0.9], to: [-190, -46]},
        {kind: 0, text: "Sensor: test reports", at: [-0.66, 0.8, 0.9], to: [-190, 34]},
        {kind: 2, text: "Actuator: test runner", at: [-0.28, 0.86, 0.66], to: [165, -46]},
        {kind: 2, text: "Actuator: comments", at: [-0.28, 0.72, 0.66], to: [165, 34]},
      ],
      duration: lap => [1100, 1150, lap.action.includes("40") ? 3800 : lap.action.startsWith("Run") ? 2600 : 2400, 1500],
      load() {},
      frame(s, cam) {
        const a = act(s);
        const bob = Math.sin(s.time * 1.7) * 0.022;
        const pos = [a.pos[0], a.pos[1] + bob, a.pos[2]];
        const color = PHASE[s.phase];
        const led = mix(color, [1, 1, 1], 0.15);
        const place = mul(T(...pos), Ry(-a.angle), Rz(s.phase === 2 ? -0.06 * Math.sin(Math.min(1, s.t * 5) * Math.PI) : 0));
        /* tiles */
        const status = new Map(s.a.shown);
        const result = new Map(s.b.shown);
        const tiles = [];
        for (let t = 0; t < 40; t += 1) {
          let c = OFF;
          let e = 0.25;
          const judged = (map, k = 1) => {
            c = mix(RUN, map.get(t) ? PASS : FAIL, k);
            e = 0.92;
          };
          if (a.what === "run" && s.phase >= 2) {
            const running = a.done.includes(t);
            if (s.phase === 3) {
              if (result.has(t)) {
                const k = X.seg(s.t * 1.5 - (t % 10) * 0.07, 0, 0.18);
                judged(result, k);
              }
            } else if (running) [c, e] = [RUN, 0.95];
          } else if (s.phase === 3 && s.b.shown.length === 0) {
            if (status.has(t)) {
              judged(status);
              const k = X.seg(s.t, 0.65, 0.85);
              c = mix(c, OFF, k);
              e = X.lerp(e, 0.25, k);
            }
          } else if (status.has(t)) judged(status);
          const [x, y, z] = spot(t);
          tiles.push(x, y, z, 1, ...c, e);
        }
        /* screen */
        const arrived = s.phase === 3 && s.t > 0.66;
        const now = arrived || (s.phase === 3 && a.what !== "comment" && s.t > 0.5) ? s.b : s.a;
        let comment = null;
        let fresh = false;
        for (let i = s.cycle; i >= 0 && !comment; i -= 1) {
          const lap = s.laps[i];
          if (kind(lap) !== "comment" || (i === s.cycle && !(s.phase === 3 || (s.phase === 2 && s.t > 0.5)))) continue;
          const n = parseInt(lap.percept, 10);
          comment = `${X.plural(n, "test")} ${n === 1 ? "fails" : "fail"}. Please check.`;
          fresh = i === s.cycle;
        }
        const view = {version: now.version, note: now.note, comment, freshComment: fresh};
        const items = [
          {mesh: house},
          {mesh: bot, m: place, glow: led},
          {mesh: eyes, m: mul(place, S(1, (s.time % 4.3) < 0.13 ? 0.12 : 1, 1)), glow: mix(color, [0.75, 1, 1], 0.45), shadow: false},
          {mesh: tile, inst: new Float32Array(tiles)},
          {mesh: board, m: T(PR[0], PR[1] + 0.01, -1.583), tex: page.show(JSON.stringify(view), view), shadow: false},
        ];
        let note = null;
        const reach = s.phase === 2 && a.targets.length ? 1 : 0;
        [-1, 1].forEach(side => items.push({mesh: hand, m: mul(place, T(0.04 + reach * 0.2, -0.2 + reach * 0.12 + Math.sin(s.time * 1.7 + side) * 0.012, side * 0.36), Rz(reach * 1.2))}));
        const effects = [];
        const eye = [pos[0] + Math.cos(a.angle) * 0.3, pos[1] + 0.03, pos[2] + Math.sin(a.angle) * 0.3];
        if (s.phase === 0 && s.hero < 1) {
          const tests = s.cycle > 0 && kind(s.laps[s.cycle - 1]) === "run";
          const from = tests ? [0.5, 1.4, -1.5] : [PR[0] + 0.5, PR[1], PR[2]];
          const curve = Array.from({length: 25}, (_, i) => {
            const q = i / 24;
            return [X.lerp(from[0], pos[0], q), X.lerp(from[1], pos[1] + 0.12, q) + Math.sin(q * Math.PI) * 0.34, X.lerp(from[2], pos[2] + 0.12, q)];
          });
          effects.push({mode: 3, data: R.beam(curve, cam, 0.2, 0.3), colors: [PHASE[0]], p: [s.t * 5, (1 - s.hero) * (1 - X.seg(s.t, 0.85, 1)), X.seg(s.t, 0, 0.55), 0]});
        }
        if (a.targets.length && s.phase === 2) a.targets.forEach(q => effects.push({mode: 3, data: R.beam(Array.from({length: 12}, (_, i) => mix(eye, q, i / 11)), cam, 0.15, 0.3), colors: [PHASE[2]], p: [s.time * 4, 0.9, 1, 0]}));
        if (s.phase === 3 && a.what === "comment" && s.t < 0.7) {
          const q = X.ease(X.seg(s.t, 0.08, 0.66));
          const way = k => [X.lerp(DESK[0], PR[0], k), X.lerp(DESK[1] + 0.2, PR[1], k) + Math.sin(k * Math.PI) * 0.75, X.lerp(DESK[2], PR[2] + 0.1, k)];
          note = {text: `Version ${s.b.version + 1}`, at: [way(q)[0], way(q)[1] + 0.2, way(q)[2]]};
          items.push({mesh: parcel, m: mul(T(...way(q)), Ry(q * 5), S(1.7 * X.seg(s.t, 0, 0.1)))});
          if (q > 0.03) effects.push({mode: 3, data: R.beam(Array.from({length: 25}, (_, i) => way((i / 24) * q)), cam, 0.2, 0.3), colors: [PHASE[3]], p: [s.t * 5, 0.6, 1, 0]});
        }
        effects.push({mode: 4, data: R.glow([pos[0], pos[1] - 0.34, pos[2]], cam, 0.17), colors: [led], p: [0, 0.75, 0, 0]});
        effects.push({mode: 0, data: R.band([pos[0], 0.026, pos[2]], [cam.right[0], 0, cam.right[2]], [cam.right[2], 0, -cam.right[0]], 0.42, 0.51), colors: PHASE, p: [s.phase + Math.max(0.02, s.t), 1 - s.hero, 0, 0]});
        return {items, effects, contact, anchor: s.phase === 2 ? [pos[0], pos[1] - 0.42, pos[2]] : [pos[0], pos[1] + 0.4, pos[2]], below: s.phase === 2, note, light: {sun: [-0.45, 1, 0.75], sunColor: [0.86, 0.85, 0.82], sky: [0.47, 0.5, 0.57], bounce: [0.45, 0.47, 0.51], bg: srgb("#e9edf6"), centre: [0, 0.6, 0], reach: 5, lamp: [pos[0], pos[1] - 0.4, pos[2]], lampColor: mix([0, 0, 0], color, 0.5)}};
      },
      labels() {},
    };
  };

  R.rooms = {vacuum: flat, thermostat: lounge, tester: lab};
})();
