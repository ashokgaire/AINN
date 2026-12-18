/* X-ray scene: smart irrigation.
   Algorithm: filter noisy soil readings into a belief (mean and spread), then compare the expected
   cost of four water amounts over the rain and no-rain futures (one-step expected utility). */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const PLOTS = [
    {name: "Rice", lo: 58, hi: 84, use: 9, start: 70},
    {name: "Tomato", lo: 44, hi: 70, use: 8, start: 50},
    {name: "Maize", lo: 36, hi: 62, use: 7, start: 54},
    {name: "Mustard", lo: 26, hi: 52, use: 5, start: 36},
  ];
  const LITRES = [0, 10, 20, 30];
  const PER_LITRE = 0.8; // moisture points per litre
  const RAIN = 20; // moisture points from a rainy day
  const DAYS = 10;
  const FORECAST = [0.1, 0.2, 0.7, 0.8, 0.3, 0.1, 0.1, 0.6, 0.2, 0.1];
  const WEATHER = [0, 0, 0, 1, 0, 0, 0, 1, 0, 0]; // day 3 is forecast wet and stays dry
  const W = 236;
  const GAP = 12;
  const left = i => 10 + i * (W + GAP);
  const TOP = 262;
  const DEEP = 224;
  const yOf = m => TOP + DEEP - (U.clamp(m, 0, 100) / 100) * DEEP;

  /* Cost of ending a day at moisture m: distance outside the crop's comfort band, squared. */
  const stress = (m, plot) => {
    const out = m < plot.lo ? plot.lo - m : m > plot.hi ? m - plot.hi : 0;
    return (out * out) / 12;
  };
  const build = ({twistAt = null} = {}) => {
    const rng = U.rng(21);
    const noise = () => (rng() + rng() + rng() - 1.5) * 5;
    const soil = PLOTS.map(p => p.start);
    let belief = PLOTS.map(() => ({mean: 50, sd: 22}));
    const frames = [];
    let water = 0;
    const dry = PLOTS.map(() => 0);
    let saved = 0;
    for (let day = 0; day < DAYS; day += 1) {
      const broken = twistAt !== null && day >= twistAt ? 1 : -1;
      const rainChance = FORECAST[day];
      const readings = soil.map((m, i) => {
        const n = noise();
        return Math.round(i === broken ? 61 + n * 0.3 : U.clamp(m + n, 0, 100));
      });
      const prior = belief.map(b => ({...b}));
      belief = belief.map((b, i) => {
        const gain = (b.sd * b.sd) / (b.sd * b.sd + 25);
        return {mean: b.mean + gain * (readings[i] - b.mean), sd: Math.sqrt((1 - gain) * b.sd * b.sd)};
      });
      const weigh = (plot, i, rainChance) =>
        LITRES.map(l => {
          const dry = U.clamp(belief[i].mean + l * PER_LITRE - plot.use, 0, 100);
          const wet = U.clamp(dry + RAIN, 0, 100);
          /* Looking a second dry day ahead stops it from waiting until the crop already suffers. */
          const cost = (1 - rainChance) * (stress(dry, plot) + 0.6 * stress(dry - plot.use, plot)) + rainChance * (stress(wet, plot) + 0.6 * stress(wet - plot.use, plot)) + l * 0.12;
          return {l, dry, wet, cost};
        });
      const cheapest = list => list.reduce((a, b) => (b.cost < a.cost ? b : a));
      const choices = PLOTS.map((plot, i) => weigh(plot, i, rainChance));
      const best = choices.map(cheapest);
      /* What would it have poured without a forecast? */
      best.forEach((b, i) => (saved += Math.max(0, cheapest(weigh(PLOTS[i], i, 0)).l - b.l)));
      const rained = WEATHER[day];
      const before = [...soil];
      soil.forEach((m, i) => {
        soil[i] = U.clamp(m + best[i].l * PER_LITRE - PLOTS[i].use + (rained ? RAIN : 0), 2, 100);
        water += best[i].l;
        if (soil[i] < PLOTS[i].lo - 4) dry[i] += 1;
      });
      /* Show the plot where the decision mattered most. */
      const talk = choices.map((c, i) => ({i, spread: Math.max(...c.map(o => o.cost)) - Math.min(...c.map(o => o.cost)), l: best[i].l})).sort((a, b) => b.l - a.l || b.spread - a.spread)[0].i;
      const options = choices[talk].map(c => ({label: `${PLOTS[talk].name}: ${c.l ? c.l + " litres" : "no water"}`, cost: c.cost, chosen: c === best[talk]}));
      const worst = Math.max(...options.map(o => o.cost));
      const lowest = PLOTS.map((plot, i) => ({i, room: belief[i].mean - plot.lo})).sort((a, b) => a.room - b.room)[0];
      const watered = best.map((b, i) => (b.l ? `${PLOTS[i].name.toLowerCase()} ${b.l} L` : "")).filter(Boolean);
      const gapNow = Math.max(...soil.map((_, i) => Math.abs(before[i] - belief[i].mean)));
      frames.push({
        day, before, after: [...soil], readings, prior, belief, choices, best, rainChance, rained, broken, talk,
        percept: `${readings.join(", ")}%`,
        action: watered.length ? `Water ${watered.join(", ")}` : "Keep valves shut",
        options: options.sort((a, b) => a.cost - b.cost).slice(0, 3).map(o => ({label: o.label, value: Math.max(0.02, 1 - (o.cost - options[0].cost) / (worst - options[0].cost + 1e-9)) * 10, show: `cost ${U.fmt(o.cost, 1)}`, chosen: o.chosen})),
        say: {
          sense: `Four probes read ${readings.join(", ")} percent. The forecast gives a ${Math.round(rainChance * 100)}% chance of rain.`,
          believe: day === 0 ? "One noisy reading each, so the estimates are still wide." : `Blends each reading with yesterday's estimate. ${PLOTS[lowest.i].name} is closest to running dry.${broken >= 0 && gapNow > 12 ? " The tomato estimate is far from the truth." : ""}`,
          weigh: "For each plot it imagines four water amounts, each with and without rain, and adds crop stress to the price of water.",
          act: `${watered.length ? `Opens valves: ${watered.join(", ")}.` : "Keeps every valve shut."} ${rained ? "Then it rains." : rainChance >= 0.6 ? "The rain never comes." : "The day stays dry."}`,
        },
      });
      belief = belief.map((b, i) => ({mean: U.clamp(b.mean + best[i].l * PER_LITRE - PLOTS[i].use + (rained ? RAIN : 0), 0, 100), sd: Math.sqrt(b.sd * b.sd + 12)}));
    }
    const stressed = dry.reduce((a, b) => a + b, 0);
    return {
      frames, stressed, water,
      end: twistAt !== null
        ? dry[1]
          ? {ok: false, text: `The tomatoes spent ${X.plural(dry[1], "day")} too dry. Every decision was rational for the reading the agent received, and the reading was false.`}
          : {ok: true, text: "The ten days ended before the false reading did any harm. Restart and break the probe earlier."}
        : {ok: stressed <= 2, text: `Ten days, ${water} litres. ${stressed ? `Crops were too dry on ${X.plural(stressed, "plot-day")}.` : "Every crop stayed in its comfort band."} Trusting the forecast saved ${saved} litres.`},
    };
  };

  /* ---------- painted field ---------- */
  const crop = (ctx, i, x, y, droop, seed) => {
    const lean = (X.hash(seed) - 0.5) * 8;
    const green = droop > 0.5 ? "#b39a4c" : droop > 0.2 ? "#8ba24a" : "#4f9447";
    const stem = (h, w) => {
      ctx.strokeStyle = green;
      ctx.lineWidth = w;
      ctx.lineCap = "round";
      ctx.beginPath();
      ctx.moveTo(x, y);
      ctx.quadraticCurveTo(x + lean * 0.3, y - h * 0.7, x + lean + droop * 18, y - h * (1 - droop * 0.35));
      ctx.stroke();
      return [x + lean + droop * 18, y - h * (1 - droop * 0.35)];
    };
    if (i === 0) {
      for (let b = -2; b <= 2; b += 1) {
        ctx.strokeStyle = b % 2 ? green : "#6bab55";
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        ctx.moveTo(x + b, y);
        ctx.quadraticCurveTo(x + b * 3, y - 24, x + b * 7 + droop * 12, y - 38 + Math.abs(b) * 5 + droop * 18);
        ctx.stroke();
      }
    } else if (i === 1) {
      const [tx, ty] = stem(58, 3.4);
      X.dot(ctx, tx, ty + 10, 13, green);
      X.dot(ctx, tx - 9, ty + 22, 11, green);
      X.dot(ctx, tx + 9, ty + 25, 11, green);
      if (droop < 0.6) [[-7, 17], [8, 28], [1, 32]].forEach(([a, b]) => X.dot(ctx, tx + a, ty + b, 4.6, "#d8412f"));
    } else if (i === 2) {
      const [tx, ty] = stem(84, 4.4);
      ctx.strokeStyle = green;
      ctx.lineWidth = 5;
      [[-1, 24], [1, 36], [-1, 48], [1, 60]].forEach(([side, up]) => {
        ctx.beginPath();
        ctx.moveTo(x + lean * 0.3, y - up + droop * 8);
        ctx.quadraticCurveTo(x + side * 14, y - up - 14 + droop * 16, x + side * 23, y - up + 2 + droop * 18);
        ctx.stroke();
      });
      X.line(ctx, [[tx, ty], [tx, ty - 11]], {color: "#d9b24c", width: 5});
    } else {
      const [tx, ty] = stem(54, 2.8);
      for (let d = 0; d < 7; d += 1) X.dot(ctx, tx + (X.hash(seed + d) - 0.5) * 19, ty + (X.hash(seed + d + 9) - 0.5) * 17, 3.8, droop > 0.4 ? "#cdb55c" : "#f2cb2e");
    }
  };
  const soilColor = m => {
    const t = U.clamp(m / 100, 0, 1);
    const mix = (a, b) => Math.round(X.lerp(a, b, t));
    return `rgb(${mix(204, 78)},${mix(168, 50)},${mix(122, 36)})`;
  };
  const world = (ctx, f, p) => {
    const t = X.ease(p.act);
    const wet = f.rained ? X.seg(p.act, 0.35, 1) : 0;
    const overcast = f.rained ? X.seg(p.act, 0.05, 0.4) : f.rainChance * 0.35;
    ctx.fillStyle = "#bfe0ee";
    ctx.fillRect(0, 0, 1000, TOP);
    ctx.fillStyle = `rgba(110,128,150,${0.62 * overcast})`;
    ctx.fillRect(0, 0, 1000, TOP);
    ctx.globalAlpha = 1 - overcast * 0.85;
    X.dot(ctx, 150 + 700 * t, 86 - Math.sin(Math.PI * t) * 34, 46, "#fff1b850");
    X.dot(ctx, 150 + 700 * t, 86 - Math.sin(Math.PI * t) * 34, 29, "#ffdc6b");
    ctx.globalAlpha = 1;
    const clouds = Math.round(2 + f.rainChance * 5);
    for (let c = 0; c < clouds; c += 1) {
      const x = ((X.hash(c + 4) * 1100 + (f.day + t) * 70) % 1180) - 90;
      const y = 40 + X.hash(c + 17) * 52;
      const tone = f.rained ? `rgb(${X.lerp(250, 132, overcast)},${X.lerp(252, 146, overcast)},${X.lerp(255, 164, overcast)})` : "#f6fafc";
      [[0, 0, 23], [25, 5, 19], [-25, 6, 18], [9, -13, 19]].forEach(([a, b, r]) => X.dot(ctx, x + a, y + b, r, tone));
    }
    ctx.fillStyle = "#a9c59a";
    ctx.beginPath();
    ctx.moveTo(0, TOP);
    for (let x = 0; x <= 1000; x += 40) ctx.lineTo(x, 196 - Math.sin(x / 130) * 16 - Math.sin(x / 57) * 7);
    ctx.lineTo(1000, TOP);
    ctx.fill();
    PLOTS.forEach((plot, i) => {
      const m = X.lerp(f.before[i], f.after[i], t);
      const x = left(i);
      ctx.fillStyle = soilColor(m);
      ctx.fillRect(x, TOP, W, DEEP);
      const g = ctx.createLinearGradient(0, yOf(m) - 30, 0, yOf(m) + 24);
      g.addColorStop(0, "#3d6f9200");
      g.addColorStop(1, "#2f688f9c");
      ctx.fillStyle = g;
      ctx.fillRect(x, yOf(m) - 30, W, TOP + DEEP - yOf(m) + 30);
      for (let s = 0; s < 46; s += 1) X.dot(ctx, x + X.hash(i * 91 + s) * W, TOP + 12 + X.hash(i * 37 + s + 50) * (DEEP - 20), 1.6 + X.hash(s) * 3, s % 3 ? "#0000001c" : "#ffffff2a");
      const thirst = U.clamp((plot.lo - m) / 18, 0, 1);
      if (thirst > 0.25) {
        for (let c = 0; c < 6; c += 1) {
          const sx = x + 18 + c * 40;
          X.line(ctx, [[sx, TOP], [sx + 7, TOP + 13 * thirst], [sx + 1, TOP + 27 * thirst], [sx + 9, TOP + 42 * thirst]], {color: "#6d4a2d", width: 2.6});
        }
      }
      ctx.fillStyle = "#7a5a3c";
      ctx.fillRect(x, TOP - 5, W, 8);
      for (let c = 0; c < 6; c += 1) crop(ctx, i, x + 22 + c * 38.5, TOP - 4, thirst, i * 20 + c);
      /* Sprinkler spray: volume follows the litres chosen. */
      const spray = f.best[i].l ? X.seg(p.act, 0, 0.1) * (1 - X.seg(p.act, 0.42, 0.55)) : 0;
      if (spray > 0) {
        for (let d = 0; d < f.best[i].l * 2.4; d += 1) {
          const u = (X.hash(d * 3) + p.act * 5) % 1;
          const dir = d % 2 ? 1 : -1;
          X.dot(ctx, x + W / 2 + dir * u * (70 + X.hash(d) * 36), TOP - 104 - Math.sin(u * Math.PI) * 28 + u * 84, 2.6, "#2f86b8");
        }
      }
      X.line(ctx, [[x + W / 2, TOP - 4], [x + W / 2, TOP - 104]], {color: "#4b5a6d", width: 4});
      ctx.fillStyle = "#4b5a6d";
      ctx.fillRect(x + W / 2 - 8, TOP - 108, 16, 7);
      const px = x + W - 36;
      X.line(ctx, [[px, TOP - 34], [px, TOP + 104]], {color: "#eef2f6", width: 7});
      X.line(ctx, [[px, TOP + 78], [px, TOP + 104]], {color: "#35425a", width: 7});
      X.dot(ctx, px, TOP - 38, 9, f.broken === i ? X.ACT : "#35c39a", "#fff", 2.5);
      if (f.broken === i) X.tag(ctx, "Broken probe", px - 20, TOP - 132, {size: 14, fill: X.ACT, color: "#fff"});
      if (p.sense > 0 && p.sense < 1) X.dot(ctx, px, TOP + 92, 34 * p.sense, null, "#ffffff", 3 * (1 - p.sense) + 0.5);
    });
    if (wet > 0) {
      ctx.strokeStyle = "#e7f3fa";
      ctx.lineWidth = 1.8;
      ctx.globalAlpha = Math.sin(wet * Math.PI) * 0.9;
      ctx.beginPath();
      for (let d = 0; d < 190; d += 1) {
        const x = X.hash(d) * 1010;
        const y = ((X.hash(d + 300) + p.act * 4) % 1) * TOP;
        ctx.moveTo(x, y);
        ctx.lineTo(x - 4, y + 15);
      }
      ctx.stroke();
      ctx.globalAlpha = 1;
    }
    X.tag(ctx, `Day ${f.day + 1}`, 48, 26, {size: 16, fill: "#ffffffe0"});
    PLOTS.forEach((plot, i) => X.text(ctx, plot.name, left(i) + 12, TOP + DEEP + 18, {size: 17, weight: 750}));
  };

  /* ---------- ink field ---------- */
  const mind = (ctx, f, p) => {
    ctx.fillStyle = X.PAPER;
    ctx.fillRect(0, 0, 1000, 520);
    /* The sky is only a number to this agent. */
    const sky = X.seg(p.sense, 0.4, 1);
    ctx.save();
    ctx.beginPath();
    ctx.rect(0, 0, 1000, 62);
    ctx.clip();
    X.stipple(ctx, 0, 0, 1000, 62, f.rainChance * 0.5 * sky, {color: "#3d7fa8", r: 1.5, gap: 5.5});
    ctx.restore();
    X.line(ctx, [[0, 62], [1000, 62]], {color: X.FAINT, width: 1.4});
    X.text(ctx, sky > 0 ? `Rain today: ${Math.round(f.rainChance * 100)}% likely` : "Rain today: unknown", 984, 32, {size: 18, weight: 750, align: "right", halo: X.PAPER});
    PLOTS.forEach((plot, i) => {
      const x = left(i);
      const tall = 366;
      const y0 = 470;
      const yy = m => y0 - (U.clamp(m, 0, 100) / 100) * tall;
      const k = X.ease(p.believe);
      const mean = X.lerp(f.prior[i].mean, f.belief[i].mean, k);
      const sd = X.lerp(f.prior[i].sd, f.belief[i].sd, k);
      const unknown = f.day === 0 ? 1 - k : 0;
      ctx.fillStyle = "#e9f4ee";
      ctx.fillRect(x, yy(plot.hi), W, yy(plot.lo) - yy(plot.hi));
      X.text(ctx, "comfort band", x + 8, yy(plot.hi) + 13, {size: 13.5, weight: 600, color: "#3d8463"});
      ctx.strokeStyle = "#8494ad";
      ctx.lineWidth = 1.6;
      ctx.strokeRect(x, y0 - tall, W, tall);
      if (unknown > 0) {
        ctx.globalAlpha = unknown;
        ctx.beginPath();
        ctx.rect(x, y0 - tall, W, tall);
        X.hatch(ctx, {x, y: y0 - tall, w: W, h: tall}, {color: "#d4ddea"});
        ctx.globalAlpha = 1;
      }
      /* Left third: the belief, its mean line and its spread. */
      const bw = 74;
      ctx.globalAlpha = 1 - unknown;
      X.stipple(ctx, x + 1, yy(mean), bw, y0 - yy(mean), 0.5, {color: X.BELIEVE, r: 1.5, gap: 5.6, seed: i});
      X.line(ctx, [[x, yy(mean)], [x + bw, yy(mean)]], {color: X.BELIEVE, width: 3});
      X.line(ctx, [[x + bw + 9, yy(mean + sd * 2)], [x + bw + 9, yy(mean - sd * 2)]], {color: X.BELIEVE, width: 2.4});
      [2, -2].forEach(s => X.line(ctx, [[x + bw + 4, yy(mean + sd * s)], [x + bw + 14, yy(mean + sd * s)]], {color: X.BELIEVE, width: 2.4}));
      if (p.believe > 0.6) X.text(ctx, `${Math.round(f.belief[i].mean)}%`, x + 8, yy(mean) - 15, {size: 17, weight: 800, color: X.BELIEVE, halo: X.PAPER});
      ctx.globalAlpha = 1;
      const ping = X.seg(p.sense, 0.3 + i * 0.1, 0.6 + i * 0.1);
      if (ping > 0 && p.weigh === 0) {
        X.dot(ctx, x + bw / 2, yy(f.readings[i]), 7 * ping, X.SENSE, "#fff", 2.4);
        X.text(ctx, `probe ${f.readings[i]}%`, x + bw + 22, yy(f.readings[i]), {size: 15, weight: 700, color: X.SENSE, alpha: ping, halo: X.PAPER});
      }
      /* Right two thirds: four imagined tomorrows. Each bar spans the dry and the rainy outcome. */
      if (p.weigh > 0) {
        f.choices[i].forEach((c, j) => {
          const on = X.ease(X.seg(p.weigh, 0.06 * j + 0.04 * i, 0.4 + 0.06 * j + 0.04 * i));
          const settle = X.seg(p.weigh, 0.7, 1);
          const chosen = c === f.best[i];
          const bx = x + bw + 38 + j * 33;
          const a = yy(X.lerp(f.belief[i].mean, c.dry, on));
          const b = yy(X.lerp(f.belief[i].mean, c.wet, on));
          ctx.globalAlpha = (chosen ? 1 : 1 - 0.62 * settle) * on;
          X.line(ctx, [[bx, a], [bx, b]], {color: chosen && settle > 0 ? X.WEIGH : "#d9b27a", width: 11});
          /* Dot size shows how likely each end is. */
          X.dot(ctx, bx, a, 4 + 6 * (1 - f.rainChance), "#fff", chosen ? X.WEIGH : "#b98d4e", 2.2);
          X.dot(ctx, bx, b, 4 + 6 * f.rainChance, "#3d7fa8", "#fff", 2);
          X.text(ctx, `${c.l}`, bx, y0 + 15, {size: 15, weight: chosen && settle > 0.5 ? 800 : 600, color: chosen && settle > 0.5 ? X.WEIGH : X.SOFT, align: "center"});
          ctx.globalAlpha = 1;
        });
        X.text(ctx, "litres", x + bw + 88, y0 + 35, {size: 14, color: X.SOFT, align: "center"});
      }
      X.text(ctx, plot.name, x + 8, y0 + 18, {size: 17, weight: 750});
    });
    if (p.weigh > 0.2) {
      X.dot(ctx, 520, 81, 6.5, "#fff", X.WEIGH, 2.2);
      X.text(ctx, "if it stays dry", 534, 82, {size: 15, color: X.SOFT});
      X.dot(ctx, 668, 81, 6.5, "#3d7fa8", "#fff", 2);
      X.text(ctx, "if it rains (bigger dot: more likely)", 682, 82, {size: 15, color: X.SOFT});
    }
  };

  X.scenes.push({
    id: "field", name: "Smart irrigation", mission: "Keep four crops in their comfort band for ten days and waste no water.",
    method: "Filtering and expected utility", unit: "Each cycle is one day.",
    twist: {label: "Break the tomato probe", note: "The tomato probe is now stuck near 61%. Drag the seam over the tomatoes and compare the soil with the belief."},
    spec: [["Performance", "Days each crop stays in its band, litres used"], ["Environment", "Partially observable, stochastic, sequential, dynamic, continuous"], ["Actuators", "Four valves"], ["Sensors", "Soil probes with noise, rain forecast"], ["Agent type", "Utility-based with an internal model of the soil"], ["Human check", "A grower sets the limits and checks for faulty sensors"]],
    look: "Painted soil is the true moisture. Drawn soil is only an estimate.",
    durations: [1100, 1100, 1900, 2600], build, world, mind,
    focus: (f, player) => (player.phase === 2 ? 130 : player.phase === 1 ? 172 : undefined),
  });
})();
