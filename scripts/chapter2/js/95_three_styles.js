/* Three styles of learning (2.5): the same waiter robot learns from answers, from patterns and from points.
   Above each board is what happens in the restaurant, on the board is what the robot keeps in its head.
   All three really learn while the class watches: a perceptron, k-means and Q-learning on a corridor. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const STEPS = ["Sees", "Decides", "Gets back", "Changes"];
  const LANES = [
    {key: "answers", title: "Learning from answers", name: "supervised learning", use: "spam filters, reading handwriting"},
    {key: "patterns", title: "Learning from patterns", name: "unsupervised learning", use: "customer groups, unusual payments"},
    {key: "points", title: "Learning from points", name: "reinforcement learning", use: "game players, robot control"},
  ];
  const STAGE = [
    "Each robot meets something new. The three robots have different jobs.",
    "Each robot decides with what it knows so far. At the beginning that is almost nothing.",
    "<b>Here the three styles differ.</b> One robot hears the right answer, one hears nothing, and one gets points.",
    "Each robot changes a little. This change is the learning, and it stays for the next round.",
  ];
  const BOX = {x: 8, y: 112, w: 304, h: 160}; // the board under the restaurant
  const num = v => (Math.abs(v) < 0.05 ? "0" : (v < 0 ? "−" : "") + U.fmt(Math.abs(v), Math.abs(v % 1) < 0.05 ? 0 : 1));
  const plus = v => (v > 0 ? "+" : "") + num(v);
  const bubble = (x, y, text, {side = "left", kind = ""} = {}) => {
    const w = Math.max(34, text.length * 7.8 + 18);
    const left = side === "left" ? x : x - w;
    const tail = side === "left" ? `M${x + 10} ${y + 25}l-7 9l15 -9z` : `M${x - 10} ${y + 25}l7 9l-15 -9z`;
    return `<g class="ls-bubble ${kind}"><path d="${tail}"/><rect x="${left}" y="${y}" width="${w}" height="26" rx="12"/><text x="${left + w / 2}" y="${y + 17.5}" text-anchor="middle">${text}</text></g>`;
  };

  /* ---------- 1. Answers: a perceptron that names dishes ---------- */
  const answers = (svg, seed) => {
    const rand = U.rng(seed);
    const NAMES = {1: "sel roti", "-1": "momo"};
    const X = c => BOX.x + 12 + c * (BOX.w - 24);
    const Y = s => BOX.y + BOX.h - 12 - s * (BOX.h - 24);
    let w = [-0.45, 0.9, 0.02]; // the first border is a poor guess
    let shown = w.slice(), dish = null, guess = 0, frame = 0;
    const old = [], results = [];
    const side = (v, c, s) => v[0] * (c - 0.5) + v[1] * (s - 0.5) + v[2];
    const draw = (kind, c, s, scale = 1) => (kind > 0 ? U.selRotiSprite((0.42 + 0.62 * s) * scale, 0.35 + 0.65 * c) : U.momoSprite((0.42 + 0.62 * s) * scale, c));
    /* The half of the board where the border says "sel roti". */
    const half = (v, sign) => {
      const corners = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([c, s]) => [c * 1.08 - 0.04, s * 1.16 - 0.08]);
      const out = [];
      corners.forEach((p, i) => {
        const q = corners[(i + 1) % 4];
        const a = side(v, ...p) * sign, b = side(v, ...q) * sign;
        if (a >= 0) out.push(p);
        if (a * b < 0) out.push([p[0] + ((q[0] - p[0]) * a) / (a - b), p[1] + ((q[1] - p[1]) * a) / (a - b)]);
      });
      return out.map(([c, s]) => [X(c), Y(s)]);
    };
    svg.innerHTML = `
      <clipPath id="ls-clip"><rect x="${BOX.x}" y="${BOX.y}" width="${BOX.w}" height="${BOX.h}" rx="10"/></clipPath>
      <path d="M8 96H312" class="ls-floor"/><path d="M128 84h64v12h-64z" fill="#a8784c"/><path d="M122 78h76v7h-76z" fill="#c99867"/>
      <g transform="translate(42 94) scale(.98)">${U.waiterSprite({tray: false})}</g>
      <g transform="translate(284 96) scale(.86)">${U.guestSprite(3, {shirt: "#f7f9fc", chef: true})}</g>
      <g data-l="dish"></g><g data-l="talk"></g>
      <rect x="${BOX.x}" y="${BOX.y}" width="${BOX.w}" height="${BOX.h}" rx="10" class="ls-board"/>
      <g clip-path="url(#ls-clip)"><path data-l="roti" class="ls-roti"/><path data-l="border" class="ls-border"/><g data-l="old"></g><g data-l="names"></g></g>
      <text x="${BOX.x + BOX.w / 2}" y="${BOX.y + BOX.h + 15}" text-anchor="middle" class="ls-axis">pale → brown</text>
      <text transform="translate(${BOX.x - 4} ${BOX.y + BOX.h / 2}) rotate(-90)" text-anchor="middle" class="ls-axis">small → big</text>`;
    const $ = n => svg.querySelector(`[data-l="${n}"]`);
    const paint = () => {
      const yes = half(shown, 1);
      $("roti").setAttribute("d", yes.length > 2 ? `M${yes.map(p => p.map(v => v.toFixed(1)).join(" ")).join("L")}Z` : "");
      const n = Math.hypot(shown[0], shown[1]);
      const p = [0.5 - (shown[2] * shown[0]) / (n * n), 0.5 - (shown[2] * shown[1]) / (n * n)];
      const d = [-shown[1] / n, shown[0] / n];
      $("border").setAttribute("d", `M${X(p[0] - d[0] * 2)} ${Y(p[1] - d[1] * 2)}L${X(p[0] + d[0] * 2)} ${Y(p[1] + d[1] * 2)}`);
      /* Each name stands in the corner that is farthest from the border on its side. */
      const tag = (sign, text) => {
        const [c, b] = [[0, 0], [1, 0], [1, 1], [0, 1]].reduce((a, q) => (side(shown, ...q) * sign > side(shown, ...a) * sign ? q : a));
        if (side(shown, c, b) * sign <= 0) return "";
        return `<text x="${c ? BOX.x + BOX.w - 9 : BOX.x + 9}" y="${b ? BOX.y + 19 : BOX.y + BOX.h - 9}" text-anchor="${c ? "end" : "start"}" class="ls-name">${text}</text>`;
      };
      $("names").innerHTML = tag(1, "“sel roti”") + tag(-1, "“momo”");
    };
    const glide = ms => {
      cancelAnimationFrame(frame);
      const from = shown.slice(), t0 = performance.now();
      const go = now => {
        const t = ms ? Math.min(1, (now - t0) / ms) : 1;
        const e = 1 - Math.pow(1 - t, 3);
        shown = from.map((v, i) => v + (w[i] - v) * e);
        paint();
        if (t < 1) frame = requestAnimationFrame(go);
      };
      if (ms) frame = requestAnimationFrame(go); else go(performance.now());
    };
    const place = () => {
      $("old").innerHTML = old.slice(-16).map((o, i, all) => `<g transform="translate(${X(o.c)} ${Y(o.s)})" opacity="${i === all.length - 1 && o.fresh ? 1 : 0.5}">${draw(o.kind, o.c, o.s, 0.8)}${i === all.length - 1 && o.fresh ? `<circle r="17" class="ls-ring"/>` : ""}</g>`).join("");
    };
    paint();
    return {
      step(k, ms) {
        if (k === 0) {
          const kind = rand() < 0.5 ? 1 : -1;
          let c, s;
          do { c = 0.04 + rand() * 0.92; s = 0.06 + rand() * 0.88; } while (kind * (c + 0.75 * s - 0.86) < 0.09);
          dish = {kind, c, s};
          old.forEach(o => { o.fresh = false; });
          old.push({...dish, fresh: true});
          place();
          $("dish").innerHTML = `<g transform="translate(160 66)"><g class="ls-in">${draw(kind, c, s, 1.25)}</g></g>`;
          $("talk").innerHTML = "";
          return `a ${s > 0.5 ? "big" : "small"}, ${c > 0.5 ? "brown" : "pale"} dish`;
        }
        if (k === 1) {
          guess = side(w, dish.c, dish.s) >= 0 ? 1 : -1;
          $("talk").innerHTML = bubble(66, 8, NAMES[guess] + "?");
          return `“${NAMES[guess]}”, by its border`;
        }
        if (k === 2) {
          const ok = guess === dish.kind;
          results.push(ok);
          $("talk").innerHTML += bubble(258, 8, ok ? "Yes!" : `No, ${NAMES[dish.kind]}`, {side: "right", kind: ok ? "good" : "bad"});
          return `<b>the right answer</b>: ${ok ? "yes" : NAMES[dish.kind]}`;
        }
        if (guess === dish.kind) return "nothing, the border fits";
        const rate = 0.9;
        w = [w[0] + rate * dish.kind * (dish.c - 0.5), w[1] + rate * dish.kind * (dish.s - 0.5), w[2] + rate * 0.22 * dish.kind];
        glide(ms);
        return "it moves the border";
      },
      summary() {
        const last = results.slice(-10);
        return last.length ? `Right names: <b>${last.filter(Boolean).length} of ${last.length < 10 ? last.length : "the last 10"}</b>` : "It learns to name the dishes.";
      },
      test: () => results.slice(),
      stop: () => cancelAnimationFrame(frame),
    };
  };

  /* ---------- 2. Patterns: k-means that groups guests ---------- */
  const patterns = (svg, seed) => {
    const rand = U.rng(seed);
    const gauss = () => Math.sqrt(-2 * Math.log(1 - rand())) * Math.cos(6.283185 * rand());
    const COLOURS = ["#2f7fd6", "#b87400", "#a4476a"];
    const LETTER = ["A", "B", "C"];
    const KINDS = [[0.17, 0.2, 0.065, 0.09], [0.48, 0.5, 0.07, 0.1], [0.83, 0.78, 0.065, 0.09]]; // breakfast, lunch, dinner
    const X = t => BOX.x + 14 + t * (BOX.w - 28);
    const Y = b => BOX.y + BOX.h - 10 - b * (BOX.h - 34);
    const guests = [];
    const centres = [[0.6, 0.28], [0.7, 0.42], [0.56, 0.6]];
    let fresh = [], moved = null, turn = 0;
    const arrive = () => {
      const [t, b, st, sb] = KINDS[turn % 3];
      turn += 1;
      const g = {id: turn, t: U.clamp(t + gauss() * st, 0.02, 0.98), b: U.clamp(b + gauss() * sb, 0.02, 0.98), group: -1};
      guests.push(g);
      if (guests.length > 30) guests.shift();
      return g;
    };
    for (let i = 0; i < 9; i += 1) arrive();
    svg.innerHTML = `
      <path d="M8 96H312" class="ls-floor"/>
      <path d="M258 30h44v66h-44z" fill="#8a6239"/><path d="M263 35h34v61h-34z" fill="#fff3cf"/><path d="M252 24h56v8h-56z" fill="#c93a2b"/>
      <g transform="translate(42 94) scale(.98)">${U.waiterSprite({tray: false})}</g>
      <g data-l="line"></g><g data-l="talk"></g>
      <rect x="${BOX.x}" y="${BOX.y}" width="${BOX.w}" height="${BOX.h}" rx="10" class="ls-board"/>
      <g data-l="links"></g><g data-l="guests"></g><g data-l="centres">${centres.map((_, i) => `<g class="ls-centre" data-c="${i}"><path d="M0 0V-22" stroke="#1c2b4b" stroke-width="2.4" stroke-linecap="round"/><rect x="-11" y="-38" width="22" height="19" rx="5" fill="${COLOURS[i]}"/><text y="-23.5" text-anchor="middle">${LETTER[i]}</text><circle r="3.4" fill="#1c2b4b"/></g>`).join("")}</g>
      <text x="${BOX.x + BOX.w / 2}" y="${BOX.y + BOX.h + 15}" text-anchor="middle" class="ls-axis">morning → night</text>
      <text transform="translate(${BOX.x - 4} ${BOX.y + BOX.h / 2}) rotate(-90)" text-anchor="middle" class="ls-axis">small bill → big bill</text>`;
    const $ = n => svg.querySelector(`[data-l="${n}"]`);
    const head = g => `<g class="ls-guest" transform="translate(${X(g.t).toFixed(1)} ${Y(g.b).toFixed(1)})"><path d="M-8 8C-8 -1 8 -1 8 8Z"/><circle cy="-4.5" r="5"/></g>`;
    const paintGuests = () => {
      $("guests").innerHTML = guests.map(g => `<g style="--group:${g.group < 0 ? "#8494a8" : COLOURS[g.group]}" class="${fresh.includes(g) ? "ls-in" : ""}">${head(g)}</g>`).join("");
    };
    const paintCentres = () => centres.forEach(([t, b], i) => { svg.querySelector(`[data-c="${i}"]`).style.transform = `translate(${X(t)}px,${Y(b)}px)`; });
    paintGuests();
    paintCentres();
    return {
      step(k) {
        if (k === 0) {
          fresh = [arrive(), arrive()];
          $("line").innerHTML = fresh.map((g, i) => `<g transform="translate(${150 + i * 52} 96) scale(.8)"><g class="ls-walk">${U.guestSprite(g.id * 3 + i, {shirt: "#8494a8"})}</g></g>`).join("");
          $("talk").innerHTML = "";
          $("links").innerHTML = "";
          paintGuests();
          return "two new guests";
        }
        if (k === 1) {
          for (const g of guests) g.group = [0, 1, 2].reduce((best, i) => (Math.hypot(g.t - centres[i][0], g.b - centres[i][1]) < Math.hypot(g.t - centres[best][0], g.b - centres[best][1]) ? i : best), 0);
          fresh.forEach((g, i) => { const s = $("line").children[i].querySelector(".g-shirt"); if (s) s.setAttribute("fill", COLOURS[g.group]); });
          $("links").innerHTML = guests.map(g => `<line x1="${X(g.t)}" y1="${Y(g.b)}" x2="${X(centres[g.group][0])}" y2="${Y(centres[g.group][1])}" stroke="${COLOURS[g.group]}"/>`).join("");
          const old = fresh;
          fresh = [];
          paintGuests();
          fresh = old;
          $("talk").innerHTML = bubble(66, 8, fresh[0].group === fresh[1].group ? `both ${LETTER[fresh[0].group]}` : `${LETTER[fresh[0].group]} and ${LETTER[fresh[1].group]}`);
          return "the nearest flag for each";
        }
        if (k === 2) {
          $("talk").innerHTML += `<g class="ls-bubble none"><rect x="206" y="6" width="46" height="26" rx="12"/><text x="229" y="22" text-anchor="middle">…</text></g>`;
          return "<b>nothing</b>, nobody tells it";
        }
        const names = [];
        centres.forEach((c, i) => {
          const mine = guests.filter(g => g.group === i);
          if (!mine.length) return;
          const t = mine.reduce((a, g) => a + g.t, 0) / mine.length;
          const b = mine.reduce((a, g) => a + g.b, 0) / mine.length;
          const far = Math.hypot(t - c[0], b - c[1]);
          if (far > 0.05) names.push(LETTER[i]);
          centres[i] = [t, b];
        });
        $("links").innerHTML = "";
        paintCentres();
        moved = names.length;
        return moved ? `flag${moved > 1 ? "s" : ""} ${names.join(moved > 2 ? ", " : " and ")} move${moved > 1 ? "" : "s"} to the middle` : "almost nothing, the flags fit";
      },
      summary: () => (moved === null ? "It looks for groups of guests." : moved ? "The flags are still moving." : "The flags hardly move: <b>three groups</b>"),
      test: () => ({centres: centres.map(c => c.slice()), moved}),
      stop: () => {},
    };
  };

  /* ---------- 3. Points: Q-learning on a corridor of six squares ---------- */
  const points = (svg, seed) => {
    const rand = U.rng(seed);
    const N = 6, START = 2, GOAL = 5, TOP = 20;
    const W = BOX.w / N;
    const X = s => BOX.x + s * W + W / 2;
    const zero = BOX.y + 120;
    const Q = Array.from({length: N}, () => [0, 0]); // left, right
    let at = START, from = START, act = 1, curious = false, reward = 0, over = false, tries = [], first = true, known = false;
    svg.innerHTML = `
      ${Array.from({length: N}, (_, s) => `<rect x="${BOX.x + s * W}" y="72" width="${W}" height="25" fill="${s % 2 ? "#e8d4b5" : "#f0e0c6"}"/>`).join("")}<path d="M8 97H312" class="ls-floor"/>
      <ellipse cx="${X(0)}" cy="85" rx="21" ry="8.5" fill="#5fb0e6"/><ellipse cx="${X(0) - 3}" cy="83" rx="12" ry="4" fill="#a5d6f4"/>
      <g transform="translate(${X(GOAL) + 4} 84) scale(.62)">${U.guestSprite(0)}</g><ellipse cx="${X(GOAL)}" cy="86" rx="22" ry="8" fill="#fff" stroke="#c93a2b" stroke-width="2"/><g data-l="served"></g>
      <g data-l="robot" class="ls-robot"><g data-l="body" class="ls-body"><g transform="scale(.82)">${U.waiterSprite()}</g></g></g><g data-l="talk"></g>
      <rect x="${BOX.x}" y="${BOX.y}" width="${BOX.w}" height="${BOX.h}" rx="10" class="ls-board"/>
      <g data-l="bars">${Array.from({length: N}, (_, s) => `<g><rect data-b="${s}" x="${X(s) - 16}" width="32" rx="4" y="${zero}" height="0" class="ls-value"/><path data-a="${s}" class="ls-arrow"/><text data-t="${s}" x="${X(s)}" text-anchor="middle" class="ls-num"></text></g>`).join("")}</g>
      <path d="M${BOX.x + 6} ${zero}H${BOX.x + BOX.w - 6}" class="ls-zero"/>
      <text x="${BOX.x + BOX.w / 2}" y="${BOX.y + BOX.h + 15}" text-anchor="middle" class="ls-axis">its best guess for each square, in points</text>`;
    const $ = n => svg.querySelector(`[data-l="${n}"]`);
    const best = s => (s === GOAL || s === 0 ? 0 : Math.max(...Q[s]));
    const paint = () => {
      for (let s = 1; s < GOAL; s += 1) {
        const v = best(s);
        const h = (Math.abs(v) / TOP) * 92;
        const bar = svg.querySelector(`[data-b="${s}"]`);
        bar.style.y = `${v >= 0 ? zero - h : zero}px`;
        bar.style.height = `${Math.max(v ? 2 : 0, h)}px`;
        bar.classList.toggle("low", v < 0);
        const label = svg.querySelector(`[data-t="${s}"]`);
        label.style.transform = `translateY(${v >= 0 ? zero - h - 6 : zero + h + 15}px)`;
        label.textContent = Q[s][0] || Q[s][1] ? num(v) : "?";
        const sure = Math.abs(Q[s][0] - Q[s][1]) > 1e-9;
        const right = Q[s][1] > Q[s][0];
        svg.querySelector(`[data-a="${s}"]`).setAttribute("d", sure ? `M${X(s) + (right ? -8 : 8)} ${zero + 28}h${right ? 9 : -9}v-5l${right ? 8 : -8} 7l${right ? -8 : 8} 7v-5h${right ? -9 : 9}z` : "");
      }
    };
    const stand = () => { $("robot").style.transform = `translate(${X(at) - (at === GOAL ? 15 : 0)}px,${at === GOAL ? 96 : 92}px)`; };
    paint();
    stand();
    return {
      step(k) {
        if (k === 0) {
          $("talk").innerHTML = "";
          if (over) { at = START; over = false; $("body").classList.remove("wet"); stand(); first = true; }
          const text = first ? "a new try, on square 3 of 6" : `its square: number ${at + 1} of 6`;
          first = false;
          return text;
        }
        if (k === 1) {
          from = at;
          curious = rand() < 0.2 || Math.abs(Q[at][0] - Q[at][1]) < 1e-9;
          act = curious ? (rand() < 0.5 ? 0 : 1) : Q[at][1] > Q[at][0] ? 1 : 0;
          at += act ? 1 : -1;
          stand();
          return `go ${act ? "right" : "left"}, ${curious ? "just to try it" : "its best guess"}`;
        }
        if (k === 2) {
          over = at === 0 || at === GOAL;
          reward = at === GOAL ? 20 : at === 0 ? -10 : -1;
          $("body").classList.toggle("wet", at === 0);
          if (over) tries.push(at === GOAL);
          known = known || at === GOAL;
          $("talk").innerHTML = bubble(U.clamp(X(at) - 22, 10, 250), -2, plus(reward), {kind: reward > 0 ? "good" : "bad"});
          return `<b>points</b>: ${plus(reward)}${at === GOAL ? " for the delivery" : at === 0 ? " for the puddle" : " for a step"}`;
        }
        const old = Q[from][act];
        Q[from][act] += 0.5 * (reward + 0.9 * best(at) - old);
        paint();
        return `its guess for ${act ? "right" : "left"}: ${num(old)} → ${num(Q[from][act])}`;
      },
      summary: () => (tries.length ? `Delivered: <b>${tries.slice(-5).filter(Boolean).length} of ${tries.length < 5 ? tries.length : "the last 5"}</b> ${tries.length === 1 ? "try" : "tries"}` : "It learns to carry the momo to the table."),
      test: () => ({tries: tries.slice(), Q}),
      stop: () => {},
    };
  };
  const MAKE = {answers, patterns, points};

  Ch2["three-styles"] = function (root) {
    const calm = U.reducedMotion();
    root.classList.add("rl", "ls");
    root.innerHTML = `
      <div class="rl-bar">
        <button type="button" class="button-primary" data-r="step">Next step</button>
        <button type="button" data-r="play">Play</button>
        <button type="button" data-r="ten">10 rounds</button>
        <button type="button" data-r="reset">Start again</button>
        <span class="ls-round" data-r="round"></span>
      </div>
      <div class="ls-lanes">${LANES.map(l => `
        <section class="ls-lane" data-lane="${l.key}">
          <h4>${l.title}</h4><p class="ls-sub">${l.name}</p>
          <svg viewBox="0 0 320 292" role="img" aria-label="${l.title}: above, the robot in the restaurant; below, what it keeps in its head"></svg>
          <p class="ls-sum" data-sum></p>
          <ol>${STEPS.map((s, i) => `<li data-k="${i}"><b>${s}</b><span></span></li>`).join("")}</ol>
          <p class="ls-use">Used for ${l.use}</p>
        </section>`).join("")}
      </div>
      <p class="rl-status" role="status" data-r="status"></p>`;
    const $ = n => root.querySelector(`[data-r="${n}"]`);
    let lanes = {}, k = 0, round = 0, timer = 0, left = 0, game = 0;
    const show = (first = false) => {
      for (const l of LANES) {
        const box = root.querySelector(`[data-lane="${l.key}"]`);
        box.querySelector("[data-sum]").innerHTML = lanes[l.key].summary();
      }
      $("round").textContent = first ? "Round 0" : `Round ${round}, step ${k + 1} of 4`;
    };
    const step = ms => {
      if (round) k = (k + 1) % 4; else k = 0;
      if (k === 0) round += 1;
      for (const l of LANES) {
        const box = root.querySelector(`[data-lane="${l.key}"]`);
        const text = lanes[l.key].step(k, calm ? 0 : ms);
        U.qa(box, "li").forEach((li, i) => {
          li.classList.toggle("now", i === k);
          if (i > k) li.querySelector("span").innerHTML = "";
        });
        box.querySelector(`li[data-k="${k}"] span`).innerHTML = text;
      }
      show();
      if (round === 1) $("status").innerHTML = STAGE[k];
      else if (k === 3) {
        if (round === 6) $("status").innerHTML = "<b>Read the third row across.</b> That row is the whole difference between the three styles.";
        else if (round === 12) $("status").innerHTML = "The third robot learns slowly: most steps say very little, and the big points come only at the end of a try.";
        else if (round === 24) $("status").innerHTML = "Nobody ever named the groups A, B and C. A person looks at them later and sees breakfast, lunch and dinner.";
      }
    };
    const halt = () => {
      clearTimeout(timer);
      timer = 0;
      left = 0;
      root.classList.remove("ls-fast");
      $("play").textContent = "Play";
    };
    const run = ms => {
      step(ms * 0.8);
      if (left > 0) { left -= 1; if (!left) { halt(); return; } }
      timer = setTimeout(() => run(ms), ms);
    };
    const reset = () => {
      halt();
      Object.values(lanes).forEach(l => l.stop());
      for (const l of LANES) {
        lanes[l.key] = MAKE[l.key](root.querySelector(`[data-lane="${l.key}"] svg`), 5 + game * 17);
        U.qa(root, `[data-lane="${l.key}"] li`).forEach(li => { li.classList.remove("now"); li.querySelector("span").innerHTML = ""; });
      }
      k = 0;
      round = 0;
      show(true);
      $("status").textContent = "Above each board you see the restaurant. On the board you see what the robot keeps in its head. Press “Next step” and compare the three.";
    };
    $("step").addEventListener("click", () => { halt(); step(600); });
    $("play").addEventListener("click", () => { if (timer && !left) { halt(); return; } halt(); $("play").textContent = "Pause"; run(1300); });
    $("ten").addEventListener("click", () => { halt(); left = round ? 40 - ((k + 1) % 4) : 40; root.classList.add("ls-fast"); run(calm ? 0 : 55); });
    $("reset").addEventListener("click", () => { game += 1; reset(); });
    reset();
    root.ls = {step: n => { for (let i = 0; i < n; i += 1) step(0); }, lanes: () => lanes};
    return () => { halt(); Object.values(lanes).forEach(l => l.stop()); };
  };
})();
