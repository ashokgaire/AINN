/* Agent X-ray: six working agents, one way of looking at them.
   The canvas holds two renderings of the same moment. Left of the seam is the painted world,
   right of it the agent's ink-drawn belief. The seam travels with the perceive-decide-act loop:
   information crosses into the mind, then an action crosses back out. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = Ch2.xray;
  const W = 1000;
  const H = 520;
  const PHASES = [
    {id: "sense", name: "Sense"},
    {id: "believe", name: "Believe"},
    {id: "weigh", name: "Weigh"},
    {id: "act", name: "Act"},
  ];
  const ORDER = ["robot", "road", "field", "vacuum", "tests", "ci"];

  /* Where the seam rests in each phase. It makes room around the place where the agent is working. */
  const restOf = (phase, focus) => {
    const base = [0.74, 0.34, 0.12, 0.84][phase];
    if (focus === undefined) return base;
    if (phase === 1) return U.clamp(Math.min(base, (focus - 150) / W), 0.022, 1);
    if (phase === 2) return U.clamp(Math.min(base, (focus - 130) / W), 0.022, 1);
    return U.clamp(Math.max(base, (focus + 170) / W), 0, 0.978);
  };

  Ch2["agent-gallery"] = function (root) {
    const scenes = ORDER.map(id => X.scenes.find(s => s.id === id)).filter(Boolean);
    root.classList.add("xr");
    root.innerHTML = `
      <div class="xr-tabs" role="group" aria-label="Choose an agent">${scenes.map(s => `<button type="button" data-scene="${s.id}" aria-pressed="false">${U.esc(s.name)}</button>`).join("")}</div>
      <p class="xr-mission" data-x="mission"></p>
      <div class="xr-main">
        <div class="xr-view">
          <div class="xr-lens">
            <div class="xr-split" aria-hidden="true"><span data-x="split-world"></span><span data-x="split-mind"></span></div>
            <div class="xr-stage"><canvas data-x="canvas" role="img"></canvas></div>
            <div class="xr-seam" data-x="seam" role="slider" tabindex="0" aria-label="Seam between the world and the agent's mind" aria-valuemin="0" aria-valuemax="100"><i></i></div>
          </div>
          ${X.controls({extra: '<button type="button" class="xr-btn xr-twist" data-x="twist"></button><button type="button" class="xr-btn xr-quiet" data-x="free" hidden>Release the seam</button>'})}
        </div>
        <ol class="xr-thought" data-x="thought">${PHASES.map((ph, i) => `<li data-phase="${i}" class="xr-${ph.id}"><button type="button" data-goto="${i}">${ph.name}</button><p></p>${ph.id === "weigh" ? '<div class="xr-options" data-x="options"></div>' : ""}</li>`).join("")}</ol>
      </div>
      <div class="xr-gate" data-x="gate" hidden><p data-x="gate-text"></p><button type="button" class="xr-btn xr-btn-main" data-x="yes"></button><button type="button" class="xr-btn" data-x="no"></button></div>
      <p class="xr-end" data-x="end" role="status" hidden></p>
      <div class="xr-tape"><div class="xr-tape-names"><span>Cycle</span><span>Percept</span><span>Action</span></div><div class="xr-tape-scroll" data-x="tape"></div></div>
      <details class="xr-spec"><summary>Task environment and design</summary><dl data-x="spec"></dl></details>`;
    const $ = name => U.q(root, `[data-x="${name}"]`);
    const canvas = $("canvas");
    const seam = $("seam");
    let scene = scenes[0];
    let episode = null;
    let twistAt = null;
    let decision = null;
    let pinned = null;
    let shownCycle = -1;

    const frameNow = () => episode.frames[Math.min(player.cycle, episode.frames.length - 1)];
    const waiting = () => Boolean(frameNow().gate) && !decision && player.phase === 3 && player.t >= 1;
    const player = X.player({
      cycles: () => episode.frames.length,
      phases: () => 4,
      duration: (_, phase) => scene.durations[phase],
      blocked: () => waiting(),
      onChange: () => render(),
    });
    const progress = () => ({sense: player.of(0), believe: player.of(1), weigh: player.of(2), act: player.of(3)});
    const camera = () => (scene.camera ? scene.camera(frameNow(), progress(), player, episode.frames) : {x: W / 2, y: H / 2, z: 1});
    const seamAt = () => {
      if (pinned !== null) return pinned;
      const focus = scene.focus ? scene.focus(frameNow(), player) : undefined;
      const here = restOf(player.phase, focus);
      if (player.atStart) return 0.62;
      const at = (phase, frame) => restOf(phase, scene.focus ? scene.focus(frame, {phase}) : undefined);
      const before = player.phase ? at(player.phase - 1, frameNow()) : player.cycle ? at(3, episode.frames[player.cycle - 1]) : 0.62;
      return X.lerp(before, here, X.ease(X.seg(player.t, 0, 0.42)));
    };
    const stage = X.stage(canvas, W, H, ctx => {
      const f = frameNow();
      const p = progress();
      const k = {cycle: player.cycle, frames: episode.frames, twistAt: twistAt === null ? 1e9 : twistAt, decision};
      const s = seamAt() * W;
      /* Both halves share one camera, so every line continues across the seam. */
      const cam = camera();
      const ox = U.clamp(W / 2 - cam.x * cam.z, W - W * cam.z, 0);
      const oy = U.clamp(H / 2 - cam.y * cam.z, H - H * cam.z, 0);
      const half = (x, w, paint) => {
        if (w <= 0) return;
        ctx.save();
        ctx.beginPath();
        ctx.rect(x, 0, w, H);
        ctx.clip();
        ctx.translate(ox, oy);
        ctx.scale(cam.z, cam.z);
        X.cssScale *= cam.z;
        paint(ctx, f, p, k);
        X.cssScale /= cam.z;
        ctx.restore();
      };
      half(0, s, scene.world);
      half(s, W - s, scene.mind);
      ctx.fillStyle = X.INK;
      ctx.fillRect(s - 1.5, 0, 3, H);
    });

    const load = keep => {
      episode = scene.build({twistAt, decision});
      shownCycle = -1;
      if (!keep) player.go(0, 0, 0);
    };
    const choose = id => {
      scene = scenes.find(s => s.id === id);
      twistAt = null;
      decision = null;
      U.qa(root, "[data-scene]").forEach(b => {
        const on = b.dataset.scene === id;
        b.classList.toggle("selected", on);
        b.setAttribute("aria-pressed", String(on));
      });
      $("mission").innerHTML = `<b>${U.esc(scene.mission)}</b> ${U.esc(scene.look)}`;
      $("twist").textContent = scene.twist.label;
      $("spec").innerHTML = [["Algorithm", scene.method], ["Time", scene.unit], ...scene.spec].map(([a, b]) => `<dt>${U.esc(a)}</dt><dd>${U.esc(b)}</dd>`).join("");
      load(false);
    };

    const renderOptions = f => {
      const finite = f.options.filter(o => Number.isFinite(o.value)).map(o => o.value);
      const high = Math.max(...finite, 0.001);
      const low = Math.min(0, ...finite);
      $("options").innerHTML = f.options
        .map(o => {
          const width = o.rejected ? 0 : Math.max(2, ((o.value - low) / (high - low || 1)) * 100);
          return `<div class="${o.chosen ? "chosen" : o.rejected ? "rejected" : ""}"><span>${U.esc(o.label)}</span><em>${o.rejected ? U.esc(o.rejected) : U.esc(o.show || U.fmt(o.value, 1))}</em><i style="width:${width}%"></i></div>`;
        })
        .join("");
    };
    const renderTape = () => {
      const tape = $("tape");
      tape.innerHTML = episode.frames
        .slice(0, player.cycle + 1)
        .map((f, i) => `<button type="button" data-cycle="${i}" class="${i === player.cycle ? "now" : ""}${i === twistAt ? " twist" : ""}" aria-label="Go to cycle ${i + 1}"><b>${i + 1}</b><span>${U.esc(f.percept)}</span><span class="${i === player.cycle ? "pending" : ""}">${U.esc(f.action)}</span></button>`)
        .join("");
      tape.scrollLeft = tape.scrollWidth;
    };
    function render() {
      const f = frameNow();
      stage.paint();
      const s = seamAt();
      seam.style.left = `${s * 100}%`;
      seam.setAttribute("aria-valuenow", Math.round(s * 100));
      seam.setAttribute("aria-valuetext", `${Math.round(s * 100)}% world, ${Math.round(100 - s * 100)}% mind`);
      const caption = (node, share, full, short) => {
        node.style.width = `${share * 100}%`;
        const label = share > 0.27 ? full : share > 0.07 ? short : "";
        if (node.textContent !== label) node.textContent = label;
      };
      caption($("split-world"), s, "The world as it is", "World");
      caption($("split-mind"), 1 - s, "What the agent believes", "Mind");
      if (shownCycle !== player.cycle) {
        shownCycle = player.cycle;
        U.qa(root, "[data-phase] > p").forEach((node, i) => (node.textContent = f.say[PHASES[i].id]));
        renderOptions(f);
        renderTape();
      }
      const key = `${player.phase}${player.atStart}`;
      if (root.dataset.at !== key) {
        root.dataset.at = key;
        U.qa(root, "[data-phase]").forEach((li, i) => {
          li.classList.toggle("now", !player.atStart && i === player.phase);
          li.classList.toggle("later", player.atStart || i > player.phase);
        });
        canvas.setAttribute("aria-label", player.atStart ? `${scene.name}. Ready to start.` : `${scene.name}, cycle ${player.cycle + 1}. ${PHASES[player.phase].name}: ${f.say[PHASES[player.phase].id]}`);
      }
      const pending = U.q(root, ".xr-tape .pending");
      if (pending && player.phase === 3) pending.classList.remove("pending");
      else if (!pending && player.phase < 3) U.q(root, ".xr-tape button.now span:last-child")?.classList.add("pending");
      const gate = waiting();
      $("gate").hidden = !gate;
      if (gate) {
        $("gate-text").textContent = f.gate.question;
        $("yes").textContent = f.gate.yes;
        $("no").textContent = f.gate.no;
      }
      const ended = player.atEnd && !gate && episode.end;
      $("end").hidden = !ended;
      if (ended) {
        $("end").textContent = episode.end.text;
        $("end").classList.toggle("bad", !episode.end.ok);
      }
      $("twist").disabled = twistAt !== null || player.atEnd || Boolean(f.gate);
      $("free").hidden = pinned === null;
      bar.sync(gate);
    }
    const bar = X.bindControls(root, player);

    /* A new episode shares every earlier cycle with the old one, so the past never changes. */
    const twist = () => {
      const late = player.phase > 0 || player.t > 0;
      const at = player.cycle + (late && player.cycle + 1 < episode.frames.length ? 1 : 0);
      twistAt = at;
      load(true);
      player.go(at, 0, 0);
      const note = scene.twist.note;
      $("end").hidden = false;
      $("end").classList.remove("bad");
      $("end").textContent = note;
    };
    const decide = value => {
      const at = player.cycle;
      decision = value;
      load(true);
      if (at + 1 < episode.frames.length) {
        player.go(at + 1, 0, 0);
        player.step();
      } else player.go(at, 3, 1);
    };
    $("twist").addEventListener("click", twist);
    $("yes").addEventListener("click", () => decide("yes"));
    $("no").addEventListener("click", () => decide("no"));
    U.q(root, '[data-x="restart"]').addEventListener("click", () => {
      twistAt = null;
      decision = null;
      load(false);
    });
    $("free").addEventListener("click", () => {
      pinned = null;
      render();
    });
    root.addEventListener("click", event => {
      const tab = event.target.closest("[data-scene]");
      if (tab) return choose(tab.dataset.scene);
      const cycle = event.target.closest("[data-cycle]");
      if (cycle) return player.go(Number(cycle.dataset.cycle), 3, 1);
      const phase = event.target.closest("[data-goto]");
      if (phase) player.go(player.cycle, Number(phase.dataset.goto), 1);
    });

    /* Dragging the seam pins it, so a lecturer can X-ray any detail. */
    const pin = x => {
      pinned = U.clamp(x, 0, 1);
      render();
    };
    const drag = event => pin((event.clientX - canvas.getBoundingClientRect().left) / canvas.clientWidth);
    seam.addEventListener("pointerdown", event => {
      seam.setPointerCapture(event.pointerId);
      event.preventDefault();
      seam.focus();
      seam.addEventListener("pointermove", drag);
    });
    seam.addEventListener("pointerup", () => seam.removeEventListener("pointermove", drag));
    seam.addEventListener("pointercancel", () => seam.removeEventListener("pointermove", drag));
    seam.addEventListener("keydown", event => {
      const move = {ArrowLeft: -0.05, ArrowRight: 0.05, Home: -1, End: 1}[event.key];
      if (!move) return;
      event.preventDefault();
      event.stopPropagation();
      pin(seamAt() + move);
    });

    const unbind = X.keys(player);
    choose(scene.id);
    return () => {
      player.destroy();
      stage.destroy();
      unbind();
    };
  };
})();
