/* Agent X-ray toolkit.
   One visual language for every Chapter 2 agent: the world is painted, the mind is drawn in ink.
   A probability is stipple density, missing knowledge is hatching, an imagined future is an amber line.
   Episodes are computed first and rendered as a pure function of (cycle, phase, progress), so a
   lecturer can step, scrub backwards or jump to any decision and always see the same thing. */
(function () {
  "use strict";
  const Ch2 = window.Ch2Sims;
  const U = Ch2.util;
  const X = (Ch2.xray = {scenes: []});

  X.INK = "#1c2b4b";
  X.SOFT = "#5c6c86";
  X.FAINT = "#a9b6c9";
  X.PAPER = "#fafcff";
  X.SENSE = "#0b858c";
  X.BELIEVE = "#5a49c6";
  X.WEIGH = "#b96c00";
  X.ACT = "#cb3347";
  X.GOOD = "#1d8a5b";

  X.lerp = (a, b, t) => a + (b - a) * t;
  X.ease = t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
  X.out = t => 1 - Math.pow(1 - t, 3);
  /* Progress of a sub-interval [a, b] of a phase. */
  X.seg = (t, a, b) => U.clamp((t - a) / (b - a), 0, 1);
  X.plural = (n, one, many = one + "s") => `${n} ${n === 1 ? one : many}`;
  X.hash = n => {
    const v = Math.sin(n * 127.1 + 311.7) * 43758.5453;
    return v - Math.floor(v);
  };

  /* ---------- canvas stage: logical units in, crisp pixels out ---------- */
  X.stage = (canvas, W, H, draw) => {
    const ctx = canvas.getContext("2d");
    let scale = 0;
    canvas.style.aspectRatio = `${W} / ${H}`;
    const paint = () => {
      if (!scale) return fit();
      const k = canvas.width / W;
      ctx.setTransform(k, 0, 0, k, 0, 0);
      ctx.clearRect(0, 0, W, H);
      X.cssScale = scale;
      draw(ctx);
    };
    const fit = () => {
      const width = canvas.clientWidth;
      if (!width) return;
      const dpr = Math.min(2.5, window.devicePixelRatio || 1);
      const px = Math.round(width * dpr);
      if (canvas.width !== px) {
        canvas.width = px;
        canvas.height = Math.round((px * H) / W);
      }
      scale = width / W;
      paint();
    };
    /* The first paint comes from the caller, once there is something to draw. */
    const observer = new ResizeObserver(() => scale && fit());
    observer.observe(canvas);
    return {paint, destroy: () => observer.disconnect(), toLogical: clientX => (clientX - canvas.getBoundingClientRect().left) / scale};
  };
  X.cssScale = 1;

  /* ---------- drawing vocabulary ---------- */
  let family = "";
  X.font = (size, weight = 600) => {
    family = family || getComputedStyle(document.body).fontFamily;
    /* Never let canvas text fall below 11.5 CSS pixels, however small the stage is. */
    return `${weight} ${Math.max(size, 11.5 / X.cssScale)}px ${family}`;
  };
  X.text = (ctx, value, x, y, {size = 16, weight = 600, color = X.INK, align = "left", base = "middle", halo = null, alpha = 1} = {}) => {
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.font = X.font(size, weight);
    ctx.textAlign = align;
    ctx.textBaseline = base;
    if (halo) {
      ctx.lineJoin = "round";
      ctx.lineWidth = 5;
      ctx.strokeStyle = halo;
      ctx.strokeText(value, x, y);
    }
    ctx.fillStyle = color;
    ctx.fillText(value, x, y);
    ctx.restore();
  };
  X.rr = (ctx, x, y, w, h, r) => {
    ctx.beginPath();
    ctx.roundRect(x, y, w, h, r);
  };
  /* A paper tag centred on (x, y), kept inside the stage. */
  X.tag = (ctx, value, x, y, {size = 15, color = X.INK, fill = "#fff", stroke = null, weight = 650, alpha = 1, W = 1000} = {}) => {
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.font = X.font(size, weight);
    const real = Math.max(size, 11.5 / X.cssScale);
    const w = ctx.measureText(value).width + real * 1.1;
    const h = real * 1.65;
    const left = U.clamp(x - w / 2, 6, W - w - 6);
    X.rr(ctx, left, y - h / 2, w, h, h * 0.28);
    ctx.fillStyle = fill;
    ctx.fill();
    if (stroke) {
      ctx.strokeStyle = stroke;
      ctx.lineWidth = 1.6;
      ctx.stroke();
    }
    ctx.fillStyle = color;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(value, left + w / 2, y + 0.5);
    ctx.restore();
    return {left, w, h};
  };
  X.line = (ctx, points, {color = X.INK, width = 2, dash = null, alpha = 1, cap = "round"} = {}) => {
    if (points.length < 2) return;
    ctx.save();
    ctx.globalAlpha *= alpha;
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.lineCap = cap;
    ctx.lineJoin = "round";
    if (dash) ctx.setLineDash(dash);
    ctx.beginPath();
    points.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)));
    ctx.stroke();
    ctx.restore();
  };
  X.dot = (ctx, x, y, r, fill, stroke = null, width = 2) => {
    ctx.beginPath();
    ctx.arc(x, y, Math.max(0, r), 0, 7);
    if (fill) {
      ctx.fillStyle = fill;
      ctx.fill();
    }
    if (stroke) {
      ctx.strokeStyle = stroke;
      ctx.lineWidth = width;
      ctx.stroke();
    }
  };
  X.cross = (ctx, x, y, r, color = X.ACT, width = 3) => {
    X.line(ctx, [[x - r, y - r], [x + r, y + r]], {color, width});
    X.line(ctx, [[x - r, y + r], [x + r, y - r]], {color, width});
  };
  X.tick = (ctx, x, y, r, color = X.GOOD, width = 3) => X.line(ctx, [[x - r, y], [x - r * 0.25, y + r * 0.75], [x + r, y - r * 0.7]], {color, width});
  /* Arrow head at the end of a polyline. */
  X.head = (ctx, [x0, y0], [x1, y1], size, color) => {
    const a = Math.atan2(y1 - y0, x1 - x0);
    ctx.save();
    ctx.translate(x1, y1);
    ctx.rotate(a);
    ctx.beginPath();
    ctx.moveTo(size * 0.5, 0);
    ctx.lineTo(-size, size * 0.62);
    ctx.lineTo(-size * 0.6, 0);
    ctx.lineTo(-size, -size * 0.62);
    ctx.closePath();
    ctx.fillStyle = color;
    ctx.fill();
    ctx.restore();
  };
  /* Round the corners of a polyline (Catmull-Rom). */
  X.smooth = (points, steps = 8) =>
    points.flatMap((p1, i) => {
      if (i === points.length - 1) return [p1];
      const p0 = points[i - 1] || p1;
      const p2 = points[i + 1];
      const p3 = points[i + 2] || p2;
      return Array.from({length: steps}, (_, k) => {
        const t = k / steps;
        return [0, 1].map(a => 0.5 * (2 * p1[a] + (p2[a] - p0[a]) * t + (2 * p0[a] - 5 * p1[a] + 4 * p2[a] - p3[a]) * t * t + (3 * p1[a] - p0[a] - 3 * p2[a] + p3[a]) * t * t * t));
      });
    });
  /* Part of a polyline, from 0 to fraction t of its length. */
  X.part = (points, t) => {
    if (t >= 1) return points;
    const lengths = points.slice(1).map((p, i) => Math.hypot(p[0] - points[i][0], p[1] - points[i][1]));
    let left = lengths.reduce((a, b) => a + b, 0) * Math.max(0, t);
    const out = [points[0]];
    for (let i = 0; i < lengths.length; i += 1) {
      if (left >= lengths[i]) {
        out.push(points[i + 1]);
        left -= lengths[i];
      } else {
        const k = lengths[i] ? left / lengths[i] : 0;
        out.push([X.lerp(points[i][0], points[i + 1][0], k), X.lerp(points[i][1], points[i + 1][1], k)]);
        break;
      }
    }
    return out;
  };
  X.along = (points, t) => {
    const p = X.part(points, t);
    const end = p[p.length - 1];
    const before = p.length > 1 ? p[p.length - 2] : points[0];
    const ahead = p.length > 1 ? end : points[1] || end;
    return {x: end[0], y: end[1], angle: Math.atan2(ahead[1] - before[1], ahead[0] - before[0])};
  };
  /* Stipple: an evenly spreading dot sequence, so density reads as probability. */
  X.stipple = (ctx, x, y, w, h, density, {color = X.INK, r = 1.5, gap = 7, seed = 0} = {}) => {
    if (w > h * 2.5 && h > 12) {
      /* Wide strips are filled in squares, otherwise the sequence shows up as stripes. */
      const n = Math.round(w / h);
      for (let i = 0; i < n; i += 1) X.stipple(ctx, x + (i * w) / n, y, w / n, h, density, {color, r, gap, seed: seed + i * 13});
      return;
    }
    const n = Math.round((U.clamp(density, 0, 1) * w * h) / (gap * gap));
    const ox = X.hash(seed + 1);
    const oy = X.hash(seed + 7);
    ctx.fillStyle = color;
    ctx.beginPath();
    for (let i = 1; i <= n; i += 1) {
      const px = x + ((ox + i * 0.7548776662) % 1) * w;
      const py = y + ((oy + i * 0.569840291) % 1) * h;
      ctx.moveTo(px + r, py);
      ctx.arc(px, py, r, 0, 7);
    }
    ctx.fill();
  };
  /* Hatching marks what the agent has no information about. Call with a current path. */
  X.hatch = (ctx, {x, y, w, h}, {color = "#cfd9e6", gap = 9, width = 1.2, slope = 1} = {}) => {
    ctx.save();
    ctx.clip();
    ctx.strokeStyle = color;
    ctx.lineWidth = width;
    ctx.beginPath();
    for (let d = -h; d < w + h; d += gap) {
      ctx.moveTo(x + d, slope > 0 ? y + h : y);
      ctx.lineTo(x + d + h, slope > 0 ? y : y + h);
    }
    ctx.stroke();
    ctx.restore();
  };

  /* ---------- player: steps through computed cycles, phase by phase ---------- */
  X.player = ({cycles, phases, duration, blocked = () => false, onChange}) => {
    let cycle = 0;
    let phase = 0;
    let t = 0;
    let raf = null;
    let playing = false;
    let speed = 1;
    let last = 0;
    const emit = () => onChange(api);
    const halt = () => {
      if (raf) cancelAnimationFrame(raf);
      raf = null;
    };
    const next = () => {
      if (phase + 1 < phases(cycle)) phase += 1;
      else if (cycle + 1 < cycles()) {
        cycle += 1;
        phase = 0;
      } else return false;
      t = 0;
      return true;
    };
    const frame = now => {
      const elapsed = U.clamp(now - last, 0, 64); // the first frame can carry an earlier timestamp
      last = now;
      t = U.reducedMotion() ? 1 : Math.min(1, t + (elapsed * speed) / duration(cycle, phase));
      if (t >= 1) {
        if (playing && !blocked(api) && next()) raf = requestAnimationFrame(frame);
        else {
          raf = null;
          playing = false;
        }
      } else raf = requestAnimationFrame(frame);
      emit();
    };
    const run = () => {
      halt();
      last = performance.now();
      raf = requestAnimationFrame(frame);
    };
    const api = {
      get cycle() { return cycle; },
      get phase() { return phase; },
      get t() { return t; },
      get playing() { return playing; },
      get atEnd() { return cycle === cycles() - 1 && phase === phases(cycle) - 1 && t >= 1; },
      get atStart() { return cycle === 0 && phase === 0 && t === 0; },
      /* Progress of phase i in the current cycle: 0 not started, 1 finished. */
      of: i => (phase > i ? 1 : phase === i ? t : 0),
      setSpeed: value => { speed = value; },
      step() {
        playing = false;
        if (t > 0 && (blocked(api) || !next())) {
          t = 1;
          halt();
          return emit();
        }
        run();
        emit();
      },
      play() {
        if (playing) return api.pause();
        if (api.atEnd) {
          if (blocked(api)) return;
          api.go(0, 0, 0);
        }
        if (t >= 1 && (blocked(api) || !next())) return;
        playing = true;
        run();
        emit();
      },
      pause() {
        playing = false;
        halt();
        emit();
      },
      back() {
        playing = false;
        halt();
        if (phase > 0) phase -= 1;
        else if (cycle > 0) {
          cycle -= 1;
          phase = phases(cycle) - 1;
        } else {
          t = 0;
          return emit();
        }
        t = 1;
        emit();
      },
      go(c, p = 0, progress = 1) {
        playing = false;
        halt();
        cycle = U.clamp(c, 0, cycles() - 1);
        phase = U.clamp(p, 0, phases(cycle) - 1);
        t = progress;
        emit();
      },
      destroy: halt,
    };
    return api;
  };

  /* Space plays, "." steps, "," goes back. Arrow keys stay with the slide deck. */
  X.keys = player => {
    const handler = event => {
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      if (["INPUT", "SELECT", "TEXTAREA"].includes(event.target.tagName)) return;
      const onButton = event.target.closest && event.target.closest("button, summary, a");
      if (event.key === " " && !onButton) {
        event.preventDefault();
        player.play();
      } else if (event.key === ".") player.step();
      else if (event.key === ",") player.back();
    };
    document.addEventListener("keydown", handler);
    return () => document.removeEventListener("keydown", handler);
  };

  X.controls = ({extra = "", speeds = [[0.5, "Half speed"], [1, "Normal speed"], [2.5, "Fast"]]} = {}) => `
    <div class="xr-controls">
      <button type="button" class="xr-btn" data-x="back">Back</button>
      <button type="button" class="xr-btn xr-btn-main" data-x="step">Step</button>
      <button type="button" class="xr-btn" data-x="play">Play</button>
      <button type="button" class="xr-btn" data-x="restart">Restart</button>
      <label class="xr-speed"><span class="xr-hide">Speed</span><select data-x="speed">${speeds.map(([v, n]) => `<option value="${v}"${v === 1 ? " selected" : ""}>${n}</option>`).join("")}</select></label>
      ${extra}
    </div>`;
  X.bindControls = (root, player) => {
    const $ = name => U.q(root, `[data-x="${name}"]`);
    $("back").addEventListener("click", () => player.back());
    $("step").addEventListener("click", () => player.step());
    $("play").addEventListener("click", () => player.play());
    $("restart").addEventListener("click", () => player.go(0, 0, 0));
    $("speed").addEventListener("change", e => player.setSpeed(Number(e.target.value)));
    return {
      sync(isBlocked) {
        $("play").textContent = player.playing ? "Pause" : player.atEnd && !isBlocked ? "Replay" : "Play";
        $("back").disabled = player.atStart;
        $("step").disabled = isBlocked || player.atEnd;
        $("play").disabled = isBlocked;
      },
    };
  };
})();
