/* Minimax, step by step, on the three-level tree of the slide (positions, children and leaves come from Python).
   A depth-first search: enter a node, read the leaves, and on the way back write min(…) or max(…) beside
   every triangle. The algorithm steps and the rows of the trace table light up with the frames. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const BLUE = "#1f63ad", ORANGE = "#b34a14", GREEN = "#1d8a5b", INK = "#21374e", RING = "#d68a00";
  const show = v => String(v).replace("-", "−");

  function run(N) {
    const frames = [], values = {}, partial = {}, done = [];
    const snap = (extra) => frames.push(Object.assign({values: {...values}, partial: JSON.parse(JSON.stringify(partial)), done: done.slice()}, extra));
    snap({cur: null, step: 0, say: "Nothing is known yet. Minimax starts at the root and goes down on the left, like a depth-first search. Press <b>Next step</b>."});
    const visit = id => {
      const n = N[id];
      if (n.kind === "leaf") {
        values[id] = n.value;
        snap({cur: id, step: 1, say: `A leaf: the game is over. Return its utility <b>${show(n.value)}</b>.`});
        return n.value;
      }
      const who = n.kind === "max" ? "MAX" : "MIN";
      partial[id] = [];
      snap({cur: id, step: 2, say: `Enter <b>${n.name}</b>. ${who} is to move here: call minimax on the children, from left to right.`});
      for (const k of n.kids) {
        const v = visit(k);
        partial[id].push(v);
        if (partial[id].length < n.kids.length) snap({cur: id, step: 2, say: `Back at <b>${n.name}</b> with ${show(v)}. One child is still open.`});
      }
      const vals = partial[id];
      const v = n.kind === "max" ? Math.max(...vals) : Math.min(...vals);
      values[id] = v;
      done.push(id);
      snap({cur: id, step: n.kind === "max" ? 3 : 4, row: done.length - 1,
            say: `All children of <b>${n.name}</b> are known. ${who} takes the ${n.kind === "max" ? "largest" : "smallest"}: <b>${n.kind}(${vals.map(show).join(", ")}) = ${show(v)}</b>.`});
      return v;
    };
    const v = visit(0);
    const line = [];
    for (let id = 0; N[id].kind !== "leaf";) {
      const n = N[id];
      const k = n.kids.find(c => values[c] === values[id]);
      line.push([id, k]);
      id = k;
    }
    const move = N[line[0][1]].name;
    snap({cur: null, step: 5, row: done.length - 1, line,
          say: `Finished. The value of the game is <b>${show(v)}</b>: MAX plays <b>${move}</b>. The green line is the game when both sides play perfectly.`});
    return frames;
  }

  Sims["k3-minimax"] = function (root) {
    const N = JSON.parse(U.q(root, "script[data-tree]").textContent).nodes;
    const slide = root.closest(".slide") || document;
    const algoSteps = U.qa(slide, ".k3-algo li");
    const traceRows = U.qa(slide, ".k3-trace tbody tr");
    const frames = run(N);
    let at = 0;
    const clock = U.ticker();
    root.innerHTML = `
      <div class="c2-toolbar pq-bar"><span class="ids-kind"><b>Minimax</b> is a depth-first search: values are known only on the way back up.</span>
        <span class="pq-nav"><button type="button" data-pq="first" aria-label="Back to the start">⏮</button><button type="button" data-pq="back">◀ Back</button>
        <button type="button" class="button-primary" data-pq="next">Next step ▶</button><button type="button" data-pq="play">▶ Play</button><b data-pq="count"></b></span></div>
      <div class="pq-graph"><svg viewBox="0 0 1000 425" data-pq="svg" role="img"></svg>
        <div class="pq-legend"><span><i class="pq-ring" style="border-color:${RING}"></i>now</span><span><i style="background:#e3effc;border-color:${BLUE}"></i>MAX: takes the largest</span><span><i style="background:#fdeadf;border-color:${ORANGE}"></i>MIN: takes the smallest</span><span><i style="background:#fff;border-color:${GREEN}"></i>best play</span></div></div>
      <section class="c2-panel pq-say" style="--pq:${RING}"><h4 data-pq="phase"></h4><div data-pq="say" aria-live="polite"></div></section>`;
    const $ = n => U.q(root, `[data-pq="${n}"]`);

    const tri = (n, text, colour, fill) => {
      const s = 30, x = n.x, y = n.y;
      const pts = n.kind === "max" ? `${x},${y - s} ${x - s * 1.15},${y + s * 0.72} ${x + s * 1.15},${y + s * 0.72}`
                                   : `${x - s * 1.15},${y - s * 0.72} ${x + s * 1.15},${y - s * 0.72} ${x},${y + s}`;
      return `<polygon points="${pts}" fill="${fill}" stroke="${colour}" stroke-width="3" stroke-linejoin="round"/>` +
             `<text x="${x}" y="${y + (n.kind === "max" ? 12 : 2)}" class="pq-n" style="fill:${colour}">${text}</text>`;
    };

    const draw = () => {
      const f = frames[at], out = [];
      const line = new Set((f.line || []).map(([a, b]) => `${a}|${b}`));
      N.forEach(n => n.kids.forEach(k => {
        const on = line.has(`${n.id}|${k}`);
        out.push(`<line x1="${n.x}" y1="${n.y + 22}" x2="${N[k].x}" y2="${N[k].y - 22}" stroke="${on ? GREEN : "#9fb3c4"}" stroke-width="${on ? 6 : 2.5}" stroke-linecap="round"/>`);
      }));
      [["MAX", BLUE], ["MIN", ORANGE], ["MAX", BLUE], ["end", INK]].forEach(([w, c], d) => out.push(`<text x="4" y="${58 + 104 * d}" class="pq-t" style="fill:${c};text-anchor:start">${w}</text>`));
      N.forEach(n => {
        const known = f.values[n.id] !== undefined;
        if (n.id === f.cur) out.push(`<circle cx="${n.x}" cy="${n.y}" r="40" fill="none" stroke="${RING}" stroke-width="5" class="pq-pulse"/>`);
        if (n.kind === "leaf") {
          const onLine = [...line].some(e => e.endsWith(`|${n.id}`));
          out.push(`<rect x="${n.x - 22}" y="${n.y - 19}" width="44" height="38" rx="7" fill="${known ? "#fff" : "#f4f7f9"}" stroke="${onLine ? GREEN : known ? INK : "#b9c8d5"}" stroke-width="${onLine ? 4 : 2.5}"/>` +
                   `<text x="${n.x}" y="${n.y + 7}" class="pq-n" style="${known ? "" : "fill:#9aa8b5"}">${show(n.value)}</text>`);
          return;
        }
        const colour = n.kind === "max" ? BLUE : ORANGE;
        out.push(tri(n, known ? show(f.values[n.id]) : "?", colour, n.kind === "max" ? "#e3effc" : "#fdeadf"));
        if (n.id) out.push(`<text x="${n.x - 40}" y="${n.y + 5}" class="pq-t" style="text-anchor:end;fill:${INK}">${n.name}</text>`);
        const p = f.partial[n.id];
        if (p) {
          const open = n.kids.length - p.length;
          const text = known ? `${n.kind}(${p.map(show).join(", ")}) = ${show(f.values[n.id])}`
                             : `${n.kind}(${p.map(show).concat(Array(open).fill("…")).join(", ")})`;
          const below = n.depth === 2;   /* little room beside: write it under the two leaves */
          out.push(`<text x="${below ? n.x : n.x + 40}" y="${below ? 410 : n.y + (n.kind === "max" ? 10 : 0)}" class="pq-c" style="fill:${colour};font-weight:800;text-anchor:${below ? "middle" : "start"}">${text}</text>`);
        }
      });
      $("svg").innerHTML = out.join("");
      $("phase").textContent = at === 0 ? "Start" : at === frames.length - 1 ? "The answer" : `Step ${at} of ${frames.length - 1}`;
      $("say").innerHTML = f.say;
      $("count").textContent = `step ${at} / ${frames.length - 1}`;
      $("back").disabled = $("first").disabled = at === 0;
      $("next").disabled = at === frames.length - 1;
      $("play").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
      $("svg").setAttribute("aria-label", `Minimax. ${$("say").textContent}`);
      algoSteps.forEach((li, i) => li.classList.toggle("pq-on", i + 1 === f.step));
      const lastRow = f.done.length - 1;
      traceRows.forEach((tr, i) => {
        tr.classList.toggle("pq-on", i === lastRow && f.row !== undefined);
        tr.style.opacity = i <= lastRow ? "" : ".35";
      });
    };
    const go = d => {
      at = U.clamp(at + d, 0, frames.length - 1);
      if (at === frames.length - 1) clock.stop();
      draw();
    };
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-pq]");
      if (!b) return;
      const k = b.dataset.pq;
      if (k !== "play") clock.stop();
      if (k === "next") go(1);
      else if (k === "back") go(-1);
      else if (k === "first") { at = 0; draw(); }
      else if (k === "play") {
        if (clock.running) clock.stop();
        else {
          if (at === frames.length - 1) at = 0;
          clock.start(() => go(1), U.reducedMotion() ? 2600 : 1500);
        }
        draw();
      }
    });
    draw();
    return () => {
      clock.stop();
      algoSteps.forEach(li => li.classList.remove("pq-on"));
      traceRows.forEach(tr => { tr.classList.remove("pq-on"); tr.style.opacity = ""; });
    };
  };
})();
