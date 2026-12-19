/* The monsoon courtyard: a robot that may only step where it can prove that no drain is open.
   "k4-yard" opens the chapter with logic alone; "k4-yard-chance" returns to it with probabilities. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch4Logic;
  const N = L.YARD;
  const S = 100;
  const PAD = 34;
  const YARDS = [
    {name: "Courtyard 1", drains: [10, 11, 18, 23]},
    {name: "Courtyard 2", drains: [2, 12, 16]},
  ];
  const xy = k => [PAD + (k % N) * S, (N - 1 - Math.floor(k / N)) * S];
  const rain = Array.from({length: 26}, (_, i) => `<path d="M${(i * 197) % 560} ${(i * 83) % 500}l-7 26" style="animation-delay:${-((i * 37) % 90) / 100}s"/>`).join("");
  const wave = `<path d="M-15 0q5 -7 10 0t10 0t10 0M-11 9q4 -6 8 0t8 0t6 0"/>`;

  const make = chances => root => {
    let yard = chances ? 1 : 0;
    let visited;
    let at;
    let over;
    let view;
    let picked = null;
    let shown = true;
    let prior = 0.2;
    let log;
    let walking = [];
    const auto = U.ticker();

    root.innerHTML = `
      <div class="k4-takeaway" data-y="goal"></div>
      <div class="k4-yard-cols">
        <div class="k4-night">
          <svg viewBox="0 0 ${PAD + N * S + 6} ${N * S + 34}" role="group" aria-label="Courtyard with 25 squares" data-y="svg"></svg>
          <div class="k4-legend" aria-label="Map legend">
            <span><i class="k4-sw been"></i>Visited (quiet)</span>
            <span><i class="k4-sw loud">≈</i>Hears water nearby</span>
            <span><i class="k4-sw safe">✓</i>Proved safe</span>
            <span><i class="k4-sw drain">✕</i>Proved open drain</span>
            <span><i class="k4-sw unk">?</i>Unknown (no proof)</span>
          </div>
        </div>
        <div class="k4-side">
          <p class="k4-say" data-y="say" aria-live="polite"></p>
          <div class="c2-toolbar">
            <button type="button" class="button-primary" data-y="step">${chances ? "One step by the robot" : "One proved step"}</button>
            <button type="button" data-y="auto">▶ Robot goes alone</button>
            <button type="button" data-y="reset">Start again</button>
          </div>
          <div class="c2-toolbar">
            ${YARDS.map((y, i) => `<button type="button" data-yard="${i}">${y.name}</button>`).join("")}
            <label class="c2-check k4-big"><input type="checkbox" data-y="show" ${shown ? "checked" : ""}> ${chances ? "Show drain chances (%)" : "Show proved logic"}</label>
          </div>
          ${chances ? `<label class="c2-slider k4-big">Prior chance a drain is open<input type="range" min="5" max="50" step="5" value="20" data-y="prior"><output data-y="prior-out">20%</output></label>` : ""}
          <div class="k4-maps"><b data-y="maps"></b><span>possible maps still match every clue heard so far</span></div>
          <div class="k4-why" data-y="why"></div>
          <details class="c2-experiments" ${chances ? "" : "open"}><summary>The 3 rules (like Sherlock AI's case rules)</summary>
            <ol><li>If a square is <strong>next to an open drain</strong> (up, down, left, right), the robot <strong>hears water (≈)</strong>.</li><li>If it hears <strong>nothing</strong>, all squares next to it are <strong>proved safe (✓)</strong>.</li><li>The gate (<strong>A1</strong>) and the library (<strong>E5</strong>) never have an open drain.</li></ol></details>
        </div>
      </div>`;
    const $ = n => U.q(root, `[data-y="${n}"]`);
    const svg = $("svg");
    svg.innerHTML = `${Array.from({length: N * N}, (_, k) => {
      const [x, y] = xy(k);
      return `<g class="k4-sq" data-k="${k}" tabindex="0" role="button" transform="translate(${x} ${y})">
        <rect class="k4-tile" x="2" y="2" width="96" height="96" rx="9"/>
        <path class="k4-joint" d="M50 6V94M6 50H94"/>
        <g class="k4-drain"><circle cx="50" cy="50" r="33"/><path d="M28 42h44M24 52h52M30 62h40"/></g>
        <g class="k4-wave" transform="translate(74 22)">${wave}</g>
        ${k === L.GOAL ? `<g class="k4-library"><path d="M18 46L50 24L82 46ZM22 78h56M28 50v24M42 50v24M58 50v24M72 50v24"/></g>` : ""}
        <text class="k4-mark" x="50" y="${k === L.GOAL ? 94 : 63}"></text>
        <text class="k4-name" x="11" y="21">${L.name(k)}</text></g>`;
    }).join("")}
      <g class="k4-rain">${rain}</g><g class="k4-bot">${U.robotSprite(19, "#f4b740")}</g>
      ${[..."ABCDE"].map((c, i) => `<text class="k4-axis" x="${PAD + i * S + 50}" y="${N * S + 24}">${c}</text><text class="k4-axis" x="15" y="${(N - 1 - i) * S + 56}">${i + 1}</text>`).join("")}`;
    const bot = U.q(svg, ".k4-bot");
    const place = k => {
      const [x, y] = xy(k);
      bot.style.transform = `translate(${x + 50}px, ${y + 52}px)`;
    };
    const walk = to => {
      walking.forEach(clearTimeout);
      walking = [];
      const path = U.bfs({w: N, h: N, start: {x: at % N, y: Math.floor(at / N)}, isGoal: (x, y) => y * N + x === to, blocked: (x, y) => y * N + x !== to && !visited.has(y * N + x)});
      (path || []).slice(1).forEach((c, i) => walking.push(setTimeout(() => place(c.y * N + c.x), i * 130)));
      at = to;
    };
    const draw = () => {
      const drains = YARDS[yard].drains;
      view = L.yard(visited, prior);
      U.qa(svg, "[data-k]").forEach(node => {
        const k = Number(node.dataset.k);
        const cell = view.cells[k];
        const status = visited.has(k) ? "been" : shown ? cell.status : "unknown";
        const open = over && drains.includes(k);
        node.setAttribute("class", `k4-sq is-${status}${open ? " open" : ""}${visited.get(k) && !drains.includes(k) ? " loud" : ""}${cell && cell.frontier && !over ? " can" : ""}${picked === k ? " picked" : ""}`);
        const pct = cell ? Math.round(cell.chance * 100) : 0;
        const text = visited.has(k) || open ? "" : !shown ? (k === L.GOAL ? "" : "?") : cell.status === "safe" ? (k === L.GOAL ? "" : "✓") : cell.status === "drain" ? "✕" : chances ? `${pct}%` : "?";
        U.q(node, ".k4-mark").textContent = text;
        node.setAttribute("aria-label", `${L.name(k)}, ${visited.has(k) ? "visited" : shown ? (cell.status === "unknown" ? (chances ? `${pct} percent chance of an open drain` : "unknown") : cell.status === "safe" ? "proved safe" : "proved open drain") : "unknown"}`);
      });
      $("maps").textContent = view.maps.toLocaleString("en-US");
      $("say").innerHTML = log;
      const tell = picked === null ? "Point at a square to see what the robot knows about it." : shown || visited.has(picked) ? L.why(picked, visited, view) : "Decide for yourself first. Then switch on “Show what can be proved”.";
      $("why").textContent = tell + (chances && shown && picked !== null && view.cells[picked] && view.cells[picked].status === "unknown" ? ` Chance of an open drain: ${Math.round(view.cells[picked].chance * 100)}%.` : "");
      $("step").disabled = $("auto").disabled = !!over;
      $("auto").textContent = auto.running ? "❚❚ Pause" : "▶ Robot goes alone";
      U.qa(root, "[data-yard]").forEach(b => b.classList.toggle("selected", Number(b.dataset.yard) === yard));
      const goalEl = $("goal");
      const stuckLogic = !chances && !over && L.nextSafe(visited, at, view) === null;
      if (over === "home") {
        goalEl.className = "k4-takeaway solved";
        goalEl.innerHTML = chances
          ? "<strong>Conclusion (§4.2 Probability):</strong> Pure logic got stuck, so the robot scored every unknown square by counting matching maps — and chose the lowest risk to reach the library."
          : "<strong>Conclusion (§4.1 Logic succeeds):</strong> Without ever seeing a drain, combining <strong>clues + rules</strong> eliminated millions of impossible maps and <em>proved</em> a safe path to E5. Now click <strong>Courtyard 2</strong> to see where pure logic hits a wall!";
      } else if (stuckLogic) {
        goalEl.className = "k4-takeaway stuck";
        goalEl.innerHTML = `<strong>That's the key lesson — why Chapter 4 needs TWO tools!</strong> Logic refuses to guess: with <strong>${view.maps.toLocaleString("en-US")}</strong> possible maps still matching the clues, <em>no</em> reachable square is 100% proved safe. Logic honestly stops at <strong>Unknown (?)</strong>. In <strong>§4.2 (Probability)</strong> we return to this exact courtyard and score each <code>?</code> square with a percentage risk.`;
      } else if (chances) {
        goalEl.className = "k4-takeaway";
        goalEl.innerHTML = "<strong>Why we are back here (§4.2 Probability):</strong> Logic proved everything it could, then stopped at <strong>?</strong>. Now each unknown square shows its probability of being an open drain across the matching maps — so the robot picks the <strong>smallest risk</strong>.";
      } else {
        goalEl.className = "k4-takeaway";
        goalEl.innerHTML = "<strong>What this proves (like Sherlock AI at a crime scene):</strong> You don't need to <em>see</em> hidden facts to know them. Each clue eliminates impossible maps. <strong>Courtyard 1</strong> shows logic <em>proving</em> safe squares (<code>✓</code>) and drains (<code>✕</code>). <strong>Courtyard 2</strong> shows where logic gets <em>stuck at Unknown</em> (<code>?</code>) — motivating Probability in §4.2.";
      }
    };
    const enter = (k, how) => {
      if (over || visited.has(k) || !view.cells[k] || !view.cells[k].frontier) return;
      const before = view.cells[k];
      walk(k);
      if (YARDS[yard].drains.includes(k)) {
        over = "fell";
        auto.stop();
        log = `<b class="c2-bad">The robot fell into ${L.name(k)}.</b> ${before.status === "drain" ? "It was already proved that this drain is open." : `Nobody could prove that this square was safe. ${chances ? `The chance was ${Math.round(before.chance * 100)}%.` : "It was a guess."}`}`;
      } else {
        const loud = L.gurgles(YARDS[yard].drains, k);
        visited.set(k, loud);
        const ear = loud ? `${L.name(k)}: the robot <b>hears water</b>.` : `${L.name(k)}: the robot hears <b>nothing</b>.`;
        log = how + ear;
        if (!how && before.status === "unknown") log = `${ear} That step was luck, not knowledge: ${L.name(k)} was not proved safe.`;
        if (k === L.GOAL) {
          over = "home";
          auto.stop();
          log = "<b class=\"c2-good\">The parcel is in the library.</b> Now you see the real map. Compare it with what was proved.";
        }
      }
      draw();
    };
    const robot = () => {
      if (over) return;
      let k = L.nextSafe(visited, at, view);
      if (k !== null) return enter(k, "Proved safe, so it goes. ");
      if (!chances) {
        auto.stop();
        log = "<b>The robot stops.</b> No other square can be proved safe. Logic alone does not say which one is the better risk.";
        return draw();
      }
      k = view.frontier.filter(f => view.cells[f].status !== "drain").sort((a, b) => view.cells[a].chance - view.cells[b].chance)[0];
      if (k === undefined) {
        auto.stop();
        log = "<b>The robot stops.</b> Every square that it can reach is an open drain.";
        return draw();
      }
      enter(k, `Nothing is proved safe, so it takes the smallest risk, ${Math.round(view.cells[k].chance * 100)}%. `);
    };
    const reset = () => {
      auto.stop();
      walking.forEach(clearTimeout);
      visited = new Map([[L.START, L.gurgles(YARDS[yard].drains, L.START)]]);
      at = L.START;
      over = null;
      picked = null;
      log = `The robot stands at <strong>A1</strong> and hears ${visited.get(0) ? "<b>water (≈)</b>" : "<b>nothing</b>"}, proving <strong>A2 and B1 are safe (✓)</strong>. Press <strong>“One proved step”</strong> or click a square with an amber border.`;
      view = L.yard(visited, prior);
      if (chances && yard === 1) {
        for (let k = L.nextSafe(visited, at, view); k !== null && k !== L.GOAL; k = L.nextSafe(visited, at, view)) {
          visited.set(k, L.gurgles(YARDS[yard].drains, k));
          at = k;
          view = L.yard(visited, prior);
        }
        log = "The robot has visited every square that it could <b>prove</b> safe. Beside them are four squares that it can not decide. Which one would you take?";
      }
      place(at);
      draw();
    };
    const pick = e => {
      const node = e.target.closest("[data-k]");
      const k = node ? Number(node.dataset.k) : null;
      if (k === picked || (k === null && e.type !== "pointerleave")) return;
      picked = k;
      draw();
    };
    const clicked = e => {
      const node = e.target.closest("[data-k]");
      if (!node) return;
      auto.stop();
      picked = Number(node.dataset.k);
      const cell = view.cells[picked];
      if (!over && cell && !cell.frontier) log = `The robot can only go to a square next to one that it has visited.`;
      enter(picked, "");
      draw();
    };
    svg.addEventListener("pointerover", pick);
    svg.addEventListener("focusin", pick);
    svg.addEventListener("click", clicked);
    svg.addEventListener("keydown", e => {
      if (e.key !== "Enter" && e.key !== " ") return;
      e.preventDefault();
      clicked(e);
    });
    $("step").addEventListener("click", () => {
      auto.stop();
      robot();
    });
    $("auto").addEventListener("click", () => {
      if (auto.running) auto.stop();
      else {
        auto.start(robot, U.reducedMotion() ? 500 : 1300);
        robot();
      }
      draw();
    });
    $("reset").addEventListener("click", reset);
    $("show").addEventListener("change", e => {
      shown = e.target.checked;
      draw();
    });
    if (chances) $("prior").addEventListener("input", e => {
      prior = Number(e.target.value) / 100;
      $("prior-out").textContent = `${e.target.value}%`;
      draw();
    });
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-yard]");
      if (!b) return;
      yard = Number(b.dataset.yard);
      reset();
    });
    reset();
    return () => {
      auto.stop();
      walking.forEach(clearTimeout);
    };
  };
  Sims["k4-yard"] = make(false);
  Sims["k4-yard-chance"] = make(true);
})();
