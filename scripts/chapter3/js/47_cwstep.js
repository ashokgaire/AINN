/* The walkthrough of a classwork: Reset, Back, Next, Play. Each frame redraws the figure of the slide
   (the element .k3-cw-fig), explains the step and reveals the next rows of the solution tables.
   The frames are made in chapter3_cwsteps.py, from the solution of the lecturer notes. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const KEYS = ["bfs", "dfs", "ids", "ucs", "greedy", "astar", "hill", "anneal", "genetic", "minimax", "alphabeta"];

  function player(root) {
    const data = JSON.parse(U.q(root, "script[data-cw]").textContent);
    const slide = root.closest(".slide") || document;
    const fig = U.q(slide, ".k3-cw-fig");
    const original = fig ? fig.innerHTML : "";
    const clock = U.ticker();
    let at = 0;
    root.innerHTML = `
      <div class="cw-head"><h3>Walk through the solution</h3><span class="c2-small">after the students have tried</span>
        <span class="pq-nav"><button type="button" data-cw="reset">⏮ Reset</button><button type="button" data-cw="back">◀ Back</button>
        <button type="button" class="button-primary" data-cw="next">Next step ▶</button><button type="button" data-cw="play">▶ Play</button><b data-cw="count"></b></span></div>
      <div class="cw-say" data-cw="say" aria-live="polite"></div>
      <div class="cw-tables">${data.tables.map((t, i) => `<div class="table-wrap"><table class="k3-roomy cw-table" data-table="${i}"><thead><tr>${t.head.map(h => `<th>${h}</th>`).join("")}</tr></thead><tbody></tbody></table></div>`).join("")}</div>`;
    const $ = n => U.q(root, `[data-cw="${n}"]`);

    const draw = () => {
      const f = data.frames[at];
      let svg = null;
      for (let i = at; i >= 0 && svg === null; i -= 1) svg = data.frames[i].svg;
      if (fig) fig.innerHTML = svg === null ? original : svg;
      $("say").innerHTML = f.say;
      data.tables.forEach((t, ti) => {
        const shown = f.reveal[ti] || 0;
        U.q(root, `[data-table="${ti}"] tbody`).innerHTML = t.rows.map((r, ri) => {
          const vis = ri < shown, now = f.hl && f.hl[0] === ti && f.hl[1] === ri;
          return `<tr class="${vis ? "" : "cw-hidden"} ${now ? "cw-now" : ""}">${r.map(c => `<td>${vis ? c : "&nbsp;"}</td>`).join("")}</tr>`;
        }).join("");
      });
      $("count").textContent = `step ${at} / ${data.frames.length - 1}`;
      $("back").disabled = $("reset").disabled = at === 0;
      $("next").disabled = at === data.frames.length - 1;
      $("play").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
    };
    const go = d => {
      at = U.clamp(at + d, 0, data.frames.length - 1);
      if (at === data.frames.length - 1) clock.stop();
      draw();
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-cw]");
      if (!b) return;
      const k = b.dataset.cw;
      if (k !== "play") clock.stop();
      if (k === "next") go(1);
      else if (k === "back") go(-1);
      else if (k === "reset") { at = 0; draw(); }
      else if (k === "play") {
        if (clock.running) clock.stop();
        else {
          if (at === data.frames.length - 1) at = 0;
          clock.start(() => go(1), U.reducedMotion() ? 3200 : 2400);
          go(1);
          return;
        }
        draw();
      }
    });
    draw();
    return () => {
      clock.stop();
      if (fig) fig.innerHTML = original;
    };
  }

  KEYS.forEach(k => { Sims[`k3-cw-${k}`] = player; });
})();
