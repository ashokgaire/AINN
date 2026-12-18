/* The highways with g, h and f. (The 8-puzzle of Simulation 6 is in 52_puzzle.js.) */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch3Logic;
  /* ---------- the highways ---------- */
  const WAYS = {cost: ["Lowest cost", "#c98a06", g => g, "g"], greedy: ["Greedy", "#e4572e", (g, h) => h, "h"], astar: ["A*", "#0f9d76", (g, h) => g + h, "f = g + h"]};
  const LEFT = new Set(["Naubise", "Pokhara", "Butwal", "Baglung"]);
  /* Where the h tag sits, from the centre of each place: clear of its name and of its roads. */
  const HTAG = {Kathmandu: [0, -34], Naubise: [0, -34], Mugling: [-52, 0], Gorkha: [0, -34], Dumre: [-52, -8], Besisahar: [0, -34],
    Pokhara: [56, -24], Baglung: [0, 36], Narayangadh: [62, -22], Hetauda: [60, 0], Butwal: [0, 64], Tansen: [-54, 0]};
  Sims["k3-roads"] = function (root) {
    root.innerHTML = `
      <div class="c2-toolbar"><span class="c2-seg" role="group" aria-label="Algorithm">${Object.entries(WAYS).map(([k, [n, c]]) => `<button type="button" data-way="${k}" style="--agent:${c}" class="s-alg"><b>${n}</b></button>`).join("")}</span>
        <label class="c2-field c2-inline">From <select data-h="from">${Object.keys(L.CITIES).map(c => `<option>${c}</option>`).join("")}</select></label><label class="c2-field c2-inline">to <select data-h="to">${Object.keys(L.CITIES).map(c => `<option>${c}</option>`).join("")}</select></label>
        <button type="button" class="button-primary" data-h="run">▶ Run</button><button type="button" data-h="back">◀ Back</button><button type="button" data-h="step">Step ▶</button><button type="button" data-h="reset">Start again</button>
        <label class="c2-check"><input type="checkbox" data-h="slide"> Landslide at Mugling–Narayangadh</label></div>
      <div class="h3-cols">
        <div class="h3-world"><svg viewBox="0 0 1050 520" data-h="svg" role="img" aria-label="Simplified map of highways between twelve places"></svg></div>
        <div class="c2-stack">
          <section class="c2-panel"><h4 data-h="title"></h4><div class="c2-table-wrap h3-table"><table class="c2-table"><thead><tr><th>Place</th><th>g so far</th><th>h ahead</th><th data-h="head"></th></tr></thead><tbody data-h="rows"></tbody></table></div></section>
          <section class="c2-panel"><h4>This step</h4><p class="t3-say" data-h="say" aria-live="polite"></p></section>
          <section class="c2-panel"><h4>Results</h4><div data-h="results" class="h3-results"></div></section>
        </div>
      </div>
      <p class="c2-small">The orange tag <b style="color:#b34a14">h</b> at each place is the straight line to the goal in km (h = 0 at the goal). Lowest cost does not use it, so there it is faded. The positions are real, the road lengths are rounded and many roads are missing, so do not use this map for a journey.</p>`;
    const $ = n => U.q(root, `[data-h="${n}"]`);
    const clock = U.ticker();
    let kind = "greedy", from = "Kathmandu", to = "Tansen", shots, at, results = [];
    const spot = c => {
      const [lat, lon] = L.CITIES[c];
      return [70 + (lon - 83.45) * 98.5 * 4.45, 40 + (28.27 - lat) * 111.2 * 4.45];
    };
    const closed = () => ($("slide").checked ? ["Mugling", "Narayangadh"] : null);
    const draw = () => {
      const s = shots[at];
      const way = s.way || [];
      const rule = WAYS[kind][2];
      const h = c => Math.round(L.km(c, to));
      const on = (a, b) => way.some((c, i) => i && ((way[i - 1] === a && c === b) || (way[i - 1] === b && c === a)));
      $("svg").innerHTML = `<path d="M0 78Q170 10 330 42T640 30T1050 70V0H0Z" fill="#dfe9ee"/><path d="M0 470Q240 440 470 478T1050 462V520H0Z" fill="#e3efcf"/>
        ${L.HIGHWAYS.map(([a, b, km]) => {
          const [x1, y1] = spot(a), [x2, y2] = spot(b);
          const bad = closed() && closed().includes(a) && closed().includes(b);
          const mx = (x1 + x2) / 2, my = (y1 + y2) / 2, d = Math.hypot(x2 - x1, y2 - y1);
          const nx = (-(y2 - y1) / d) * 17, ny = ((x2 - x1) / d) * 17;
          const side = ["Tansen,Butwal", "Mugling,Gorkha", "Dumre,Pokhara", "Dumre,Besisahar", "Naubise,Mugling", "Pokhara,Baglung", "Kathmandu,Naubise"].includes(`${a},${b}`) ? -1 : 1;
          return `<path d="M${x1} ${y1}L${x2} ${y2}" class="h3-road ${on(a, b) ? "line" : ""} ${bad ? "bad" : ""}" style="--agent:${WAYS[kind][1]}"/><text x="${mx + nx * side}" y="${my + ny * side + 5}" class="h3-km">${bad ? "closed" : km}</text>`;
        }).join("")}
        ${s.now ? `<path d="M${spot(s.now).join(" ")}L${spot(to).join(" ")}" class="h3-air"/>` : ""}
        ${Object.keys(L.CITIES).map(c => {
          const [x, y] = spot(c);
          const n = s.done.indexOf(c);
          const below = c === "Naubise" || c === "Narayangadh" || c === "Hetauda";
          const left = LEFT.has(c) && !below;
          return `<g class="h3-city ${s.now === c ? "now" : n >= 0 ? "seen" : s.open.includes(c) ? "wait" : ""}" transform="translate(${x} ${y})"><circle r="15"/><text y="5" class="n">${n >= 0 ? n + 1 : ""}</text>${c === to ? `<path d="M0 -15V-44M0 -44L22 -36L0 -28Z" fill="#1d8a5b" stroke="#1d8a5b" stroke-width="3" stroke-linejoin="round"/>` : ""}${c === to ? "" : (() => {
            const [dx, dy] = HTAG[c], t = `h ${h(c)}`, w = t.length * 9.5 + 16;
            return `<g class="h3-h ${kind === "cost" ? "off" : ""}" transform="translate(${dx} ${dy})"><rect x="${-w / 2}" y="-12" width="${w}" height="24" rx="12"/><text y="5">${t}</text></g>`;
          })()}<text class="name" ${c === "Dumre" ? `x="-12" y="33" text-anchor="end"` : below ? `x="${c === "Naubise" ? -14 : 0}" y="35" text-anchor="middle"` : left && x < 90 ? `x="-15" y="35"` : left ? `x="-21" y="-10" text-anchor="end"` : `x="21" y="${c === "Mugling" ? 22 : 6}"`}>${c}</text></g>`;
        }).join("")}`;
      $("title").textContent = `Frontier, sorted by ${WAYS[kind][3]}`;
      $("head").textContent = WAYS[kind][3];
      $("rows").innerHTML = s.open.map((c, i) => `<tr class="${i ? "" : "c2-best"}"><td>${c}</td><td>${s.g[c]}</td><td>${h(c)}</td><td><b>${rule(s.g[c], h(c))}</b></td></tr>`).join("") || `<tr><td colspan="4">empty</td></tr>`;
      $("say").innerHTML = s.text;
      $("results").innerHTML = results.map(r => `<div><i style="background:${r.c}"></i>${r.n}: <b>${r.km === null ? "no way" : `${r.km} km`}</b>, ${r.seen} places<small>${r.way}</small></div>`).join("") || `<span class="c2-small">Run all three and compare.</span>`;
      U.qa(root, "[data-way]").forEach(b => b.classList.toggle("selected", b.dataset.way === kind));
      $("run").textContent = clock.running ? "❚❚ Pause" : "▶ Run";
      $("back").disabled = at === 0;
      $("step").disabled = at === shots.length - 1;
    };
    const make = fresh => {
      clock.stop();
      if (fresh) results = [];
      shots = L.roadTrace(from, to, WAYS[kind][2], closed());
      at = 0;
      draw();
    };
    const step = () => {
      if (at < shots.length - 1) at += 1;
      if (at === shots.length - 1) {
        clock.stop();
        const s = shots[at], row = {k: kind, n: WAYS[kind][0], c: WAYS[kind][1], km: s.km, seen: s.done.length, way: (s.way || []).join(" → ")};
        results = [...results.filter(r => r.k !== kind), row];
      }
      draw();
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-way]");
      if (!b) return;
      kind = b.dataset.way;
      make();
    });
    $("from").value = from;
    $("to").value = to;
    for (const n of ["from", "to"]) $(n).addEventListener("change", () => {
      if ($("from").value === $("to").value) {
        $("from").value = from;
        $("to").value = to;
        return;
      }
      from = $("from").value;
      to = $("to").value;
      make(true);
    });
    $("slide").addEventListener("change", () => make(true));
    $("run").addEventListener("click", () => {
      if (clock.running) clock.stop();
      else {
        if (at === shots.length - 1) at = 0;
        clock.start(step, 1000);
      }
      draw();
    });
    $("step").addEventListener("click", () => {
      clock.stop();
      step();
    });
    $("back").addEventListener("click", () => {
      clock.stop();
      at -= 1;
      draw();
    });
    $("reset").addEventListener("click", () => make());
    make(true);
    return () => clock.stop();
  };
})();
