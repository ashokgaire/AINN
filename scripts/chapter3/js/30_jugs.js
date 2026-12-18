/* A production system at work: two jugs, six rules, and a control strategy that chooses between them. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch3Logic;
  const STRATEGIES = {
    me: ["You choose", "Click one of the rules that match."],
    first: ["First match", "It always takes the first rule that matches."],
    random: ["Random", "It takes any rule that matches."],
    search: ["Breadth-first search", "It tries all short sequences of rules before longer ones, and then it plays the best one."],
  };
  Sims["k3-jugs"] = function (root) {
    root.innerHTML = `
      <div class="j3-cols">
        <section class="c2-panel"><h4>Rule base</h4><div class="j3-rules" data-j="rules"></div></section>
        <section class="c2-panel j3-middle"><h4>Working memory</h4><svg viewBox="0 0 330 250" data-j="jugs" role="img" aria-label="Two jugs"></svg>
          <div class="j3-state" data-j="state"></div><p class="j3-say" data-j="say" aria-live="polite"></p></section>
        <section class="c2-panel"><h4>State space: all 24 states</h4><svg viewBox="0 0 330 262" data-j="space" role="img" aria-label="Every possible state and the way so far"></svg><p class="c2-small" data-j="count"></p></section>
      </div>
      <div class="c2-toolbar"><span class="c2-seg-label">Control strategy</span><span class="c2-seg">${Object.entries(STRATEGIES).map(([k, [n]]) => `<button type="button" data-plan="${k}">${n}</button>`).join("")}</span>
        <button type="button" class="button-primary" data-j="run">▶ Run</button><button type="button" data-j="step">One rule</button><button type="button" data-j="reset">Empty jugs</button></div>`;
    const $ = n => U.q(root, `[data-j="${n}"]`);
    const clock = U.ticker();
    let state, way, plan = "me", fired, seed = 11, random, todo, over;
    const same = (a, b) => a[0] === b[0] && a[1] === b[1];
    const jug = (x, w, size, litres, name) => {
      const unit = 34, h = size * unit, y = 205 - h;
      return `<rect class="j3-water" x="${x + 4}" y="${205 - litres * unit}" width="${w - 8}" height="${litres * unit}" fill="#4b9fc9"/>
        <path d="M${x} ${y - 8}V200Q${x} 208 ${x + 8} 208H${x + w - 8}Q${x + w} 208 ${x + w} 200V${y - 8}" fill="none" stroke="#27365a" stroke-width="5" stroke-linecap="round"/>
        <text x="${x + w / 2}" y="234" class="j3-name">${name}</text><text x="${x + w / 2}" y="${Math.min(196, 205 - litres * unit + 24)}" class="j3-litres">${litres}</text>`;
    };
    const draw = text => {
      const [a, b] = state;
      $("rules").innerHTML = L.JUGRULES.map((r, i) => {
        const ok = r.ok(state) && !over;
        return `<button type="button" data-rule="${i}" class="${ok ? "ok" : ""} ${fired === i ? "fired" : ""}" ${ok && plan === "me" ? "" : "disabled"}><b>${i + 1}</b><span>${r.text}<small>IF ${r.when} THEN ${r.then}</small></span></button>`;
      }).join("");
      $("jugs").innerHTML = jug(48, 104, 5, a, "big jug, 5 l") + jug(212, 74, 3, b, "small jug, 3 l");
      $("state").innerHTML = `(a, b) = <b>(${a}, ${b})</b> &nbsp; goal: a = 4`;
      const X = i => 42 + i * 52, Y = i => 36 + i * 58;
      const been = new Set(way.map(String));
      $("space").innerHTML = `<defs><marker id="j3-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#b46a08"/></marker></defs>
        <rect x="${X(4) - 22}" y="14" width="44" height="${58 * 3 + 44}" rx="22" fill="#d7f0e4"/>
        ${Array.from({length: 24}, (_, k) => [k % 6, Math.floor(k / 6)]).map(([i, j]) => `<circle cx="${X(i)}" cy="${Y(j)}" r="17" class="j3-dot ${been.has(`${i},${j}`) ? "been" : ""} ${i === a && j === b ? "now" : ""}"/><text x="${X(i)}" y="${Y(j) + 5}" class="j3-dotname">${i},${j}</text>`).join("")}
        ${way.slice(1).slice(-12).map((t, i, all) => {
          const s = way[way.length - all.length - 1 + i];
          const [x1, y1, x2, y2] = [X(s[0]), Y(s[1]), X(t[0]), Y(t[1])];
          const d = Math.hypot(x2 - x1, y2 - y1), ux = (x2 - x1) / d, uy = (y2 - y1) / d;
          return `<path d="M${x1 + ux * 18} ${y1 + uy * 18}Q${(x1 + x2) / 2 - uy * 18} ${(y1 + y2) / 2 + ux * 18} ${x2 - ux * 20} ${y2 - uy * 20}" fill="none" stroke="#b46a08" stroke-width="3" opacity="${0.35 + 0.65 * ((i + 1) / all.length)}" marker-end="url(#j3-a)"/>`;
        }).join("")}`;
      $("count").innerHTML = `<b>${way.length - 1}</b> rules fired, <b>${been.size}</b> different states seen. The goal states are on the green strip.`;
      U.qa(root, "[data-plan]").forEach(x => x.classList.toggle("selected", x.dataset.plan === plan));
      $("run").textContent = clock.running ? "❚❚ Pause" : "▶ Run";
      $("run").disabled = $("step").disabled = plan === "me" || over;
      if (text) $("say").innerHTML = text;
    };
    const fire = i => {
      if (over || !L.JUGRULES[i].ok(state)) return;
      const next = L.JUGRULES[i].go(state);
      const again = way.some(s => same(s, next));
      fired = i;
      state = next;
      way.push(next);
      if (state[0] === L.JUG.goal) {
        over = true;
        clock.stop();
        return draw(`<b class="c2-good">4 litres, after ${way.length - 1} rules.</b> ${way.length - 1 === 6 ? "No sequence is shorter." : "The shortest sequence has 6."}`);
      }
      if (again && plan === "first") {
        over = true;
        clock.stop();
        return draw(`<b class="c2-bad">State (${state}) again.</b> The same rule will match again, and the system walks in a circle for ever. The rules are right. The <b>strategy</b> is bad.`);
      }
      if (way.length > 200) {
        over = true;
        clock.stop();
        return draw("200 rules and still no 4 litres. Chance gives no guarantee.");
      }
      draw(`Rule ${i + 1} fired: ${L.JUGRULES[i].text.toLowerCase()}. ${again ? "<b>We were in this state before.</b>" : ""} ${L.JUGRULES.filter(r => r.ok(state)).length} rules match now.`);
    };
    const step = () => {
      if (over) return clock.stop();
      const match = L.JUGRULES.map((r, i) => i).filter(i => L.JUGRULES[i].ok(state));
      if (plan === "first") fire(match[0]);
      else if (plan === "random") fire(match[Math.floor(random() * match.length)]);
      else {
        todo = todo || L.jugPlan(state);
        fire(todo.shift());
      }
    };
    const reset = text => {
      clock.stop();
      state = [0, 0];
      way = [[0, 0]];
      fired = null;
      todo = null;
      over = false;
      seed += 1;
      random = U.rng(seed);
      draw(text || `Both jugs are empty. ${STRATEGIES[plan][1]}`);
    };
    root.addEventListener("click", e => {
      const r = e.target.closest("[data-rule]");
      const p = e.target.closest("[data-plan]");
      if (r) fire(Number(r.dataset.rule));
      else if (p) {
        plan = p.dataset.plan;
        reset();
      }
    });
    $("run").addEventListener("click", () => {
      if (clock.running) clock.stop();
      else clock.start(step, plan === "random" ? 260 : 800);
      draw();
    });
    $("step").addEventListener("click", () => {
      clock.stop();
      step();
    });
    $("reset").addEventListener("click", () => reset());
    reset();
    return () => clock.stop();
  };
})();
