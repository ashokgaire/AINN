/* X-ray scene: software test assistant.
   The function under test is real code that runs here. Algorithm: score every candidate test by the new
   behaviour it would cover plus its closeness to an unprobed boundary, run the best one, compare the
   result with the specification, and stop for a person when they disagree. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const BINS = ["No such user", "Already used", "Clock error", "Expired", "Allowed"];
  const GATES = [
    {q: "User exists?", x: 150},
    {q: "Link unused?", x: 340},
    {q: "Age 0 or more?", x: 530},
    {q: "Still valid?", x: 720},
  ];
  const gateY = i => 118 + i * 40;
  const BIN_Y = 352;
  const binX = i => (i < 4 ? GATES[i].x : 906);

  /* The code under test. `rule` is the comparison the developer wrote in the last check. */
  const resetLink = (test, code) => {
    if (!test.user) return 0;
    if (test.used) return 1;
    if (test.age < 0) return 2;
    if (code.inclusive ? test.age >= code.limit : test.age > code.limit) return 3;
    return 4;
  };
  const expected = (test, spec) => resetLink(test, {limit: spec.limit, inclusive: true});
  const POOL = [];
  for (const age of [-5, -1, 0, 1, 5, 10, 14, 15, 16, 20, 29, 30, 31, 45, 60]) POOL.push({user: true, used: false, age});
  POOL.push({user: false, used: false, age: 5}, {user: true, used: true, age: 5});
  const nameOf = t => (!t.user ? "Unknown user" : t.used ? "Used link" : `Link aged ${t.age} min`);
  const same = (a, b) => a.user === b.user && a.used === b.used && a.age === b.age;

  const build = ({twistAt = null, decision = null} = {}) => {
    let spec = {limit: 30};
    let code = {limit: 30, inclusive: false};
    let runs = [];
    const frames = [];
    let fault = null;
    let fixed = false;
    let stale = 0;
    const score = t => {
      const valid = runs.filter(r => r.limit === spec.limit || r.out < 3);
      if (valid.some(r => same(r.test, t))) return -Infinity;
      const path = expected(t, spec);
      const fresh = valid.some(r => r.out === path) ? 0 : 8;
      const plain = t.user && !t.used;
      /* A limit can be probed once a clear case on each side of it has been seen. */
      const sides = b => (b ? [4, 3] : [2, 4]).every(o => valid.some(r => r.out === o));
      const edge = !plain ? 0 : Math.max(...[0, spec.limit].map(b => {
        if (!sides(b)) return 0;
        const asked = valid.filter(r => r.test.user && !r.test.used && Math.abs(r.test.age - b) <= 1).length;
        return (b === spec.limit ? 6 : 4.5) * Math.exp(-Math.abs(t.age - b) / 1.4) * (asked > 1 ? 0.45 : 1);
      }));
      const near = plain ? Math.min(99, ...valid.filter(r => r.test.user && !r.test.used).map(r => Math.abs(r.test.age - t.age))) : 99;
      const clear = plain && fresh ? Math.min(10, Math.abs(t.age), Math.abs(t.age - spec.limit)) * 0.1 : 0;
      return fresh + edge + clear - (near < 1.5 && !edge ? 1.5 : 0);
    };
    const push = frame => frames.push({spec: {...spec}, code: {...code}, runs: runs.map(r => ({...r})), ...frame});
    for (let cycle = 0; cycle < 18; cycle += 1) {
      if (cycle === twistAt && !fault) {
        spec = {limit: 15};
        stale = runs.filter(r => r.out >= 3).length;
      }
      const changed = cycle === twistAt && !fault;
      const last = runs[runs.length - 1];
      if (fault && !fixed) {
        const boundary = `${spec.limit} minutes`;
        push({
          gateFrame: true, fault, test: null, percept: "Result disagrees", action: "Report the fault",
          options: [{label: "Report with the failing test", value: 10, chosen: true}, {label: "Run more tests", value: 3}, {label: "Change the code itself", value: -Infinity, rejected: "not its decision"}],
          gate: {question: `The ticket says a link expires at ${boundary}. The code still accepts a link aged ${fault.age} minutes. Is the code wrong?`, yes: "Yes, fix the code", no: "No, the ticket is wrong"},
          say: {
            sense: `The function answered “${BINS[fault.out]}”. The ticket says “${BINS[fault.want]}”.`,
            believe: `The fault sits in the last check. ${spec.limit === 30 ? "The code compares with “greater than 30” where the ticket needs “30 or more”." : "The code still uses the old limit of 30 minutes."}`,
            weigh: "A failing test is evidence of a disagreement. It cannot tell which side is wrong, the code or the ticket.",
            act: "Writes up the failing test and waits for the developer.",
          },
        });
        if (!decision) break;
        fixed = true;
        if (decision === "yes") code = {limit: spec.limit, inclusive: true};
        else break;
        runs = runs.filter(r => r !== last && !(r.out >= 3));
        continue;
      }
      const ranked = POOL.map(t => ({t, v: score(t)})).filter(o => Number.isFinite(o.v)).sort((a, b) => b.v - a.v);
      if (fixed && fault && !runs.some(r => same(r.test, fault.test))) ranked.unshift({t: fault.test, v: ranked[0].v + 3});
      const covered = new Set(runs.filter(r => r.limit === spec.limit || r.out < 3).map(r => r.out));
      if (ranked[0].v < 1.6 && covered.size === 5) break;
      const pick = ranked[0].t;
      const out = resetLink(pick, code);
      const want = expected(pick, spec);
      const ok = out === want;
      const closeTo = pick.user && !pick.used ? [0, spec.limit].find(b => Math.abs(pick.age - b) <= 1) : undefined;
      const rerun = fixed && fault && same(pick, fault.test);
      push({
        test: pick, out, want, ok, changed, stale: changed ? stale : 0, covered: covered.size,
        ranked: ranked.slice(0, 40),
        percept: changed ? "Ticket: limit is now 15" : !last ? "Ticket and code" : `${BINS[last.out]}, correct`,
        action: nameOf(pick),
        options: ranked.filter((o, i) => i === 0 || expected(o.t, spec) !== expected(pick, spec) || Math.abs(o.t.age - pick.age) > 9).slice(0, 3).map((o, i) => ({label: nameOf(o.t), value: Math.max(0.1, o.v), chosen: i === 0})),
        say: {
          sense: changed ? "The ticket changed: links now expire at 15 minutes." : !last ? `The ticket says a reset link expires at ${spec.limit} minutes. The code has five possible answers.` : `Last test returned “${BINS[last.out]}”, as the ticket requires.`,
          believe: changed ? `${X.plural(stale, "earlier result")} about expiry no longer ${stale === 1 ? "counts" : "count"}. The risky age moved from 30 to 15.` : `${covered.size} of 5 answers seen so far. ${covered.size < 5 ? "Dashed paths are still untested." : `Mistakes gather where an answer changes, at ages 0 and ${spec.limit}.`}`,
          weigh: rerun ? "The failing test comes first, because it must pass now." : closeTo !== undefined ? `A link aged ${pick.age} sits right at a limit, so it can catch an off-by-one mistake.` : `“${nameOf(pick)}” would show an answer it has never seen.`,
          act: `Runs the code with ${pick.user ? (pick.used ? "a used link" : `a link aged ${pick.age} minutes`) : "an unknown user"} and compares the answer with the ticket.`,
        },
      });
      runs.push({test: pick, out, want, ok, limit: spec.limit});
      if (!ok) fault = {test: pick, age: pick.age, out, want};
    }
    const count = frames.filter(f => f.test).length;
    return {
      frames,
      end: decision === "yes"
        ? {ok: true, text: `The developer fixed the check and all ${runs.length} tests now pass. ${count} runs in total, instead of one for every possible minute.`}
        : decision === "no"
          ? {ok: true, text: "The developer corrects the ticket instead. The test was useful even though the code was right: it exposed an unclear requirement."}
          : null,
    };
  };

  /* ---------- the marble machine ---------- */
  const track = out => {
    const points = [[34, 70], [58, 92]];
    for (let i = 0; i < 4; i += 1) {
      points.push([GATES[i].x, gateY(i)]);
      if (i === out) {
        points.push([GATES[i].x, BIN_Y + 30]);
        return points;
      }
    }
    points.push([906, gateY(4) - 6], [906, BIN_Y + 30]);
    return points;
  };
  const progress = act => X.seg(act, 0.04, 0.74);
  const ramp = i => (i < 0 ? [[34, 92], [GATES[0].x - 22, gateY(0) + 12]] : i < 3 ? [[GATES[i].x + 22, gateY(i) + 14], [GATES[i + 1].x - 22, gateY(i + 1) + 12]] : [[GATES[3].x + 22, gateY(3) + 14], [880, gateY(4) + 6]]);

  const world = (ctx, f, p) => {
    ctx.fillStyle = "#e9dcc6";
    ctx.fillRect(0, 0, 1000, 520);
    for (let y = 0; y < 13; y += 1) {
      ctx.fillStyle = y % 2 ? "#e4d5bc" : "#ecdfca";
      ctx.fillRect(0, y * 40, 1000, 39);
      for (let g = 0; g < 10; g += 1) {
        ctx.fillStyle = "#d8c6a8";
        ctx.fillRect(X.hash(y * 11 + g) * 1000, y * 40 + 8 + X.hash(g + y) * 24, 60 + X.hash(g) * 90, 1.4);
      }
    }
    const plank = (a, b) => {
      X.line(ctx, [[a[0] + 5, a[1] + 8], [b[0] + 5, b[1] + 8]], {color: "#4d382033", width: 13});
      X.line(ctx, [a, b], {color: "#8a5f36", width: 13});
      X.line(ctx, [[a[0], a[1] - 3], [b[0], b[1] - 3]], {color: "#b98a56", width: 5});
    };
    ctx.fillStyle = "#4b5a6d";
    ctx.beginPath();
    ctx.moveTo(10, 34);
    ctx.lineTo(60, 34);
    ctx.lineTo(46, 66);
    ctx.lineTo(24, 66);
    ctx.fill();
    for (let i = -1; i < 4; i += 1) plank(...ramp(i));
    BINS.forEach((name, i) => {
      const x = binX(i);
      const fall = i < 4 ? gateY(i) + 26 : gateY(4) + 4;
      ctx.fillStyle = "#ffffff55";
      ctx.fillRect(x - 24, fall, 48, BIN_Y - fall);
      X.line(ctx, [[x - 24, fall], [x - 24, BIN_Y]], {color: "#c3b28f", width: 3});
      X.line(ctx, [[x + 24, fall], [x + 24, BIN_Y]], {color: "#c3b28f", width: 3});
      ctx.fillStyle = "#4d382026";
      X.rr(ctx, x - 52, BIN_Y + 8, 116, 62, 8);
      ctx.fill();
      ctx.fillStyle = ["#7d8aa0", "#8b7bb5", "#b58a4b", "#b9545c", "#3e9470"][i];
      X.rr(ctx, x - 58, BIN_Y, 116, 60, 8);
      ctx.fill();
      ctx.fillStyle = "#00000030";
      ctx.fillRect(x - 50, BIN_Y, 100, 9);
      X.text(ctx, name, x, BIN_Y + 80, {size: 16, weight: 750, align: "center"});
      f.runs.filter(r => r.out === i).slice(-5).forEach((r, n) => X.dot(ctx, x - 36 + n * 18, BIN_Y + 42, 8, r.ok ? "#f7f4ec" : X.ACT, "#00000030", 1.5));
    });
    GATES.forEach((g, i) => {
      const y = gateY(i);
      const going = f.test && p.act > 0 && X.seg(p.act, 0.04, 0.74);
      const marble = f.test ? X.along(track(f.out), going || 0) : null;
      const open = f.test && f.out === i && marble && marble.x >= g.x - 12;
      ctx.fillStyle = "#2f4a6b";
      X.rr(ctx, g.x - 70, y - 62, 140, 34, 7);
      ctx.fill();
      X.text(ctx, g.q, g.x, y - 44, {size: 16, weight: 750, color: "#fff", align: "center"});
      X.line(ctx, [[g.x - 64, y - 30], [g.x - 64, y - 6]], {color: "#2f4a6b", width: 4});
      X.line(ctx, [[g.x + 64, y - 30], [g.x + 64, y + 10]], {color: "#2f4a6b", width: 4});
      /* A failed check opens the trapdoor. */
      const swing = open ? 1.25 : 0;
      X.line(ctx, [[g.x - 22, y + 14], [g.x - 22 + Math.cos(swing) * 44, y + 14 + Math.sin(swing) * 44]], {color: "#e0aa3a", width: 8});
      X.dot(ctx, g.x - 22, y + 14, 5, "#6b4a1a");
    });
    const faulty = !f.code.inclusive || f.code.limit !== f.spec.limit;
    X.tag(ctx, `Code: ${f.code.inclusive ? `expired when age is ${f.code.limit} or more` : `expired when age is above ${f.code.limit}`}`, 812, 96, {size: 15, fill: faulty ? "#fff" : "#e7f5ee", stroke: faulty ? X.ACT : X.GOOD, color: faulty ? X.ACT : "#0f4d32"});
    X.tag(ctx, `Ticket: a link expires at ${f.spec.limit} minutes`, 812, 58, {size: 15, fill: "#fffbe8", stroke: "#d9c67c"});
    if (f.test) {
      const go = progress(p.act);
      const at = X.along(track(f.out), X.lerp(go, go * go * (3 - 2 * go), 0.4));
      if (p.act > 0) {
        X.dot(ctx, at.x + 4, at.y - 4, 12, "#4d382030");
        X.dot(ctx, at.x, at.y - 8, 12, f.ok || p.act < 0.78 ? "#f7f4ec" : X.ACT, "#4b3c22", 2);
        X.dot(ctx, at.x - 4, at.y - 12, 3.4, "#ffffff");
        X.tag(ctx, `Test: ${nameOf(f.test).toLowerCase()}`, 190, 26, {size: 16, fill: X.INK, color: "#fff"});
      }
      if (p.act > 0.8) {
        const pop = X.seg(p.act, 0.8, 0.92);
        X.tag(ctx, f.ok ? "As the ticket says" : `Ticket says “${BINS[f.want]}”`, binX(f.out), BIN_Y - 22, {size: 16, fill: f.ok ? X.GOOD : X.ACT, color: "#fff", alpha: pop, W: 950});
      }
    }
  };

  const ax = age => 150 + ((age + 10) / 75) * 760;
  const mind = (ctx, f, p) => {
    ctx.fillStyle = X.PAPER;
    ctx.fillRect(0, 0, 1000, 520);
    const valid = f.runs.filter(r => r.limit === f.spec.limit || r.out < 3);
    const covered = new Set(valid.map(r => r.out));
    const known = [...covered];
    const deepest = known.length ? Math.max(...known) : -1;
    for (let i = -1; i < 4; i += 1) {
      const on = i < deepest;
      X.line(ctx, ramp(i), {color: on ? X.INK : "#9aa8bd", width: on ? 3.4 : 2, dash: on ? null : [6, 8]});
    }
    BINS.forEach((name, i) => {
      const x = binX(i);
      const on = covered.has(i);
      const fall = i < 4 ? gateY(i) + 26 : gateY(4) + 6;
      X.line(ctx, [[x, fall], [x, BIN_Y - 3]], {color: on ? X.INK : "#9aa8bd", width: on ? 3.4 : 2, dash: on ? null : [6, 8]});
      X.rr(ctx, x - 58, BIN_Y, 116, 42, 7);
      ctx.fillStyle = "#fff";
      ctx.fill();
      if (!on) {
        ctx.save();
        X.rr(ctx, x - 58, BIN_Y, 116, 42, 7);
        X.hatch(ctx, {x: x - 58, y: BIN_Y, w: 116, h: 42}, {color: "#d0dae7"});
        ctx.restore();
      }
      X.rr(ctx, x - 58, BIN_Y, 116, 42, 7);
      ctx.strokeStyle = on ? X.INK : "#9aa8bd";
      ctx.lineWidth = on ? 2.4 : 1.6;
      ctx.stroke();
      X.text(ctx, name, x, BIN_Y + 22, {size: 15, weight: 700, color: on ? X.INK : X.SOFT, align: "center", halo: on ? null : X.PAPER});
    });
    GATES.forEach((g, i) => {
      const y = gateY(i);
      const suspect = f.gateFrame && i === 3 && p.believe > 0;
      ctx.beginPath();
      ctx.moveTo(g.x, y - 30);
      ctx.lineTo(g.x + 30, y);
      ctx.lineTo(g.x, y + 26);
      ctx.lineTo(g.x - 30, y);
      ctx.closePath();
      ctx.fillStyle = suspect ? "#fdecef" : "#fff";
      ctx.fill();
      ctx.strokeStyle = suspect ? X.ACT : "#6f809b";
      ctx.lineWidth = suspect ? 4 : 2;
      ctx.stroke();
      X.text(ctx, g.q, g.x, y - 46, {size: 15, weight: 650, color: suspect ? X.ACT : X.SOFT, align: "center", halo: X.PAPER});
    });
    /* Where mistakes hide: a suspicion curve along the age axis, with a needle for every probe. */
    const floor = 478;
    const grow = X.ease(Math.max(X.seg(p.believe, 0, 0.9), 0));
    X.line(ctx, [[ax(-10), floor], [ax(65), floor]], {color: "#8494ad", width: 1.8});
    const suspicion = age => [0, f.spec.limit].reduce((sum, b) => {
      const asked = valid.filter(r => r.test.user && !r.test.used && Math.abs(r.test.age - b) <= 1).length;
      return sum + Math.exp(-((age - b) ** 2) / 14) * Math.max(0.12, (b ? 1 : 0.7) * (1 - asked * 0.32));
    }, 0.04);
    for (let age = -10; age < 65; age += 1.25) X.stipple(ctx, ax(age), floor - 46 * suspicion(age) * grow, ax(1.25) - ax(0), 46 * suspicion(age) * grow, 0.85, {color: X.BELIEVE, r: 1.4, gap: 4.4, seed: age + 20});
    [0, 15, 30, 45, 60].forEach(age => {
      X.line(ctx, [[ax(age), floor], [ax(age), floor + 7]], {color: "#8494ad", width: 1.8});
      X.text(ctx, String(age), ax(age), floor + 20, {size: 14.5, weight: age === f.spec.limit ? 800 : 600, color: age === f.spec.limit ? X.INK : X.SOFT, align: "center"});
    });
    X.text(ctx, "Link age in minutes. Dots: where a mistake could hide.", 984, 416, {size: 14.5, color: X.SOFT, align: "right"});
    f.runs.filter(r => r.test.user && !r.test.used).forEach(r => {
      const old = r.limit !== f.spec.limit && r.out >= 3;
      X.line(ctx, [[ax(r.test.age), floor - 26], [ax(r.test.age), floor]], {color: old ? "#c3cede" : r.ok ? X.GOOD : X.ACT, width: 3});
      X.dot(ctx, ax(r.test.age), floor - 28, 5.5, old ? "#c3cede" : r.ok ? X.GOOD : X.ACT, "#fff", 1.5);
    });
    if (p.weigh > 0 && f.test) {
      const settle = X.ease(X.seg(p.weigh, 0.5, 1));
      const on = X.ease(X.seg(p.weigh, 0, 0.5));
      const fade = 1 - p.act;
      f.ranked.forEach(({t, v}) => {
        if (!t.user || t.used) return;
        const size = U.clamp(v / 8, 0.05, 1);
        X.dot(ctx, ax(t.age), floor - 8, (3 + 9 * size) * on, "#f0d3a0", X.WEIGH, 1.6);
      });
      if (settle > 0) {
        ctx.globalAlpha = fade;
        const path = track(f.want).map(([x, y]) => [x, Math.min(y - 4, BIN_Y - 12)]);
        X.line(ctx, X.part(path, settle), {color: X.WEIGH, width: 6});
        if (settle >= 1) X.head(ctx, path[path.length - 2], path[path.length - 1], 14, X.WEIGH);
        if (f.test.user && !f.test.used) X.dot(ctx, ax(f.test.age), floor - 8, 13, X.WEIGH, "#fff", 2.5);
        X.tag(ctx, `${nameOf(f.test)} should give “${BINS[f.want]}”`, 470, 30, {size: 17, fill: X.WEIGH, color: "#fff", alpha: settle});
        ctx.globalAlpha = 1;
      }
    }
    if (f.gateFrame && p.believe > 0) X.tag(ctx, `Found: age ${f.fault.age} gives “${BINS[f.fault.out]}”`, 560, 30, {size: 17, fill: X.ACT, color: "#fff", alpha: p.believe});
  };

  X.scenes.push({
    id: "tests", name: "Test assistant", mission: "Find the mistake in a password-reset check with as few tests as possible.",
    method: "Coverage and boundary search", unit: "Each cycle is one test run on real code.",
    twist: {label: "Change ticket to 15 min", note: "The requirement changed but the code did not. Step to see which old results the agent throws away."},
    spec: [["Performance", "Faults found, few test runs, no change without a person"], ["Environment", "Partially observable, deterministic, sequential, static until someone edits the ticket"], ["Actuators", "Run a test, write a report"], ["Sensors", "Ticket text, code structure, test results"], ["Agent type", "Utility-based with a model of untested behaviour"], ["Human check", "The developer decides whether the code or the ticket is wrong"]],
    look: "Code is a marble run with trapdoors. Dashed paths are untested.",
    durations: [800, 1100, 1600, 2600], build, world, mind,
    focus: (_, player) => [830, undefined, 180, 830][player.phase],
  });
})();
