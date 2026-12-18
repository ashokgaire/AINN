/* §4.1.3: from a sentence to clauses, and a proof by contradiction that students click together. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch4Logic;
  const clauseText = c => (c.length ? c.join(" ∨ ") : "□");

  /* ---------- Clause form ---------- */
  const SAMPLES = [["Passed ∧ Enrolled → Eligible", "Rule R1 of the lab"], ["Gurgle ↔ Left ∨ Right", "What the robot hears"], ["¬(P → Q)", "A denied promise"], ["P ∨ (Q ∧ R)", "Distribution"]];
  Sims["k4-clauses"] = function (root) {
    let shown = 0;
    let result;
    root.innerHTML = `
      <div class="k4-entry"><label class="k4-label" for="k4-clause-text">Sentence</label><input id="k4-clause-text" type="text" autocomplete="off" spellcheck="false" maxlength="60" value="${SAMPLES[0][0]}" data-c="text">
        <button type="button" class="button-primary" data-c="next">Next step</button><button type="button" data-c="again">Back to the start</button></div>
      <div class="c2-toolbar"><span class="c2-seg-label">Try</span>${SAMPLES.map(([s, n], i) => `<button type="button" data-sample="${i}" title="${n}" class="k4-formula">${s}</button>`).join("")}</div>
      <ol class="k4-steps" data-c="steps" aria-live="polite"></ol>`;
    const $ = n => U.q(root, `[data-c="${n}"]`);
    const draw = () => {
      if (!result) return;
      const items = result.steps.slice(0, shown + 1).map((s, i) => `<li class="${i === shown ? "new" : ""}"><div><b>${s.name}</b><span>${s.rule}</span></div><code>${U.esc(L.show(s.tree))}</code>${i && !s.changed ? "<small>nothing to do</small>" : ""}</li>`);
      if (shown >= result.steps.length) items.push(`<li class="new done"><div><b>Read off the clauses</b><span>Every ∧ separates two clauses. Inside a clause there are only ∨ and letters with or without ¬.</span></div><div class="k4-cards">${result.clauses.length ? result.clauses.map(c => `<span class="k4-clause">${U.esc(clauseText(c))}</span>`).join("") : "No clause is left, because the sentence is always true."}</div></li>`);
      $("steps").innerHTML = items.join("");
      $("next").disabled = shown >= result.steps.length;
    };
    const read = () => {
      shown = 0;
      try {
        const tree = L.parse($("text").value);
        if (L.vars(tree).length > 5) throw {message: "Please use at most five different letters."};
        result = L.clauseSteps(tree);
        draw();
      } catch (e) {
        if (e instanceof Error) throw e;
        result = null;
        $("next").disabled = true;
        $("steps").innerHTML = `<li class="bad"><b>Not a sentence</b> ${U.esc(e.message)}</li>`;
      }
    };
    $("text").addEventListener("input", read);
    $("next").addEventListener("click", () => {
      shown += 1;
      draw();
    });
    $("again").addEventListener("click", read);
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-sample]");
      if (!b) return;
      $("text").value = SAMPLES[Number(b.dataset.sample)][0];
      read();
    });
    read();
    return () => {};
  };

  /* ---------- Resolution refutation ---------- */
  const PUZZLES = [
    {name: "Is Asha eligible?", goal: "Eligible", given: [[["¬Passed", "¬Enrolled", "Eligible"], "rule R1"], [["Passed"], "fact"], [["Enrolled"], "fact"]], deny: ["¬Eligible"]},
    {name: "May Asha start?", goal: "Start", given: [[["¬Passed", "¬Enrolled", "Eligible"], "rule R1"], [["¬Eligible", "¬Form", "Start"], "rule R2"], [["Passed"], "fact"], [["Enrolled"], "fact"], [["Form"], "fact"]], deny: ["¬Start"]},
    {name: "Without the form?", goal: "Start", given: [[["¬Passed", "¬Enrolled", "Eligible"], "rule R1"], [["¬Eligible", "¬Form", "Start"], "rule R2"], [["Passed"], "fact"], [["Enrolled"], "fact"]], deny: ["¬Start"]},
    {name: "Bus or bicycle?", goal: "OnTime", given: [[["Bus", "Bicycle"], "fact: one of the two"], [["¬Bus", "OnTime"], "rule"], [["¬Bicycle", "OnTime"], "rule"]], deny: ["¬OnTime"]},
  ];
  Sims["k4-resolution"] = function (root) {
    let puzzle = 0;
    let cards;
    let picked;
    let message;
    let won;
    let timer = null;
    root.innerHTML = `
      <div class="c2-toolbar"><span class="c2-seg-label">Question</span>${PUZZLES.map((p, i) => `<button type="button" data-puzzle="${i}">${p.name}</button>`).join("")}</div>
      <div class="k4-verdict" data-r="say" aria-live="polite"></div>
      <div class="k4-table"><div><h4>Knowledge base + the denied goal</h4><div class="k4-cards" data-r="given"></div></div><div><h4>New clauses</h4><div class="k4-cards" data-r="made"></div></div></div>
      <div class="c2-toolbar"><button type="button" class="button-primary" data-r="show">▶ Show a proof</button><button type="button" data-r="reset">Start again</button><span class="c2-status" data-r="count"></span></div>`;
    const $ = n => U.q(root, `[data-r="${n}"]`);
    const lit = l => `<span class="${l[0] === "¬" ? "neg" : "pos"}">${l}</span>`;
    const used = () => {
      const set = new Set();
      const visit = i => {
        if (set.has(i)) return;
        set.add(i);
        (cards[i].from || []).forEach(visit);
      };
      if (won) visit(cards.length - 1);
      return set;
    };
    const draw = () => {
      const keep = used();
      const card = (c, i) => `<button type="button" data-card="${i}" aria-pressed="${picked.includes(i)}" class="k4-clause ${picked.includes(i) ? "picked" : ""} ${c.deny ? "deny" : ""} ${c.clause.length ? "" : "empty"} ${c.from ? "made" : ""} ${won ? (keep.has(i) ? "used" : "spare") : ""}" ${won ? "disabled" : ""}><i>${i + 1}</i><b>${c.clause.length ? c.clause.map(lit).join(" ∨ ") : "□ contradiction"}</b><small>${c.from ? `from ${c.from[0] + 1} and ${c.from[1] + 1}, without ${c.pivot.replace("¬", "")}` : c.note}</small></button>`;
      $("given").innerHTML = cards.map((c, i) => (c.from ? "" : card(c, i))).join("");
      const made = cards.map((c, i) => (c.from ? card(c, i) : "")).join("");
      $("made").innerHTML = made || `<p class="k4-none">Click two clauses that contain an opposite pair, for example Passed and ¬Passed.</p>`;
      $("say").className = `k4-verdict ${won ? "valid" : message.kind || ""}`;
      $("say").innerHTML = message.html;
      $("count").textContent = `${cards.filter(c => c.from).length} steps`;
      $("show").disabled = won || !!timer;
      U.qa(root, "[data-puzzle]").forEach((b, i) => b.classList.toggle("selected", i === puzzle));
    };
    const stop = () => {
      clearTimeout(timer);
      timer = null;
    };
    const reset = () => {
      stop();
      const p = PUZZLES[puzzle];
      cards = [...p.given.map(([c, note]) => ({clause: L.tidy(c), note})), {clause: p.deny, note: "the denied goal", deny: true}];
      picked = [];
      won = false;
      message = {html: `<b>Goal: ${p.goal}</b> We assume the opposite, ${p.deny[0]}, and look for a contradiction.`};
      draw();
    };
    const join = (i, j) => {
      const r = L.resolve(cards[i].clause, cards[j].clause);
      const names = `${i + 1} and ${j + 1}`;
      if (!r.pivot) return (message = {kind: "error", html: `<b>No step</b> Clauses ${names} have no opposite pair.`});
      if (r.tautology) return (message = {kind: "error", html: `<b>Useless step</b> Clauses ${names} have two opposite pairs. You may remove only one pair, and the result is then always true.`});
      const same = cards.findIndex(c => c.clause.join() === r.clause.join());
      if (same >= 0) return (message = {kind: "error", html: `<b>Nothing new</b> This gives clause ${same + 1} again.`});
      cards.push({clause: r.clause, from: [i, j], pivot: r.pivot});
      if (!r.clause.length) {
        won = true;
        const p = PUZZLES[puzzle];
        message = {html: `<b>Contradiction found</b> ${p.deny[0]} can not be true together with the knowledge base. So ${p.goal} follows: KB ⊨ ${p.goal}.`};
      } else message = {html: `<b>${clauseText(r.clause)}</b> ${r.pivot.replace("¬", "")} and ¬${r.pivot.replace("¬", "")} cancel. Everything else stays.`};
      return message;
    };
    const proof = () => {
      const steps = L.refute(cards.map(c => c.clause));
      picked = [];
      if (!steps) {
        message = {kind: "satisfiable", html: `<b>No contradiction exists</b> The computer tried every pair until nothing new appeared. So ${PUZZLES[puzzle].goal} does not follow. That does not prove that it is false.`};
        return draw();
      }
      const id = new Map(cards.map((_, i) => [i, i]));
      const go = n => {
        if (n >= steps.length) {
          timer = null;
          return draw();
        }
        const s = steps[n];
        const [i, j] = s.from.map(k => id.get(k));
        picked = [i, j];
        message = {html: `<b>Step ${n + 1}</b> Take clauses ${i + 1} and ${j + 1}.`};
        draw();
        timer = setTimeout(() => {
          join(i, j);
          id.set(s.id, cards.length - 1);
          picked = [];
          draw();
          timer = setTimeout(() => go(n + 1), U.reducedMotion() ? 200 : 1300);
        }, U.reducedMotion() ? 200 : 900);
      };
      go(0);
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.puzzle) {
        puzzle = Number(b.dataset.puzzle);
        reset();
      } else if (b.dataset.r === "reset") reset();
      else if (b.dataset.r === "show") proof();
      else if (b.dataset.card && !timer) {
        const i = Number(b.dataset.card);
        if (picked.includes(i)) picked = picked.filter(k => k !== i);
        else picked.push(i);
        if (picked.length === 2) {
          join(...picked);
          picked = [];
        }
        draw();
        const again = U.q(root, `[data-card="${i}"]`);
        if (again && !again.disabled) again.focus();
      }
    });
    reset();
    return stop;
  };
})();
