/* Roulette-wheel selection (data from chapter3_inside.py). Each string gets a slice of size f ÷ Σf.
   A spin draws r in [0, Σf); the running sums say which slice r falls in. Spin once, 4 times (the parents of one
   generation of 4), or 1000 times, and compare the counts with the expected copies. Presets show a giant and a flat case. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const COLS = ["#1f63ad", "#b34a14", "#1d8a5b", "#8e5bd8"];
  const INK = "#21374e";

  Sims["k3-wheel"] = function (root) {
    const D = JSON.parse(U.q(root, "script[data-wheel]").textContent);
    let key = "x2", rot = 0, counts = [0, 0, 0, 0], spins = 0, last = null, history = [];
    root.innerHTML = `
      <div class="c2-toolbar pq-bar">
        <span class="c2-seg" data-seg="preset">${Object.entries(D).map(([k, p]) => `<button type="button" data-v="${k}" class="${k === key ? "selected" : ""}">${p.label}</button>`).join("")}</span>
        <span class="pq-nav"><button type="button" class="button-primary" data-w="1">🎯 Spin once</button><button type="button" data-w="4">Spin 4 (one generation)</button>
        <button type="button" data-w="1000">Spin 1000</button><button type="button" data-w="reset">Reset counts</button></span></div>
      <div class="k3-wheel-grid">
        <div class="k3-wheel-disc"><svg viewBox="0 0 300 300" role="img" aria-label="Roulette wheel"><g data-w="wheel" class="k3-wheel-g"></g>
          <path d="M150 8 l-13 -2 l13 30 l13 -30z" fill="${INK}" stroke="#fff" stroke-width="2"/><circle cx="150" cy="150" r="20" fill="#fff" stroke="${INK}" stroke-width="3"/></svg></div>
        <div class="k3-wheel-side">
          <div class="table-wrap"><table class="k3-wheel-table"><thead><tr><th>string</th><th>x</th><th>f = x²</th><th>share</th><th>slice: r from … to …</th><th>expected</th><th>picked</th></tr></thead><tbody data-w="rows"></tbody></table></div>
          <div class="k3-wheel-r" data-w="r"></div>
          <div class="k3-wheel-hist"><b>Parents picked:</b> <span data-w="hist"></span></div>
        </div>
      </div>
      <section class="c2-panel pq-say" style="--pq:#d68a00"><h4 data-w="phase">Spin the wheel</h4><div data-w="say" aria-live="polite"></div></section>`;
    const $ = n => U.q(root, `[data-w="${n}"]`);
    const rows = () => D[key].rows;
    const total = () => rows().reduce((s, r) => s + r.f, 0);
    const pct = v => (100 * v).toFixed(1).replace(/\.0$/, "") + " %";

    function wheel() {
      const R = rows(), S = total(), out = [];
      let start = 0;
      R.forEach((r, i) => {
        const a0 = 2 * Math.PI * start / S, a1 = 2 * Math.PI * (start + r.f) / S;
        const p = a => [150 + 130 * Math.sin(a), 150 - 130 * Math.cos(a)];
        const [x0, y0] = p(a0), [x1, y1] = p(a1);
        const big = a1 - a0 > Math.PI ? 1 : 0;
        out.push(r.f === S ? `<circle cx="150" cy="150" r="130" fill="${COLS[i]}"/>`
          : `<path d="M150 150 L${x0} ${y0} A130 130 0 ${big} 1 ${x1} ${y1}z" fill="${COLS[i]}" stroke="#fff" stroke-width="2" opacity="${last && last.i !== i ? 0.75 : 1}"/>`);
        const am = (a0 + a1) / 2, share = r.f / S;
        if (share > 0.06) {
          const [tx, ty] = [150 + 82 * Math.sin(am), 150 - 82 * Math.cos(am)];
          out.push(`<g transform="rotate(${-rot} ${tx} ${ty})"><text x="${tx}" y="${ty - 2}" class="k3-wheel-lab">${r.s}</text><text x="${tx}" y="${ty + 14}" class="k3-wheel-pc">${pct(share)}</text></g>`);
        } else {
          const [tx, ty] = [150 + 142 * Math.sin(am), 150 - 142 * Math.cos(am)];
          out.push(`<text x="${tx}" y="${ty + 4}" class="k3-wheel-pc" transform="rotate(${-rot} ${tx} ${ty})" style="fill:${COLS[i]};font-size:11px">${pct(share)}</text>`);
        }
        start += r.f;
      });
      $("wheel").innerHTML = out.join("");
      $("wheel").style.transform = `rotate(${rot}deg)`;
    }

    function table() {
      const R = rows(), S = total();
      let run = 0;
      $("rows").innerHTML = R.map((r, i) => {
        const from = run; run += r.f;
        const got = spins ? counts[i] / spins : 0;
        return `<tr class="${last && last.i === i ? "hit" : ""}"><td><i style="background:${COLS[i]}"></i><code>${r.s}</code></td><td>${r.x}</td><td>${r.f}</td><td>${pct(r.f / S)}</td>` +
          `<td>${from} – ${run}</td><td>${spins ? (spins * r.f / S).toFixed(spins >= 100 ? 0 : 2) : "–"}</td>` +
          `<td><b>${counts[i]}</b><span class="k3-wheel-bar"><em style="width:${100 * r.f / S}%"></em><u style="width:${100 * got}%;background:${COLS[i]}"></u></span></td></tr>`;
      }).join("") + `<tr class="sum"><td>sum</td><td></td><td><b>${S}</b></td><td>100 %</td><td>average f = ${(S / R.length).toFixed(1)}</td><td>${spins || ""}</td><td>${spins} spins</td></tr>`;
      $("r").innerHTML = last ? `Last spin: <b>r = ${last.r.toFixed(1)}</b>. Walk the running sums: ` +
        R.map((q, i) => { const end = R.slice(0, i + 1).reduce((s, z) => s + z.f, 0); return i < last.i ? `${end} ≤ r` : i === last.i ? `<b style="color:${COLS[i]}">r &lt; ${end} → ${q.s}</b>` : null; }).filter(Boolean).join(", ") + "."
        : "Each spin draws a random number r between 0 and the sum. The slice that contains r is picked.";
      $("hist").innerHTML = history.length ? history.slice(-16).map(i => `<code style="color:${COLS[i]}">${R[i].s}</code>`).join(" ") + (history.length > 16 ? " …" : "") : "none yet";
      const best = R.reduce((b, r, i) => (r.f > R[b].f ? i : b), 0), S2 = S;
      const say = {
        x2: `<b>${R[best].s}</b> has the largest slice (${pct(R[best].f / S2)}), so it is expected ${(4 * R[best].f / S2).toFixed(2)} times in 4 spins, and the thin slice of <b>${R[1].s}</b> only ${(4 * R[1].f / S2).toFixed(2)} times. Fitter strings are picked more often, but nobody is sure to be picked or left out.`,
        giant: `<b>Too strong:</b> 11111 owns ${pct(R[0].f / S2)} of the wheel. After one generation nearly all parents are copies of it, and the variety of the population is gone. Fix: tournament or rank selection, where only the order counts, not the size of f.`,
        alike: `<b>Too weak:</b> the slices are almost equal (${R.map(r => pct(r.f / S2)).join(", ")}). Selection hardly prefers the best one, so progress is slow. Fix: rank selection, or fitness minus the smallest fitness (scaling).`,
      }[key];
      $("say").innerHTML = say;
      $("phase").textContent = D[key].label;
    }

    function spin(n) {
      const R = rows(), S = total();
      for (let k = 0; k < n; k++) {
        const r = Math.random() * S;
        let run = 0, i = 0;
        for (; i < R.length; i++) { run += R[i].f; if (r < run) break; }
        i = Math.min(i, R.length - 1);
        counts[i]++; spins++; history.push(i);
        last = {r, i};
      }
      const theta = 360 * last.r / S;
      let target = Math.ceil((rot + 720) / 360) * 360 - theta;
      if (target < rot + 720) target += 360;
      rot = target;
      U.q(root, ".k3-wheel-g").style.transition = U.reducedMotion() || n > 4 ? "none" : "transform 1.4s cubic-bezier(.2,.7,.2,1)";
      wheel(); table();
    }

    function reset() { counts = [0, 0, 0, 0]; spins = 0; last = null; history = []; wheel(); table(); }

    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.parentNode.dataset.seg === "preset") {
        key = b.dataset.v;
        U.qa(root, '[data-seg="preset"] button').forEach(x => x.classList.toggle("selected", x === b));
        reset(); return;
      }
      const w = b.dataset.w;
      if (w === "reset") reset();
      else if (w) spin(+w);
    });
    reset();
    return () => {};
  };
})();
