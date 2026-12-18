"""Tools for Chapter 3, Lab 3: the problem, the checks and the animation.

Keep this file in the same folder as the notebook. You do not need to read it or to change it.
It is written by scripts/focused_labs/build.py, so changes here are lost when the labs are built again.
"""
# ------------------------------------------------------------------ shared: messages, the animation player, loop guard
import html as _html_mod
import json as _json
import random
import sys
import uuid as _uuid

try:
    from IPython.display import HTML as _HTML, display as _display
except ImportError:  # plain Python: print a short text instead of the picture
    _HTML = None

_PLAYER_JS = 'var C3P = (function () {\n  "use strict";\n  var INK = "#21374e", SOFT = "#5b6b7b", WALL = "#33475b", FLOOR = "#ffffff", MUD = "#c9a97a",\n      FRONT = "#f2b632", SEEN = "#8fcfcb", NOW = "#1f63ad", PATH = "#1d8a5b", BAD = "#c0392b", AMB = "#b26b00";\n\n  function el(tag, cls, parent, text) {\n    var e = document.createElement(tag);\n    if (cls) e.className = cls;\n    if (text !== undefined) e.textContent = text;\n    if (parent) parent.appendChild(e);\n    return e;\n  }\n  function key(p) { return p[0] + "," + p[1]; }\n  function fmt(x) { return Math.abs(x) >= 10 ? x.toFixed(1) : x.toFixed(2); }\n\n  // ------------------------------------------------------------------ the shell: title, picture, buttons, one line of text\n  function mount(box, d) {\n    el("div", "c3p-title", box, d.title || "");\n    var stage = el("div", "c3p-stage", box);\n    var bar = el("div", "c3p-bar", box);\n    var info = el("div", "c3p-info", box);\n    var view = VIEWS[d.view](stage, d);\n    if (view.bindInfo) view.bindInfo(info);\n    var n = view.steps, k = d.startAt === "end" ? n : 0, timer = null;\n    function b(label, title, f) { var x = el("button", "c3p-btn", bar, label); x.title = title; x.onclick = f; return x; }\n    var first = b("⏮", "to the start", function () { stop(); go(0); });\n    var back = b("◀", "one step back", function () { stop(); go(k - 1); });\n    var play = b("▶ Play", "play / pause", function () { timer ? stop() : start(); });\n    var next = b("▶|", "one step on", function () { stop(); go(k + 1); });\n    var last = b("⏭", "to the end", function () { stop(); go(n); });\n    var slider = el("input", "c3p-range", bar); slider.type = "range"; slider.min = 0; slider.max = n; slider.value = k;\n    slider.oninput = function () { stop(); go(+slider.value); };\n    var speed = el("select", "c3p-speed", bar);\n    [["slow", 600], ["normal", 220], ["fast", 60], ["very fast", 12]].forEach(function (o) {\n      var op = el("option", "", speed, o[0]); op.value = o[1]; if (o[0] === (d.speed || "normal")) op.selected = true;\n    });\n    var count = el("span", "c3p-count", bar);\n    function go(x) {\n      k = Math.max(0, Math.min(n, x)); slider.value = k; count.textContent = "step " + k + " / " + n;\n      view.draw(k); info.innerHTML = view.info(k);\n      if (k >= n) stop();\n    }\n    function tick() { if (k >= n) { stop(); return; } go(k + 1); timer = setTimeout(tick, +speed.value); }\n    function start() { if (k >= n) go(0); play.textContent = "⏸ Pause"; timer = setTimeout(tick, 10); }\n    function stop() { if (timer) clearTimeout(timer); timer = null; play.textContent = "▶ Play"; }\n    if (n === 0) { [first, back, play, next, last, slider, speed, count].forEach(function (x) { x.style.display = "none"; }); }\n    go(k);\n  }\n\n  // ------------------------------------------------------------------ Labs 1 and 2: the maze\n  function grid(stage, d) {\n    var size = Math.max(18, Math.min(40, Math.floor(760 / d.cols)));\n    var cv = el("canvas", "", stage); cv.width = d.cols * size; cv.height = d.rows * size;\n    var g = cv.getContext("2d");\n    var walls = {}, mud = {};\n    d.walls.forEach(function (p) { walls[key(p)] = 1; });\n    d.mud.forEach(function (p) { mud[key(p)] = 1; });\n    var n = d.visits.length + (d.visits.length ? 1 : 0);   // the last step shows the path\n    var legend = el("div", "c3p-legend", stage);\n    legend.innerHTML = sw(FRONT) + "frontier (known, not visited)" + sw(SEEN) + "visited" + sw(NOW, 1) + "visiting now" +\n      sw(PATH) + "path" + (d.mud.length ? sw(MUD) + "mud: a step costs 5" : "") + (d.ids ? " · the number: visits in this round" : " · the number: order of the visit");\n\n    function state(k) {\n      var known = {}, seen = {}, round = 0, last = null;\n      known[key(d.start)] = 1;\n      var m = Math.min(k, d.visits.length);\n      for (var i = 0; i < m; i++) {\n        var v = d.visits[i];\n        if (d.ids && i > 0 && key(v) === key(d.start)) { known = {}; known[key(d.start)] = 1; seen = {}; round++; }\n        seen[key(v)] = d.ids ? (seen[key(v)] || 0) + 1 : i + 1;\n        d.known[i].forEach(function (p) { known[key(p)] = 1; });\n        last = v;\n      }\n      return { known: known, seen: seen, round: round, last: last };\n    }\n    function draw(k) {\n      var s = state(k);\n      g.clearRect(0, 0, cv.width, cv.height);\n      for (var r = 0; r < d.rows; r++) for (var c = 0; c < d.cols; c++) {\n        var q = r + "," + c, x = c * size, y = r * size;\n        g.fillStyle = walls[q] ? WALL : s.seen[q] ? SEEN : s.known[q] ? FRONT : mud[q] ? MUD : FLOOR;\n        g.fillRect(x, y, size, size);\n        if (mud[q] && !walls[q] && (s.seen[q] || s.known[q])) { g.fillStyle = "rgba(120,80,30,.35)"; g.fillRect(x, y + size * .72, size, size * .28); }\n        if (!walls[q]) { g.strokeStyle = "#dfe6ec"; g.strokeRect(x + .5, y + .5, size - 1, size - 1); }\n        if (s.seen[q] && size >= 22) { text(g, s.seen[q], x + size / 2, y + size / 2 + 4, Math.floor(size * .36), INK, "400"); }\n      }\n      if (k >= n && d.path.length) {\n        g.globalAlpha = .55; g.strokeStyle = PATH; g.lineWidth = Math.max(3, size / 7); g.lineJoin = "round"; g.beginPath();\n        d.path.forEach(function (p, i) { var x = p[1] * size + size / 2, y = p[0] * size + size / 2; i ? g.lineTo(x, y) : g.moveTo(x, y); });\n        g.stroke(); g.lineWidth = 1; g.globalAlpha = 1;\n      }\n      if (s.last && k < n) { g.strokeStyle = NOW; g.lineWidth = 4; g.strokeRect(s.last[1] * size + 2, s.last[0] * size + 2, size - 4, size - 4); g.lineWidth = 1; }\n      label(d.start, "S"); label(d.goal, "G");\n      draw.s = s;\n    }\n    function label(p, t) {\n      var x = p[1] * size + size / 2, y = p[0] * size + size / 2;\n      g.fillStyle = "rgba(255,255,255,.85)"; g.beginPath(); g.arc(x, y, size * .34, 0, 7); g.fill();\n      text(g, t, x, y + size * .15, Math.floor(size * .45), t === "G" ? PATH : NOW, "800");\n    }\n    function info(k) {\n      var s = draw.s, front = Object.keys(s.known).filter(function (q) { return !s.seen[q]; }).length;\n      var round = d.ids ? "<b>Round " + (s.round + 1) + ", limit " + s.round + "</b> · " : "";\n      if (k === 0) return d.visits.length ? "Press <b>Play</b>, or step with <b>▶|</b>. The start is the only state in the frontier." :\n        (d.text || "");\n      if (k >= n) {\n        return round + "<b>Finished</b> after " + d.visits.length + " visits. " + (d.path.length ? "Path: " + (d.path.length - 1) +\n          " steps" + (d.cost !== null && d.mud.length ? ", cost " + d.cost : "") + "." : "<span style=\'color:" + BAD + "\'>No path returned.</span>");\n      }\n      var v = d.visits[k - 1];\n      return round + "Visit " + k + ": <b>(" + v[0] + ", " + v[1] + ")</b> · frontier: " + front + " · visited: " + Object.keys(s.seen).length;\n    }\n    return { steps: n, draw: draw, info: info };\n  }\n  function sw(colour, outline) {\n    return "<span class=\'c3p-sw\' style=\'" + (outline ? "border:3px solid " + colour + ";background:#fff" : "background:" + colour) + "\'></span>";\n  }\n  function text(g, t, x, y, px, colour, weight) {\n    g.font = weight + " " + px + "px system-ui,sans-serif"; g.fillStyle = colour; g.textAlign = "center"; g.fillText(t, x, y);\n  }\n\n  // ------------------------------------------------------------------ Lab 3: the exam timetable\n  // A timetable is a string: digit i = the slot of exam i. Slot s is day floor(s / 2), morning if s is even.\n  function timetable(stage, d) {\n    var E = d.exams.length, S = d.days.length * d.sessions.length;\n    function problems(t) {\n      var out = [];\n      d.groups.forEach(function (g) {\n        for (var i = 0; i < g[1].length; i++) for (var j = i + 1; j < g[1].length; j++) {\n          var a = g[1][i], b = g[1][j], sa = +t[a], sb = +t[b];\n          if (sa === sb) out.push({ k: "clash", g: g[0], a: a, b: b, s: sa });\n          else if (Math.floor(sa / 2) === Math.floor(sb / 2)) out.push({ k: "day", g: g[0], a: a, b: b, s: sa });\n        }\n      });\n      return out;\n    }\n    function score(t) {\n      var p = problems(t), c = p.filter(function (x) { return x.k === "clash"; }).length;\n      return { v: Math.max(0, 100 - d.clash * c - d.day * (p.length - c)), c: c, s: p.length - c, p: p };\n    }\n    function slotName(s) { return d.days[Math.floor(s / 2)] + " " + d.sessions[s % 2]; }\n    function moved(a, b) { for (var i = 0; i < E; i++) if (a[i] !== b[i]) return i; return -1; }\n    var runs = d.mode === "hc" ? d.runs : null, pick = 0;\n    var n = d.mode === "show" ? 0 : d.mode === "hc" ? Math.max.apply(null, runs.map(function (r) { return r.length; })) - 1 :\n      d.mode === "sa" ? d.trail.length - 1 : d.gens.length - 1;\n    if (runs) {\n      var bar = el("div", "c3p-legend", stage); bar.innerHTML = "Show climber ";\n      var sel = el("select", "c3p-speed", bar);\n      runs.forEach(function (r, i) {\n        var o = el("option", "", sel, (i + 1) + "  (start " + score(r[0]).v + ", stops at " + score(r[r.length - 1]).v + ")"); o.value = i;\n      });\n      el("span", "", bar, "  · the chart shows all " + runs.length + " climbers, the one you chose in blue");\n      sel.onchange = function () { pick = +sel.value; draw(draw.k || 0); info.box && (info.box.innerHTML = info(draw.k || 0)); };\n    }\n    var row = el("div", "c3p-row", stage), left = el("div", "c3tt-left", row), chart = null;\n    if (d.mode !== "show") { chart = el("canvas", "", row); chart.width = 330; chart.height = 290; }\n    var legend = el("div", "c3p-legend", stage);\n    legend.innerHTML = "<span class=\'c3c\'>AI</span> an exam, no problem · <span class=\'c3c clash\'>AI</span> clash: a group has two exams at the same time (−" + d.clash +\n      ") · <span class=\'c3c day\'>AI</span> a group has two exams on one day (−" + d.day + ")" +\n      (d.mode === "hc" ? " · <span class=\'c3c c3m\'>AI</span> the exam that was just moved" : "") +\n      (d.mode === "sa" ? " · dashed: the move it tries, <b style=\'color:" + PATH + "\'>accepted</b> or <b style=\'color:" + BAD + "\'>rejected</b>" : "") +\n      (d.mode === "ga" ? " · the timetable shown is the best of the generation" : "");\n    function now(k) {\n      if (d.mode === "show") return { t: d.tt };\n      if (d.mode === "hc") { var r = runs[pick], i = Math.min(k, r.length - 1); return { t: r[i], prev: i > 0 ? r[i - 1] : null }; }\n      if (d.mode === "sa") return { t: d.trail[k], tried: k < n ? d.props[k] : null, ok: k < n ? d.acc[k] : 0 };\n      return { t: d.gens[k][d.bestIdx[k]] };\n    }\n    function chip(e, cls, extra) {\n      return "<span class=\'c3c " + cls + "\' title=\'" + d.exams[e][1] + "\'" + (extra || "") + ">" + d.exams[e][0] + "</span>";\n    }\n    function draw(k) {\n      draw.k = k;\n      var st = now(k), sc = score(st.t), bad = {}, mv = st.prev ? moved(st.prev, st.t) : -1;\n      sc.p.forEach(function (p) { [p.a, p.b].forEach(function (e) { if (bad[e] !== "clash") bad[e] = p.k; }); });\n      var tr = st.tried ? moved(st.t, st.tried) : -1;\n      var h = "<table class=\'c3tt\'><tr><th></th>" + d.days.map(function (x) { return "<th>" + x + "</th>"; }).join("") + "</tr>";\n      d.sessions.forEach(function (ses, si) {\n        h += "<tr><th>" + ses + "</th>";\n        d.days.forEach(function (_, di) {\n          var s = di * 2 + si, cell = "";\n          for (var e = 0; e < E; e++) if (+st.t[e] === s) cell += chip(e, (bad[e] || "") + (e === mv ? " c3m" : "") + (e === tr ? " c3from" : ""));\n          if (tr >= 0 && +st.tried[tr] === s) cell += chip(tr, "c3ghost", " style=\'border-color:" + (st.ok ? PATH : BAD) + "\'");\n          h += "<td>" + cell + "</td>";\n        });\n        h += "</tr>";\n      });\n      h += "</table><div class=\'c3tt-score\'>Score <b>" + sc.v + "</b> = 100 − " + sc.c + " clash" + (sc.c === 1 ? "" : "es") + " × " + d.clash +\n        " − " + sc.s + " same-day pair" + (sc.s === 1 ? "" : "s") + " × " + d.day + "</div><div class=\'c3tt-list\'>";\n      if (!sc.p.length) h += "<div style=\'color:" + PATH + "\'>✓ No clash, and no group has two exams on one day. A perfect timetable.</div>";\n      sc.p.slice(0, 6).forEach(function (p) {\n        var A = d.exams[p.a][0], B = d.exams[p.b][0];\n        h += p.k === "clash" ? "<div><b style=\'color:" + BAD + "\'>✗ clash</b> " + p.g + ": " + A + " and " + B + " both on " + slotName(p.s) + "</div>" :\n          "<div><b style=\'color:" + AMB + "\'>• same day</b> " + p.g + ": " + A + " and " + B + " both on " + d.days[Math.floor(p.s / 2)] + "</div>";\n      });\n      if (sc.p.length > 6) h += "<div style=\'color:" + SOFT + "\'>… and " + (sc.p.length - 6) + " more</div>";\n      if (d.mode === "ga") {\n        var pop = d.gens[k].map(function (t) { return score(t).v; }).sort(function (a, b) { return b - a; });\n        h += "<div class=\'c3tt-pop\'>Population, best first (bar height = score):<div>" + pop.map(function (v) {\n          return "<i style=\'height:" + Math.max(2, v * .4) + "px;background:" + (v === 100 ? PATH : NOW) + "\' title=\'" + v + "\'></i>"; }).join("") + "</div></div>";\n      }\n      left.innerHTML = h + "</div>";\n      if (chart) drawChart(k);\n    }\n    function drawChart(k) {\n      var c = chart.getContext("2d"), W = chart.width, H = chart.height, L = 34, R = d.mode === "sa" ? 34 : 8, B = 24, T = 22;\n      var lo = d.low, hi = 100;\n      c.clearRect(0, 0, W, H); c.font = "11px system-ui,sans-serif";\n      function X(i) { return L + (W - L - R) * i / Math.max(1, n); }\n      function Y(v) { return T + (H - T - B) * (1 - (Math.max(lo, Math.min(hi, v)) - lo) / (hi - lo)); }\n      c.strokeStyle = "#dfe6ec"; c.fillStyle = SOFT;\n      for (var i = 0; i <= 4; i++) {\n        var v = hi - (hi - lo) * i / 4, y = Y(v); c.beginPath(); c.moveTo(L, y); c.lineTo(W - R, y); c.stroke();\n        c.textAlign = "right"; c.fillText(Math.round(v), L - 4, y + 4);\n        if (d.mode === "sa") { c.textAlign = "left"; c.fillStyle = AMB; c.fillText(fmt(d.temps[0] * (1 - i / 4)), W - R + 4, y + 4); c.fillStyle = SOFT; }\n      }\n      function curve(vals, colour, width, upto) {\n        c.strokeStyle = colour; c.lineWidth = width; c.beginPath();\n        vals.slice(0, upto + 1).forEach(function (v, i) { i ? c.lineTo(X(i), Y(v)) : c.moveTo(X(i), Y(v)); }); c.stroke(); c.lineWidth = 1;\n      }\n      function key(items) { var x = L + 2; items.forEach(function (it) { c.fillStyle = it[1]; c.textAlign = "left"; c.fillText("— " + it[0], x, 12); x += c.measureText("— " + it[0]).width + 14; }); }\n      if (d.mode === "hc") {\n        runs.forEach(function (r, j) { if (j !== pick) curve(r.map(function (t) { return score(t).v; }), "#c5d0da", 1.5, k); });\n        curve(runs[pick].map(function (t) { return score(t).v; }), NOW, 3, k);\n        key([["score of each climber", NOW]]);\n      } else if (d.mode === "sa") {\n        if (!draw.sv) draw.sv = d.trail.map(function (t) { return score(t).v; });\n        var t0 = d.temps[0];\n        curve(d.temps.map(function (t) { return lo + (hi - lo) * t / t0; }), AMB, 1.5, k);\n        curve(draw.sv, NOW, 1.5, k);\n        key([["score of current", NOW], ["temperature (right)", AMB]]);\n      } else {\n        curve(d.meanv, NOW, 2, k); curve(d.bestv, PATH, 2.5, k);\n        key([["best", PATH], ["mean of the population", NOW]]);\n      }\n      var x = X(k); c.strokeStyle = INK; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(x, T); c.lineTo(x, H - B); c.stroke(); c.setLineDash([]);\n      c.fillStyle = SOFT; c.textAlign = "center"; c.fillText(d.mode === "ga" ? "generation" : "step", (W + L - R) / 2, H - 6);\n    }\n    function info(k) {\n      var st = now(k), v = score(st.t).v;\n      if (d.mode === "show") return d.text || "";\n      if (d.mode === "hc") {\n        var r = runs[pick], top = runs.filter(function (q) { return score(q[q.length - 1]).v === 100; }).length;\n        var going = runs.filter(function (q) { return k + 1 < q.length; }).length;\n        if (k >= n) return "<b>Finished.</b> " + top + " of " + runs.length + " climbers reached a perfect timetable (100). The others stopped where no neighbour is better.";\n        if (k >= r.length - 1) return "Step " + k + ": climber " + (pick + 1) + " <b>stopped at " + v + "</b>: none of its " + (E * (S - 1)) + " neighbours is better. " + going + " of " + runs.length + " climbers still going up.";\n        if (k === 0) return "Step 0: climber " + (pick + 1) + " starts with score " + v + ". Press <b>Play</b>.";\n        var e = moved(st.prev, st.t);\n        return "Step " + k + ": climber " + (pick + 1) + " moves <b>" + d.exams[e][0] + "</b> from " + slotName(+st.prev[e]) + " to " + slotName(+st.t[e]) +\n          ": score " + score(st.prev).v + " → <b>" + v + "</b> · " + going + " of " + runs.length + " climbers still going up";\n      }\n      if (d.mode === "sa") {\n        if (k >= n) return "<b>Finished</b> with score " + v + " (a perfect timetable has 100).";\n        var e2 = moved(st.t, st.tried), de = score(st.tried).v - v;\n        return "Step " + (k + 1) + " · T = " + fmt(d.temps[k]) + " · tries " + "<b>" + d.exams[e2][0] + "</b> → " + slotName(+st.tried[e2]) +\n          ": score " + v + " → " + (v + de) + " (ΔE = " + (de > 0 ? "+" : "") + de + (de < 0 ? ", chance e<sup>ΔE/T</sup> = " + Math.exp(de / d.temps[k]).toFixed(2) : "") +\n          ") · <b style=\'color:" + (st.ok ? PATH : BAD) + "\'>" + (st.ok ? "accepted" : "rejected") + "</b>";\n      }\n      return "Generation " + k + " · best " + d.bestv[k] + " · mean " + d.meanv[k].toFixed(1) + (k >= n ? " · <b>finished</b>" : "");\n    }\n    info.box = null;\n    return { steps: n, draw: draw, info: info, bindInfo: function (box) { info.box = box; } };\n  }\n\n  // ------------------------------------------------------------------ Lab 4: the game tree\n  function tree(stage, d) {\n    var nodes = [], leaves = 0;\n    (function walk(t, depth, path, parent) {\n      var node = { path: path, depth: depth, parent: parent, leaf: typeof t === "number", utility: t, kids: [] };\n      nodes.push(node);\n      if (!node.leaf) t.forEach(function (c, i) { node.kids.push(walk(c, depth + 1, path.concat([i]), node)); });\n      else node.x = leaves++;\n      if (!node.leaf) node.x = (node.kids[0].x + node.kids[node.kids.length - 1].x) / 2;\n      return node;\n    })(d.tree, 0, [], null);\n    var byPath = {}, depthMax = 0, letter = 0;\n    nodes.forEach(function (n) { byPath[n.path.join(".")] = n; depthMax = Math.max(depthMax, n.depth); });\n    nodes.slice().sort(function (a, b) { return a.depth - b.depth || a.x - b.x; }).forEach(function (n) {\n      if (!n.leaf && n.depth > 0) n.name = String.fromCharCode(65 + letter++);\n      if (n.depth === 0) n.name = "root";\n    });\n    var gap = Math.max(26, Math.min(56, Math.floor(860 / Math.max(1, leaves)))), lev = 86, W = gap * leaves + 40, H = lev * depthMax + 70;\n    var NS = "http://www.w3.org/2000/svg";\n    var svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", W); svg.setAttribute("height", H);\n    svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.style.maxWidth = "100%"; stage.appendChild(svg);\n    function X(n) { return 20 + gap * n.x + gap / 2; }\n    function Y(n) { return 34 + lev * n.depth; }\n    function mk(tag, a, parent) { var e = document.createElementNS(NS, tag); for (var k in a) e.setAttribute(k, a[k]); (parent || svg).appendChild(e); return e; }\n    nodes.forEach(function (n) {\n      if (n.parent) n.edge = mk("line", { x1: X(n.parent), y1: Y(n.parent) + 12, x2: X(n), y2: Y(n) - 14, "stroke-width": 2.5 });\n    });\n    var R = Math.min(18, gap * .42);\n    nodes.forEach(function (n) {\n      var x = X(n), y = Y(n), grp = mk("g", {});\n      n.shape = n.leaf ? mk("rect", { x: x - R * .8, y: y - R * .8, width: R * 1.6, height: R * 1.6, rx: 3, "stroke-width": 2.5 }, grp) :\n        mk("polygon", { points: n.depth % 2 === 0 ? [x, y - R, x + R * 1.1, y + R * .8, x - R * 1.1, y + R * .8].join(" ") :\n          [x, y + R, x + R * 1.1, y - R * .8, x - R * 1.1, y - R * .8].join(" "), "stroke-width": 2.5 }, grp);\n      n.label = mk("text", { x: x, y: y + (n.leaf ? 5 : n.depth % 2 === 0 ? 8 : 2), "text-anchor": "middle", "font-size": n.leaf ? 14 : 13, "font-weight": 700 }, grp);\n      if (!n.leaf) { n.name_el = mk("text", { x: x + R * 1.25, y: y - R * .5, "font-size": 12, fill: SOFT }, grp); n.name_el.textContent = n.name; }\n    });\n    var legend = el("div", "c3p-legend", stage);\n    legend.innerHTML = "▲ MAX to move · ▼ MIN to move · ■ end of the game, with its utility · " + sw(NOW, 1) + "the node now" + sw(SEEN) +\n      "value known" + (d.ab ? " · <span style=\'color:" + BAD + "\'>- - -</span> pruned, never looked at" : "");\n    var n = d.frames.length;\n    function draw(k) {\n      var st = {}, cur = null;\n      for (var i = 0; i < k; i++) { var f = d.frames[i]; st[f.p.join(".")] = f; cur = f; }\n      nodes.forEach(function (nd) {\n        var f = st[nd.path.join(".")], now = cur && cur.p.join(".") === nd.path.join(".") && k < n;\n        var pruned = k >= n && !f && d.complete;\n        nd.shape.setAttribute("fill", now ? "#dbe8f7" : f && (f.t === "exit" || f.t === "leaf") ? SEEN : "#fff");\n        nd.shape.setAttribute("stroke", now ? NOW : pruned ? "#c5d0da" : f ? INK : "#9fb3c4");\n        nd.shape.setAttribute("stroke-dasharray", pruned ? "4 3" : "");\n        nd.label.setAttribute("fill", pruned ? "#aab6c2" : INK);\n        nd.label.textContent = nd.leaf ? (f || k >= n || d.showLeaves ? nd.utility : "?") : f && f.t === "exit" && f.v !== null ? f.v : "";\n        if (nd.edge) {\n          nd.edge.setAttribute("stroke", pruned ? BAD : f ? INK : "#c5d0da");\n          nd.edge.setAttribute("stroke-dasharray", pruned ? "5 4" : "");\n        }\n      });\n      if (k >= n && d.best !== undefined && d.best !== null) {\n        var root = byPath[""], kid = root.kids[d.best];\n        if (kid) { kid.edge.setAttribute("stroke", PATH); kid.edge.setAttribute("stroke-width", 6); }\n      } else nodes.forEach(function (nd) { if (nd.edge) nd.edge.setAttribute("stroke-width", 2.5); });\n      draw.cur = cur;\n    }\n    function name(f) { var nd = byPath[f.p.join(".")]; return nd.leaf ? "a leaf" : (nd.depth % 2 === 0 ? "MAX node " : "MIN node ") + nd.name; }\n    function ab(f) { return d.ab && f.a !== undefined ? " · α = " + inf(f.a) + ", β = " + inf(f.b) : ""; }\n    function inf(v) { return v === null ? "?" : v >= 1e9 ? "+∞" : v <= -1e9 ? "−∞" : v; }\n    function info(k) {\n      if (k === 0) return "Press <b>Play</b>. The search starts at the root and goes down, left first.";\n      var f = d.frames[k - 1];\n      if (k >= n && d.done) return d.done;\n      if (f.t === "enter") return "Go down to " + name(f) + ab(f);\n      if (f.t === "leaf") return "Leaf: utility <b>" + f.v + "</b>" + ab(f);\n      return name(f) + " is finished: value <b>" + inf(f.v) + "</b>" + ab(f) + (f.cut ? " · <b style=\'color:" + BAD + "\'>α ≥ β: the other children are pruned</b>" : "");\n    }\n    return { steps: n, draw: draw, info: info };\n  }\n\n  // ------------------------------------------------------------------ any step-by-step picture, drawn in Python as HTML\n  function frames(stage, d) {\n    var box = el("div", "c3p-frame", stage);\n    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;\n    if (d.rows) {             // a table that grows: frame k shows the first k rows, the newest one marked\n      return { steps: d.rows.length + (d.post ? 1 : 0), draw: function (k) {\n          var rows = d.rows.slice(0, Math.min(k, d.rows.length)).map(function (r, i) {\n            return i === k - 1 ? r.replace("<tr", "<tr data-now=\'1\'").replace("class=\'", "class=\'now ") : r; });\n          box.innerHTML = d.pre + rows.join("") + d.mid + (k > d.rows.length ? d.post : "");\n        }, info: function (k) { return d.infos[Math.min(k, d.infos.length - 1)] || ""; } };\n    }\n    var n = Math.max(0, d.frames.length - 1);\n    return { steps: n, draw: function (k) { box.innerHTML = d.frames[k].html; },\n             info: function (k) { return d.frames[k].info || ""; } };\n  }\n\n  // ------------------------------------------------------------------ a map that changes: decision boundaries, loss surfaces\n  var MAPS = {\n    prob: [[47, 111, 175], [233, 238, 243], [214, 120, 40]],      // class 0 blue, 0.5 grey, class 1 orange\n    height: [[246, 232, 170], [79, 163, 124], [36, 50, 74]]        // low light, high dark (a loss surface)\n  };\n  function cmap(name, t) {\n    var m = MAPS[name || "prob"], s = Math.max(0, Math.min(1, t)) * 2, i = s < 1 ? 0 : 1, f = s - i, a = m[i], b = m[i + 1];\n    return [0, 1, 2].map(function (j) { return Math.round(a[j] + (b[j] - a[j]) * f); });\n  }\n  function field(stage, d) {\n    var W = d.size || 420, row = el("div", "c3p-row", stage);\n    var cv = el("canvas", "", row); cv.width = W; cv.height = W;\n    var g = cv.getContext("2d"), chart = null;\n    if (d.chart) { chart = el("canvas", "", row); chart.width = 320; chart.height = W; }\n    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;\n    var n = Math.max(d.fields ? d.fields.length : 1, d.infos ? d.infos.length : 1,\n                     (d.trails || []).reduce(function (m, t) { return Math.max(m, t.pts.length); }, 1)) - 1;\n    var img = g.createImageData(d.res, d.res), tmp = document.createElement("canvas"); tmp.width = tmp.height = d.res;\n    function X(x) { return (x - d.xr[0]) / (d.xr[1] - d.xr[0]) * W; }\n    function Y(y) { return W - (y - d.yr[0]) / (d.yr[1] - d.yr[0]) * W; }\n    function draw(k) {\n      var f = d.fields ? d.fields[Math.min(k, d.fields.length - 1)] : d.field;\n      for (var i = 0; i < f.length; i++) {\n        var v = typeof f === "string" ? (f.charCodeAt(i) - 35) / 0.9 : f[i];\n        var r = Math.floor(i / d.res), c = i % d.res, j = ((d.res - 1 - r) * d.res + c) * 4, col = cmap(d.cmap, v / 100);\n        img.data[j] = col[0]; img.data[j + 1] = col[1]; img.data[j + 2] = col[2]; img.data[j + 3] = 255;\n      }\n      tmp.getContext("2d").putImageData(img, 0, 0);\n      g.imageSmoothingEnabled = true; g.drawImage(tmp, 0, 0, W, W);\n      if (d.contour) { g.strokeStyle = "rgba(33,55,78,.8)"; g.lineWidth = 2; contour(typeof f === "string" ? Array.prototype.map.call(f, function (ch) { return (ch.charCodeAt(0) - 35) / 0.9; }) : f, 50); g.lineWidth = 1; }\n      (d.points || []).forEach(function (p) {\n        g.beginPath(); g.arc(X(p[0]), Y(p[1]), 5, 0, 7);\n        g.fillStyle = p[2] ? "#d6781f" : "#2f6faf"; g.fill(); g.strokeStyle = "#fff"; g.lineWidth = 1.5; g.stroke(); g.lineWidth = 1;\n      });\n      (d.trails || []).forEach(function (t) {\n        var pts = t.pts.slice(0, Math.min(k + 1, t.pts.length));\n        g.strokeStyle = t.colour; g.lineWidth = 2.5; g.beginPath();\n        pts.forEach(function (p, i) { i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])); }); g.stroke();\n        var e = pts[pts.length - 1]; g.beginPath(); g.arc(X(e[0]), Y(e[1]), 6, 0, 7); g.fillStyle = t.colour; g.fill();\n        g.strokeStyle = "#fff"; g.stroke(); g.lineWidth = 1;\n      });\n      if (d.mark) { g.font = "800 22px system-ui"; g.fillStyle = "#fff"; g.textAlign = "center"; g.fillText("★", X(d.mark[0]), Y(d.mark[1]) + 8); }\n      if (chart) lineChart(chart, d.chart, k);\n    }\n    function contour(f, level) {        // marching squares, only the 0.5 line of a probability map\n      var s = W / d.res;\n      for (var r = 0; r < d.res - 1; r++) for (var c = 0; c < d.res - 1; c++) {\n        var a = f[r * d.res + c], b = f[r * d.res + c + 1], e = f[(r + 1) * d.res + c], h = f[(r + 1) * d.res + c + 1];\n        var pts = [];\n        function cut(p, q, x1, y1, x2, y2) { if ((p - level) * (q - level) < 0) { var t = (level - p) / (q - p); pts.push([x1 + (x2 - x1) * t, y1 + (y2 - y1) * t]); } }\n        var x = (c + .5) * s, y = W - (r + .5) * s;\n        cut(a, b, x, y, x + s, y); cut(e, h, x, y - s, x + s, y - s); cut(a, e, x, y, x, y - s); cut(b, h, x + s, y, x + s, y - s);\n        if (pts.length >= 2) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); g.lineTo(pts[1][0], pts[1][1]); g.stroke(); }\n      }\n    }\n    function info(k) { return d.infos ? d.infos[Math.min(k, d.infos.length - 1)] : ""; }\n    return { steps: n, draw: draw, info: info };\n  }\n  function lineChart(cv, ch, k) {\n    var c = cv.getContext("2d"), W = cv.width, H = cv.height, L = 40, B = 24, T = 22;\n    c.clearRect(0, 0, W, H); c.font = "11px system-ui,sans-serif";\n    var all = []; ch.series.forEach(function (s) { all = all.concat(s.values.filter(function (v) { return v !== null; })); });\n    var lo = ch.low !== undefined ? ch.low : Math.min.apply(null, all), hi = ch.high !== undefined ? ch.high : Math.max.apply(null, all);\n    if (hi <= lo) hi = lo + 1;\n    var len = Math.max.apply(null, ch.series.map(function (s) { return s.values.length; }));\n    c.strokeStyle = "#dfe6ec"; c.fillStyle = SOFT;\n    for (var i = 0; i <= 4; i++) {\n      var y = T + (H - T - B) * i / 4, v = hi - (hi - lo) * i / 4;\n      c.beginPath(); c.moveTo(L, y); c.lineTo(W - 4, y); c.stroke(); c.textAlign = "right";\n      c.fillText(Math.abs(v) >= 10 ? v.toFixed(0) : v.toFixed(2), L - 4, y + 4);\n    }\n    ch.series.forEach(function (s, j) {\n      c.strokeStyle = s.colour; c.lineWidth = 2; c.beginPath(); var on = false;\n      s.values.forEach(function (v, i) {\n        if (v === null) { on = false; return; }\n        var x = L + (W - L - 6) * i / Math.max(1, len - 1), y = T + (H - T - B) * (1 - (v - lo) / (hi - lo));\n        on ? c.lineTo(x, y) : c.moveTo(x, y); on = true;\n      });\n      c.stroke(); c.lineWidth = 1; c.fillStyle = s.colour; c.textAlign = "left"; c.fillText("— " + s.name, L + 2 + j * 110, 12);\n    });\n    var at = ch.cursor ? ch.cursor[Math.min(k, ch.cursor.length - 1)] : k, x = L + (W - L - 6) * at / Math.max(1, len - 1);\n    c.strokeStyle = INK; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(x, T); c.lineTo(x, H - B); c.stroke(); c.setLineDash([]);\n    c.fillStyle = SOFT; c.textAlign = "center"; c.fillText(ch.xlabel || "", (W + L) / 2, H - 6);\n  }\n\n  // ------------------------------------------------------------------ only a chart: curves that grow with the steps\n  function chart(stage, d) {\n    var cv = el("canvas", "", stage); cv.width = d.width || 640; cv.height = d.height || 300;\n    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;\n    var len = Math.max.apply(null, d.series.map(function (s) { return s.values.length; }));\n    return { steps: len - 1, draw: function (k) {\n        var cut = { series: d.series.map(function (s) { return { name: s.name, colour: s.colour, values: s.values.slice(0, k + 1).concat(new Array(Math.max(0, s.values.length - k - 1)).fill(null)) }; }),\n                    xlabel: d.xlabel, low: d.low, high: d.high };\n        var all = []; d.series.forEach(function (s) { all = all.concat(s.values); });\n        if (cut.low === undefined) cut.low = Math.min.apply(null, all);\n        if (cut.high === undefined) cut.high = Math.max.apply(null, all);\n        lineChart(cv, cut, k);\n      }, info: function (k) { return d.infos ? d.infos[Math.min(k, d.infos.length - 1)] : ""; } };\n  }\n\n  var VIEWS = { grid: grid, timetable: timetable, tree: tree, frames: frames, field: field, chart: chart };\n  return { mount: mount };\n})();\n'     # the builder puts the JavaScript of the player here
_PLAYER_CSS = '.c3p { font: 14px/1.4 system-ui, sans-serif; color: #21374e; background: #f7f9fb; border: 1px solid #dfe6ec; border-radius: 8px; padding: 10px 12px; margin: 6px 0; max-width: 980px; } .c3p-title { font-weight: 700; font-size: 15px; margin-bottom: 6px; } .c3p-stage canvas { display: block; border-radius: 4px; } .c3p-row { display: flex; gap: 14px; align-items: flex-start; flex-wrap: wrap; } .c3p-legend { color: #5b6b7b; font-size: 12.5px; margin: 6px 0 2px; } .c3p-sw { display: inline-block; width: 12px; height: 12px; border-radius: 2px; vertical-align: -1px; margin: 0 4px 0 10px; box-sizing: border-box; } .c3p-bar { display: flex; gap: 6px; align-items: center; margin-top: 8px; flex-wrap: wrap; } .c3p-btn { border: 1px solid #9fb3c4; background: #fff; color: #21374e; border-radius: 6px; padding: 3px 10px; cursor: pointer; font-size: 14px; } .c3p-btn:hover { background: #e8f0f7; } .c3p-range { flex: 1; min-width: 160px; } .c3p-speed { border: 1px solid #9fb3c4; border-radius: 6px; padding: 2px; } .c3p-count { color: #5b6b7b; font-size: 12.5px; min-width: 90px; text-align: right; } .c3p-info { margin-top: 6px; min-height: 1.4em; } .c3p-frame { overflow-x: auto; } .c3p-frame table.c3t { border-collapse: collapse; font: 13px/1.3 system-ui, sans-serif; } .c3p-frame table.c3t td, .c3p-frame table.c3t th { border: 1px solid #dfe6ec; padding: 3px 8px; text-align: center; } .c3p-frame table.c3t th { background: #eef2f5; } .c3p-frame .now { background: #dbe8f7 !important; outline: 2px solid #1f63ad; } .c3p-frame .yes { background: #d6f0e2; } .c3p-frame .no { background: #f8dcd8; } .c3p-frame .dim { color: #aab6c2; } .c3p-frame .cell { display: inline-block; width: 30px; height: 30px; line-height: 30px; text-align: center; font: 12px system-ui; border: 1px solid #fff; } .c3g { display: inline-block; vertical-align: top; font: 11px system-ui, sans-serif; } .c3g b { display: block; height: 0; } .c3g i { display: inline-block; font-style: normal; text-align: center; color: #21374e; border: 1px solid #fff; vertical-align: top; overflow: hidden; } .c3g i.d { color: #fff; } .c3g i.m { outline: 3px solid #f2b632; outline-offset: -3px; } .c3g i.w { background: #f8dcd8 !important; color: #c0392b; } .c3g.s30 i { width: 30px; height: 30px; line-height: 30px; } .c3g.s24 i { width: 24px; height: 24px; line-height: 24px; } .c3g.s26 i { width: 26px; height: 26px; line-height: 26px; } .c3g.s11 i { width: 12px; height: 12px; border-width: 0; } .c3tt-left { min-width: 470px; } table.c3tt { border-collapse: collapse; font: 13px/1.3 system-ui, sans-serif; } table.c3tt th { background: #eef2f5; padding: 4px 8px; border: 1px solid #dfe6ec; font-weight: 600; } table.c3tt td { border: 1px solid #dfe6ec; background: #fff; width: 84px; height: 62px; vertical-align: top; padding: 3px; } .c3c { display: inline-block; min-width: 26px; text-align: center; margin: 2px; padding: 2px 4px; border-radius: 4px; border: 2px solid #9fb3c4; background: #eef4fa; font: 700 12.5px system-ui, sans-serif; color: #21374e; } .c3c.clash { background: #f8dcd8; border-color: #c0392b; color: #c0392b; } .c3c.day { background: #fdf0d6; border-color: #b26b00; color: #8a5300; } .c3c.c3m { outline: 3px solid #1f63ad; outline-offset: 1px; } .c3c.c3from { opacity: .45; } .c3c.c3ghost { background: #fff; border-style: dashed; border-width: 2px; } .c3tt-score { margin: 6px 0 2px; font-size: 14px; } .c3tt-list { font-size: 12.5px; } .c3tt-pop { margin-top: 6px; color: #5b6b7b; font-size: 12px; } .c3tt-pop div { display: flex; align-items: flex-end; gap: 2px; height: 44px; margin-top: 2px; } .c3tt-pop i { display: block; width: 7px; border-radius: 1px; }'

GREEN, AMBER, RED, INK, SOFT = "#1d8a5b", "#b26b00", "#c0392b", "#21374e", "#5b6b7b"


def _esc(text):
    return _html_mod.escape(str(text))


def _show_html(markup, text=""):
    if _HTML is None:
        print(text or "(open this notebook in Jupyter or Colab to see the picture)")
    else:
        _display(_HTML(markup))


# ------------------------------------------------------------------ the result of a check
class _Report:
    """Collects the lines of one check and shows them as one box: Done, Not yet or TODO."""

    def __init__(self, title):
        self.title, self.lines, self.failed, self.todo = title, [], False, False

    def ok(self, text):
        self.lines.append(("✓", GREEN, text))

    def info(self, text):
        self.lines.append(("•", SOFT, text))

    def fail(self, text):
        self.failed = True
        self.lines.append(("✗", RED, text))

    def missing(self, text):
        self.todo = True
        self.lines.append(("…", AMBER, text))

    def show(self):
        word, colour = (("TODO", AMBER) if self.todo else ("Not yet", RED) if self.failed else ("Done", GREEN))
        rows = "".join(f"<div style='margin:3px 0'><b style='color:{c};display:inline-block;width:1.3em'>{m}</b>{t}</div>"
                       for m, c, t in self.lines)
        _show_html(f"<div style='border-left:5px solid {colour};background:#f7f9fb;padding:10px 14px;margin:6px 0;"
                   f"font:15px/1.45 system-ui,sans-serif;color:{INK}'><div style='font-size:17px;margin-bottom:4px'>"
                   f"<b style='color:{colour}'>{word}</b> · {_esc(self.title)}</div>{rows}</div>",
                   f"{word}: {self.title}\n" + "\n".join(f"  {m} {_strip(t)}" for m, _, t in self.lines))
        return not (self.failed or self.todo)


def _n(count, word):
    return f"{count} {word}" + ("" if count == 1 else "s")


def _strip(markup):
    import re
    return _html_mod.unescape(re.sub(r"<[^>]+>", "", markup))


# ------------------------------------------------------------------ the animation player
def _player(data, height=None):
    """Shows one animation. data is a dict for player.js; its key 'view' chooses the picture: grid, timetable, tree, frames, field or chart."""
    box = "p" + _uuid.uuid4().hex[:10]
    payload = _json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    style = f"min-height:{height}px;" if height else ""
    _show_html(f"<style>{_PLAYER_CSS}</style><div id='{box}' class='c3p' style='{style}'></div>"
               f"<script>(function(){{{_PLAYER_JS}\nC3P.mount(document.getElementById('{box}'), {payload});}})();</script>",
               data.get("text", "(animation: open this notebook in Jupyter or Colab)"))


# ------------------------------------------------------------------ a loop that never ends must stop by itself
class _Endless(Exception):
    pass


class _Budget:
    """Counts the calls a student's search makes to the problem. Too many calls: the search is going in circles."""

    def __init__(self, limit):
        self.limit, self.used = limit, 0

    def tick(self):
        self.used += 1
        if self.used > self.limit:
            raise _Endless(f"Your code asked the problem more than {self.limit:,} questions, so it was stopped. "
                           "It is probably going round in circles: does it remember which states it has already seen?")


def _guarded(work, lines=3_000_000):
    """Run work(), but stop it after this many lines of Python. A while loop that never ends stops here."""
    left, old = [lines], sys.gettrace()

    def count(frame, event, _):
        if event == "line":
            left[0] -= 1
            if left[0] < 0:
                raise _Endless(f"Your function {frame.f_code.co_name}() did not come to an end, so it was stopped. "
                               "Look at your while loop: does every round bring it nearer to its end?")
        return count

    sys.settrace(count)
    try:
        return work()
    finally:
        sys.settrace(old)


def _run(report, work, guard=True):
    """Run the student's code. Returns (True, result), or (False, None) after writing a message into the report."""
    try:
        return True, (_guarded(work) if guard else work())
    except _Endless as stop:
        report.fail(_esc(stop))
        return False, None
    except NotImplementedError as stop:
        tb = stop.__traceback__
        while tb.tb_next:
            tb = tb.tb_next
        name = tb.tb_frame.f_code.co_name
        report.missing(f"The function <code>{_esc(name)}</code> is not written yet. Replace <code>raise NotImplementedError</code> with your code.")
        return False, None


def _with_spy(fn, name, log, copy=None):
    """Run fn with its global function `name` replaced by a copy that writes every call into log."""
    original = fn.__globals__.get(name)

    def spy(*args):
        out = original(*args)
        log.append((copy(args) if copy else args, out))
        return out
    fn.__globals__[name] = spy
    return original


def _restore(fn, name, original):
    fn.__globals__[name] = original


def _quiet(fn):
    """A public helper shows its result; it returns nothing, so that the notebook prints no Out[...] line."""
    def wrapper(*args, **kwargs):
        fn(*args, **kwargs)
    wrapper.__name__, wrapper.__doc__ = fn.__name__, fn.__doc__
    return wrapper


def _seconds(work):
    import time
    t = time.perf_counter()
    out = work()
    return out, time.perf_counter() - t


# ------------------------------------------------------------------ the exam week: find a timetable without problems
import math

EXAMS = [("AI", "Artificial Intelligence"), ("SE", "Software Engineering"), ("DB", "Database Systems"),
         ("CN", "Computer Networks"), ("OS", "Operating Systems"), ("WT", "Web Technology"),
         ("ES", "Embedded Systems"), ("EC", "Engineering Economics"), ("PS", "Probability and Statistics"),
         ("CG", "Computer Graphics")]
GROUPS = [("BE Software, 6th sem", "AI SE WT EC"), ("BE Computer, 6th sem", "AI CN ES EC"),
          ("BE Software, 4th sem", "DB OS PS CG"), ("BE Computer, 4th sem", "DB OS PS ES"),
          ("BCA, 6th sem", "SE DB WT CG"), ("BIT, 6th sem", "CN WT CG EC"),
          ("Back paper A", "OS AI WT"), ("Back paper B", "PS SE CN"), ("Back paper C", "DB EC ES SE")]
DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu"]
SESSIONS = ["morning", "afternoon"]
SLOTS = "0123456789"          # slot s is on day s // 2, in the morning if s is even
CLASH, SAME_DAY = 5, 2        # minus points: two exams of one group at the same time / on the same day
_CODE = {code: i for i, (code, _) in enumerate(EXAMS)}
_PAIRS = [(name, _CODE[a], _CODE[b]) for name, exams in GROUPS
          for j, a in enumerate(exams.split()) for b in exams.split()[j + 1:]]


def _slot_name(s):
    return f"{DAYS[int(s) // 2]} {SESSIONS[int(s) % 2]}"


def _problems(t):
    out = []
    for group, a, b in _PAIRS:
        if t[a] == t[b]:
            out.append(("clash", group, a, b))
        elif int(t[a]) // 2 == int(t[b]) // 2:
            out.append(("same day", group, a, b))
    return out


def _score(t):
    p = _problems(t)
    clashes = sum(k == "clash" for k, *_ in p)
    return max(0, 100 - CLASH * clashes - SAME_DAY * (len(p) - clashes))


def _valid(t):
    return isinstance(t, str) and len(t) == len(EXAMS) and all(ch in SLOTS for ch in t)


class ExamWeek:
    """The exam week: 10 exams, 5 days, a morning and an afternoon session each, so 10 slots (0 to 9).

    A timetable is a string of 10 digits: digit i is the slot of exam i (AI, SE, DB, CN, OS, WT, ES, EC, PS, CG).
    "0123456789": AI on Sun morning, SE on Sun afternoon, DB on Mon morning, and so on.

    problem.value(timetable)            the score: 100, minus 5 for every clash, minus 2 for every same-day pair
    problem.neighbours(timetable)       the 90 timetables in which one exam has moved to another slot
    problem.random_neighbour(timetable) one of them, chosen at random
    problem.random_timetable()          a random timetable (Part 3)
    """

    def __init__(self, seed=None):
        self.best = 100
        self._rng = random.Random(seed)
        self._fresh()

    def _fresh(self, limit=400_000):
        self._log, self._budget, self.scored = [], _Budget(limit), 0

    def __repr__(self):
        return "ExamWeek: 10 exams, 10 slots, the best score is 100"

    def value(self, timetable):
        if not _valid(timetable):
            raise ValueError(f"{timetable!r} is not a timetable. A timetable is a string of 10 digits, for example '0123456789'.")
        self.scored += 1
        return _score(timetable)

    def _check(self, t):
        if not _valid(t):
            raise ValueError(f"{t!r} is not a timetable. A timetable is a string of 10 digits, for example '0123456789'.")

    def _around(self, t):
        return [t[:i] + s + t[i + 1:] for i in range(len(t)) for s in SLOTS if s != t[i]]

    def neighbours(self, timetable):
        self._budget.tick()
        self._check(timetable)
        self._log.append(("around", timetable))
        return self._around(timetable)

    def random_neighbour(self, timetable):
        self._budget.tick()
        self._check(timetable)
        pick = self._rng.choice(self._around(timetable))
        self._log.append(("try", timetable, pick))
        return pick

    def random_timetable(self):
        t = "".join(self._rng.choice(SLOTS) for _ in EXAMS)
        self._log.append(("born", t))
        return t

    def _picture(self, title, mode, **more):
        return {"view": "timetable", "title": title, "mode": mode, "exams": EXAMS,
                "groups": [[name, [_CODE[e] for e in exams.split()]] for name, exams in GROUPS],
                "days": DAYS, "sessions": SESSIONS, "clash": CLASH, "day": SAME_DAY, "low": 40, "text": title, **more}


_DRAFT = "0011223344"     # the first try of the exam office: two exams in every slot, in the order of the list


@_quiet
def exam_week():
    """Show the exams, the student groups and the first timetable of the exam office."""
    head = "".join(f"<th style='padding:3px 7px;border-bottom:2px solid #9fb3c4'>{c}</th>" for c, _ in EXAMS)
    rows = "".join(f"<tr><td style='padding:3px 10px 3px 0;text-align:left'>{_esc(name)}</td>" +
                   "".join(f"<td style='padding:3px 7px;text-align:center'>{'●' if c in exams.split() else ''}</td>" for c, _ in EXAMS)
                   + "</tr>" for name, exams in GROUPS)
    names = " · ".join(f"<b>{c}</b> {_esc(n)}" for c, n in EXAMS)
    _show_html(f"<div style='font:14px/1.4 system-ui,sans-serif;color:{INK};margin:6px 0'>"
               f"<div style='font-weight:700;margin-bottom:4px'>Who writes which exam (● = this group writes it)</div>"
               f"<table style='border-collapse:collapse;font:13px system-ui,sans-serif'><tr><th></th>{head}</tr>{rows}</table>"
               f"<div style='color:{SOFT};font-size:12.5px;margin-top:4px'>{names}</div></div>",
               "\n".join(f"{name}: {exams}" for name, exams in GROUPS))
    show_timetable(_DRAFT, "The first try of the exam office: " + _DRAFT)


@_quiet
def show_timetable(timetable, title=None):
    """Show any timetable, its score and its problems. Example: show_timetable("0123456789")."""
    if not _valid(timetable):
        print(f"{timetable!r} is not a timetable. A timetable is a string of 10 digits, for example '0123456789'.")
        return
    _player({**ExamWeek()._picture(title or f"Timetable {timetable}", "show", tt=timetable),
             "text": f"Timetable {timetable}: score {_score(timetable)}"})


import base64 as _b64, zlib as _zlib
_REF_SOURCE = _zlib.decompress(_b64.b64decode("eNqtVttu2zAMffdXEOmLvWVe0ttWY94XDBiw5S0IAtVhYiGyZEjymv79KFm+pUjRDhMQJJbII/LwkA6vaqUtVMyWEW9/ayZ3qoqi3z9+rn5DDrPF8vrm9u7+y9eHWRRFO9xDyYXYFoJXj1we4lqrR4HVHIxl2iZZBLSKRmuUlvz9LrxjXcEy9RhPdA/CSjfYYrr1iMaBVuzU3ZtK5IfyUTXaxOHWZA5HfM47gz9MNJh45OsUbIktSu/Xg/M9THxiZ5fAt/xsu7smC/HepCCVJVRrUWeUsaqjcUYabaNlx0l/NHDk43k7P7dpKIThVSOYxd2WSYlMvCzHHFb5XbqYQ6GUO84X6cPDV9rdVlzSw+Lu/xcMvuctfvYejOu0J0biyW4pDIswUN/qcttXra/CCONmwNihsAzOKzcgJ/DpQlU7ikeqaMG+wwKUDg0S4olJHr59UjzVcWv3GVZJ1sd0l060MPA8xNIbrGh7BR+6Yr2dvPv2kjOhBZGgwMLGtaqdVriSc9hzK9GYUPrZbPZLNcKpl0qIKDLfJEXJZIGg9sDA8gotI7KAG+DWdAiUqzM1TeXthOgPPKcmJexxZIG7olS8QDOJ6ckV1po8AFAL58tkvdiELAqtjFF/UMeVois1JcHcdy9fR+moNFzaeDkHgTI4uIIvk3Ew7f46I98NfAx4a3rKNh16fxhs/WGIqGpc7eKCRL+bQ731z5RKiIhk81Ipg9Uw0vg0cPocMHZxe+QkuVh0JTE4Ap5YNcwV50eg/nudcRf/hPjYz/aEtlsTTr+W2caDHpCqyzpcI5SdKMvZh/wPKNHyYsvEQWluy2oYPcf8lkaOM9A+WZPfL8YU0eBZBpoGCVDE67Nm72VH5O2p9bbAvYaIoGOyeTF/Sk6jVz97oB5244/OvEehJUMlOu2OAmlHw6m9/uQARsivzTDPFHWhA9v0u+2E7ItL504Vx+y9jd6taS+44X252eevHZ6Pz46zVkuU9uX+u/iOOt/sUk5ZXaPcxRcbKDnDGo3QiVw6wHV2HCgOIuguGRwmvd9J5V/WFXxp/0YIRq/tUUSlEjsz/MHo1Wuiv0eLqCc=")).decode()
_REF = {}
exec(_REF_SOURCE, _REF)
# 20 random timetables, the same for every search
_STARTS = ['3562301238', '3607776793', '6173048676', '1411696105', '3178392918',
           '0732979748', '5622918557', '8934258481', '8835304534', '0646462612',
           '0324106529', '6326976619', '1410118852', '8729130256', '9145550730',
           '9092256711', '3937726119', '7278179657', '3030711309', '9056819893']


# ------------------------------------------------------------------ Part 1: hill climbing
@_quiet
def check_hill_climbing(hill_climbing):
    """Runs your hill climbing from 20 random timetables, checks every step and animates all 20 climbers."""
    report = _Report("Hill climbing")
    runs = []
    for start in _STARTS:
        week = ExamWeek()
        ok, result = _run(report, lambda: hill_climbing(week, start))
        if not ok:
            return report.show()
        trail = [e[1] for e in week._log if e[0] == "around"]
        if not trail:
            report.fail("Your code never called <code>problem.neighbours(current)</code>. Look at all neighbours in every step.")
            return report.show()
        problem = _judge_climb(start, trail, result)
        if problem:
            report.fail(f"Start {start}: {problem}")
            _player(week._picture(f"Hill climbing: what your code did from {start}", "hc", runs=[trail]))
            return report.show()
        runs.append(trail)
    top = sum(_score(t[-1]) == 100 for t in runs)
    report.ok("Every step went to the best neighbour, and every climber stopped where no neighbour is better.")
    report.info(f"{top} of {len(runs)} climbers reached a perfect timetable (score 100). "
                f"The others stopped lower, at {', '.join(str(_score(t[-1])) for t in runs if _score(t[-1]) < 100)}: "
                "each of these is a <b>local maximum</b>.")
    report.show()
    _player(ExamWeek()._picture("Hill climbing from 20 random timetables: what your code did", "hc", runs=runs, speed="slow"))
    return True


def _one_move(a, b):
    return len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1


def _judge_climb(start, trail, result):
    if trail[0] != start:
        return f"the first timetable you looked around was {trail[0]}, not the start."
    for a, b in zip(trail, trail[1:]):
        if a == b:
            return f"you looked around {a} twice. After a step, look around the new current timetable."
        if not _one_move(a, b):
            return f"you went from {a} to {b}, which is not a neighbour: a neighbour moves exactly one exam."
        best = max(_score(n) for n in ExamWeek()._around(a))
        if _score(b) <= _score(a):
            return (f"you went from {a} (score {_score(a)}) to {b} (score {_score(b)}): that is not better. "
                    "Stop when the best neighbour is not better than the current timetable.")
        if _score(b) < best:
            return (f"from {a} you went to {b} with score {_score(b)}, but a neighbour with {best} was there. "
                    "Take the <b>best</b> neighbour: <code>max(problem.neighbours(current), key=problem.value)</code>.")
    last = trail[-1]
    if result != last:
        return f"you returned {result!r}, but you stopped at {last}. Return the current timetable."
    higher = max(ExamWeek()._around(last), key=_score)
    if _score(higher) > _score(last):
        return (f"you stopped at {last} with score {_score(last)}, but its neighbour {higher} has {_score(higher)}. "
                "Go on while a neighbour is better.")
    return None


# ------------------------------------------------------------------ Part 2: simulated annealing
def _temperatures(T, cooling, T_min):
    out = []
    while T >= T_min:
        out.append(T)
        T = T * cooling
    return out


@_quiet
def check_annealing(simulated_annealing, T=5.0, cooling=0.998, T_min=0.05, runs=20):
    """Runs your annealing from the same 20 starts as hill climbing, checks the rules and animates one run."""
    report = _Report("Simulated annealing")
    temps = _temperatures(T, cooling, T_min)
    worse_seen = worse_taken = expected = 0.0
    early = [0, 0]
    late = [0, 0]
    top = 0
    shown = None
    for i in range(runs):
        start = _STARTS[i % len(_STARTS)]
        week = ExamWeek(seed=100 + i)
        random.seed(1000 + i)
        ok, result = _run(report, lambda: simulated_annealing(week, start, T=T, cooling=cooling, T_min=T_min))
        if not ok:
            return report.show()
        tries = [(e[1], e[2]) for e in week._log if e[0] == "try"]
        if not tries:
            report.fail("Your code never called <code>problem.random_neighbour(current)</code>. Annealing tries one random neighbour per step.")
            return report.show()
        if tries[0][0] != start:
            report.fail(f"The first random neighbour was asked for {tries[0][0]}, not for the start {start}.")
            return report.show()
        if abs(len(tries) - len(temps)) > 1:
            report.fail(f"Your loop made {len(tries)} steps, but from T = {T} with T = T · {cooling} down to {T_min} it must make "
                        f"{len(temps)}. Lower T once in every step, and stop when T &lt; T_min.")
            return report.show()
        currents = [a for a, _ in tries[1:]] + [result]
        for step, ((cur, new), after) in enumerate(zip(tries, currents)):
            if after not in (cur, new):
                report.fail(f"Step {step + 1}: you were at {cur} and tried {new}, but then you were at {after!r}. "
                            "The new current timetable is either the neighbour you tried, or the old one." +
                            (" Return current at the end." if step == len(tries) - 1 else ""))
                return report.show()
            delta = _score(new) - _score(cur)
            taken = after == new
            if delta > 0 and not taken:
                report.fail(f"Step {step + 1}: {new} is better than {cur} (ΔE = +{delta}), but you did not take it. A better neighbour is always accepted.")
                return report.show()
            if delta < 0:
                t = temps[min(step, len(temps) - 1)]
                worse_seen += 1
                worse_taken += taken
                expected += math.exp(delta / t)
                half = early if step < len(tries) / 2 else late
                half[0] += 1
                half[1] += taken
        top += _score(result) == 100
        if i == 0:
            shown = (week, tries, currents)
    sd = math.sqrt(max(expected * (1 - expected / max(worse_seen, 1)), 1))
    if worse_taken == 0:
        report.fail("You never accepted a worse neighbour. Then it is only hill climbing with a random neighbour. "
                    "Accept a worse one with the chance e<sup>ΔE/T</sup>: <code>random.random() &lt; math.exp(delta / T)</code>.")
    elif worse_taken > 0.97 * worse_seen:
        report.fail(f"You accepted {worse_taken:.0f} of {worse_seen:.0f} worse neighbours, nearly all. ΔE is negative for a worse "
                    "neighbour, so the chance is e<sup>ΔE/T</sup>, smaller than 1. Do you use ΔE = value(next) − value(current)?")
    elif abs(worse_taken - expected) > 5 * sd:
        report.fail(f"You accepted {worse_taken:.0f} worse neighbours, but with the chance e<sup>ΔE/T</sup> about {expected:.0f} "
                    "were expected. Use the temperature of this step, and compare <code>random.random() &lt; math.exp(delta / T)</code>.")
    else:
        report.ok(f"Better neighbours were always accepted. Worse ones: {worse_taken:.0f} of {worse_seen:.0f} accepted "
                  f"(e<sup>ΔE/T</sup> expects about {expected:.0f}).")
        report.ok(f"Hot first half: {early[1]:.0f} of {early[0]:.0f} worse steps accepted. "
                  f"Cold second half: {late[1]:.0f} of {late[0]:.0f}.")
        report.info(f"{top} of {runs} runs ended with a perfect timetable (score 100).")
    report.show()
    if shown:
        week, tries, currents = shown
        _player(week._picture(f"Simulated annealing from {tries[0][0]}: what your code did", "sa",
                              trail=[tries[0][0]] + currents, props=[b for _, b in tries],
                              acc=[int(c == b) for (a, b), c in zip(tries, currents)],
                              temps=temps[:len(tries)] + [temps[min(len(tries), len(temps)) - 1]], speed="very fast"))
    return not report.failed


@_quiet
def race(*searches, runs=20):
    """Every search from the same 20 starts: how often does it find a perfect timetable, and how much work is it?"""
    rows = []
    for fn in searches:
        top, steps, scored, values = 0, 0, 0, []
        for i, start in enumerate(_STARTS[:runs]):
            week = ExamWeek(seed=500 + i)
            random.seed(600 + i)
            report = _Report(fn.__name__)
            ok, result = _run(report, lambda: fn(week, start))
            if not ok:
                return report.show()
            top += _score(result) == 100
            steps += len(week._log)
            scored += week.scored
            values.append(_score(result))
        rows.append((fn.__name__, f"{top} of {runs}", round(sum(values) / runs, 1), round(steps / runs), f"{round(scored / runs):,}"))
    head = ("search", "perfect timetable (100)", "mean final score", "steps per run", "timetables scored per run")
    cells = "".join("<tr>" + "".join(f"<td style='padding:3px 12px'>{_esc(v)}</td>" for v in r) + "</tr>" for r in rows)
    _show_html("<table style='border-collapse:collapse;font:14px system-ui,sans-serif'><tr>" +
               "".join(f"<th style='padding:3px 12px;border-bottom:2px solid #9fb3c4'>{h}</th>" for h in head) + f"</tr>{cells}</table>",
               "\n".join("  ".join(str(v) for v in r) for r in [head, *rows]))


# ------------------------------------------------------------------ Part 3: genetic algorithm
@_quiet
def check_select(select):
    report = _Report("Selection")
    population, fitness = ["A", "B", "C", "D"], [10, 20, 30, 40]
    random.seed(7)
    count = {x: 0 for x in population}
    for _ in range(4000):
        ok, x = _run(report, lambda: select(population, fitness), guard=False)
        if not ok:
            return report.show()
        if x not in count:
            report.fail(f"select returned {_esc(repr(x))}. Return one timetable of the population.")
            return report.show()
        count[x] += 1
    share = {x: count[x] / 4000 for x in population}
    if any(abs(share[x] - f / 100) > 0.035 for x, f in zip(population, fitness)):
        report.fail("With fitness 10, 20, 30, 40 the chances must be 10 %, 20 %, 30 %, 40 %. You got " +
                    ", ".join(f"{100 * share[x]:.0f} %" for x in population) +
                    ". Use <code>random.choices(population, weights=fitness)[0]</code>.")
    else:
        report.ok("Fitness 10, 20, 30, 40 were chosen " + ", ".join(f"{100 * share[x]:.0f} %" for x in population) + " of the time.")
    return report.show()


@_quiet
def check_crossover(crossover):
    report = _Report("Crossover")
    cuts = set()
    for i in range(200):
        random.seed(i)
        a, b = "0000000000", "9999999999"
        ok, out = _run(report, lambda: crossover(a, b))
        if not ok:
            return report.show()
        if not (isinstance(out, tuple) and len(out) == 2):
            report.fail(f"Return two children as a pair: <code>return child1, child2</code>. You returned {_esc(repr(out)[:60])}.")
            return report.show()
        c1, c2 = out
        cut = len(c1) - len(c1.lstrip("0")) if isinstance(c1, str) else -1
        if not (isinstance(c1, str) and isinstance(c2, str)) or len(c1) != 10 or len(c2) != 10 or \
                c1 != a[:cut] + b[cut:] or c2 != b[:cut] + a[cut:]:
            report.fail(f"crossover('{a}', '{b}') gave {_esc(repr(out))}. The first child is the head of the mother and the tail "
                        "of the father, cut at the same place: <code>mother[:cut] + father[cut:]</code>, and the second the other way round.")
            return report.show()
        cuts.add(cut)
    if cuts - set(range(1, 10)):
        report.fail(f"A cut at {sorted(cuts - set(range(1, 10)))[0]} gives a child that is a copy of one parent. Choose the cut between 1 and len − 1: <code>random.randint(1, len(mother) - 1)</code>.")
    elif len(cuts) < 9:
        report.fail(f"In 200 tries only the cuts {sorted(cuts)} came. Choose the cut at random, from 1 to len − 1.")
    else:
        report.ok("crossover('0000000000', '9999999999'): two children, the cut at random between 1 and 9.")
    return report.show()


@_quiet
def check_mutate(mutate):
    report = _Report("Mutation")
    changed, total, new_slots = 0, 4000, set()
    for i in range(total):
        random.seed(i)
        x = "0123456789"
        ok, y = _run(report, lambda: mutate(x, 0.25), guard=False)
        if not ok:
            return report.show()
        if not _valid(y):
            report.fail(f"mutate('{x}', 0.25) returned {_esc(repr(y))}. Return a timetable: a string of 10 digits.")
            return report.show()
        diff = [j for j in range(10) if x[j] != y[j]]
        if len(diff) > 1:
            report.fail(f"mutate('{x}', 0.25) gave '{y}': {len(diff)} exams moved. Move at most <b>one</b> random exam.")
            return report.show()
        if diff:
            changed += 1
            new_slots.add(y[diff[0]])
    if not 0.18 * total < changed < 0.3 * total:
        report.fail(f"With p = 0.25, {changed} of {total} children changed, but about {total // 4} should. "
                    "Move an exam only <code>if random.random() &lt; p_mutation</code>.")
    elif len(new_slots) < 10:
        report.fail(f"The moved exams went only to the slots {', '.join(sorted(new_slots))}. Choose the new slot at random from all ten: "
                    "<code>random.choice(SLOTS)</code>.")
    else:
        report.ok(f"With p = 0.25, {changed} of {total} children had one exam moved to a random slot, and the others none.")
    return report.show()


def _from_parents(child, parents):
    """True if the child is a crossover of two parents with at most one changed digit."""
    n = len(child)
    head, tail = [n] * (n + 1), [n] * (n + 1)
    for p in parents:
        wrong = [child[j] != p[j] for j in range(n)]
        before = 0
        for c in range(n + 1):
            head[c] = min(head[c], before)
            tail[c] = min(tail[c], sum(wrong) - before)
            if c < n:
                before += wrong[c]
    return any(head[c] + tail[c] <= 1 for c in range(n + 1))


@_quiet
def check_genetic_algorithm(genetic_algorithm, k=40, generations=60, p_mutation=0.1):
    """Runs your genetic algorithm 5 times, checks every generation and animates the population of the first run."""
    report = _Report("Genetic algorithm")
    finals, firsts, tops, shown = [], [], [], None
    for i in range(5):
        week = ExamWeek(seed=200 + i)
        random.seed(300 + i)
        ok, history = _run(report, lambda: genetic_algorithm(week, k=k, generations=generations, p_mutation=p_mutation))
        if not ok:
            return report.show()
        if not isinstance(history, list) or len(history) != generations + 1:
            n = len(history) if isinstance(history, list) else type(history).__name__
            report.fail(f"Return the list of all populations: the first, random one and then one per generation, "
                        f"{generations + 1} in all. You returned {n}.")
            return report.show()
        born = [e[1] for e in week._log if e[0] == "born"]
        if list(history[0]) != born[:k]:
            report.fail(f"The first population must be {k} new timetables from <code>problem.random_timetable()</code>.")
            return report.show()
        for g, (old, new) in enumerate(zip(history, history[1:]), 1):
            if len(new) != k or not all(_valid(x) for x in new):
                report.fail(f"Generation {g} is not {k} timetables (strings of 10 digits).")
                return report.show()
            stranger = next((x for x in new if not _from_parents(x, old)), None)
            if stranger:
                report.fail(f"Generation {g} contains '{stranger}', which is not a crossover of two timetables of generation {g - 1} "
                            "with at most one moved exam. Make every child from parents of the <b>last</b> population.")
                return report.show()
        mean = lambda pop: sum(_score(x) for x in pop) / len(pop)
        firsts.append(mean(history[0]))
        finals.append(mean(history[-1]))
        tops.append(max(_score(x) for x in history[-1]))
        if i == 0:
            shown = history
    first, final = sum(firsts) / len(firsts), sum(finals) / len(finals)
    if final < first + 8:
        report.fail(f"The mean score grew only from {first:.0f} to {final:.0f}. Choose parents with a chance that grows with the fitness.")
    else:
        report.ok(f"Every generation is made of crossovers of the generation before. The mean score grew from {first:.0f} to {final:.0f}.")
        report.info(f"Best timetable of the last generation in the 5 runs: {', '.join(map(str, tops))} (perfect is 100).")
    report.show()
    if shown:
        scores = [[_score(x) for x in pop] for pop in shown]
        _player(ExamWeek()._picture("Genetic algorithm: what your code did, generation by generation", "ga", gens=shown,
                                    bestIdx=[s.index(max(s)) for s in scores], bestv=[max(s) for s in scores],
                                    meanv=[sum(s) / len(s) for s in scores], speed="slow"))
    return not report.failed

