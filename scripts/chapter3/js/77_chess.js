/* Minimax and alpha–beta on a chess board (data from chapter3_chess.py).
   Left: the board shows the position the search imagines now, with the White move (blue arrow) and the Black answer
   (orange arrow). Right: the game tree, root (White, MAX) → three White moves (Black, MIN) → nine leaves.
   Mode Minimax looks at every leaf; mode Alpha–beta stops a MIN node as soon as α ≥ β. The order can be switched. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const BLUE = "#1f63ad", ORANGE = "#b34a14", GREEN = "#1d8a5b", INK = "#21374e", RING = "#d68a00", CUT = "#9aa8b5";
  const GLYPH = {k: "♚", q: "♛", r: "♜", b: "♝", n: "♞", p: "♟"};
  const WORTH = {k: 0, q: 9, r: 5, b: 3, n: 3, p: 1};
  const MATE = -1000;
  const show = v => v === null || v === undefined ? "?" : v <= MATE ? "−∞" : v === Infinity ? "+∞" : v === -Infinity ? "−∞" : v > 0 ? `+${v}` : String(v).replace("-", "−");
  const sq = s => [s.charCodeAt(0) - 97, 8 - Number(s[1])];           /* file 0-7, row 0 = rank 8 */

  function horizon(D, orderKey) {
    /* depth limit 1: stop after White's move and count the material; Black's answers are behind the horizon */
    const T = D.tree, O = D.orders[orderKey], out = [], val = {};
    let best = -Infinity, bestW = null;
    const snap = o => out.push(Object.assign({val: {...val}, bound: {}, cut: new Set(), seen: new Set(), alpha: -Infinity, beta: Infinity, looked: 0, bestW}, o));
    snap({at: [], say: "Depth limit <b>1</b>: the program makes one White move in its head, then stops and evaluates the material. Press <b>Next step</b>."});
    O.white.forEach(w => {
      const m = T[w];
      val[w] = m.d1;
      if (m.d1 > best) { best = m.d1; bestW = w; }
      snap({at: [w], say: `Imagine <b>${m.san}</b>. ${m.say} The depth limit is reached: evaluate. Material: <b>${show(m.d1)}</b>. ` +
            "What Black answers is <b>behind the horizon</b>: the program does not look."});
    });
    snap({at: [bestW, null], done: true, say: `Depth 1 plays <b>${T[bestW].san}</b> (${show(best)}). It can not see that Black answers exd5 and takes the queen: ` +
          `at depth 2 the same move is worth <b>${show(Math.min(...T[bestW].replies.map(r => r.value)))}</b>. This is the <b>horizon effect</b>. Switch to Depth 2.`});
    return out;
  }

  function frames(D, mode, orderKey) {
    if (mode === "depth1") return horizon(D, orderKey);
    const T = D.tree, O = D.orders[orderKey], prune = mode === "alphabeta";
    const out = [], val = {}, bound = {}, cut = new Set(), seen = new Set();
    let alpha = -Infinity, best = -Infinity, bestW = null, looked = 0;
    const snap = o => out.push(Object.assign({val: {...val}, bound: {...bound}, cut: new Set(cut), seen: new Set(seen), alpha, beta: Infinity, looked, bestW}, o));
    snap({at: [], step: 0, say: `White (MAX) is to move. ${prune ? "α = −∞: White is sure of nothing yet. " : ""}The search will try White's moves from left to right. Press <b>Next step</b>.`});
    O.white.forEach((w, wi) => {
      const m = T[w];
      let v = Infinity, beta = Infinity;
      snap({at: [w], beta, step: 2, say: `Imagine <b>${m.san}</b>. ${m.say} Now <b>Black (MIN)</b> is to move: what is Black's best answer?`});
      const reps = O.replies[w];
      for (let ri = 0; ri < reps.length; ri++) {
        const r = reps[ri], rep = m.replies[r];
        looked++; seen.add(`${w}.${r}`); val[`${w}.${r}`] = rep.value;
        v = Math.min(v, rep.value); beta = Math.min(beta, v);
        const tail = rep.value <= MATE ? "White is checkmated: the value is <b>−∞</b>." : `Material now: <b>${show(rep.value)}</b> for White.`;
        snap({at: [w, r], beta, step: 1, say: `${m.san} ${rep.san}: ${rep.say} ${tail}` +
              (prune ? ` MIN at ${m.san} is now sure of β = ${show(beta)}.` : "")});
        if (prune && alpha >= beta && ri < reps.length - 1) {
          reps.slice(ri + 1).forEach(k => cut.add(`${w}.${k}`));
          bound[w] = v;
          snap({at: [w, r], beta, step: 4, say: `<b>Cut!</b> α = ${show(alpha)} ≥ β = ${show(beta)}. White already has ${show(alpha)} with ${T[bestW].san}, and here Black can hold White to ${show(v)} or less. ` +
                `White will never play ${m.san}, so the other ${reps.length - ri - 1 === 1 ? "answer is" : `${reps.length - ri - 1} answers are`} <b>never looked at</b>.`});
          break;
        }
      }
      val[w] = v;
      const better = v > best;
      if (better) { best = v; bestW = w; }
      if (prune) alpha = Math.max(alpha, best);
      snap({at: [], step: 3, say: `Back at the root. ${bound[w] !== undefined ? `${m.san} is worth <b>${show(v)} or less</b>` : `MIN takes the smallest: <b>${m.san} = min(${m.replies.map(x => show(x.value)).join(", ")}) = ${show(v)}</b>`}. ` +
            (better ? `It is the best move so far${prune ? `: α = ${show(alpha)}` : ""}.` : `${T[bestW].san} (${show(best)}) stays the best.`)});
    });
    snap({at: [bestW, null], step: 5, done: true,
          say: `Finished: White plays <b>${T[bestW].san}</b>, value <b>${show(best)}</b>. ${prune ? `Alpha–beta looked at <b>${looked} of 9</b> leaves and found the same move as minimax.` : `Minimax looked at all <b>${looked} of 9</b> leaves.`} ` +
               `The biggest capture, Qxd5, is worth only ${show(Math.min(...T[0].replies.map(r => r.value)))}.`});
    return out;
  }

  Sims["k3-chess"] = function (root) {
    const D = JSON.parse(U.q(root, "script[data-chess]").textContent);
    const T = D.tree;
    let mode = D.mode, order = "listed", F = frames(D, mode, order), at = 0;
    const clock = U.ticker();
    root.innerHTML = `
      <div class="c2-toolbar pq-bar">
        <span class="c2-seg" data-k="mode">${D.modes.map(m => `<button type="button" data-mode="${m}">${D.labels[m]}</button>`).join("")}</span>
        <span class="c2-seg" data-k="order"${D.modes.includes("alphabeta") ? "" : " hidden"}><button type="button" data-order="listed">As the moves come</button><button type="button" data-order="best">Best moves first</button></span>
        <span class="pq-nav"><button type="button" data-pq="first" aria-label="Back to the start">⏮</button><button type="button" data-pq="back">◀ Back</button>
        <button type="button" class="button-primary" data-pq="next">Next step ▶</button><button type="button" data-pq="play">▶ Play</button><b data-pq="count"></b></span></div>
      <div class="k3-chess-grid">
        <figure class="k3-chess-board"><svg viewBox="-18 0 418 418" data-pq="board" role="img"></svg><figcaption data-pq="mat"></figcaption></figure>
        <div class="k3-chess-right">
          <div class="pq-graph"><svg viewBox="0 0 640 330" data-pq="tree" role="img"></svg>
            <div class="pq-legend"><span><i class="pq-ring" style="border-color:${RING}"></i>now</span><span><i style="background:#e3effc;border-color:${BLUE}"></i>White = MAX</span><span><i style="background:#fdeadf;border-color:${ORANGE}"></i>Black = MIN</span><span><i style="background:#eef1f4;border-color:${CUT}"></i>cut: never looked at</span><span><i style="background:#fff;border-color:${GREEN}"></i>chosen</span></div></div>
          <div class="k3-chess-stats" data-pq="stats"></div>
          <section class="c2-panel pq-say" style="--pq:${RING}"><h4 data-pq="phase"></h4><div data-pq="say" aria-live="polite"></div></section>
        </div></div>`;
    const $ = n => U.q(root, `[data-pq="${n}"]`);

    const position = path => {
      let b = {...D.start};
      const mv = (f, t) => { b[t] = b[f]; delete b[f]; };
      if (path[0] !== undefined && path[0] !== null) mv(T[path[0]].from, T[path[0]].to);
      if (path[1] !== undefined && path[1] !== null) mv(T[path[0]].replies[path[1]].from, T[path[0]].replies[path[1]].to);
      return b;
    };

    const arrow = (from, to, colour) => {
      const [x1, y1] = sq(from).map(c => c * 50 + 25), [x2, y2] = sq(to).map(c => c * 50 + 25);
      const a = Math.atan2(y2 - y1, x2 - x1), ex = x2 - 14 * Math.cos(a), ey = y2 - 14 * Math.sin(a);
      const head = [[x2, y2], [ex - 9 * Math.sin(a), ey + 9 * Math.cos(a)], [ex + 9 * Math.sin(a), ey - 9 * Math.cos(a)]].map(p => p.join(",")).join(" ");
      return `<line x1="${x1}" y1="${y1}" x2="${ex}" y2="${ey}" stroke="${colour}" stroke-width="8" stroke-linecap="round" opacity=".8"/><polygon points="${head}" fill="${colour}" opacity=".85"/>`;
    };

    const drawBoard = f => {
      const path = f.at, b = position(path), out = [];
      for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++)
        out.push(`<rect x="${c * 50}" y="${r * 50}" width="50" height="50" fill="${(r + c) % 2 ? "#b58863" : "#f0d9b5"}"/>`);
      const mark = (s, colour) => { const [c, r] = sq(s); out.push(`<rect x="${c * 50}" y="${r * 50}" width="50" height="50" fill="${colour}" opacity=".38"/>`); };
      const w = path[0], r = path[1];
      if (w !== undefined && w !== null) { mark(T[w].from, BLUE); mark(T[w].to, BLUE); }
      if (r !== undefined && r !== null) { const rep = T[w].replies[r]; mark(rep.from, ORANGE); mark(rep.to, ORANGE); }
      for (let i = 0; i < 8; i++) {
        out.push(`<text x="${i * 50 + 46}" y="414" class="k3-chess-co">${"abcdefgh"[i]}</text><text x="-9" y="${i * 50 + 30}" class="k3-chess-co">${8 - i}</text>`);
      }
      Object.entries(b).forEach(([s, p]) => {
        const [c, rr] = sq(s), white = p === p.toUpperCase();
        out.push(`<text x="${c * 50 + 25}" y="${rr * 50 + 40}" class="k3-chess-pc ${white ? "w" : "b"}">${GLYPH[p.toLowerCase()]}\uFE0E</text>`);
      });
      if (w !== undefined && w !== null) out.push(arrow(T[w].from, T[w].to, f.done ? GREEN : BLUE));
      if (r !== undefined && r !== null) out.push(arrow(T[w].replies[r].from, T[w].replies[r].to, ORANGE));
      const mated = r !== undefined && r !== null && T[w].replies[r].value <= MATE;
      if (mated) out.push(`<rect x="90" y="176" width="220" height="48" rx="10" fill="#b3261e" opacity=".92"/><text x="200" y="208" class="k3-chess-mate">Checkmate: −∞</text>`);
      $("board").innerHTML = out.join("");
      const sum = Object.values(b).reduce((s, p) => s + WORTH[p.toLowerCase()] * (p === p.toUpperCase() ? 1 : -1), 0);
      const line = (w === undefined || w === null) ? "The start position" : `${T[w].san}${r !== undefined && r !== null ? " " + T[w].replies[r].san : ""}`;
      $("mat").innerHTML = `<b>${line}</b> · material White − Black: <b>${mated ? "mate, −∞" : show(sum)}</b>`;
      $("board").setAttribute("aria-label", `Chess board: ${line}. Material ${mated ? "checkmate" : show(sum)}.`);
    };

    const drawTree = f => {
      const O = D.orders[order], out = [], R = {x: 320, y: 44};
      const wx = i => 110 + 210 * i, lx = (i, j) => wx(i) + (j - 1) * 64;
      const chosen = f.done ? f.bestW : null, d1 = mode === "depth1";
      if (d1) out.push(`<line x1="0" x2="640" y1="200" y2="200" stroke="#b3261e" stroke-width="2.5" stroke-dasharray="9 6"/><text x="634" y="194" class="pq-t" style="fill:#b3261e;text-anchor:end;font-size:13px">depth limit: the horizon</text>`);
      O.white.forEach((w, i) => {
        const m = T[w], on = chosen === w;
        out.push(`<line x1="${R.x}" y1="${R.y + 22}" x2="${wx(i)}" y2="${150 - 24}" stroke="${on ? GREEN : "#9fb3c4"}" stroke-width="${on ? 6 : 2.5}" stroke-linecap="round"/>`);
        out.push(`<text x="${(R.x + wx(i)) / 2 + (i === 1 ? 26 : i === 0 ? -14 : 14)}" y="${(R.y + 150) / 2 + 4}" class="k3-chess-mv" style="fill:${BLUE}">${m.san}</text>`);
        O.replies[w].forEach((r, j) => {
          const key = `${w}.${r}`, isCut = f.cut.has(key) || d1, seen = f.seen.has(key);
          out.push(`<line x1="${wx(i)}" y1="${150 + 24}" x2="${lx(i, j)}" y2="${262 - 20}" stroke="${isCut ? CUT : "#9fb3c4"}" stroke-width="2.5" stroke-dasharray="${isCut ? "6 5" : ""}"/>`);
          if (f.at[0] === w && f.at[1] === r) out.push(`<circle cx="${lx(i, j)}" cy="262" r="31" fill="none" stroke="${RING}" stroke-width="5" class="pq-pulse"/>`);
          const v = m.replies[r].value;
          out.push(`<rect x="${lx(i, j) - 26}" y="${262 - 19}" width="52" height="38" rx="7" fill="${isCut ? "#eef1f4" : seen ? "#fff" : "#f4f7f9"}" stroke="${isCut ? CUT : seen ? (v <= MATE ? "#b3261e" : INK) : "#b9c8d5"}" stroke-width="2.5" stroke-dasharray="${isCut ? "5 4" : ""}"/>`);
          out.push(`<text x="${lx(i, j)}" y="${262 + 7}" class="pq-n" style="font-size:18px;${isCut || !seen ? `fill:${CUT}` : v <= MATE ? "fill:#b3261e" : ""}">${d1 ? "?" : isCut ? "✂" : seen ? show(v) : "?"}</text>`);
          out.push(`<text x="${lx(i, j)}" y="${262 + 38}" class="k3-chess-mv" style="fill:${isCut ? CUT : ORANGE}">${m.replies[r].san}</text>`);
        });
        const known = f.val[w] !== undefined, x = wx(i), y = 150, s = 26;
        if (f.at.length === 1 && f.at[0] === w || (f.at.length === 2 && f.at[0] === w && f.at[1] === null)) out.push(`<circle cx="${x}" cy="${y}" r="36" fill="none" stroke="${RING}" stroke-width="5" class="pq-pulse"/>`);
        out.push(`<polygon points="${x - s * 1.15},${y - s * 0.72} ${x + s * 1.15},${y - s * 0.72} ${x},${y + s}" fill="#fdeadf" stroke="${on ? GREEN : ORANGE}" stroke-width="${on ? 4 : 3}" stroke-linejoin="round"/>`);
        out.push(`<text x="${x}" y="${y + 2}" class="pq-n" style="font-size:17px;fill:${ORANGE}">${known ? (f.bound[w] !== undefined ? "≤" : "") + show(f.val[w]) : "?"}</text>`);
      });
      if (f.at.length === 0) out.push(`<circle cx="${R.x}" cy="${R.y}" r="36" fill="none" stroke="${RING}" stroke-width="5" class="pq-pulse"/>`);
      const s = 26;
      out.push(`<polygon points="${R.x},${R.y - s} ${R.x - s * 1.15},${R.y + s * 0.72} ${R.x + s * 1.15},${R.y + s * 0.72}" fill="#e3effc" stroke="${BLUE}" stroke-width="3" stroke-linejoin="round"/>`);
      out.push(`<text x="${R.x}" y="${R.y + 11}" class="pq-n" style="font-size:17px;fill:${BLUE}">${f.done ? show(f.val[f.bestW]) : "?"}</text>`);
      out.push(`<text x="6" y="${R.y + 6}" class="pq-t" style="fill:${BLUE};text-anchor:start">White · MAX</text>`,
               `<text x="6" y="98" class="pq-t" style="fill:${ORANGE};text-anchor:start;font-size:13px">Black · MIN</text>`,
               `<text x="6" y="322" class="pq-t" style="fill:${INK};text-anchor:start;font-size:13px">leaves: material</text>`);
      $("tree").innerHTML = out.join("");
      $("tree").setAttribute("aria-label", `Game tree. ${$("say") ? $("say").textContent : ""}`);
    };

    const draw = () => {
      const f = F[at];
      drawBoard(f);
      $("phase").textContent = at === 0 ? "Start" : at === F.length - 1 ? "The answer" : `Step ${at} of ${F.length - 1}`;
      $("say").innerHTML = f.say;
      drawTree(f);
      const ab = mode === "alphabeta";
      if (mode === "depth1") {
        $("stats").innerHTML = `<div style="--c:#b3261e"><span>Depth limit</span><b>1 half-move</b></div><div style="--c:${BLUE}"><span>Best so far</span><b>${f.bestW === null ? "—" : `${T[f.bestW].san} ${show(f.val[f.bestW])}`}</b></div>`;
      } else
      $("stats").innerHTML = `<div style="--c:${INK}"><span>Leaves looked at</span><b>${f.looked} of 9</b></div>` +
        (ab ? `<div style="--c:${BLUE}"><span>α at the root</span><b>${show(f.alpha)}</b></div><div style="--c:${ORANGE}"><span>β at this MIN node</span><b>${f.at.length ? show(f.beta) : "—"}</b></div>`
            : `<div style="--c:${BLUE}"><span>Best so far</span><b>${f.bestW === null ? "—" : `${T[f.bestW].san} ${show(f.val[f.bestW])}`}</b></div>`);
      $("count").textContent = `step ${at} / ${F.length - 1}`;
      $("back").disabled = $("first").disabled = at === 0;
      $("next").disabled = at === F.length - 1;
      $("play").textContent = clock.running ? "❚❚ Pause" : "▶ Play";
      U.qa(root, "[data-mode]").forEach(b => b.classList.toggle("selected", b.dataset.mode === mode));
      U.qa(root, "[data-order]").forEach(b => b.classList.toggle("selected", b.dataset.order === order));
    };
    const go = d => {
      at = U.clamp(at + d, 0, F.length - 1);
      if (at === F.length - 1) clock.stop();
      draw();
    };
    const reset = () => { clock.stop(); F = frames(D, mode, order); at = 0; draw(); };
    root.addEventListener("click", e => {
      const m = e.target.closest("[data-mode]"), o = e.target.closest("[data-order]");
      if (m) { mode = m.dataset.mode; return reset(); }
      if (o) { order = o.dataset.order; return reset(); }
      const b = e.target.closest("[data-pq]");
      if (!b || !b.matches("button")) return;
      const k = b.dataset.pq;
      if (k !== "play") clock.stop();
      if (k === "next") go(1);
      else if (k === "back") go(-1);
      else if (k === "first") { at = 0; draw(); }
      else if (k === "play") {
        if (clock.running) clock.stop();
        else {
          if (at === F.length - 1) at = 0;
          clock.start(() => go(1), U.reducedMotion() ? 2800 : 1700);
        }
        draw();
      }
    });
    draw();
    return () => clock.stop();
  };
})();
