/* The heuristic is the hill: hill climbing on the 8-puzzle with h2 (steps home). Low h2 = high on the hill.
   Start A climbs 5, 4, 3, 2, 1, 0 and reaches the goal. Start B climbs 5, 4, 3 and stops on a local top:
   all its neighbours have h2 = 4, but the goal is still 11 moves away (checked with a program). */
(function () {
  "use strict";
  const Sims = window.Ch2Sims;
  const U = Sims.util;
  const STARTS = {
    a: {name: "Start A", board: [1, 2, 3, 4, 8, 0, 7, 6, 5]},
    b: {name: "Start B", board: [1, 0, 3, 5, 2, 6, 7, 8, 4]},
  };
  const h2 = b => b.reduce((sum, v, i) => v ? sum + Math.abs(Math.floor(i / 3) - Math.floor((v - 1) / 3)) + Math.abs(i % 3 - (v - 1) % 3) : sum, 0);
  const neighbours = b => {
    const g = b.indexOf(0), r = Math.floor(g / 3), c = g % 3, out = [];
    [[-1, 0], [1, 0], [0, -1], [0, 1]].forEach(([dr, dc]) => {
      const R = r + dr, C = c + dc;
      if (R < 0 || R > 2 || C < 0 || C > 2) return;
      const j = R * 3 + C, n = b.slice();
      n[g] = n[j]; n[j] = 0;
      out.push({board: n, h: h2(n), tile: b[j]});
    });
    return out;
  };
  const climb = start => {
    const path = [{board: start, h: h2(start), tile: null}];
    for (let k = 0; k < 20; k++) {
      const now = path[path.length - 1];
      const best = neighbours(now.board).sort((x, y) => x.h - y.h)[0];
      if (best.h >= now.h) break;
      path.push(best);
    }
    return path;
  };
  const mini = (b, size, mark) => {
    const t = size / 3;
    return `<svg viewBox="-3 -3 ${size + 6} ${size + 6}" width="${size}" height="${size}" aria-hidden="true"><rect x="-3" y="-3" width="${size + 6}" height="${size + 6}" rx="7" fill="#5b4632"/>${b.map((v, i) => {
      const x = (i % 3) * t, y = Math.floor(i / 3) * t;
      if (!v) return `<rect x="${x + 1}" y="${y + 1}" width="${t - 2}" height="${t - 2}" rx="4" fill="#3d2f22"/>`;
      const home = v - 1 === i, hit = v === mark;
      return `<rect x="${x + 1}" y="${y + 1}" width="${t - 2}" height="${t - 2}" rx="4" fill="${hit ? "#ffe3a3" : home ? "#f7e8c6" : "#fde3dc"}" stroke="${hit ? "#b34a14" : "none"}" stroke-width="2"/><text x="${x + t / 2}" y="${y + t * 0.7}" style="font:800 ${t * 0.55}px system-ui,sans-serif;fill:${home ? "#4a3520" : "#c0412b"};text-anchor:middle">${v}</text>`;
    }).join("")}</svg>`;
  };

  Sims["k3-hillh"] = function (root) {
    root.innerHTML = `
      <div class="c2-toolbar"><span class="c2-seg" role="group" aria-label="Start board">${Object.entries(STARTS).map(([k, s]) => `<button type="button" data-start="${k}">${s.name}</button>`).join("")}</span>
        <button type="button" class="button-primary" data-hh="step">One step up ▶</button><button type="button" data-hh="run">▶ Climb to the end</button><button type="button" data-hh="reset">Start again</button>
        <label class="c2-check"><input type="checkbox" data-hh="fog" checked> Fog</label></div>
      <div class="hh-cols">
        <div class="hh-land"><svg viewBox="0 0 660 330" data-hh="svg" role="img" aria-label="A hill. The height is h2 turned upside down: h2 = 0, the goal, is the top."></svg></div>
        <div class="c2-stack">
          <section class="c2-panel"><h4>The climber stands on this board</h4><div class="hh-now" data-hh="now"></div></section>
          <section class="c2-panel"><h4>Its neighbours: one move away</h4><div class="hh-nb" data-hh="nb"></div></section>
          <section class="c2-panel"><p class="t3-say" data-hh="say" aria-live="polite"></p></section>
        </div>
      </div>`;
    const $ = n => U.q(root, `[data-hh="${n}"]`);
    const clock = U.ticker();
    let key = "a", path, at;

    const Y = h => 52 + h * 40;          // h = 0 is the top of the picture
    const X = i => 130 + i * 78;
    const land = () => {
      const p = path.map((s, i) => [X(i), Y(s.h)]);
      const last = p[p.length - 1];
      let pts;
      if (key === "a") pts = [[40, Y(6.5)], [80, Y(6)], ...p, [last[0] + 60, Y(1.2)], [last[0] + 120, Y(3.6)], [650, Y(5.5)]];
      else pts = [[40, Y(6.5)], [80, Y(6)], ...p, [last[0] + 55, Y(4.1)], [last[0] + 120, Y(5.2)], [last[0] + 200, Y(3)], [last[0] + 270, Y(0)], [650, Y(2)]];
      return pts;
    };
    const smooth = pts => pts.map((q, i) => {
      if (!i) return `M${q[0]} ${q[1]}`;
      const a = pts[i - 1], mx = (a[0] + q[0]) / 2;
      return `C${mx} ${a[1]} ${mx} ${q[1]} ${q[0]} ${q[1]}`;
    }).join("");

    const draw = () => {
      const s = path[at], end = at === path.length - 1, pts = land();
      const stuck = end && s.h > 0;
      const fog = $("fog").checked && !(end && stuck);
      const fogX = X(at) + 70;
      const summitX = key === "b" ? pts[pts.length - 2][0] : X(path.length - 1);
      const ground = smooth(pts);
      $("svg").innerHTML = `
        <defs><linearGradient id="hhsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#e6f1fb"/><stop offset="1" stop-color="#f7fbff"/></linearGradient>
          <linearGradient id="hhfog" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".25" stop-color="#fff" stop-opacity=".93"/></linearGradient></defs>
        <rect x="0" y="0" width="660" height="330" rx="16" fill="url(#hhsky)"/>
        ${[0, 1, 2, 3, 4, 5, 6].map(h => `<line x1="70" x2="650" y1="${Y(h)}" y2="${Y(h)}" stroke="#d5e1ec" stroke-dasharray="3 6"/><text x="60" y="${Y(h) + 5}" style="font:700 13px system-ui,sans-serif;fill:#60748a;text-anchor:end">h₂ = ${h}</text>`).join("")}
        <text x="14" y="24" style="font:800 13px system-ui,sans-serif;fill:#1d8a5b">↑ higher = closer to the goal</text>
        <path d="${ground}L650 330L40 330Z" fill="#cfe3bf"/><path d="${ground}" fill="none" stroke="#6f9a52" stroke-width="4"/>
        ${key === "a" ? `<path d="M${summitX} ${Y(0) - 4}V${Y(0) - 44}l26 9l-26 9" fill="#1d8a5b" stroke="#1d8a5b" stroke-width="3"/><text x="${summitX + 34}" y="${Y(0) - 24}" style="font:800 13px system-ui,sans-serif;fill:#1d8a5b">goal</text>`
          : `<path d="M${summitX} ${Y(0) - 4}V${Y(0) - 44}l26 9l-26 9" fill="#1d8a5b" stroke="#1d8a5b" stroke-width="3"/><text x="${summitX - 12}" y="${Y(0) - 20}" style="font:800 13px system-ui,sans-serif;fill:#1d8a5b;text-anchor:end">the real top, h₂ = 0</text>`}
        ${path.slice(0, at + 1).map((p, i) => `<circle cx="${X(i)}" cy="${Y(p.h)}" r="7" fill="${i === at ? "#f2b632" : "#2f8f89"}" stroke="#fff" stroke-width="2"/>`).join("")}
        ${path.slice(1, at + 1).map((p, i) => `<text x="${(X(i) + X(i + 1)) / 2 - 10}" y="${(Y(path[i].h) + Y(p.h)) / 2 - 10}" style="font:700 12px system-ui,sans-serif;fill:#b34a14;text-anchor:middle">tile ${p.tile}</text>`).join("")}
        ${fog ? `<rect x="${fogX - 60}" y="0" width="${660 - fogX + 60}" height="330" fill="url(#hhfog)"/><text x="${Math.min(600, fogX + 60)}" y="300" style="font:700 13px system-ui,sans-serif;fill:#8aa0b4;text-anchor:middle">fog: the climber sees only its neighbours</text>` : ""}
        <g class="hh-climber" style="transform:translate(${X(at)}px,${Y(s.h) - 10}px)">
          <circle cx="0" cy="-30" r="7" fill="#21374e"/><path d="M0 -23V-6M0 -17L-10 -9M0 -17L11 -24M0 -6L-8 6M0 -6L8 6" stroke="#21374e" stroke-width="3.4" stroke-linecap="round" fill="none"/>
          <path d="M11 -24L15 -38" stroke="#8a5a2b" stroke-width="2.5" stroke-linecap="round"/></g>
        ${stuck ? `<rect x="${X(at) - 72}" y="${Y(s.h) - 84}" width="144" height="28" rx="14" fill="#c0412b"/><text x="${X(at)}" y="${Y(s.h) - 65}" style="font:800 13px system-ui,sans-serif;fill:#fff;text-anchor:middle">stuck: a local top</text>` : ""}`;
      $("now").innerHTML = `${mini(s.board, 110, s.tile)}<div><b class="hh-big">h₂ = ${s.h}</b><span>step ${at} of the climb</span></div>`;
      const nbs = neighbours(s.board);
      const low = Math.min(...nbs.map(n => n.h));
      $("nb").innerHTML = nbs.map(n => {
        const tag = n.h < s.h && n.h === low ? ["up", "↑ higher: go"] : n.h < s.h ? ["up2", "↑ higher"] : n.h === s.h ? ["flat", "→ same"] : ["down", "↓ lower"];
        return `<div class="hh-card ${tag[0]}">${mini(n.board, 66, n.tile)}<b>h₂ = ${n.h}</b><small>${tag[1]}</small></div>`;
      }).join("");
      let say;
      if (at === 0) say = `${STARTS[key].name}. h₂ = ${s.h}. The climber cannot see the goal. It only compares the boards that are one move away, and goes to the one with the smallest h₂.`;
      else say = `Tile ${s.tile} moved. h₂ went from ${path[at - 1].h} to ${s.h}: one step higher on the hill.`;
      if (end && s.h === 0) say += " h₂ = 0: this is the goal. Every step went up, so hill climbing found it in " + at + " moves.";
      if (stuck) say += ` No neighbour has a smaller h₂ (all have ${low}). The climber stops. But this is not the goal: tile 4 is still wrong, and the goal is 11 moves away. To get there, h₂ must first get worse, and hill climbing never goes down.`;
      $("say").textContent = say;
      $("step").disabled = end || clock.running;
      $("run").disabled = end || clock.running;
      U.qa(root, "[data-start]").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.start === key)));
    };
    const reset = k => { clock.stop(); key = k || key; path = climb(STARTS[key].board); at = 0; draw(); };
    const step = () => { if (at < path.length - 1) at++; if (at === path.length - 1) clock.stop(); draw(); };

    U.qa(root, "[data-start]").forEach(b => b.addEventListener("click", () => reset(b.dataset.start)));
    $("step").addEventListener("click", step);
    $("run").addEventListener("click", () => { clock.start(step, U.reducedMotion() ? 200 : 900); draw(); });
    $("reset").addEventListener("click", () => reset());
    $("fog").addEventListener("change", draw);
    reset("a");
    return () => clock.stop();
  };
})();
