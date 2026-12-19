/* Chapter 5 interactive simulations for DocByte (NCIT Laptop Help-Desk Expert System).
   Runs 100% offline in the browser using window.Ch2Sims.util. */
(function () {
  "use strict";
  const Sims = (window.Ch2Sims = window.Ch2Sims || {});
  const U = Sims.util;

  /* -----------------------------------------------------------------------
     Shared Laptop Help-Desk Knowledge Base (aligned with ch5_lab1_tools.py)
     ----------------------------------------------------------------------- */
  const KB_RULES = [
    {id: "R1", if: ["no_power", "charger_plugged"], then: "dead_adapter", prio: 2, why: "Power is connected, yet the laptop shows no sign of life."},
    {id: "R2", if: ["dead_adapter"], then: "replace_charger", prio: 1, why: "A faulty adapter prevents power from reaching the battery."},
    {id: "R3", if: ["fan_spins", "black_screen"], then: "display_fault", prio: 2, why: "The fan confirms the CPU has power; only the display pipeline is dark."},
    {id: "R4", if: ["display_fault", "external_ok"], then: "replace_screen_cable", prio: 3, why: "External monitor works, so the GPU is fine and the internal screen/cable failed."},
    {id: "R5", if: ["display_fault", "external_blank"], then: "gpu_fault", prio: 3, why: "Neither internal nor external screen shows output — likely GPU/motherboard."},
    {id: "R6", if: ["boots", "slow", "disk_full"], then: "storage_bottleneck", prio: 2, why: "Full SSD/HDD leaves no room for OS swap and temp files."},
    {id: "R7", if: ["boots", "high_cpu", "recent_update"], then: "update_loop", prio: 3, why: "A post-update background task is pegging the CPU."},
    {id: "R8", if: ["storage_bottleneck", "update_loop"], then: "clean_disk_and_rollback", prio: 4, why: "Combined disk exhaustion and stuck update require freeing space first, then rolling back."},
    {id: "R9", if: ["storage_bottleneck"], then: "clean_disk", prio: 1, why: "Free at least 15% disk space to restore speed."},
  ];

  const FACT_LABEL = {
    no_power: "No power lights",
    charger_plugged: "Charger plugged in",
    dead_adapter: "Dead adapter",
    replace_charger: "Advice: Replace charger",
    fan_spins: "Fan spins",
    black_screen: "Black screen",
    display_fault: "Display fault",
    external_ok: "External monitor works",
    external_blank: "External monitor blank",
    replace_screen_cable: "Advice: Check screen cable/panel",
    gpu_fault: "Advice: GPU / motherboard check",
    boots: "Laptop boots",
    slow: "Very slow",
    disk_full: "Disk > 95% full",
    high_cpu: "High CPU usage",
    recent_update: "Recent OS update",
    storage_bottleneck: "Storage bottleneck",
    update_loop: "Update loop",
    clean_disk: "Advice: Clean up disk",
    clean_disk_and_rollback: "Advice: Free disk & roll back update",
  };

  const CASES = {
    "Black screen": ["fan_spins", "black_screen", "external_ok"],
    "Slow after update": ["boots", "slow", "disk_full", "high_cpu", "recent_update"],
    "Won't turn on": ["no_power", "charger_plugged"],
  };

  const USER_FACTS = [
    "no_power", "charger_plugged", "fan_spins", "black_screen",
    "external_ok", "external_blank", "boots", "slow",
    "disk_full", "high_cpu", "recent_update",
  ];

  /* -----------------------------------------------------------------------
     Experiment 1: Mini-MYCIN — Certainty Factors (CF) & Explanation
     ----------------------------------------------------------------------- */
  Sims["k5-mycin-sim"] = function (root) {
    const symptoms = [
      {id: "fever", label: "High fever", cf: 0.75},
      {id: "chills", label: "Shaking chills", cf: 0.65},
      {id: "wbc", label: "High white blood cell count", cf: 0.85},
      {id: "culture", label: "Lab blood culture positive", cf: 0.90},
    ];
    let on = {fever: true, chills: true, wbc: false, culture: false};
    let showHow = false;

    const render = () => {
      const cfA = on.fever && on.chills ? Math.min(0.75, 0.65) * 0.70 : 0; // R_A CF = 0.70
      const cfB = on.wbc ? 0.85 * 0.60 : 0;                               // R_B CF = 0.60
      const cfC = on.culture ? 0.90 * 0.92 : 0;                           // R_C CF = 0.92
      const combine = (a, b) => a + b * (1 - a);
      const ab = combine(cfA, cfB);
      const total = combine(ab, cfC);
      const pct = Math.round(total * 100);
      const cls = total >= 0.75 ? "ok" : total >= 0.35 ? "warn" : "";
      root.innerHTML = `
        <div class="k5-grid-2">
          <section class="k5-sim-panel">
            <h4>1. Toggle Patient Evidence (Teaching Illustration)</h4>
            <div class="k5-chips">${symptoms.map(s =>
              `<button type="button" class="k5-chip ${on[s.id] ? "on" : ""}" data-sym="${s.id}">${on[s.id] ? "✓" : "+"} ${s.label} <small>(CF ${s.cf})</small></button>`
            ).join("")}</div>
            <p class="c2-small" style="margin-top:8px">MYCIN used <strong>Certainty Factors (CF)</strong> from −1 to +1 instead of strict True/False when medical evidence was incomplete.</p>
            <div class="k5-rule-list" style="margin-top:8px">
              <div class="k5-rule-row ${cfA > 0 ? "fired" : ""}"><b>M1</b><code>fever ∧ chills → infection (rule CF = 0.70)</code><span>${cfA.toFixed(2)}</span></div>
              <div class="k5-rule-row ${cfB > 0 ? "fired" : ""}"><b>M2</b><code>high_wbc → infection (rule CF = 0.60)</code><span>${cfB.toFixed(2)}</span></div>
              <div class="k5-rule-row ${cfC > 0 ? "fired" : ""}"><b>M3</b><code>culture_pos → infection (rule CF = 0.92)</code><span>${cfC.toFixed(2)}</span></div>
            </div>
          </section>
          <section class="k5-sim-panel">
            <h4>2. Combined Certainty Factor for “Bacterial Infection”</h4>
            <div style="font-size:1.8rem;font-weight:850;color:#137368">CF = ${total.toFixed(3)} <small style="font-size:1rem;color:#54697d">(${pct}% confidence)</small></div>
            <div class="k5-meter ${total < 0.75 ? "warn" : ""}"><i style="width:${pct}%"></i></div>
            <div class="k5-status ${cls}">${total >= 0.75 ? "Strong support: MYCIN would recommend targeted antibiotic review." : total >= 0.35 ? "Moderate support: ask for a lab blood culture before strong action." : "Weak or no evidence: cannot conclude bacterial infection."}</div>
            <button type="button" class="btn" data-how="1">${showHow ? "Hide" : "Ask MYCIN:"} “HOW did you calculate this?”</button>
            ${showHow ? `<div class="k5-trace" style="margin-top:8px;background:#f7fafc;padding:9px 12px;border-radius:9px">
              <div>• <b>M1 (AND):</b> min(${on.fever ? 0.75 : 0}, ${on.chills ? 0.65 : 0}) × 0.70 = <b>${cfA.toFixed(3)}</b></div>
              <div>• <b>M2:</b> ${on.wbc ? 0.85 : 0} × 0.60 = <b>${cfB.toFixed(3)}</b></div>
              <div>• <b>Combine M1 + M2:</b> ${cfA.toFixed(3)} + ${cfB.toFixed(3)}×(1 − ${cfA.toFixed(3)}) = <b>${ab.toFixed(3)}</b></div>
              <div>• <b>Combine + M3 (${cfC.toFixed(3)}):</b> ${ab.toFixed(3)} + ${cfC.toFixed(3)}×(1 − ${ab.toFixed(3)}) = <b>${total.toFixed(3)}</b></div>
            </div>` : ""}
          </section>
        </div>
        <p class="c2-small">Note: Rule CFs shown are simplified teaching numbers demonstrating MYCIN's 1970s formula <code>CF_combine = CF1 + CF2(1 − CF1)</code>, not clinical advice.</p>`;
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.sym) on[b.dataset.sym] = !on[b.dataset.sym];
      else if (b.dataset.how) showHow = !showHow;
      render();
    });
    render();
    return () => {};
  };

  /* -----------------------------------------------------------------------
     Experiment 2: Architecture X-Ray (Ticket flowing through 6 components)
     ----------------------------------------------------------------------- */
  Sims["k5-arch-xray"] = function (root) {
    const steps = [
      {box: "user", title: "Step 1 · User submits laptop symptom", msg: "A student tells the help desk: “My fan spins, but the screen is completely black. An external monitor works fine.”"},
      {box: "ui", title: "Step 2 · User Interface translates input", msg: "The UI converts natural language into structured symbols: [fan_spins, black_screen, external_ok]."},
      {box: "wm", title: "Step 3 · Working Memory stores case facts", msg: "Only facts for THIS laptop ticket live in Working Memory — separate from permanent rules."},
      {box: "kb", title: "Step 4 · Inference Engine reads Knowledge Base", msg: "Matches R3 (fan_spins ∧ black_screen → display_fault) and then R4 (display_fault ∧ external_ok → replace_screen_cable)."},
      {box: "ie", title: "Step 5 · Inference Engine updates Working Memory", msg: "Adds derived fact display_fault, then fires R4 to derive final advice: replace_screen_cable."},
      {box: "ex", title: "Step 6 · Explanation Facility answers “How?”", msg: "Logs the exact proof chain: [fan_spins + black_screen] → R3 → [display_fault + external_ok] → R4 → replace_screen_cable."},
      {box: "ka", title: "Bonus · Knowledge Acquisition updates rules", msg: "When Bikram discovers a new USB-C dock bug, the Knowledge Engineer adds R10 via Knowledge Acquisition — without editing engine code!"},
    ];
    let at = 0;
    const render = () => {
      const cur = steps[at];
      const cls = id => cur.box === id ? "lit" : "";
      root.innerHTML = `
        <svg class="k5-diagram" viewBox="0 0 960 280" role="img" aria-label="Interactive Expert System Architecture Diagram">
          <defs><marker id="k5a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#54697d"/></marker></defs>
          <rect class="box ${cls("user")}" x="20" y="96" width="120" height="80" rx="12" fill="#f2f6fa" stroke="#7d95ab"/>
          <text class="h" x="80" y="131">Student /</text><text class="h" x="80" y="150">User</text>
          <rect class="box ${cls("ui")}" x="190" y="96" width="138" height="80" rx="12" fill="#ebf4fc" stroke="#3c7bb5"/>
          <text class="h" x="259" y="131">User</text><text class="h" x="259" y="150">Interface</text>
          <rect class="box ${cls("ie")}" x="392" y="90" width="176" height="92" rx="14" fill="#fff6e0" stroke="#c98714"/>
          <text class="h" x="480" y="128">Inference</text><text class="h" x="480" y="148">Engine</text><text class="s" x="480" y="168">(match · fire)</text>
          <rect class="box ${cls("wm")}" x="392" y="14" width="176" height="54" rx="10" fill="#eef4fa" stroke="#537da6"/>
          <text class="h" x="480" y="39" style="font-size:14px">Working Memory</text><text class="s" x="480" y="56">this ticket's facts</text>
          <rect class="box ${cls("kb")}" x="635" y="20" width="170" height="86" rx="12" fill="#e5f5f2" stroke="#1e8a74"/>
          <text class="h" x="720" y="56">Knowledge Base</text><text class="s" x="720" y="76">IF–THEN rules,</text><text class="s" x="720" y="92">frames &amp; ontology</text>
          <rect class="box ${cls("ex")}" x="392" y="206" width="176" height="58" rx="10" fill="#f2edfa" stroke="#7c5eb3"/>
          <text class="h" x="480" y="232" style="font-size:14px">Explanation Facility</text><text class="s" x="480" y="249">“Why?” &amp; “How?”</text>
          <rect class="box ${cls("ka")}" x="635" y="156" width="170" height="86" rx="12" fill="#fdeee9" stroke="#c24d36"/>
          <text class="h" x="720" y="191" style="font-size:14px">Knowledge</text><text class="h" x="720" y="209" style="font-size:14px">Acquisition</text><text class="s" x="720" y="228">update &amp; verify</text>
          <rect x="840" y="156" width="102" height="86" rx="12" fill="#f2f6fa" stroke="#7d95ab" stroke-width="2"/>
          <text class="h" x="891" y="190" style="font-size:13px">Bikram Dai</text><text class="s" x="891" y="208">Expert +</text><text class="s" x="891" y="224">Engineer</text>
          <g stroke="#54697d" stroke-width="2.4" fill="none">
            <path d="M142 136H184" marker-end="url(#k5a)"/><path d="M330 136H386" marker-end="url(#k5a)"/>
            <path d="M480 88V72" marker-end="url(#k5a)"/><path d="M480 184V201" marker-end="url(#k5a)"/>
            <path d="M570 120L630 78" marker-end="url(#k5a)"/><path d="M720 154V112" marker-end="url(#k5a)"/>
            <path d="M838 199H811" marker-end="url(#k5a)"/>
          </g>
        </svg>
        <div class="k5-status"><b>${cur.title}</b><br>${cur.msg}</div>
        <div class="c2-toolbar">
          <button type="button" data-nav="prev" ${at === 0 ? "disabled" : ""}>← Previous step</button>
          <button type="button" class="button-primary" data-nav="next" ${at === steps.length - 1 ? "disabled" : ""}>Next step →</button>
          <button type="button" data-nav="reset">Reset</button>
          <span class="c2-small" style="margin-left:auto">Step ${at + 1} / ${steps.length}</span>
        </div>`;
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.nav === "prev") at = Math.max(0, at - 1);
      else if (b.dataset.nav === "next") at = Math.min(steps.length - 1, at + 1);
      else if (b.dataset.nav === "reset") at = 0;
      render();
    });
    render();
    return () => {};
  };

  /* -----------------------------------------------------------------------
     Experiment 3: Same Knowledge in All 5 Syllabus Representations (5.3.1–5.3.5)
     ----------------------------------------------------------------------- */
  Sims["k5-rep-switch"] = function (root) {
    const views = {
      logic: {
        name: "5.3.1 Logic-based",
        best: "Exact formal proofs where zero ambiguity is allowed.",
        html: `<pre class="k5-code"><span class="cm">% Predicate logic (FOPL)</span>
<span class="kw">∀x</span> (Laptop(x) → Device(x))
<span class="kw">∀x</span> (Laptop(x) → HasBattery(x))
<span class="kw">∀x</span> (FanSpins(x) ∧ BlackScreen(x) → DisplayFault(x))
Laptop(<span class="val">SitaLaptop</span>)
<span class="cm">⇒ Derives: HasBattery(SitaLaptop)</span></pre>`,
      },
      rule: {
        name: "5.3.2 Rule-based",
        best: "Help-desk diagnostics, policies, and business rules.",
        html: `<pre class="k5-code"><span class="kw">RULE</span> R3:
  <span class="kw">IF</span>   fan_spins(X) <span class="kw">AND</span> black_screen(X)
  <span class="kw">THEN</span> display_fault(X)

<span class="kw">RULE</span> R4:
  <span class="kw">IF</span>   display_fault(X) <span class="kw">AND</span> external_ok(X)
  <span class="kw">THEN</span> advice(X, <span class="val">"check screen cable"</span>)</pre>`,
      },
      semnet: {
        name: "5.3.3 Semantic net",
        best: "Visualizing entity hierarchies & relationships for people.",
        html: `<svg class="k5-diagram" viewBox="0 0 640 165" style="max-width:640px;margin:4px auto">
          <defs><marker id="k5s" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#54697d"/></marker></defs>
          <path d="M168 82H214" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5s)"/>
          <path d="M368 82H414" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5s)"/>
          <path d="M490 56V32" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5s)"/>
          <rect x="20" y="56" width="146" height="52" rx="8" fill="#ebf4fc" stroke="#3c7bb5" stroke-width="2.2"/><text class="h" x="93" y="87" style="font-size:14px">Sita's laptop</text>
          <rect x="218" y="56" width="148" height="52" rx="26" fill="#fff6e0" stroke="#c98714" stroke-width="2.2"/><text class="h" x="292" y="87" style="font-size:14px">Gaming laptop</text>
          <rect x="418" y="56" width="144" height="52" rx="26" fill="#e5f5f2" stroke="#1e8a74" stroke-width="2.2"/><text class="h" x="490" y="87" style="font-size:14px">Laptop</text>
          <text class="s" x="191" y="73">inst-of</text><text class="s" x="391" y="73">is-a</text>
          <text class="h" x="490" y="22" style="font-size:13px">HasBattery = True · Warranty</text>
        </svg>`,
      },
      onto: {
        name: "5.3.4 Ontology-based",
        best: "Sharing exact terms across multiple teams, apps, or hospitals.",
        html: `<pre class="k5-code"><span class="cm"># OWL / RDFS style axioms</span>
<span class="kw">Class:</span> GamingLaptop <span class="kw">SubClassOf:</span> Laptop
<span class="kw">ObjectProperty:</span> ownedBy
  <span class="kw">Domain:</span> Device   <span class="kw">Range:</span> Person
<span class="kw">DisjointClasses:</span> Device, Person
<span class="cm"># Reasoner rejects: SitaLaptop ownedBy Chromebook!</span></pre>`,
      },
      frame: {
        name: "5.3.5 Frame-based",
        best: "Describing typical objects with slots, defaults, and overrides.",
        html: `<div class="k5-grid-2">
          <div class="k5-frame-card"><h5><span>Laptop</span><small>IS-A: Device</small></h5><dl>
            <div><dt>has_battery</dt><dd>True (default)</dd></div>
            <div><dt>can_install_apps</dt><dd>True (default)</dd></div>
            <div><dt>warranty_years</dt><dd>1</dd></div>
          </dl></div>
          <div class="k5-frame-card"><h5><span>Ram's laptop</span><small>IS-A: Chromebook</small></h5><dl>
            <div><dt>owner</dt><dd>Ram</dd></div>
            <div><dt>can_install_apps</dt><dd>False (override!)</dd></div>
            <div><dt>has_battery</dt><dd>True (inherited)</dd></div>
          </dl></div>
        </div>`,
      },
    };
    let cur = "logic";
    const render = () => {
      const v = views[cur];
      root.innerHTML = `
        <div class="k5-tabs">${Object.entries(views).map(([k, info]) =>
          `<button type="button" class="btn ${k === cur ? "active" : ""}" data-tab="${k}">${info.name}</button>`
        ).join("")}</div>
        <div class="k5-sim-panel">
          <h4>${v.name}</h4>
          ${v.html}
          <div class="k5-status ok" style="margin-top:10px"><strong>Choose this when:</strong> ${v.best}</div>
        </div>`;
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-tab]");
      if (!b) return;
      cur = b.dataset.tab;
      render();
    });
    render();
    return () => {};
  };

  /* -----------------------------------------------------------------------
     Experiment 4: Forward Chaining Lab (Laptop Help Desk)
     ----------------------------------------------------------------------- */
  Sims["k5-fc-lab"] = function (root) {
    let initial = new Set(CASES["Slow after update"]);
    let wm = new Set(initial);
    let strategy = "order";
    let trace = [];
    let firedSet = new Set();

    const getMatches = () => {
      const m = KB_RULES.filter(r => r.if.every(c => wm.has(c)) && !wm.has(r.then));
      if (strategy === "specificity") m.sort((a, b) => b.if.length - a.if.length);
      else if (strategy === "priority") m.sort((a, b) => b.prio - a.prio);
      return m;
    };

    const resetWM = () => {
      wm = new Set(initial);
      trace = [];
      firedSet = new Set();
    };

    const step = () => {
      const m = getMatches();
      if (!m.length) return false;
      const r = m[0];
      wm.add(r.then);
      firedSet.add(r.id);
      trace.push({id: r.id, conds: r.if, out: r.then, why: r.why, competed: m.map(x => x.id)});
      return true;
    };

    const render = () => {
      const matches = getMatches();
      const advice = [...wm].filter(f => FACT_LABEL[f] && FACT_LABEL[f].startsWith("Advice:"));
      root.innerHTML = `
        <div class="c2-toolbar">
          <span class="c2-seg-label">Load ticket:</span>
          ${Object.keys(CASES).map(c => `<button type="button" data-case="${c}">${c}</button>`).join("")}
          <span class="c2-seg-label" style="margin-left:8px">Conflict resolution:</span>
          <select data-fc="strat" style="padding:5px 8px;border-radius:7px;border:1px solid #b9cbda;font-weight:600">
            <option value="order" ${strategy === "order" ? "selected" : ""}>Rule order (R1→R9)</option>
            <option value="specificity" ${strategy === "specificity" ? "selected" : ""}>Specificity (most conditions)</option>
            <option value="priority" ${strategy === "priority" ? "selected" : ""}>Priority / Salience</option>
          </select>
        </div>
        <div class="k5-grid-2">
          <section class="k5-sim-panel">
            <h4>Toggle Observed Symptoms (Initial Facts)</h4>
            <div class="k5-chips">${USER_FACTS.map(f =>
              `<button type="button" class="k5-chip ${initial.has(f) ? "on" : ""}" data-fact="${f}">${FACT_LABEL[f]}</button>`
            ).join("")}</div>
            <h4 style="margin-top:10px">Current Working Memory (${wm.size} facts)</h4>
            <div class="k5-chips">${[...wm].map(f =>
              `<span class="k5-chip ${initial.has(f) ? "on" : "derived"}">${FACT_LABEL[f] || f}</span>`
            ).join("")}</div>
            <div class="c2-toolbar" style="margin-top:8px">
              <button type="button" class="button-primary" data-act="step" ${matches.length ? "" : "disabled"}>Fire Next Rule</button>
              <button type="button" data-act="all" ${matches.length ? "" : "disabled"}>Run All</button>
              <button type="button" data-act="reset">Reset Trace</button>
            </div>
          </section>
          <section class="k5-sim-panel">
            <h4>Rule Base (${matches.length} ready now)</h4>
            <div class="k5-rule-list">${KB_RULES.map(r => {
              const ready = matches.some(x => x.id === r.id);
              const cls = firedSet.has(r.id) ? "fired" : ready ? "ready" : "";
              return `<div class="k5-rule-row ${cls}"><b>${r.id}</b><code>IF ${r.if.join(" ∧ ")} THEN ${r.then}</code><small>p${r.prio}</small></div>`;
            }).join("")}</div>
          </section>
        </div>
        <div class="k5-status ${advice.length ? "ok" : matches.length ? "warn" : ""}">
          ${advice.length ? `<b>Derived Advice:</b> ${advice.map(a => FACT_LABEL[a]).join(" · ")}` : matches.length ? `<b>Ready to fire:</b> ${matches.map(m => m.id).join(", ")} — strategy picks <b>${matches[0].id}</b>.` : "<b>Fixed point reached.</b> No more rules can fire."}
        </div>
        <section class="k5-sim-panel">
          <h4>Proof Trace (“HOW?” Explanation)</h4>
          <ol class="k5-trace">${trace.length ? trace.map(t =>
            `<li><b>${t.id}</b> (matched from [${t.competed.join(", ")}]): ${t.conds.join(" ∧ ")} ⟹ <b>${t.out}</b> — <em>${t.why}</em></li>`
          ).join("") : `<li style="color:#687b8f">No rule has fired yet. Click “Fire Next Rule”.</li>`}</ol>
        </section>`;
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.case) { initial = new Set(CASES[b.dataset.case]); resetWM(); }
      else if (b.dataset.fact) {
        if (initial.has(b.dataset.fact)) initial.delete(b.dataset.fact);
        else initial.add(b.dataset.fact);
        resetWM();
      } else if (b.dataset.act === "step") step();
      else if (b.dataset.act === "all") { while (step()) {} }
      else if (b.dataset.act === "reset") resetWM();
      render();
    });
    root.addEventListener("change", e => {
      if (e.target.dataset.fc === "strat") { strategy = e.target.value; render(); }
    });
    render();
    return () => {};
  };

  /* -----------------------------------------------------------------------
     Experiment 5: Backward Chaining + Interactive "Why are you asking?"
     ----------------------------------------------------------------------- */
  Sims["k5-bc-lab"] = function (root) {
    const GOALS = ["replace_screen_cable", "gpu_fault", "replace_charger", "clean_disk_and_rollback"];
    let goal = GOALS[0];
    let answers = {}; // fact -> true/false
    let showWhy = false;

    const prove = (target, chain = []) => {
      if (answers[target] === true) return {ok: true, steps: [...chain, `Known fact: ${target}`]};
      if (answers[target] === false) return {ok: false, steps: chain};
      const matching = KB_RULES.filter(r => r.then === target);
      if (!matching.length) return {ask: target, chain};
      for (const r of matching) {
        let localSteps = [...chain, `Goal ${target} needs ${r.id} (${r.if.join(" ∧ ")})`];
        let failed = false;
        for (const sub of r.if) {
          const res = prove(sub, localSteps);
          if (res.ask) return {ask: res.ask, chain: localSteps, rule: r};
          if (!res.ok) { failed = true; break; }
          localSteps = res.steps;
        }
        if (!failed) return {ok: true, steps: [...localSteps, `✓ ${r.id} proves ${target}`]};
      }
      return {ok: false, steps: [...chain, `✗ No rule can prove ${target}`]};
    };

    const render = () => {
      const res = prove(goal);
      root.innerHTML = `
        <div class="c2-toolbar">
          <span class="c2-seg-label">Pick goal hypothesis:</span>
          ${GOALS.map(g => `<button type="button" class="${g === goal ? "button-primary" : ""}" data-goal="${g}">${FACT_LABEL[g].replace("Advice: ", "")}?</button>`).join("")}
          <button type="button" data-reset="1" style="margin-left:auto">Reset Q&amp;A</button>
        </div>
        ${res.ask ? `
          <div class="k5-prompt-box">
            <strong>DocByte asks:</strong> Is <code>${res.ask}</code> (<b>${FACT_LABEL[res.ask]}</b>) true for this laptop?
            <div class="c2-toolbar" style="margin-top:8px">
              <button type="button" class="button-primary" data-ans="yes" data-f="${res.ask}">Yes</button>
              <button type="button" data-ans="no" data-f="${res.ask}">No</button>
              <button type="button" data-why="1">${showWhy ? "Hide" : "Why are you asking?"}</button>
            </div>
            ${showWhy ? `<div class="k5-status" style="margin-top:8px"><b>WHY Explanation:</b> Checking <code>${res.ask}</code> helps test rule <b>${res.rule.id}</b> (<code>IF ${res.rule.if.join(" ∧ ")} THEN ${res.rule.then}</code>) on the path to proving goal <b>${goal}</b>!</div>` : ""}
          </div>` : res.ok ? `
          <div class="k5-status ok"><b>PROVED!</b> Hypothesis <code>${goal}</code> (<b>${FACT_LABEL[goal]}</b>) is supported by the facts you gave.</div>` : `
          <div class="k5-status bad"><b>DISPROVED / NOT SUPPORTED.</b> Given your answers, DocByte ruled out <code>${goal}</code> — without asking unnecessary questions!</div>`}
        <div class="k5-grid-2">
          <section class="k5-sim-panel">
            <h4>Facts Answered So Far</h4>
            <div class="k5-chips">${Object.keys(answers).length ? Object.entries(answers).map(([k, v]) =>
              `<span class="k5-chip ${v ? "on" : "bad"}">${k}: ${v ? "YES" : "NO"}</span>`
            ).join("") : `<span class="c2-small">None asked yet — notice backward chaining asks only relevant facts!</span>`}</div>
          </section>
          <section class="k5-sim-panel">
            <h4>Backward Goal Trace</h4>
            <ol class="k5-trace">${(res.steps || res.chain || []).map(s => `<li>${U.esc(s)}</li>`).join("")}</ol>
          </section>
        </div>`;
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.goal) { goal = b.dataset.goal; answers = {}; showWhy = false; }
      else if (b.dataset.reset) { answers = {}; showWhy = false; }
      else if (b.dataset.ans) { answers[b.dataset.f] = b.dataset.ans === "yes"; showWhy = false; }
      else if (b.dataset.why) showWhy = !showWhy;
      render();
    });
    render();
    return () => {};
  };

  /* -----------------------------------------------------------------------
     Experiment 6: CBR 4-R Matcher & Rule Conflict Detective
     ----------------------------------------------------------------------- */
  Sims["k5-cbr-lab"] = function (root) {
    let tab = "cbr";
    const pastCases = [
      {id: "Case #12", tags: ["fan_spins", "black_screen", "external_ok"], fix: "Reseat eDP display cable (15 min fix)."},
      {id: "Case #19", tags: ["boots", "slow", "disk_full", "high_cpu"], fix: "Clear temp cache + disable indexing loop."},
      {id: "Case #24", tags: ["no_power", "charger_plugged"], fix: "Swap dead 65W USB-C power adapter."},
    ];
    let ticket = new Set(["fan_spins", "black_screen"]);
    let saved = [];

    const bugs = [
      {
        title: "Bug 1 · Contradiction",
        rules: "R1: IF fan_spins ∧ black_screen THEN screen_ok\nR2: IF fan_spins ∧ black_screen THEN ¬screen_ok",
        opts: ["Contradiction", "Redundancy", "Infinite Cycle"],
        ans: 0,
        fix: "Both rules match the exact same symptoms and prove opposite conclusions. Expert review must resolve which holds.",
      },
      {
        title: "Bug 2 · Infinite Cycle",
        rules: "R5: IF slow THEN check_ram\nR6: IF check_ram THEN slow",
        opts: ["Contradiction", "Redundancy", "Infinite Cycle"],
        ans: 2,
        fix: "R5 and R6 feed each other forever unless the engine prevents re-adding already known facts.",
      },
      {
        title: "Bug 3 · Redundancy",
        rules: "R8: IF no_power THEN dead_adapter\nR9: IF no_power ∧ old_battery THEN dead_adapter",
        opts: ["Contradiction", "Subsumption / Redundancy", "Syntax Error"],
        ans: 1,
        fix: "R8 already fires whenever no_power holds — R9 is more specific with the same conclusion (subsumed).",
      },
    ];
    let bugState = {};

    const render = () => {
      const scored = [...pastCases, ...saved].map(c => {
        const hit = c.tags.filter(t => ticket.has(t)).length;
        const union = new Set([...c.tags, ...ticket]).size || 1;
        return {...c, hit, sim: hit / union};
      }).sort((a, b) => b.sim - a.sim);

      root.innerHTML = `
        <div class="k5-tabs">
          <button type="button" class="btn ${tab === "cbr" ? "active" : ""}" data-t="cbr">A. Case-Based Reasoning (4 R's)</button>
          <button type="button" class="btn ${tab === "bug" ? "active" : ""}" data-t="bug">B. Rule Anomaly Detective</button>
        </div>
        ${tab === "cbr" ? `
          <div class="k5-sim-panel">
            <h4>New Laptop Ticket — Toggle Symptoms</h4>
            <div class="k5-chips">${["fan_spins", "black_screen", "external_ok", "boots", "slow", "disk_full", "high_cpu", "no_power", "charger_plugged"].map(f =>
              `<button type="button" class="k5-chip ${ticket.has(f) ? "on" : ""}" data-tf="${f}">${FACT_LABEL[f]}</button>`
            ).join("")}</div>
            <div class="k5-grid-3" style="margin-top:10px">${scored.slice(0, 3).map((c, i) => `
              <div class="k5-pill-card ${i === 0 ? "" : "blue"}">
                <h4>${c.id} · ${Math.round(c.sim * 100)}% match</h4>
                <p><b>Tags:</b> ${c.tags.join(", ")}</p>
                <p style="margin-top:4px"><b>Solution:</b> ${c.fix}</p>
              </div>`).join("")}</div>
            <div class="c2-toolbar" style="margin-top:10px">
              <button type="button" class="button-primary" data-retain="1">Retain This Solved Ticket as New Case</button>
              <span class="c2-small"><b>Cycle:</b> Retrieve → Reuse → Revise → Retain</span>
            </div>
          </div>` : `
          <div class="k5-grid-3">${bugs.map((b, i) => `
            <div class="k5-pill-card ${bugState[i] === undefined ? "amber" : bugState[i] === b.ans ? "" : "red"}">
              <h4>${b.title}</h4>
              <pre class="k5-code" style="font-size:.76rem">${b.rules}</pre>
              <div class="c2-toolbar" style="margin-top:6px">${b.opts.map((o, j) =>
                `<button type="button" class="k5-chip ${bugState[i] === j ? (j === b.ans ? "on" : "bad") : ""}" data-bug="${i},${j}">${o}</button>`
              ).join("")}</div>
              ${bugState[i] !== undefined ? `<p style="margin-top:6px;font-size:.82rem"><b>${bugState[i] === b.ans ? "✓ Correct!" : "Try again:"}</b> ${b.fix}</p>` : ""}
            </div>`).join("")}</div>`}`;
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("button");
      if (!b) return;
      if (b.dataset.t) tab = b.dataset.t;
      else if (b.dataset.tf) {
        if (ticket.has(b.dataset.tf)) ticket.delete(b.dataset.tf);
        else ticket.add(b.dataset.tf);
      } else if (b.dataset.retain && ticket.size) {
        saved.push({id: `New Case #${30 + saved.length}`, tags: [...ticket], fix: "Saved & revised solution verified by technician."});
      } else if (b.dataset.bug) {
        const [i, j] = b.dataset.bug.split(",").map(Number);
        bugState[i] = j;
      }
      render();
    });
    render();
    return () => {};
  };
})();
