/* §4.2: a thousand days for Bayes' rule, and a small Bayesian network that answers questions. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch4Logic;
  const pct = (v, d = 1) => (v < 1 && v > 0.9995 ? "> 99.9%" : v > 0 && v < 0.0005 ? "< 0.1%" : `${U.fmt(v * 100, d).replace(/\.0$/, "")}%`);

  /* ---------- One thousand days ---------- */
  Sims["k4-bayes"] = function (root) {
    const COLS = 40;
    let prior;
    let hit;
    let alarm;
    let only;
    let story;
    root.innerHTML = `
      <div class="k4-bayes-cols">
        <section><div class="k4-days"><svg viewBox="0 0 ${COLS * 14} 356" role="img" data-b="svg" aria-label="One thousand days"></svg></div>
          <div class="k4-keys"><span><i class="rp"></i>rain, signal</span><span><i class="rn"></i>rain, no signal</span><span><i class="dp"></i>dry, false alarm</span><span><i class="dn"></i>dry, no signal</span></div></section>
        <section class="c2-stack">
          <div>${[["prior", "P(Rain): belief before", 1, 99], ["hit", "P(Signal | Rain): hits", 0, 100], ["alarm", "P(Signal | Dry): false alarms", 0, 100]].map(([id, label, a, b]) => `<label class="c2-slider k4-big">${label}<input type="range" min="${a}" max="${b}" data-b="${id}"><output data-b="${id}-out"></output></label>`).join("")}</div>
          <div class="c2-toolbar"><button type="button" class="button-primary" data-b="filter"></button><button type="button" data-b="second">A second sensor also gives a signal</button><button type="button" data-b="reset">Start again</button></div>
          <div class="k4-fraction" data-b="fraction" aria-live="polite"></div>
          <div class="k4-story" data-b="story"></div>
          <div class="c2-toolbar"><span class="c2-seg-label">Try</span><button type="button" data-set="1,90,10">dry month</button><button type="button" data-set="50,90,10">monsoon</button><button type="button" data-set="20,90,1">fewer false alarms</button><button type="button" data-set="20,50,50">useless sensor</button></div>
        </section>
      </div>`;
    const $ = n => U.q(root, `[data-b="${n}"]`);
    const svg = $("svg");
    const dots = Array.from({length: 1000}, () => U.svg("rect", {width: 11, height: 11, rx: 2.5}, svg));
    const label = U.svg("text", {class: "k4-days-label"}, svg);
    const draw = () => {
      const r = L.bayes(prior, hit, alarm);
      const rain = Math.round(prior * 1000);
      const rp = Math.round(rain * hit);
      const dp = Math.round((1000 - rain) * alarm);
      const groups = [["rp", rp], ["rn", rain - rp], ["dp", dp], ["dn", 1000 - rain - dp]];
      const signals = rp + dp;
      let i = 0;
      let place = 0;
      for (const [name, n] of groups)
        for (let c = 0; c < n; c += 1, i += 1) {
          const keep = name === "rp" || name === "dp";
          const slot = only && keep ? place++ : i;
          dots[i].setAttribute("class", `k4-day ${name}${only && !keep ? " out" : ""}`);
          dots[i].style.transform = `translate(${(slot % COLS) * 14 + 1}px, ${Math.floor(slot / COLS) * 14 + 1}px)`;
        }
      label.textContent = only ? `${signals} days with a signal. On ${rp} of them it rains.` : "";
      label.setAttribute("x", 2);
      label.setAttribute("y", Math.min(350, Math.ceil(signals / COLS) * 14 + 26));
      for (const [id, v] of [["prior", prior], ["hit", hit], ["alarm", alarm]]) {
        $(id).value = v * 100;
        $(`${id}-out`).textContent = pct(v);
      }
      $("filter").textContent = only ? "Show all 1000 days" : "Keep only the days with a signal";
      $("second").disabled = !only;
      $("fraction").innerHTML = only
        ? `<span>P(Rain | Signal) =</span><span class="k4-frac"><i class="rp">rain, signal: ${U.fmt(r.joint, 3)}</i><i>all signals: ${U.fmt(r.joint, 3)} + ${U.fmt(r.other, 3)}</i></span><b>${Number.isFinite(r.posterior) ? pct(r.posterior) : "not defined"}</b>`
        : `<span>The sensor gives a signal. How likely is rain? Write down your guess, then keep only the days with a signal.</span>`;
      const line = [...story, ...(only && Number.isFinite(r.posterior) ? [r.posterior] : [])];
      $("story").innerHTML = line.map((v, k) => `<div><span>${k === 0 ? "before" : `after signal ${k}`}</span><i><em style="width:${v * 100}%"></em></i><b>${pct(v)}</b></div>`).join("");
    };
    const set = (a, b, c) => {
      [prior, hit, alarm] = [a, b, c];
      only = false;
      story = [prior];
      draw();
    };
    for (const id of ["prior", "hit", "alarm"])
      $(id).addEventListener("input", e => {
        const v = Number(e.target.value) / 100;
        if (id === "prior") prior = v;
        else if (id === "hit") hit = v;
        else alarm = v;
        story = [prior];
        draw();
      });
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.set) set(...b.dataset.set.split(",").map(v => Number(v) / 100));
      else if (b.dataset.b === "filter") {
        only = !only;
        draw();
      } else if (b.dataset.b === "second") {
        const r = L.bayes(prior, hit, alarm).posterior;
        if (!Number.isFinite(r) || story.length > 4) return;
        prior = r;
        story.push(r);
        draw();
      } else if (b.dataset.b === "reset") set(0.2, 0.9, 0.1);
    });
    set(0.2, 0.9, 0.1);
    return () => {};
  };

  /* ---------- Bayesian network ---------- */
  const AT = {rain: [150, 78], sprinkler: [440, 78], sensor: [95, 282], wet: [340, 282]};
  const ART = {
    rain: `<path d="M-16 -2a8 8 0 0 1 9-9a11 11 0 0 1 20 3a7 7 0 0 1-2 13H-10a6 6 0 0 1-6-7Z" fill="#5a6d82"/><path d="M-9 9l-3 8M0 9l-3 8M9 9l-3 8" stroke="#2f6fab" stroke-width="3" stroke-linecap="round"/>`,
    sprinkler: `<path d="M-3 14h6V0h-6ZM-12 14h24v4h-24Z" fill="#5a6d82"/><path d="M-4 -3Q-12 -14 -19 -6M0 -5V-17M4 -3Q12 -14 19 -6" stroke="#4f9bd0" stroke-width="3" fill="none" stroke-linecap="round" stroke-dasharray="4 5"/>`,
    sensor: `<rect x="-11" y="-6" width="22" height="22" rx="4" fill="#5a6d82"/><circle cy="5" r="5" fill="#f4b740"/><path d="M-10 -11a14 14 0 0 1 20 0M-5 -8a7 7 0 0 1 10 0" stroke="#0b858c" stroke-width="3" fill="none" stroke-linecap="round"/>`,
    wet: `<ellipse cy="10" rx="20" ry="7" fill="#4f9bd0"/><path d="M0 -17Q10 -4 0 1Q-10 -4 0 -17Z" fill="#4f9bd0"/>`,
  };
  const TOUR = [
    {name: "1 No evidence", e: {}, say: "Before we look at anything, the network gives the general beliefs."},
    {name: "2 The ground is wet", e: {wet: true}, say: "Evidence about an effect. Both possible causes become more likely."},
    {name: "3 … and the sprinkler was on", e: {wet: true, sprinkler: true}, say: "The sprinkler explains the water, so rain becomes less likely again. This is called explaining away."},
    {name: "4 Only the sprinkler", e: {sprinkler: true}, say: "Without the wet ground, the sprinkler says nothing about rain. The two causes are independent."},
    {name: "5 Rain is known, then the sensor", e: {rain: true, sensor: true}, say: "When we know that it rains, the sensor changes nothing about the ground. Remove the sensor and compare."},
  ];
  Sims["k4-network"] = function (root) {
    const net = JSON.parse(JSON.stringify(L.NET));
    let evidence = {};
    let chosen = "wet";
    let before = null;
    let now = L.netQuery(net, evidence);
    let say = TOUR[0].say;
    const ids = Object.keys(net);
    root.innerHTML = `
      <div class="c2-toolbar">${TOUR.map((t, i) => `<button type="button" data-tour="${i}">${t.name}</button>`).join("")}</div>
      <div class="k4-net-cols">
        <div class="k4-netbox"><svg viewBox="0 0 560 366" role="group" aria-label="Bayesian network" data-n="svg"></svg></div>
        <section class="c2-stack"><p class="k4-say" data-n="say" aria-live="polite"></p><div class="c2-panel" data-n="cpt"></div>
          <p class="c2-small">Click a node to change the evidence: not observed, true, false. The thin line shows the belief before your last change.</p></section>
      </div>`;
    const $ = n => U.q(root, `[data-n="${n}"]`);
    const draw = (sliding = false) => {
      const arrow = (a, b) => {
        const [x1, y1] = AT[a];
        const [x2, y2] = AT[b];
        const ux = x2 - x1;
        const uy = y2 - y1;
        const trim = (w, h) => Math.min(w / Math.max(Math.abs(ux), 1e-6), h / Math.abs(uy));
        const [a1, a2] = [x1 + ux * trim(90, 54), y1 + uy * trim(90, 54)];
        const [b1, b2] = [x2 - ux * trim(94, 58), y2 - uy * trim(94, 58)];
        return `<path class="k4-arrow" d="M${a1} ${a2}L${b1} ${b2}" marker-end="url(#k4-head)"/>`;
      };
      const node = id => {
        const [x, y] = AT[id];
        const p = now.p[id];
        const seen = evidence[id];
        const w = 176;
        const old = before && seen === undefined && Number.isFinite(before.p[id]) && Math.abs(before.p[id] - p) > 0.0005 ? before.p[id] : null;
        return `<g class="k4-belief ${seen === undefined ? "" : seen ? "is-true" : "is-false"} ${chosen === id ? "chosen" : ""}" data-node="${id}" tabindex="0" role="button" aria-label="${net[id].name}: ${seen === undefined ? `probability ${pct(p)}` : `observed ${seen}`}" transform="translate(${x} ${y})">
          <rect class="box" x="${-w / 2}" y="-50" width="${w}" height="100" rx="14"/><g transform="translate(${-w / 2 + 28} -20)">${ART[id]}</g>
          <text class="name" x="${-w / 2 + 54}" y="-19">${net[id].name}</text>
          <text class="value" x="${-w / 2 + 54}" y="7">${seen === undefined ? (Number.isFinite(p) ? pct(p) : "impossible") : seen ? "true" : "false"}</text><text class="seen" x="${w / 2 - 10}" y="7">${seen === undefined ? "" : "observed"}</text>
          <rect class="track" x="${-w / 2 + 12}" y="22" width="${w - 24}" height="14" rx="7"/><rect class="fill" x="${-w / 2 + 12}" y="22" width="${Math.max(0, (Number.isFinite(p) ? p : 0) * (w - 24))}" height="14" rx="7"/>
          ${old === null ? "" : `<path class="ghost" d="M${-w / 2 + 12 + old * (w - 24)} 18v22"/>`}</g>`;
      };
      $("svg").innerHTML = `<defs><marker id="k4-head" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10Z" fill="#5b7088"/></marker></defs>${arrow("rain", "sensor")}${arrow("rain", "wet")}${arrow("sprinkler", "wet")}${ids.map(node).join("")}`;
      $("say").innerHTML = now.evidence ? say : "This evidence has probability zero in the network. Change a table or remove evidence.";
      if (sliding) return;
      const n = net[chosen];
      const rows = Object.keys(n.table);
      $("cpt").innerHTML = `<h4>Table of ${n.name}${n.parents.length ? ` given ${n.parents.map(p => net[p].name).join(" and ")}` : ""}</h4>${rows.map(k => `<label class="c2-slider k4-big"><span>P(${n.name}${k ? ` | ${k.split("").map((v, i) => `${v === "T" ? "" : "no "}${net[n.parents[i]].name.toLowerCase()}`).join(", ")}` : ""})</span><input type="range" min="0" max="100" value="${Math.round(n.table[k] * 100)}" data-row="${k}"><output>${pct(n.table[k])}</output></label>`).join("")}`;
      U.qa(root, "[data-tour]").forEach((b, i) => {
        const e = TOUR[i].e;
        b.classList.toggle("selected", ids.every(id => e[id] === evidence[id]));
      });
    };
    const update = next => {
      before = now;
      evidence = next;
      now = L.netQuery(net, evidence);
      draw();
    };
    const cycle = id => {
      const next = {...evidence};
      if (next[id] === undefined) next[id] = true;
      else if (next[id]) next[id] = false;
      else delete next[id];
      chosen = id;
      const list = Object.entries(next).map(([k, v]) => `${v ? "" : "no "}${net[k].name.toLowerCase()}`);
      say = list.length ? `Evidence: ${list.join(", ")}. Which beliefs moved, and why?` : TOUR[0].say;
      update(next);
      U.q(root, `[data-node="${id}"]`).focus();
    };
    root.addEventListener("click", e => {
      const t = e.target.closest("[data-tour]");
      const n = e.target.closest("[data-node]");
      if (t) {
        const s = TOUR[Number(t.dataset.tour)];
        say = s.say;
        update({...s.e});
      } else if (n) cycle(n.dataset.node);
    });
    root.addEventListener("keydown", e => {
      const n = e.target.closest("[data-node]");
      if (!n || (e.key !== "Enter" && e.key !== " ")) return;
      e.preventDefault();
      cycle(n.dataset.node);
    });
    root.addEventListener("input", e => {
      const k = e.target.dataset.row;
      if (k === undefined) return;
      net[chosen].table[k] = Number(e.target.value) / 100;
      now = L.netQuery(net, evidence);
      before = null;
      e.target.nextElementSibling.textContent = pct(net[chosen].table[k]);
      draw(true);
    });
    draw();
    return () => {};
  };
})();
