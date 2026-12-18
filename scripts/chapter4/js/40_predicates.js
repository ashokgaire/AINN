/* §4.1 predicate logic: quantifiers over four people, and rules that fire with a substitution. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const PEOPLE = ["Asha", "Bibek", "Chandra", "Dipa"];
  const COLOR = ["#d9773b", "#3f74b5", "#7a58b0", "#2f8a6b"];
  const face = (i, size = 44) => `<svg class="k4-face" width="${size}" height="${size}" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="21" fill="${COLOR[i]}"/><circle cx="22" cy="17" r="8" fill="#fff"/><path d="M7 37C9 26 35 26 37 37" fill="#fff"/></svg>`;
  const mark = v => `<span class="k4-tf ${v ? "t" : "f"}">${v ? "T" : "F"}</span>`;

  /* ---------- Quantifiers ---------- */
  const ONE = [
    {f: "∀x Student(x) → Passed(x)", say: "Every student passed.", all: true, test: p => !p.s || p.p, parts: p => [p.s, "→", p.p]},
    {f: "∀x Student(x) ∧ Passed(x)", say: "Everybody is a student and passed.", all: true, test: p => p.s && p.p, parts: p => [p.s, "∧", p.p], trap: "This is the usual mistake for “every student passed”. It also claims that everybody here is a student. After ∀, use →."},
    {f: "∃x Student(x) ∧ Passed(x)", say: "Some student passed.", all: false, test: p => p.s && p.p, parts: p => [p.s, "∧", p.p]},
    {f: "∃x Student(x) → Passed(x)", say: "There is somebody who passed or is not a student.", all: false, test: p => !p.s || p.p, parts: p => [p.s, "→", p.p], trap: "This is the usual mistake for “some student passed”. One person who is not a student already makes it true. After ∃, use ∧."},
  ];
  const TWO = [
    {f: "∀x ∃y Helps(x, y)", say: "Everybody helps somebody, perhaps a different person each time.", rows: true},
    {f: "∃y ∀x Helps(x, y)", say: "There is one person whom everybody helps.", rows: false},
  ];
  Sims["k4-quantifiers"] = function (root) {
    const START = [{s: true, p: true}, {s: true, p: true}, {s: true, p: true}, {s: false, p: false}];
    let people = START.map(p => ({...p}));
    let helps = new Set(["0,1", "1,2", "2,3", "3,0"]);
    let pick = 0;
    root.innerHTML = `
      <div class="k4-sentences">${[...ONE, ...TWO].map((s, i) => `<button type="button" data-s="${i}"><b>${s.f}</b><span>${s.say}</span></button>`).join("")}</div>
      <div class="k4-verdict" data-u="verdict" aria-live="polite"></div>
      <div data-u="world"></div>`;
    const $ = n => U.q(root, `[data-u="${n}"]`);
    const draw = () => {
      U.qa(root, "[data-s]").forEach((b, i) => b.classList.toggle("selected", i === pick));
      if (pick < ONE.length) {
        const s = ONE[pick];
        const tests = people.map(s.test);
        const value = s.all ? tests.every(Boolean) : tests.some(Boolean);
        const key = tests.findIndex(t => t === !s.all);
        $("verdict").className = `k4-verdict ${value ? "valid" : "unsatisfiable"}`;
        $("verdict").innerHTML = `<b>${value ? "True" : "False"}</b> ${s.all
          ? value ? "The part after ∀x is true for every person." : `${PEOPLE[key]} is a counterexample. One is enough to make ∀ false.`
          : value ? `${PEOPLE[key]} is a witness. One is enough to make ∃ true.` : "The part after ∃x is false for every person, so there is no witness."}${s.trap ? ` <em>${s.trap}</em>` : ""}`;
        $("world").innerHTML = `<div class="k4-people">${people.map((p, i) => {
          const [a, op, b] = s.parts(p);
          return `<article class="${i === key ? "key" : ""}">${face(i, 52)}<h5>${PEOPLE[i]}</h5>
            <button type="button" data-flip="${i},s" aria-pressed="${p.s}" class="${p.s ? "yes" : ""}">${p.s ? "Student" : "not a student"}</button>
            <button type="button" data-flip="${i},p" aria-pressed="${p.p}" class="${p.p ? "yes" : ""}">${p.p ? "Passed" : "not passed"}</button>
            <p class="k4-eval">${mark(a)} ${op} ${mark(b)} = ${mark(tests[i])}</p></article>`;
        }).join(`<i class="k4-join">${s.all ? "∧" : "∨"}</i>`)}</div>
          <p class="c2-small">Click the labels to change the world. ${s.all ? "∀ works like a long “and” over all people." : "∃ works like a long “or” over all people."}</p>`;
        return;
      }
      const s = TWO[pick - ONE.length];
      const h = (x, y) => helps.has(`${x},${y}`);
      const ids = [0, 1, 2, 3];
      const rows = ids.map(x => ids.some(y => h(x, y)));
      const cols = ids.map(y => ids.every(x => h(x, y)));
      const value = s.rows ? rows.every(Boolean) : cols.some(Boolean);
      const bad = rows.indexOf(false);
      $("verdict").className = `k4-verdict ${value ? "valid" : "unsatisfiable"}`;
      $("verdict").innerHTML = `<b>${value ? "True" : "False"}</b> ${s.rows ? (value ? "Every row has at least one T." : `The row of ${PEOPLE[bad]} has no T.`) : value ? `The column of ${PEOPLE[cols.indexOf(true)]} is full.` : "No column is full."} <em>The order of ∀ and ∃ matters. If the second sentence is true, the first one is true too, but not the other way round.</em>`;
      $("world").innerHTML = `<div class="k4-matrix-wrap"><table class="k4-matrix"><thead><tr><th>x helps y</th>${ids.map(y => `<th class="${!s.rows && cols[y] ? "hit" : ""}">${face(y, 34)}<span>y = ${PEOPLE[y]}</span></th>`).join("")}<th>∃y</th></tr></thead><tbody>${ids.map(x => `<tr class="${s.rows ? (rows[x] ? "hit" : "miss") : ""}"><th>${face(x, 34)}<span>x = ${PEOPLE[x]}</span></th>${ids.map(y => `<td class="${!s.rows && cols[y] ? "hit" : ""}"><button type="button" data-help="${x},${y}" class="${h(x, y) ? "yes" : ""}" aria-label="${PEOPLE[x]} helps ${PEOPLE[y]}: ${h(x, y)}">${h(x, y) ? "T" : "F"}</button></td>`).join("")}<td>${mark(rows[x])}</td></tr>`).join("")}</tbody><tfoot><tr><th>∀x</th>${cols.map(c => `<td>${mark(c)}</td>`).join("")}<td></td></tr></tfoot></table>
        <div class="c2-toolbar"><button type="button" data-set="circle">Everybody helps the next person</button><button type="button" data-set="one">Everybody helps Dipa</button><button type="button" data-set="none">Nobody helps</button></div></div>`;
    };
    root.addEventListener("click", e => {
      const t = e.target.closest("button");
      if (!t) return;
      let back = null;
      if (t.dataset.s !== undefined) pick = Number(t.dataset.s);
      else if (t.dataset.flip) {
        const [i, k] = t.dataset.flip.split(",");
        people[i][k] = !people[i][k];
        back = `[data-flip="${t.dataset.flip}"]`;
      } else if (t.dataset.help) {
        const key = t.dataset.help;
        if (helps.has(key)) helps.delete(key);
        else helps.add(key);
        back = `[data-help="${key}"]`;
      } else if (t.dataset.set) helps = new Set({circle: ["0,1", "1,2", "2,3", "3,0"], one: ["0,3", "1,3", "2,3", "3,3"], none: []}[t.dataset.set]);
      draw();
      if (back) U.q(root, back).focus();
    });
    draw();
    return () => {};
  };

  /* ---------- Rules at the door of the lab ---------- */
  const FACTS = [["passed", "Passed(x, Programming)", "passed Programming"], ["enrolled", "Enrolled(x, AI)", "enrolled in AI"], ["form", "SafetyForm(x)", "safety form"], ["blocked", "Blocked(x)", "blocked by the office"]];
  const RULES = [
    {id: "R1", when: ["passed", "enrolled"], then: "eligible", text: "Passed(x, Programming) ∧ Enrolled(x, AI) → Eligible(x)"},
    {id: "R2", when: ["eligible", "form"], then: "start", text: "Eligible(x) ∧ SafetyForm(x) → MayStart(x)"},
    {id: "R3", when: ["blocked"], then: "notstart", text: "Blocked(x) → ¬MayStart(x)"},
  ];
  const NAME = {passed: "Passed", enrolled: "Enrolled", form: "SafetyForm", blocked: "Blocked", eligible: "Eligible", start: "MayStart", notstart: "¬MayStart"};
  Sims["k4-door"] = function (root) {
    const START = [["passed", "enrolled", "form"], ["passed", "enrolled"], ["enrolled", "form", "blocked"]];
    let told;
    let known;
    let trace;
    let closed = false;
    let last = null;
    const timer = U.ticker();
    root.innerHTML = `
      <div class="k4-door-cols">
        <section><h4>Working memory: the facts</h4><div class="c2-table-wrap" data-d="facts"></div>
          <div class="c2-toolbar"><button type="button" class="button-primary" data-d="step">Fire one rule</button><button type="button" data-d="all">▶ Fire until nothing is new</button><button type="button" data-d="reset">Start again</button></div></section>
        <section><h4>Rules: one rule for everybody</h4><div data-d="rules"></div><h4>Trace</h4><ol class="k4-trace" data-d="trace" aria-live="polite"></ol></section>
      </div>
      <div class="k4-doorbar"><h4>Ask: MayStart(x)?</h4><span class="c2-seg" role="group" aria-label="How to read a missing proof"><button type="button" data-world="open">Open world: not proved = unknown</button><button type="button" data-world="closed">Closed world: not proved = no</button></span></div>
      <div class="k4-doors" data-d="doors"></div>`;
    const $ = n => U.q(root, `[data-d="${n}"]`);
    const next = () => {
      for (const r of RULES) for (let i = 0; i < 3; i += 1) if (r.when.every(p => known[i].has(p)) && !known[i].has(r.then)) return {r, i};
      return null;
    };
    const restart = () => {
      timer.stop();
      known = told.map(f => new Set(f));
      trace = [];
      last = null;
    };
    const draw = () => {
      $("facts").innerHTML = `<table class="k4-facts"><thead><tr><th></th>${[0, 1, 2].map(i => `<th>${face(i, 34)}<span>${PEOPLE[i]}</span></th>`).join("")}</tr></thead><tbody>${FACTS.map(([key, , label]) => `<tr><th>${label}</th>${[0, 1, 2].map(i => `<td><button type="button" data-told="${i},${key}" aria-pressed="${told[i].has(key)}" aria-label="${PEOPLE[i]}: ${label}" class="${told[i].has(key) ? "yes" : ""}">${told[i].has(key) ? "✓" : ""}</button></td>`).join("")}</tr>`).join("")}${["eligible", "start", "notstart"].map(key => `<tr class="derived"><th>${NAME[key]}</th>${[0, 1, 2].map(i => `<td class="${last && last.i === i && last.r.then === key ? "fresh" : ""}">${known[i].has(key) ? "derived" : ""}</td>`).join("")}</tr>`).join("")}</tbody></table>`;
      $("rules").innerHTML = RULES.map(r => `<div class="k4-rule ${last && last.r === r ? "fired" : ""}"><b>${r.id}</b><code>${last && last.r === r ? r.text.replace(/x/g, `<mark>${PEOPLE[last.i]}</mark>`) : r.text}</code>${last && last.r === r ? `<small>{x / ${PEOPLE[last.i]}}</small>` : ""}</div>`).join("");
      $("trace").innerHTML = trace.length ? trace.map(t => `<li><b>${t.r.id}</b> with x = ${PEOPLE[t.i]}: ${t.r.when.map(p => NAME[p]).join(", ")} ⟹ <b>${NAME[t.r.then]}(${PEOPLE[t.i]})</b></li>`).join("") : `<li class="k4-none">No rule has fired yet.</li>`;
      const done = !next();
      $("step").disabled = $("all").disabled = done;
      U.qa(root, "[data-world]").forEach(b => b.classList.toggle("selected", (b.dataset.world === "closed") === closed));
      $("doors").innerHTML = [0, 1, 2].map(i => {
        const k = known[i];
        const yes = k.has("start");
        const no = k.has("notstart");
        const miss = RULES[1].when.filter(p => !k.has(p)).map(p => (p === "eligible" ? ["passed", "enrolled"].filter(q => !k.has(q)).map(q => NAME[q]) : [NAME[p]])).flat();
        const [cls, word, why] = !done ? ["wait", "…", "The rules are still working."]
          : yes && no ? ["warn", "Contradiction", "The knowledge base proves both. It needs a repair. More about this in Chapter 5."]
          : yes ? ["yes", "Yes, derived", "R1 and R2 prove it."]
          : no ? ["no", "No, it is false", "R3 proves the opposite."]
          : closed ? ["no", "No, by assumption", `Nobody proved it. Missing: ${miss.join(", ")}.`]
          : ["unk", "Unknown", `No proof for it and no proof against it. Missing: ${miss.join(", ")}.`];
        return `<article class="${cls}"><svg viewBox="0 0 70 84" aria-hidden="true"><rect x="6" y="4" width="58" height="78" rx="3" class="frame"/><rect x="12" y="10" width="46" height="72" class="room"/><path class="leaf" d="${cls === "yes" ? "M12 10L30 18V82L12 82Z" : "M12 10H58V82H12Z"}"/>${cls === "yes" ? "" : `<circle cx="51" cy="47" r="3" class="knob"/>`}</svg><div><h5>${face(i, 26)} ${PEOPLE[i]}</h5><b>${word}</b><p>${why}</p></div></article>`;
      }).join("");
    };
    const step = () => {
      const n = next();
      if (!n) {
        timer.stop();
        last = null;
        return draw();
      }
      known[n.i].add(n.r.then);
      trace.push(n);
      last = n;
      draw();
    };
    const reset = () => {
      told = START.map(f => new Set(f));
      restart();
      draw();
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.told) {
        const [i, key] = b.dataset.told.split(",");
        if (told[i].has(key)) told[i].delete(key);
        else told[i].add(key);
        restart();
        draw();
        U.q(root, `[data-told="${b.dataset.told}"]`).focus();
      } else if (b.dataset.world) {
        closed = b.dataset.world === "closed";
        draw();
      } else if (b.dataset.d === "step") {
        timer.stop();
        step();
      } else if (b.dataset.d === "all") {
        step();
        timer.start(step, U.reducedMotion() ? 300 : 1100);
      } else if (b.dataset.d === "reset") reset();
    });
    reset();
    return () => timer.stop();
  };
})();
