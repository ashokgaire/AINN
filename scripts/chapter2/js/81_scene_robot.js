/* X-ray scene: campus delivery robot.
   Algorithm: lidar ray casting, constant-velocity tracking of people, then trajectory rollout
   (the "dynamic window" idea): imagine many short paths, reject unsafe ones, score the rest. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const M = 40; // pixels per metre
  const RANGE = 200;
  const SUB = 4; // physics substeps per one-second cycle
  const HORIZON = 8;
  const BODY = 15;
  const GOAL = {x: 925, y: 96};
  const BLOCKS = [
    {x: 190, y: 48, w: 220, h: 132, name: "Block A", roof: "#c9785c", side: "#a65b44"},
    {x: 232, y: 312, w: 176, h: 128, name: "Canteen", roof: "#d9a441", side: "#b38430"},
    {x: 618, y: 336, w: 214, h: 128, name: "Lab", roof: "#5f8fb4", side: "#476f90"},
    {x: 640, y: 40, w: 188, h: 108, name: "Library", roof: "#7d9a72", side: "#5f7b55"},
  ];
  const ROUND = [
    {x: 520, y: 246, r: 42, kind: "pond"},
    {x: 118, y: 236, r: 19, kind: "tree"},
    {x: 486, y: 88, r: 22, kind: "tree"},
    {x: 500, y: 424, r: 24, kind: "tree"},
    {x: 900, y: 268, r: 21, kind: "tree"},
    {x: 912, y: 424, r: 26, kind: "tree"},
    {x: 66, y: 96, r: 25, kind: "tree"},
  ];
  const WALKERS = [
    {path: [[452, 30], [446, 250], [452, 500]], speed: 34, shirt: "#e0574f"},
    {path: [[600, 500], [590, 240], [585, 20]], speed: 30, shirt: "#3f6fd1"},
    {path: [[560, 190], [860, 205], [985, 190]], speed: 26, shirt: "#8a56c2", reverse: true},
    {path: [[20, 330], [190, 270], [430, 262]], speed: 24, shirt: "#e69a2e", reverse: true},
    {path: [[870, 500], [868, 300], [862, 20]], speed: 30, shirt: "#2f9a78"},
  ];

  const clearance = (x, y) => {
    let best = Math.min(x, y, 1000 - x, 520 - y);
    for (const b of BLOCKS) {
      const dx = Math.max(b.x - x, 0, x - b.x - b.w);
      const dy = Math.max(b.y - y, 0, y - b.y - b.h);
      best = Math.min(best, dx || dy ? Math.hypot(dx, dy) : -1);
    }
    for (const c of ROUND) best = Math.min(best, Math.hypot(c.x - x, c.y - y) - c.r);
    return best;
  };

  /* Walking distance to the goal from every point of the campus map (known in advance). */
  const CELL = 20;
  let field = null;
  const distanceField = () => {
    if (field) return field;
    const w = 1000 / CELL;
    const h = 520 / CELL;
    const d = new Float64Array(w * h).fill(Infinity);
    const open = (cx, cy) => clearance((cx + 0.5) * CELL, (cy + 0.5) * CELL) > BODY + 9;
    d[Math.floor(GOAL.y / CELL) * w + Math.floor(GOAL.x / CELL)] = 0;
    for (let changed = true; changed; ) {
      changed = false;
      for (let cy = 0; cy < h; cy += 1) {
        for (let cx = 0; cx < w; cx += 1) {
          if (!open(cx, cy)) continue;
          for (let dy = -1; dy <= 1; dy += 1) {
            for (let dx = -1; dx <= 1; dx += 1) {
              if ((!dx && !dy) || !U.inside(w, h, cx + dx, cy + dy)) continue;
              const next = d[(cy + dy) * w + cx + dx] + Math.hypot(dx, dy) * CELL;
              if (next < d[cy * w + cx] - 1e-6) {
                d[cy * w + cx] = next;
                changed = true;
              }
            }
          }
        }
      }
    }
    field = (x, y) => {
      /* Bilinear blend of the finite neighbours keeps scores smooth. */
      const gx = x / CELL - 0.5;
      const gy = y / CELL - 0.5;
      let sum = 0;
      let weight = 0;
      for (let oy = 0; oy < 2; oy += 1) {
        for (let ox = 0; ox < 2; ox += 1) {
          const cx = Math.floor(gx) + ox;
          const cy = Math.floor(gy) + oy;
          if (!U.inside(w, h, cx, cy) || !Number.isFinite(d[cy * w + cx])) continue;
          const k = (1 - Math.abs(gx - cx)) * (1 - Math.abs(gy - cy)) + 1e-6;
          sum += k * d[cy * w + cx];
          weight += k;
        }
      }
      return weight ? sum / weight : 2000;
    };
    return field;
  };

  const castRay = (x, y, angle, people) => {
    const ux = Math.cos(angle);
    const uy = Math.sin(angle);
    let best = {d: RANGE, kind: null};
    const hit = (d, kind) => {
      if (d > 0 && d < best.d) best = {d, kind};
    };
    for (const b of BLOCKS) {
      const tx1 = (b.x - x) / ux;
      const tx2 = (b.x + b.w - x) / ux;
      const ty1 = (b.y - y) / uy;
      const ty2 = (b.y + b.h - y) / uy;
      const near = Math.max(Math.min(tx1, tx2), Math.min(ty1, ty2));
      const far = Math.min(Math.max(tx1, tx2), Math.max(ty1, ty2));
      if (near <= far) hit(near, "wall");
    }
    const circle = (cx, cy, r, kind) => {
      const fx = cx - x;
      const fy = cy - y;
      const along = fx * ux + fy * uy;
      const off = fx * fx + fy * fy - along * along;
      if (along > 0 && off < r * r) hit(along - Math.sqrt(r * r - off), kind);
    };
    ROUND.forEach(c => circle(c.x, c.y, c.r, "round"));
    people.forEach(p => circle(p.x, p.y, 11, p.id));
    return {angle, ...best, x: x + ux * best.d, y: y + uy * best.d};
  };

  const turnName = turn => {
    const size = Math.abs(turn);
    if (size < 0.01) return "straight";
    return `${size > 0.16 ? "sharp" : "gentle"} ${turn < 0 ? "left" : "right"}`;
  };
  const CANDIDATES = [];
  for (const speed of [1, 0.5]) for (const turn of [-0.3, -0.22, -0.15, -0.09, -0.04, 0, 0.04, 0.09, 0.15, 0.22, 0.3]) CANDIDATES.push({speed, turn});
  CANDIDATES.push({speed: 0, turn: 0}, {speed: 0, turn: -0.3}, {speed: 0, turn: 0.3});
  const nameOf = c => (c.speed === 0 ? (c.turn ? `Turn ${c.turn < 0 ? "left" : "right"} on the spot` : "Stop and wait") : `${c.speed === 1 ? "Full speed" : "Slow"}, ${turnName(c.turn)}`);

  const build = ({twistAt = null} = {}) => {
    const toGoal = distanceField();
    let robot = {x: 62, y: 448, a: -0.85};
    const people = WALKERS.map((w, i) => {
      const path = w.reverse ? [...w.path].reverse() : w.path;
      return {id: i, x: path[0][0], y: path[0][1], path, leg: 1, speed: w.speed, shirt: w.shirt, vx: 0, vy: 0};
    });
    const tracks = new Map();
    const frames = [];
    let lastTurn = 0;
    let waits = 0;
    let closest = Infinity;
    for (let cycle = 0; cycle < 60; cycle += 1) {
      if (cycle === twistAt) {
        const side = robot.y > 260 ? -1 : 1;
        const ahead = 128;
        const fx = Math.cos(robot.a);
        const fy = Math.sin(robot.a);
        let from = [robot.x + fx * ahead - fy * 84 * side, robot.y + fy * ahead + fx * 84 * side];
        let to = [robot.x + fx * ahead + fy * 420 * side, robot.y + fy * ahead - fx * 420 * side];
        if (clearance(...from) < 12) [from, to] = [[robot.x + fx * ahead + fy * 84 * side, robot.y + fy * ahead - fx * 84 * side], [robot.x + fx * ahead - fy * 420 * side, robot.y + fy * ahead + fx * 420 * side]];
        /* Walk until the next building or the edge of the campus. */
        const reach = Math.hypot(to[0] - from[0], to[1] - from[1]);
        let d = 0;
        while (d < reach && (d < 60 || clearance(X.lerp(from[0], to[0], d / reach), X.lerp(from[1], to[1], d / reach)) > 10)) d += 5;
        to = [X.lerp(from[0], to[0], d / reach), X.lerp(from[1], to[1], d / reach)];
        people.push({id: 90, x: from[0], y: from[1], path: [from, to], leg: 1, speed: 46, shirt: "#111f3d", vx: 0, vy: 0, sudden: true});
      }
      const peopleBefore = people.map(p => ({...p}));
      /* Sense: 72 lidar rays. A person is detected when at least one ray touches them. */
      const rays = Array.from({length: 72}, (_, i) => castRay(robot.x, robot.y, robot.a + (i / 72) * Math.PI * 2, people));
      const seen = people.filter(p => rays.some(r => r.kind === p.id));
      /* Believe: two sightings give a velocity; a lost person fades out over three seconds. */
      for (const p of seen) {
        const old = tracks.get(p.id);
        const fresh = old && old.age === 0;
        tracks.set(p.id, {id: p.id, x: p.x, y: p.y, vx: fresh ? p.x - old.x : 0, vy: fresh ? p.y - old.y : 0, known: Boolean(fresh), age: 0, blur: fresh ? 4 : 13});
      }
      for (const [id, track] of tracks) {
        if (seen.some(p => p.id === id)) continue;
        track.age += 1;
        track.x += track.vx;
        track.y += track.vy;
        track.blur += 12;
        if (track.age > 3) tracks.delete(id);
      }
      const believed = [...tracks.values()].map(t => ({...t}));
      /* Weigh: roll every candidate two seconds into the believed future. */
      const start = toGoal(robot.x, robot.y);
      const imagined = CANDIDATES.map(c => {
        let {x, y, a} = robot;
        const points = [[x, y]];
        let nearest = Infinity;
        let blockedAt = null;
        let reason = "";
        for (let k = 1; k <= HORIZON; k += 1) {
          a += c.turn;
          x += Math.cos(a) * 13 * c.speed;
          y += Math.sin(a) * 13 * c.speed;
          points.push([x, y]);
          if (c.speed && !blockedAt && clearance(x, y) < BODY + 3) {
            blockedAt = [x, y];
            reason = "hits a wall";
          }
          for (const t of believed) {
            const gap = Math.hypot(t.x + (t.vx * k) / SUB - x, t.y + (t.vy * k) / SUB - y) - t.blur * 0.4 - (t.known ? 0 : k * 3);
            nearest = Math.min(nearest, gap);
            if (c.speed && !blockedAt && gap < 33) {
              blockedAt = [x, y];
              reason = "too close to a person";
            }
          }
          if (blockedAt) break;
        }
        const gain = (start - toGoal(x, y)) / 10;
        /* Credit for ending up pointed the right way, so turning on the spot can be worth it. */
        const facing = U.clamp((toGoal(x, y) - toGoal(x + Math.cos(a) * 34, y + Math.sin(a) * 34)) / 10, -3.5, 3.5) * 0.5;
        const crowding = nearest < 70 ? (70 - nearest) * 0.09 : 0;
        const jerk = Math.abs(c.turn - lastTurn) * 5;
        return {...c, points, blockedAt, reason, score: blockedAt ? -Infinity : gain + facing - crowding - (c.speed ? jerk : 0.6 + Math.abs(c.turn) * 0.5)};
      });
      const ranked = imagined.filter(c => !c.blockedAt).sort((a, b) => b.score - a.score);
      const chosen = ranked[0];
      const rejected = imagined.filter(c => c.blockedAt);
      const before = {...robot};
      /* Act: one second passes for everybody. */
      const track = [[robot.x, robot.y, robot.a]];
      let braked = false;
      const walk = people.map(p => [[p.x, p.y]]);
      for (let k = 0; k < SUB; k += 1) {
        robot = {a: robot.a + chosen.turn, x: 0, y: 0, px: robot.x, py: robot.y};
        robot.x = robot.px + Math.cos(robot.a) * 13 * chosen.speed;
        robot.y = robot.py + Math.sin(robot.a) * 13 * chosen.speed;
        /* A plain reflex guards the plan: never roll closer to someone already this near. */
        if (people.some(p => Math.hypot(p.x - robot.x, p.y - robot.y) < 35 && Math.hypot(p.x - robot.x, p.y - robot.y) < Math.hypot(p.x - robot.px, p.y - robot.py))) {
          robot.x = robot.px;
          robot.y = robot.py;
          if (chosen.speed) braked = true;
        }
        track.push([robot.x, robot.y, robot.a]);
        people.forEach((p, i) => {
          const target = p.path[p.leg];
          if (target) {
            const gap = Math.hypot(target[0] - p.x, target[1] - p.y);
            const stride = p.speed / SUB;
            const nx = p.x + ((target[0] - p.x) / (gap || 1)) * Math.min(stride, gap);
            const ny = p.y + ((target[1] - p.y) / (gap || 1)) * Math.min(stride, gap);
            const meets = Math.hypot(nx - robot.x, ny - robot.y) < 34 && Math.hypot(nx - robot.x, ny - robot.y) < Math.hypot(p.x - robot.x, p.y - robot.y);
            if (!meets) {
              p.x = nx;
              p.y = ny;
            } else if (!p.wait) {
              /* People walk around a robot that is in their way, on the side they are already on. */
              const goal = p.path[p.path.length - 1];
              const far = Math.hypot(goal[0] - p.x, goal[1] - p.y) || 1;
              const ux = (goal[0] - p.x) / far;
              const uy = (goal[1] - p.y) / far;
              const way = side => [[p.x - uy * 46 * side - ux * 6, p.y + ux * 46 * side - uy * 6], [robot.x - uy * 50 * side + ux * 60, robot.y + ux * 50 * side + uy * 60]];
              const side = [1, -1].sort((m, n) => (p.tried === m ? 1 : p.tried === n ? -1 : Math.hypot(way(n)[0][0] - robot.x, way(n)[0][1] - robot.y) - Math.hypot(way(m)[0][0] - robot.x, way(m)[0][1] - robot.y)))[0];
              p.path = [...p.path.slice(0, p.leg), ...way(side), goal];
              p.tried = side;
              p.wait = 6;
            } else p.wait -= 1;
            if (gap <= stride) p.leg += 1;
          }
          walk[i].push([p.x, p.y]);
          closest = Math.min(closest, Math.hypot(p.x - robot.x, p.y - robot.y));
        });
      }
      robot = {x: robot.x, y: robot.y, a: robot.a};
      /* People who reach the end of their walk go indoors or leave the campus. */
      for (let i = people.length - 1; i >= 0; i -= 1) if (people[i].leg >= people[i].path.length) people.splice(i, 1);
      lastTurn = chosen.speed ? chosen.turn : 0;
      if (!chosen.speed && !chosen.turn) waits += 1;
      const nearestRay = rays.reduce((a, b) => (b.d < a.d ? b : a));
      const bearing = ((nearestRay.angle - before.a + Math.PI * 3) % (Math.PI * 2)) - Math.PI;
      const where = Math.abs(bearing) < 0.6 ? "ahead" : Math.abs(bearing) > 2.5 ? "behind" : bearing < 0 ? "to its left" : "to its right";
      const moving = believed.filter(t => t.known && Math.hypot(t.vx, t.vy) > 4);
      const options = [];
      const push = (c, extra = {}) => {
        const label = nameOf(c);
        if (!options.some(o => o.label === label)) options.push({label, value: c.score, ...extra});
      };
      push(chosen, {chosen: true});
      for (const c of ranked.slice(1)) if (options.length < 3) push(c);
      const person = rejected.find(c => c.reason.startsWith("too")) || rejected[0];
      if (person) push(person, {rejected: person.reason});
      frames.push({
        robot: before, track, walk, people: peopleBefore, rays, seen: seen.map(p => p.id), believed, imagined, chosen,
        percept: seen.length ? `${X.plural(seen.length, "person", "people")}, ${U.fmt(nearestRay.d / M, 1)} m` : `Nothing near, ${U.fmt(nearestRay.d / M, 1)} m`,
        action: nameOf(chosen).replace("Full speed, ", "Go ").replace("Slow, ", "Slow "),
        options,
        say: {
          sense: `72 laser rays. The nearest surface is ${U.fmt(nearestRay.d / M, 1)} m ${where}, and ${seen.length ? X.plural(seen.length, "person is", "people are") + " in range." : "nobody is in range."}`,
          believe: !believed.length
            ? "No people on its map. It knows the buildings from a stored plan."
            : moving.length
              ? `Tracks ${X.plural(believed.length, "person", "people")} and predicts where each will be in two seconds.`
              : `${X.plural(believed.length, "new person", "new people")}. One sighting gives a position but no speed yet, so it keeps extra distance.`,
          weigh: `Imagines ${CANDIDATES.length} short paths and rejects ${rejected.length}${person && person.reason.startsWith("too") ? ", some because a person would be in the way" : rejected.length ? " that clip a wall or tree" : ""}.`,
          act: braked ? `${nameOf(chosen)}, but a bumper reflex stops the wheels early because someone came too close.` : chosen.speed ? `${nameOf(chosen)} for one second. Everyone else moves too.` : chosen.turn ? `${nameOf(chosen)} to face a better way.` : "Waits one second and lets the person pass.",
        },
      });
      if (Math.hypot(robot.x - GOAL.x, robot.y - GOAL.y) < 34) break;
    }
    const arrived = Math.hypot(robot.x - GOAL.x, robot.y - GOAL.y) < 34;
    return {
      frames, closest,
      end: {
        ok: arrived,
        text: arrived
          ? `Delivered in ${frames.length} seconds with ${waits ? X.plural(waits, "stop") : "no stops"}. Closest approach to a person: ${U.fmt((closest - BODY - 9) / M, 1)} m.`
          : "Out of time. A supervisor takes over a robot that cannot make progress.",
      },
    };
  };

  /* ---------- painted world ---------- */
  const paintTree = (ctx, c, i) => {
    X.dot(ctx, c.x + 7, c.y + 9, c.r, "#2c4a3430");
    X.dot(ctx, c.x, c.y, c.r, "#4d8a57");
    for (let k = 0; k < 6; k += 1) {
      const a = X.hash(i * 9 + k) * 7;
      X.dot(ctx, c.x + Math.cos(a) * c.r * 0.5, c.y + Math.sin(a) * c.r * 0.5, c.r * 0.42, k % 2 ? "#5f9d64" : "#437c50");
    }
  };
  const paintPerson = (ctx, x, y, a, shirt, stride) => {
    ctx.save();
    ctx.translate(x, y);
    ctx.beginPath();
    ctx.ellipse(4, 6, 12, 9, 0, 0, 7);
    ctx.fillStyle = "#1c2b4b26";
    ctx.fill();
    ctx.rotate(a);
    const swing = Math.sin(stride * Math.PI * 2) * 4.5;
    ctx.fillStyle = "#2d3a55";
    ctx.beginPath();
    ctx.ellipse(swing, -4, 5.5, 3, 0, 0, 7);
    ctx.ellipse(-swing, 4, 5.5, 3, 0, 0, 7);
    ctx.fill();
    ctx.fillStyle = shirt;
    ctx.beginPath();
    ctx.ellipse(0, 0, 6, 11, 0, 0, 7);
    ctx.fill();
    X.dot(ctx, 0, 0, 5.4, "#3a2a22");
    ctx.restore();
  };
  const paintRobot = (ctx, x, y, a) => {
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(a);
    ctx.fillStyle = "#1c2b4b30";
    X.rr(ctx, -15, -10, 34, 28, 7);
    ctx.fill();
    ctx.fillStyle = "#27365a";
    for (const wy of [-15, 10]) for (const wx of [-14, 4]) {
      X.rr(ctx, wx, wy, 10, 5, 2);
      ctx.fill();
    }
    ctx.fillStyle = "#ffffff";
    X.rr(ctx, -17, -12, 34, 24, 7);
    ctx.fill();
    ctx.fillStyle = X.ACT;
    X.rr(ctx, -13, -8, 17, 16, 3);
    ctx.fill();
    X.dot(ctx, 10, 0, 4.5, "#27365a");
    X.dot(ctx, 10, 0, 1.8, "#7fe0dc");
    ctx.restore();
  };
  const robotAt = (f, act) => {
    const k = X.ease(act) * SUB;
    const i = Math.min(SUB - 1, Math.floor(k));
    const [x0, y0, a0] = f.track[i];
    const [x1, y1, a1] = f.track[i + 1];
    return {x: X.lerp(x0, x1, k - i), y: X.lerp(y0, y1, k - i), a: X.lerp(a0, a1, k - i)};
  };
  const personAt = (f, i, act) => {
    const path = f.walk[i];
    const k = X.ease(act) * SUB;
    const j = Math.min(SUB - 1, Math.floor(k));
    const [x0, y0] = path[j];
    const [x1, y1] = path[j + 1];
    return {x: X.lerp(x0, x1, k - j), y: X.lerp(y0, y1, k - j), a: Math.atan2(y1 - y0, x1 - x0 || 1e-6)};
  };
  const inRange = r => r.d < RANGE - 0.5;

  const world = (ctx, f, p, k) => {
    ctx.fillStyle = "#a9c99a";
    ctx.fillRect(0, 0, 1000, 520);
    for (let i = 0; i < 260; i += 1) {
      ctx.fillStyle = i % 2 ? "#9dbf8e" : "#b4d1a5";
      ctx.fillRect(X.hash(i) * 1000, X.hash(i + 500) * 520, 7, 2.5);
    }
    const pave = [
      [[40, 520], [64, 446], [208, 300], [300, 232], [430, 206], [560, 176], [700, 186], [812, 190], [890, 150], [925, 96], [925, 0]],
      [[450, 0], [450, 520]], [[590, 0], [590, 520]], [[866, 520], [866, 180]], [[240, 262], [120, 296], [0, 330]],
    ];
    pave[0] = X.smooth(pave[0]);
    pave.forEach(line => X.line(ctx, line, {color: "#cdbfa4", width: 74, cap: "butt"}));
    X.dot(ctx, 520, 246, 78, "#cdbfa4");
    pave.forEach(line => X.line(ctx, line, {color: "#ddd1ba", width: 66, cap: "butt"}));
    X.dot(ctx, 520, 246, 74, "#ddd1ba");
    ctx.fillStyle = "#cfc2a8";
    for (let i = 0; i < 190; i += 1) {
      const line = pave[i % pave.length];
      const at = X.along(line, X.hash(i * 3));
      ctx.fillRect(at.x + (X.hash(i * 5) - 0.5) * 54, at.y + (X.hash(i * 7) - 0.5) * 54, 9, 2);
    }
    BLOCKS.forEach(b => {
      ctx.fillStyle = "#22303f2b";
      ctx.beginPath();
      ctx.moveTo(b.x, b.y + b.h);
      ctx.lineTo(b.x + 16, b.y + b.h + 18);
      ctx.lineTo(b.x + b.w + 16, b.y + b.h + 18);
      ctx.lineTo(b.x + b.w + 16, b.y + 18);
      ctx.lineTo(b.x + b.w, b.y);
      ctx.closePath();
      ctx.fill();
      ctx.fillStyle = b.side;
      ctx.fillRect(b.x, b.y, b.w, b.h);
      ctx.fillStyle = b.roof;
      ctx.fillRect(b.x + 6, b.y + 6, b.w - 12, b.h - 12);
      ctx.fillStyle = "#ffffff30";
      ctx.fillRect(b.x + 6, b.y + 6, b.w - 12, (b.h - 12) / 2);
      ctx.fillStyle = b.side;
      for (let i = 0; i < 3; i += 1) ctx.fillRect(b.x + b.w - 46 + i * 10, b.y + 16, 6, 16);
      X.text(ctx, b.name, b.x + b.w / 2, b.y + b.h / 2 + 4, {size: 19, weight: 700, color: "#fff", align: "center"});
    });
    ROUND.forEach((c, i) => {
      if (c.kind === "tree") return paintTree(ctx, c, i);
      X.dot(ctx, c.x + 5, c.y + 7, c.r, "#22303f2b");
      X.dot(ctx, c.x, c.y, c.r, "#b7aa90");
      X.dot(ctx, c.x, c.y, c.r - 7, "#6fb6cf");
      X.dot(ctx, c.x, c.y, c.r - 18, null, "#a4d8e6", 2);
      X.dot(ctx, c.x, c.y, 5, "#eaf8fb");
    });
    ctx.fillStyle = "#fff";
    X.rr(ctx, GOAL.x - 27, GOAL.y - 27, 54, 54, 10);
    ctx.fill();
    ctx.strokeStyle = X.ACT;
    ctx.lineWidth = 4;
    ctx.stroke();
    X.text(ctx, "Drop", GOAL.x, GOAL.y + 1, {size: 16, weight: 750, color: X.ACT, align: "center"});
    const at = robotAt(f, p.act);
    const reach = X.out(p.sense);
    if (p.sense > 0 && p.act < 1) {
      ctx.save();
      ctx.globalAlpha = (1 - p.act) * (0.9 - 0.45 * p.believe);
      f.rays.forEach(r => {
        const d = r.d * reach;
        const ex = f.robot.x + Math.cos(r.angle) * d;
        const ey = f.robot.y + Math.sin(r.angle) * d;
        X.line(ctx, [[f.robot.x, f.robot.y], [ex, ey]], {color: "#08787f", width: 1.2, alpha: 0.5});
        if (reach > 0.95 && inRange(r)) X.dot(ctx, ex, ey, 3.2, typeof r.kind === "number" ? X.ACT : "#08787f");
      });
      ctx.restore();
    }
    f.people.forEach((person, i) => {
      const pos = personAt(f, i, p.act);
      paintPerson(ctx, pos.x, pos.y, pos.a, person.shirt, k.cycle + p.act);
      if (person.sudden && k.cycle <= k.twistAt + 1) X.tag(ctx, "Steps out", pos.x, pos.y - 28, {size: 14, fill: X.INK, color: "#fff"});
    });
    paintRobot(ctx, at.x, at.y, at.a);
  };

  /* ---------- ink mind ---------- */
  const mind = (ctx, f, p) => {
    ctx.fillStyle = X.PAPER;
    ctx.fillRect(0, 0, 1000, 520);
    BLOCKS.forEach(b => {
      ctx.beginPath();
      ctx.rect(b.x, b.y, b.w, b.h);
      X.hatch(ctx, b, {color: "#c6d1e0", gap: 11});
      ctx.strokeStyle = "#8494ad";
      ctx.lineWidth = 1.6;
      ctx.strokeRect(b.x, b.y, b.w, b.h);
      X.text(ctx, b.name, b.x + b.w / 2, b.y + b.h / 2 + 4, {size: 17, weight: 600, color: X.SOFT, align: "center", halo: X.PAPER});
    });
    ROUND.forEach(c => X.dot(ctx, c.x, c.y, c.r, "#eef2f8", "#8494ad", 1.6));
    X.dot(ctx, GOAL.x, GOAL.y, 24, null, X.ACT, 2.5);
    X.dot(ctx, GOAL.x, GOAL.y, 14, null, X.ACT, 2.5);
    X.dot(ctx, GOAL.x, GOAL.y, 5, X.ACT);
    const at = robotAt(f, p.act);
    ctx.save();
    ctx.setLineDash([3, 7]);
    X.dot(ctx, f.robot.x, f.robot.y, RANGE, null, "#9fb4cc", 1.3);
    ctx.restore();
    /* Only what the rays touched exists for the robot right now. */
    const points = X.seg(p.sense, 0.5, 1);
    f.rays.forEach(r => {
      if (inRange(r)) X.dot(ctx, r.x, r.y, 3.4 * points, typeof r.kind === "number" ? X.ACT : X.SENSE);
    });
    if (p.believe > 0) {
      f.believed.forEach((t, i) => {
        const show = X.seg(p.believe, i * 0.12, 0.55 + i * 0.12);
        ctx.save();
        ctx.globalAlpha = show * (1 - 0.6 * p.act);
        /* Predicted positions spread out as the prediction gets older. */
        for (let k = HORIZON; k >= 1; k -= 1) {
          const grow = X.seg(p.believe, 0.35 + k * 0.04, 0.65 + k * 0.04);
          const r = (12 + t.blur * 0.4 + k * 2.4) * grow;
          const cx = t.x + (t.vx * k) / SUB;
          const cy = t.y + (t.vy * k) / SUB;
          if (k % 2 === 0) X.stipple(ctx, cx - r, cy - r, r * 2, r * 2, 0.34 - k * 0.028, {color: X.BELIEVE, r: 1.4, gap: 5, seed: k + i * 10});
        }
        X.dot(ctx, t.x, t.y, 12, "#fff", X.BELIEVE, 2.4);
        if (t.known) {
          const tip = [t.x + t.vx * 1.5, t.y + t.vy * 1.5];
          X.line(ctx, [[t.x, t.y], tip], {color: X.BELIEVE, width: 2.4});
          X.head(ctx, [t.x, t.y], tip, 10, X.BELIEVE);
        } else X.text(ctx, "?", t.x, t.y + 1, {size: 16, weight: 800, color: X.BELIEVE, align: "center"});
        ctx.restore();
      });
    }
    if (p.weigh > 0) {
      const grow = X.seg(p.weigh, 0, 0.5);
      const judge = X.seg(p.weigh, 0.5, 0.75);
      const settle = X.seg(p.weigh, 0.72, 1);
      const fade = 1 - p.act;
      const scores = f.imagined.filter(c => !c.blockedAt).map(c => c.score);
      const low = Math.min(...scores);
      const high = Math.max(...scores);
      f.imagined.forEach(c => {
        if (c === f.chosen) return;
        const part = X.part(c.points, grow);
        if (c.blockedAt) {
          X.line(ctx, part, {color: judge > 0 ? X.ACT : X.WEIGH, width: 1.6, dash: [5, 5], alpha: (0.75 - 0.4 * settle) * fade});
          if (judge > 0) {
            ctx.globalAlpha = judge * (1 - 0.45 * settle) * fade;
            X.cross(ctx, c.blockedAt[0], c.blockedAt[1], 4.5, X.ACT, 2.2);
            ctx.globalAlpha = 1;
          }
        } else {
          const q = high > low ? (c.score - low) / (high - low) : 1;
          X.line(ctx, part, {color: X.WEIGH, width: 1.4 + 2.4 * q * judge, alpha: (0.35 + 0.35 * q) * (1 - 0.55 * settle) * fade});
        }
      });
      const best = f.chosen.points;
      X.line(ctx, X.part(best, grow), {color: X.WEIGH, width: 2 + 5 * settle});
      if (grow >= 1 && f.chosen.speed) X.head(ctx, best[best.length - 2], best[best.length - 1], 9 + 7 * settle, X.WEIGH);
      if (settle > 0.3 && p.act < 0.2) X.tag(ctx, nameOf(f.chosen), at.x, at.y + (at.y < 440 ? 44 : -44), {size: 16, fill: X.WEIGH, color: "#fff", alpha: X.seg(settle, 0.3, 0.8) * (1 - p.act * 5)});
    }
    ctx.save();
    ctx.translate(at.x, at.y);
    ctx.rotate(at.a);
    ctx.beginPath();
    ctx.moveTo(19, 0);
    ctx.lineTo(-13, 13);
    ctx.lineTo(-7, 0);
    ctx.lineTo(-13, -13);
    ctx.closePath();
    ctx.fillStyle = "#fff";
    ctx.fill();
    ctx.strokeStyle = X.INK;
    ctx.lineWidth = 2.6;
    ctx.lineJoin = "round";
    ctx.stroke();
    ctx.restore();
  };

  X.scenes.push({
    id: "robot", name: "Delivery robot", mission: "Carry a library book across campus and never touch anyone.",
    method: "Trajectory rollout", unit: "Each cycle is one second.",
    twist: {label: "Make a student step out", note: "A student steps out in front of the robot."},
    spec: [["Performance", "Book delivered, no contact, little waiting"], ["Environment", "Partially observable, stochastic, dynamic, continuous, many agents"], ["Actuators", "Wheel motors"], ["Sensors", "360 degree lidar with 5 m range, stored building plan"], ["Agent type", "Utility-based with an internal model of moving people"], ["Human check", "A supervisor takes over when the robot cannot make progress"]],
    look: "People out of laser range walk in the painted world but are missing from the drawn one.",
    durations: [900, 1000, 1500, 800], build, world, mind,
    /* Open on the whole campus, then follow the robot closely. */
    camera: (f, p, player, frames) => {
      const at = robotAt(f, p.act);
      const near = player.cycle ? 1 : X.ease(X.seg(p.sense + p.believe, 0.6, 2));
      const z = X.lerp(1, 1.62, near * (player.cycle === frames.length - 1 ? 1 - X.ease(X.seg(p.act, 0.5, 1)) : 1));
      return {x: at.x, y: at.y, z};
    },
  });
})();
