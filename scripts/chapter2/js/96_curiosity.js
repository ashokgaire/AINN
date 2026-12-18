/* Explore or exploit (2.5): four robots with different curiosity look for the street corner that sells the most momo.
   The class can play in the top row. Every robot keeps one average per corner and corrects it after each evening. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const TRUE = [3, 4, 5, 6, 8]; // plates per evening, shuffled for every town
  const SPREAD = 2.2;
  const CORNER = ["A", "B", "C", "D", "E"];
  const ROWS = [
    {key: "class", name: "Your class", about: "click a corner to play"},
    {key: "never", name: "Never curious", about: "always its best corner so far", eps: () => 0},
    {key: "little", name: "A little curious", about: "10% of the evenings", eps: () => 0.1},
    {key: "always", name: "Always curious", about: "a random corner every evening", eps: () => 1},
    {key: "fade", name: "Curious first, then less", about: "calms down every evening", eps: t => Math.min(1, 6 / (t + 1))},
  ];
  const STEPS = ["Toss a coin", "Go to a corner", "Count the plates", "Correct the average"];
  const AMBER = "#f3a712", TEAL = "#58d5c9";
  const FIRST = 244; // a typical town to start with: the robots end in the same order as on average over many towns
  const one = v => U.fmt(v, 1);

  Ch2.curiosity = function (root) {
    const calm = U.reducedMotion();
    root.classList.add("rl", "ls", "cu");
    root.innerHTML = `
      <div class="rl-bar">
        <button type="button" class="button-primary" data-r="next">Next evening</button>
        <button type="button" data-r="play">Play</button>
        <button type="button" data-r="many">30 evenings</button>
        <button type="button" data-r="lift" aria-pressed="false">Lift the covers</button>
        <button type="button" data-r="town">New town</button>
        <span class="ls-round" data-r="round"></span>
      </div>
      <div class="cu-stage"><svg role="img" aria-label="Five street corners across the top. Below, one row for the class and four rows for robots. The bar in each cell is the average that this robot has seen at that corner."></svg></div>
      <div class="cu-follow"><label>Follow <select data-r="who" aria-label="Robot to follow">${ROWS.slice(1).map(r => `<option value="${r.key}" ${r.key === "little" ? "selected" : ""}>${r.name}</option>`).join("")}</select></label></div>
      <ol class="cu-steps">${STEPS.map((s, i) => `<li data-k="${i}"><b>${s}</b><span></span></li>`).join("")}</ol>
      <p class="rl-status" role="status" data-r="status"></p>`;
    const $ = n => root.querySelector(`[data-r="${n}"]`);
    const svg = root.querySelector(".cu-stage svg");
    let town = FIRST, truth, rand, evening, agents, lifted = false, timer = 0, left = 0, jobs = [], narrow = null, geo, pending = null;
    const gauss = () => Math.sqrt(-2 * Math.log(1 - rand())) * Math.cos(6.283185 * rand());

    /* ---------- the picture ---------- */
    const layout = () => {
      narrow = root.clientWidth < 700;
      geo = narrow
        ? {w: 360, label: 0, cell: 72, head: 100, row: 92, top: 34, bar: 13, robot: 0.4, unit: 3.6}
        : {w: 980, label: 222, cell: 122, head: 92, row: 66, top: 0, bar: 24, robot: 0.56, unit: 5};
      geo.h = geo.head + geo.row * ROWS.length + 4;
    };
    const cellX = c => geo.label + c * geo.cell;
    const rowY = i => geo.head + i * geo.row;
    const base = i => rowY(i) + geo.row - 9;
    const robotX = c => (c < 0 ? (narrow ? geo.w - 62 : geo.label - 16) : cellX(c) + geo.cell - (narrow ? 17 : 24));
    const stall = c => `
      <g class="cu-stall" data-corner="${c}" transform="translate(${cellX(c) + geo.cell / 2} 0)" tabindex="0" role="button" aria-label="Corner ${CORNER[c]}: send your class here">
        <rect x="${-geo.cell / 2 + 2}" y="0" width="${geo.cell - 4}" height="${geo.head - 6}" rx="10" class="cu-hit"/>
        <g transform="${narrow ? "translate(0 18) scale(.78)" : ""}"><path d="M-34 72h68v10h-68z" fill="#a8784c"/><path d="M-30 26v48M30 26v48" stroke="#8a6239" stroke-width="3.5"/>
        ${[-36, -18, 0, 18].map((x, i) => `<path d="M${x} 10h18v15a9 8 0 0 1 -18 0z" fill="${i % 2 ? "#fff" : "#c93a2b"}" stroke="#a52d20" stroke-width=".8"/>`).join("")}
        <g class="cu-real"><text y="59" text-anchor="middle"></text></g>
        <g class="cu-cover"><path d="M-21 68a21 21 0 0 1 42 0z" fill="#c9d2df"/><path d="M-14 62a15 15 0 0 1 9 -11" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/><circle cy="45" r="3.6" fill="#8b9bb4"/><path d="M-25 68h50v4h-50z" fill="#8b9bb4"/></g></g>
        <text x="${narrow ? 0 : -52}" y="${narrow ? 19 : 24}" class="cu-letter" text-anchor="middle">${CORNER[c]}</text>
      </g>`;
    const build = () => {
      layout();
      svg.setAttribute("viewBox", `0 0 ${geo.w} ${geo.h}`);
      svg.innerHTML = CORNER.map((_, c) => stall(c)).join("") + ROWS.map((r, i) => `
        <g data-row="${r.key}" class="cu-row">
          <path d="M0 ${rowY(i)}H${geo.w}" class="cu-line"/>
          <text x="${narrow ? 2 : 0}" y="${rowY(i) + (narrow ? 20 : 27)}" class="cu-name">${r.name}</text>
          ${narrow ? "" : `<text x="0" y="${rowY(i) + 46}" class="cu-about">${r.about}</text>`}
          ${CORNER.map((_, c) => `
            <rect class="ls-value" data-b="${c}" x="${cellX(c) + (narrow ? 3 : 10)}" width="${geo.bar}" rx="3" y="${base(i)}" height="0"/>
            <path class="cu-truth" data-m="${c}" d=""/>
            <text data-v="${c}" x="${cellX(c) + (narrow ? 23 : 46)}" y="${base(i) - 22}" class="cu-avg">?</text><text data-n="${c}" x="${cellX(c) + (narrow ? 23 : 46)}" y="${base(i) - 6}" class="cu-visits"></text>`).join("")}
          <path d="M${geo.label} ${base(i) + 1}H${geo.label + 5 * geo.cell}" class="cu-ground"/>
          <text data-score x="${geo.w - (narrow ? 2 : 4)}" y="${rowY(i) + (narrow ? 21 : 36)}" text-anchor="end" class="cu-score">–</text>${narrow ? "" : `<text x="${geo.w - 4}" y="${rowY(i) + 53}" text-anchor="end" class="cu-about">plates per evening</text>`}
          <g class="cu-who ls-robot"><g transform="scale(${geo.robot})">${r.key === "class" ? U.guestSprite(1) : U.waiterSprite({tray: false, eye: TEAL})}</g><g class="cu-pop"></g></g>
        </g>`).join("");
      U.qa(svg, ".cu-stall").forEach(s => {
        const go = () => choose(Number(s.dataset.corner));
        s.addEventListener("click", go);
        s.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); e.stopPropagation(); go(); } });
      });
      paint();
    };
    const row = key => svg.querySelector(`[data-row="${key}"]`);
    const paintRow = i => {
      const r = ROWS[i], a = agents[r.key], g = row(r.key);
      const best = Math.max(...a.q);
      for (let c = 0; c < 5; c += 1) {
        const h = Math.min(narrow ? 46 : 55, a.q[c] * geo.unit);
        const bar = g.querySelector(`[data-b="${c}"]`);
        bar.style.y = `${base(i) - h}px`;
        bar.style.height = `${h}px`;
        bar.classList.toggle("top", a.n[c] > 0 && a.q[c] === best);
        g.querySelector(`[data-v="${c}"]`).textContent = a.n[c] ? one(a.q[c]) : "?";
        g.querySelector(`[data-n="${c}"]`).textContent = a.n[c] ? `${a.n[c]}×` : "";
        const x = cellX(c) + (narrow ? 0 : 5);
        g.querySelector(`[data-m="${c}"]`).setAttribute("d", lifted ? `M${x} ${base(i) - truth[c] * geo.unit}h${geo.bar + (narrow ? 6 : 10)}` : "");
      }
      const played = a.n.reduce((x, y) => x + y, 0);
      g.querySelector("[data-score]").textContent = played ? one(a.total / played) : "–";
      g.querySelector(".cu-who").style.transform = `translate(${robotX(a.at)}px,${base(i) - 1}px)`;
      g.classList.toggle("idle", a.at < 0);
    };
    const paint = () => {
      ROWS.forEach((_, i) => paintRow(i));
      U.qa(svg, ".cu-stall").forEach((s, c) => {
        s.classList.toggle("lifted", lifted);
        s.classList.toggle("best", lifted && truth[c] === 8);
        s.querySelector(".cu-real text").textContent = truth[c];
      });
      $("round").textContent = evening ? `Evening ${evening}` : "Before the first evening";
    };

    /* ---------- one evening ---------- */
    const decide = picked => {
      evening += 1;
      const sale = truth.map(m => Math.max(0, Math.round(m + SPREAD * gauss())));
      return ROWS.map(r => {
        const a = agents[r.key];
        if (r.key === "class" && picked === null) return null;
        let c = picked, curious = false;
        if (r.eps) {
          const top = Math.max(...a.q);
          const equal = [0, 1, 2, 3, 4].filter(i => a.q[i] === top);
          curious = rand() < r.eps(evening - 1);
          c = curious ? Math.floor(rand() * 5) : equal[Math.floor(rand() * equal.length)];
        }
        return {r, a, c, curious, sold: sale[c], blind: !curious && r.eps && Math.max(...a.q) === 0, chance: r.eps ? r.eps(evening - 1) : 0};
      });
    };
    const learn = d => {
      const before = d.a.q[d.c];
      d.a.n[d.c] += 1;
      d.a.total += d.sold;
      d.a.q[d.c] += (d.sold - before) / d.a.n[d.c];
      d.a.at = d.c;
      d.before = before;
    };
    const eyes = d => { const e = row(d.r.key).querySelector(".w-eyes"); if (e) e.setAttribute("fill", d.curious ? AMBER : TEAL); };
    const pop = d => { row(d.r.key).querySelector(".cu-pop").innerHTML = `<text y="${narrow ? -26 : -35}" text-anchor="middle" class="cu-sold">+${d.sold}</text>`; };
    const tell = (k, d) => {
      const text = [
        () => d.curious ? `${Math.round(d.chance * 100)}% chance, and it is <b>curious</b> today` : d.blind ? "it knows nothing yet, so any corner will do" : `it uses what it knows`,
        () => d.curious ? `a random one: <b>${CORNER[d.c]}</b>` : d.blind ? `the first one: <b>${CORNER[d.c]}</b>` : `its best so far: <b>${CORNER[d.c]}</b>`,
        () => `it sold <b>${d.sold}</b>`,
        () => `corner ${CORNER[d.c]}: ${d.a.n[d.c] > 1 ? `${one(d.before)} → ` : ""}<b>${one(d.a.q[d.c])}</b>`,
      ][k]();
      U.qa(root, ".cu-steps li").forEach((li, i) => {
        li.classList.toggle("now", i === k);
        if (i > k) li.querySelector("span").innerHTML = "";
      });
      root.querySelector(`.cu-steps li[data-k="${k}"] span`).innerHTML = text;
    };
    const comment = () => {
      const scores = ROWS.slice(1).map(r => ({r, v: agents[r.key].total / evening})).sort((a, b) => b.v - a.v);
      const n = agents.never;
      const home = n.n.indexOf(Math.max(...n.n));
      if (evening === 1) $("status").innerHTML = "Each robot has seen one corner. For the robot that is never curious, this corner is already the best one it knows.";
      else if (evening >= 10 && evening % 10 === 0) {
        $("status").innerHTML = `<b>After ${evening} evenings “${scores[0].r.name}” sells the most.</b> “Never curious” spent ${n.n[home]} of them at corner ${CORNER[home]}${lifted ? (truth[home] === 8 ? ". This time it was lucky: that is the best corner." : `, which sells only ${truth[home]} on average. It never found out.`) : " and knows little about the others."}`;
      }
    };
    const clear = () => { jobs.forEach(clearTimeout); jobs = []; pending = null; };
    const run = (picked, slow) => {
      clear();
      const list = decide(picked).filter(Boolean);
      const me = list.find(d => d.r.key === $("who").value);
      U.qa(svg, ".cu-pop").forEach(p => { p.innerHTML = ""; });
      $("round").textContent = `Evening ${evening}`;
      if (!slow || calm) {
        list.forEach(d => { learn(d); eyes(d); pop(d); });
        for (let k = 0; k < 4; k += 1) tell(k, me);
        paint();
        comment();
        return;
      }
      pending = list;
      list.forEach(eyes);
      tell(0, me);
      const at = (ms, f) => jobs.push(setTimeout(f, ms));
      at(slow * 0.24, () => { list.forEach(d => { row(d.r.key).classList.remove("idle"); row(d.r.key).querySelector(".cu-who").style.transform = `translate(${robotX(d.c)}px,${base(ROWS.indexOf(d.r)) - 1}px)`; }); tell(1, me); });
      at(slow * 0.52, () => { list.forEach(pop); tell(2, me); });
      at(slow * 0.76, () => { pending = null; list.forEach(learn); tell(3, me); paint(); comment(); });
    };
    /* A click during an evening finishes that evening first, so no evening is lost. */
    const finish = () => { if (!pending) return; const list = pending; clear(); list.forEach(learn); paint(); };
    const halt = () => { clearTimeout(timer); timer = 0; left = 0; root.classList.remove("ls-fast"); $("play").textContent = "Play"; };
    const choose = c => { halt(); finish(); run(c, 1900); };
    const loop = (ms, slow) => {
      run(null, slow);
      if (left > 0) { left -= 1; if (!left) { timer = setTimeout(halt, 80); return; } }
      timer = setTimeout(() => loop(ms, slow), ms);
    };
    const reset = () => {
      halt();
      clear();
      rand = U.rng(town);
      truth = TRUE.slice();
      for (let i = 4; i > 0; i -= 1) { const j = Math.floor(rand() * (i + 1)); [truth[i], truth[j]] = [truth[j], truth[i]]; }
      evening = 0;
      agents = Object.fromEntries(ROWS.map(r => [r.key, {q: [0, 0, 0, 0, 0], n: [0, 0, 0, 0, 0], total: 0, at: -1}]));
      lifted = false;
      $("lift").textContent = "Lift the covers";
      $("lift").setAttribute("aria-pressed", "false");
      U.qa(root, ".cu-steps li").forEach(li => { li.classList.remove("now"); li.querySelector("span").innerHTML = ""; });
      $("status").innerHTML = "One corner sells 8 plates on an average evening, the others sell fewer. <b>Click a corner to play for your class.</b> The four robots choose at the same time.";
    };
    $("next").addEventListener("click", () => { halt(); finish(); run(null, 1900); });
    $("play").addEventListener("click", () => { if (timer && !left) { halt(); return; } halt(); finish(); $("play").textContent = "Pause"; loop(2300, 1900); });
    $("many").addEventListener("click", () => { halt(); finish(); left = 30; root.classList.add("ls-fast"); loop(calm ? 0 : 75, 0); });
    $("lift").addEventListener("click", () => {
      lifted = !lifted;
      $("lift").textContent = lifted ? "Cover them again" : "Lift the covers";
      $("lift").setAttribute("aria-pressed", String(lifted));
      paint();
      if (lifted) $("status").innerHTML = `The best corner is <b>${CORNER[truth.indexOf(8)]}</b>. The short lines show the true averages. A robot knows a corner well only if it went there often.`;
    });
    $("town").addEventListener("click", () => { town += 1; reset(); paint(); });
    reset();
    build();
    const watch = new ResizeObserver(() => { if ((root.clientWidth < 700) !== narrow) build(); });
    watch.observe(root);
    root.cu = {run: n => { for (let i = 0; i < n; i += 1) run(null, 0); }, state: () => ({truth, evening, agents}), town: t => { town = t; reset(); paint(); }};
    return () => { halt(); clear(); watch.disconnect(); };
  };
})();
