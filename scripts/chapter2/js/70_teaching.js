/* Smaller Chapter 2 teaching visuals: a live execution trace of an agent program and the checkpoint
   quiz engine. The loop, the architectures and the lander live in 90_agent_loop, 91_exploded_mind and 92_descent. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;

  /* ---------- Live execution trace of a small agent program ---------- */
  const CODE = [
    "def reflex_vacuum_agent(percept):",
    "    location, status = percept",
    '    if status == "Dirty":',
    '        return "Suck"',
    '    elif location == "A":',
    '        return "Right"',
    '    elif location == "B":',
    '        return "Left"',
  ];
  Ch2["program-trace"] = function (root) {
    root.innerHTML = `
      <div class="c2-cols">
        <div>
          <div class="c2-toolbar"><span class="c2-seg-label">Percept:</span>${["A,Clean", "A,Dirty", "B,Clean", "B,Dirty"].map((p, i) => `<button type="button" data-percept="${p}" class="${i === 1 ? "selected" : ""}">[${p.replace(",", ", ")}]</button>`).join("")}</div>
          <pre class="c2-code" data-pt="code">${CODE.map((l, i) => `<span data-line="${i + 1}"><i>${i + 1}</i>${U.esc(l)}</span>`).join("")}</pre>
          <div class="c2-toolbar"><button type="button" class="button-primary" data-pt="run">▶ Execute</button><span class="c2-status" data-pt="out"></span></div>
          <div class="c2-panel"><h4>Variables</h4><div class="c2-mono" data-pt="vars">—</div></div>
        </div>
        <div class="c2-stack">
          <section class="c2-panel"><h4>Agent function as a table (the abstract mapping)</h4>
            <div class="c2-table-wrap"><table class="c2-table"><thead><tr><th>Percept sequence</th><th>Action</th></tr></thead><tbody>
              <tr><td>[A, Clean]</td><td>Right</td></tr><tr><td>[A, Dirty]</td><td>Suck</td></tr><tr><td>[B, Clean]</td><td>Left</td></tr><tr><td>[B, Dirty]</td><td>Suck</td></tr>
              <tr><td>[A, Clean], [A, Clean]</td><td>Right</td></tr><tr><td>[A, Clean], [A, Dirty]</td><td>Suck</td></tr><tr><td>…</td><td>…</td></tr></tbody></table></div></section>
          <section class="c2-panel"><h4>Why programs, not tables?</h4>
            <label class="c2-slider">Possible percepts |P|<select data-pt="p"><option value="4" selected>4 (vacuum)</option><option value="100">100</option><option value="1000">1 000</option></select></label>
            <label class="c2-slider">Lifetime T (steps)<input type="range" min="1" max="40" value="10" data-pt="t"><output data-pt="t-out">10</output></label>
            <div class="c2-formula" data-pt="table"></div>
            <p class="c2-small">A table-driven agent needs one entry per possible percept <em>sequence</em>: Σ<sub>t=1..T</sub> |P|<sup>t</sup>. The 8-line program above implements the same reflex behaviour for any lifetime.</p></section>
        </div>
      </div>`;
    const $ = n => U.q(root, `[data-pt="${n}"]`);
    let percept = "A,Dirty";
    const timers = [];
    const highlight = line => U.qa(root, "[data-line]").forEach(l => l.classList.toggle("active", Number(l.dataset.line) === line));
    const execute = () => {
      timers.forEach(clearTimeout);
      timers.length = 0;
      const [location, status] = percept.split(",");
      const lines = [1, 2, 3];
      let result;
      if (status === "Dirty") {
        lines.push(4);
        result = "Suck";
      } else {
        lines.push(5);
        if (location === "A") {
          lines.push(6);
          result = "Right";
        } else {
          lines.push(7, 8);
          result = "Left";
        }
      }
      $("out").textContent = "running…";
      $("vars").textContent = `percept = ("${location}", "${status}")`;
      const delay = U.reducedMotion() ? 0 : 520;
      lines.forEach((line, i) =>
        timers.push(
          setTimeout(() => {
            highlight(line);
            if (line >= 2) $("vars").innerHTML = `percept = ("${location}", "${status}")<br>location = "${location}"<br>status = "${status}"`;
            if (line === 3) $("vars").innerHTML += `<br>status == "Dirty" → <b>${status === "Dirty"}</b>`;
            if (line === 5) $("vars").innerHTML += `<br>location == "A" → <b>${location === "A"}</b>`;
            if (line === 7) $("vars").innerHTML += `<br>location == "B" → <b>${location === "B"}</b>`;
            if (i === lines.length - 1) $("out").innerHTML = `returned <b>"${result}"</b> after executing ${lines.length} lines`;
          }, i * delay),
        ),
      );
    };
    const tableSize = () => {
      const p = BigInt($("p").value);
      const T = Number($("t").value);
      let sum = 0n;
      let power = 1n;
      for (let t = 1; t <= T; t += 1) {
        power *= p;
        sum += power;
      }
      const digits = sum.toString();
      const pretty = digits.length > 7 ? `${digits[0]}.${digits.slice(1, 3)} × 10<sup>${digits.length - 1}</sup>` : Number(digits).toLocaleString("en-US");
      $("t-out").textContent = T;
      $("table").innerHTML = `Table entries = <b>${pretty}</b> &nbsp;vs&nbsp; program: <b>8 lines</b>${digits.length > 80 ? " <span class='c2-small'>(more than the atoms in the observable universe)</span>" : ""}`;
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-percept]");
      if (b) {
        percept = b.dataset.percept;
        U.qa(root, "[data-percept]").forEach(x => x.classList.toggle("selected", x === b));
        execute();
      }
    });
    $("run").addEventListener("click", execute);
    $("p").addEventListener("change", tableSize);
    $("t").addEventListener("input", tableSize);
    tableSize();
    return () => timers.forEach(clearTimeout);
  };

  /* ---------- Checkpoint quiz engine ---------- */
  Ch2.quiz = function (root) {
    const data = JSON.parse(U.q(root, "script[data-quiz]").textContent);
    const answered = new Map();
    const host = document.createElement("div");
    host.className = "c2-quiz";
    root.appendChild(host);
    const render = () => {
      const correct = [...answered.values()].filter(Boolean).length;
      host.innerHTML = `<div class="c2-quiz-score"><b>${correct}</b> / ${data.items.length} correct · ${answered.size} answered <button type="button" data-q-reset>Reset</button></div>` + data.items
        .map((item, qi) => {
          const done = answered.has(qi);
          const choice = done ? item._choice : null;
          const typeLabel = {mcq: "Concept", predict: "Predict the behaviour", debug: "Debug the agent", classify: "Classify"}[item.type] || "Question";
          const body =
            item.type === "debug"
              ? `<pre class="c2-code c2-debug">${item.code.map((l, li) => `<button type="button" data-q="${qi}" data-opt="${li}" class="${done && li === item.answer ? "right" : done && li === choice ? "wrong" : ""}"><i>${li + 1}</i>${U.esc(l)}</button>`).join("")}</pre><p class="c2-small">Click the line that contains the bug.</p>`
              : `${item.code ? `<pre class="c2-code">${U.esc(item.code.join("\n"))}</pre>` : ""}<div class="c2-options">${item.options.map((o, oi) => `<button type="button" data-q="${qi}" data-opt="${oi}" class="${done && oi === item.answer ? "right" : done && oi === choice ? "wrong" : ""}">${U.esc(o)}</button>`).join("")}</div>`;
          return `<article class="c2-q ${done ? (answered.get(qi) ? "ok" : "no") : ""}"><small>${typeLabel} · Q${qi + 1}</small><p class="c2-q-text">${U.esc(item.q)}</p>${body}${done ? `<p class="c2-q-explain"><b>${answered.get(qi) ? "Correct." : "Not quite."}</b> ${U.esc(item.explain)}</p>` : ""}</article>`;
        })
        .join("");
    };
    host.addEventListener("click", e => {
      if (e.target.closest("[data-q-reset]")) {
        answered.clear();
        return render();
      }
      const b = e.target.closest("[data-q]");
      if (!b) return;
      const qi = Number(b.dataset.q);
      if (answered.has(qi)) return;
      const item = data.items[qi];
      item._choice = Number(b.dataset.opt);
      answered.set(qi, item._choice === item.answer);
      render();
    });
    render();
    return () => {};
  };
})();
