/* The practical laboratory: five lab cards. Each one shows its plan, opens its simulation and has its own checkpoint.
   The texts come from LAB_CARDS in chapter2_deck.py, the questions from robot_labs/checkpoints.py. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;

  /* Go to the slide of a simulation and leave a way back to the lab. */
  const openSimulation = (number, lab, mode) => {
    const target = slides.findIndex(s => s.title.startsWith(`Simulation ${number} `));
    const home = current;
    if (target < 0) return;
    showSlide(target);
    const back = document.createElement("button");
    back.type = "button";
    back.className = "lc-back";
    back.textContent = `← Back to Lab ${lab}`;
    back.addEventListener("click", () => showSlide(home));
    U.q(stage, "h1").after(back);
    if (mode) U.q(stage, `[data-lg-mode="${mode}"]`)?.click();
  };

  Ch2["lab-cards"] = function (root) {
    const labs = JSON.parse(U.q(root, "script[data-labs]").textContent);
    const memory = (Ch2._labCard = Ch2._labCard || {open: 0, quiz: false});
    const host = document.createElement("div");
    root.appendChild(host);
    let stopQuiz = null;

    const list = (title, items, extra = "") => `<section><h4>${title}</h4><${extra || "ul"}>${items.map(i => `<li>${i}</li>`).join("")}</${extra || "ul"}></section>`;
    const plan = lab => `<div class="lc-plan">
        ${list("You can do this afterwards", lab.objectives)}
        ${list("Tasks", lab.tasks, "ol")}
        ${list("Questions to answer", lab.questions)}
        ${list("You hand in", lab.submit)}
      </div>`;

    const render = () => {
      if (stopQuiz) stopQuiz();
      stopQuiz = null;
      const lab = labs[memory.open];
      host.innerHTML = `<div class="lc-tabs" role="tablist" aria-label="Labs">${labs.map((l, i) => `<button type="button" role="tab" data-lab="${i}" aria-selected="${i === memory.open}" style="--lab:${l.colour}" class="${i === memory.open ? "selected" : ""}">
            <span class="lc-n">${i + 1}</span><b>${l.short}</b><small>${l.minutes} min · ${l.marks} marks</small></button>`).join("")}</div>
        <article class="lc-card" style="--lab:${lab.colour}">
          <header><div><h3>Lab ${memory.open + 1}: ${lab.title}</h3><p>${lab.idea}</p></div>
            <div class="lc-do">${lab.simulations.map(([number, text, mode]) => `<button type="button" class="button-primary" data-open="${number}" data-mode="${mode || ""}">▶ ${text}</button>`).join("")}
              <button type="button" data-quiz aria-pressed="${memory.quiz}">${memory.quiz ? "← Back to the plan" : "Checkpoint: 4 questions"}</button></div></header>
          ${memory.quiz ? "<div data-questions></div>" : plan(lab)}
          <footer><span>Files</span><code>${lab.notebook}</code><code>${lab.tools}</code><span>${lab.place}</span></footer>
        </article>`;
      if (memory.quiz) {
        const box = U.q(host, "[data-questions]");
        const data = document.createElement("script");
        data.type = "application/json";
        data.setAttribute("data-quiz", "");
        data.textContent = JSON.stringify({items: lab.quiz});
        box.appendChild(data);
        stopQuiz = Ch2.quiz(box);
      }
    };
    host.addEventListener("click", e => {
      const tab = e.target.closest("[data-lab]");
      const sim = e.target.closest("[data-open]");
      if (tab) {
        memory.open = Number(tab.dataset.lab);
        memory.quiz = false;
        render();
        U.q(host, `[data-lab="${memory.open}"]`).focus({preventScroll: true});
      } else if (sim) openSimulation(Number(sim.dataset.open), memory.open + 1, sim.dataset.mode);
      else if (e.target.closest(".lc-do [data-quiz]")) {
        memory.quiz = !memory.quiz;
        render();
      }
    });
    render();
    return () => stopQuiz && stopQuiz();
  };
})();
