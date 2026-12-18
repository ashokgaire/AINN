/* Simulation 3 — PEAS builder and seven-dimension environment classification (2.3).
   Students build PEAS, classify an environment, get feedback (why, counterexample, design consequence),
   then apply a twist and see which property changes. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const DIMS = [
    {id: "obs", label: "Observability", options: ["Fully", "Partially"]},
    {id: "det", label: "Determinism", options: ["Deterministic", "Stochastic"]},
    {id: "epi", label: "Dependency", options: ["Episodic", "Sequential"]},
    {id: "dyn", label: "Change", options: ["Static", "Dynamic"]},
    {id: "disc", label: "Representation", options: ["Discrete", "Continuous"]},
    {id: "agents", label: "Agents", options: ["Single", "Multi"]},
    {id: "known", label: "Knowledge", options: ["Known", "Unknown"]},
  ];
  const CONSEQUENCE = {
    obs: {Fully: "A rule on the current percept can be enough; no belief state is required.", Partially: "Keep internal state (memory or belief), add sensors or ask questions, and plan for what cannot be seen."},
    det: {Deterministic: "A fixed action sequence can be planned; contingency plans are unnecessary.", Stochastic: "Reason with probabilities and expected utility; monitor outcomes and prepare contingency plans."},
    epi: {Episodic: "Each decision can be made independently; look-ahead is unnecessary.", Sequential: "Look ahead: an action now changes later options, so plan or learn long-term value."},
    dyn: {Static: "The agent can deliberate as long as it needs.", Dynamic: "Decide under time pressure and re-sense often; a slow decision is itself a decision."},
    disc: {Discrete: "States and actions can be enumerated; search and tables work.", Continuous: "Use numeric control, discretize carefully, or approximate with functions."},
    agents: {Single: "No strategic reasoning about other agents is needed.", Multi: "Model other agents' goals: compete, cooperate or communicate."},
    known: {Known: "Use the known rules or model of action effects to predict and plan.", Unknown: "Learn or explore to discover how actions affect the world."},
  };
  const P = "Performance", E = "Environment", A = "Actuators", S = "Sensors";
  const ENVS = [
    {
      id: "chess", icon: "♞", name: "Chess (no clock)",
      desc: "A program plays a full game of chess against a human opponent.",
      peas: [[P, "Win / draw / loss result"], [P, "Moves played without blunders"], [E, "8×8 board and pieces"], [E, "Opponent player"], [A, "Move a piece (screen or robot arm)"], [A, "Offer a draw or resign"], [S, "Board state input"], [S, "Opponent's last move"]],
      answers: {obs: "Fully", det: "Deterministic", epi: "Sequential", dyn: "Static", disc: "Discrete", agents: "Multi", known: "Known"},
      why: {
        obs: "The whole board is visible to both players at every move.",
        det: "The result of your own move is exactly determined. The opponent's reply is uncertain, but that is strategic multi-agent uncertainty, not chance in the rules.",
        epi: "Every move changes the positions available later; an early mistake can lose the game.",
        dyn: "Without a clock, the board waits while the agent thinks.",
        disc: "Finite squares, pieces and legal moves; time advances in turns.",
        agents: "A competitive opponent tries to minimize your performance.",
        known: "The rules of chess are fully known to the agent.",
      },
      counter: {
        obs: "Kriegspiel, where you cannot see the opponent's pieces, is partially observable.",
        det: "Backgammon adds dice, so outcomes are stochastic.",
        epi: "Solving independent chess puzzles one at a time is episodic.",
        dyn: "Blitz chess with a clock is semi-dynamic: the board waits, but your remaining time does not.",
        disc: "Physically moving the piece with a robot arm is continuous control.",
        agents: "Analysing a puzzle with no opponent reply is effectively single-agent.",
        known: "A board game whose rules you must discover by playing is unknown.",
      },
      twists: [
        {label: "Fog of war: you only see squares your pieces attack", changes: {obs: "Partially"}},
        {label: "Add a chess clock", changes: {dyn: "Dynamic"}, note: "Strictly, this is semi-dynamic: the board does not change while you think, but your performance (time left) does."},
        {label: "A die roll decides whether each move succeeds", changes: {det: "Stochastic"}},
      ],
    },
    {
      id: "taxi", icon: "🚕", name: "Autonomous taxi",
      desc: "A self-driving taxi carries passengers through city traffic.",
      peas: [[P, "Safe, legal and fast trip"], [P, "Passenger comfort and profit"], [E, "Roads, signals and other traffic"], [E, "Pedestrians and passengers"], [A, "Steering, accelerator and brake"], [A, "Indicator, horn and display"], [S, "Cameras, lidar and radar"], [S, "GPS, speedometer and odometer"]],
      answers: {obs: "Partially", det: "Stochastic", epi: "Sequential", dyn: "Dynamic", disc: "Continuous", agents: "Multi", known: "Unknown"},
      why: {
        obs: "Sensors cannot see around a bus, through heavy rain, or into other drivers' intentions.",
        det: "Tyres slip, pedestrians step out and other drivers behave unpredictably.",
        epi: "A lane change now determines which turns are possible later.",
        dyn: "Traffic keeps moving while the car is computing.",
        disc: "Position, speed and steering angle vary continuously in continuous time.",
        agents: "Other drivers, cyclists and pedestrians act with their own goals.",
        known: "Physics is known, but local driving behaviour, road works and rare events must be learned or estimated: at best incompletely known.",
      },
      counter: {
        obs: "A car on a closed track watched by cameras everywhere is closer to fully observable.",
        det: "A noise-free simulator with no other vehicles is deterministic.",
        epi: "Classifying a single road-sign image is episodic.",
        dyn: "A parked car planning tomorrow's route works in a static setting.",
        disc: "Choosing one of three pre-computed routes is a discrete decision.",
        agents: "An empty test track is single-agent.",
        known: "A train on a fixed track with a well-identified dynamics model is close to known.",
      },
      twists: [
        {label: "Closed test track with no other vehicles", changes: {agents: "Single"}},
        {label: "Add 360° lidar and an HD map", changes: {}, note: "Nothing changes: better sensors reduce occlusion, but the task is still partially observable. Better sensors ≠ full observability."},
        {label: "Only pick one of three routes before departure", changes: {disc: "Discrete"}},
      ],
    },
    {
      id: "medical", icon: "🩺", name: "Medical diagnosis assistant",
      desc: "A decision-support system suggests tests and possible diagnoses to a clinician.",
      peas: [[P, "Correct diagnosis and patient health"], [P, "Cost, time and safety"], [E, "Patient"], [E, "Hospital, staff and records"], [A, "Display questions and suggested tests"], [A, "Suggest diagnosis or referral"], [S, "Symptoms and answers entered"], [S, "Test results and images"]],
      answers: {obs: "Partially", det: "Stochastic", epi: "Sequential", dyn: "Dynamic", disc: "Continuous", agents: "Single", known: "Unknown"},
      accept: {agents: ["Single", "Multi"]},
      why: {
        obs: "The internal disease state is hidden; only symptoms and test results are observed.",
        det: "Tests have false positives and negatives; patients respond differently to the same treatment.",
        epi: "The test ordered now changes the information and options available later.",
        dyn: "The patient's condition can change while decisions are being made.",
        disc: "Lab values, vital signs and time are continuous (diagnosis labels are discrete).",
        agents: "Textbooks treat the patient as part of the environment, with one decision maker. Calling it multi-agent (patient, clinicians) is defensible if you justify it.",
        known: "Medical knowledge is incomplete; individual responses must be estimated from data.",
      },
      counter: {
        obs: "An analyzer measuring one quantity directly is fully observable for that task.",
        det: "A dosage calculator applying a fixed formula is deterministic.",
        epi: "Labelling stored X-ray images one by one is episodic.",
        dyn: "Reviewing an archived scan is static.",
        disc: "A yes/no symptom checklist is discrete.",
        agents: "Negotiating treatment approval with an insurer's agent is clearly multi-agent.",
        known: "Applying a fully specified clinical rule is a known environment.",
      },
      twists: [
        {label: "Only label one stored X-ray at a time; no follow-up", changes: {epi: "Episodic", dyn: "Static"}},
        {label: "Inputs are a yes/no symptom checklist", changes: {disc: "Discrete"}},
      ],
    },
    {
      id: "warehouse", icon: "📦", name: "Warehouse robot",
      desc: "A mobile robot carries totes between shelves and packing stations.",
      peas: [[P, "On-time deliveries"], [P, "No collisions and low energy use"], [E, "Aisles and shelves"], [E, "Workers and other robots"], [A, "Drive wheels and lift"], [A, "Warning light and beeper"], [S, "Lidar and bumpers"], [S, "Wheel encoders and barcode scanner"]],
      answers: {obs: "Partially", det: "Stochastic", epi: "Sequential", dyn: "Dynamic", disc: "Continuous", agents: "Multi", known: "Known"},
      why: {
        obs: "Onboard lidar sees only nearby aisles; boxes and people block the view.",
        det: "Wheel slip and moving people make the result of a move uncertain.",
        epi: "Route choices now affect battery, congestion and later deliveries.",
        dyn: "Workers and other robots move while it plans.",
        disc: "Position and velocity are continuous, even if the planner uses a grid.",
        agents: "Other robots and workers share the aisles.",
        known: "The floor map and the robot's own motion model are known in advance.",
      },
      counter: {
        obs: "With ceiling cameras tracking everything, it is close to fully observable.",
        det: "A simulation with perfect motors is deterministic.",
        epi: "Checking each scanned barcode is episodic.",
        dyn: "An empty warehouse at night is close to static.",
        disc: "A planner over aisle intersections treats the world as discrete.",
        agents: "One robot alone in a closed warehouse is single-agent.",
        known: "A new warehouse with no map is unknown at first.",
      },
      twists: [
        {label: "Night shift: warehouse empty, global camera map", changes: {obs: "Fully", agents: "Single", dyn: "Static"}},
        {label: "Plan only over a grid of aisle intersections", changes: {disc: "Discrete"}},
      ],
    },
    {
      id: "shop", icon: "🛒", name: "Shopping recommender",
      desc: "An online store's agent chooses which products to show each shopper.",
      peas: [[P, "Purchases and satisfaction"], [P, "Long-term trust, not clicks alone"], [E, "Shoppers"], [E, "Catalogue and inventory"], [A, "Show a ranked product list"], [A, "Send a notification"], [S, "Clicks and searches"], [S, "Purchase history and ratings"]],
      answers: {obs: "Partially", det: "Stochastic", epi: "Sequential", dyn: "Dynamic", disc: "Discrete", agents: "Multi", known: "Unknown"},
      accept: {agents: ["Multi", "Single"]},
      why: {
        obs: "The shopper's real intent, budget and mood are hidden; only clicks and history are seen.",
        det: "The same recommendation may or may not be clicked.",
        epi: "What is shown today shapes what the shopper sees, buys and trusts later — and the future training data.",
        dyn: "Stock, prices and trends change all the time.",
        disc: "Items, clicks and purchases are discrete events.",
        agents: "Shoppers and competing sellers have their own goals. Treating the shopper as part of the environment (single-agent) is also defensible.",
        known: "Each shopper's preferences are not known in advance; they must be learned.",
      },
      counter: {
        obs: "An explicit preference form gives more direct (still partial) observation.",
        det: "A fixed rule such as 'cheapest first' produces deterministic output.",
        epi: "A one-off suggestion for an anonymous visitor is closer to episodic.",
        dyn: "Recommending from a frozen catalogue snapshot is closer to static.",
        disc: "Predicting watch time or a continuous rating adds continuous outputs.",
        agents: "A single user choosing from a fixed list with no other parties is single-agent.",
        known: "Ranking by a fixed, known business rule is known.",
      },
      twists: [
        {label: "One recommendation per anonymous visit; no history kept", changes: {epi: "Episodic"}},
        {label: "Optimize clicks only", changes: {}, note: "No property changes. Changing the performance measure does not change the environment — but it changes which behaviour counts as good (clickbait risk)."},
      ],
    },
    {
      id: "weather", icon: "⛅", name: "Weather forecaster",
      desc: "An agent publishes tomorrow's rain probability for a city every evening.",
      peas: [[P, "Forecast accuracy and calibration"], [P, "Timely severe-weather warnings"], [E, "Atmosphere and oceans"], [E, "Observation network"], [A, "Publish a forecast"], [A, "Issue a warning"], [S, "Weather stations and balloons"], [S, "Satellites and radar"]],
      answers: {obs: "Partially", det: "Stochastic", epi: "Episodic", dyn: "Dynamic", disc: "Continuous", agents: "Single", known: "Known"},
      accept: {epi: ["Episodic", "Sequential"]},
      why: {
        obs: "Stations, satellites and radar sample the atmosphere sparsely.",
        det: "Small measurement errors grow (chaos), so forecasts are probabilities.",
        epi: "Publishing a forecast does not change tomorrow's weather; each forecast is judged on its own. (Arguing sequential is defensible because the weather itself evolves — justify it.)",
        dyn: "The atmosphere keeps changing while the model runs.",
        disc: "Temperature, pressure and wind are continuous.",
        agents: "No other agent is trying to influence the weather in this task.",
        known: "The physical laws are known; the difficulty is observation and chaos, not unknown rules. Known ≠ observable.",
      },
      counter: {
        obs: "A sealed lab chamber with sensors everywhere is fully observable.",
        det: "A textbook physics problem with exact initial conditions is deterministic.",
        epi: "If the agent also controlled cloud seeding, its actions would affect the future: sequential.",
        dyn: "Analysing last year's archived data is static.",
        disc: "Predicting only 'rain / no rain' gives a discrete output.",
        agents: "Competing forecast services bidding for the same clients add other agents.",
        known: "A newly discovered planet's atmosphere would be unknown.",
      },
      twists: [
        {label: "The agent also controls cloud seeding", changes: {epi: "Sequential"}},
        {label: "Forecast from a frozen archive (no live data)", changes: {dyn: "Static"}},
      ],
    },
  ];

  Ch2.classify = function (root) {
    let env = ENVS[0];
    let twist = null;
    let picks = {};
    let checked = false;
    let peasPlace = {};
    let peasChecked = false;
    let selectedChip = null;
    const solved = new Set();

    root.innerHTML = `
      <div class="c2-env-tabs" data-c="tabs">${ENVS.map(e => `<button type="button" data-env="${e.id}"><span class="c2-env-icon">${e.icon}</span>${e.name}<i data-solved="${e.id}"></i></button>`).join("")}</div>
      <p class="c2-env-desc" data-c="desc"></p>
      <div class="c2-cols">
        <section class="c2-panel"><h4>Step 1 · Build PEAS</h4>
          <p class="c2-small">Click a card, then click the PEAS box where it belongs. Click a placed card to return it.</p>
          <div class="c2-chip-pool" data-c="pool"></div>
          <div class="c2-peas-grid" data-c="buckets">${[P, E, A, S].map(b => `<div class="c2-bucket" data-bucket="${b}"><b>${b[0]}</b> · ${b}<div class="c2-bucket-items"></div></div>`).join("")}</div>
          <div class="c2-toolbar"><button type="button" class="button-primary" data-c="check-peas">Check PEAS</button><span class="c2-status" data-c="peas-status"></span></div>
        </section>
        <section class="c2-panel"><h4>Step 2 · Classify the task environment</h4>
          <div data-c="dims" class="c2-dims"></div>
          <div class="c2-toolbar"><button type="button" class="button-primary" data-c="check">Check classification</button><button type="button" data-c="clear">Clear</button><span class="c2-status" data-c="score"></span></div>
        </section>
      </div>
      <section class="c2-panel c2-twist-panel"><h4>Step 3 · What if? Change one assumption</h4>
        <div class="c2-toolbar" data-c="twists"></div>
        <div class="c2-twist-banner" data-c="banner" hidden></div>
      </section>
      <p class="c2-small c2-tally" data-c="tally"></p>`;

    const $ = name => U.q(root, `[data-c="${name}"]`);
    const answers = () => ({...env.answers, ...(twist ? twist.changes : {})});
    const accepted = (dim, value) => {
      const key = answers()[dim];
      if (twist && twist.changes[dim] !== undefined) return value === key;
      const alt = env.accept && env.accept[dim];
      return alt ? alt.includes(value) : value === key;
    };

    function loadEnv(id) {
      env = ENVS.find(e => e.id === id);
      twist = null;
      picks = {};
      checked = false;
      peasChecked = false;
      selectedChip = null;
      peasPlace = {};
      U.qa(root, "[data-env]").forEach(b => b.classList.toggle("selected", b.dataset.env === id));
      $("desc").innerHTML = `<b>${env.icon} ${env.name}.</b> ${env.desc}`;
      $("twists").innerHTML =
        env.twists.map((t, i) => `<button type="button" data-twist="${i}">${U.esc(t.label)}</button>`).join("") + `<button type="button" data-twist="none">Remove twist</button>`;
      $("banner").hidden = true;
      renderPeas();
      renderDims();
    }

    function renderPeas() {
      const order = env.peas.map((_, i) => i).sort((a, b) => ((a * 7 + 3) % env.peas.length) - ((b * 7 + 3) % env.peas.length));
      const chip = i => {
        const [cat, text] = env.peas[i];
        const placed = peasPlace[i];
        let cls = "c2-peas-chip";
        if (selectedChip === i) cls += " selected";
        if (peasChecked && placed) cls += placed === cat ? " right" : " wrong";
        return `<button type="button" class="${cls}" data-chip="${i}">${U.esc(text)}</button>`;
      };
      $("pool").innerHTML = order.filter(i => !peasPlace[i]).map(chip).join("") || "<span class='c2-small'>All cards placed.</span>";
      for (const bucket of U.qa(root, "[data-bucket]")) {
        bucket.querySelector(".c2-bucket-items").innerHTML = order.filter(i => peasPlace[i] === bucket.dataset.bucket).map(chip).join("");
      }
      if (peasChecked) {
        const placed = Object.keys(peasPlace).length;
        const right = Object.entries(peasPlace).filter(([i, b]) => env.peas[i][0] === b).length;
        $("peas-status").innerHTML = `${right}/${env.peas.length} correct${placed < env.peas.length ? ` · ${env.peas.length - placed} not placed` : ""}${right === env.peas.length ? " · <span class='c2-good'>PEAS complete</span>" : ""}`;
      } else $("peas-status").textContent = "";
    }

    function renderDims() {
      const key = answers();
      let right = 0;
      $("dims").innerHTML = DIMS.map(d => {
        const pick = picks[d.id];
        const ok = checked && pick && accepted(d.id, pick);
        if (ok) right += 1;
        const changed = twist && twist.changes[d.id] !== undefined;
        const feedback = checked
          ? `<div class="c2-dim-feedback ${ok ? "ok" : "no"}">
              <p><b>${ok ? "✓" : "✗"} ${changed ? "With this twist: " : ""}${key[d.id]}${env.accept && env.accept[d.id] && !changed ? ` (also defensible: ${env.accept[d.id].filter(v => v !== key[d.id]).join(", ")})` : ""}.</b> ${changed ? U.esc(twist.note || "This assumption changed the property.") : U.esc(env.why[d.id])}</p>
              <p><b>Counterexample:</b> ${U.esc(env.counter[d.id])}</p>
              <p><b>Design consequence:</b> ${U.esc(CONSEQUENCE[d.id][key[d.id]])}</p></div>`
          : "";
        return `<div class="c2-dim${changed && checked ? " changed" : ""}">
          <span class="c2-dim-label">${d.label}${changed && checked ? " <b class='c2-tag'>changed</b>" : ""}</span>
          <span class="c2-seg">${d.options.map(o => `<button type="button" data-dim="${d.id}" data-opt="${o}" class="${pick === o ? "selected" : ""}">${o}</button>`).join("")}</span>
          ${feedback}</div>`;
      }).join("");
      $("score").innerHTML = checked ? `${right}/7 correct${right === 7 ? " · <span class='c2-good'>excellent</span>" : ""}` : "";
      if (checked && right === 7 && !twist) solved.add(env.id);
      U.qa(root, "[data-solved]").forEach(i => (i.textContent = solved.has(i.dataset.solved) ? " ✓" : ""));
      $("tally").textContent = `Environments fully classified: ${solved.size}/${ENVS.length}`;
    }

    root.addEventListener("click", event => {
      const envButton = event.target.closest("[data-env]");
      if (envButton) return loadEnv(envButton.dataset.env);
      const chip = event.target.closest("[data-chip]");
      if (chip) {
        const i = Number(chip.dataset.chip);
        if (peasPlace[i]) delete peasPlace[i];
        else selectedChip = selectedChip === i ? null : i;
        peasChecked = false;
        return renderPeas();
      }
      const bucket = event.target.closest("[data-bucket]");
      if (bucket && selectedChip !== null) {
        peasPlace[selectedChip] = bucket.dataset.bucket;
        selectedChip = null;
        peasChecked = false;
        return renderPeas();
      }
      const dim = event.target.closest("[data-dim]");
      if (dim) {
        picks[dim.dataset.dim] = dim.dataset.opt;
        checked = false;
        return renderDims();
      }
      const tw = event.target.closest("[data-twist]");
      if (tw) {
        twist = tw.dataset.twist === "none" ? null : env.twists[Number(tw.dataset.twist)];
        U.qa(root, "[data-twist]").forEach(b => b.classList.toggle("selected", b === tw && twist));
        checked = false;
        if (twist) {
          const changes = Object.keys(twist.changes);
          $("banner").hidden = false;
          $("banner").innerHTML = `<b>Twist applied:</b> ${U.esc(twist.label)}. <b>What changed?</b> Re-check your seven selections, then press <em>Check classification</em>. ${changes.length ? "" : "<span class='c2-small'>(Hint: does any property have to change at all?)</span>"}`;
        } else $("banner").hidden = true;
        return renderDims();
      }
    });
    $("check-peas").addEventListener("click", () => {
      peasChecked = true;
      renderPeas();
    });
    $("check").addEventListener("click", () => {
      checked = true;
      renderDims();
      if (twist) {
        const changes = Object.keys(twist.changes);
        $("banner").innerHTML = `<b>Twist:</b> ${U.esc(twist.label)} → ${
          changes.length ? changes.map(c => `${DIMS.find(d => d.id === c).label} becomes <b>${twist.changes[c]}</b>`).join("; ") : "<b>no property changes</b>"
        }. ${twist.note ? U.esc(twist.note) : ""}`;
      }
    });
    $("clear").addEventListener("click", () => {
      picks = {};
      checked = false;
      renderDims();
    });

    loadEnv("chess");
    return () => {};
  };
})();
