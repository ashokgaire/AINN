/* The step-by-step players of Chapter 4: Reset, Back, Next, Play.
   On an "Algorithm and diagram" slide a frame redraws the example (.k4-step-fig), explains the step and lights up
   the numbered step (.k4-algo li) and the row of the trace (.k4-trace). On a classwork it also reveals the rows of
   the solution tables one by one. The frames are made in chapter4_algorithms.py and chapter4_classwork.py. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const KEYS = ["tt", "unify", "fc", "cnf", "res", "bayes", "enum", "inherit"];

  function player(root) {
    const data = JSON.parse(U.q(root, "script[data-k4s]").textContent);
    const slide = root.closest(".slide") || document;
    const fig = U.q(slide, ".k4-step-fig");
    const original = fig ? fig.innerHTML : "";
    const steps = U.qa(slide, ".k4-algo li");
    const trace = U.qa(slide, ".k4-trace tbody tr");
    const clock = U.ticker();
    const last = data.frames.length - 1;
    let at = 0;
    root.innerHTML = `
      <div class="k4s-head"><h3>${data.title}</h3><span class="c2-small">${data.sub}</span>
        <span class="k4s-nav"><button type="button" data-k="reset">⏮ Reset</button><button type="button" data-k="back">◀ Back</button>
        <button type="button" class="button-primary" data-k="next">Next step ▶</button><button type="button" data-k="play">▶ Play</button><b data-k="count"></b></span></div>
      <div class="k4s-say" data-k="say" aria-live="polite"></div>
      ${data.tables.length ? `<div class="k4s-tables">${data.tables.map((t, i) => `<div class="table-wrap"><table class="k4-roomy k4s-table" data-table="${i}"><thead><tr>${t.head.map(h => `<th>${h}</th>`).join("")}</tr></thead><tbody></tbody></table></div>`).join("")}</div>` : ""}`;
    const $ = n => U.q(root, `[data-k="${n}"]`);

    const draw = () => {
      const f = data.frames[at];
      let svg = null;
      for (let i = at; i >= 0 && svg === null; i -= 1) svg = data.frames[i].svg;
      if (fig) fig.innerHTML = svg === null ? original : svg;
      $("say").innerHTML = f.say;
      steps.forEach((li, i) => li.classList.toggle("k4s-on", f.step === i));
      trace.forEach((tr, i) => tr.classList.toggle("k4s-on", f.trace === i));
      data.tables.forEach((t, ti) => {
        const shown = f.reveal[ti] || 0;
        U.q(root, `[data-table="${ti}"] tbody`).innerHTML = t.rows.map((r, ri) => {
          const vis = ri < shown, now = f.hl && f.hl[0] === ti && f.hl[1] === ri;
          return `<tr class="${vis ? "" : "k4s-hidden"} ${now ? "k4s-now" : ""}">${r.map(c => `<td>${vis ? c : "&nbsp;"}</td>`).join("")}</tr>`;
        }).join("");
      });
      $("count").textContent = `step ${at} / ${last}`;
      $("back").disabled = $("reset").disabled = at === 0;
      $("next").disabled = at === last;
      $("play").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
    };
    const go = d => {
      at = U.clamp(at + d, 0, last);
      if (at === last) clock.stop();
      draw();
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-k]");
      if (!b || b.tagName !== "BUTTON") return;
      const k = b.dataset.k;
      if (k !== "play") clock.stop();
      if (k === "next") go(1);
      else if (k === "back") go(-1);
      else if (k === "reset") { at = 0; draw(); }
      else if (k === "play") {
        if (clock.running) clock.stop();
        else {
          if (at === last) at = 0;
          clock.start(() => go(1), U.reducedMotion() ? 3400 : 2600);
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
      steps.concat(trace).forEach(el => el.classList.remove("k4s-on"));
    };
  }

  KEYS.forEach(k => {
    Sims[`k4-alg-${k}`] = player;
    Sims[`k4-cw-${k}`] = player;
  });
})();
