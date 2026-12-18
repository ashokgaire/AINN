/* The four stages of every experiment: observe, predict, experiment, explain. Shared by all simulations of Chapters 3 to 7.
   The run starts only after a prediction, and the explanation opens only after the run. */
(function () {
  "use strict";
  const U = window.Ch2Sims.util;

  U.config = root => JSON.parse(U.q(root, "script[data-config]").textContent || "{}");

  /* experiments: [{id, name, observe, ask, options, answer, steps, explain}]. open(experiment) prepares it, open(null) is free play. */
  U.guide = (host, {experiments, open}) => {
    const book = Object.fromEntries(experiments.map(e => [e.id, {chosen: null, ended: false}]));
    let now = experiments[0] || null;
    let message = "";
    const draw = () => {
      if (!experiments.length) return;
      const mine = now && book[now.id];
      const steps = () => {
        const right = mine.chosen === now.answer;
        return `<div class="lg-steps">
          <section><h5><i>1</i>Observe</h5><p>${now.observe}</p></section>
          <section class="${mine.chosen === null ? "now" : ""}"><h5><i>2</i>Predict</h5><p>${now.ask}</p><div class="lg-options">${now.options.map((o, i) => `<button type="button" data-g-predict="${i}" class="${mine.chosen === i ? "selected" : ""}" ${mine.ended ? "disabled" : ""}>${o}</button>`).join("")}</div></section>
          <section class="${mine.chosen !== null && !mine.ended ? "now" : ""}"><h5><i>3</i>Experiment</h5><ol>${now.steps.map(s => `<li>${s}</li>`).join("")}</ol>${message ? `<p class="lg-message" role="status">${message}</p>` : ""}</section>
          <section class="${mine.ended ? "now" : "wait"}"><h5><i>4</i>Explain</h5>${mine.ended ? `<p><b>${right ? "Your prediction was right." : `Your prediction was different. Right is: ${now.options[now.answer]}.`}</b></p><p>${now.explain}</p>` : "<p>The explanation opens when the experiment is finished.</p>"}</section></div>`;
      };
      host.innerHTML = `<div class="lg"><div class="lg-top"><span class="c2-seg" role="group" aria-label="Mode"><button type="button" data-g-mode="guided" class="${now ? "selected" : ""}">Guided experiments</button><button type="button" data-g-mode="free" class="${now ? "" : "selected"}">Free play</button></span>
        ${now ? `<span class="lg-list">${experiments.map(e => `<button type="button" data-g-open="${e.id}" class="${e === now ? "selected" : ""} ${book[e.id].ended ? "done" : ""}" title="${U.esc(e.name)}"><b>${book[e.id].ended ? "✓" : e.id}</b>${e === now ? ` ${e.name}` : ""}</button>`).join("")}</span>` : ""}</div>${now ? steps() : ""}</div>`;
    };
    host.addEventListener("click", event => {
      const guess = event.target.closest("[data-g-predict]");
      const go = event.target.closest("[data-g-open]");
      const mode = event.target.closest("[data-g-mode]");
      if (guess && now && !book[now.id].ended) {
        book[now.id].chosen = Number(guess.dataset.gPredict);
        message = "";
      } else if (go) {
        now = experiments.find(e => e.id === go.dataset.gOpen);
        message = "";
        open(now);
      } else if (mode) {
        now = mode.dataset.gMode === "free" ? null : now || experiments[0];
        message = "";
        open(now);
      } else return;
      draw();
    });
    draw();
    return {
      get now() {
        return now;
      },
      /* May the run start? In a guided experiment a prediction comes first. */
      allow() {
        if (!now || book[now.id].chosen !== null) return true;
        message = "First click your prediction in step 2.";
        draw();
        return false;
      },
      /* Call this when the run of the experiment is over. */
      finish() {
        if (!now || book[now.id].chosen === null || book[now.id].ended) return;
        book[now.id].ended = true;
        message = "";
        draw();
      },
      say(text) {
        if (text === message) return;
        message = text;
        draw();
      },
    };
  };
})();
