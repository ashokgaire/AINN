/* Chapter 2 simulation toolkit: shared helpers used by every Chapter 2 simulation.
   Everything runs locally in the browser; no external libraries or network access. */
(function () {
  "use strict";
  const Ch2 = (window.Ch2Sims = window.Ch2Sims || {});
  const NS = "http://www.w3.org/2000/svg";
  const U = {};
  Ch2.util = U;

  U.q = (root, selector) => root.querySelector(selector);
  U.qa = (root, selector) => Array.from(root.querySelectorAll(selector));
  U.esc = value =>
    String(value).replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  U.svg = (tag, attrs = {}, parent = null) => {
    const node = document.createElementNS(NS, tag);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, value);
    if (parent) parent.appendChild(node);
    return node;
  };
  U.clear = node => {
    while (node.firstChild) node.removeChild(node.firstChild);
  };
  U.clamp = (value, low, high) => Math.max(low, Math.min(high, value));
  U.fmt = (value, digits = 2) => {
    const fixed = Number(value).toFixed(digits);
    return /^-0(\.0+)?$/.test(fixed) ? fixed.slice(1) : fixed;
  };
  U.signed = (value, digits = 1) => (value >= 0 ? "+" : "−") + U.fmt(Math.abs(value), digits);
  U.reducedMotion = () => window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Small, fast, seedable random generator (mulberry32) so experiments are repeatable. */
  U.rng = seed => {
    let a = seed >>> 0;
    return () => {
      a = (a + 0x6d2b79f5) >>> 0;
      let t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };

  /* A pausable repeating timer whose cleanup is safe to call repeatedly. */
  U.ticker = () => {
    let handle = null;
    return {
      start(fn, ms) {
        this.stop();
        handle = setInterval(fn, ms);
      },
      stop() {
        if (handle) clearInterval(handle);
        handle = null;
      },
      get running() {
        return handle !== null;
      },
    };
  };

  U.DIRS = {
    N: {dx: 0, dy: -1, arrow: "↑", name: "north"},
    E: {dx: 1, dy: 0, arrow: "→", name: "east"},
    S: {dx: 0, dy: 1, arrow: "↓", name: "south"},
    W: {dx: -1, dy: 0, arrow: "←", name: "west"},
  };
  U.MOVES = ["N", "E", "S", "W"];
  U.key = (x, y) => `${x},${y}`;
  U.unkey = key => key.split(",").map(Number);
  U.inside = (w, h, x, y) => x >= 0 && y >= 0 && x < w && y < h;
  U.manhattan = (a, b) => Math.abs(a.x - b.x) + Math.abs(a.y - b.y);
  U.clockwise = dir => U.MOVES[(U.MOVES.indexOf(dir) + 1) % 4];

  /* Breadth-first search on a grid. Returns a list of cells from start to the first goal found, or null. */
  U.bfs = ({w, h, start, isGoal, blocked, moves = U.MOVES}) => {
    const startKey = U.key(start.x, start.y);
    const previous = new Map([[startKey, null]]);
    const queue = [start];
    for (let head = 0; head < queue.length; head += 1) {
      const cell = queue[head];
      if (isGoal(cell.x, cell.y)) {
        const path = [];
        let key = U.key(cell.x, cell.y);
        while (key) {
          const [x, y] = U.unkey(key);
          path.unshift({x, y});
          key = previous.get(key);
        }
        return path;
      }
      for (const move of moves) {
        const nx = cell.x + U.DIRS[move].dx;
        const ny = cell.y + U.DIRS[move].dy;
        const nextKey = U.key(nx, ny);
        if (!U.inside(w, h, nx, ny) || previous.has(nextKey) || blocked(nx, ny)) continue;
        previous.set(nextKey, U.key(cell.x, cell.y));
        queue.push({x: nx, y: ny});
      }
    }
    return null;
  };

  /* Dijkstra shortest paths where cost(x, y) is the cost of entering a cell (Infinity = blocked). */
  U.dijkstra = ({w, h, start, cost}) => {
    const n = w * h;
    const dist = new Float64Array(n).fill(Infinity);
    const prev = new Int32Array(n).fill(-1);
    const done = new Uint8Array(n);
    dist[start.y * w + start.x] = 0;
    for (let round = 0; round < n; round += 1) {
      let best = -1;
      for (let i = 0; i < n; i += 1) if (!done[i] && dist[i] < Infinity && (best < 0 || dist[i] < dist[best])) best = i;
      if (best < 0) break;
      done[best] = 1;
      const bx = best % w;
      const by = Math.floor(best / w);
      for (const move of U.MOVES) {
        const nx = bx + U.DIRS[move].dx;
        const ny = by + U.DIRS[move].dy;
        if (!U.inside(w, h, nx, ny)) continue;
        const step = cost(nx, ny);
        if (!Number.isFinite(step)) continue;
        const index = ny * w + nx;
        if (dist[best] + step < dist[index]) {
          dist[index] = dist[best] + step;
          prev[index] = best;
        }
      }
    }
    const pathTo = (x, y) => {
      let index = y * w + x;
      if (!Number.isFinite(dist[index])) return null;
      const path = [];
      while (index >= 0) {
        path.unshift({x: index % w, y: Math.floor(index / w)});
        index = prev[index];
      }
      return path;
    };
    return {dist, at: (x, y) => dist[y * w + x], pathTo};
  };

  U.moveBetween = (a, b) => U.MOVES.find(move => a.x + U.DIRS[move].dx === b.x && a.y + U.DIRS[move].dy === b.y);

  /* SVG grid with layered groups and click/drag painting support. */
  U.gridView = (host, {w, h, size = 40, gap = 3, onPaint = null, label = "Grid world"}) => {
    U.clear(host);
    const svg = U.svg("svg", {viewBox: `0 0 ${w * size} ${h * size}`, class: "c2-grid-svg", role: "img", "aria-label": label}, host);
    const layers = {};
    const painted = size >= 24; // the miniature belief map stays a plain diagram
    if (painted) {
      svg.classList.add("c2-painted");
      const floor = U.svg("g", {}, svg);
      floor.innerHTML = Array.from({length: w * h}, (_, i) => U.floorSprite(i % w, Math.floor(i / w), size)).join("");
    }
    for (const name of ["cells", "heat", "marks", "overlay", "trails", "tokens", "fx"]) layers[name] = U.svg("g", {class: `c2-layer-${name}`}, svg);
    const cells = [];
    for (let y = 0; y < h; y += 1) {
      cells.push([]);
      for (let x = 0; x < w; x += 1) {
        cells[y].push(
          U.svg(
            "rect",
            {x: x * size + gap / 2, y: y * size + gap / 2, width: size - gap, height: size - gap, rx: Math.min(6, size / 4), class: "c2-cell", "data-x": x, "data-y": y},
            layers.cells,
          ),
        );
        if (painted) U.svg("g", {class: "c2-pieces", transform: `translate(${x * size} ${y * size})`}, layers.cells).innerHTML = U.cellPieces(x, y, size);
      }
    }
    let painting = false;
    const cellFromEvent = event => {
      const target = event.target.closest ? event.target.closest("[data-x]") : null;
      return target ? {x: Number(target.dataset.x), y: Number(target.dataset.y)} : null;
    };
    const stopPainting = () => {
      painting = false;
    };
    if (onPaint) {
      svg.classList.add("c2-paintable");
      svg.addEventListener("pointerdown", event => {
        const cell = cellFromEvent(event);
        if (!cell) return;
        painting = true;
        onPaint(cell.x, cell.y, true);
      });
      svg.addEventListener("pointerover", event => {
        if (!painting) return;
        const cell = cellFromEvent(event);
        if (cell) onPaint(cell.x, cell.y, false);
      });
      window.addEventListener("pointerup", stopPainting);
    }
    return {
      svg,
      cells,
      layers,
      size,
      center: (x, y) => [x * size + size / 2, y * size + size / 2],
      destroy: () => window.removeEventListener("pointerup", stopPainting),
    };
  };

  /* Agent token whose position animates with a CSS transform transition. */
  U.token = (layer, {color, letter, radius = 13}) => {
    const group = U.svg("g", {class: "c2-token"}, layer);
    const inner = U.svg("g", {class: "c2-token-body"}, group);
    inner.innerHTML = U.robotSprite(radius, color);
    const text = U.svg("text", {class: "c2-token-letter", "text-anchor": "middle", dy: "0.35em"}, inner);
    text.textContent = letter;
    let last = null;
    let turn = 0;
    return {
      group,
      inner,
      place(px, py, angle = null) {
        group.style.transform = `translate(${px}px, ${py}px)`;
        /* Without a given heading the robot faces the way it just moved. Turns take the short way round. */
        if (angle === null && last && Math.hypot(px - last[0], py - last[1]) > 2) angle = (Math.round(Math.atan2(py - last[1], px - last[0]) / (Math.PI / 2))) * 90;
        if (angle !== null) turn += ((((angle - turn) % 360) + 540) % 360) - 180;
        last = [px, py];
        inner.style.transform = `rotate(${turn}deg)`;
        text.style.transform = `rotate(${-turn}deg)`;
      },
      pulse(className) {
        group.classList.remove(className);
        void group.getBBox();
        group.classList.add(className);
      },
    };
  };
  U.headingAngle = dir => ({E: 0, S: 90, W: 180, N: -90})[dir] ?? 0;

  /* Minimal SVG line chart. series: [{values, color, label, dashed}] */
  U.lineChart = (svg, {series, width = 420, height = 170, yLabel = "", xLabel = "", yZero = false}) => {
    U.clear(svg);
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    const pad = {left: 42, right: 10, top: 12, bottom: 26};
    const all = series.flatMap(s => s.values).filter(Number.isFinite);
    const longest = Math.max(1, ...series.map(s => s.values.length));
    let low = all.length ? Math.min(...all) : 0;
    let high = all.length ? Math.max(...all) : 1;
    if (yZero) low = Math.min(0, low);
    if (high - low < 1e-9) {
      high += 1;
      low -= 1;
    }
    const sx = i => pad.left + (longest <= 1 ? 0 : (i / (longest - 1)) * (width - pad.left - pad.right));
    const sy = v => pad.top + (1 - (v - low) / (high - low)) * (height - pad.top - pad.bottom);
    for (let t = 0; t <= 3; t += 1) {
      const value = low + ((high - low) * t) / 3;
      const y = sy(value);
      U.svg("line", {x1: pad.left, x2: width - pad.right, y1: y, y2: y, class: "c2-chart-grid"}, svg);
      U.svg("text", {x: pad.left - 6, y: y + 4, class: "c2-chart-tick", "text-anchor": "end"}, svg).textContent = Math.abs(value) >= 100 ? Math.round(value) : U.fmt(value, 1);
    }
    if (low < 0 && high > 0) U.svg("line", {x1: pad.left, x2: width - pad.right, y1: sy(0), y2: sy(0), class: "c2-chart-zero"}, svg);
    U.svg("text", {x: width - pad.right, y: height - 6, class: "c2-chart-axis", "text-anchor": "end"}, svg).textContent = xLabel;
    U.svg("text", {x: pad.left, y: 9, class: "c2-chart-axis"}, svg).textContent = yLabel;
    for (const s of series) {
      if (!s.values.length) continue;
      const points = s.values.map((v, i) => `${sx(i).toFixed(1)},${sy(v).toFixed(1)}`).join(" ");
      U.svg("polyline", {points, fill: "none", stroke: s.color, "stroke-width": s.width || 2, "stroke-dasharray": s.dashed ? "5 4" : "none", "stroke-linejoin": "round", opacity: s.opacity ?? 1}, svg);
    }
    return {sx, sy};
  };

  /* Horizontal bar chart. items: [{label, value, color, note}] */
  U.barChart = (svg, {items, width = 420, rowHeight = 26, format = v => U.fmt(v, 1), title = ""}) => {
    U.clear(svg);
    const top = title ? 20 : 4;
    const height = top + items.length * rowHeight + 6;
    svg.setAttribute("viewBox", `0 0 ${width} ${height}`);
    if (title) U.svg("text", {x: 0, y: 13, class: "c2-chart-axis"}, svg).textContent = title;
    const values = items.map(item => item.value).filter(Number.isFinite);
    const low = Math.min(0, ...values);
    const high = Math.max(1, ...values);
    const left = 112;
    const right = width - 52;
    const sx = v => left + ((v - low) / (high - low || 1)) * (right - left);
    items.forEach((item, index) => {
      const y = top + index * rowHeight;
      U.svg("text", {x: left - 8, y: y + rowHeight / 2 + 4, class: "c2-chart-label", "text-anchor": "end"}, svg).textContent = item.label;
      if (!Number.isFinite(item.value)) {
        U.svg("text", {x: left, y: y + rowHeight / 2 + 4, class: "c2-chart-tick"}, svg).textContent = item.note || "—";
        return;
      }
      const x0 = sx(Math.min(0, item.value));
      const x1 = sx(Math.max(0, item.value));
      U.svg("rect", {x: x0, y: y + 4, width: Math.max(2, x1 - x0), height: rowHeight - 8, rx: 4, fill: item.color, class: "c2-bar"}, svg);
      U.svg("text", {x: x1 + 6, y: y + rowHeight / 2 + 4, class: "c2-chart-value"}, svg).textContent = format(item.value);
    });
    if (low < 0) U.svg("line", {x1: sx(0), x2: sx(0), y1: top, y2: height - 4, class: "c2-chart-zero"}, svg);
  };

  U.movingAverage = (values, window = 10) =>
    values.map((_, i) => {
      const slice = values.slice(Math.max(0, i - window + 1), i + 1);
      return slice.reduce((a, b) => a + b, 0) / slice.length;
    });
})();
