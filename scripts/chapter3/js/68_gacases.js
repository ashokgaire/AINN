/* Genetic algorithm case lab (data from chapter3_gacases.py): one GA loop, four chromosomes.
   truck = bits (one-point crossover, bit flips), round = order (order crossover, swap; one-point can be switched on to see
   invalid children), exam = a day per exam (uniform crossover, move one exam), tower = two real numbers (blend, small push).
   "Make one child" walks through: parents (tournaments) → crossover → mutation, decoded on the picture.
   "Run" evolves the population (20 individuals, tournament of 3, elitism) and charts the best value. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const BLUE = "#1f63ad", ORANGE = "#b34a14", GREEN = "#1d8a5b", PURPLE = "#8e5bd8", RED = "#b3261e", INK = "#21374e", TEAL = "#0f8a7e", GREY = "#e2e8ee";
  const DAY = ["#1f63ad", "#1d8a5b", "#b34a14", "#8e5bd8"];
  const SIZE = 20, GENS = 60;

  function rng(seed) {
    return () => {
      seed = (seed + 0x6D2B79F5) | 0;
      let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  const gauss = r => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
  const cell = (t, col, cls = "", src = "") => `<i class="${cls}${src ? " s" + src : ""}" style="--g:${col}">${t}</i>`;

  function makeCases(D, R) {
    const T = D.truck, Ro = D.round, E = D.exam, W = D.tower;
    const kg = c => c.reduce((s, x, i) => s + (x ? T.items[i].kg : 0), 0), val = c => c.reduce((s, x, i) => s + (x ? T.items[i].value : 0), 0);
    const truckFit = c => { const w = kg(c), v = val(c); return w <= T.cap ? v : Math.max(0, v - T.penalty * (w - T.cap)); };
    const dist = (a, b) => Math.hypot(Ro.pts[a][0] - Ro.pts[b][0], Ro.pts[a][1] - Ro.pts[b][1]);
    const roundLen = c => { const t = [0, ...c]; return t.reduce((s, x, i) => s + dist(x, t[(i + 1) % t.length]), 0); };
    const validRound = c => new Set(c).size === c.length;
    const clash = c => E.shared.reduce((s, [a, b, w]) => s + (c[a] === c[b] ? w : 0), 0);
    const cover = ([x, y]) => W.villages.reduce((s, [a, b, p]) => s + (Math.hypot(a - x, b - y) <= W.radius ? p : 0), 0);
    const onePoint = (a, b) => { const k = 1 + Math.floor(R() * (a.length - 1)); return {child: a.slice(0, k).concat(b.slice(k)), src: a.map((_, i) => (i < k ? "a" : "b")), info: `cut after gene ${k}`}; };

    return {
      truck: {
        tab: "🚚 Bits: load the truck", better: "high", opt: T.opt, unit: "priority",
        cards: ["16 genes, 1 = loaded", `sum of priorities, −${T.penalty} per kg over ${T.cap}`, "one-point: cut both, swap the ends", "flip each bit with probability 1/16"],
        rand: () => T.items.map(() => (R() < 0.3 ? 1 : 0)),
        score: truckFit, value: truckFit,
        label: c => `${truckFit(c)} (${kg(c)} kg${kg(c) > T.cap ? ", too heavy" : ""})`,
        cross: onePoint,
        mutate: c => { const ch = c.slice(), changed = []; ch.forEach((x, i) => { if (R() < 1 / 16) { ch[i] ^= 1; changed.push(i); } }); return {child: ch, changed}; },
        genes: (c, m = {}) => c.map((x, i) => cell(x, x ? TEAL : GREY, (x ? "on" : "") + (m.changed?.includes(i) ? " mut" : ""), m.src?.[i])).join(""),
        say: {cross: i => `<b>One-point crossover</b>, ${i}: the first items come from parent 1 (blue frame), the rest from parent 2 (orange frame).`,
              mut: ch => ch.length ? `<b>Mutation:</b> ${ch.map(i => T.items[i].icon + " " + T.items[i].name).join(", ")} ${ch.length > 1 ? "were" : "was"} added or taken off (red frame).` : "<b>Mutation:</b> no bit flipped this time (each flips with probability 1/16)."},
        draw: (c) => {
          const out = [], w = kg(c);
          T.items.forEach((it, i) => {
            const x = 12 + (i % 4) * 106, y = 52 + Math.floor(i / 4) * 72;
            out.push(`<rect x="${x}" y="${y}" width="98" height="66" rx="9" fill="${c[i] ? "#e3f3ef" : "#fff"}" stroke="${c[i] ? TEAL : "#d6e2ec"}" stroke-width="${c[i] ? 3 : 1.5}"/>` +
                     `<text x="${x + 49}" y="${y + 27}" class="k3-gc-ic">${it.icon}</text><text x="${x + 49}" y="${y + 45}" class="k3-gc-sm">${it.name}</text><text x="${x + 49}" y="${y + 59}" class="k3-gc-xs">${it.kg} kg · ${it.value}</text>`);
          });
          out.push(`<rect x="12" y="14" width="416" height="20" rx="10" fill="${GREY}"/><rect x="12" y="14" width="${Math.min(416, 416 * w / 800)}" height="20" rx="10" fill="${w > T.cap ? RED : TEAL}"/>` +
                   `<line x1="${12 + 416 * T.cap / 800}" x2="${12 + 416 * T.cap / 800}" y1="8" y2="40" stroke="${INK}" stroke-width="3"/><text x="420" y="29" class="k3-gc-sm" style="text-anchor:end">${w} / ${T.cap} kg · priority ${val(c)}</text>`);
          return out.join("");
        },
      },
      round: {
        tab: "🗺️ Order: the vaccine round", better: "low", opt: Ro.opt * Ro.km, unit: "km",
        cards: ["11 posts, each exactly once", "length of the round (shorter is better)", "order crossover: keep a piece of parent 1, the rest in parent 2's order", "swap two posts (half of the children)"],
        rand: () => { const r = Array.from({length: 11}, (_, i) => i + 1); for (let i = r.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [r[i], r[j]] = [r[j], r[i]]; } return r; },
        score: c => (validRound(c) ? -roundLen(c) : -1e9), value: c => roundLen(c) * Ro.km,
        label: c => (validRound(c) ? `${(roundLen(c) * Ro.km).toFixed(1)} km` : "not a round!"),
        cross: (a, b, wrong) => {
          if (wrong) return Object.assign(onePoint(a, b), {wrong: true});
          let i = Math.floor(R() * a.length), j = Math.floor(R() * a.length);
          if (i > j) [i, j] = [j, i];
          const piece = a.slice(i, j + 1), rest = b.filter(x => !piece.includes(x)), child = [], src = [];
          let k = 0;
          for (let p = 0; p < a.length; p++) {
            if (p >= i && p <= j) { child.push(a[p]); src.push("a"); } else { child.push(rest[k++]); src.push("b"); }
          }
          return {child, src, info: `piece ${i + 1}–${j + 1}`};
        },
        mutate: c => { const ch = c.slice(); if (R() < 0.5) { const i = Math.floor(R() * ch.length); let j = Math.floor(R() * ch.length); if (j === i) j = (i + 1) % ch.length; [ch[i], ch[j]] = [ch[j], ch[i]]; return {child: ch, changed: [i, j]}; } return {child: ch, changed: []}; },
        genes: (c, m = {}) => c.map((x, i) => cell(Ro.names[x], INK, "let" + (c.indexOf(x) !== c.lastIndexOf(x) ? " bad" : "") + (m.changed?.includes(i) ? " mut" : ""), m.src?.[i])).join(""),
        say: {cross: (i, wrong, ch) => wrong ? `<b>One-point crossover</b> on a route: ${validRound(ch) ? "by luck this child is valid. Try again." : "posts in <b style='color:#b3261e'>red</b> are visited twice and others never. This is <b>not a round</b>: the fitness can not even be measured."}` :
                `<b>Order crossover</b>, ${i}: this piece of parent 1 stays in place (blue frame); the free places get the other posts <b>in the order of parent 2</b> (orange frame). Every post exactly once.`,
              mut: ch => ch.length ? "<b>Mutation:</b> two posts swapped places (red frame). The round is still valid." : "<b>Mutation:</b> nothing changed this time (half of the children get a swap)."},
        draw: (c) => {
          const P = Ro.pts, s = 0.7, X = p => 10 + p[0] * s, Y = p => 50 + p[1] * s, out = [`<rect x="0" y="40" width="440" height="300" rx="10" fill="#f2f7ee"/>`];
          const t = [0, ...c, 0], dup = new Set(c.filter((x, i) => c.indexOf(x) !== i)), missing = Ro.pts.map((_, i) => i).filter(i => i && !c.includes(i));
          out.push(`<polyline points="${t.map(i => `${X(P[i])},${Y(P[i])}`).join(" ")}" fill="none" stroke="${validRound(c) ? BLUE : RED}" stroke-width="3" stroke-linejoin="round"/>`);
          P.forEach((p, i) => {
            const bad = dup.has(i), miss = missing.includes(i);
            out.push(i === 0 ? `<rect x="${X(p) - 11}" y="${Y(p) - 11}" width="22" height="22" rx="5" fill="${INK}"/><text x="${X(p)}" y="${Y(p) + 4}" class="k3-gc-xs" style="fill:#fff">🚐</text>`
              : `<circle cx="${X(p)}" cy="${Y(p)}" r="11" fill="${bad ? "#f6d3cf" : "#fff"}" stroke="${bad || miss ? RED : INK}" stroke-width="2.5" ${miss ? 'stroke-dasharray="4 3"' : ""}/><text x="${X(p)}" y="${Y(p) + 4}" class="k3-gc-sm">${Ro.names[i]}</text>` +
                (bad ? `<text x="${X(p) + 14}" y="${Y(p) - 8}" class="k3-gc-sm" style="fill:${RED}">×2</text>` : miss ? `<text x="${X(p) + 14}" y="${Y(p) - 8}" class="k3-gc-sm" style="fill:${RED}">missed</text>` : ""));
          });
          out.push(`<text x="10" y="26" class="k3-gc-tt">${validRound(c) ? `Round: ${(roundLen(c) * Ro.km).toFixed(1)} km · best possible ${(Ro.opt * Ro.km).toFixed(1)} km` : "Not a valid round"}</text>`);
          return out.join("");
        },
      },
      exam: {
        tab: "📅 Whole numbers: exam timetable", better: "low", opt: 0, unit: "students with a clash",
        cards: ["10 genes: the day (1–4) of each exam", "students with two exams on one day (fewer is better)", "uniform: each exam's day from parent 1 or 2, by a coin", "each exam moves to a random day with probability 1/10"],
        rand: () => E.exams.map(() => Math.floor(R() * E.days)),
        score: c => -clash(c), value: clash,
        label: c => `${clash(c)} students clash`,
        cross: (a, b) => { const src = a.map(() => (R() < 0.5 ? "a" : "b")); return {child: a.map((x, i) => (src[i] === "a" ? x : b[i])), src, info: "a coin for each exam"}; },
        mutate: c => { const ch = c.slice(), changed = []; ch.forEach((x, i) => { if (R() < 0.1) { let d = Math.floor(R() * (E.days - 1)); if (d >= x) d++; ch[i] = d; changed.push(i); } }); return {child: ch, changed}; },
        genes: (c, m = {}) => c.map((x, i) => cell(x + 1, DAY[x], "on" + (m.changed?.includes(i) ? " mut" : ""), m.src?.[i])).join(""),
        say: {cross: () => "<b>Uniform crossover:</b> for each exam a coin decides: its day comes from parent 1 (blue frame) or parent 2 (orange frame).",
              mut: ch => ch.length ? `<b>Mutation:</b> ${ch.map(i => E.exams[i]).join(", ")} moved to another day (red frame).` : "<b>Mutation:</b> no exam moved this time."},
        draw: (c) => {
          const out = [], col = [[], [], [], []];
          c.forEach((d, i) => col[d].push(i));
          const pos = {};
          col.forEach((list, d) => {
            const x = 8 + d * 108;
            out.push(`<rect x="${x}" y="44" width="100" height="290" rx="9" fill="#fff" stroke="${DAY[d]}" stroke-width="2"/><text x="${x + 50}" y="64" class="k3-gc-sm" style="fill:${DAY[d]}">Day ${d + 1}</text>`);
            const step = Math.min(34, 236 / Math.max(1, list.length - 1)); list.forEach((e, k) => { pos[e] = [x + 50, 90 + k * step]; });
          });
          E.shared.forEach(([a, b, w]) => {
            if (c[a] !== c[b]) return;
            const [x1, y1] = pos[a], [x2, y2] = pos[b], bend = 62 + Math.abs(y2 - y1) * 0.15;
            out.push(`<path d="M${x1 + 44},${y1} C${x1 + bend},${y1} ${x2 + bend},${y2} ${x2 + 44},${y2}" fill="none" stroke="${RED}" stroke-width="2.5"/><text x="${x1 + bend - 6}" y="${(y1 + y2) / 2 + 4}" class="k3-gc-xs" style="fill:${RED};font-weight:800">${w}</text>`);
          });
          Object.entries(pos).forEach(([e, [x, y]]) => {
            const bad = E.shared.some(([a, b]) => (a == e || b == e) && c[a] === c[b]);
            out.push(`<rect x="${x - 44}" y="${y - 13}" width="88" height="26" rx="6" fill="${bad ? "#fbe3e0" : "#eef5fb"}" stroke="${bad ? RED : "#c9d8e6"}"/><text x="${x}" y="${y + 4}" class="k3-gc-xs" style="font-weight:700">${E.exams[e]}</text>`);
          });
          out.push(`<text x="8" y="26" class="k3-gc-tt">${clash(c) ? `${clash(c)} students have two exams on one day (red)` : "No clash: every student has at most one exam a day"}</text>`);
          return out.join("");
        },
      },
      tower: {
        tab: "📡 Real numbers: place a tower", better: "high", opt: W.opt, unit: "people",
        cards: ["2 genes: x and y in km", `people within ${W.radius} km of the tower`, "blend: a random point between the two parents", "a small random push (about 4 km)"],
        rand: () => [R() * 100, R() * 100],
        score: cover, value: cover,
        label: c => `${cover(c).toLocaleString("en")} people at (${c[0].toFixed(1)}, ${c[1].toFixed(1)})`,
        cross: (a, b) => { const u = R(); return {child: [a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])], src: ["m", "m"], info: `${Math.round(u * 100)} % of the way from parent 1 to parent 2`, u}; },
        mutate: c => { const ch = c.map(v => Math.min(100, Math.max(0, v + 4 * gauss(R)))); return {child: ch, changed: [0, 1], from: c}; },
        genes: (c, m = {}) => cell(`x = ${c[0].toFixed(1)}`, INK, "num" + (m.changed ? " mut" : ""), m.src?.[0]) + cell(`y = ${c[1].toFixed(1)}`, INK, "num" + (m.changed ? " mut" : ""), m.src?.[1]),
        say: {cross: i => `<b>Blend crossover:</b> the child lies on the line between the parents, ${i}. Real numbers are not cut, they are mixed.`,
              mut: () => "<b>Mutation:</b> a small random push of a few km (red arrow). Small pushes fine-tune, the rare larger ones explore."},
        draw: (c, st) => {
          const s = 2.9, X = x => 75 + x * s, Y = y => 44 + y * s * 0.97, out = [`<rect x="75" y="44" width="${100 * s}" height="${100 * s * 0.97}" rx="10" fill="#f2f7ee"/>`];
          W.villages.forEach(([x, y, p]) => out.push(`<circle cx="${X(x)}" cy="${Y(y)}" r="${3 + Math.sqrt(p) / 9}" fill="#c9b99a" stroke="#8a7550"/>`));
          (st.pop || []).forEach(q => out.push(`<circle cx="${X(q[0])}" cy="${Y(q[1])}" r="4" fill="${PURPLE}" opacity=".55"/>`));
          if (st.parents) {
            const [a, b] = st.parents;
            out.push(`<line x1="${X(a[0])}" y1="${Y(a[1])}" x2="${X(b[0])}" y2="${Y(b[1])}" stroke="#7d93a8" stroke-dasharray="5 4" stroke-width="2"/>`,
                     `<circle cx="${X(a[0])}" cy="${Y(a[1])}" r="8" fill="${BLUE}"/><circle cx="${X(b[0])}" cy="${Y(b[1])}" r="8" fill="${ORANGE}"/>`);
          }
          if (st.from) out.push(`<line x1="${X(st.from[0])}" y1="${Y(st.from[1])}" x2="${X(c[0])}" y2="${Y(c[1])}" stroke="${RED}" stroke-width="3" marker-end="url(#gc-arrow)"/>`);
          out.push(`<defs><marker id="gc-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10z" fill="${RED}"/></marker></defs>`);
          out.push(`<circle cx="${X(c[0])}" cy="${Y(c[1])}" r="${W.radius * s}" fill="${GREEN}" opacity=".13" stroke="${GREEN}" stroke-width="2"/><text x="${X(c[0])}" y="${Y(c[1]) + 7}" class="k3-gc-ic" style="font-size:20px">📡</text>`);
          out.push(`<text x="10" y="26" class="k3-gc-tt">Tower covers ${cover(c).toLocaleString("en")} people · best possible ${W.opt.toLocaleString("en")}</text>`);
          return out.join("");
        },
      },
    };
  }

  Sims["k3-gacases"] = function (root) {
    const D = JSON.parse(U.q(root, "script[data-gacases]").textContent);
    let seed = 7, R = rng(seed), C = makeCases(D, () => R());
    let key = "truck", pop, gen, hist, walk = null, wrong = false, timer = null;

    root.innerHTML = `
      <div class="c2-toolbar pq-bar"><span class="c2-seg k3-gc-tabs">${Object.entries(C).map(([k, c]) => `<button type="button" data-g="case" data-v="${k}">${c.tab}</button>`).join("")}</span></div>
      <div class="k3-gc-cards" data-g="cards"></div>
      <div class="k3-gc-grid">
        <figure class="k3-gc-pic"><svg viewBox="0 0 440 345" data-g="pic" role="img"></svg><figcaption data-g="cap"></figcaption></figure>
        <div class="k3-gc-right">
          <div class="pq-nav"><button type="button" class="button-primary" data-g="child">Make one child ▶</button><button type="button" data-g="gen">+1 generation</button>
            <button type="button" data-g="run"></button><button type="button" data-g="new">🎲 New population</button>
            <label class="k3-round-best" data-g="wrongbox"><input type="checkbox" data-g="wrong"> one-point crossover (wrong for orders)</label></div>
          <div class="k3-gc-walk" data-g="walk"></div>
          <svg viewBox="0 0 420 130" class="k3-truck-chart" data-g="chart" role="img" aria-label="Best value per generation"></svg>
          <section class="c2-panel pq-say" style="--pq:${TEAL}"><h4 data-g="phase"></h4><div data-g="say" aria-live="polite"></div></section>
        </div></div>`;
    const $ = k => U.q(root, `[data-g="${k}"]`);
    const stop = () => { if (timer) { clearInterval(timer); timer = null; } };

    const reset = () => { stop(); R = rng(seed); const c = C[key]; pop = Array.from({length: SIZE}, () => c.rand()); gen = 0; walk = null; hist = [best().v]; };
    const best = () => { const c = C[key]; const b = pop.reduce((x, y) => (c.score(y) > c.score(x) ? y : x)); return {b, v: c.value(b)}; };
    const tournament = () => { const c = C[key]; let w = null; for (let k = 0; k < 3; k++) { const q = pop[Math.floor(R() * SIZE)]; if (!w || c.score(q) > c.score(w)) w = q; } return w; };
    const generation = () => {
      const c = C[key], next = [best().b.slice()];
      while (next.length < SIZE) { const x = c.cross(tournament(), tournament(), false); next.push(c.mutate(x.child).child); }
      pop = next; gen++; hist.push(best().v); walk = null;
    };
    const childStep = () => {
      const c = C[key];
      if (!walk || walk.phase === 3) { walk = {phase: 1, p1: tournament(), p2: tournament()}; return; }
      if (walk.phase === 1) { walk.x = c.cross(walk.p1, walk.p2, wrong && key === "round"); walk.phase = 2; return; }
      walk.m = c.mutate(walk.x.child); walk.phase = 3;
    };

    const draw = () => {
      const c = C[key];
      U.qa(root, '[data-g="case"]').forEach(b => b.classList.toggle("selected", b.dataset.v === key));
      $("cards").innerHTML = ["Chromosome", "Fitness", "Crossover", "Mutation"].map((h, i) => `<div><span>${h}</span>${c.cards[i]}</div>`).join("");
      $("wrongbox").hidden = key !== "round";
      $("run").textContent = timer ? "❚❚ Pause" : `▶ Run to generation ${GENS}`;
      const {b, v} = best();
      let shown = b, st = {pop: key === "tower" ? pop : null}, phaseTitle = `Generation ${gen}`, sayText;
      const fmt = x => (key === "round" ? `${x.toFixed(1)} km` : key === "tower" ? `${Math.round(x).toLocaleString("en")} people` : key === "exam" ? `${x} students clash` : `priority ${x}`);
      const optTxt = fmt(c.opt);
      sayText = gen === 0 ? `${SIZE} random ${key === "tower" ? "places (purple dots)" : "solutions"}. Best: <b>${fmt(v)}</b>; best possible: ${optTxt}. Press <b>Make one child</b> to follow one child, or <b>Run</b>.`
        : `Best after ${gen} generations: <b>${fmt(v)}</b> (best possible: ${optTxt}). ${Math.abs(v - c.opt) < 1e-6 ? "<b>It found the best.</b>" : ""}${key === "tower" && v === D.tower.trap ? " The population is on the <b>west peak</b>, a local top: the east is better." : ""}`;
      let walkHtml = '<p class="k3-gene-more">Press <b>Make one child</b>: two tournaments choose the parents, then crossover, then mutation.</p>';
      if (walk) {
        const row = (lab, ch, m, col) => `<div class="k3-gc-row"><em style="color:${col}">${lab}</em><span class="k3-gx">${c.genes(ch, m)}</span><b>${c.label(ch)}</b></div>`;
        walkHtml = row("parent 1", walk.p1, {src: walk.p1.map(() => "a")}, BLUE) + row("parent 2", walk.p2, {src: walk.p2.map(() => "b")}, ORANGE);
        if (walk.phase >= 2) walkHtml += row("crossover", walk.x.child, {src: walk.x.src}, INK);
        if (walk.phase >= 3) walkHtml += row("mutation", walk.m.child, {changed: walk.m.changed}, RED);
        phaseTitle = ["", "1 · Two parents", "2 · Crossover", "3 · Mutation"][walk.phase];
        if (walk.phase === 1) { shown = walk.p1; sayText = "Two <b>tournaments</b> of three chose the parents: parent 1 (blue) and parent 2 (orange). The picture shows parent 1."; st.parents = key === "tower" ? [walk.p1, walk.p2] : null; }
        if (walk.phase === 2) { shown = walk.x.child; sayText = c.say.cross(walk.x.info, walk.x.wrong, walk.x.child); st.parents = key === "tower" ? [walk.p1, walk.p2] : null; }
        if (walk.phase === 3) { shown = walk.m.child; sayText = c.say.mut(walk.m.changed); if (key === "tower") st.from = walk.x.child; sayText += " Press <b>Make one child</b> again for the next one, or <b>+1 generation</b> to make all twenty."; }
      }
      $("walk").innerHTML = walkHtml;
      $("pic").innerHTML = c.draw(shown, st);
      $("cap").textContent = walk ? `The picture shows the ${["", "parent 1", "child after crossover", "child after mutation"][walk.phase]}.` : `The picture shows the best of generation ${gen}.`;
      $("pic").setAttribute("aria-label", `${c.tab}. ${$("cap").textContent} ${c.label(shown)}`);
      const lo = Math.min(...hist, c.opt), hi = Math.max(...hist, c.opt), span = hi - lo || 1;
      const X = i => 40 + 370 * i / Math.max(GENS, hist.length - 1), Y = x => 112 - 84 * (x - lo) / span;
      $("chart").innerHTML = `<line x1="40" x2="410" y1="${Y(c.opt)}" y2="${Y(c.opt)}" stroke="${GREEN}" stroke-dasharray="6 4" stroke-width="2"/>` +
        `<text x="410" y="${Y(c.opt) + (c.better === "high" ? 13 : -5)}" class="k3-round-ax" style="fill:${GREEN};text-anchor:end">best possible ${optTxt}</text>` +
        `<polyline points="${hist.map((h, i) => `${X(i)},${Y(h)}`).join(" ")}" fill="none" stroke="${PURPLE}" stroke-width="3"/>` +
        `<text x="40" y="12" class="k3-round-ax" style="text-anchor:start;fill:${PURPLE}">best of each generation (${c.better === "high" ? "higher" : "lower"} is better)</text><text x="410" y="127" class="k3-round-ax" style="text-anchor:end">generation ${gen}</text>`;
      $("phase").textContent = phaseTitle;
      $("say").innerHTML = sayText;
    };

    root.addEventListener("change", e => { if (e.target.matches('[data-g="wrong"]')) { wrong = e.target.checked; walk = null; draw(); } });
    root.addEventListener("click", e => {
      const b = e.target.closest("button[data-g]");
      if (!b) return;
      const g = b.dataset.g;
      if (g === "case") { key = b.dataset.v; reset(); }
      else if (g === "new") { seed++; reset(); }
      else if (g === "child") { stop(); childStep(); }
      else if (g === "gen") { stop(); generation(); }
      else if (g === "run") {
        if (timer) stop();
        else {
          if (gen >= GENS) reset();
          timer = setInterval(() => { generation(); if (gen >= GENS) stop(); draw(); }, U.reducedMotion() ? 30 : 160);
        }
      }
      draw();
    });
    reset();
    draw();
    return stop;
  };
})();
