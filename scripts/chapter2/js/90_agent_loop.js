/* The perceive-act loop, running by itself in a virtual room (2.1).
   Each agent works in its own 3D room (89_rooms.js). The ring around the agent is the loop: teal for
   sensing, amber for deciding, red for acting, grey for the world that has changed. The strip below is
   the percept sequence; the indigo entries are the ones the decision really uses, which is the
   difference between P and P*. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const R = Ch2.room;
  const W = 1000;
  const H = 472;
  const VIEW = 402; // the room fills the stage down to here; the percept strip sits below
  const PHASES = [
    {name: "Sense", color: X.SENSE},
    {name: "Decide", color: X.WEIGH},
    {name: "Act", color: X.ACT},
    {name: "World changes", color: "#4b5a6d"},
  ];

  /* ---------- three small worlds with real rules; `memory` switches the agent program ---------- */
  /* mode 0: this percept only (reflex). mode 1: the percept sequence (it remembers which rooms were clean).
     mode 2: a utility. Each lap is one minute. Score of a minute: +1 for every clean room, −1 for every move.
     The utility agent knows that dust comes back with a chance of 20% each minute. In a clean room it compares
     Move (chance that the other room is dusty × 2 points − 1 point for the move) with Wait (0 points).
     Finding dust earlier is worth about 2 points, because the room is clean for longer. */
  const MINUTES = 12;
  const DUST = {5: 0, 8: 1}; // after minute 6 dust settles in room A, after minute 9 in room B
  const vacuum = memory => {
    const mode = Number(memory);
    let w = {at: 0, dirt: [2, 2]};
    const laps = [];
    const worlds = [w];
    const clean = [false, false];
    const seen = [-1, -1];
    let moves = 0;
    let points = 0;
    let wasted = 0;
    let missed = 0;
    for (let i = 0; i < MINUTES; i += 1) {
      const room = "AB"[w.at];
      const other = 1 - w.at;
      const dirty = w.dirt[w.at] > 0;
      clean[w.at] = !dirty;
      seen[w.at] = i;
      const go = w.at ? "Left" : "Right";
      let action;
      let why;
      let uses = 1;
      let long = "";
      if (dirty) [action, why] = ["Suck", "dirty, so suck"];
      else if (mode === 1 && clean[0] && clean[1]) [action, why, uses] = ["Stop", "both rooms were clean", i + 1];
      else if (mode === 2) {
        uses = i + 1;
        if (!clean[other]) {
          [action, why] = [go, `${"AB"[other]} unknown: 1 × 2 − 1 = +1`];
          long = `room ${"AB"[other]} has not been seen yet, so it may be dirty. Move: 1 × 2 − 1 = +1 point. Wait: 0 points. Moving is worth more`;
        }
        else {
          const mins = i - seen[other];
          const chance = Math.min(1, mins * 0.2);
          const worth = chance * 2 - 1;
          const pct = Math.round(chance * 100);
          [action, why] = [worth > 0 ? go : "Wait", `dust in ${"AB"[other]}: ${pct}%, ${pct / 100} × 2 − 1 = ${U.signed(worth, 1)}`];
          long = `room ${"AB"[other]} was seen ${X.plural(mins, "minute")} ago, so the chance of new dust there is ${pct}%. Move: ${pct / 100} × 2 − 1 = ${U.signed(worth, 1)} point. Wait: 0 points. ${worth > 0 ? "Moving" : "Waiting"} is worth more`;
        }
      } else [action, why] = [go, "clean, so move on"];
      const next = {at: w.at, dirt: [...w.dirt]};
      if (action === "Suck") {
        next.dirt[w.at] = 0;
        clean[w.at] = true;
      }
      if (action === "Left") next.at = 0;
      if (action === "Right") next.at = 1;
      const fell = DUST[i];
      if (fell !== undefined) next.dirt[fell] = 1;
      const moved = action === "Left" || action === "Right";
      if (moved) moves += 1;
      if (moved && !next.dirt[next.at]) wasted += 1;
      if ((action === "Stop" || action === "Wait") && (next.dirt[0] || next.dirt[1])) missed += 1;
      const tidy = next.dirt.filter(d => !d).length;
      points += tidy - (moved ? 1 : 0);
      const dust = fell !== undefined ? ` Dust settles in room ${"AB"[fell]}.` : "";
      const change = action === "Suck" ? `Room ${room} is clean now.${dust}`
        : action === "Stop" ? (dust ? `${dust.trim()} The robot does not notice.` : next.dirt[0] || next.dirt[1] ? "The dust stays." : "Nothing moves.")
        : action === "Wait" ? `The robot rests and saves energy.${dust}`
        : `The robot is in room ${"AB"[next.at]} now.${dust}`;
      laps.push({percept: `${room}, ${dirty ? "dirty" : "clean"}`, action, why, long, uses, change, minute: i + 1, tidy, moves, points});
      worlds.push(next);
      w = next;
    }
    const score = `Score after ${MINUTES} minutes: ${points} (${moves} moves).`;
    const end = [
      `It never stops checking: ${X.plural(wasted, "move")} led to a clean room, yet that habit is how it finds the new dust. ${score}`,
      `It remembers that both rooms were clean and stops. That saves energy, but it never sees the new dust. ${score}`,
      `It weighs each move against its cost: it waits while the other room is probably clean, and checks when dust has become likely. ${score}`,
    ][mode];
    return {laps, worlds, end, points, moves};
  };
  const thermostat = memory => {
    const rng = U.rng(12);
    let w = {t: 16.5, heat: 0, on: false, out: 6};
    const laps = [];
    const worlds = [w];
    let before = null;
    let high = 0;
    let off = 0;
    for (let i = 0; i < 11; i += 1) {
      const reading = Math.round((w.t + (rng() - 0.5) * 0.1) * 10) / 10;
      const trend = before === null ? 0 : reading - before;
      const guess = reading + (memory ? trend * 2 : 0);
      const on = guess < 20;
      const heat = w.heat + ((on ? 1 : 0) - w.heat) * 0.25;
      const next = {t: w.t + heat * 3 - (w.t - w.out) * 0.06, heat, on, out: w.out};
      laps.push({
        percept: `${U.fmt(reading, 1)} °C`, action: on ? "Heater on" : "Heater off", uses: memory && before !== null ? 2 : 1,
        why: memory && before !== null ? `expects ${U.fmt(guess, 1)}, ${on ? "below 20" : "20 or more"}` : `${on ? "below" : "not below"} 20 degrees`,
        change: `The room ${next.t > w.t + 0.05 ? "warms" : next.t < w.t - 0.05 ? "cools" : "stays"} ${next.t > w.t + 0.05 || next.t < w.t - 0.05 ? "to" : "at"} ${U.fmt(next.t, 1)} °C.${!on && next.t > w.t ? " The radiator is still hot." : ""}`,
      });
      high = Math.max(high, next.t);
      if (i > 2) off += Math.abs(next.t - 20) / 8;
      before = reading;
      worlds.push(next);
      w = next;
    }
    return {laps, worlds, end: `${memory ? "It compares the last two readings and switches off early." : "It reacts only to the latest reading, so the hot radiator carries it past the target."} Highest temperature ${U.fmt(high, 1)} °C, ${U.fmt(off, 1)} degrees away from 20 on average after warming up.`};
  };
  const tester = memory => {
    const commits = [[4, 17, 31], [17], []];
    let version = 0;
    let w = {version, shown: [], note: "New pull request"};
    const laps = [];
    const worlds = [w];
    let percept = "Pull request opened";
    let pending = "run";
    let failed = null;
    let total = 0;
    for (let i = 0; i < 12 && percept; i += 1) {
      let lap;
      let next;
      if (pending === "run") {
        const some = memory && failed && failed.length;
        const set = some ? failed : Array.from({length: 40}, (_, k) => k);
        const bad = commits[version].filter(t => set.includes(t));
        total += set.length;
        lap = {percept, action: some ? `Run ${X.plural(set.length, "test")}` : "Run all 40 tests", uses: some ? i + 1 : 1, why: some ? "these failed before" : "code changed, so test", change: bad.length ? `${X.plural(bad.length, "test")} ${bad.length === 1 ? "fails" : "fail"}.` : "Every test that ran passes."};
        next = {version, shown: set.map(t => [t, !bad.includes(t)]), note: bad.length ? `${bad.length} failing` : "Passing"};
        percept = bad.length ? `${bad.length} of ${set.length} fail` : set.length === 1 ? "That test passes" : `All ${set.length} pass`;
        pending = bad.length ? "comment" : some ? "final" : "done";
        failed = bad;
      } else if (pending === "comment") {
        lap = {percept, action: "Comment on the PR", uses: 1, why: "failures, so tell the author", change: "The developer reads it and pushes a new commit."};
        version += 1;
        next = {version, shown: [], note: "New commit"};
        percept = "New commit";
        pending = "run";
      } else if (pending === "final") {
        total += 40;
        lap = {percept, action: "Run all 40 tests", uses: i + 1, why: "only a few were checked", change: "Every test passes."};
        next = {version, shown: Array.from({length: 40}, (_, k) => [k, true]), note: "Passing"};
        percept = "All 40 pass";
        pending = "done";
      } else {
        lap = {percept, action: "Mark check green", uses: 1, why: "all pass, so approve", change: "The pull request can be reviewed by a person."};
        next = {...w, note: "Ready for review"};
        percept = null;
      }
      laps.push(lap);
      worlds.push(next);
      w = next;
    }
    return {laps, worlds, end: `${memory ? "It remembers which tests failed and checks those first" : "Every commit looks new to it, so it runs everything again"}: ${total} test runs in total.`};
  };

  const EXAMPLES = {
    vacuum: {name: "Vacuum robot", sim: vacuum, sensor: "dirt sensor and position", actuator: "wheels and suction"},
    thermostat: {name: "Thermostat", sim: thermostat, sensor: "thermometer", actuator: "heater switch"},
    tester: {name: "Software test agent", sim: tester, sensor: "repository events and test reports", actuator: "test runner and comments", note: " Real software has no body; the robot only stands in for the program."},
  };

  Ch2["agent-loop"] = function (root) {
    root.classList.add("xr");
    root.innerHTML = `
      <div class="xr-tabs" role="group" aria-label="Choose an agent">${Object.entries(EXAMPLES).map(([k, e]) => `<button type="button" data-ex="${k}">${e.name}</button>`).join("")}</div>
      <div class="xr-stage xr-whole xr-virtual" style="--ar:${W / H}"><canvas class="xr-room" data-x="room" style="aspect-ratio:${W}/${VIEW}" aria-hidden="true"></canvas><canvas data-x="canvas" role="img"></canvas></div>
      <p class="xr-line" data-x="line" role="status"></p>
      ${X.controls({extra: `<span class="xr-choice" role="group" aria-label="What the decision may use"><button type="button" data-mem="0">Uses this percept only</button><button type="button" data-mem="1">Uses the percept sequence</button><button type="button" data-mem="2" data-only="vacuum">Uses a utility</button></span>`})}
      <p class="xr-score" data-x="score" hidden></p>
      <p class="xr-end" data-x="end" hidden></p>`;
    const $ = name => U.q(root, `[data-x="${name}"]`);
    const alive = !U.reducedMotion();
    const engine = R.engine($("room"), {onLost: () => paint()});
    const rooms = {};
    const look = {yaw: 0, pitch: 0};
    let key = "vacuum";
    let memory = 0;
    let run = null;
    let room = null;
    let starter = null;
    let dirty = true;
    let focus = W / 2;
    const opening = () => player.cycle === 0 && player.phase === 0;
    const player = X.player({
      cycles: () => run.laps.length,
      phases: () => 4,
      duration: (cycle, phase) => (cycle + phase === 0 ? 2700 : room ? room.duration(run.laps[cycle])[phase] : 900),
      onChange: () => render(),
    });
    /* The first phase opens on a close-up of the agent, then the camera pulls back while it senses. */
    const state = now => ({
      cycle: player.cycle,
      phase: player.phase,
      t: opening() ? X.seg(player.t, 0.45, 1) : player.t,
      hero: opening() ? 1 - X.ease(X.seg(player.t, 0, 0.6)) : 0,
      time: alive ? now / 1000 : 1,
      laps: run.laps,
      worlds: run.worlds,
      lap: run.laps[player.cycle],
      a: run.worlds[player.cycle],
      b: run.worlds[player.cycle + 1],
    });
    const camera = s => {
      const {hero, main} = room;
      const k = s.hero;
      /* However the room is turned, the camera backs off until all of it is in the picture. */
      const wide = look.yaw || look.pitch ? R.fit(engine, {...main, yaw: main.yaw + look.yaw, pitch: U.clamp(main.pitch + look.pitch, 0.12, 1.35)}, room.box, room.window, W / VIEW) : main;
      const near = {...hero, yaw: hero.yaw + look.yaw, pitch: U.clamp(hero.pitch + look.pitch, 0.06, 1.2)};
      const shot = {at: wide.at.map((v, i) => X.lerp(v, near.at[i], k))};
      ["yaw", "pitch", "dist", "fov"].forEach(q => (shot[q] = X.lerp(wide[q], near[q], k)));
      return engine.camera(shot, W / VIEW);
    };

    /* ---------- the percept strip ---------- */
    const strip = (ctx, s) => {
      ctx.fillStyle = "#fff";
      ctx.fillRect(0, VIEW, W, H - VIEW);
      ctx.fillStyle = "#d5deea";
      ctx.fillRect(0, VIEW, W, 1.5);
      const left = 84;
      const rows = [VIEW + 14, VIEW + 34, VIEW + 56];
      X.text(ctx, "Percept", 14, rows[1], {size: 14.5, weight: 750, color: X.SENSE});
      X.text(ctx, "Action", 14, rows[2], {size: 14.5, weight: 750, color: X.ACT});
      ctx.font = X.font(14, 650);
      const need = run.laps.map(l => Math.max(ctx.measureText(l.percept).width, ctx.measureText(l.action).width) + 16);
      const total = need.reduce((a, b) => a + b, 0);
      const spare = (W - left - 6 - total) / need.length;
      const fit = spare < 0 ? (W - left - 6) / total : 1;
      let x = left;
      const cells = need.map(w => {
        const cell = {x, w: w * fit + Math.max(0, spare)};
        x += cell.w;
        return cell;
      });
      const uses = s.lap.uses;
      const shown = s.hero < 1 ? (s.phase > 1 ? 1 : s.phase === 1 ? s.t : 0) : 0;
      if (shown > 0) {
        const first = cells[s.cycle - uses + 1];
        const last = cells[s.cycle];
        const from = X.lerp(last.x, first.x, X.ease(X.seg(shown, 0, 0.6)));
        X.rr(ctx, from + 2, VIEW + 23, last.x + last.w - from - 4, 22, 6);
        ctx.fillStyle = "#e7e3fb";
        ctx.fill();
        ctx.strokeStyle = X.BELIEVE;
        ctx.lineWidth = 2;
        ctx.stroke();
      }
      cells.forEach((cell, i) => {
        const now = i === s.cycle;
        const mid = cell.x + cell.w / 2;
        const size = 14 * Math.max(0.82, fit);
        X.text(ctx, String(i + 1), mid, rows[0], {size: 12.5, weight: now ? 800 : 600, align: "center", color: now ? X.INK : X.SOFT, alpha: i > s.cycle ? 0.5 : 1});
        const sensed = i < s.cycle ? 1 : now ? (s.phase > 0 ? 1 : X.seg(s.t, 0.6, 0.85)) : 0;
        const acted = i < s.cycle ? 1 : now ? (s.phase > 2 ? 1 : s.phase === 2 ? X.seg(s.t, 0, 0.12) : 0) : 0;
        if (sensed) X.text(ctx, run.laps[i].percept, mid, rows[1], {size, weight: 650, align: "center", color: X.SENSE, alpha: sensed});
        if (acted) X.text(ctx, run.laps[i].action, mid, rows[2], {size, weight: 650, align: "center", color: X.ACT, alpha: acted});
      });
    };
    const speech = (ctx, value, color, [x, y], alpha, below) => {
      const way = below ? -1 : 1;
      const top = U.clamp(y - 26 * way, 60, VIEW - 18);
      ctx.save();
      ctx.globalAlpha *= alpha;
      ctx.beginPath();
      ctx.moveTo(x - 8, top + 12 * way);
      ctx.lineTo(x + 8, top + 12 * way);
      ctx.lineTo(x, top + 25 * way);
      ctx.fillStyle = color;
      ctx.fill();
      ctx.restore();
      X.tag(ctx, value, x, top, {size: 18, weight: 700, fill: color, color: "#fff", alpha});
    };
    const loopWords = (ctx, s, alpha) => {
      ctx.font = X.font(15, 750);
      let x = W - 10 - PHASES.reduce((sum, p) => sum + ctx.measureText(p.name).width + 22, 0);
      PHASES.forEach((p, i) => {
        const on = i === s.phase;
        ctx.font = X.font(15, 750);
        const w = ctx.measureText(p.name).width;
        if (on) {
          ctx.save();
          ctx.globalAlpha *= alpha;
          X.rr(ctx, x - 2, 11, w + 20, 26, 13);
          ctx.fillStyle = p.color;
          ctx.fill();
          ctx.restore();
        }
        X.text(ctx, p.name, x + 8, 24.5, {size: 15, weight: 750, color: on ? "#fff" : p.color, alpha});
        x += w + 22;
      });
    };

    const stage = X.stage($("canvas"), W, H, ctx => {
      const s = state(performance.now());
      if (room && !engine.lost) {
        const cam = camera(s);
        const frame = room.frame(s, cam);
        engine.render({...frame, cam});
        const at = p => {
          const q = cam.project(p);
          return [q[0] * W, q[1] * VIEW];
        };
        focus = X.lerp(at(frame.anchor)[0], W / 2, s.hero);
        const wide = 1 - X.seg(s.hero, 0, 0.35);
        if (wide) {
          room.labels(ctx, at, s, wide, frame);
          const say = [
            [s.lap.percept, X.seg(s.t, 0.55, 0.75)],
            [s.lap.why, X.seg(s.t, 0.15, 0.4)],
            [s.lap.action, X.seg(s.t, 0, 0.1)],
          ][s.phase];
          if (say && say[1]) speech(ctx, say[0], PHASES[s.phase].color, at(frame.anchor), say[1] * wide, frame.below);
          if (frame.note) speech(ctx, frame.note.text, PHASES[3].color, at(frame.note.at), 1);
          loopWords(ctx, s, wide);
        }
        const close = X.seg(s.hero, 0.6, 1);
        if (close) {
          room.callouts.forEach(c => {
            const [x, y] = at(c.at);
            const color = PHASES[c.kind].color;
            const end = [x + c.to[0], y + c.to[1]];
            X.line(ctx, [[x, y], end], {color, width: 2, alpha: close});
            X.dot(ctx, x, y, 4.5 * close, color, "#fff", 2);
            X.tag(ctx, c.text, end[0] + Math.sign(c.to[0]) * 40, end[1], {size: 16.5, weight: 700, fill: color, color: "#fff", alpha: close});
          });
          X.tag(ctx, room.agent, 0, 26, {size: 17, weight: 800, alpha: close * 0.94});
        }
        if (wide) X.text(ctx, `Environment: ${room.env}`, 16, 24, {size: 17, weight: 800, alpha: wide, halo: "#ffffffb0"});
      } else {
        ctx.fillStyle = "#eef2f8";
        ctx.fillRect(0, 0, W, VIEW);
        X.text(ctx, "The 3D room needs WebGL 2, which is not available in this browser.", W / 2, VIEW / 2 - 14, {size: 19, weight: 700, align: "center"});
        X.text(ctx, "The loop still runs: follow it in the strip and the sentence below.", W / 2, VIEW / 2 + 16, {size: 16, align: "center", color: X.SOFT});
      }
      strip(ctx, s);
    });

    function paint() {
      const moving = dirty;
      dirty = false;
      if (!run) return;
      stage.paint();
      /* On a phone the picture is wider than the screen, so keep the agent in view. */
      const box = $("canvas").parentElement;
      if (moving && box.scrollWidth > box.clientWidth + 4) box.scrollLeft = (focus / W) * box.scrollWidth - box.clientWidth / 2;
    }
    /* Frames come from one clock: full rate while something happens, half rate while it only idles. */
    let raf = null;
    let last = 0;
    const tick = now => {
      raf = requestAnimationFrame(tick);
      if (!dirty && now - last < 32) return;
      if (engine && dirty) engine.pace(now - last);
      last = now;
      paint();
    };

    const wait = () => {
      clearTimeout(starter);
      starter = null;
    };
    const load = () => {
      run = EXAMPLES[key].sim(memory);
      if (engine) {
        if (!rooms[key]) {
          rooms[key] = R.rooms[key](engine);
          rooms[key].main = R.fit(engine, rooms[key].main, rooms[key].box, rooms[key].window, W / VIEW);
        }
        room = rooms[key];
        room.load(run);
      }
      look.yaw = look.pitch = 0;
      U.qa(root, "[data-ex]").forEach(b => {
        b.classList.toggle("selected", b.dataset.ex === key);
        b.setAttribute("aria-pressed", String(b.dataset.ex === key));
      });
      U.qa(root, "[data-mem]").forEach(b => {
        const on = Number(b.dataset.mem) === memory;
        b.hidden = Boolean(b.dataset.only) && b.dataset.only !== key;
        b.classList.toggle("selected", on);
        b.setAttribute("aria-pressed", String(on));
      });
      player.go(0, 0, 0);
      wait();
      /* The agent is autonomous, so it starts without being told. */
      if (alive) starter = setTimeout(() => player.atStart && player.play(), 2800);
    };
    const bar = X.bindControls(root, player);
    function render() {
      dirty = true;
      if (!alive) paint();
      if (!player.atStart) wait();
      const ex = EXAMPLES[key];
      const lap = run.laps[player.cycle];
      const text = player.atStart
        ? ["", `Sensors (teal): ${ex.sensor}. Actuators (red): ${ex.actuator}.${ex.note || (alive ? " It starts working by itself; press Pause or Step to take control." : " Press Step.")}`]
        : [
            ["Sense", `percept ${player.cycle + 1} is “${lap.percept}”. The percept sequence now has ${X.plural(player.cycle + 1, "entry", "entries")}.`],
            ["Decide", `${lap.long || lap.why}. ${lap.uses > 1 ? `The decision uses ${lap.uses} percepts.` : "The decision uses one percept."}`],
            ["Act", `“${lap.action}” goes out through an actuator.`],
            ["World changes", lap.change + " The next percept will come from this new world."],
          ][player.phase];
      const key2 = text.join();
      if ($("line").dataset.key !== key2) {
        $("line").dataset.key = key2;
        $("line").innerHTML = `${text[0] ? `<b style="color:${PHASES[player.phase].color}">${text[0]}:</b> ` : ""}${U.esc(text[1].charAt(0).toUpperCase() + text[1].slice(1))}`;
        $("canvas").setAttribute("aria-label", `${ex.name} in a virtual room. ${text.join(": ")}`);
      }
      const scored = key === "vacuum" && !player.atStart;
      $("score").hidden = !scored;
      if (scored) {
        const done = player.phase === 3 ? lap : run.laps[player.cycle - 1];
        $("score").innerHTML = done
          ? `<b>After minute ${done.minute} of ${run.laps.length}</b> · clean rooms now: ${done.tidy} · moves so far: ${done.moves} · <b>score ${done.points}</b> <span>(each minute: +1 for every clean room, −1 for every move)</span>`
          : `<b>Minute 1 of ${run.laps.length} is running</b> · <b>score 0</b> <span>(each minute: +1 for every clean room, −1 for every move)</span>`;
      }
      $("end").hidden = !player.atEnd;
      if (player.atEnd) $("end").textContent = run.end + (key === "vacuum" ? ` Compare: this percept only ${vacuum(0).points}, percept sequence ${vacuum(1).points}, utility ${vacuum(2).points}.` : "");
      bar.sync(false);
    }
    root.addEventListener("click", event => {
      if (event.target.closest(".xr-controls")) wait();
      const ex = event.target.closest("[data-ex]");
      if (ex) {
        key = ex.dataset.ex;
        if (key !== "vacuum" && memory === 2) memory = 0;
        return load();
      }
      const mem = event.target.closest("[data-mem]");
      if (mem) {
        memory = Number(mem.dataset.mem);
        load();
      }
    });
    /* Drag to look around the room; double-click returns to the usual view. */
    const top = $("canvas");
    let grab = null;
    top.addEventListener("pointerdown", e => {
      if (!room) return;
      grab = {x: e.clientX, y: e.clientY, yaw: look.yaw, pitch: look.pitch};
      top.setPointerCapture(e.pointerId);
    });
    top.addEventListener("pointermove", e => {
      if (!grab) return;
      look.yaw = U.clamp(grab.yaw - (e.clientX - grab.x) * 0.004, -0.75, 0.75);
      if (e.pointerType !== "touch") look.pitch = U.clamp(grab.pitch + (e.clientY - grab.y) * 0.004, -0.45, 0.6);
      dirty = true;
      if (!alive) paint();
    });
    ["pointerup", "pointercancel"].forEach(type => top.addEventListener(type, () => (grab = null)));
    top.addEventListener("dblclick", () => {
      look.yaw = look.pitch = 0;
      dirty = true;
      if (!alive) paint();
    });
    const unbind = X.keys(player);
    load();
    if (alive) raf = requestAnimationFrame(tick);
    return () => {
      wait();
      cancelAnimationFrame(raf);
      player.destroy();
      stage.destroy();
      unbind();
      if (engine) engine.destroy();
    };
  };
  Ch2._loop = {vacuum, thermostat, tester};
})();
