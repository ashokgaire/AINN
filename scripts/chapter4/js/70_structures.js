/* §4.3: one set of facts as a semantic net and as frames, and a small ontology with a reasoner. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;

  /* ---------- Semantic net and frames ---------- */
  const NODES = {
    Robot: {at: [300, 50], own: {"moves on": "wheels", "uses the lift": "yes", "max load": "10 kg"}},
    DeliveryRobot: {at: [150, 180], isa: "Robot", own: {"max load": "20 kg"}},
    Drone: {at: [450, 180], isa: "Robot", own: {"moves on": "propellers", "uses the lift": "no"}},
    "Robo-1": {at: [150, 310], isa: "DeliveryRobot", inst: true, own: {battery: "80%"}},
    "Cheel-7": {at: [450, 310], isa: "Drone", inst: true, own: {battery: "40%"}},
  };
  const SLOTS = ["moves on", "uses the lift", "max load", "battery", "range"];
  Sims["k4-frames"] = function (root) {
    let nodes;
    let who = "Cheel-7";
    let slot = "moves on";
    let reach = 0;
    let timer = null;
    const FLIP = {Drone: "moves on", DeliveryRobot: "max load"};
    root.innerHTML = `
      <div class="k4-ask"><span class="c2-seg-label">Ask</span><span class="c2-seg">${["Robo-1", "Cheel-7"].map(n => `<button type="button" data-who="${n}">${n}</button>`).join("")}</span><span class="c2-seg">${SLOTS.map(s => `<button type="button" data-slot="${s}">${s}?</button>`).join("")}</span></div>
      <div class="k4-verdict" data-f="answer" aria-live="polite"></div>
      <div class="c2-cols c2-cols-even">
        <section class="c2-panel"><h4>As a semantic net</h4><svg class="k4-semnet" viewBox="-16 0 668 366" role="img" aria-label="Semantic net of robots" data-f="net"></svg></section>
        <section class="c2-panel"><h4>As frames</h4><div class="k4-frames" data-f="frames"></div></section>
      </div>
      <div class="c2-toolbar"><span class="c2-seg-label">Change the knowledge</span><label class="c2-check k4-big"><input type="checkbox" checked data-own="Drone"> a drone has its own value for “moves on”</label><label class="c2-check k4-big"><input type="checkbox" checked data-own="DeliveryRobot"> a delivery robot has its own value for “max load”</label></div>`;
    const $ = n => U.q(root, `[data-f="${n}"]`);
    const chain = n => (n ? [n, ...chain(nodes[n].isa)] : []);
    const find = () => {
      const path = chain(who);
      if (slot === "range") return {path: path.slice(0, 1), rule: true};
      const i = path.findIndex(n => nodes[n].own[slot] !== undefined);
      return i < 0 ? {path, missing: true} : {path: path.slice(0, i + 1), value: nodes[path[i]].own[slot]};
    };
    const draw = () => {
      const r = find();
      const lit = r.path.slice(0, reach + 1);
      const done = reach >= r.path.length - 1;
      const end = r.path[r.path.length - 1];
      const box = n => {
        const [x, y] = nodes[n].at;
        return `<g class="k4-concept ${nodes[n].inst ? "inst" : ""} ${lit.includes(n) ? "lit" : ""} ${done && n === end && !r.missing ? "found" : ""}" transform="translate(${x} ${y})"><rect x="-76" y="-24" width="152" height="48" rx="${nodes[n].inst ? 6 : 24}"/><text y="6">${n}</text></g>`;
      };
      const links = Object.entries(nodes).filter(([, v]) => v.isa).map(([n, v]) => {
        const [x1, y1] = v.at;
        const [x2, y2] = nodes[v.isa].at;
        const on = lit.includes(n) && lit.includes(v.isa);
        const tilt = x1 === x2 ? 0 : x1 < x2 ? -42 : 42;
        return `<path class="k4-isa ${on ? "lit" : ""}" d="M${x1 + (x2 - x1) * 0.2} ${y1 - 26}L${x2 - (x2 - x1) * 0.2} ${y2 + 30}" marker-end="url(#k4-up${on ? "-on" : ""})"/><text class="k4-link" x="${(x1 + x2) / 2 + (tilt || 58)}" y="${(y1 + y2) / 2 + 4}">${v.inst ? "instance of" : "is a"}</text>`;
      }).join("");
      const SPOT = {Robot: [388, 36, "start"], Drone: [548, 128], DeliveryRobot: [62, 146], "Robo-1": [150, 356], "Cheel-7": [450, 356]};
      const facts = Object.entries(nodes).flatMap(([n, v]) => Object.entries(v.own).map(([s, value], i) => `<g class="k4-value ${done && slot === s && n === end ? "found" : ""}"><text x="${SPOT[n][0]}" y="${SPOT[n][1] + i * 20}"${SPOT[n][2] ? ' style="text-anchor:start"' : ""}><tspan class="rel">${s} → </tspan>${value}</text></g>`)).join("");
      $("net").innerHTML = `<defs><marker id="k4-up" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#7d90a5"/></marker><marker id="k4-up-on" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#b46a08"/></marker></defs>${links}${facts}${Object.keys(nodes).map(box).join("")}`;
      $("frames").innerHTML = chain(who).map(n => `<article class="${lit.includes(n) ? "lit" : ""}"><h5>${n}<span>${nodes[n].isa ? `${nodes[n].inst ? "instance of" : "is a"}: ${nodes[n].isa}` : "top frame"}</span></h5><dl>${Object.entries(nodes[n].own).map(([s, v]) => `<div class="${lit.includes(n) && s === slot ? "found" : ""}"><dt>${s}</dt><dd>${v}${nodes[n].inst ? "" : "<small>default</small>"}</dd></div>`).join("")}${nodes[n].inst ? `<div class="${slot === "range" ? "found" : ""}"><dt>range</dt><dd>if needed: battery × 5 km</dd></div>` : ""}</dl></article>`).join(`<div class="k4-upword">not here? Look one frame up ↑</div>`);
      const battery = parseFloat(nodes[who].own.battery) / 100;
      $("answer").className = `k4-verdict ${!done ? "" : r.missing || (who === "Cheel-7" && r.value === "wheels") ? "error" : "valid"}`;
      $("answer").innerHTML = !done ? `<b>${who}, ${slot}?</b> Not stored at ${r.path[reach]}. Go up the link to ${r.path[reach + 1]}.`
        : r.rule ? `<b>${U.fmt(battery * 5, 1).replace(/\.0$/, "")} km</b> Not stored anywhere. The frame has a small procedure in this slot, and it runs only when somebody asks.`
        : r.missing ? `<b>No value</b> No frame on the way up has this slot.`
        : `<b>${r.value}</b> ${end === who ? `Stored at ${who} itself.` : `Inherited from ${end}. The nearest value wins, so the search stops here.`}${who === "Cheel-7" && slot === "moves on" && r.value === "wheels" ? " <em>Wrong for a drone! The default of Robot is used, because nobody wrote the exception.</em>" : ""}`;
      U.qa(root, "[data-who]").forEach(b => b.classList.toggle("selected", b.dataset.who === who));
      U.qa(root, "[data-slot]").forEach(b => b.classList.toggle("selected", b.dataset.slot === slot));
      if (!done) timer = setTimeout(() => {
        reach += 1;
        draw();
      }, U.reducedMotion() ? 200 : 1000);
    };
    const go = () => {
      clearTimeout(timer);
      reach = 0;
      draw();
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.who) who = b.dataset.who;
      if (b.dataset.slot) slot = b.dataset.slot;
      go();
    });
    root.addEventListener("change", e => {
      const n = e.target.dataset.own;
      if (!n) return;
      const s = FLIP[n];
      if (e.target.checked) nodes[n].own = {...NODES[n].own};
      else delete nodes[n].own[s];
      go();
    });
    nodes = JSON.parse(JSON.stringify(NODES));
    go();
    return () => clearTimeout(timer);
  };

  /* ---------- Ontology ---------- */
  const TRIPLES = [
    {s: "Asha", p: "enrolledIn", o: "AI", on: true},
    {s: "Bibek", p: "teaches", o: "AI", on: true},
    {s: "Bibek", p: "enrolledIn", o: "DataMining", on: false},
    {s: "RobotLab", p: "belongsTo", o: "AI", on: true},
    {s: "AI", p: "enrolledIn", o: "Asha", on: false, odd: true},
    {s: "RobotLab", p: "belongsTo", o: "DataMining", on: false, odd: true},
  ];
  const SUB = {Student: "Person", Teacher: "Person"};
  const PROP = {enrolledIn: ["Student", "Course"], teaches: ["Teacher", "Course"], belongsTo: ["Lab", "Course"]};
  const reason = facts => {
    const types = {};
    const add = (x, c, why) => {
      types[x] = types[x] || {};
      if (!types[x][c]) types[x][c] = why;
    };
    for (const f of facts) {
      add(f.s, PROP[f.p][0], `${f.s} ${f.p} ${f.o}, and only a ${PROP[f.p][0]} can be on the left of ${f.p}`);
      add(f.o, PROP[f.p][1], `${f.s} ${f.p} ${f.o}, and only a ${PROP[f.p][1]} can be on the right of ${f.p}`);
    }
    for (const x of Object.keys(types)) {
      if (types[x].Student && types[x].Teacher) add(x, "TeachingAssistant", "defined as somebody who is a Student and a Teacher");
      for (const c of ["Student", "Teacher"]) if (types[x][c]) add(x, SUB[c], `every ${c} is a Person`);
    }
    const problems = [];
    for (const x of Object.keys(types)) if (types[x].Person && types[x].Course) problems.push(`${x} would be a Person and a Course, but nothing can be both.`);
    const homes = facts.filter(f => f.p === "belongsTo");
    if (homes.length > 1) problems.push(`RobotLab would belong to ${homes.map(h => h.o).join(" and ")}, but a Lab belongs to exactly one Course, and these are two different courses.`);
    return {types, problems};
  };
  const PLACE = {Asha: [95, 70], Bibek: [95, 250], AI: [365, 70], DataMining: [365, 250], RobotLab: [604, 160]};
  Sims["k4-ontology"] = function (root) {
    const facts = TRIPLES.map(t => ({...t}));
    let thinking = true;
    let ask = "Person";
    root.innerHTML = `
      <div class="k4-onto-cols">
        <section><h4>Axioms: what the words mean</h4><ul class="k4-axioms"><li>Every <b>Student</b> is a <b>Person</b>. Every <b>Teacher</b> is a <b>Person</b>.</li><li>Nothing is both a <b>Person</b> and a <b>Course</b>.</li><li><b>enrolledIn</b> goes from a Student to a Course.</li><li><b>teaches</b> goes from a Teacher to a Course.</li><li>A <b>Lab</b> belongsTo exactly one <b>Course</b>.</li><li>A <b>TeachingAssistant</b> is a Student and a Teacher.</li></ul>
          <h4>Data: click to add or remove</h4><div class="k4-triples">${facts.map((f, i) => `<button type="button" data-t="${i}">${f.s} <i>${f.p}</i> ${f.o}${f.odd ? " <small>mistake?</small>" : ""}</button>`).join("")}</div></section>
        <section><div class="c2-toolbar"><label class="c2-check k4-big"><input type="checkbox" checked data-o="think"> Reasoner on</label><span class="c2-seg-label">Find every</span><span class="c2-seg">${["Person", "Course", "TeachingAssistant"].map(c => `<button type="button" data-ask="${c}">${c}</button>`).join("")}</span></div>
          <svg class="k4-onto" viewBox="0 0 684 356" role="img" aria-label="Graph of the data" data-o="svg"></svg>
          <div class="k4-verdict" data-o="answer" aria-live="polite"></div><div class="k4-inferred" data-o="why"></div></section>
      </div>`;
    const $ = n => U.q(root, `[data-o="${n}"]`);
    const draw = () => {
      const active = facts.filter(f => f.on);
      const full = reason(active);
      const {types, problems} = thinking ? full : {types: {}, problems: []};
      const found = Object.keys(types).filter(x => types[x][ask]);
      const alive = new Set(active.flatMap(f => [f.s, f.o]));
      const edges = active.map(f => {
        const [x1, y1] = PLACE[f.s];
        const [x2, y2] = PLACE[f.o];
        const back = f.s === "AI";
        const len = Math.hypot(x2 - x1, y2 - y1);
        const ux = (x2 - x1) / len;
        const uy = (y2 - y1) / len;
        const trim = (r, a) => Math.min(r / Math.max(Math.abs(ux), 1e-6), a / Math.max(Math.abs(uy), 1e-6));
        const t = trim(74, 28);
        const shift = back ? 16 : active.some(g => g.s === f.o && g.o === f.s) ? -14 : 0;
        const a = [x1 + ux * t, y1 + uy * t + shift];
        const b = [x2 - ux * (t + 6), y2 - uy * (t + 6) + shift];
        const mid = f.s === "Bibek" && f.o === "AI" ? 0.36 : 0.5;
        const up = ux >= 0 ? [uy, -ux] : [-uy, ux];
        const off = back ? -19 : 11 + Math.abs(up[0]) * 40;
        return `<path class="k4-edge ${f.odd ? "odd" : ""}" d="M${a}L${b}" marker-end="url(#k4-e)"/><text class="k4-rel" x="${a[0] + (b[0] - a[0]) * mid + up[0] * off}" y="${a[1] + (b[1] - a[1]) * mid + up[1] * off + (back ? 5 : 3)}">${f.p}</text>`;
      }).join("");
      const boxes = [...alive].map(x => {
        const [a, b] = PLACE[x];
        const t = Object.keys(types[x] || {});
        const clash = types[x] && types[x].Person && types[x].Course;
        return `<g class="k4-thing ${found.includes(x) ? "hit" : ""} ${clash ? "clash" : ""}" transform="translate(${a} ${b})"><rect x="-70" y="-24" width="140" height="48" rx="8"/><text y="6">${x}</text>${t.map((c, i) => `<text class="type" y="${44 + i * 18}">${c}</text>`).join("")}</g>`;
      }).join("");
      $("svg").innerHTML = `<defs><marker id="k4-e" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#5b7088"/></marker></defs>${edges}${boxes}`;
      U.qa(root, "[data-t]").forEach((b, i) => {
        b.classList.toggle("selected", facts[i].on);
        b.setAttribute("aria-pressed", facts[i].on);
      });
      U.qa(root, "[data-ask]").forEach(b => b.classList.toggle("selected", b.dataset.ask === ask));
      $("answer").className = `k4-verdict ${problems.length ? "unsatisfiable" : found.length ? "valid" : "error"}`;
      $("answer").innerHTML = problems.length ? `<b>Inconsistent</b> ${problems.join(" ")}`
        : found.length ? `<b>${found.join(", ")}</b> Nobody wrote “is a ${ask}” in the data. The reasoner inferred it.`
        : thinking ? `<b>No result</b> Nothing in the data makes anybody a ${ask}.`
        : `<b>No result</b> The word ${ask} does not occur in the data. Without the axioms, the computer sees only names and arrows.`;
      $("why").innerHTML = found.length && !problems.length ? `<ul>${found.map(x => `<li><b>${x} is a ${ask}</b>: ${["Person", "TeachingAssistant"].includes(ask) ? Object.entries(types[x]).filter(([c]) => c !== ask && c !== "TeachingAssistant" && c !== "Person").map(([, w]) => w).concat(types[x][ask]).join("; ") : types[x][ask]}.</li>`).join("")}</ul>` : "";
    };
    root.addEventListener("click", e => {
      const t = e.target.closest("[data-t]");
      const a = e.target.closest("[data-ask]");
      if (t) facts[Number(t.dataset.t)].on = !facts[Number(t.dataset.t)].on;
      else if (a) ask = a.dataset.ask;
      else return;
      draw();
    });
    $("think").addEventListener("change", e => {
      thinking = e.target.checked;
      draw();
    });
    draw();
    return () => {};
  };
})();
