/* Three styles of reinforcement learning (2.5): values, habits and a map, on the same small floor.
   Values: Q-learning. Habits: a softmax policy that is corrected once per try (REINFORCE with a running average).
   Map: the robot stores where each move leads and plans on that map; a move it has not tried yet looks interesting. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const N = 4, GOAL = 15, LIMIT = 40;
  const FLOOR = "SFFFFFHFFFFFHFFG";
  const MOVES = [{dx: -1, dy: 0, name: "left", deg: 180}, {dx: 0, dy: 1, name: "down", deg: 90}, {dx: 1, dy: 0, name: "right", deg: 0}, {dx: 0, dy: -1, name: "up", deg: 270}];
  const UNKNOWN = 8; // how interesting an untried move looks to the robot with the map
  const S = 64;
  const LANES = [
    {key: "values", title: "It learns values", name: "value-based: one number for every move", colour: "#5a49c6", use: "Atari games (DQN)"},
    {key: "habits", title: "It learns habits", name: "policy-based: which moves it likes", colour: "#c2571a", use: "robots and chat assistants"},
    {key: "map", title: "It learns a map", name: "model-based: where every move leads", colour: "#008c80", use: "chess and Go (MuZero)"},
  ];
  const STEPS = ["Chooses", "Gets", "Learns"];
  const num = v => (Math.abs(v) < 0.05 ? "0" : (v < 0 ? "−" : "") + U.fmt(Math.abs(v), Math.abs(Math.round(v) - v) < 0.05 ? 0 : 1));
  const plus = v => (v > 0 ? "+" : "") + num(v);
  const go = (s, a) => U.clamp((s % N) + MOVES[a].dx, 0, N - 1) + N * U.clamp(Math.floor(s / N) + MOVES[a].dy, 0, N - 1);
  const pickBest = (v, rand) => {
    const top = Math.max(...v);
    const l = [0, 1, 2, 3].filter(a => v[a] >= top - 1e-9);
    return l[Math.floor(rand() * l.length)];
  };

  /* Each learner has choose(s), learn(s, a, o) after a move, and finish(total) after a try. Each returns a text. */
  const values = rand => {
    const Q = new Float64Array(64);
    let tries = 0;
    const row = s => [0, 1, 2, 3].map(a => Q[s * 4 + a]);
    return {
      Q,
      choose(s) {
        const curious = rand() < 0.25 * Math.pow(0.95, tries);
        const a = curious ? Math.floor(rand() * 4) : pickBest(row(s), rand);
        return {a, why: curious ? "just to try it" : row(s)[a] ? `its highest number, ${num(row(s)[a])}` : "all numbers are equal"};
      },
      learn(s, a, o) {
        const old = Q[s * 4 + a];
        Q[s * 4 + a] += 0.5 * (o.r + 0.9 * (o.end ? 0 : Math.max(...row(o.to))) - old);
        return `one number: ${num(old)} → ${num(Q[s * 4 + a])}`;
      },
      finish() { tries += 1; return ""; },
      best: s => pickBest(row(s), () => 0),
    };
  };
  const habits = rand => {
    const P = new Float64Array(64);
    let usual = -15, path = [], total = 0;
    const like = s => {
      const e = [0, 1, 2, 3].map(a => Math.exp(P[s * 4 + a]));
      const z = e.reduce((x, y) => x + y);
      return e.map(v => v / z);
    };
    return {
      like,
      choose(s) {
        const p = like(s);
        let u = rand(), a = 0;
        while (a < 3 && u > p[a]) { u -= p[a]; a += 1; }
        return {a, why: `it likes it ${Math.round(p[a] * 100)}%`};
      },
      learn(s, a, o) {
        path.push(s * 4 + a);
        total += o.r;
        return "nothing yet, it waits for the end of the try";
      },
      finish() {
        const better = total >= usual;
        const push = U.clamp((total - usual) / 10, -3, 3);
        const text = `${plus(total)} in total, ${better ? "better" : "worse"} than usual: these moves become ${better ? "more" : "less"} likely`;
        usual += 0.1 * (total - usual);
        for (const k of new Set(path)) {
          const s = k >> 2, a = k & 3, p = like(s);
          for (let b = 0; b < 4; b += 1) P[s * 4 + b] += 0.2 * push * ((a === b ? 1 : 0) - p[b]);
        }
        this.judged = {squares: new Set(path.map(k => k >> 2)), better};
        path = [];
        total = 0;
        return text;
      },
      best: s => { const p = like(s); return p.indexOf(Math.max(...p)); },
    };
  };
  const mapper = rand => {
    const leads = new Int8Array(64).fill(-1);
    const kind = {0: "F"};
    let q;
    const plan = () => {
      const V = new Float64Array(16);
      q = (s, a) => {
        const t = leads[s * 4 + a];
        if (t < 0) return UNKNOWN;
        return kind[t] === "G" ? 20 : kind[t] === "H" ? -10 : -1 + 0.95 * V[t];
      };
      for (let i = 0; i < 40; i += 1) for (let s = 0; s < 16; s += 1) V[s] = Math.max(q(s, 0), q(s, 1), q(s, 2), q(s, 3));
    };
    const row = s => [0, 1, 2, 3].map(a => q(s, a));
    plan();
    return {
      kind, leads,
      choose(s) {
        const a = pickBest(row(s), rand);
        const way = this.route(s);
        return {a, why: leads[s * 4 + a] < 0 ? "not tried yet" : way.end === "table" ? `${way.path.length - 1} ${way.path.length === 2 ? "move" : "moves"} left on its plan` : "on its way to a new place"};
      },
      learn(s, a, o) {
        const before = leads[s * 4 + a], was = kind[o.to];
        leads[s * 4 + a] = o.to;
        kind[o.to] = o.to === GOAL ? "G" : o.end ? "H" : "F";
        plan();
        if (was && was !== kind[o.to]) return "it corrects its map: there is water now";
        if (before >= 0) return "nothing new, the map is right";
        return o.to === s ? "it draws a wall" : was ? "it draws a new way" : `it draws ${o.to === GOAL ? "the table" : o.end ? "a puddle" : "a new square"}`;
      },
      finish: () => "",
      best: s => pickBest(row(s), () => 0),
      /* The plan from here: along the best known moves, until the table or the first untried move. */
      route(s) {
        const path = [s];
        while (path.length < 14) {
          const a = pickBest(row(s), () => 0);
          const t = leads[s * 4 + a];
          if (t < 0) { path.push(go(s, a)); return {path, end: "new"}; }
          s = t;
          path.push(s);
          if (kind[s] === "G") return {path, end: "table"};
        }
        return {path, end: "lost"};
      },
    };
  };
  const MAKE = {values, habits, map: mapper};

  Ch2["rl-styles"] = function (root) {
    const calm = U.reducedMotion();
    root.classList.add("rl", "ls", "rs");
    root.innerHTML = `
      <div class="rl-bar">
        <button type="button" class="button-primary" data-r="move">One move</button>
        <button type="button" data-r="play">Play</button>
        <button type="button" data-r="ten">10 tries</button>
        <button type="button" data-r="fifty">50 tries</button>
        <button type="button" data-r="spill">Spill water on the route</button>
        <button type="button" data-r="reset">Start again</button>
      </div>
      <div class="ls-lanes">${LANES.map(l => `
        <section class="ls-lane" data-lane="${l.key}" style="--lane:${l.colour}">
          <h4><i></i>${l.title}</h4><p class="ls-sub">${l.name}</p>
          <svg viewBox="-7 -7 ${N * S + 14} ${N * S + 14}" role="img" aria-label="${l.title}: the floor with what this robot remembers"></svg>
          <p class="ls-sum" data-sum></p>
          <ol>${STEPS.map((s, i) => `<li data-k="${i}"><b>${s}</b><span></span></li>`).join("")}</ol>
          <p class="ls-use">Used for ${l.use}</p>
        </section>`).join("")}
      </div>
      <div class="rs-chart"><p><b>Deliveries in the last 10 tries</b> <span data-r="read"></span></p><svg role="img" aria-label="Line chart: deliveries in the last ten tries, one line for each robot"></svg></div>
      <p class="rl-status" role="status" data-r="status"></p>`;
    const $ = n => root.querySelector(`[data-r="${n}"]`);
    const chart = root.querySelector(".rs-chart svg");
    const box = key => root.querySelector(`[data-lane="${key}"]`);
    let floor, lanes, timer = 0, left = 0, game = 0, spilled = [], jobs = [], told, hover = 0;
    const mid = s => [(s % N) * S + S / 2, Math.floor(s / N) * S + S / 2];

    /* ---------- pictures ---------- */
    const puddle = (x, y) => `<ellipse cx="${x}" cy="${y}" rx="24" ry="18" fill="#5fb0e6"/><ellipse cx="${x - 3}" cy="${y - 3}" rx="13" ry="8" fill="#a5d6f4"/>`;
    const table = (x, y) => `${[[0, -1], [1, 0], [0, 1], [-1, 0]].map(([a, b]) => `<circle cx="${x + a * 22}" cy="${y + b * 22}" r="6" fill="#3a4f85"/>`).join("")}<circle cx="${x}" cy="${y}" r="18" fill="#fff" stroke="#c93a2b" stroke-width="3"/>`;
    const arrow = (x, y, deg, k, fill, opacity = 1) => `<path d="M-9 -2.6H2V-7.5L11 0L2 7.5V2.6H-9Z" transform="translate(${x} ${y}) rotate(${deg}) scale(${k})" fill="${fill}" opacity="${opacity}"/>`;
    const shade = v => {
      const t = U.clamp(v / 20, 0, 1);
      const a = [233, 226, 246], b = [90, 73, 198];
      return `rgb(${a.map((x, i) => Math.round(x + (b[i] - x) * t)).join(",")})`;
    };
    const drawFloor = key => {
      const L = lanes[key];
      let out = "";
      for (let s = 0; s < 16; s += 1) {
        const x = (s % N) * S, y = Math.floor(s / N) * S, [cx, cy] = mid(s);
        const known = key !== "map" || L.mind.kind[s];
        const wood = (s % N + Math.floor(s / N)) % 2 ? "#ecd8ba" : "#f1e0c6";
        let fill = key === "map" ? (known ? "#ffffff" : "#dfe6ee") : wood, extra = "";
        if (key === "map") {
          if (!known) extra = `<text x="${cx}" y="${cy + 7}" text-anchor="middle" class="rs-unknown">?</text>`;
          else if (L.mind.kind[s] === "H") extra = `<ellipse cx="${cx}" cy="${cy}" rx="24" ry="18" class="rs-ink water"/><path d="M${cx - 13} ${cy}q6 -6 13 0t13 0" class="rs-ink"/>`;
          else if (L.mind.kind[s] === "G") extra = `<circle cx="${cx}" cy="${cy}" r="19" class="rs-ink"/><circle cx="${cx}" cy="${cy}" r="13" class="rs-ink"/>`;
          else extra = MOVES.map((m, a) => (L.mind.leads[s * 4 + a] < 0 ? "" : L.mind.leads[s * 4 + a] === s ? `<path d="M${cx + m.dx * 29 - m.dy * 24} ${cy + m.dy * 29 - m.dx * 24}L${cx + m.dx * 29 + m.dy * 24} ${cy + m.dy * 29 + m.dx * 24}" class="rs-ink wall"/>` : `<path d="M${cx + m.dx * 12} ${cy + m.dy * 12}L${cx + m.dx * 26} ${cy + m.dy * 26}" class="rs-ink"/>`)).join("");
        } else if (floor[s] === "H") extra = puddle(cx, cy);
        else if (s === GOAL) extra = table(cx, cy);
        else if (key === "values") {
          const q = [0, 1, 2, 3].map(a => L.mind.Q[s * 4 + a]);
          if (q.some(v => v)) {
            const top = Math.max(...q);
            const ink = top > 9 ? "#fff" : "#1c2b4b";
            fill = top > 0 ? shade(top) : "#dccbb2";
            extra = `${arrow(cx, cy - 8, MOVES[L.mind.best(s)].deg, 1.15, ink)}<text x="${cx}" y="${cy + 22}" text-anchor="middle" class="rs-num" style="fill:${ink}">${num(top)}</text>`;
          }
        } else {
          const p = L.mind.like(s);
          extra = p.map((v, a) => arrow(cx + MOVES[a].dx * 15, cy + MOVES[a].dy * 15, MOVES[a].deg, 0.35 + 1.15 * v, "#c2571a", 0.25 + 0.75 * Math.min(1, v * 1.5))).join("");
          const j = L.mind.judged;
          if (j && L.flash && j.squares.has(s)) extra += `<rect x="${x + 3}" y="${y + 3}" width="${S - 6}" height="${S - 6}" rx="8" class="rs-judge ${j.better ? "up" : "down"}"/>`;
        }
        out += `<rect x="${x}" y="${y}" width="${S + 0.5}" height="${S + 0.5}" fill="${fill}" class="rs-tile"/>${extra}`;
      }
      if (key === "map") {
        const way = L.mind.route(L.over ? 0 : L.at);
        const line = way.path.map(mid);
        out += `<path d="M${line.map(p => p.join(" ")).join("L")}" class="rs-plan"/>${way.end === "new" ? `<circle cx="${line[line.length - 1][0]}" cy="${line[line.length - 1][1]}" r="6" class="rs-plan-end"/>` : ""}`;
      }
      box(key).querySelector("[data-l=floor]").innerHTML = out;
    };
    const stand = key => {
      const L = lanes[key];
      const [x, y] = mid(L.at);
      box(key).querySelector("[data-l=robot]").style.transform = `translate(${x - (L.at === GOAL ? 22 : 0)}px,${y + 20}px)`;
      box(key).querySelector("[data-l=body]").classList.toggle("wet", floor[L.at] === "H");
    };
    const pop = (key, r) => {
      const s = lanes[key].at;
      const [x, y] = mid(s);
      /* Above the robot; in the top row there is no room, so beside it. */
      const beside = s < N ? (s === N - 1 ? -42 : 42) : 0;
      box(key).querySelector("[data-l=pop]").innerHTML = `<text x="${U.clamp(x + beside, 22, N * S - 22)}" y="${beside ? y + 6 : y - 38}" text-anchor="middle" class="rs-pop ${r > 0 ? "good" : "bad"}">${plus(r)}</text>`;
    };
    const say = (key, k, text) => {
      U.qa(box(key), "li").forEach((li, i) => {
        li.classList.toggle("now", i === k);
        if (i > k) li.querySelector("span").innerHTML = "";
      });
      box(key).querySelector(`li[data-k="${k}"] span`).innerHTML = text;
    };
    const sums = () => LANES.forEach(l => {
      const d = lanes[l.key].log;
      const last = d.slice(-10);
      box(l.key).querySelector("[data-sum]").innerHTML = d.length ? `Try ${d.length}: delivered <b>${last.filter(Boolean).length} of ${last.length < 10 ? last.length : "the last 10"}</b>` : "First try";
    });

    /* ---------- the chart ---------- */
    const recent = (d, i) => { const l = d.slice(Math.max(0, i - 9), i + 1); return (l.filter(Boolean).length / l.length) * 10; };
    const drawChart = () => {
      const w = Math.max(320, chart.clientWidth || 900), h = 108, padL = 34, padR = 8, top = 10, floorY = h - 20;
      const most = Math.max(50, ...LANES.map(l => lanes[l.key].log.length));
      const X = i => padL + (i / most) * (w - padL - padR);
      const Y = v => floorY - (v / 10) * (floorY - top);
      chart.setAttribute("viewBox", `0 0 ${w} ${h}`);
      const gap = most > 400 ? 100 : most > 200 ? 50 : most > 100 ? 20 : 10;
      let out = [0, 5, 10].map(v => `<path d="M${padL} ${Y(v)}H${w - padR}" class="rs-grid"/><text x="${padL - 8}" y="${Y(v) + 4}" text-anchor="end" class="rs-tick">${v}</text>`).join("");
      for (let t = gap; t <= most; t += gap) out += `<text x="${X(t)}" y="${h - 4}" text-anchor="middle" class="rs-tick">${t === gap ? "try " : ""}${t}</text>`;
      spilled.forEach(at => { const x = X(at); out += `<path d="M${x} ${top - 4}V${floorY}" class="rs-spill"/><text x="${x - 6}" y="${Y(2.2)}" text-anchor="end" class="rs-tick">water spilled</text>`; });
      LANES.forEach((l, n) => {
        const d = lanes[l.key].log;
        if (!d.length) return;
        out += `<path d="M${d.map((_, i) => `${X(i + 1).toFixed(1)} ${(Y(recent(d, i)) + (n - 1) * 2.4).toFixed(1)}`).join("L")}" stroke="${l.colour}" class="rs-line"/>`;
      });
      if (hover > 0 && hover <= most) out += `<path d="M${X(hover)} ${top - 4}V${floorY}" class="rs-cross"/>`;
      chart.innerHTML = out;
      chart.readAt = px => U.clamp(Math.round(((px - padL) / (w - padL - padR)) * most), 1, most);
      $("read").innerHTML = LANES.map(l => {
        const d = lanes[l.key].log;
        const i = hover ? hover - 1 : d.length - 1;
        return `<span><i style="background:${l.colour}"></i>${l.title.replace("It learns ", "").replace("a map", "map")}${d.length && i < d.length ? ` <b>${Math.round(recent(d, i))}</b>` : ""}</span>`;
      }).join("") + (hover ? `<span>at try ${hover}</span>` : "");
    };
    chart.addEventListener("pointermove", e => { const b = chart.getBoundingClientRect(); if (chart.readAt) { hover = chart.readAt(e.clientX - b.left); drawChart(); } });
    chart.addEventListener("pointerleave", () => { hover = 0; drawChart(); });

    /* ---------- learning ---------- */
    const advance = key => {
      const L = lanes[key];
      if (L.over) { L.at = 0; L.over = false; L.steps = 0; L.flash = false; }
      const s = L.at;
      const c = L.mind.choose(s);
      const to = go(s, c.a);
      const end = to === GOAL || floor[to] === "H";
      const r = to === GOAL ? 20 : floor[to] === "H" ? -10 : -1;
      L.steps += 1;
      const tired = !end && L.steps >= LIMIT;
      let text = L.mind.learn(s, c.a, {to, r, end});
      if (end || tired) {
        L.over = true;
        text = L.mind.finish() || text;
        L.flash = key === "habits";
        L.log.push(to === GOAL);
      }
      return {s, a: c.a, why: c.why, to, r, text, over: L.over, tired};
    };
    /* One move of every robot, with its three steps shown one after the other. */
    const clear = () => { jobs.forEach(clearTimeout); jobs = []; LANES.forEach(l => { drawFloor(l.key); stand(l.key); }); sums(); };
    const move = ms => {
      clear();
      const waits = [0, 0.3, 0.62].map(t => (calm ? 0 : t * ms));
      for (const l of LANES) {
        const L = lanes[l.key];
        const fresh = L.over;
        const o = advance(l.key);
        const name = MOVES[o.a].name;
        const at = (i, f) => (waits[i] ? jobs.push(setTimeout(f, waits[i])) : f());
        box(l.key).querySelector("[data-l=pop]").innerHTML = "";
        if (fresh) { L.at = 0; stand(l.key); }
        say(l.key, 0, `<b>${name}</b>: ${o.why}`);
        at(1, () => { L.at = o.to; stand(l.key); pop(l.key, o.r); say(l.key, 1, `<b>${plus(o.r)}</b>${o.to === GOAL ? ", it delivers" : floor[o.to] === "H" ? ", it slips" : o.to === o.s ? ", it bumps into the wall" : " for a step"}`); });
        at(2, () => { drawFloor(l.key); say(l.key, 2, o.tired && l.key !== "habits" ? "the try is over after 40 moves" : o.text); sums(); if (o.over) { drawChart(); comment(); } });
      }
    };
    const quick = n => {
      jobs.forEach(clearTimeout);
      jobs = [];
      for (const l of LANES) {
        let o;
        for (let i = 0; i < n; i += 1) {
          do { o = advance(l.key); lanes[l.key].at = o.to; } while (!o.over);
        }
        say(l.key, 0, `<b>${MOVES[o.a].name}</b>: ${o.why}`);
        say(l.key, 1, `<b>${plus(o.r)}</b>${o.to === GOAL ? ", it delivers" : floor[o.to] === "H" ? ", it slips" : " for a step"}`);
        say(l.key, 2, o.text);
        box(l.key).querySelector("[data-l=pop]").innerHTML = "";
        drawFloor(l.key);
        stand(l.key);
      }
      sums();
      drawChart();
      comment();
    };
    /* The try from which a robot delivers five times in a row. */
    const ready = (d, from = 0) => { for (let i = from; i + 5 <= d.length; i += 1) if (d.slice(i, i + 5).every(Boolean)) return i - from + 1; return 0; };
    const comment = () => {
      const from = spilled.length ? spilled[spilled.length - 1] : 0;
      const done = LANES.map(l => ({l, t: ready(lanes[l.key].log, from)}));
      const count = done.filter(d => d.t).length;
      const tries = Math.min(...LANES.map(l => lanes[l.key].log.length)) - from;
      const stage = `${spilled.length}:${count}`;
      const label = d => `${d.l.key === "map" ? "the map" : d.l.key} from try ${d.t}`;
      const list = done.filter(d => d.t).sort((a, b) => a.t - b.t).map(label);
      const words = list.length > 1 ? `${list.slice(0, -1).join(", ")} and ${list[list.length - 1]}` : list[0];
      if (count === 3 && told !== stage) {
        told = stage;
        $("status").innerHTML = from ? `<b>All three deliver again.</b> Counted from the spill: ${words}.` : `<b>All three deliver reliably:</b> ${words}. Now spill water on the route.`;
      } else if (count && count < 3 && told !== stage) {
        told = stage;
        $("status").innerHTML = `${from ? "Counted from the spill, five deliveries in a row:" : "Five deliveries in a row:"} ${words}.`;
      } else if (from && !done[1].t && tries >= 60 && told !== `${stage}:late`) {
        told = `${stage}:late`;
        $("status").innerHTML = `<b>${tries} tries after the spill, the habits are still wrong.</b> This robot likes its old way so much that it almost never tries another one.`;
      }
    };
    const halt = () => { clearTimeout(timer); timer = 0; left = 0; root.classList.remove("ls-fast"); $("play").textContent = "Play"; };
    const play = () => { move(900); timer = setTimeout(play, 1000); };
    const many = () => {
      quick(1);
      left -= 1;
      timer = left > 0 ? setTimeout(many, calm ? 0 : 90) : setTimeout(halt, 120);
    };
    const spill = () => {
      halt();
      clear();
      /* The square that most robots cross, as long as a dry way is left. */
      const votes = {};
      for (const l of LANES) {
        let s = 0;
        const seen = new Set();
        while (seen.size < 16 && !seen.has(s)) {
          seen.add(s);
          s = go(s, lanes[l.key].mind.best(s));
          if (s === GOAL || floor[s] === "H") break;
          if (s) votes[s] = (votes[s] || 0) + (seen.has(s) ? 0 : 1);
        }
      }
      const dry = square => {
        const f = floor.map((v, i) => (i === square ? "H" : v));
        const seen = new Set([0]), queue = [0];
        while (queue.length) { const s = queue.shift(); if (s === GOAL) return true; for (let a = 0; a < 4; a += 1) { const t = go(s, a); if (f[t] !== "H" && !seen.has(t)) { seen.add(t); queue.push(t); } } }
        return false;
      };
      const square = Object.keys(votes).map(Number).filter(s => floor[s] === "F" && dry(s)).sort((a, b) => votes[b] - votes[a])[0];
      if (square === undefined) { $("status").innerHTML = "More water would block every way to the table. Press “Start again” for a dry floor."; return; }
      floor[square] = "H";
      const most = Math.max(...LANES.map(l => lanes[l.key].log.length));
      spilled.push(most);
      for (const l of LANES) {
        const L = lanes[l.key];
        while (L.log.length < most) { let o; do { o = advance(l.key); L.at = o.to; } while (!o.over); }
        L.at = 0; L.over = false; L.steps = 0; L.flash = false;
        drawFloor(l.key);
        stand(l.key);
      }
      told = "";
      drawChart();
      $("status").innerHTML = "<b>There is new water on the floor, and no robot knows it yet.</b> Which one finds a new way first? Press “10 tries”, then “50 tries”.";
    };
    const reset = () => {
      halt();
      jobs.forEach(clearTimeout);
      jobs = [];
      floor = FLOOR.split("");
      spilled = [];
      told = "";
      hover = 0;
      lanes = {};
      LANES.forEach((l, i) => {
        lanes[l.key] = {mind: MAKE[l.key](U.rng(FIRST + game * 101 + i * 7)), at: 0, steps: 0, over: false, log: []};
        box(l.key).querySelector("svg").innerHTML = `<rect x="-6" y="-6" width="${N * S + 12}" height="${N * S + 12}" rx="9" fill="${l.key === "map" ? "#9fb0c4" : "#35486f"}"/><g data-l="floor"></g><g data-l="robot" class="ls-robot"><g data-l="body" class="ls-body"><g transform="scale(.6)">${U.waiterSprite()}</g></g></g><g data-l="pop"></g>`;
        U.qa(box(l.key), "li").forEach(li => { li.classList.remove("now"); li.querySelector("span").innerHTML = ""; });
        drawFloor(l.key);
        stand(l.key);
      });
      sums();
      drawChart();
      $("status").innerHTML = "Same floor and same points: +20 for the table, −10 for a puddle, −1 for a step. Only the memory is different. Press “One move” a few times.";
    };
    const FIRST = 6202; // a typical run to start with, close to the middle result of 300 runs
    $("move").addEventListener("click", () => { halt(); move(1300); });
    $("play").addEventListener("click", () => { if (timer && !left) { halt(); return; } halt(); $("play").textContent = "Pause"; play(); });
    const burst = n => { halt(); clear(); left = n; root.classList.add("ls-fast"); many(); };
    $("ten").addEventListener("click", () => burst(10));
    $("fifty").addEventListener("click", () => burst(50));
    $("spill").addEventListener("click", spill);
    $("reset").addEventListener("click", () => { game += 1; reset(); });
    reset();
    const watch = new ResizeObserver(drawChart);
    watch.observe(chart);
    root.rs = {quick, spill, reset: g => { game = g; reset(); }, lanes: () => lanes, ready, floor: () => floor.join("")};
    return () => { halt(); jobs.forEach(clearTimeout); watch.disconnect(); };
  };
})();
