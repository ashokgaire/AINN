/* Two games against a machine that thinks ahead: tic-tac-toe to the very end, and Bagh-Chal up to a depth limit. */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const L = window.Ch3Logic;

  Sims["k3-ttt"] = function (root) {
    root.innerHTML = `
      <div class="x3-cols">
        <div><div class="x3-board" data-x="board" role="group" aria-label="Tic-tac-toe board"></div></div>
        <div class="c2-stack">
          <p class="t3-say x3-say" data-x="say" aria-live="polite"></p>
          <div class="c2-toolbar"><button type="button" data-first="X">New game, you begin</button><button type="button" data-first="O">New game, the computer begins</button><button type="button" data-x="undo">↶ Take back</button></div>
          <label class="c2-check x3-check"><input type="checkbox" data-x="values"> Show the minimax value of every free square</label>
          <section class="c2-panel"><h4>The last thought of the computer</h4><div class="x3-think" data-x="think"></div></section>
          <div class="c2-legend"><span><i class="c2-sw" style="background:#bfe6d4"></i>+1: X wins with best play</span><span><i class="c2-sw" style="background:#e4eaf0"></i>0: draw</span><span><i class="c2-sw" style="background:#f7c9bd"></i>−1: O wins</span></div>
        </div>
      </div>`;
    const $ = n => U.q(root, `[data-x="${n}"]`);
    let b, log, me = "X", think = null, timer = null;
    const turn = () => (b.filter(Boolean).length % 2 ? "O" : "X");
    const other = t => (t === "X" ? "O" : "X");
    const over = () => L.line(b) || b.every(Boolean);
    const value = i => {
      const t = turn(), c = [...b];
      c[i] = t;
      return L.tictac(c, other(t), true);
    };
    const draw = text => {
      const line = L.line(b) || [];
      const show = $("values").checked && !over() && turn() === me;
      $("board").innerHTML = b.map((c, i) => {
        const v = show && !c ? value(i) : null;
        return `<button type="button" data-cell="${i}" class="${c.toLowerCase()} ${line.includes(i) ? "line" : ""} ${v === null ? "" : `v${v}`}" ${c || over() || turn() !== me ? "disabled" : ""} aria-label="Square ${i + 1}, ${c || "free"}">${c === "X" ? `<svg viewBox="0 0 60 60"><path d="M14 14L46 46M46 14L14 46"/></svg>` : c === "O" ? `<svg viewBox="0 0 60 60"><circle cx="30" cy="30" r="17"/></svg>` : v === null ? "" : `<b>${v > 0 ? "+1" : v < 0 ? "−1" : "0"}</b>`}</button>`;
      }).join("");
      $("think").innerHTML = think ? `<div><b>${think.all.toLocaleString("en-US")}</b><span>positions with plain minimax</span></div><div><b>${think.cut.toLocaleString("en-US")}</b><span>positions with alpha–beta, the same move</span></div><p>Value of the position for X: <b>${think.v > 0 ? "+1" : think.v < 0 ? "−1" : "0"}</b>. ${think.v === 0 ? "The computer expects a draw if you make no mistake." : (think.v > 0) === (me === "X") ? "It knows that you can win." : "It knows that it will win."}</p>` : `<p>The computer has not moved yet. How many positions must it look at for its first move?</p>`;
      $("undo").disabled = !log.length;
      if (text) $("say").innerHTML = text;
    };
    const finish = () => {
      const l = L.line(b);
      return l ? (b[l[0]] === me ? "<b class='c2-good'>You win.</b> Tell me how, because this should be impossible." : "<b class='c2-bad'>The computer wins.</b> Take back a move, switch on the values and find your mistake.") : "<b>A draw.</b> With best play of both sides, tic-tac-toe is always a draw.";
    };
    const computer = () => {
      const t = turn(), max = t === "X";
      const a = {n: 0}, c = {n: 0};
      const copy = [...b];
      L.tictac(copy, t, false, a);
      const v = L.tictac(copy, t, true, c);
      const list = b.map((x, i) => i).filter(i => !b[i]);
      const move = list.find(i => value(i) === v) ?? list[0];
      think = {all: a.n, cut: c.n, v, max};
      log.push(move);
      b[move] = t;
      draw(over() ? finish() : `The computer plays ${t}. Now you.`);
    };
    const later = () => {
      clearTimeout(timer);
      if (!over()) timer = setTimeout(computer, 420);
    };
    const start = who => {
      clearTimeout(timer);
      me = who;
      b = Array(9).fill("");
      log = [];
      think = null;
      draw(me === "X" ? "You are X and begin. Try to win." : "The computer is X and thinks about the empty board.");
      if (me === "O") later();
    };
    root.addEventListener("click", e => {
      const c = e.target.closest("[data-cell]"), f = e.target.closest("[data-first]");
      if (f) return start(f.dataset.first);
      if (!c || c.disabled) return;
      b[Number(c.dataset.cell)] = me;
      log.push(Number(c.dataset.cell));
      draw(over() ? finish() : "The computer thinks.");
      later();
    });
    $("undo").addEventListener("click", () => {
      clearTimeout(timer);
      do b[log.pop()] = "";
      while (log.length && turn() !== me);
      if (turn() !== me) later();
      draw("Taken back. Try another square.");
    });
    $("values").addEventListener("change", () => draw());
    start("X");
    return () => clearTimeout(timer);
  };

  /* ---------- Bagh-Chal ---------- */
  const B = L.bagh;
  const tiger = `<ellipse cy="19" rx="20" ry="6" fill="#3a2412" opacity=".35"/><circle r="22" fill="#e58a1f" stroke="#7a3f0d" stroke-width="2"/><path d="M-19 -12L-17 -25L-6 -20ZM19 -12L17 -25L6 -20Z" fill="#e58a1f" stroke="#7a3f0d" stroke-width="2" stroke-linejoin="round"/><path d="M0 -21V-10M-8 -19L-5 -10M8 -19L5 -10M-21 -2H-12M-20 6L-12 4M21 -2H12M20 6L12 4" stroke="#3a1d08" stroke-width="3.4" stroke-linecap="round"/><ellipse cy="9" rx="11" ry="8" fill="#fff3dc"/><circle cx="-8" cy="-3" r="3" fill="#20130a"/><circle cx="8" cy="-3" r="3" fill="#20130a"/><path d="M-4 5H4L0 9Z" fill="#20130a"/><path d="M0 9V13" stroke="#20130a" stroke-width="2"/>`;
  const goat = `<ellipse cy="16" rx="16" ry="5" fill="#3a2412" opacity=".3"/><path d="M-9 -12Q-18 -20 -15 -27M9 -12Q18 -20 15 -27" fill="none" stroke="#6c5a45" stroke-width="4" stroke-linecap="round"/><path d="M-12 -7L-22 -3L-12 1ZM12 -7L22 -3L12 1Z" fill="#e7e2d8" stroke="#8d8676" stroke-width="1.5"/><path d="M-13 -10Q0 -20 13 -10L8 14Q0 22 -8 14Z" fill="#fbf9f4" stroke="#8d8676" stroke-width="2"/><circle cx="-6" cy="-3" r="2.4" fill="#20130a"/><circle cx="6" cy="-3" r="2.4" fill="#20130a"/><path d="M-3 10Q0 13 3 10" stroke="#8d6e5d" stroke-width="2" fill="none"/>`;
  Sims["k3-bagh"] = function (root) {
    root.innerHTML = `
      <div class="b3-cols">
        <div class="b3-board"><svg viewBox="0 0 560 560" data-b="svg" role="group" aria-label="Bagh-Chal board with 25 points"></svg></div>
        <div class="c2-stack">
          <div class="b3-score"><div><svg viewBox="-26 -30 52 56">${goat}</svg><span><b data-b="left"></b> goats in the hand</span></div><div><svg viewBox="-26 -30 52 56">${goat}</svg><span><b data-b="eaten"></b> of 5 goats eaten</span></div><div><svg viewBox="-26 -30 52 56">${tiger}</svg><span><b data-b="trapped"></b> of 4 tigers trapped</span></div></div>
          <p class="t3-say" data-b="say" aria-live="polite"></p>
          <div class="c2-toolbar"><button type="button" data-side="2">You play the goats</button><button type="button" data-side="1">You play the tigers</button><button type="button" data-side="0">Computer against computer</button></div>
          <div class="c2-toolbar"><label class="c2-slider b3-slider">Tigers think ahead<input type="range" min="1" max="5" value="3" data-b="d1"><output data-b="d1-out"></output></label><label class="c2-slider b3-slider">Goats think ahead<input type="range" min="1" max="5" value="3" data-b="d2"><output data-b="d2-out"></output></label></div>
          <section class="c2-panel"><h4>The last thought of the computer</h4><div class="x3-think" data-b="think"></div></section>
          <details class="c2-experiments"><summary>The rules</summary><ul><li>Goats move first. They put 20 goats on the board, one each turn. After that they move one step along a line.</li><li>A tiger moves one step along a line, or jumps over one goat to the empty point behind it and eats the goat.</li><li>The tigers win with 5 goats. The goats win when no tiger can move.</li></ul></details>
        </div>
      </div>`;
    const $ = n => U.q(root, `[data-b="${n}"]`);
    const random = U.rng(Date.now() % 100000);
    let s, side = 2, picked = null, last = null, think = null, timer = null, plies = 0, done = false;
    const P = p => [52 + (p % 5) * 114, 52 + Math.floor(p / 5) * 114];
    const lines = (() => {
      const out = [];
      for (let p = 0; p < 25; p += 1) for (const [q] of B.near[p]) if (q > p) out.push(`M${P(p).join(" ")}L${P(q).join(" ")}`);
      return out.join("");
    })();
    const draw = text => {
      const moves = !done && s.turn === side ? B.moves(s) : [];
      const targets = new Map(moves.filter(m => m.from === -1 || m.from === picked).map(m => [m.to, m]));
      const movers = new Set(moves.map(m => m.from));
      $("svg").innerHTML = `<rect x="4" y="4" width="552" height="552" rx="20" fill="#c99a5f"/><rect x="14" y="14" width="532" height="532" rx="14" fill="#dcb67e" stroke="#8a5c33" stroke-width="3"/><path d="M20 90Q190 80 300 96T540 84M20 260Q170 246 330 264T540 250M20 420Q210 432 340 416T540 430" stroke="#c79b60" stroke-width="3" fill="none" opacity=".7"/>
        <path d="${lines}" stroke="#5d3b1c" stroke-width="3.5" stroke-linecap="round"/>
        ${last ? `<path d="M${P(last.from < 0 ? last.to : last.from).join(" ")}L${P(last.to).join(" ")}" class="b3-last"/>${last.over >= 0 ? `<g transform="translate(${P(last.over).join(" ")})"><path d="M-13 -13L13 13M13 -13L-13 13" stroke="#b53a25" stroke-width="7" stroke-linecap="round"/></g>` : ""}` : ""}
        ${s.b.map((v, p) => {
          const [x, y] = P(p);
          const can = targets.has(p) || movers.has(p);
          return `<g data-p="${p}" class="b3-point ${targets.has(p) ? "target" : ""} ${movers.has(p) ? "mover" : ""} ${picked === p ? "picked" : ""} ${last && last.to === p ? "last" : ""}" transform="translate(${x} ${y})" ${can ? `tabindex="0" role="button"` : ""} aria-label="Row ${Math.floor(p / 5) + 1}, point ${(p % 5) + 1}: ${["empty", "tiger", "goat"][v]}"><circle class="spot" r="${v ? 29 : 11}"/>${v === 1 ? tiger : v === 2 ? goat : ""}<circle r="34" fill="transparent"/></g>`;
        }).join("")}`;
      $("left").textContent = s.left;
      $("eaten").textContent = s.eaten;
      $("trapped").textContent = B.trapped(s);
      $("d1-out").textContent = `${$("d1").value} moves`;
      $("d2-out").textContent = `${$("d2").value} moves`;
      U.qa(root, "[data-side]").forEach(b => b.classList.toggle("selected", Number(b.dataset.side) === side));
      $("think").innerHTML = think ? `<div><b>${think.nodes.toLocaleString("en-US")}</b><span>positions with alpha–beta</span></div><div><b>${think.all === null ? "not counted" : think.all.toLocaleString("en-US")}</b><span>positions without it</span></div><p>${think.who}, ${think.depth} ${think.depth === 1 ? "move" : "moves"} ahead. Estimate for the tigers: <b>${Math.abs(think.value) > 5000 ? (think.value > 0 ? "a win" : "a defeat") : U.signed(think.value, 0)}</b>.</p>` : `<p>100 for every eaten goat, 12 for a goat in danger, −40 for a trapped tiger. This is the estimate at the depth limit.</p>`;
      if (text) $("say").innerHTML = text;
    };
    const ended = () => {
      const w = B.over(s) || (!B.moves(s).length ? "tigers" : plies > 160 ? "draw" : "");
      if (!w) return "";
      done = true;
      return w === "draw" ? "<b>We stop here.</b> Nobody makes progress, so it is a draw." : w === "tigers" ? "<b>The tigers win.</b>" : "<b>The goats win.</b> No tiger can move.";
    };
    const move = m => {
      last = m;
      s = B.play(s, m);
      plies += 1;
      picked = null;
    };
    const computer = () => {
      const tigers = s.turn === 1, depth = Number($(tigers ? "d1" : "d2").value);
      const t = B.think(s, depth, random);
      let all = null;
      if (depth <= 3) all = B.think(s, depth, random, false).nodes;
      think = {...t, all, depth, who: tigers ? "The tigers" : "The goats"};
      move(t.move);
      const end = ended();
      draw(end || `${tigers ? "The tigers" : "The goats"} moved${last.over >= 0 ? " and <b>ate a goat</b>" : ""}. ${side ? (s.turn === side ? (side === 2 ? (s.left ? "Put a goat on an empty point." : "Choose a goat, then its new point.") : "Choose a tiger, then its new point.") : "") : ""}`);
      next();
    };
    const next = () => {
      clearTimeout(timer);
      if (!done && s.turn !== side) timer = setTimeout(computer, side ? 450 : 650);
    };
    const start = who => {
      side = who;
      s = B.start();
      picked = last = think = null;
      plies = 0;
      done = false;
      draw(side === 2 ? "You have 20 goats. Put the first one on an empty point. Never leave an empty point behind a goat that stands next to a tiger." : side === 1 ? "The goats begin. Then choose a tiger, and its new point." : "Two programs play. Change how far they think ahead.");
      next();
    };
    const click = e => {
      const g = e.target.closest("[data-p]");
      if (!g || done || s.turn !== side) return;
      const p = Number(g.dataset.p);
      const moves = B.moves(s);
      const m = moves.find(x => x.to === p && (x.from === -1 || x.from === picked));
      if (m) {
        move(m);
        draw(ended() || "The computer thinks.");
        return next();
      }
      if (s.b[p] === side && moves.some(x => x.from === p)) {
        picked = p;
        draw("Now click on a marked point.");
        U.q(root, `[data-p="${p}"]`)?.focus({preventScroll: true});
      }
    };
    $("svg").addEventListener("click", click);
    $("svg").addEventListener("keydown", e => {
      if (e.key !== "Enter" && e.key !== " ") return;
      e.preventDefault();
      click(e);
    });
    root.addEventListener("click", e => {
      const b = e.target.closest("[data-side]");
      if (b) start(Number(b.dataset.side));
    });
    for (const d of ["d1", "d2"]) $(d).addEventListener("input", () => draw());
    start(2);
    return () => clearTimeout(timer);
  };
})();
