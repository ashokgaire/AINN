var C3P = (function () {
  "use strict";
  var INK = "#21374e", SOFT = "#5b6b7b", WALL = "#33475b", FLOOR = "#ffffff", MUD = "#c9a97a",
      FRONT = "#f2b632", SEEN = "#8fcfcb", NOW = "#1f63ad", PATH = "#1d8a5b", BAD = "#c0392b", AMB = "#b26b00";

  function el(tag, cls, parent, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function key(p) { return p[0] + "," + p[1]; }
  function fmt(x) { return Math.abs(x) >= 10 ? x.toFixed(1) : x.toFixed(2); }

  // ------------------------------------------------------------------ the shell: title, picture, buttons, one line of text
  function mount(box, d) {
    el("div", "c3p-title", box, d.title || "");
    var stage = el("div", "c3p-stage", box);
    var bar = el("div", "c3p-bar", box);
    var info = el("div", "c3p-info", box);
    var view = VIEWS[d.view](stage, d);
    if (view.bindInfo) view.bindInfo(info);
    var n = view.steps, k = d.startAt === "end" ? n : 0, timer = null;
    function b(label, title, f) { var x = el("button", "c3p-btn", bar, label); x.title = title; x.onclick = f; return x; }
    var first = b("⏮", "to the start", function () { stop(); go(0); });
    var back = b("◀", "one step back", function () { stop(); go(k - 1); });
    var play = b("▶ Play", "play / pause", function () { timer ? stop() : start(); });
    var next = b("▶|", "one step on", function () { stop(); go(k + 1); });
    var last = b("⏭", "to the end", function () { stop(); go(n); });
    var slider = el("input", "c3p-range", bar); slider.type = "range"; slider.min = 0; slider.max = n; slider.value = k;
    slider.oninput = function () { stop(); go(+slider.value); };
    var speed = el("select", "c3p-speed", bar);
    [["slow", 600], ["normal", 220], ["fast", 60], ["very fast", 12]].forEach(function (o) {
      var op = el("option", "", speed, o[0]); op.value = o[1]; if (o[0] === (d.speed || "normal")) op.selected = true;
    });
    var count = el("span", "c3p-count", bar);
    function go(x) {
      k = Math.max(0, Math.min(n, x)); slider.value = k; count.textContent = "step " + k + " / " + n;
      view.draw(k); info.innerHTML = view.info(k);
      if (k >= n) stop();
    }
    function tick() { if (k >= n) { stop(); return; } go(k + 1); timer = setTimeout(tick, +speed.value); }
    function start() { if (k >= n) go(0); play.textContent = "⏸ Pause"; timer = setTimeout(tick, 10); }
    function stop() { if (timer) clearTimeout(timer); timer = null; play.textContent = "▶ Play"; }
    if (n === 0) { [first, back, play, next, last, slider, speed, count].forEach(function (x) { x.style.display = "none"; }); }
    go(k);
  }

  // ------------------------------------------------------------------ Labs 1 and 2: the maze
  function grid(stage, d) {
    var size = Math.max(18, Math.min(40, Math.floor(760 / d.cols)));
    var cv = el("canvas", "", stage); cv.width = d.cols * size; cv.height = d.rows * size;
    var g = cv.getContext("2d");
    var walls = {}, mud = {};
    d.walls.forEach(function (p) { walls[key(p)] = 1; });
    d.mud.forEach(function (p) { mud[key(p)] = 1; });
    var n = d.visits.length + (d.visits.length ? 1 : 0);   // the last step shows the path
    var legend = el("div", "c3p-legend", stage);
    legend.innerHTML = sw(FRONT) + "frontier (known, not visited)" + sw(SEEN) + "visited" + sw(NOW, 1) + "visiting now" +
      sw(PATH) + "path" + (d.mud.length ? sw(MUD) + "mud: a step costs 5" : "") + (d.ids ? " · the number: visits in this round" : " · the number: order of the visit");

    function state(k) {
      var known = {}, seen = {}, round = 0, last = null;
      known[key(d.start)] = 1;
      var m = Math.min(k, d.visits.length);
      for (var i = 0; i < m; i++) {
        var v = d.visits[i];
        if (d.ids && i > 0 && key(v) === key(d.start)) { known = {}; known[key(d.start)] = 1; seen = {}; round++; }
        seen[key(v)] = d.ids ? (seen[key(v)] || 0) + 1 : i + 1;
        d.known[i].forEach(function (p) { known[key(p)] = 1; });
        last = v;
      }
      return { known: known, seen: seen, round: round, last: last };
    }
    function draw(k) {
      var s = state(k);
      g.clearRect(0, 0, cv.width, cv.height);
      for (var r = 0; r < d.rows; r++) for (var c = 0; c < d.cols; c++) {
        var q = r + "," + c, x = c * size, y = r * size;
        g.fillStyle = walls[q] ? WALL : s.seen[q] ? SEEN : s.known[q] ? FRONT : mud[q] ? MUD : FLOOR;
        g.fillRect(x, y, size, size);
        if (mud[q] && !walls[q] && (s.seen[q] || s.known[q])) { g.fillStyle = "rgba(120,80,30,.35)"; g.fillRect(x, y + size * .72, size, size * .28); }
        if (!walls[q]) { g.strokeStyle = "#dfe6ec"; g.strokeRect(x + .5, y + .5, size - 1, size - 1); }
        if (s.seen[q] && size >= 22) { text(g, s.seen[q], x + size / 2, y + size / 2 + 4, Math.floor(size * .36), INK, "400"); }
      }
      if (k >= n && d.path.length) {
        g.globalAlpha = .55; g.strokeStyle = PATH; g.lineWidth = Math.max(3, size / 7); g.lineJoin = "round"; g.beginPath();
        d.path.forEach(function (p, i) { var x = p[1] * size + size / 2, y = p[0] * size + size / 2; i ? g.lineTo(x, y) : g.moveTo(x, y); });
        g.stroke(); g.lineWidth = 1; g.globalAlpha = 1;
      }
      if (s.last && k < n) { g.strokeStyle = NOW; g.lineWidth = 4; g.strokeRect(s.last[1] * size + 2, s.last[0] * size + 2, size - 4, size - 4); g.lineWidth = 1; }
      label(d.start, "S"); label(d.goal, "G");
      draw.s = s;
    }
    function label(p, t) {
      var x = p[1] * size + size / 2, y = p[0] * size + size / 2;
      g.fillStyle = "rgba(255,255,255,.85)"; g.beginPath(); g.arc(x, y, size * .34, 0, 7); g.fill();
      text(g, t, x, y + size * .15, Math.floor(size * .45), t === "G" ? PATH : NOW, "800");
    }
    function info(k) {
      var s = draw.s, front = Object.keys(s.known).filter(function (q) { return !s.seen[q]; }).length;
      var round = d.ids ? "<b>Round " + (s.round + 1) + ", limit " + s.round + "</b> · " : "";
      if (k === 0) return d.visits.length ? "Press <b>Play</b>, or step with <b>▶|</b>. The start is the only state in the frontier." :
        (d.text || "");
      if (k >= n) {
        return round + "<b>Finished</b> after " + d.visits.length + " visits. " + (d.path.length ? "Path: " + (d.path.length - 1) +
          " steps" + (d.cost !== null && d.mud.length ? ", cost " + d.cost : "") + "." : "<span style='color:" + BAD + "'>No path returned.</span>");
      }
      var v = d.visits[k - 1];
      return round + "Visit " + k + ": <b>(" + v[0] + ", " + v[1] + ")</b> · frontier: " + front + " · visited: " + Object.keys(s.seen).length;
    }
    return { steps: n, draw: draw, info: info };
  }
  function sw(colour, outline) {
    return "<span class='c3p-sw' style='" + (outline ? "border:3px solid " + colour + ";background:#fff" : "background:" + colour) + "'></span>";
  }
  function text(g, t, x, y, px, colour, weight) {
    g.font = weight + " " + px + "px system-ui,sans-serif"; g.fillStyle = colour; g.textAlign = "center"; g.fillText(t, x, y);
  }

  // ------------------------------------------------------------------ Lab 3: the exam timetable
  // A timetable is a string: digit i = the slot of exam i. Slot s is day floor(s / 2), morning if s is even.
  function timetable(stage, d) {
    var E = d.exams.length, S = d.days.length * d.sessions.length;
    function problems(t) {
      var out = [];
      d.groups.forEach(function (g) {
        for (var i = 0; i < g[1].length; i++) for (var j = i + 1; j < g[1].length; j++) {
          var a = g[1][i], b = g[1][j], sa = +t[a], sb = +t[b];
          if (sa === sb) out.push({ k: "clash", g: g[0], a: a, b: b, s: sa });
          else if (Math.floor(sa / 2) === Math.floor(sb / 2)) out.push({ k: "day", g: g[0], a: a, b: b, s: sa });
        }
      });
      return out;
    }
    function score(t) {
      var p = problems(t), c = p.filter(function (x) { return x.k === "clash"; }).length;
      return { v: Math.max(0, 100 - d.clash * c - d.day * (p.length - c)), c: c, s: p.length - c, p: p };
    }
    function slotName(s) { return d.days[Math.floor(s / 2)] + " " + d.sessions[s % 2]; }
    function moved(a, b) { for (var i = 0; i < E; i++) if (a[i] !== b[i]) return i; return -1; }
    var runs = d.mode === "hc" ? d.runs : null, pick = 0;
    var n = d.mode === "show" ? 0 : d.mode === "hc" ? Math.max.apply(null, runs.map(function (r) { return r.length; })) - 1 :
      d.mode === "sa" ? d.trail.length - 1 : d.gens.length - 1;
    if (runs) {
      var bar = el("div", "c3p-legend", stage); bar.innerHTML = "Show climber ";
      var sel = el("select", "c3p-speed", bar);
      runs.forEach(function (r, i) {
        var o = el("option", "", sel, (i + 1) + "  (start " + score(r[0]).v + ", stops at " + score(r[r.length - 1]).v + ")"); o.value = i;
      });
      el("span", "", bar, "  · the chart shows all " + runs.length + " climbers, the one you chose in blue");
      sel.onchange = function () { pick = +sel.value; draw(draw.k || 0); info.box && (info.box.innerHTML = info(draw.k || 0)); };
    }
    var row = el("div", "c3p-row", stage), left = el("div", "c3tt-left", row), chart = null;
    if (d.mode !== "show") { chart = el("canvas", "", row); chart.width = 330; chart.height = 290; }
    var legend = el("div", "c3p-legend", stage);
    legend.innerHTML = "<span class='c3c'>AI</span> an exam, no problem · <span class='c3c clash'>AI</span> clash: a group has two exams at the same time (−" + d.clash +
      ") · <span class='c3c day'>AI</span> a group has two exams on one day (−" + d.day + ")" +
      (d.mode === "hc" ? " · <span class='c3c c3m'>AI</span> the exam that was just moved" : "") +
      (d.mode === "sa" ? " · dashed: the move it tries, <b style='color:" + PATH + "'>accepted</b> or <b style='color:" + BAD + "'>rejected</b>" : "") +
      (d.mode === "ga" ? " · the timetable shown is the best of the generation" : "");
    function now(k) {
      if (d.mode === "show") return { t: d.tt };
      if (d.mode === "hc") { var r = runs[pick], i = Math.min(k, r.length - 1); return { t: r[i], prev: i > 0 ? r[i - 1] : null }; }
      if (d.mode === "sa") return { t: d.trail[k], tried: k < n ? d.props[k] : null, ok: k < n ? d.acc[k] : 0 };
      return { t: d.gens[k][d.bestIdx[k]] };
    }
    function chip(e, cls, extra) {
      return "<span class='c3c " + cls + "' title='" + d.exams[e][1] + "'" + (extra || "") + ">" + d.exams[e][0] + "</span>";
    }
    function draw(k) {
      draw.k = k;
      var st = now(k), sc = score(st.t), bad = {}, mv = st.prev ? moved(st.prev, st.t) : -1;
      sc.p.forEach(function (p) { [p.a, p.b].forEach(function (e) { if (bad[e] !== "clash") bad[e] = p.k; }); });
      var tr = st.tried ? moved(st.t, st.tried) : -1;
      var h = "<table class='c3tt'><tr><th></th>" + d.days.map(function (x) { return "<th>" + x + "</th>"; }).join("") + "</tr>";
      d.sessions.forEach(function (ses, si) {
        h += "<tr><th>" + ses + "</th>";
        d.days.forEach(function (_, di) {
          var s = di * 2 + si, cell = "";
          for (var e = 0; e < E; e++) if (+st.t[e] === s) cell += chip(e, (bad[e] || "") + (e === mv ? " c3m" : "") + (e === tr ? " c3from" : ""));
          if (tr >= 0 && +st.tried[tr] === s) cell += chip(tr, "c3ghost", " style='border-color:" + (st.ok ? PATH : BAD) + "'");
          h += "<td>" + cell + "</td>";
        });
        h += "</tr>";
      });
      h += "</table><div class='c3tt-score'>Score <b>" + sc.v + "</b> = 100 − " + sc.c + " clash" + (sc.c === 1 ? "" : "es") + " × " + d.clash +
        " − " + sc.s + " same-day pair" + (sc.s === 1 ? "" : "s") + " × " + d.day + "</div><div class='c3tt-list'>";
      if (!sc.p.length) h += "<div style='color:" + PATH + "'>✓ No clash, and no group has two exams on one day. A perfect timetable.</div>";
      sc.p.slice(0, 6).forEach(function (p) {
        var A = d.exams[p.a][0], B = d.exams[p.b][0];
        h += p.k === "clash" ? "<div><b style='color:" + BAD + "'>✗ clash</b> " + p.g + ": " + A + " and " + B + " both on " + slotName(p.s) + "</div>" :
          "<div><b style='color:" + AMB + "'>• same day</b> " + p.g + ": " + A + " and " + B + " both on " + d.days[Math.floor(p.s / 2)] + "</div>";
      });
      if (sc.p.length > 6) h += "<div style='color:" + SOFT + "'>… and " + (sc.p.length - 6) + " more</div>";
      if (d.mode === "ga") {
        var pop = d.gens[k].map(function (t) { return score(t).v; }).sort(function (a, b) { return b - a; });
        h += "<div class='c3tt-pop'>Population, best first (bar height = score):<div>" + pop.map(function (v) {
          return "<i style='height:" + Math.max(2, v * .4) + "px;background:" + (v === 100 ? PATH : NOW) + "' title='" + v + "'></i>"; }).join("") + "</div></div>";
      }
      left.innerHTML = h + "</div>";
      if (chart) drawChart(k);
    }
    function drawChart(k) {
      var c = chart.getContext("2d"), W = chart.width, H = chart.height, L = 34, R = d.mode === "sa" ? 34 : 8, B = 24, T = 22;
      var lo = d.low, hi = 100;
      c.clearRect(0, 0, W, H); c.font = "11px system-ui,sans-serif";
      function X(i) { return L + (W - L - R) * i / Math.max(1, n); }
      function Y(v) { return T + (H - T - B) * (1 - (Math.max(lo, Math.min(hi, v)) - lo) / (hi - lo)); }
      c.strokeStyle = "#dfe6ec"; c.fillStyle = SOFT;
      for (var i = 0; i <= 4; i++) {
        var v = hi - (hi - lo) * i / 4, y = Y(v); c.beginPath(); c.moveTo(L, y); c.lineTo(W - R, y); c.stroke();
        c.textAlign = "right"; c.fillText(Math.round(v), L - 4, y + 4);
        if (d.mode === "sa") { c.textAlign = "left"; c.fillStyle = AMB; c.fillText(fmt(d.temps[0] * (1 - i / 4)), W - R + 4, y + 4); c.fillStyle = SOFT; }
      }
      function curve(vals, colour, width, upto) {
        c.strokeStyle = colour; c.lineWidth = width; c.beginPath();
        vals.slice(0, upto + 1).forEach(function (v, i) { i ? c.lineTo(X(i), Y(v)) : c.moveTo(X(i), Y(v)); }); c.stroke(); c.lineWidth = 1;
      }
      function key(items) { var x = L + 2; items.forEach(function (it) { c.fillStyle = it[1]; c.textAlign = "left"; c.fillText("— " + it[0], x, 12); x += c.measureText("— " + it[0]).width + 14; }); }
      if (d.mode === "hc") {
        runs.forEach(function (r, j) { if (j !== pick) curve(r.map(function (t) { return score(t).v; }), "#c5d0da", 1.5, k); });
        curve(runs[pick].map(function (t) { return score(t).v; }), NOW, 3, k);
        key([["score of each climber", NOW]]);
      } else if (d.mode === "sa") {
        if (!draw.sv) draw.sv = d.trail.map(function (t) { return score(t).v; });
        var t0 = d.temps[0];
        curve(d.temps.map(function (t) { return lo + (hi - lo) * t / t0; }), AMB, 1.5, k);
        curve(draw.sv, NOW, 1.5, k);
        key([["score of current", NOW], ["temperature (right)", AMB]]);
      } else {
        curve(d.meanv, NOW, 2, k); curve(d.bestv, PATH, 2.5, k);
        key([["best", PATH], ["mean of the population", NOW]]);
      }
      var x = X(k); c.strokeStyle = INK; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(x, T); c.lineTo(x, H - B); c.stroke(); c.setLineDash([]);
      c.fillStyle = SOFT; c.textAlign = "center"; c.fillText(d.mode === "ga" ? "generation" : "step", (W + L - R) / 2, H - 6);
    }
    function info(k) {
      var st = now(k), v = score(st.t).v;
      if (d.mode === "show") return d.text || "";
      if (d.mode === "hc") {
        var r = runs[pick], top = runs.filter(function (q) { return score(q[q.length - 1]).v === 100; }).length;
        var going = runs.filter(function (q) { return k + 1 < q.length; }).length;
        if (k >= n) return "<b>Finished.</b> " + top + " of " + runs.length + " climbers reached a perfect timetable (100). The others stopped where no neighbour is better.";
        if (k >= r.length - 1) return "Step " + k + ": climber " + (pick + 1) + " <b>stopped at " + v + "</b>: none of its " + (E * (S - 1)) + " neighbours is better. " + going + " of " + runs.length + " climbers still going up.";
        if (k === 0) return "Step 0: climber " + (pick + 1) + " starts with score " + v + ". Press <b>Play</b>.";
        var e = moved(st.prev, st.t);
        return "Step " + k + ": climber " + (pick + 1) + " moves <b>" + d.exams[e][0] + "</b> from " + slotName(+st.prev[e]) + " to " + slotName(+st.t[e]) +
          ": score " + score(st.prev).v + " → <b>" + v + "</b> · " + going + " of " + runs.length + " climbers still going up";
      }
      if (d.mode === "sa") {
        if (k >= n) return "<b>Finished</b> with score " + v + " (a perfect timetable has 100).";
        var e2 = moved(st.t, st.tried), de = score(st.tried).v - v;
        return "Step " + (k + 1) + " · T = " + fmt(d.temps[k]) + " · tries " + "<b>" + d.exams[e2][0] + "</b> → " + slotName(+st.tried[e2]) +
          ": score " + v + " → " + (v + de) + " (ΔE = " + (de > 0 ? "+" : "") + de + (de < 0 ? ", chance e<sup>ΔE/T</sup> = " + Math.exp(de / d.temps[k]).toFixed(2) : "") +
          ") · <b style='color:" + (st.ok ? PATH : BAD) + "'>" + (st.ok ? "accepted" : "rejected") + "</b>";
      }
      return "Generation " + k + " · best " + d.bestv[k] + " · mean " + d.meanv[k].toFixed(1) + (k >= n ? " · <b>finished</b>" : "");
    }
    info.box = null;
    return { steps: n, draw: draw, info: info, bindInfo: function (box) { info.box = box; } };
  }

  // ------------------------------------------------------------------ Lab 4: the game tree
  function tree(stage, d) {
    var nodes = [], leaves = 0;
    (function walk(t, depth, path, parent) {
      var node = { path: path, depth: depth, parent: parent, leaf: typeof t === "number", utility: t, kids: [] };
      nodes.push(node);
      if (!node.leaf) t.forEach(function (c, i) { node.kids.push(walk(c, depth + 1, path.concat([i]), node)); });
      else node.x = leaves++;
      if (!node.leaf) node.x = (node.kids[0].x + node.kids[node.kids.length - 1].x) / 2;
      return node;
    })(d.tree, 0, [], null);
    var byPath = {}, depthMax = 0, letter = 0;
    nodes.forEach(function (n) { byPath[n.path.join(".")] = n; depthMax = Math.max(depthMax, n.depth); });
    nodes.slice().sort(function (a, b) { return a.depth - b.depth || a.x - b.x; }).forEach(function (n) {
      if (!n.leaf && n.depth > 0) n.name = String.fromCharCode(65 + letter++);
      if (n.depth === 0) n.name = "root";
    });
    var gap = Math.max(26, Math.min(56, Math.floor(860 / Math.max(1, leaves)))), lev = 86, W = gap * leaves + 40, H = lev * depthMax + 70;
    var NS = "http://www.w3.org/2000/svg";
    var svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", W); svg.setAttribute("height", H);
    svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.style.maxWidth = "100%"; stage.appendChild(svg);
    function X(n) { return 20 + gap * n.x + gap / 2; }
    function Y(n) { return 34 + lev * n.depth; }
    function mk(tag, a, parent) { var e = document.createElementNS(NS, tag); for (var k in a) e.setAttribute(k, a[k]); (parent || svg).appendChild(e); return e; }
    nodes.forEach(function (n) {
      if (n.parent) n.edge = mk("line", { x1: X(n.parent), y1: Y(n.parent) + 12, x2: X(n), y2: Y(n) - 14, "stroke-width": 2.5 });
    });
    var R = Math.min(18, gap * .42);
    nodes.forEach(function (n) {
      var x = X(n), y = Y(n), grp = mk("g", {});
      n.shape = n.leaf ? mk("rect", { x: x - R * .8, y: y - R * .8, width: R * 1.6, height: R * 1.6, rx: 3, "stroke-width": 2.5 }, grp) :
        mk("polygon", { points: n.depth % 2 === 0 ? [x, y - R, x + R * 1.1, y + R * .8, x - R * 1.1, y + R * .8].join(" ") :
          [x, y + R, x + R * 1.1, y - R * .8, x - R * 1.1, y - R * .8].join(" "), "stroke-width": 2.5 }, grp);
      n.label = mk("text", { x: x, y: y + (n.leaf ? 5 : n.depth % 2 === 0 ? 8 : 2), "text-anchor": "middle", "font-size": n.leaf ? 14 : 13, "font-weight": 700 }, grp);
      if (!n.leaf) { n.name_el = mk("text", { x: x + R * 1.25, y: y - R * .5, "font-size": 12, fill: SOFT }, grp); n.name_el.textContent = n.name; }
    });
    var legend = el("div", "c3p-legend", stage);
    legend.innerHTML = "▲ MAX to move · ▼ MIN to move · ■ end of the game, with its utility · " + sw(NOW, 1) + "the node now" + sw(SEEN) +
      "value known" + (d.ab ? " · <span style='color:" + BAD + "'>- - -</span> pruned, never looked at" : "");
    var n = d.frames.length;
    function draw(k) {
      var st = {}, cur = null;
      for (var i = 0; i < k; i++) { var f = d.frames[i]; st[f.p.join(".")] = f; cur = f; }
      nodes.forEach(function (nd) {
        var f = st[nd.path.join(".")], now = cur && cur.p.join(".") === nd.path.join(".") && k < n;
        var pruned = k >= n && !f && d.complete;
        nd.shape.setAttribute("fill", now ? "#dbe8f7" : f && (f.t === "exit" || f.t === "leaf") ? SEEN : "#fff");
        nd.shape.setAttribute("stroke", now ? NOW : pruned ? "#c5d0da" : f ? INK : "#9fb3c4");
        nd.shape.setAttribute("stroke-dasharray", pruned ? "4 3" : "");
        nd.label.setAttribute("fill", pruned ? "#aab6c2" : INK);
        nd.label.textContent = nd.leaf ? (f || k >= n || d.showLeaves ? nd.utility : "?") : f && f.t === "exit" && f.v !== null ? f.v : "";
        if (nd.edge) {
          nd.edge.setAttribute("stroke", pruned ? BAD : f ? INK : "#c5d0da");
          nd.edge.setAttribute("stroke-dasharray", pruned ? "5 4" : "");
        }
      });
      if (k >= n && d.best !== undefined && d.best !== null) {
        var root = byPath[""], kid = root.kids[d.best];
        if (kid) { kid.edge.setAttribute("stroke", PATH); kid.edge.setAttribute("stroke-width", 6); }
      } else nodes.forEach(function (nd) { if (nd.edge) nd.edge.setAttribute("stroke-width", 2.5); });
      draw.cur = cur;
    }
    function name(f) { var nd = byPath[f.p.join(".")]; return nd.leaf ? "a leaf" : (nd.depth % 2 === 0 ? "MAX node " : "MIN node ") + nd.name; }
    function ab(f) { return d.ab && f.a !== undefined ? " · α = " + inf(f.a) + ", β = " + inf(f.b) : ""; }
    function inf(v) { return v === null ? "?" : v >= 1e9 ? "+∞" : v <= -1e9 ? "−∞" : v; }
    function info(k) {
      if (k === 0) return "Press <b>Play</b>. The search starts at the root and goes down, left first.";
      var f = d.frames[k - 1];
      if (k >= n && d.done) return d.done;
      if (f.t === "enter") return "Go down to " + name(f) + ab(f);
      if (f.t === "leaf") return "Leaf: utility <b>" + f.v + "</b>" + ab(f);
      return name(f) + " is finished: value <b>" + inf(f.v) + "</b>" + ab(f) + (f.cut ? " · <b style='color:" + BAD + "'>α ≥ β: the other children are pruned</b>" : "");
    }
    return { steps: n, draw: draw, info: info };
  }

  // ------------------------------------------------------------------ any step-by-step picture, drawn in Python as HTML
  function frames(stage, d) {
    var box = el("div", "c3p-frame", stage);
    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;
    if (d.rows) {             // a table that grows: frame k shows the first k rows, the newest one marked
      return { steps: d.rows.length + (d.post ? 1 : 0), draw: function (k) {
          var rows = d.rows.slice(0, Math.min(k, d.rows.length)).map(function (r, i) {
            return i === k - 1 ? r.replace("<tr", "<tr data-now='1'").replace("class='", "class='now ") : r; });
          box.innerHTML = d.pre + rows.join("") + d.mid + (k > d.rows.length ? d.post : "");
        }, info: function (k) { return d.infos[Math.min(k, d.infos.length - 1)] || ""; } };
    }
    var n = Math.max(0, d.frames.length - 1);
    return { steps: n, draw: function (k) { box.innerHTML = d.frames[k].html; },
             info: function (k) { return d.frames[k].info || ""; } };
  }

  // ------------------------------------------------------------------ a map that changes: decision boundaries, loss surfaces
  var MAPS = {
    prob: [[47, 111, 175], [233, 238, 243], [214, 120, 40]],      // class 0 blue, 0.5 grey, class 1 orange
    height: [[246, 232, 170], [79, 163, 124], [36, 50, 74]]        // low light, high dark (a loss surface)
  };
  function cmap(name, t) {
    var m = MAPS[name || "prob"], s = Math.max(0, Math.min(1, t)) * 2, i = s < 1 ? 0 : 1, f = s - i, a = m[i], b = m[i + 1];
    return [0, 1, 2].map(function (j) { return Math.round(a[j] + (b[j] - a[j]) * f); });
  }
  function field(stage, d) {
    var W = d.size || 420, row = el("div", "c3p-row", stage);
    var cv = el("canvas", "", row); cv.width = W; cv.height = W;
    var g = cv.getContext("2d"), chart = null;
    if (d.chart) { chart = el("canvas", "", row); chart.width = 320; chart.height = W; }
    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;
    var n = Math.max(d.fields ? d.fields.length : 1, d.infos ? d.infos.length : 1,
                     (d.trails || []).reduce(function (m, t) { return Math.max(m, t.pts.length); }, 1)) - 1;
    var img = g.createImageData(d.res, d.res), tmp = document.createElement("canvas"); tmp.width = tmp.height = d.res;
    function X(x) { return (x - d.xr[0]) / (d.xr[1] - d.xr[0]) * W; }
    function Y(y) { return W - (y - d.yr[0]) / (d.yr[1] - d.yr[0]) * W; }
    function draw(k) {
      var f = d.fields ? d.fields[Math.min(k, d.fields.length - 1)] : d.field;
      for (var i = 0; i < f.length; i++) {
        var v = typeof f === "string" ? (f.charCodeAt(i) - 35) / 0.9 : f[i];
        var r = Math.floor(i / d.res), c = i % d.res, j = ((d.res - 1 - r) * d.res + c) * 4, col = cmap(d.cmap, v / 100);
        img.data[j] = col[0]; img.data[j + 1] = col[1]; img.data[j + 2] = col[2]; img.data[j + 3] = 255;
      }
      tmp.getContext("2d").putImageData(img, 0, 0);
      g.imageSmoothingEnabled = true; g.drawImage(tmp, 0, 0, W, W);
      if (d.contour) { g.strokeStyle = "rgba(33,55,78,.8)"; g.lineWidth = 2; contour(typeof f === "string" ? Array.prototype.map.call(f, function (ch) { return (ch.charCodeAt(0) - 35) / 0.9; }) : f, 50); g.lineWidth = 1; }
      (d.points || []).forEach(function (p) {
        g.beginPath(); g.arc(X(p[0]), Y(p[1]), 5, 0, 7);
        g.fillStyle = p[2] ? "#d6781f" : "#2f6faf"; g.fill(); g.strokeStyle = "#fff"; g.lineWidth = 1.5; g.stroke(); g.lineWidth = 1;
      });
      (d.trails || []).forEach(function (t) {
        var pts = t.pts.slice(0, Math.min(k + 1, t.pts.length));
        g.strokeStyle = t.colour; g.lineWidth = 2.5; g.beginPath();
        pts.forEach(function (p, i) { i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])); }); g.stroke();
        var e = pts[pts.length - 1]; g.beginPath(); g.arc(X(e[0]), Y(e[1]), 6, 0, 7); g.fillStyle = t.colour; g.fill();
        g.strokeStyle = "#fff"; g.stroke(); g.lineWidth = 1;
      });
      if (d.mark) { g.font = "800 22px system-ui"; g.fillStyle = "#fff"; g.textAlign = "center"; g.fillText("★", X(d.mark[0]), Y(d.mark[1]) + 8); }
      if (chart) lineChart(chart, d.chart, k);
    }
    function contour(f, level) {        // marching squares, only the 0.5 line of a probability map
      var s = W / d.res;
      for (var r = 0; r < d.res - 1; r++) for (var c = 0; c < d.res - 1; c++) {
        var a = f[r * d.res + c], b = f[r * d.res + c + 1], e = f[(r + 1) * d.res + c], h = f[(r + 1) * d.res + c + 1];
        var pts = [];
        function cut(p, q, x1, y1, x2, y2) { if ((p - level) * (q - level) < 0) { var t = (level - p) / (q - p); pts.push([x1 + (x2 - x1) * t, y1 + (y2 - y1) * t]); } }
        var x = (c + .5) * s, y = W - (r + .5) * s;
        cut(a, b, x, y, x + s, y); cut(e, h, x, y - s, x + s, y - s); cut(a, e, x, y, x, y - s); cut(b, h, x + s, y, x + s, y - s);
        if (pts.length >= 2) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); g.lineTo(pts[1][0], pts[1][1]); g.stroke(); }
      }
    }
    function info(k) { return d.infos ? d.infos[Math.min(k, d.infos.length - 1)] : ""; }
    return { steps: n, draw: draw, info: info };
  }
  function lineChart(cv, ch, k) {
    var c = cv.getContext("2d"), W = cv.width, H = cv.height, L = 40, B = 24, T = 22;
    c.clearRect(0, 0, W, H); c.font = "11px system-ui,sans-serif";
    var all = []; ch.series.forEach(function (s) { all = all.concat(s.values.filter(function (v) { return v !== null; })); });
    var lo = ch.low !== undefined ? ch.low : Math.min.apply(null, all), hi = ch.high !== undefined ? ch.high : Math.max.apply(null, all);
    if (hi <= lo) hi = lo + 1;
    var len = Math.max.apply(null, ch.series.map(function (s) { return s.values.length; }));
    c.strokeStyle = "#dfe6ec"; c.fillStyle = SOFT;
    for (var i = 0; i <= 4; i++) {
      var y = T + (H - T - B) * i / 4, v = hi - (hi - lo) * i / 4;
      c.beginPath(); c.moveTo(L, y); c.lineTo(W - 4, y); c.stroke(); c.textAlign = "right";
      c.fillText(Math.abs(v) >= 10 ? v.toFixed(0) : v.toFixed(2), L - 4, y + 4);
    }
    ch.series.forEach(function (s, j) {
      c.strokeStyle = s.colour; c.lineWidth = 2; c.beginPath(); var on = false;
      s.values.forEach(function (v, i) {
        if (v === null) { on = false; return; }
        var x = L + (W - L - 6) * i / Math.max(1, len - 1), y = T + (H - T - B) * (1 - (v - lo) / (hi - lo));
        on ? c.lineTo(x, y) : c.moveTo(x, y); on = true;
      });
      c.stroke(); c.lineWidth = 1; c.fillStyle = s.colour; c.textAlign = "left"; c.fillText("— " + s.name, L + 2 + j * 110, 12);
    });
    var at = ch.cursor ? ch.cursor[Math.min(k, ch.cursor.length - 1)] : k, x = L + (W - L - 6) * at / Math.max(1, len - 1);
    c.strokeStyle = INK; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(x, T); c.lineTo(x, H - B); c.stroke(); c.setLineDash([]);
    c.fillStyle = SOFT; c.textAlign = "center"; c.fillText(ch.xlabel || "", (W + L) / 2, H - 6);
  }

  // ------------------------------------------------------------------ only a chart: curves that grow with the steps
  function chart(stage, d) {
    var cv = el("canvas", "", stage); cv.width = d.width || 640; cv.height = d.height || 300;
    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;
    var len = Math.max.apply(null, d.series.map(function (s) { return s.values.length; }));
    return { steps: len - 1, draw: function (k) {
        var cut = { series: d.series.map(function (s) { return { name: s.name, colour: s.colour, values: s.values.slice(0, k + 1).concat(new Array(Math.max(0, s.values.length - k - 1)).fill(null)) }; }),
                    xlabel: d.xlabel, low: d.low, high: d.high };
        var all = []; d.series.forEach(function (s) { all = all.concat(s.values); });
        if (cut.low === undefined) cut.low = Math.min.apply(null, all);
        if (cut.high === undefined) cut.high = Math.max.apply(null, all);
        lineChart(cv, cut, k);
      }, info: function (k) { return d.infos ? d.infos[Math.min(k, d.infos.length - 1)] : ""; } };
  }

  var VIEWS = { grid: grid, timetable: timetable, tree: tree, frames: frames, field: field, chart: chart };
  return { mount: mount };
})();
