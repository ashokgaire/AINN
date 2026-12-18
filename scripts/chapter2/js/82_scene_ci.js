/* X-ray scene: CI failure triage.
   Algorithm: Bayesian bisection with a flaky test. The agent keeps a probability for every commit,
   runs the test where the expected information gain is highest, and updates with Bayes' rule. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const N = 16;
  const CULPRIT = 10;
  const SEED = 44; // a run in which one flaky result misleads the agent
  const COMMITS = ["login form", "fix typo", "cache keys", "new icons", "retry policy", "date helper", "API docs", "split worker", "bump lint", "log format", "session timeout", "dark mode", "rename vars", "email copy", "query index", "release notes"];
  const cx = i => 58 + i * 59;
  const BELT = 400;
  const entropy = p => -p.reduce((sum, v) => sum + (v > 1e-12 ? v * Math.log2(v) : 0), 0);

  /* P(test fails | culprit = c, tested commit = k): commits from c onwards contain the fault. */
  const failChance = (c, k, test) => (k >= c ? test.hit : test.flake);
  const update = (belief, k, failed, test) => {
    const next = belief.map((p, c) => p * (failed ? failChance(c, k, test) : 1 - failChance(c, k, test)));
    const total = next.reduce((a, b) => a + b, 0);
    return next.map(v => v / total);
  };
  const gain = (belief, k, test) => {
    const pFail = belief.reduce((sum, p, c) => sum + p * failChance(c, k, test), 0);
    return entropy(belief) - pFail * entropy(update(belief, k, true, test)) - (1 - pFail) * entropy(update(belief, k, false, test));
  };

  const build = ({twistAt = null, decision = null} = {}) => {
    const rng = U.rng(SEED);
    let belief = Array(N).fill(1 / N);
    const runs = Array.from({length: N}, () => []);
    const frames = [];
    let last = null;
    let misled = 0;
    for (let cycle = 0; cycle < 40; cycle += 1) {
      const test = twistAt !== null && cycle >= twistAt ? {hit: 0.88, flake: 0.25} : {hit: 0.97, flake: 0.1};
      const before = last ? last.prior : belief;
      const bits = entropy(belief);
      const top = belief.indexOf(Math.max(...belief));
      const sure = belief[top] >= 0.95;
      const gains = belief.map((_, k) => gain(belief, k, test));
      const pick = gains.indexOf(Math.max(...gains));
      const sayPercept = !last
        ? "The nightly build is red. 16 commits landed since the last green build."
        : `The test ${last.failed ? "fails" : "passes"} at commit ${last.k + 1}.${last.misleading ? " Look at the belt: that result is wrong, the test is flaky." : ""}`;
      const sayBelief = !last
        ? `Any commit could be the cause. Uncertainty is ${U.fmt(bits, 1)} bits.`
        : `Bayes' rule moves probability ${last.failed ? "to commit " + (last.k + 1) + " and earlier" : "to commits after " + (last.k + 1)}. Uncertainty: ${U.fmt(entropy(before), 1)} down to ${U.fmt(bits, 1)} bits.`;
      const base = {
        belief, before, runs: runs.map(r => [...r]), gains, test, top, bits, last,
        percept: !last ? "Build is red" : `#${last.k + 1} ${last.failed ? "fails" : "passes"}`,
      };
      if (sure) {
        frames.push({
          ...base, pick: top, done: true, failed: null,
          action: `Propose revert #${top + 1}`,
          options: [{label: `Ask to revert #${top + 1}`, value: belief[top] * 10, chosen: true}, {label: "Run another test", value: gains[pick] * 10}, {label: "Revert by itself", value: -Infinity, rejected: "needs a person"}],
          gate: {question: `The agent is ${Math.round(belief[top] * 100)}% sure that commit ${top + 1}, “${COMMITS[top]}”, broke the build. Revert it?`, yes: "Approve the revert", no: "Reject and investigate"},
          say: {sense: sayPercept, believe: sayBelief, weigh: "One more test would teach it almost nothing. Reverting changes everyone's code, so that decision is not its own.", act: "Writes a summary with the evidence and waits for an engineer."},
        });
        break;
      }
      const failed = rng() < (pick >= CULPRIT ? test.hit : test.flake);
      const misleading = failed !== (pick >= CULPRIT);
      if (misleading) misled += 1;
      const ranked = gains.map((g, k) => ({k, g})).sort((a, b) => b.g - a.g);
      const far = ranked.filter(r => Math.abs(r.k - pick) >= 3);
      frames.push({
        ...base, pick, failed, misleading,
        action: `Test #${pick + 1}`,
        options: [{label: `Test commit ${pick + 1}`, value: gains[pick] * 10, show: U.fmt(gains[pick], 2) + " bits", chosen: true}, ...far.slice(0, 1).concat(far.slice(-1)).map(r => ({label: `Test commit ${r.k + 1}`, value: r.g * 10, show: U.fmt(r.g, 2) + " bits"}))],
        say: {
          sense: sayPercept, believe: sayBelief,
          weigh: `For every commit it asks: how much would a test here teach me? Commit ${pick + 1} splits the remaining probability best.`,
          act: `Checks out commit ${pick + 1} and runs the test.`,
        },
      });
      const prior = belief;
      belief = update(belief, pick, failed, test);
      runs[pick].push(failed);
      last = {k: pick, failed, prior, misleading};
    }
    const final = frames[frames.length - 1];
    const tests = frames.length - 1;
    const right = final.top === CULPRIT;
    const spread = `${X.plural(tests, "test run")}${misled ? `, including ${X.plural(misled, "misleading result")}` : ""}`;
    return {
      frames, tests, misled, right,
      end: decision === "no"
        ? {ok: true, text: `The engineer keeps the commit and investigates with the agent's evidence. Found after ${spread}.`}
        : decision === "yes"
          ? {ok: right, text: right ? `Commit ${final.top + 1} is reverted and the build turns green. Found after ${spread}.` : `Commit ${final.top + 1} is reverted, but the build stays red. The agent was confident and wrong, which is why a person checks.`}
          : null,
    };
  };

  const gantryX = (f, k, p, frames) => {
    const from = k.cycle ? cx(frames[k.cycle - 1].pick) : 500;
    return X.lerp(from, cx(f.pick), X.ease(X.seg(p.act, 0, 0.5)));
  };
  const crate = (ctx, i, {fill, edge, oily}) => {
    const x = cx(i);
    ctx.fillStyle = "#2230482b";
    ctx.fillRect(x - 18, BELT - 4, 46, 8);
    ctx.fillStyle = fill;
    ctx.fillRect(x - 23, BELT - 50, 46, 50);
    ctx.fillStyle = edge;
    ctx.fillRect(x - 23, BELT - 50, 46, 6);
    ctx.fillRect(x - 23, BELT - 6, 46, 6);
    ctx.fillRect(x - 23, BELT - 50, 5, 50);
    ctx.fillRect(x + 18, BELT - 50, 5, 50);
    if (oily) {
      ctx.fillStyle = "#2b1638";
      ctx.beginPath();
      ctx.moveTo(x - 23, BELT);
      for (let s = 0; s <= 6; s += 1) ctx.lineTo(x - 23 + s * 7.7, BELT - 8 - X.hash(i * 7 + s) * 13);
      ctx.lineTo(x + 23, BELT);
      ctx.closePath();
      ctx.fill();
    }
    X.text(ctx, String(i + 1), x, BELT - 27, {size: 19, weight: 800, color: oily ? "#fff" : "#4a3418", align: "center"});
  };

  const world = (ctx, f, p, k) => {
    ctx.fillStyle = "#dfe7ee";
    ctx.fillRect(0, 0, 1000, 520);
    ctx.fillStyle = "#d2dce6";
    for (let i = 0; i < 9; i += 1) ctx.fillRect(i * 125 + 8, 60, 109, 190);
    ctx.fillStyle = "#c4d5e2";
    for (let i = 0; i < 9; i += 1) ctx.fillRect(i * 125 + 18, 70, 89, 80);
    ctx.fillStyle = "#b9c5d0";
    ctx.fillRect(0, 442, 1000, 78);
    ctx.fillStyle = "#5a6679";
    ctx.fillRect(0, BELT, 1000, 30);
    ctx.fillStyle = "#3d4759";
    ctx.fillRect(0, BELT + 26, 1000, 6);
    for (let i = 0; i < 21; i += 1) {
      X.dot(ctx, i * 50 + 12, BELT + 15, 10, "#8794a8");
      X.dot(ctx, i * 50 + 12, BELT + 15, 3, "#3d4759");
    }
    ctx.fillStyle = "#2b1638";
    ctx.beginPath();
    ctx.moveTo(cx(CULPRIT) - 23, BELT);
    ctx.lineTo(1000, BELT);
    ctx.lineTo(1000, BELT + 7);
    for (let x = 1000; x > cx(CULPRIT) - 10; x -= 16) ctx.lineTo(x, BELT + 6 + X.hash(x) * 14);
    ctx.closePath();
    ctx.fill();
    for (let i = 0; i < N; i += 1) crate(ctx, i, {fill: i === CULPRIT ? "#b4476b" : "#d2a15c", edge: i === CULPRIT ? "#8c2f50" : "#a97a3d", oily: i >= CULPRIT});
    X.tag(ctx, "The fault starts here", cx(CULPRIT), 486, {size: 15, fill: "#2b1638", color: "#fff"});
    X.line(ctx, [[cx(CULPRIT), 471], [cx(CULPRIT), BELT + 34]], {color: "#2b1638", width: 2.5});
    X.text(ctx, "Older commits", 34, 486, {size: 15, color: "#4b5a6d"});
    X.text(ctx, "Newest", 966, 486, {size: 15, color: "#4b5a6d", align: "right"});
    ctx.fillStyle = "#e7a72f";
    ctx.fillRect(0, 44, 1000, 13);
    ctx.fillStyle = "#c78a1c";
    for (let x = 0; x < 1000; x += 34) ctx.fillRect(x, 44, 15, 13);
    const gx = f.done ? cx(f.pick) : gantryX(f, k, p, k.frames);
    const drop = f.done ? 0 : X.ease(X.seg(p.act, 0.45, 0.62)) * (1 - 0);
    const headY = 168 + drop * 122;
    X.line(ctx, [[gx, 57], [gx, headY]], {color: "#4b5a6d", width: 5, cap: "butt"});
    ctx.fillStyle = "#34415a";
    X.rr(ctx, gx - 34, 36, 68, 28, 6);
    ctx.fill();
    X.rr(ctx, gx - 30, headY - 6, 60, 46, 8);
    ctx.fill();
    const shown = f.done ? 0 : X.seg(p.act, 0.72, 0.8);
    X.dot(ctx, gx, headY + 17, 13, shown > 0.5 ? (f.failed ? "#ff5d6c" : "#4fe0a0") : "#8d9ab0", "#1c2638", 3);
    if (shown > 0.5) {
      X.tag(ctx, f.failed ? "Test fails" : "Test passes", gx, headY - 26, {size: 16, fill: f.failed ? X.ACT : X.GOOD, color: "#fff"});
      if (f.misleading) X.tag(ctx, "Flaky result", gx, headY - 56, {size: 14, fill: "#fff", color: X.INK, stroke: X.INK});
    }
  };

  const mind = (ctx, f, p, k) => {
    ctx.fillStyle = X.PAPER;
    ctx.fillRect(0, 0, 1000, 520);
    const floor = 344;
    const tall = 236;
    const height = v => Math.pow(v, 0.62) * tall;
    const grow = X.ease(X.seg(p.believe, 0.1, 0.9));
    const shown = f.belief.map((v, i) => X.lerp(f.before[i], v, grow));
    X.line(ctx, [[20, floor], [980, floor]], {color: X.FAINT, width: 1.5});
    const asking = p.weigh > 0 && p.act < 1 && !f.done;
    X.text(ctx, asking ? "How much would a test of each commit teach?" : "How likely is each commit to be the cause?", 980, 26, {size: 17, weight: 650, color: asking ? X.WEIGH : X.BELIEVE, align: "right"});
    shown.forEach((v, i) => {
      const h = height(v);
      ctx.fillStyle = "#fff";
      ctx.fillRect(cx(i) - 21, floor - h, 42, h);
      X.stipple(ctx, cx(i) - 20, floor - h, 40, h, 0.62, {color: X.BELIEVE, r: 1.5, gap: 5.2, seed: i});
      ctx.strokeStyle = X.BELIEVE;
      ctx.lineWidth = 2;
      ctx.strokeRect(cx(i) - 21, floor - h, 42, h);
      if (p.believe > 0 && Math.abs(v - f.before[i]) > 0.004 && p.believe < 1) X.line(ctx, [[cx(i) - 21, floor - height(f.before[i])], [cx(i) + 21, floor - height(f.before[i])]], {color: X.FAINT, width: 2, dash: [4, 4]});
      if (v >= 0.085 && !(p.weigh > 0 && p.act < 1 && i === f.pick && !f.done)) X.text(ctx, `${Math.round(v * 100)}%`, cx(i), floor - h - 13, {size: 15, weight: 750, color: X.BELIEVE, align: "center"});
      ctx.strokeStyle = "#8494ad";
      ctx.lineWidth = 1.6;
      ctx.strokeRect(cx(i) - 23, BELT - 50, 46, 50);
      X.text(ctx, String(i + 1), cx(i), BELT - 25, {size: 18, weight: 700, color: X.SOFT, align: "center"});
      /* Evidence so far: one mark per test run. */
      f.runs[i].forEach((failed, r) => {
        const isNew = f.last && f.last.k === i && r === f.runs[i].length - 1;
        ctx.globalAlpha = isNew ? X.seg(p.sense, 0.3, 0.8) : 1;
        const y = BELT + 20 + r * 24;
        if (failed) X.cross(ctx, cx(i), y, 6.5);
        else X.tick(ctx, cx(i), y, 8);
        ctx.globalAlpha = 1;
      });
    });
    X.text(ctx, "Evidence: test results so far", 980, 500, {size: 15, color: X.SOFT, align: "right"});
    if (p.weigh > 0 && !f.done) {
      const up = X.seg(p.weigh, 0, 0.55);
      const settle = X.seg(p.weigh, 0.6, 1);
      const most = Math.max(...f.gains);
      const gy = i => 92 - (f.gains[i] / most) * 40 * X.out(up);
      ctx.globalAlpha = 1 - 0.7 * p.act;
      X.line(ctx, f.gains.map((_, i) => [cx(i), gy(i)]).slice(0, Math.max(2, Math.ceil(up * N))), {color: X.WEIGH, width: 2.4});
      f.gains.forEach((_, i) => i / N <= up && X.dot(ctx, cx(i), gy(i), i === f.pick ? 4 + 5 * settle : 4, i === f.pick ? X.WEIGH : "#fff", X.WEIGH, 2));
      if (settle > 0) {
        X.line(ctx, X.part([[cx(f.pick), gy(f.pick) + 8], [cx(f.pick), BELT - 56]], settle), {color: X.WEIGH, width: 3, dash: [7, 6]});
        X.tag(ctx, `Best question: test ${f.pick + 1}`, cx(f.pick), 132, {size: 15, fill: X.WEIGH, color: "#fff", alpha: settle});
      }
      ctx.globalAlpha = 1;
    }
    if (f.done && p.weigh > 0) {
      const settle = X.ease(p.weigh);
      ctx.strokeStyle = X.WEIGH;
      ctx.lineWidth = 5 * settle;
      ctx.strokeRect(cx(f.top) - 30, BELT - 57, 60, 64);
      X.tag(ctx, `Commit ${f.top + 1}: ${COMMITS[f.top]}`, cx(f.top), 60, {size: 16, fill: X.WEIGH, color: "#fff", alpha: settle});
    }
  };

  X.scenes.push({
    id: "ci", name: "Build failure triage", mission: "Find which of 16 commits broke the build, using a test that sometimes lies.",
    method: "Bayesian bisection", unit: "Each cycle is one test run.",
    twist: {label: "Make the test flakier", note: "The test now fails on 25% of good commits instead of 10%. Watch how many more runs it needs."},
    spec: [["Performance", "Right commit found with few test runs"], ["Environment", "Partially observable, stochastic, sequential, static, discrete"], ["Actuators", "Check out a commit, run a test, write a summary"], ["Sensors", "Build status and test results"], ["Agent type", "Utility-based, where the utility is information gained"], ["Human check", "An engineer approves or rejects the revert"]],
    look: "The painted belt shows the real fault. The agent only ever sees ticks and crosses.",
    durations: [700, 1300, 1600, 1700], build, world, mind,
    focus: (f, player) => (player.phase === 3 ? cx(f.pick) : player.phase === 2 ? Math.min(cx(f.pick), 250) : undefined),
  });
})();
