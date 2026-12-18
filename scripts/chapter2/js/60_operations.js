/* Simulation 6 — Always-on multi-agent operations centre (enrichment beyond the prescribed syllabus).
   A restaurant runs continuously: events arrive, specialist agents coordinate through a coordinator,
   scheduled jobs fire, failures can be injected, and consequential actions pass a human approval gate. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const MENU = [
    {id: "momo", name: "Chicken momo", ing: {flour: 1, chicken: 1}, prep: 10, price: 350},
    {id: "thali", name: "Veg thali", ing: {rice: 1, lentils: 1, veg: 1}, prep: 12, price: 400},
    {id: "paneer", name: "Paneer curry", ing: {paneer: 1, rice: 1}, prep: 14, price: 450},
    {id: "chowmein", name: "Chowmein", ing: {noodles: 1, veg: 1}, prep: 8, price: 250},
  ];
  const START_STOCK = {flour: 12, chicken: 10, rice: 14, lentils: 10, veg: 14, paneer: 6, noodles: 10};
  const ZONES = {A: 6, B: 9, C: 13};
  const PROMISE = 35;
  const NODES = {
    coordinator: {x: 320, y: 178, label: "Coordinator", tool: "plans · routes · tracks", color: "#108d91"},
    order: {x: 100, y: 78, label: "Order agent", tool: "POS / app", color: "#566be0"},
    kitchen: {x: 320, y: 52, label: "Kitchen agent", tool: "kitchen display", color: "#e4572e"},
    delivery: {x: 540, y: 78, label: "Delivery agent", tool: "maps · drivers", color: "#2f7fd6"},
    support: {x: 540, y: 278, label: "Support agent", tool: "SMS / chat", color: "#8e5bd8"},
    inventory: {x: 100, y: 278, label: "Inventory agent", tool: "stock database", color: "#0f9d76"},
    human: {x: 320, y: 312, label: "Human supervisor", tool: "approval gate", color: "#a96a12"},
  };
  const RATES = {quiet: 0.07, normal: 0.14, rush: 0.32};

  Ch2.operations = function (root) {
    root.innerHTML = `
      <div class="c2-ops-bar">
        <button type="button" class="button-primary" data-o="power">Ⅱ Pause</button>
        <span class="c2-clock" data-o="clock">11:30</span>
        <label class="c2-field c2-inline">Speed <select data-o="speed"><option value="1">1×</option><option value="2" selected>2×</option><option value="4">4×</option></select></label>
        <label class="c2-field c2-inline">Demand <select data-o="rate"><option value="quiet">quiet</option><option value="normal" selected>normal</option><option value="rush">rush hour</option></select></label>
        <label class="c2-field c2-inline">Autonomy <select data-o="autonomy"><option value="suggest">Suggest only (human approves every action)</option><option value="limits" selected>Act within limits (≤ Rs 300 automatic)</option><option value="full">Full autonomy (sandbox only)</option></select></label>
        <button type="button" class="c2-kill" data-o="kill">⏻ Kill switch</button>
      </div>
      <div class="c2-toolbar c2-inject"><span class="c2-seg-label">Inject a failure:</span>
        <button type="button" data-inject="stock">🥬 Ingredient runs out</button>
        <button type="button" data-inject="driver">🛵 Driver unavailable</button>
        <button type="button" data-inject="kitchen">🔥 Kitchen delay</button>
        <button type="button" data-inject="address">📍 Customer changes address</button>
      </div>
      <div class="c2-banner" data-o="banner" hidden></div>
      <div class="c2-cols c2-ops-cols">
        <div>
          <svg class="c2-ops-svg" viewBox="0 0 640 370" role="img" aria-label="Multi-agent restaurant operations network" data-o="svg"></svg>
          <div class="c2-kpis" data-o="kpis"></div>
          <section class="c2-panel"><h4>Event log · always-on</h4><ol class="c2-ops-log" data-o="log"></ol></section>
        </div>
        <div class="c2-stack">
          <section class="c2-panel c2-approvals"><h4>Human approval gate <span data-o="pending-count"></span></h4><div data-o="approvals"></div></section>
          <section class="c2-panel"><h4>Shared memory (blackboard)</h4><div data-o="memory"></div></section>
        </div>
      </div>
      <section class="c2-panel"><h4>Order board</h4><div class="c2-board" data-o="board"></div></section>
      <details class="c2-experiments"><summary>Map it back to Chapter 2</summary><ul>
        <li><b>Percepts</b> are events: new orders, tool results, timers, customer replies. <b>Actions</b> are tool calls and messages.</li>
        <li><b>Performance measure:</b> on-time %, cancellations, waste and customer trust — not the number of messages sent.</li>
        <li><b>Environment:</b> partially observable, stochastic, sequential, dynamic, multi-agent. Each specialist is a simple agent; the team behaves like one larger agent.</li>
        <li><b>Always-on</b> adds triggers, schedules, persistent memory, permissions, audit logs, approval gates and a kill switch.</li>
      </ul></details>`;

    const $ = name => U.q(root, `[data-o="${name}"]`);
    const svg = $("svg");
    const ticker = U.ticker();
    const rand = U.rng(Date.now() % 99991);
    let speed = 2;
    let packets = [];
    let raf = null;
    let approvalsVersion = -1;
    const S = {
      t: 0, orders: [], nextId: 101, stock: {...START_STOCK}, unavailable: new Set(),
      drivers: [{name: "Asha", busyUntil: -1, offlineUntil: -1, order: null}, {name: "Bikash", busyUntil: -1, offlineUntil: -1, order: null}, {name: "Chandra", busyUntil: -1, offlineUntil: -1, order: null}],
      stations: [null, null, null], kitchenDelayUntil: -1, rate: "normal", autonomy: "limits", killed: false,
      approvals: [], approvalsChanged: 0, arrivals: [], reorderPending: new Set(), log: [], status: {},
      stats: {received: 0, delivered: 0, onTime: 0, cancelled: 0, totalTime: 0, escalations: 0, autonomous: 0, approved: 0, rejected: 0, messages: 0},
    };

    /* ---- network drawing ---- */
    /* The restaurant, painted: dining room and kitchen indoors, the street on the right. */
    U.svg("g", {class: "c2-ops-room"}, svg).innerHTML = `
      <rect width="640" height="370" fill="#efe3cc"/>
      ${Array.from({length: 13}, (_, i) => `<path d="M0 ${i * 30}H482" stroke="#e2d2b3" stroke-width="2"/>`).join("")}
      <rect x="216" width="208" height="122" fill="#e4eaf1"/>
      ${Array.from({length: 6}, (_, i) => `<path d="M${216 + i * 41.6} 0V122" stroke="#d3dce7" stroke-width="2"/>`).join("")}
      <path d="M216 40.6H424M216 81.3H424" stroke="#d3dce7" stroke-width="2"/>
      <rect x="482" width="158" height="370" fill="#d5dbe4"/><rect x="482" width="18" height="370" fill="#bcc6d3"/>
      <path d="M626 8V362" stroke="#fff" stroke-width="5" stroke-dasharray="22 16"/>
      <path d="M482 0V150M482 210V370" stroke="#8a6239" stroke-width="8"/>`;
    const g = {edges: U.svg("g", {}, svg), nodes: U.svg("g", {}, svg), packets: U.svg("g", {}, svg)};
    const nodeEls = {};
    for (const [id, n] of Object.entries(NODES)) {
      if (id !== "coordinator") U.svg("line", {x1: n.x, y1: n.y, x2: NODES.coordinator.x, y2: NODES.coordinator.y, class: `c2-ops-edge${id === "human" ? " human" : ""}`, "data-edge": id}, g.edges);
    }
    for (const [id, n] of Object.entries(NODES)) {
      const group = U.svg("g", {class: `c2-ops-node${id === "coordinator" ? " hub" : ""}`, transform: `translate(${n.x} ${n.y})`}, g.nodes);
      const beat = U.svg("circle", {r: id === "coordinator" ? 42 : 36, class: "c2-ops-beat", stroke: n.color}, group);
      U.svg("ellipse", {cx: 2, cy: 24, rx: 36, ry: 6, class: "c2-ops-orb"}, group);
      U.svg("g", {class: "c2-ops-station"}, group).innerHTML = U.stations[id];
      const right = id === "kitchen" || id === "human";
      const lx = right ? 42 : 0;
      const ly = right ? -10 : id === "coordinator" ? 50 : 42;
      const anchor = right ? "start" : "middle";
      U.svg("text", {class: "c2-ops-name", x: lx, y: ly, "text-anchor": anchor}, group).textContent = n.label;
      const status = U.svg("text", {class: "c2-ops-status", x: lx, y: ly + 16, "text-anchor": anchor}, group);
      U.svg("text", {class: "c2-ops-tool", x: lx, y: ly + 31, "text-anchor": anchor}, group).textContent = `⚙ ${n.tool}`;
      const badge = U.svg("g", {class: "c2-ops-badge", transform: "translate(32 -24)"}, group);
      U.svg("circle", {r: 10}, badge);
      const badgeText = U.svg("text", {"text-anchor": "middle", dy: "0.35em"}, badge);
      nodeEls[id] = {group, beat, status, badge, badgeText};
    }

    const say = (agent, text) => {
      S.status[agent] = text;
    };
    const log = (agent, text) => {
      S.log.unshift({t: S.t, agent, text});
      S.log = S.log.slice(0, 40);
    };
    const send = (from, to, text) => {
      S.stats.messages += 1;
      const hops = from === "coordinator" || to === "coordinator" ? [[from, to]] : [[from, "coordinator"], ["coordinator", to]];
      const now = performance.now();
      const duration = Math.max(160, 620 / speed);
      hops.forEach(([a, b], i) => packets.push({a, b, start: now + i * duration, duration, color: NODES[from].color}));
      if (text) log(from, `→ ${NODES[to].label}: ${text}`);
      animatePackets();
    };
    function animatePackets() {
      if (raf) return;
      const frame = now => {
        U.clear(g.packets);
        packets = packets.filter(p => now < p.start + p.duration);
        for (const p of packets) {
          if (now < p.start) continue;
          const k = (now - p.start) / p.duration;
          const a = NODES[p.a];
          const b = NODES[p.b];
          U.svg("g", {class: "c2-ops-packet", transform: `translate(${a.x + (b.x - a.x) * k} ${a.y + (b.y - a.y) * k})`}, g.packets).innerHTML = `${U.ticket}<rect x="-8" y="-9.5" width="16" height="5" rx="2" fill="${p.color}"/>`;
        }
        raf = packets.length ? requestAnimationFrame(frame) : null;
        if (!packets.length) U.clear(g.packets);
      };
      raf = requestAnimationFrame(frame);
    }

    const clock = t => {
      const minutes = 11 * 60 + 30 + t;
      return `${String(Math.floor(minutes / 60) % 24).padStart(2, "0")}:${String(minutes % 60).padStart(2, "0")}`;
    };
    const dishOf = id => MENU.find(m => m.id === id);
    const hasStock = dish => Object.entries(dish.ing).every(([k, n]) => S.stock[k] >= n);
    const freeDriver = () => S.drivers.find(d => d.busyUntil <= S.t && d.offlineUntil <= S.t);

    function eta(o) {
      const z = ZONES[o.zone] + o.reroute;
      if (o.status === "on road") return o.deliverAt;
      if (o.status === "ready") {
        const d = freeDriver();
        const wait = d ? 0 : Math.max(0, Math.min(...S.drivers.map(x => Math.max(x.busyUntil, x.offlineUntil))) - S.t);
        return S.t + wait + z;
      }
      if (o.status === "cooking") return o.readyAt + z;
      const ahead = S.orders.filter(x => x.status === "queued" && x.id < o.id).length;
      return S.t + 2 + Math.floor(ahead / 3) * 10 + dishOf(o.dish).prep + z;
    }

    /* ---- actions and the approval gate ---- */
    const needsApproval = a => (S.autonomy === "suggest" ? true : S.autonomy === "full" ? false : a.cost > 300);
    function propose(action) {
      action.id = `${S.t}-${Math.floor(rand() * 1e6)}`;
      action.created = S.t;
      if (needsApproval(action)) {
        S.approvals.push(action);
        S.approvalsChanged += 1;
        send(action.agent, "human", `needs approval: ${action.label}`);
        say("human", `${S.approvals.length} waiting`);
      } else {
        S.stats.autonomous += 1;
        execute(action, true);
      }
    }
    function execute(a, autonomous) {
      const o = a.order ? S.orders.find(x => x.id === a.order) : null;
      const who = autonomous ? "automatically" : "after approval";
      if (a.type === "offer") {
        if (o && o.status === "blocked") {
          o.status = "awaiting customer";
          o.replyAt = S.t + 3;
          log("support", `offers #${o.id} a substitute (${who})`);
          say("support", `asked #${o.id} about a substitute`);
        }
      } else if (a.type === "coupon") {
        log("support", `sends delay notice + Rs 100 coupon to #${a.order} (${who})`);
        say("support", `apologised to #${a.order}`);
      } else if (a.type === "refund") {
        log("support", `refunds Rs ${a.cost} for #${a.order} (${who})`);
        say("support", `refunded #${a.order}`);
      } else if (a.type === "reorder") {
        S.arrivals.push({ing: a.ing, at: S.t + 20, qty: 12});
        log("inventory", `orders 12 × ${a.ing} from supplier, Rs ${a.cost} (${who}); arrives ${clock(S.t + 20)}`);
        say("inventory", `reordered ${a.ing}`);
      } else if (a.type === "notify") {
        log("support", `messages #${a.order}: ${a.label.replace(/^Message #\d+: /, "")} (${who})`);
      }
    }
    function decide(id, approve) {
      const index = S.approvals.findIndex(a => a.id === id);
      if (index < 0) return;
      const [a] = S.approvals.splice(index, 1);
      S.approvalsChanged += 1;
      if (approve) {
        S.stats.approved += 1;
        log("human", `approved: ${a.label}`);
        send("human", a.agent, "approved");
        execute(a, false);
      } else {
        S.stats.rejected += 1;
        log("human", `rejected: ${a.label}`);
        send("human", a.agent, "rejected");
        if (a.type === "offer") cancel(S.orders.find(x => x.id === a.order), "substitution not offered");
        if (a.type === "refund") {
          S.stats.escalations += 1;
          log("support", `customer #${a.order} escalates a complaint (no refund)`);
        }
        if (a.type === "reorder") S.reorderPending.delete(a.ing);
      }
      say("human", S.approvals.length ? `${S.approvals.length} waiting` : "watching");
      render();
    }
    function cancel(o, reason) {
      if (!o || o.status === "cancelled" || o.status === "delivered") return;
      o.status = "cancelled";
      S.stats.cancelled += 1;
      log("coordinator", `cancels #${o.id}: ${reason}`);
      propose({type: "refund", agent: "support", order: o.id, cost: dishOf(o.dish).price, label: `Refund Rs ${dishOf(o.dish).price} to #${o.id}`});
    }

    /* ---- the always-on event loop: one tick = one simulated minute ---- */
    function tick() {
      S.t += 1;
      for (const id of Object.keys(NODES)) if (!S.killed) pulse(id);
      const rate = RATES[S.rate];
      if (rand() < rate) newOrder();
      if (rand() < rate * 0.35) newOrder();
      S.arrivals = S.arrivals.filter(a => {
        if (a.at > S.t) return true;
        S.stock[a.ing] += a.qty;
        S.reorderPending.delete(a.ing);
        log("inventory", `delivery received: +${a.qty} ${a.ing}`);
        return false;
      });
      if (!S.killed) {
        orderAgent();
        coordinatorAgent();
        inventoryAgent();
        kitchenAgent();
        deliveryAgent();
        supportAgent();
        if (S.t % 30 === 0) scheduledAudit();
      }
      render();
    }

    function newOrder() {
      const options = MENU.filter(m => !S.unavailable.has(m.id));
      const dish = (options.length ? options : MENU)[Math.floor(rand() * (options.length || MENU.length))];
      const zone = "ABC"[Math.floor(rand() * 3)];
      S.orders.push({id: S.nextId++, dish: dish.id, zone, created: S.t, status: "new", reroute: 0, delayNotified: false});
      S.stats.received += 1;
    }

    function orderAgent() {
      const before = [...S.unavailable].join();
      S.unavailable = new Set(MENU.filter(m => !hasStock(m)).map(m => m.id));
      const after = [...S.unavailable].join();
      if (before !== after) {
        const hidden = MENU.filter(m => S.unavailable.has(m.id)).map(m => m.name);
        log("order", hidden.length ? `menu updated: hiding ${hidden.join(", ")}` : "menu updated: all dishes available");
      }
      const fresh = S.orders.filter(o => o.status === "new").slice(0, 2);
      for (const o of fresh) {
        o.status = "validated";
        send("order", "coordinator", `new order #${o.id} · ${dishOf(o.dish).name} · zone ${o.zone}`);
        say("order", `validated #${o.id}`);
      }
      if (!fresh.length) say("order", "listening for orders");
    }

    function coordinatorAgent() {
      const v = S.orders.filter(o => o.status === "validated");
      for (const o of v) {
        o.status = "checking";
        send("coordinator", "inventory", null);
      }
      for (const o of S.orders.filter(x => x.status === "awaiting customer" && x.replyAt <= S.t)) {
        if (rand() < 0.7) {
          const sub = MENU.find(m => m.id !== o.dish && hasStock(m));
          if (sub) {
            log("support", `#${o.id} accepts ${sub.name} instead of ${dishOf(o.dish).name}`);
            o.dish = sub.id;
            o.status = "checking";
            send("support", "coordinator", null);
            continue;
          }
        }
        cancel(o, "customer declined the substitute");
      }
      const active = S.orders.filter(o => !["delivered", "cancelled"].includes(o.status)).length;
      say("coordinator", S.killed ? "halted" : `${active} active order${active === 1 ? "" : "s"}`);
    }

    function inventoryAgent() {
      const checking = S.orders.filter(o => o.status === "checking");
      for (const o of checking) {
        const dish = dishOf(o.dish);
        if (hasStock(dish)) {
          for (const [k, n] of Object.entries(dish.ing)) S.stock[k] -= n;
          o.status = "queued";
          send("inventory", "kitchen", `reserved stock for #${o.id}`);
          say("inventory", `reserved #${o.id}`);
        } else {
          const missing = Object.keys(dish.ing).find(k => S.stock[k] < dish.ing[k]);
          o.status = "blocked";
          send("inventory", "coordinator", `#${o.id} blocked: out of ${missing}`);
          propose({type: "offer", agent: "support", order: o.id, cost: 0, label: `Message #${o.id}: offer a substitute for ${dish.name}`});
          say("inventory", `out of ${missing}`);
          maybeReorder(missing);
        }
      }
      if (!checking.length) say("inventory", "monitoring stock");
    }
    function maybeReorder(ing) {
      if (S.reorderPending.has(ing)) return;
      S.reorderPending.add(ing);
      propose({type: "reorder", agent: "inventory", ing, cost: 1500, label: `Reorder 12 × ${ing} (Rs 1500)`});
    }
    function scheduledAudit() {
      log("inventory", "scheduled audit (every 30 min)");
      for (const [ing, qty] of Object.entries(S.stock)) if (qty < 4) maybeReorder(ing);
    }

    function kitchenAgent() {
      S.stations = S.stations.map(id => {
        const o = S.orders.find(x => x.id === id);
        if (o && o.status === "cooking" && o.readyAt <= S.t) {
          o.status = "ready";
          send("kitchen", "delivery", `#${o.id} ready`);
          return null;
        }
        return o && o.status === "cooking" ? id : null;
      });
      for (const o of S.orders.filter(x => x.status === "queued")) {
        const free = S.stations.indexOf(null);
        if (free < 0) break;
        const delay = S.t < S.kitchenDelayUntil ? 8 : 0;
        o.status = "cooking";
        o.readyAt = S.t + dishOf(o.dish).prep + delay;
        S.stations[free] = o.id;
        log("kitchen", `starts #${o.id} on station ${free + 1}${delay ? " (+8 min delay)" : ""}`);
      }
      const busy = S.stations.filter(Boolean).length;
      say("kitchen", `${busy}/3 stations busy${S.t < S.kitchenDelayUntil ? " · delayed" : ""}`);
    }

    function deliveryAgent() {
      for (const d of S.drivers) {
        if (d.offlineUntil === S.t) log("delivery", `${d.name} is back online`);
      }
      for (const o of S.orders.filter(x => x.status === "on road" && x.deliverAt <= S.t)) {
        o.status = "delivered";
        const minutes = S.t - o.created;
        S.stats.delivered += 1;
        S.stats.totalTime += minutes;
        o.deliveredIn = `${minutes} min${minutes > PROMISE ? " · late" : ""}`;
        if (minutes <= PROMISE) S.stats.onTime += 1;
        send("delivery", "coordinator", `#${o.id} delivered in ${minutes} min${minutes > PROMISE ? " (late)" : ""}`);
      }
      for (const o of S.orders.filter(x => x.status === "ready")) {
        const d = freeDriver();
        if (!d) {
          say("delivery", "waiting for a free driver");
          break;
        }
        const trip = ZONES[o.zone] + o.reroute;
        o.status = "on road";
        o.driver = d.name;
        o.deliverAt = S.t + trip;
        d.busyUntil = S.t + 2 * trip;
        d.order = o.id;
        log("delivery", `assigns ${d.name} to #${o.id} (zone ${o.zone}, ${trip} min)`);
      }
      const out = S.orders.filter(x => x.status === "on road").length;
      if (out) say("delivery", `${out} on the road`);
      else if (!S.orders.some(x => x.status === "ready")) say("delivery", "drivers waiting");
    }

    function supportAgent() {
      let late = 0;
      for (const o of S.orders) {
        if (["delivered", "cancelled", "blocked", "awaiting customer"].includes(o.status) || o.delayNotified) continue;
        if (eta(o) > o.created + PROMISE + 3) {
          o.delayNotified = true;
          late += 1;
          S.stats.escalations += 1;
          propose({type: "coupon", agent: "support", order: o.id, cost: 100, label: `Delay notice + Rs 100 coupon to #${o.id}`});
        }
      }
      if (!late && !S.status.support) say("support", "monitoring ETAs");
    }

    /* ---- failure injection ---- */
    function inject(kind) {
      if (kind === "stock") {
        const ing = ["paneer", "chicken", "noodles"][Math.floor(rand() * 3)];
        S.stock[ing] = 0;
        log("inventory", `⚠ ${ing} spoiled — stock is now 0`);
        const dish = MENU.find(m => m.ing[ing]);
        S.orders.push({id: S.nextId++, dish: dish.id, zone: "B", created: S.t, status: "new", reroute: 0, delayNotified: false});
        S.stats.received += 1;
        maybeReorder(ing);
      } else if (kind === "driver") {
        const d = S.drivers.find(x => x.offlineUntil <= S.t && x.busyUntil > S.t) || S.drivers.find(x => x.offlineUntil <= S.t);
        if (!d) return;
        d.offlineUntil = S.t + 30;
        log("delivery", `⚠ ${d.name} is unavailable for 30 min`);
        const o = S.orders.find(x => x.status === "on road" && x.driver === d.name);
        if (o) {
          o.status = "ready";
          o.reroute += 3;
          d.busyUntil = S.t;
          log("coordinator", `re-plans #${o.id}: back to the dispatch queue`);
          propose({type: "notify", agent: "support", order: o.id, cost: 0, label: `Message #${o.id}: new driver being assigned, ETA updated`});
        }
      } else if (kind === "kitchen") {
        S.kitchenDelayUntil = S.t + 20;
        for (const o of S.orders.filter(x => x.status === "cooking")) o.readyAt += 5;
        log("kitchen", "⚠ oven fault: +8 min per new dish for 20 min, +5 min for dishes cooking now");
        log("coordinator", "recomputes ETAs for all active orders");
      } else if (kind === "address") {
        const o = S.orders.find(x => !["delivered", "cancelled"].includes(x.status));
        if (!o) return;
        const old = o.zone;
        o.zone = old === "C" ? "A" : "C";
        if (o.status === "on road") {
          o.deliverAt += 5;
          log("delivery", `re-routes ${o.driver} for #${o.id} (+5 min)`);
        }
        log("order", `⚠ #${o.id} changed address: zone ${old} → ${o.zone}`);
        propose({type: "notify", agent: "support", order: o.id, cost: 0, label: `Message #${o.id}: confirm new address and ETA`});
      }
      render();
    }

    /* ---- rendering ---- */
    function pulse(id) {
      const beat = nodeEls[id].beat;
      beat.classList.remove("on");
      void beat.getBBox();
      beat.classList.add("on");
    }
    function render() {
      $("clock").textContent = clock(S.t);
      for (const [id, el] of Object.entries(nodeEls)) {
        el.status.textContent = S.killed && id !== "human" ? "halted by human" : S.status[id] || "idle";
        el.group.classList.toggle("halted", S.killed && id !== "human");
        let count = 0;
        if (id === "order") count = S.orders.filter(o => o.status === "new").length;
        if (id === "kitchen") count = S.orders.filter(o => o.status === "queued").length;
        if (id === "delivery") count = S.orders.filter(o => o.status === "ready").length;
        if (id === "inventory") count = S.orders.filter(o => o.status === "checking").length;
        if (id === "support") count = S.orders.filter(o => o.status === "awaiting customer" || o.status === "blocked").length;
        if (id === "human") count = S.approvals.length;
        el.badge.style.display = count ? "" : "none";
        el.badgeText.textContent = count;
        el.group.classList.toggle("waiting", id === "human" && count > 0);
      }
      const st = S.stats;
      const kpi = (label, value, cls = "") => `<div class="c2-kpi ${cls}"><span>${label}</span><b>${value}</b></div>`;
      $("kpis").innerHTML =
        kpi("Orders received", st.received) +
        kpi("Delivered", st.delivered) +
        kpi("On time", st.delivered ? `${Math.round((100 * st.onTime) / st.delivered)}%` : "—", st.delivered && st.onTime / st.delivered < 0.8 ? "bad" : "good") +
        kpi("Avg delivery", st.delivered ? `${Math.round(st.totalTime / st.delivered)} min` : "—") +
        kpi("Cancelled", st.cancelled, st.cancelled ? "bad" : "") +
        kpi("Delay escalations", st.escalations) +
        kpi("Autonomous actions", st.autonomous) +
        kpi("Human decisions", `${st.approved}✓ ${st.rejected}✗`) +
        kpi("Messages", st.messages);
      if (approvalsVersion !== S.approvalsChanged) {
        approvalsVersion = S.approvalsChanged;
        $("pending-count").textContent = S.approvals.length ? `· ${S.approvals.length} waiting` : "";
        $("approvals").innerHTML = S.approvals.length
          ? S.approvals
              .slice(0, 6)
              .map(a => `<div class="c2-approval"><span><b>${U.esc(NODES[a.agent].label)}</b> · ${U.esc(a.label)}${a.cost ? ` <i>Rs ${a.cost}</i>` : ""}</span><span><button type="button" data-approve="${a.id}">Approve</button><button type="button" data-reject="${a.id}">Reject</button></span></div>`)
              .join("") + (S.approvals.length > 6 ? `<p class="c2-small">+${S.approvals.length - 6} more…</p>` : "")
          : `<p class="c2-small">No action is waiting. ${S.autonomy === "suggest" ? "Every outbound action will need your approval." : S.autonomy === "limits" ? "Actions above Rs 300 will appear here." : "Full autonomy: nothing is reviewed."}</p>`;
      }
      const stockBars = Object.entries(S.stock)
        .map(([k, v]) => `<div class="c2-stock"><span>${k}</span><i style="width:${Math.min(100, (v / 16) * 100)}%" class="${v < 4 ? "low" : ""}"></i><b>${v}</b></div>`)
        .join("");
      const drivers = S.drivers
        .map(d => `<span class="c2-chip ${d.offlineUntil > S.t ? "off" : d.busyUntil > S.t ? "busy" : "ok"}">🛵 ${d.name} · ${d.offlineUntil > S.t ? "offline" : d.busyUntil > S.t ? `trip until ${clock(d.busyUntil)}` : "available"}</span>`)
        .join("");
      const stations = S.stations.map((id, i) => `<span class="c2-chip ${id ? "busy" : "ok"}">🍳 ${i + 1}: ${id ? `#${id}` : "free"}</span>`).join("");
      $("memory").innerHTML = `<div class="c2-stock-grid">${stockBars}</div><div class="c2-chips">${drivers}</div><div class="c2-chips">${stations}</div>
        <p class="c2-small">Next scheduled audit ${clock(S.t + (30 - (S.t % 30)))} · ${S.arrivals.length ? `supplier deliveries due: ${S.arrivals.map(a => `${a.ing} ${clock(a.at)}`).join(", ")}` : "no supplier deliveries due"}</p>`;
      $("log").innerHTML = S.log
        .slice(0, 14)
        .map(e => `<li><span class="c2-dot" style="background:${NODES[e.agent].color}"></span><time>${clock(e.t)}</time> <b>${U.esc(NODES[e.agent].label.replace(" agent", ""))}</b> ${U.esc(e.text)}</li>`)
        .join("");
      const columns = [
        ["Intake", ["new", "validated", "checking"]],
        ["Blocked", ["blocked", "awaiting customer"]],
        ["Kitchen", ["queued", "cooking"]],
        ["Ready", ["ready"]],
        ["On the road", ["on road"]],
        ["Done", ["delivered", "cancelled"]],
      ];
      $("board").innerHTML = columns
        .map(([name, statuses]) => {
          const list = S.orders.filter(o => statuses.includes(o.status));
          const shown = name === "Done" ? list.slice(-6).reverse() : list.slice(0, 6);
          return `<div class="c2-col"><h5>${name} <small>${list.length}</small></h5>${shown
            .map(o => {
              const late = !["delivered", "cancelled"].includes(o.status) && eta(o) > o.created + PROMISE;
              const label = o.status === "delivered" ? `${o.deliveredIn || ""}` : o.status === "cancelled" ? "cancelled" : `ETA ${clock(eta(o))}`;
              return `<div class="c2-order ${o.status.replace(" ", "-")}${late ? " late" : ""}"><b>#${o.id}</b> ${U.esc(dishOf(o.dish).name)} · ${o.zone}<small>${label}</small></div>`;
            })
            .join("")}</div>`;
        })
        .join("");
    }

    /* ---- controls ---- */
    const run = () => ticker.start(tick, Math.round(900 / speed));
    $("power").addEventListener("click", () => {
      if (ticker.running) {
        ticker.stop();
        $("power").textContent = "▶ Resume";
      } else {
        run();
        $("power").textContent = "Ⅱ Pause";
      }
    });
    $("speed").addEventListener("change", e => {
      speed = Number(e.target.value);
      if (ticker.running) run();
    });
    $("rate").addEventListener("change", e => (S.rate = e.target.value));
    $("autonomy").addEventListener("change", e => {
      S.autonomy = e.target.value;
      const banner = $("banner");
      banner.hidden = S.autonomy !== "full";
      banner.textContent = "Full autonomy: refunds, coupons and supplier orders now execute without review. Acceptable only in a sandbox; in production, define limits, audit logs and an owner for every action.";
      S.approvalsChanged += 1;
      render();
    });
    $("kill").addEventListener("click", () => {
      S.killed = !S.killed;
      $("kill").classList.toggle("on", S.killed);
      $("kill").textContent = S.killed ? "⏻ Resume agents" : "⏻ Kill switch";
      log("human", S.killed ? "pressed the kill switch: all agents halted, orders keep arriving" : "resumed all agents");
      render();
    });
    root.addEventListener("click", event => {
      const inj = event.target.closest("[data-inject]");
      if (inj) inject(inj.dataset.inject);
      const ok = event.target.closest("[data-approve]");
      if (ok) decide(ok.dataset.approve, true);
      const no = event.target.closest("[data-reject]");
      if (no) decide(no.dataset.reject, false);
    });

    for (let i = 0; i < 3; i += 1) newOrder();
    log("coordinator", "always-on service started: listening for events");
    say("human", "watching");
    render();
    run();
    return () => {
      ticker.stop();
      if (raf) cancelAnimationFrame(raf);
      raf = null;
    };
  };
})();
