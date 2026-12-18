/* X-ray scene: robot vacuum in a flat with a cat.
   Algorithm: a probability of dirt for every floor tile. Seen tiles become certain, then doubt grows
   back. The robot drives to the tile whose route promises the most dirt for the least battery. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const C = 50;
  const GW = 20;
  const GH = 10;
  /* # wall, s sofa, t table, b bed, k kitchen counter, p plant, T TV bench */
  const PLAN = [
    "kkkkk#.......#..bbbb",
    "k....#.TTTT..#..bbbb",
    ".....#.......#..bbbb",
    ".tt.................",
    ".tt..#.......#......",
    ".....#..sss..#####.#",
    ".....#..sss..#......",
    "##.###.......#......",
    ".................tt.",
    "p....#......p#...tt.",
  ];
  const KITCHEN = (x, y) => x < 5 && y < 7;
  const solid = (x, y) => !U.inside(GW, GH, x, y) || PLAN[y][x] !== ".";
  const id = (x, y) => y * GW + x;
  const FREE = [];
  for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) if (!solid(x, y)) FREE.push({x, y, i: id(x, y)});
  const DOCK = {x: 7, y: 9};
  const REACH = 5;
  const DRAIN = 0.9; // battery percent per tile
  const CAT = [[12, 3], [15, 3], [17, 4], [18, 5], [17, 6], [15, 7], [14, 8], [11, 8], [9, 8], [7, 7], [6, 4], [4, 3], [3, 5], [2, 7], [3, 8], [6, 8], [10, 4], [12, 3], [13, 3], [16, 3], [14, 4], [11, 3]];

  const search = from => {
    const dist = new Int16Array(GW * GH).fill(-1);
    const prev = new Int16Array(GW * GH).fill(-1);
    const queue = [from];
    dist[id(from.x, from.y)] = 0;
    for (let head = 0; head < queue.length; head += 1) {
      const c = queue[head];
      for (const m of U.MOVES) {
        const x = c.x + U.DIRS[m].dx;
        const y = c.y + U.DIRS[m].dy;
        if (solid(x, y) || dist[id(x, y)] >= 0) continue;
        dist[id(x, y)] = dist[id(c.x, c.y)] + 1;
        prev[id(x, y)] = id(c.x, c.y);
        queue.push({x, y});
      }
    }
    const path = to => {
      const out = [];
      for (let i = id(to.x, to.y); i >= 0; i = prev[i]) out.unshift({x: i % GW, y: Math.floor(i / GW), i});
      return out;
    };
    return {dist, path};
  };
  const around = (x, y) => {
    const seen = [];
    for (let dy = -1; dy <= 1; dy += 1) for (let dx = -1; dx <= 1; dx += 1) if (!solid(x + dx, y + dy)) seen.push(id(x + dx, y + dy));
    return seen;
  };
  const roomOf = (x, y) => (x < 5 && y < 7 ? "Kitchen" : y >= 7 && x < 6 ? "Store room" : x > 13 && y < 5 ? "Bedroom" : x > 13 ? "Study" : "Living room");

  const build = ({twistAt = null} = {}) => {
    const rng = U.rng(5);
    const dirt = new Uint8Array(GW * GH);
    FREE.forEach(c => {
      const odds = KITCHEN(c.x, c.y) ? 0.5 : 0.2;
      if (rng() < odds) dirt[c.i] = 1 + Math.floor(rng() * 2);
    });
    const belief = new Float64Array(GW * GH);
    FREE.forEach(c => (belief[c.i] = KITCHEN(c.x, c.y) ? 0.5 : 0.25));
    const known = new Uint8Array(GW * GH);
    let robot = {...DOCK};
    let battery = 100;
    let cleaned = 0;
    let spill = null;
    const frames = [];
    for (let cycle = 0; cycle < 34; cycle += 1) {
      if (cycle === twistAt) {
        const spots = FREE.filter(c => Math.abs(c.x - robot.x) + Math.abs(c.y - robot.y) > 4 && !solid(c.x + 1, c.y) && !solid(c.x, c.y + 1) && !solid(c.x + 1, c.y + 1));
        const doubt = c => belief[c.i] + belief[c.i + 1] + belief[c.i + GW] + belief[c.i + GW + 1];
        spill = spots.reduce((a, b) => (doubt(b) < doubt(a) ? b : a));
        [spill.i, spill.i + 1, spill.i + GW, spill.i + GW + 1].forEach(i => (dirt[i] = 3));
      }
      const dirtBefore = dirt.slice();
      const beliefBefore = belief.slice();
      const knownBefore = known.slice();
      const look = around(robot.x, robot.y);
      look.forEach(i => {
        belief[i] = dirt[i] ? 1 : 0;
        known[i] = 1;
      });
      const beliefSeen = belief.slice();
      const knownSeen = known.slice();
      const map = search(robot);
      const home = map.dist[id(DOCK.x, DOCK.y)];
      const worth = path => path.slice(1).reduce((sum, c) => sum + belief[c.i], 0);
      const targets = FREE.filter(c => map.dist[c.i] > 0).map(c => {
        const path = map.path(c);
        const steps = path.length - 1;
        return {...c, path, steps, value: (worth(path) * 10) / (steps + 4), room: roomOf(c.x, c.y)};
      }).sort((a, b) => b.value - a.value);
      const mustReturn = battery < (home + REACH * 2) * DRAIN + 2;
      const picks = [];
      for (const t of targets) if (picks.length < 3 && picks.every(q => q.room !== t.room)) picks.push(t);
      const best = mustReturn ? {...DOCK, path: map.path(DOCK), steps: home, value: 0, room: "Dock", dock: true} : picks[0];
      const route = best.path.slice(0, mustReturn ? home + 1 : REACH + 1);
      const doses = [];
      let got = 0;
      route.forEach((c, n) => {
        if (n) around(c.x, c.y).forEach(i => {
          belief[i] = dirt[i] ? 1 : 0;
          known[i] = 1;
        });
        if (dirt[c.i]) {
          got += 1;
          doses.push({i: c.i, at: n});
          dirt[c.i] = 0;
          belief[c.i] = 0;
        }
      });
      cleaned += got;
      const catNow = CAT[cycle % CAT.length];
      const catNext = CAT[(cycle + 1) % CAT.length];
      const shed = id(catNext[0], catNext[1]);
      const hit = route.some(c => c.i === shed);
      if (cycle % 2 === 0 && !solid(catNext[0], catNext[1]) && !hit) dirt[shed] = Math.max(dirt[shed], 1);
      battery -= (route.length - 1) * DRAIN + 0.5;
      const here = look.filter(i => dirtBefore[i]).length;
      const unseen = FREE.filter(c => !knownSeen[c.i]).length;
      const high = Math.max(...picks.map(t => t.value));
      frames.push({
        robot: {...robot}, route, best, picks, look, dirtBefore, dirtAfter: dirt.slice(), beliefBefore, beliefSeen, beliefAfter: belief.slice(), knownBefore, knownSeen, knownAfter: known.slice(), doses, cat: [catNow, catNext], battery: [battery + (route.length - 1) * DRAIN + 0.5, battery], spill, mustReturn,
        percept: here ? X.plural(here, "dirty tile") : "Clean here",
        action: mustReturn ? "Return to dock" : `To ${best.room.toLowerCase()}`,
        options: mustReturn
          ? [{label: "Return to dock", value: 10, show: `${Math.round(battery + (route.length - 1) * DRAIN)}% left`, chosen: true}, {label: "Keep cleaning", value: -Infinity, rejected: "might not get home"}]
          : picks.map((t, n) => ({label: `${t.room}, ${X.plural(t.steps, "tile")} away`, value: (t.value / high) * 10, show: U.fmt(t.value, 1), chosen: n === 0})),
        say: {
          sense: `It can only see the nine tiles around it: ${here ? X.plural(here, "dirty tile") + "." : "all clean."}`,
          believe: unseen > 4 ? `${unseen} tiles never seen, so they keep a guess. Tiles seen long ago slowly become doubtful again.` : "It has seen every room once. Doubt keeps growing back, because the cat keeps shedding.",
          weigh: mustReturn ? "The battery is just enough for the way home, so cleaning more would break a harder rule." : "For each target it adds up the dirt it expects along the route and divides by the distance.",
          act: mustReturn ? "Drives back to the dock." : `Drives ${X.plural(route.length - 1, "tile")} towards the ${best.room.toLowerCase()} and cleans ${got || "nothing"}${got ? (got === 1 ? " tile" : " tiles") : ""} on the way.`,
        },
      });
      robot = {x: route[route.length - 1].x, y: route[route.length - 1].y};
      /* Certainty fades: a clean tile slowly becomes doubtful. Dirt it has seen stays dirt. */
      FREE.forEach(c => {
        if (belief[c.i] < 1) belief[c.i] = Math.max(belief[c.i], Math.min(0.6, belief[c.i] + (KITCHEN(c.x, c.y) ? 0.022 : 0.012)));
      });
      if (mustReturn) break;
    }
    const left = FREE.filter(c => dirt[c.i]).length;
    const missed = spill ? [spill.i, spill.i + 1, spill.i + GW, spill.i + GW + 1].filter(i => dirt[i]).length : 0;
    return {
      frames, cleaned, left, missed,
      end: {ok: !missed, text: `Docked with ${Math.max(0, Math.round(battery))}% battery. Cleaned ${X.plural(cleaned, "tile")}, ${X.plural(left, "dirty tile")} left.${spill ? (missed ? " It never found all of the spilled rice: nothing told it to look there again." : " It found the rice only because doubt sent it back to a room it had already cleaned.") : ""}`},
    };
  };

  const routeAt = (f, act) => X.along(f.route.map(c => [c.x * C + 25, c.y * C + 35]), X.ease(act));
  const OY = 10;
  const dirtNow = (f, i, act) => {
    const dose = f.doses.find(d => d.i === i);
    const done = X.ease(act) * (f.route.length - 1);
    if (dose) return done >= dose.at - 0.3 ? 0 : f.dirtBefore[i];
    return act > 0.95 ? f.dirtAfter[i] : f.dirtBefore[i];
  };

  const furniture = (ctx, test, paint) => {
    /* Merge equal neighbouring cells into one piece. */
    const used = new Set();
    for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) {
      const ch = PLAN[y][x];
      if (ch === "." || ch === "#" || used.has(id(x, y))) continue;
      let w = 1;
      let h = 1;
      while (x + w < GW && PLAN[y][x + w] === ch) w += 1;
      while (y + h < GH && PLAN[y + h].slice(x, x + w) === ch.repeat(w)) h += 1;
      for (let a = 0; a < h; a += 1) for (let b = 0; b < w; b += 1) used.add(id(x + b, y + a));
      paint(ch, x * C, y * C + OY, w * C, h * C);
    }
  };
  const world = (ctx, f, p) => {
    ctx.fillStyle = "#c99f6d";
    ctx.fillRect(0, 0, 1000, 520);
    for (let y = 0; y < 26; y += 1) {
      for (let x = -1; x < 8; x += 1) {
        ctx.fillStyle = ["#d3ab79", "#cda26f", "#d9b384", "#c79b67"][(x * 3 + y * 5 + 20) % 4];
        ctx.fillRect(x * 150 + (y % 3) * 50, y * 20 + 0.6, 149, 18.8);
      }
    }
    for (let y = 0; y < 7; y += 1) for (let x = 0; x < 5; x += 1) {
      ctx.fillStyle = (x + y) % 2 ? "#dfe6e8" : "#cdd8dc";
      ctx.fillRect(x * C, y * C + OY, C, C);
    }
    ctx.fillStyle = "#3f7f8c";
    X.rr(ctx, 325, 112, 300, 122, 8);
    ctx.fill();
    ctx.strokeStyle = "#dcebed";
    ctx.lineWidth = 3;
    X.rr(ctx, 335, 122, 280, 102, 5);
    ctx.stroke();
    ctx.fillStyle = "#b65d66";
    X.rr(ctx, 708, 330, 200, 100, 50);
    ctx.fill();
    FREE.forEach(c => {
      const amount = dirtNow(f, c.i, p.act);
      const spilled = f.spill && [f.spill.i, f.spill.i + 1, f.spill.i + GW, f.spill.i + GW + 1].includes(c.i) && amount === 3;
      for (let d = 0; d < amount * 9; d += 1) {
        const x = c.x * C + 5 + X.hash(c.i * 13 + d) * 40;
        const y = c.y * C + OY + 5 + X.hash(c.i * 17 + d + 99) * 40;
        if (spilled) {
          ctx.save();
          ctx.translate(x, y);
          ctx.rotate(X.hash(d) * 6);
          ctx.fillStyle = "#fffdf2";
          ctx.fillRect(-3.4, -1.4, 6.8, 2.8);
          ctx.restore();
        } else X.dot(ctx, x, y, 1.3 + X.hash(d + c.i) * 2, d % 3 ? "#4d3823" : "#7b6042");
      }
    });
    furniture(ctx, null, (ch, x, y, w, h) => {
      ctx.fillStyle = "#2a1d1030";
      X.rr(ctx, x + 8, y + 9, w - 6, h - 6, 8);
      ctx.fill();
      const box = (fill, inset = 3, r = 7) => {
        ctx.fillStyle = fill;
        X.rr(ctx, x + inset, y + inset, w - inset * 2, h - inset * 2, r);
        ctx.fill();
      };
      if (ch === "k") {
        box("#8fa1ac", 1, 3);
        box("#b7c5cc", 6, 3);
      } else if (ch === "s") {
        box("#5a6fa8");
        ctx.fillStyle = "#7186bf";
        for (let i = 0; i < 3; i += 1) {
          X.rr(ctx, x + 10 + i * ((w - 20) / 3), y + 22, (w - 20) / 3 - 4, h - 32, 7);
          ctx.fill();
        }
      } else if (ch === "b") {
        box("#f0ece4");
        ctx.fillStyle = "#6d9c8d";
        X.rr(ctx, x + 5, y + 54, w - 10, h - 60, 7);
        ctx.fill();
        ctx.fillStyle = "#fff";
        [0, 1].forEach(i => {
          X.rr(ctx, x + 16 + i * 88, y + 12, 78, 32, 9);
          ctx.fill();
        });
      } else if (ch === "T") {
        box("#54402f", 8, 4);
        ctx.fillStyle = "#1b2334";
        ctx.fillRect(x + 34, y + 18, w - 68, 8);
      } else if (ch === "p") {
        X.dot(ctx, x + 25, y + 25, 17, "#a6623f");
        for (let i = 0; i < 7; i += 1) X.dot(ctx, x + 25 + Math.cos(i * 0.9) * 13, y + 25 + Math.sin(i * 0.9) * 13, 9, i % 2 ? "#4d8a57" : "#62a268");
      } else {
        box("#8a5f3c");
        box("#a2754e", 9, 4);
      }
    });
    for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) if (PLAN[y][x] === "#") {
      ctx.fillStyle = "#00000026";
      ctx.fillRect(x * C + 6, y * C + OY + 6, C, C);
    }
    for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) if (PLAN[y][x] === "#") {
      ctx.fillStyle = "#f3efe7";
      ctx.fillRect(x * C, y * C + OY, C, C);
      ctx.fillStyle = "#e0d9cb";
      ctx.fillRect(x * C + 5, y * C + OY + 5, C - 10, C - 10);
    }
    ctx.fillStyle = "#27365a";
    X.rr(ctx, DOCK.x * C + 6, DOCK.y * C + OY + 36, 38, 13, 4);
    ctx.fill();
    const [a, b] = f.cat;
    const t = X.ease(p.act);
    const cat = {x: X.lerp(a[0], b[0], t) * C + 25, y: X.lerp(a[1], b[1], t) * C + OY + 25, a: Math.atan2(b[1] - a[1], b[0] - a[0] || 0.001)};
    ctx.save();
    ctx.translate(cat.x, cat.y);
    ctx.rotate(cat.a);
    const wag = Math.sin(p.act * 12) * 7;
    ctx.strokeStyle = "#e08a3c";
    ctx.lineWidth = 5;
    ctx.lineCap = "round";
    ctx.beginPath();
    ctx.moveTo(-14, 0);
    ctx.quadraticCurveTo(-26, wag, -33, wag * 1.5);
    ctx.stroke();
    ctx.fillStyle = "#e08a3c";
    ctx.beginPath();
    ctx.ellipse(0, 0, 18, 10, 0, 0, 7);
    ctx.fill();
    ctx.strokeStyle = "#b96523";
    ctx.lineWidth = 3;
    [-8, -1, 6].forEach(sx => {
      ctx.beginPath();
      ctx.moveTo(sx, -8);
      ctx.lineTo(sx, 8);
      ctx.stroke();
    });
    X.dot(ctx, 19, 0, 8, "#e08a3c");
    ctx.fillStyle = "#b96523";
    ctx.beginPath();
    ctx.moveTo(16, -7);
    ctx.lineTo(20, -13);
    ctx.lineTo(23, -5);
    ctx.moveTo(16, 7);
    ctx.lineTo(20, 13);
    ctx.lineTo(23, 5);
    ctx.fill();
    ctx.restore();
    const r = routeAt(f, p.act);
    if (p.sense > 0 && p.act < 1) {
      ctx.globalAlpha = 0.9 * (1 - p.act);
      ctx.strokeStyle = "#0b858c";
      ctx.lineWidth = 3;
      const half = 75 * X.out(p.sense);
      X.rr(ctx, f.robot.x * C + 25 - half, f.robot.y * C + 35 - half, half * 2, half * 2, 10);
      ctx.fillStyle = "#0b858c2b";
      ctx.fill();
      ctx.stroke();
      ctx.globalAlpha = 1;
    }
    X.dot(ctx, r.x + 4, r.y + 5, 21, "#2a1d1038");
    X.dot(ctx, r.x, r.y, 21, "#f7f9fc", "#27365a", 3);
    X.dot(ctx, r.x, r.y, 12, null, "#b9c4d4", 2);
    X.dot(ctx, r.x + Math.cos(r.angle) * 12, r.y + Math.sin(r.angle) * 12, 4.5, X.ACT);
    if (f.spill && dirtNow(f, f.spill.i, p.act) === 3) X.tag(ctx, "Spilled rice", f.spill.x * C + 50, f.spill.y * C + OY - 12, {size: 15, fill: X.INK, color: "#fff"});
  };

  const mind = (ctx, f, p) => {
    ctx.fillStyle = X.PAPER;
    ctx.fillRect(0, 0, 1000, 520);
    const sensed = X.seg(p.sense, 0.4, 1);
    const moved = X.ease(p.act);
    FREE.forEach(c => {
      const x = c.x * C;
      const y = c.y * C + OY;
      const isNew = f.knownSeen[c.i] && !f.knownBefore[c.i];
      const doubt = 1 - Math.max(f.knownBefore[c.i], isNew ? sensed : 0, f.knownAfter[c.i] ? X.seg(moved, 0.4, 1) : 0);
      if (doubt > 0.02) {
        ctx.globalAlpha = doubt;
        ctx.beginPath();
        ctx.rect(x, y, C, C);
        X.hatch(ctx, {x, y, w: C, h: C}, {color: "#c3cfdf", gap: 10});
        ctx.globalAlpha = 1;
      }
      const v = X.lerp(X.lerp(f.beliefBefore[c.i], f.beliefSeen[c.i], sensed), f.beliefAfter[c.i], X.seg(moved, 0.4, 1));
      if (v > 0.015) X.stipple(ctx, x + 3, y + 3, C - 6, C - 6, v * 0.9, {color: v > 0.97 ? X.INK : X.BELIEVE, r: v > 0.97 ? 2 : 1.6, gap: 6.4, seed: c.i});
      ctx.strokeStyle = "#e4eaf3";
      ctx.lineWidth = 1;
      ctx.strokeRect(x, y, C, C);
    });
    ctx.lineWidth = 1.8;
    for (let y = 0; y < GH; y += 1) for (let x = 0; x < GW; x += 1) if (PLAN[y][x] === "#") {
      ctx.fillStyle = "#b4c0d2";
      ctx.fillRect(x * C, y * C + OY, C + 0.5, C + 0.5);
    }
    furniture(ctx, null, (ch, x, y, w, h) => {
      ctx.fillStyle = "#eef2f8";
      ctx.strokeStyle = "#8494ad";
      X.rr(ctx, x + 4, y + 4, w - 8, h - 8, 6);
      ctx.fill();
      ctx.stroke();
    });
    if (p.weigh > 0) {
      const settle = X.seg(p.weigh, 0.6, 1);
      const fade = 1 - p.act;
      const all = f.mustReturn ? [f.best] : f.picks;
      [...all].reverse().forEach(t => {
        const chosen = t === f.best || (t.x === f.best.x && t.y === f.best.y);
        const points = t.path.map(c => [c.x * C + 25, c.y * C + 35]);
        const on = X.ease(X.seg(p.weigh, 0, 0.55));
        X.line(ctx, X.part(points, on), {color: X.WEIGH, width: chosen ? 3 + 4 * settle : 3, dash: chosen && settle > 0.5 ? null : [4, 9], alpha: (chosen ? 1 : 0.75 - 0.4 * settle) * (chosen ? 1 - 0.5 * p.act : fade)});
        if (on >= 1) {
          const [ex, ey] = points[points.length - 1];
          X.dot(ctx, ex, ey, 8, "#fff", X.WEIGH, 3);
          const label = f.mustReturn ? "Dock" : `${t.room} ${U.fmt(t.value, 1)}`;
          X.tag(ctx, label, ex, ey + (ey > 60 ? -28 : 28), {size: 15, fill: chosen ? X.WEIGH : "#fff", color: chosen ? "#fff" : X.WEIGH, stroke: X.WEIGH, alpha: (chosen ? 1 : 1 - 0.3 * settle) * fade});
        }
      });
    }
    const r = routeAt(f, p.act);
    ctx.strokeStyle = X.SENSE;
    ctx.lineWidth = 2;
    ctx.setLineDash([3, 6]);
    if (p.sense > 0) ctx.strokeRect(r.x - 75, r.y - 75, 150, 150);
    ctx.setLineDash([]);
    X.dot(ctx, r.x, r.y, 18, "#fff", X.INK, 2.6);
    X.line(ctx, [[r.x, r.y], [r.x + Math.cos(r.angle) * 18, r.y + Math.sin(r.angle) * 18]], {color: X.INK, width: 2.6});
    const charge = X.lerp(f.battery[0], f.battery[1], p.act);
    X.tag(ctx, `Battery ${Math.max(0, Math.round(charge))}%`, 930, 24, {size: 15, fill: "#fff", stroke: charge < 35 ? X.ACT : "#8494ad", color: charge < 35 ? X.ACT : X.INK});
  };

  X.scenes.push({
    id: "vacuum", name: "Robot vacuum", mission: "Clean a flat on one battery charge while a cat keeps shedding.",
    method: "Probability map and route scoring", unit: "Each cycle is one short drive of up to five tiles.",
    twist: {label: "Spill rice in a clean room", note: "Rice is on the floor in the painted world. Look for it in the drawn mind."},
    spec: [["Performance", "Tiles cleaned, battery left to reach the dock"], ["Environment", "Partially observable, stochastic, sequential, dynamic, discrete"], ["Actuators", "Wheels and brush"], ["Sensors", "Dirt sensor for the nine nearest tiles, battery level"], ["Agent type", "Model-based and utility-based"], ["Human check", "People set no-go areas and clear hazards"]],
    look: "More dots mean more likely dirty. Hatching means never seen.",
    durations: [800, 900, 1500, 1500], build, world, mind,
    focus: (f, player) => (player.phase === 3 ? Math.max(...f.route.map(c => c.x)) * C + 25 : player.phase === 0 ? f.robot.x * C + 25 : player.phase === 2 ? Math.min(f.robot.x, ...f.picks.flatMap(t => t.path.map(c => c.x))) * C : undefined),
  });
})();
