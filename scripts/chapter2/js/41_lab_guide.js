/* The laboratory side of Simulation 4: guided experiments, challenge mode and the results table for Lab 3.
   40_architectures.js runs the agents. This file only asks for a prediction, sets up an experiment and reads
   the finished run. Every number in an explanation comes from the simulation. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const n = value => U.fmt(value, Number.isInteger(value) ? 0 : 1).replace("-", "−");
  const run = a => `${a.steps} steps, score ${n(a.score)}`;

  /* who(after, before): the agents that answer the question. before = the same robots in the world named in `compare`. */
  const EXPERIMENTS = [
    {
      id: "A", name: "The U-shaped trap", setup: {preset: "trap", select: "reflex"},
      observe: "A wall in the shape of a U stands between the start and the goal.",
      ask: "Which agent will not reach the goal?",
      who: r => r.filter(a => !a.reached),
      steps: ["Press <b>Run all five</b>.", "Click <b>R</b>, then press <b>Step</b> a few times. Which percept comes back?"],
      explain: r => `<b>R</b> is still at the wall after ${r.reflex.steps} steps. The same percept comes back, so the same rule fires again. <b>M</b> remembers where it was and gets out (${run(r.model)}). <b>G</b> and <b>U</b> see the trap on the map before they start (${run(r.goal)}). ${r.learning.reached ? "<b>L</b> has practised here." : "<b>L</b> has not practised yet."}`,
    },
    {
      id: "B", name: "A coin away from the route", setup: {preset: "coins", select: "utility"},
      observe: "Two coins lie away from the shortest way. Each one is worth 15 points, and a step costs 1.",
      ask: "Which agent will get the highest score?",
      who: r => r.filter(a => a.score === Math.max(...r.map(b => b.score))),
      steps: ["Press <b>Run all five</b>.", "Compare <b>G</b> and <b>U</b> in the table. Which one takes the longer way?"],
      explain: r => `Both reach the goal. <b>G</b> takes the shortest way and leaves the coins (${run(r.goal)}). <b>U</b> brings ${r.utility.coins} (${run(r.utility)}). A goal only asks “am I there?”. Utility also counts what the way earns and what it costs.`,
    },
    {
      id: "C", name: "Every step costs more", setup: {preset: "coins", select: "utility"}, compare: {cost: 1},
      observe: "The same coins again, but soon the battery is old: every step will cost 3 points.",
      ask: "Which agent will change its route?",
      who: (r, before) => r.filter(a => a.type !== "learning" && a.steps !== before[a.type].steps),
      ready: p => (p.cost >= 3 ? "" : "Set Action cost to 3.0 first."),
      steps: ["Move <b>Action cost</b> from 1.0 to <b>3.0</b>.", "Press <b>Run all five</b> and look at the coins of <b>U</b>."],
      explain: (r, before) => `At cost 1, <b>U</b> took ${before.utility.coins} coins in ${before.utility.steps} steps. Now it takes ${r.utility.coins} in ${r.utility.steps}. The way to the other coin is ${before.utility.steps - r.utility.steps} steps longer, and that costs ${n((before.utility.steps - r.utility.steps) * r.cost)} points for a coin of 15. The other robots never compare points with costs, so they do the same as before.`,
    },
    {
      id: "D", name: "A dangerous shortcut", setup: {preset: "hazard", select: "utility"},
      observe: "The shortest way leads through a wet place. On slippery ground a robot can fall there and lose 20 points.",
      ask: "Which agent will keep out of the wet place?",
      who: r => r.filter(a => a.type !== "learning" && a.hazards === 0),
      ready: p => (p.slip >= 0.2 ? "" : "Set Slip probability to 20% first."),
      steps: ["Move <b>Slip probability</b> to <b>20%</b>.", "Press <b>Run all five</b>.", "One run can be luck, so press <b>Run 20 trials</b> too."],
      explain: r => {
        const t = r.trials();
        return `<b>U</b> walks around the water, because it multiplies the damage of a fall by its probability. The average score in 20 runs: <b>U</b> ${n(t.utility)}, <b>G</b> ${n(t.goal)}, <b>R</b> ${n(t.reflex)}. A single run can still be lucky, so judge the average.`;
      },
    },
    {
      id: "E", name: "Only the next squares", setup: {preset: "trap", select: "goal"}, compare: {sensing: "full"},
      observe: "The trap again, but soon the robots lose the map. They see only the squares around them.",
      ask: "Which agent will lose points?",
      who: (r, before) => r.filter(a => a.type !== "learning" && a.score < before[a.type].score),
      ready: p => (p.sensing === "local" ? "" : "Set Agents’ information to Local sensors only first."),
      steps: ["Set <b>Agents’ information</b> to <b>Local sensors only</b>.", "Press <b>Run all five</b> and follow the blue robot <b>G</b>."],
      explain: (r, before) => `<b>G</b> falls from ${n(before.goal.score)} to ${n(r.goal.score)} points and <b>U</b> from ${n(before.utility.score)} to ${n(r.utility.score)}. They plan through squares they do not know, walk into the U and must come back. <b>M</b> never had a plan, so it keeps ${n(r.model.score)} points. ${r.model.score > r.goal.score ? "Here the simpler robot wins." : ""}`,
    },
    {
      id: "F", name: "Practice", setup: {preset: "trap", select: "learning", forget: true},
      observe: "The learning robot starts without a map and without any experience.",
      ask: "How good will it be after 100 practice runs?",
      options: [["fails", "It still fails"], ["slower", "It arrives, but slower than G"], ["equal", "As good as G"]],
      answer: r => (!r.learning.reached ? "fails" : r.learning.score < r.goal.score ? "slower" : "equal"),
      steps: ["Press <b>Run all five</b> and note the score of <b>L</b>.", "Press <b>Train ×100 episodes</b>.", "Press <b>Run all five</b> again."],
      half: r => (r.episodes < 100 ? `Before practice: <b>L</b> ${r.learning.reached ? "reached the goal by luck" : "did not arrive"} (${run(r.learning)}). Now press <b>Train ×100 episodes</b> and run again.` : ""),
      explain: r => `After ${r.episodes} runs, <b>L</b> needs ${run(r.learning)}. <b>G</b>, which has the map, gets ${n(r.goal.score)}. Nobody showed <b>L</b> the way, it only got points. But it knows this map only: move one wall, and its experience is gone.`,
    },
  ];
  const EMPTY = {start: [1, 3], goal: [8, 3], walls: [], hazards: [], coins: {}};
  const PROBLEMS = {
    trap: ["The dead end", "Build a campus in which the simple reflex agent fails and the goal-based agent delivers."],
    detour: ["A detour that pays", "Build a campus in which the utility-based agent takes a longer way than the goal-based agent and still gets more points."],
    safety: ["Safe on slippery ground", "With a slip probability of 20% or more, the utility-based agent must stay dry while the goal-based agent gets wet."],
    learn: ["Practice instead of a map", "Build your own campus. The learning agent must reach the goal with at least as many points as the goal-based agent."],
    cost: ["When a coin is not worth it", "Find an action cost at which the utility-based agent leaves a coin that it takes on the same campus at a lower cost."],
  };

  /* Saved runs stay while the page is open, also when the class goes to another slide. */
  const book = (Ch2._labBook = Ch2._labBook || {runs: [], notes: {}, predictions: {}, finished: new Set(), mode: "guided", experiment: 0, problem: "trap"});

  const copyText = async text => {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      const area = document.createElement("textarea");
      area.value = text;
      document.body.appendChild(area);
      area.select();
      const done = document.execCommand("copy");
      area.remove();
      return done;
    }
  };

  Ch2.labGuide = function (host, resultsHost, sim) {
    const TYPES = sim.types;
    let message = "";
    let ended = null; // the finished run with everything the explanations need
    const letter = id => TYPES.find(t => t.id === id);
    const experiment = () => EXPERIMENTS[book.experiment];

    const snapshot = compare => {
      const agents = sim.agents();
      const r = TYPES.map(t => ({type: t.id, ...["steps", "score", "coins", "hazards", "bumps", "reached"].reduce((o, k) => ({...o, [k]: agents[t.id][k]}), {})}));
      r.forEach(a => (r[a.type] = a));
      r.cost = sim.params.cost;
      r.episodes = sim.episodes();
      let averages = null;
      r.trials = () => (averages = averages || sim.trials());
      return {r, before: compare ? sim.silent(compare) : null};
    };

    /* ---- what the simulator tells us ---- */
    const guard = () => {
      if (book.mode !== "guided") return true;
      const e = experiment();
      if (!book.predictions[e.id]) message = "Predict first: click an answer.";
      else message = e.ready ? e.ready(sim.params) : "";
      render();
      if (message) U.q(host, "[data-lg-message]")?.animate([{transform: "translateX(0)"}, {transform: "translateX(-5px)"}, {transform: "translateX(5px)"}, {transform: "translateX(0)"}], {duration: U.reducedMotion() ? 0 : 260});
      return !message;
    };
    const finished = () => {
      if (book.mode === "guided") {
        const e = experiment();
        ended = snapshot(e.compare);
        if (!(e.half && e.half(ended.r))) book.finished.add(e.id);
      } else ended = snapshot(null);
      message = "";
      render();
    };
    const changed = () => {
      ended = null;
      message = "";
      render();
    };

    /* ---- guided experiments ---- */
    const open = index => {
      book.experiment = index;
      const e = EXPERIMENTS[index];
      ended = null;
      sim.setup({cost: 1, slip: 0, sensing: "full", ...e.setup});
      render();
    };
    const guided = () => {
      const e = experiment();
      const chosen = book.predictions[e.id];
      const options = e.options || TYPES.map(t => [t.id, t.letter, t.name, t.color]);
      let verdict = "";
      if (ended) {
        const half = e.half ? e.half(ended.r) : "";
        if (half) verdict = `<p>${half}</p>`;
        else {
          const right = e.options ? [e.answer(ended.r)] : e.who(ended.r, ended.before).map(a => a.type);
          const names = right.map(id => (e.options ? e.options.find(o => o[0] === id)[1] : letter(id).name)).join(", ") || "none of them";
          verdict = `<p class="${right.includes(chosen) ? "c2-good" : "c2-bad"}">${right.includes(chosen) ? "Your prediction fits." : "It came out differently."} ${e.options ? "" : "In this run: "}${names}.</p><p>${e.explain(ended.r, ended.before)}</p>`;
        }
      }
      return `<div class="lg-steps">
          <section><h5><i>1</i>Observe</h5><p>${e.observe}</p></section>
          <section class="${chosen ? "" : "now"}"><h5><i>2</i>Predict</h5><p>${e.ask}</p><div class="lg-options">${options.map(o => `<button type="button" data-lg-predict="${o[0]}" class="${chosen === o[0] ? "selected" : ""}" ${o[3] ? `style="--agent:${o[3]}" title="${o[2]}" aria-label="${o[2]}"` : ""} aria-pressed="${chosen === o[0]}">${o[1]}</button>`).join("")}</div></section>
          <section class="${chosen && !ended ? "now" : ""}"><h5><i>3</i>Experiment</h5><ol>${e.steps.map(s => `<li>${s}</li>`).join("")}</ol>${message ? `<p class="lg-message" data-lg-message role="status">${message}</p>` : ""}</section>
          <section class="${ended ? "now" : "wait"}"><h5><i>4</i>Explain</h5>${verdict || "<p>The explanation opens when the run is finished.</p>"}</section>
        </div>`;
    };

    /* ---- challenge mode ---- */
    const problem = id => {
      book.problem = id;
      ended = null;
      message = "";
      sim.setup({layout: EMPTY, cost: 1, slip: 0, sensing: "full", select: "reflex", forget: true});
      render();
    };
    const challenge = () => {
      const [name, text] = PROBLEMS[book.problem];
      return `<div class="lg-problem">
          <section><h5>The problem · ${name}</h5><p>${text}</p><p class="c2-small">Build it yourself with the edit tools and the sliders. There are no steps here.</p></section>
          <section><h5><label for="lg-why">Why does it happen?</label></h5><textarea id="lg-why" data-lg-note rows="3" placeholder="Explain the result in one or two sentences: what did the agent perceive, what did it know, why did it choose this way?">${U.esc(book.notes[book.problem] || "")}</textarea>
            <div class="c2-toolbar"><button type="button" class="button-primary" data-lg-check>Check my campus</button><span class="lg-message" data-lg-message role="status">${message}</span></div></section>
        </div>`;
    };
    const check = () => {
      const id = book.problem;
      const note = (book.notes[id] || "").trim();
      if (sim.solved(id)) {
        message = note.length < 40 ? "The campus works. Now explain why, then check again." : `<span class="c2-good">Solved.</span> The explanation goes with your results. Is it true for other maps too?`;
        if (note.length >= 40) book.finished.add(id);
      } else message = ended ? "The last run does not show it yet." : "Run all five agents first.";
      render();
    };

    /* ---- results for the notebook ---- */
    const label = () => {
      const p = sim.params;
      const where = book.mode === "guided" ? `${experiment().id} ${experiment().name}` : book.mode === "challenge" ? PROBLEMS[book.problem][0] : sim.mapName();
      return `${where} (cost ${n(p.cost)}, slip ${Math.round(p.slip * 100)}%, ${p.sensing === "full" ? "map" : "no map"})`;
    };
    const save = () => {
      if (!sim.done()) {
        U.q(resultsHost, "[data-lg-said]").textContent = "Finish a run first.";
        return;
      }
      const agents = sim.agents();
      book.runs.push({label: label(), rows: TYPES.map(t => ({name: t.name + (t.id === "learning" ? `, ${agents.learning.practice} practice run${agents.learning.practice === 1 ? "" : "s"}` : ""), color: t.color, ...["reached", "steps", "coins", "hazards", "bumps", "score"].reduce((o, k) => ({...o, [k]: agents[t.id][k]}), {})}))});
      results();
    };
    const markdown = () => {
      const lines = ["| Experiment | Agent | Reached goal | Steps | Coins | Hazards | Bumps | Score |", "|---|---|---|---:|---:|---:|---:|---:|"];
      book.runs.forEach(r => r.rows.forEach(a => lines.push(`| ${r.label} | ${a.name} | ${a.reached ? "yes" : "no"} | ${a.steps} | ${a.coins} | ${a.hazards} | ${a.bumps} | ${n(a.score)} |`)));
      const notes = Object.entries(book.notes).filter(([id, text]) => book.finished.has(id) && text.trim());
      if (notes.length) lines.push("", ...notes.map(([id, text]) => `**${PROBLEMS[id][0]}.** ${text.trim().replace(/\s+/g, " ")}`));
      return lines.join("\n");
    };
    const results = (said = "") => {
      const last = book.runs.slice(-6);
      resultsHost.innerHTML = `<div class="lg-results-head"><h4>My results</h4><button type="button" data-lg-save>Save this run</button><button type="button" data-lg-copy ${book.runs.length ? "" : "disabled"}>Copy for my notebook</button><button type="button" data-lg-clear ${book.runs.length ? "" : "disabled"}>Clear</button><span class="c2-small" data-lg-said role="status">${said || (book.runs.length ? `${book.runs.length} saved. ${book.runs.length > 6 ? "The last 6 are shown, all are copied." : ""}` : "Save a finished run to compare it with the next one.")}</span></div>
        ${book.runs.length ? `<div class="c2-table-wrap"><table class="c2-table lg-table"><thead><tr><th>Experiment</th>${TYPES.map(t => `<th><i class="c2-dot" style="background:${t.color}"></i>${t.name}</th>`).join("")}</tr></thead><tbody>${last.map(r => `<tr><td>${U.esc(r.label)}</td>${r.rows.map(a => `<td>${a.reached ? `<b>${n(a.score)}</b>` : `<b class="c2-bad">${n(a.score)}</b>`}<small>${a.reached ? "" : "no goal, "}${a.steps} steps${a.coins ? `, ${a.coins} coin${a.coins > 1 ? "s" : ""}` : ""}${a.hazards ? `, ${a.hazards} wet` : ""}${a.bumps ? `, ${a.bumps} bump${a.bumps > 1 ? "s" : ""}` : ""}</small></td>`).join("")}</tr>`).join("")}</tbody></table></div>` : ""}`;
    };
    resultsHost.addEventListener("click", async e => {
      if (e.target.closest("[data-lg-save]")) save();
      if (e.target.closest("[data-lg-clear]")) {
        book.runs.length = 0;
        results();
      }
      if (e.target.closest("[data-lg-copy]")) {
        const text = markdown();
        const done = await copyText(text);
        results(done ? "Copied. Paste it into the text cell of your notebook." : "This browser blocks copying. Select the text below and press Ctrl + C.");
        if (!done) {
          const area = document.createElement("textarea");
          area.className = "lg-manual";
          area.rows = 6;
          area.readOnly = true;
          area.value = text;
          resultsHost.appendChild(area);
          area.select();
        }
      }
    });

    const render = () => {
      const focus = document.activeElement && host.contains(document.activeElement) && document.activeElement.matches("[data-lg-predict]") ? document.activeElement.dataset.lgPredict : null;
      const tabs = [["guided", "Guided experiments"], ["challenge", "Challenge mode"], ["free", "Free play"]];
      const list = book.mode === "guided" ? EXPERIMENTS.map((e, i) => [String(i), `${e.id}`, e.name, book.finished.has(e.id), i === book.experiment]) : book.mode === "challenge" ? Object.entries(PROBLEMS).map(([id, [name]], i) => [id, String(i + 1), name, book.finished.has(id), id === book.problem]) : [];
      host.innerHTML = `<div class="lg-top"><span class="c2-seg" role="group" aria-label="Mode">${tabs.map(([id, name]) => `<button type="button" data-lg-mode="${id}" class="${book.mode === id ? "selected" : ""}" aria-pressed="${book.mode === id}">${name}</button>`).join("")}</span>
          <span class="lg-list">${list.map(([id, sign, name, done, on]) => `<button type="button" data-lg-open="${id}" class="${on ? "selected" : ""} ${done ? "done" : ""}" title="${name}"><b>${done ? "✓" : sign}</b>${on ? ` ${name}` : ""}</button>`).join("")}</span></div>
        ${book.mode === "guided" ? guided() : book.mode === "challenge" ? challenge() : ""}`;
      if (focus) U.q(host, `[data-lg-predict="${focus}"]`)?.focus();
    };
    const setMode = mode => {
      book.mode = mode;
      sim.show({world: mode === "free", edit: mode !== "guided", list: mode === "free"});
      if (mode === "guided") open(book.experiment);
      else if (mode === "challenge") problem(book.problem);
      else {
        sim.setup({preset: "trap", cost: 1, slip: 0, sensing: "full", select: "reflex"});
        render();
      }
    };
    host.addEventListener("click", e => {
      const mode = e.target.closest("[data-lg-mode]");
      const go = e.target.closest("[data-lg-open]");
      const guess = e.target.closest("[data-lg-predict]");
      if (mode) setMode(mode.dataset.lgMode);
      else if (go) (book.mode === "guided" ? open(Number(go.dataset.lgOpen)) : problem(go.dataset.lgOpen));
      else if (guess) {
        if (ended) return; // a prediction after the result is not a prediction
        book.predictions[experiment().id] = guess.dataset.lgPredict;
        message = "";
        render();
      } else if (e.target.closest("[data-lg-check]")) check();
    });
    host.addEventListener("input", e => {
      if (e.target.matches("[data-lg-note]")) book.notes[book.problem] = e.target.value;
    });
    results();
    setMode(sim.mode || book.mode);
    return {guard, finished, changed};
  };
})();
