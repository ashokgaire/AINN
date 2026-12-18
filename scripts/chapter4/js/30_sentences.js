/* §4.1: write a sentence (syntax), give it a meaning (semantics), and see what follows (entailment). */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch4Logic;
  const tf = v => `<span class="k4-tf ${v ? "t" : "f"}">${v ? "T" : "F"}</span>`;

  /* ---------- Parse tree and truth table ---------- */
  const SAMPLES = ["P → Q", "¬(P ∧ Q) ↔ ¬P ∨ ¬Q", "(P → Q) ∧ P ∧ ¬Q", "Passed ∧ Enrolled → Eligible", "P ∧ → Q"];
  Sims["k4-parser"] = function (root) {
    root.innerHTML = `
      <div class="k4-entry"><label class="k4-label" for="k4-text">Write a sentence</label>
        <input id="k4-text" type="text" autocomplete="off" spellcheck="false" maxlength="60" data-p="text" value="${SAMPLES[0]}">
        <span class="c2-seg">${["¬", "∧", "∨", "→", "↔", "(", ")"].map(s => `<button type="button" class="k4-key" data-key="${s}" aria-label="insert ${s}">${s}</button>`).join("")}</span></div>
      <div class="c2-toolbar"><span class="c2-seg-label">Try</span>${SAMPLES.map((s, i) => `<button type="button" data-sample="${i}" class="k4-formula">${U.esc(s)}</button>`).join("")}</div>
      <div class="k4-verdict" data-p="verdict" aria-live="polite"></div>
      <div class="c2-cols c2-cols-even" data-p="parts">
        <section class="c2-panel"><h4>Syntax: how the sentence is built</h4><svg class="k4-tree" data-p="tree" role="img" aria-label="Parse tree"></svg><p class="c2-small">Letters at the bottom, one connective above each part. The connective at the top is applied last.</p></section>
        <section class="c2-panel"><h4>Semantics: one row for each possible world</h4><div class="c2-table-wrap k4-table-host" data-p="table"></div><p class="c2-small">Click a row. The tree shows the value of every part in that world.</p></section>
      </div>`;
    const $ = n => U.q(root, `[data-p="${n}"]`);
    const input = $("text");
    let tree;
    let world;
    const drawTree = () => {
      const svg = $("tree");
      U.clear(svg);
      let leaf = 0;
      let depth = 0;
      const lay = (t, d) => {
        depth = Math.max(depth, d);
        const kids = [t.a, t.b].filter(Boolean).map(k => lay(k, d + 1));
        const x = kids.length ? kids.reduce((s, k) => s + k.x, 0) / kids.length : leaf++;
        return {t, d, x, kids};
      };
      const top = lay(tree, 0);
      const gap = Math.max(96, 12 + Math.max(...L.vars(tree).map(v => v.length)) * 12);
      const W = Math.max(340, leaf * gap + 10);
      const left = (W - (leaf - 1) * gap) / 2;
      svg.setAttribute("viewBox", `0 0 ${W} ${depth * 62 + 56}`);
      const pos = n => [left + n.x * gap, n.d * 62 + 28];
      const links = U.svg("g", {}, svg);
      const put = n => {
        const [x, y] = pos(n);
        n.kids.forEach(k => {
          const [a, b] = pos(k);
          U.svg("path", {d: `M${x} ${y}L${a} ${b}`, class: "k4-branch"}, links);
          put(k);
        });
        const v = L.value(n.t, world);
        const label = n.t.op === "var" ? n.t.name : L.SYMBOL[n.t.op];
        const w = Math.max(40, label.length * 11 + 18);
        const g = U.svg("g", {class: `k4-node ${v ? "t" : "f"}`, transform: `translate(${x} ${y})`}, svg);
        U.svg("rect", {x: -w / 2, y: -18, width: w, height: 36, rx: n.t.op === "var" ? 8 : 18}, g);
        U.svg("text", {y: 6}, g).textContent = label;
        const flag = U.svg("text", {x: w / 2 + 4, y: -8, class: "k4-flag"}, g);
        flag.textContent = v ? "T" : "F";
      };
      put(top);
    };
    const drawTable = () => {
      const names = L.vars(tree);
      const rows = L.worlds(names);
      $("table").innerHTML = `<table class="c2-table k4-truth"><thead><tr>${names.map(n => `<th>${U.esc(n)}</th>`).join("")}<th>${U.esc(L.show(tree))}</th></tr></thead><tbody>${rows.map((w, i) => `<tr data-world="${i}" tabindex="0" class="${names.every(n => w[n] === world[n]) ? "on" : ""}">${names.map(n => `<td>${tf(w[n])}</td>`).join("")}<td>${tf(L.value(tree, w))}</td></tr>`).join("")}</tbody></table>`;
    };
    const read = keep => {
      try {
        tree = L.parse(input.value);
        const names = L.vars(tree);
        if (names.length > 4) throw {many: true, at: 0, message: "Please use at most four different letters. The table doubles with each one."};
        const rows = L.worlds(names);
        if (!keep) world = rows[0];
        const good = rows.filter(w => L.value(tree, w)).length;
        const kind = good === rows.length ? ["valid", "True in every world. Such a sentence is also called a tautology."] : good === 0 ? ["unsatisfiable", "False in every world. It contradicts itself."] : ["satisfiable", `True in ${good} of ${rows.length} worlds, so its truth depends on the world.`];
        $("verdict").className = `k4-verdict ${kind[0]}`;
        $("verdict").innerHTML = `<b>${kind[0][0].toUpperCase() + kind[0].slice(1)}</b> ${kind[1]}`;
        $("parts").hidden = false;
        drawTree();
        drawTable();
      } catch (e) {
        if (e.message === undefined || e instanceof Error) throw e;
        const text = input.value;
        $("verdict").className = "k4-verdict error";
        $("verdict").innerHTML = e.many ? `<b>Too large for this table</b> ${e.message}` : `<b>Not a sentence</b> <code>${U.esc(text.slice(0, e.at))}<mark>${U.esc(text[e.at] || " ")}</mark>${U.esc(text.slice(e.at + 1))}</code> ${U.esc(e.message)} It has no truth value, not even “false”.`;
        $("parts").hidden = true;
      }
    };
    const choose = e => {
      const row = e.target.closest("[data-world]");
      if (!row) return;
      const i = Number(row.dataset.world);
      world = L.worlds(L.vars(tree))[i];
      drawTree();
      drawTable();
      if (e.type === "keydown") U.q(root, `[data-world="${i}"]`).focus();
    };
    input.addEventListener("input", () => read());
    root.addEventListener("keydown", e => {
      if (e.key === "Enter" || e.key === " ") {
        if (e.target.closest("[data-world]")) e.preventDefault();
        choose(e);
      }
    });
    root.addEventListener("click", e => {
      const key = e.target.closest("[data-key]");
      const sample = e.target.closest("[data-sample]");
      if (key) {
        const [a, b] = [input.selectionStart, input.selectionEnd];
        input.setRangeText(key.dataset.key, a, b, "end");
        input.focus();
        read();
      } else if (sample) {
        input.value = SAMPLES[Number(sample.dataset.sample)];
        read();
      } else choose(e);
    });
    read();
    return () => {};
  };

  /* ---------- Entailment: each sentence removes worlds ---------- */
  const FACTS = {R: "it rains", W: "the ground is wet", C: "the match is cancelled"};
  const KB = [["R → W", "If it rains, the ground is wet."], ["W → C", "If the ground is wet, the match is cancelled."], ["R", "It rains."], ["W", "The ground is wet."], ["¬C", "The match is not cancelled."]];
  const ASK = ["C", "R", "¬R", "R ∧ W"];
  const scene = w => `<svg viewBox="0 0 150 96" aria-hidden="true"><rect width="150" height="66" fill="${w.R ? "#93a7bb" : "#bfe3f5"}"/><rect y="62" width="150" height="34" fill="${w.W ? "#6f9d6c" : "#93c47d"}"/>
    ${w.R ? `<path d="M22 28a11 11 0 0 1 14-14a14 14 0 0 1 26 2a10 10 0 0 1 0 20H30a8 8 0 0 1-8-8Z" fill="#5a6d82"/><path d="M30 42l-4 12M42 42l-4 12M54 42l-4 12M66 42l-4 12" stroke="#2f6fab" stroke-width="3" stroke-linecap="round"/>` : `<circle cx="38" cy="26" r="12" fill="#f4b740"/><path d="M38 6v5M38 41v5M18 26h5M53 26h5M24 12l4 4M48 36l4 4M52 12l-4 4M28 36l-4 4" stroke="#f4b740" stroke-width="3" stroke-linecap="round"/>`}
    ${w.W ? `<ellipse cx="38" cy="82" rx="24" ry="6" fill="#4f9bd0"/><ellipse cx="32" cy="80" rx="8" ry="1.8" fill="#cfe9f7"/>` : ""}
    <path d="M88 70V38h44v32" fill="none" stroke="#fff" stroke-width="4"/><path d="M92 46h36M92 56h36M100 40v28M110 40v28M120 40v28" stroke="#ffffffa0" stroke-width="1"/>
    ${w.C ? `<path d="M96 40l28 30M124 40l-28 30" stroke="#c0412b" stroke-width="6" stroke-linecap="round"/>` : `<circle cx="104" cy="80" r="7" fill="#fff" stroke="#21374e" stroke-width="2"/><path d="M104 76l4 3-1.5 4.500h-5L100 79Z" fill="#21374e"/>`}</svg>`;
  Sims["k4-worlds"] = function (root) {
    const names = ["R", "W", "C"];
    const worlds = L.worlds(names);
    const on = new Set([0, 1, 2]);
    let ask = 0;
    root.innerHTML = `
      <div class="k4-worlds-cols">
        <section><h4>Tell: what the knowledge base says</h4><div class="k4-kb">${KB.map(([s, text], i) => `<button type="button" data-kb="${i}" aria-pressed="false"><b>${s}</b><span>${text}</span></button>`).join("")}</div>
          <h4>Ask: does this follow?</h4><div class="c2-seg">${ASK.map((s, i) => `<button type="button" class="k4-formula" data-ask="${i}">${s}</button>`).join("")}</div>
          <div class="k4-answer" data-w="answer" aria-live="polite"></div></section>
        <section><h4>The eight possible worlds</h4><div class="k4-worlds">${worlds.map((w, i) => `<figure data-world="${i}">${scene(w)}<figcaption>${names.map(n => `<span class="${w[n] ? "t" : "f"}">${w[n] ? n : "¬" + n}</span>`).join("")}</figcaption><em></em></figure>`).join("")}</div>
          <p class="c2-small">R: ${FACTS.R}. W: ${FACTS.W}. C: ${FACTS.C}. A pale world is impossible, because it breaks at least one sentence of the knowledge base.</p></section>
      </div>`;
    const draw = () => {
      const kb = [...on].map(i => L.parse(KB[i][0]));
      const query = L.parse(ASK[ask]);
      const r = L.entails(kb, query, names);
      const opposite = r.models.length && r.models.every(w => !L.value(query, w));
      U.qa(root, "[data-kb]").forEach((b, i) => {
        b.classList.toggle("selected", on.has(i));
        b.setAttribute("aria-pressed", on.has(i));
      });
      U.qa(root, "[data-ask]").forEach((b, i) => b.classList.toggle("selected", i === ask));
      U.qa(root, "[data-world]").forEach((f, i) => {
        const alive = kb.every(s => L.value(s, worlds[i]));
        const yes = L.value(query, worlds[i]);
        f.className = alive ? (yes ? "alive yes" : "alive no") : "gone";
        U.q(f, "em").textContent = alive ? `${ASK[ask]} is ${yes ? "true" : "false"}` : "impossible";
      });
      const q = ASK[ask];
      const n = r.models.length;
      const count = n === 1 ? "the only possible world" : `all ${n} possible worlds`;
      $("answer").className = `k4-answer ${!n ? "warn" : r.follows ? "yes" : opposite ? "no" : "unk"}`;
      $("answer").innerHTML = !n
        ? `<b>Contradiction</b>No world is left, so every query “follows”, also the opposite. Such a knowledge base is useless. Remove a sentence.`
        : r.follows ? `<b>KB ⊨ ${q}</b>It follows: ${q} is true in ${count}.`
        : opposite ? `<b>KB ⊨ ${L.show(L.parse(`¬(${q})`))}</b>The opposite follows: ${q} is false in ${count}.`
        : `<b>KB ⊭ ${q}</b>It does not follow. ${q} is true in ${n - r.against.length} and false in ${r.against.length} of the ${n} possible worlds. One counterexample is enough.`;
    };
    const $ = n => U.q(root, `[data-w="${n}"]`);
    root.addEventListener("click", e => {
      const kb = e.target.closest("[data-kb]");
      const q = e.target.closest("[data-ask]");
      if (kb) {
        const i = Number(kb.dataset.kb);
        if (on.has(i)) on.delete(i);
        else on.add(i);
      } else if (q) ask = Number(q.dataset.ask);
      else return;
      draw();
    });
    draw();
    return () => {};
  };
})();
