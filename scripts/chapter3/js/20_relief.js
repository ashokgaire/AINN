/* The opening mission: medicine for a health post. The class draws a route, then the search draws its own. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch3Logic;
  const S = 64;
  const rnd = n => {
    const v = Math.sin(n * 91.7 + 13.3) * 9301.77;
    return v - Math.floor(v);
  };
  const tree = (x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})"><ellipse cy="13" rx="9" ry="3" fill="#1d3a27" opacity=".3"/><path d="M-2 5h4v9h-4z" fill="#6b4a2d"/><path d="M0 -17L11 6H-11Z" fill="#2f6b43"/><path d="M0 -17L4 -8L-2 6H-11Z" fill="#3d8153"/></g>`;
  const art = {
    f: (x, y) => `<rect width="${S}" height="${S}" fill="${(x + y) % 2 ? "#b9d58a" : "#c3dc95"}"/>${[12, 27, 42, 57].map((v, i) => `<path d="M0 ${v}Q16 ${v - 6 + i} 32 ${v}T64 ${v}" fill="none" stroke="#86ab57" stroke-width="2.2"/>`).join("")}`,
    t: (x, y) => `<rect width="${S}" height="${S}" fill="#8fb873"/>${[[16, 20], [44, 17], [30, 36], [13, 49], [49, 47]].map(([a, b], i) => tree(a + rnd(x * 7 + y * 13 + i) * 5 - 2, b, 0.95)).join("")}`,
    h: (x, y) => `<rect width="${S}" height="${S}" fill="#a9b493"/><path d="M-2 60L24 ${12 + rnd(x + y * 3) * 8}L40 38L50 ${22 + rnd(x * 5 + y) * 8}L68 60Z" fill="#8a8475"/><path d="M24 ${12 + rnd(x + y * 3) * 8}L40 38L30 60H-2Z" fill="#a39b89"/><path d="M4 52q8 -4 14 0M36 54q8 -5 16 0" stroke="#6f6a5d" stroke-width="2" fill="none"/>`,
    "~": (x, y) => `<rect width="${S}" height="${S}" fill="#4b9fc9"/><path class="r3-flow" d="M14 -8q8 12 0 24t0 24t0 24t0 24M40 -20q8 12 0 24t0 24t0 24t0 24" fill="none" stroke="#a7d8ee" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="14 18"/>`,
  };
  art.b = (x, y) => `${art["~"](x, y)}<rect x="-3" y="17" width="70" height="30" fill="#b98350"/><path d="M6 17v30M17 17v30M28 17v30M39 17v30M50 17v30M61 17v30" stroke="#8a5c33" stroke-width="2"/><path d="M-3 16H67M-3 48H67" stroke="#6b4a2d" stroke-width="4"/>`;
  art.x = (x, y) => `${art["~"](x, y)}<path d="M-3 17H12L8 30L14 47H-3ZM67 17H55L60 33L53 47H67Z" fill="#b98350" stroke="#6b4a2d" stroke-width="2.5"/><path d="M24 20L42 44M42 20L24 44" stroke="#c0412b" stroke-width="7" stroke-linecap="round"/>`;
  const truck = `<g class="r3-truck-body"><ellipse cy="14" rx="23" ry="5" fill="#13243a" opacity=".3"/><rect x="-22" y="-13" width="28" height="23" rx="3" fill="#fff" stroke="#27365a" stroke-width="1.5"/><path d="M6 -7H15L22 1V10H6Z" fill="#e4572e" stroke="#27365a" stroke-width="1.5"/><path d="M10 -4H14L18 1H10Z" fill="#cfeaf5"/><path d="M-8 -8V4M-14 -2H-2" stroke="#1d8a5b" stroke-width="5"/><circle cx="-13" cy="11" r="5" fill="#27365a"/><circle cx="13" cy="11" r="5" fill="#27365a"/></g>`;

  Sims["k3-relief"] = function (root) {
    const R = L.RELIEF;
    const W = R.map[0].length, H = R.map.length;
    root.innerHTML = `
      <div class="r3-cols">
        <div class="r3-map"><svg viewBox="0 0 ${W * S} ${H * S}" tabindex="0" role="application" aria-label="Map with ${W} by ${H} squares. Use the arrow keys to drive and Backspace to go back." data-r="svg"></svg></div>
        <div class="r3-side">
          <div class="c2-toolbar"><button type="button" data-day="0">Monday</button><button type="button" data-day="1">Tuesday: after the flood</button></div>
          <div class="r3-fuel"><span>Your fuel</span><b data-r="mine">0</b><span>Best route</span><b data-r="best">?</b></div>
          <p class="r3-say" data-r="say" aria-live="polite"></p>
          <div class="c2-toolbar"><button type="button" data-r="undo">↶ One square back</button><button type="button" data-r="clear">New route</button></div>
          <div class="c2-toolbar"><button type="button" class="button-primary" data-r="search">▶ Let the computer search</button><button type="button" class="button-primary" data-r="drive" disabled title="Available after the search">🚚 Go: drive the best route</button></div>
          <div class="r3-legend">${[["r", 1, "road, bridge"], ["f", 3, "rice field"], ["t", 5, "forest"], ["h", 8, "steep hill"]].map(([c, n, t]) => `<span><svg viewBox="0 0 64 64">${c === "r" ? `<rect width="64" height="64" fill="#c3dc95"/><path d="M0 32H64" stroke="#8d8676" stroke-width="30"/><path d="M0 32H64" stroke="#fff" stroke-width="2.5" stroke-dasharray="9 8"/>` : art[c](1, 1)}</svg><b>${n}</b> ${t}</span>`).join("")}</div>
          <p class="c2-small">The number is the fuel for one square. The truck can not cross the river without a bridge.</p>
        </div>
      </div>`;
    const $ = n => U.q(root, `[data-r="${n}"]`);
    const svg = $("svg");
    const clock = U.ticker();
    const timers = [];
    let day = 0, grid, solved, route, shown, painting = false;
    const mid = c => [c.x * S + S / 2, c.y * S + S / 2];
    const isRoad = c => "rbSGx".includes(c);
    const fuel = () => route.slice(1).reduce((s, c) => s + L.reliefCost(grid, c.x, c.y), 0);

    const paint = () => {
      const tiles = [], roads = [];
      grid.forEach((row, y) => row.forEach((c, x) => {
        tiles.push(`<g transform="translate(${x * S} ${y * S})">${(art[c] || art.f)(x, y)}</g>`);
        if (!isRoad(c)) return;
        for (const [dx, dy] of [[1, 0], [0, 1]]) if (grid[y + dy]?.[x + dx] && isRoad(grid[y + dy][x + dx])) roads.push(`M${x * S + 32} ${y * S + 32}l${dx * S} ${dy * S}`);
      }));
      const over = [];
      grid.forEach((row, y) => row.forEach((c, x) => (c === "b" || c === "x") && over.push(`<g transform="translate(${x * S} ${y * S})">${art[c](x, y)}</g>`)));
      const d = roads.join("");
      svg.innerHTML = `<g class="r3-tiles">${tiles.join("")}</g><path d="${d}" stroke="#7d776a" stroke-width="30" stroke-linecap="round" fill="none"/><path d="${d}" stroke="#a39c8c" stroke-width="25" stroke-linecap="round" fill="none"/><path d="${d}" stroke="#f4efe2" stroke-width="2.5" stroke-dasharray="9 8" fill="none"/>${over.join("")}
        <g data-wave></g><path data-best class="r3-best"/><path data-mine class="r3-mine"/>
        <g transform="translate(${mid(solved.start).join(" ")})"><rect x="-27" y="-29" width="54" height="17" rx="8" fill="#27365a"/><text y="-16" class="r3-sign">depot</text></g>
        <g transform="translate(${mid(solved.goal).join(" ")})"><path d="M-21 -3L0 -21L21 -3V23H-21Z" fill="#fff" stroke="#27365a" stroke-width="2"/><path d="M-25 -1L0 -23L25 -1" fill="none" stroke="#c0412b" stroke-width="5" stroke-linejoin="round"/><path d="M0 -6V14M-10 4H10" stroke="#1d8a5b" stroke-width="7"/></g>
        <g data-truck class="r3-truck">${truck}</g>`;
    };
    const draw = text => {
      const path = list => (list.length > 1 ? "M" + list.map(c => mid(c).join(" ")).join("L") : "");
      U.q(svg, "[data-mine]").setAttribute("d", path(route));
      U.q(svg, "[data-best]").setAttribute("d", shown ? path(solved.path) : "");
      const at = route.at(-1);
      const [x, y] = mid(at);
      U.q(svg, "[data-truck]").style.transform = `translate(${x}px, ${y}px)`;
      $("mine").textContent = fuel();
      $("best").textContent = shown ? solved.best : "?";
      $("undo").disabled = route.length < 2;
      $("drive").disabled = !shown || clock.running;
      U.qa(root, "[data-day]").forEach(b => b.classList.toggle("selected", Number(b.dataset.day) === day));
      if (text) $("say").innerHTML = text;
    };
    const arrived = () => {
      const at = route.at(-1);
      return at.x === solved.goal.x && at.y === solved.goal.y;
    };
    const go = c => {
      const old = route.findIndex(r => r.x === c.x && r.y === c.y);
      if (old >= 0) {
        route.length = old + 1;
        return draw(arrived() ? "" : "Back to this square. Where now?");
      }
      const at = route.at(-1);
      if (arrived() || U.manhattan(at, c) !== 1) return;
      const price = L.reliefCost(grid, c.x, c.y);
      if (!Number.isFinite(price)) return draw(`<b>No way here:</b> ${R.name[grid[c.y][c.x]]}.`);
      route.push(c);
      if (arrived()) {
        const mine = fuel();
        return draw(shown ? (mine === solved.best ? "<b class='c2-good'>The medicine is there, and no route needs less fuel.</b>" : `The medicine is there. You used <b>${mine - solved.best}</b> more than necessary.`) : `<b class="c2-good">The medicine is there, with ${mine} units of fuel.</b> Is this the best route? How can you be <b>sure</b>?`);
      }
      draw(`One square of ${R.name[grid[c.y][c.x]]}: <b>${price}</b>.`);
    };
    const stop = () => {
      clock.stop();
      timers.splice(0).forEach(clearTimeout);
    };
    const reset = text => {
      stop();
      grid = L.reliefGrid(day === 1);
      solved = L.reliefSolve(grid);
      route = [solved.start];
      shown = false;
      paint();
      draw(text || (day ? "The flood took the northern bridge. The old plan is worthless now. Find a new route." : "Click on the squares next to the truck, or drag. Bring the medicine to the health post with as little fuel as possible."));
    };
    /* The search: squares light up in the order of their price, as lowest cost first does. */
    const search = () => {
      stop();
      const cells = [];
      for (let y = 0; y < H; y += 1) for (let x = 0; x < W; x += 1) {
        const v = solved.at(x, y);
        if (Number.isFinite(v) && v <= solved.best) cells.push({x, y, v});
      }
      cells.sort((a, b) => a.v - b.v);
      const wave = U.q(svg, "[data-wave]");
      wave.innerHTML = "";
      let v = 0;
      $("search").disabled = true;
      const round = () => {
        wave.insertAdjacentHTML("beforeend", cells.filter(c => c.v === v).map(c => `<g class="r3-reach"><rect x="${c.x * S + 3}" y="${c.y * S + 3}" width="${S - 6}" height="${S - 6}" rx="9"/><text x="${c.x * S + S / 2}" y="${c.y * S + S / 2 + 7}">${c.v}</text></g>`).join(""));
        $("say").innerHTML = `The computer asks: where can I be with <b>${v}</b> units of fuel?`;
        v += 1;
        if (v <= solved.best) return;
        clock.stop();
        shown = true;
        $("search").disabled = false;
        const mine = fuel(), done = arrived();
        draw(`<b>${solved.best} units.</b> The computer looked at ${cells.length} squares, the cheapest ones first, so it <b>knows</b> that nothing is better. ${done ? (mine === solved.best ? "Your route is just as good." : `Your route needs ${mine}.`) : ""} Press <b>Go</b> to send the truck.`);
      };
      clock.start(round, U.reducedMotion() ? 60 : 190);
      round();
    };
    /* After the search: the truck drives the best route, square by square. */
    const face = left => U.q(svg, ".r3-truck-body").setAttribute("transform", left ? "scale(-1 1)" : "");
    const drive = () => {
      if (!shown) return;
      stop();
      const step = U.reducedMotion() ? 90 : 320;
      const truckEl = U.q(svg, "[data-truck]");
      route = [solved.start];
      face(false);
      let i = 1;
      $("search").disabled = true;
      const tick = () => {
        const prev = route.at(-1), c = solved.path[i];
        if (c.x !== prev.x) face(c.x < prev.x);
        route.push(c);
        i += 1;
        if (i < solved.path.length) {
          return draw(`One square of ${R.name[grid[c.y][c.x]]}: <b>${L.reliefCost(grid, c.x, c.y)}</b>. Fuel so far: <b>${fuel()}</b>.`);
        }
        clock.stop();
        truckEl.style.transition = "";
        $("search").disabled = false;
        draw(`<b class="c2-good">The medicine is there, with ${fuel()} units of fuel.</b> The truck took the route that the search found, and no route needs less.`);
      };
      truckEl.style.transition = `transform ${step}ms linear`;
      clock.start(tick, step);
      draw("The truck follows the best route.");
    };
    const cell = e => {
      const box = svg.getBoundingClientRect();
      const x = Math.floor(((e.clientX - box.left) / box.width) * W), y = Math.floor(((e.clientY - box.top) / box.height) * H);
      return U.inside(W, H, x, y) ? {x, y} : null;
    };
    let last = "";
    svg.addEventListener("pointerdown", e => {
      const c = cell(e);
      if (!c || clock.running) return;
      painting = true;
      last = U.key(c.x, c.y);
      go(c);
    });
    svg.addEventListener("pointermove", e => {
      const c = painting && !clock.running ? cell(e) : null;
      if (!c || U.key(c.x, c.y) === last) return;
      last = U.key(c.x, c.y);
      go(c);
    });
    const up = () => (painting = false);
    window.addEventListener("pointerup", up);
    svg.addEventListener("keydown", e => {
      const d = {ArrowUp: [0, -1], ArrowRight: [1, 0], ArrowDown: [0, 1], ArrowLeft: [-1, 0]}[e.key];
      if (!d && e.key !== "Backspace") return;
      e.preventDefault();
      e.stopPropagation();            // the arrow keys drive the truck here and do not change the slide
      if (clock.running) return;
      const at = route.at(-1);
      if (!d) {
        if (route.length > 1) route.pop();
        return draw("One square back.");
      }
      if (U.inside(W, H, at.x + d[0], at.y + d[1])) go({x: at.x + d[0], y: at.y + d[1]});
    });
    $("undo").addEventListener("click", () => {
      if (route.length > 1) route.pop();
      draw("One square back.");
    });
    $("clear").addEventListener("click", () => {
      const keep = shown;
      stop();
      route = [solved.start];
      face(false);
      shown = keep;
      $("search").disabled = false;
      draw("A new route. Where do you save fuel?");
    });
    $("search").addEventListener("click", search);
    $("drive").addEventListener("click", drive);
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-day]");
      if (!b) return;
      day = Number(b.dataset.day);
      $("search").disabled = false;
      reset();
    });
    reset();
    return () => {
      stop();
      window.removeEventListener("pointerup", up);
    };
  };
})();
