/* X-ray scene: navigation agent.
   Algorithm: A* search over a road graph, repeated at every junction with the newest traffic reports.
   The map is a simplified sketch of Kathmandu-Lalitpur junctions; all travel times are invented. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const NODES = {
    BAL: ["Balkumari", 716, 352, 0, 30], KOT: ["Koteshwor", 892, 262, 0, 30], TIN: ["Tinkune", 800, 152, 10, -26], BAN: ["Baneshwor", 576, 104, 0, -26],
    MAI: ["Maitighar", 336, 78, 0, -26], TRI: ["Tripureshwor", 118, 112, -34, 28], THA: ["Thapathali", 262, 170, 66, 6], KUP: ["Kupondole", 212, 276, -68, 4],
    PUL: ["Pulchowk", 206, 368, -60, 6], JAW: ["Jawalakhel", 128, 456, -4, 30], LAG: ["Lagankhel", 352, 452, -8, 30], SAT: ["Satdobato", 492, 486, 66, 2],
    GWA: ["Gwarko", 596, 426, 52, 18], PAT: ["Patan Dhoka", 372, 330, 8, 30], SHA: ["Shankhamul", 486, 214, 72, -6],
  };
  /* a, b, kind (ring roads are faster), usual congestion */
  const ROADS = [
    ["BAL", "KOT", "ring", 1.15], ["KOT", "TIN", "ring", 1.2], ["TIN", "BAN", "ring", 1.1], ["BAN", "MAI", "ring", 1.15], ["MAI", "TRI", "ring", 1.1],
    ["MAI", "THA", "city", 1], ["THA", "TRI", "city", 1.1], ["THA", "KUP", "city", 1.15], ["KUP", "PUL", "city", 1.1], ["PUL", "JAW", "city", 1], ["PUL", "PAT", "city", 1.2],
    ["PAT", "LAG", "city", 1.15], ["JAW", "LAG", "city", 1.1], ["LAG", "SAT", "city", 1], ["SAT", "GWA", "ring", 1], ["LAG", "GWA", "city", 1.15],
    ["GWA", "BAL", "ring", 1], ["BAN", "SHA", "city", 1], ["SHA", "PAT", "city", 1.1], ["PAT", "GWA", "city", 1.1],
  ].map(([a, b, kind, usual], i) => {
    const [, x1, y1] = NODES[a];
    const [, x2, y2] = NODES[b];
    const length = Math.hypot(x2 - x1, y2 - y1);
    /* A gentle bend makes it read as a road, not as a graph edge. */
    const bend = (X.hash(i + 3) - 0.5) * 0.16 * length;
    const mx = (x1 + x2) / 2 - ((y2 - y1) / length) * bend;
    const my = (y1 + y2) / 2 + ((x2 - x1) / length) * bend;
    const points = Array.from({length: 13}, (_, k) => {
      const t = k / 12;
      return [(1 - t) ** 2 * x1 + 2 * t * (1 - t) * mx + t * t * x2, (1 - t) ** 2 * y1 + 2 * t * (1 - t) * my + t * t * y2];
    });
    return {id: i, a, b, kind, usual, length, points, free: length / (kind === "ring" ? 50 : 36)};
  });
  const START = "BAL";
  const GOAL = "TRI";
  const RIVER = X.smooth([[1010, 372], [900, 344], [806, 306], [700, 250], [600, 262], [500, 274], [424, 262], [330, 226], [236, 222], [130, 232], [-10, 284]]);
  const touching = node => ROADS.filter(r => r.a === node || r.b === node);
  const other = (road, node) => (road.a === node ? road.b : road.a);
  const gap = (a, b) => Math.hypot(NODES[a][1] - NODES[b][1], NODES[a][2] - NODES[b][2]);
  const directed = (road, from) => (road.a === from ? road.points : [...road.points].reverse());

  /* A*: g is minutes driven, h is straight-line distance at the best possible speed (never too high). */
  const astar = (from, minutes) => {
    const h = n => gap(n, GOAL) / 50;
    const open = new Map([[from, {g: 0, f: h(from), via: null, parent: null}]]);
    const closed = new Map();
    const order = [];
    while (open.size) {
      const [node, item] = [...open.entries()].reduce((a, b) => (b[1].f < a[1].f ? b : a));
      open.delete(node);
      closed.set(node, item);
      order.push({node, ...item});
      if (node === GOAL) break;
      for (const road of touching(node)) {
        const next = other(road, node);
        if (closed.has(next)) continue;
        const g = item.g + minutes(road);
        if (!open.has(next) || g < open.get(next).g) open.set(next, {g, f: g + h(next), via: road, parent: node});
      }
    }
    const route = [];
    for (let n = GOAL; closed.get(n) && closed.get(n).via; n = closed.get(n).parent) route.unshift({road: closed.get(n).via, from: closed.get(n).parent, to: n});
    return {order, route, total: closed.has(GOAL) ? closed.get(GOAL).g : Infinity};
  };

  const build = ({twistAt = null} = {}) => {
    /* Actual congestion by road; only nearby roads are reported to the car. */
    const jams = new Map();
    const actual = (road, cycle) => road.usual * (jams.get(road.id) || 1) * (cycle >= 2 && road.a === "BAN" && road.b === "MAI" ? 4.6 : 1);
    const believed = new Map(ROADS.map(r => [r.id, {factor: r.usual, age: Infinity}]));
    const frames = [];
    let here = START;
    let clock = 0;
    let oldRoute = null;
    let reroutes = 0;
    for (let cycle = 0; cycle < 16 && here !== GOAL; cycle += 1) {
      const minutes = road => road.free * believed.get(road.id).factor;
      if (cycle === twistAt) jams.set(astar(here, road => road.free * actual(road, cycle)).route[0].road.id, 7);
      const before = new Map([...believed].map(([k, v]) => [k, {...v}]));
      const reports = ROADS.filter(r => [r.a, r.b].some(n => gap(n, here) < 1 || (gap(n, here) < 330 && r.kind === "ring")));
      const changed = [];
      believed.forEach(v => (v.age += 1));
      for (const road of reports) {
        const factor = actual(road, cycle);
        if (Math.abs(factor - believed.get(road.id).factor) > 0.6) changed.push(road);
        believed.set(road.id, {factor, age: 0});
      }
      const plan = astar(here, minutes);
      const now = new Map([...believed].map(([k, v]) => [k, {...v}]));
      const step = plan.route[0];
      const exits = touching(here).map(road => {
        const next = other(road, here);
        const rest = next === GOAL ? 0 : astarFrom(next, minutes, here);
        return {label: `Via ${NODES[next][0]}`, value: minutes(road) + rest, road};
      }).sort((a, b) => a.value - b.value);
      const longest = Math.max(...exits.filter(e => Number.isFinite(e.value)).map(e => e.value));
      const replanned = Boolean(oldRoute) && oldRoute.slice(1).map(s => s.road.id).join() !== plan.route.map(s => s.road.id).join();
      if (replanned) reroutes += 1;
      const took = step.road.free * actual(step.road, cycle);
      const bad = changed.find(r => now.get(r.id).factor > before.get(r.id).factor);
      const nameRoad = r => `${NODES[r.a][0]}–${NODES[r.b][0]}`;
      frames.push({
        here, cycle, clock, believed: now, before, reports, changed, plan, step, took, replanned, oldRoute: oldRoute ? oldRoute.slice(1) : null,
        real: new Map(ROADS.map(r => [r.id, actual(r, cycle)])),
        percept: bad ? `Jam: ${nameRoad(bad)}` : reports.some(r => now.get(r.id).factor > 2.6) ? `${reports.length} reports, jam remains` : `${reports.length} reports, clear`,
        action: `Drive to ${NODES[step.to][0]}`,
        options: exits.slice(0, 3).map((e, i) => Number.isFinite(e.value) ? {label: e.label, value: i === 0 ? longest : longest * (exits[0].value / e.value), show: `${Math.round(e.value)} min`, chosen: i === 0} : {label: e.label, value: -Infinity, rejected: "no way through"}),
        say: {
          sense: `Position from GPS: ${NODES[here][0]}. Live traffic for ${reports.length} of ${ROADS.length} roads.`,
          believe: bad ? `${nameRoad(bad)} is now ${U.fmt(now.get(bad.id).factor / bad.usual, 1)} times slower than usual. Other roads keep their last known or typical times.` : "Reports match its expectations. Dashed roads have no live report, so it uses typical times.",
          weigh: `A* explores ${X.plural(plan.order.length, "junction")}, nearest promise first. ${replanned ? "The old plan no longer wins." : `Best total: ${Math.round(plan.total)} minutes.`}`,
          act: `${replanned ? "Changes route and drives" : "Drives"} to ${NODES[step.to][0]}, which takes ${Math.round(took)} minutes.`,
        },
      });
      clock += took;
      here = step.to;
      oldRoute = plan.route;
    }
    return {
      frames,
      end: {ok: here === GOAL, text: `Arrived in Tripureshwor after ${Math.round(clock)} minutes and ${reroutes ? X.plural(reroutes, "change") + " of route" : "no change of route"}. The driver could have said no at any junction.`},
    };
  };
  /* Minutes from a junction to the goal without driving straight back through `avoid`. */
  function astarFrom(node, minutes, avoid) {
    const {total} = astar(node, road => (road.a === avoid || road.b === avoid ? 1e6 : minutes(road)));
    return total > 1e5 ? Infinity : total;
  }

  const heat = factor => (factor < 1.5 ? "#4da56f" : factor < 2.6 ? "#e2a12c" : "#cf3d45");
  const paintCar = (ctx, x, y, a, color, size = 1) => {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(a);
    ctx.scale(size, size);
    ctx.fillStyle = "#1c2b4b33";
    X.rr(ctx, -7, -2, 16, 9, 3);
    ctx.fill();
    ctx.fillStyle = color;
    X.rr(ctx, -8, -4.5, 16, 9, 3);
    ctx.fill();
    ctx.fillStyle = "#ffffffb0";
    ctx.fillRect(1, -3, 3, 6);
    ctx.restore();
  };
  const carAt = (f, act) => X.along(directed(f.step.road, f.here), X.ease(act));

  const world = (ctx, f, p, k) => {
    ctx.fillStyle = "#dfe6d3";
    ctx.fillRect(0, 0, 1000, 520);
    /* City blocks, kept away from roads and river. */
    for (let i = 0; i < 520; i += 1) {
      const x = X.hash(i * 2) * 1000;
      const y = X.hash(i * 2 + 901) * 520;
      const nearRiver = RIVER.some(([rx, ry], j) => j && segmentGap(x, y, RIVER[j - 1], [rx, ry]) < 34);
      if (nearRiver) continue;
      ctx.fillStyle = ["#cfc3b2", "#d8cdbd", "#c6b7a3", "#d3bfae"][i % 4];
      const w = 10 + X.hash(i * 5) * 14;
      const h = 9 + X.hash(i * 7) * 12;
      ctx.fillRect(x, y, w, h);
      ctx.fillStyle = "#00000012";
      ctx.fillRect(x, y + h, w, 3);
    }
    [[664, 466, 40], [424, 148, 30], [60, 330, 34], [934, 92, 44]].forEach(([x, y, r], i) => {
      X.dot(ctx, x, y, r, "#9fc08b");
      for (let j = 0; j < 7; j += 1) X.dot(ctx, x + (X.hash(i * 9 + j) - 0.5) * r * 1.3, y + (X.hash(i * 5 + j) - 0.5) * r * 1.3, 7, j % 2 ? "#7fa96d" : "#8fb47d");
    });
    X.line(ctx, RIVER, {color: "#b7c9b0", width: 40});
    X.line(ctx, RIVER, {color: "#86b6cc", width: 30});
    X.line(ctx, RIVER, {color: "#a9d0e0", width: 8, dash: [30, 46]});
    ROADS.forEach(r => X.line(ctx, r.points, {color: "#a9a395", width: r.kind === "ring" ? 23 : 17}));
    ROADS.forEach(r => X.line(ctx, r.points, {color: "#f7f5ef", width: r.kind === "ring" ? 19 : 13}));
    ROADS.filter(r => r.kind === "ring").forEach(r => X.line(ctx, r.points, {color: "#d9d2c0", width: 1.6, dash: [8, 8], cap: "butt"}));
    /* Traffic is really there whether or not the agent has heard about it. Nepal drives on the left. */
    const shift = k.cycle + p.act;
    ROADS.forEach(r => {
      const factor = f.real.get(r.id);
      const crowd = Math.round((r.length / 30) * Math.min(3.4, factor * factor * 0.62));
      for (let side = 0; side < 2; side += 1) {
        const path = side ? r.points : [...r.points].reverse();
        for (let i = 0; i < crowd; i += 1) {
          const t = (i / crowd + X.hash(r.id * 7 + i) * 0.04 + (shift * 0.9) / factor / factor) % 1;
          const c = X.along(path, t);
          const off = r.kind === "ring" ? 5.2 : 3.6;
          paintCar(ctx, c.x + Math.sin(c.angle) * off, c.y - Math.cos(c.angle) * off, c.angle, factor > 2.6 ? ["#b8323c", "#d2555d", "#8e2730"][i % 3] : ["#5b6f8f", "#8793a8", "#caa25a", "#6d8f7d"][(i + r.id) % 4], r.kind === "ring" ? 0.78 : 0.64);
        }
      }
    });
    Object.entries(NODES).forEach(([id, [name, x, y, ox, oy]]) => {
      X.dot(ctx, x, y, 12, "#f7f5ef", "#a9a395", 2);
      X.text(ctx, name, x + ox, y + oy, {size: 15, weight: 700, align: "center", halo: "#e6ead9"});
      if (id === GOAL) {
        X.line(ctx, [[x, y], [x, y - 34]], {color: X.INK, width: 3});
        ctx.fillStyle = X.ACT;
        ctx.beginPath();
        ctx.moveTo(x, y - 36);
        ctx.lineTo(x + 24, y - 28);
        ctx.lineTo(x, y - 19);
        ctx.fill();
      }
    });
    const car = carAt(f, p.act);
    if (p.sense > 0 && p.sense < 1) X.dot(ctx, car.x, car.y, 20 + 320 * X.out(p.sense), null, "#0b858c", 3 * (1 - p.sense) + 0.5);
    X.dot(ctx, car.x, car.y, 19, "#ffffffd0", X.INK, 3);
    paintCar(ctx, car.x, car.y, car.angle, X.ACT, 1.45);
  };
  function segmentGap(x, y, [x1, y1], [x2, y2]) {
    const dx = x2 - x1;
    const dy = y2 - y1;
    const t = U.clamp(((x - x1) * dx + (y - y1) * dy) / (dx * dx + dy * dy), 0, 1);
    return Math.hypot(x - x1 - dx * t, y - y1 - dy * t);
  }

  const mind = (ctx, f, p) => {
    ctx.fillStyle = X.PAPER;
    ctx.fillRect(0, 0, 1000, 520);
    X.line(ctx, RIVER, {color: "#dce8f1", width: 30});
    const learned = X.seg(p.believe, 0, 0.8);
    const searching = p.weigh;
    const quiet = 1 - 0.45 * X.seg(searching, 0, 0.3) * (1 - p.act);
    ROADS.forEach(r => {
      const old = f.before.get(r.id);
      const now = f.believed.get(r.id);
      const factor = X.lerp(old.factor, now.factor, X.ease(learned));
      const live = now.age === 0 && p.sense > 0.5;
      const isNew = f.changed.includes(r);
      /* Ink weight is believed delay; a dashed line is a guess, a solid line a live report. */
      X.line(ctx, r.points, {color: live ? heat(factor) : "#9aa8bd", width: 2.2 + Math.min(9, (factor - 1) * 3.2), dash: live ? null : [7, 8], alpha: quiet});
      if (isNew && p.believe > 0) {
        const mid = r.points[6];
        X.tag(ctx, `${U.fmt(factor * r.free, 0)} min`, mid[0], mid[1] - 20, {size: 15, fill: "#fff", stroke: heat(now.factor), color: heat(now.factor), alpha: learned * (1 - 0.8 * p.act)});
      }
    });
    if (f.oldRoute && p.weigh < 0.6) f.oldRoute.forEach(s => X.line(ctx, s.road.points, {color: X.WEIGH, width: 7, alpha: 0.35}));
    const count = f.plan.order.length;
    const reveal = X.seg(searching, 0, 0.62) * count;
    if (searching > 0) {
      f.plan.order.forEach((item, i) => {
        const on = U.clamp(reveal - i, 0, 1);
        if (!on || !item.via) return;
        X.line(ctx, X.part(directed(item.via, item.parent), on), {color: X.WEIGH, width: 2.6, alpha: 0.8 * (1 - 0.6 * p.act)});
      });
      const settle = X.ease(X.seg(searching, 0.66, 1));
      const path = f.plan.route.flatMap((s, i) => directed(s.road, s.from).slice(i ? 1 : 0));
      if (settle > 0) {
        X.line(ctx, X.part(path, settle), {color: "#fff", width: 13});
        X.line(ctx, X.part(path, settle), {color: X.WEIGH, width: 8});
      }
    }
    Object.entries(NODES).forEach(([id, [name, x, y, ox, oy]]) => {
      const at = f.plan.order.findIndex(o => o.node === id);
      const on = at >= 0 ? U.clamp(reveal - at, 0, 1) : 0;
      const lit = searching > 0 && on > 0;
      X.dot(ctx, x, y, lit ? 13 + 4 * Math.sin(on * Math.PI) : 6, lit ? X.WEIGH : "#fff", lit ? "#fff" : "#8494ad", 2);
      if (lit) X.text(ctx, String(Math.round(f.plan.order[at].g)), x, y + 1, {size: 13, weight: 800, color: "#fff", align: "center"});
      const faint = searching > 0 && p.act < 0.5 && at < 0;
      X.text(ctx, name, x + ox, y + oy, {size: 14, weight: 600, color: faint ? X.FAINT : X.SOFT, align: "center", halo: X.PAPER});
    });
    const [, gx, gy] = NODES[GOAL];
    X.dot(ctx, gx, gy, 21, null, X.ACT, 2.6);
    const car = carAt(f, p.act);
    ctx.save();
    ctx.translate(car.x, car.y);
    ctx.rotate(car.angle);
    ctx.beginPath();
    ctx.moveTo(17, 0);
    ctx.lineTo(-11, 11);
    ctx.lineTo(-5, 0);
    ctx.lineTo(-11, -11);
    ctx.closePath();
    ctx.fillStyle = "#fff";
    ctx.fill();
    ctx.strokeStyle = X.INK;
    ctx.lineWidth = 2.6;
    ctx.lineJoin = "round";
    ctx.stroke();
    ctx.restore();
    X.text(ctx, searching > 0 && p.act < 1 ? "Numbers: minutes from here" : "Solid: live report. Dashed: typical time.", 982, 500, {size: 14.5, color: X.SOFT, align: "right", halo: X.PAPER});
  };

  X.scenes.push({
    id: "road", name: "Navigation", mission: "Drive from NCIT in Balkumari to Tripureshwor in the least time.",
    method: "A* search, repeated at every junction", unit: "Each cycle is one junction.",
    twist: {label: "Block the road ahead", note: "An accident blocks the next road on its plan. Step to see when the agent finds out."},
    spec: [["Performance", "Total travel time, driver keeps control"], ["Environment", "Partially observable, stochastic, sequential, dynamic, multi-agent"], ["Actuators", "Route shown to the driver"], ["Sensors", "GPS position and live traffic reports for nearby main roads"], ["Agent type", "Goal-based, with travel time as its cost"], ["Human check", "The driver can reject any route and follows signs and local conditions"], ["Note", "The map is a sketch and the travel times are invented"]],
    look: "Painted roads carry the real traffic. Drawn roads are solid only where a live report arrived.",
    durations: [800, 1300, 2100, 1300], build, world, mind,
    focus: (f, player) => (player.phase === 3 ? Math.max(NODES[f.here][1], NODES[f.step.to][1]) : player.phase === 2 ? 170 : undefined),
  });
})();
