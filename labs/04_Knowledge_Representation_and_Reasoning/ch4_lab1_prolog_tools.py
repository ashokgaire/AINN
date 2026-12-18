"""Tools for Chapter 4, Lab 1: the problem, the checks and the animation.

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


# ------------------------------------------------------------------ Prolog: find SWI-Prolog, run a program, read its answers
import os as _os
import re as _re
import shutil as _shutil
import subprocess as _subprocess
import tempfile as _tempfile
from pathlib import Path as _Path

# The driver is loaded before the student's file. It runs the commands that Python sends and writes every result
# as one line that begins with @, so that Python can read it. The student's predicates live in the module user;
# the driver lives in its own module, so a student predicate can never clash with it.
_DRIVER = r"""
:- module(lab, []).
:- use_module(library(lists)).
:- use_module(library(time)).
:- use_module(library(solution_sequences)).
:- use_module(library(readutil)).
:- use_module(library(apply)).
:- use_module(library(yall)).
:- use_module(library(prolog_wrap)).

:- multifile user:message_hook/3.
user:message_hook(Term, Kind, Lines) :-
    nb_current(lab_capture, true), memberchk(Kind, [error, warning]),
    Term \= time_limit_exceeded,
    lab:out_lines(Kind, Lines).

out_lines(Kind, Lines) :-
    with_output_to(string(S), print_message_lines(current_output, '', Lines)),
    split_string(S, "\n", "\n ", Parts0), exclude(==(""), Parts0, Parts),
    atomic_list_concat(Parts, ' | ', Text),
    format("@MSG\t~w\t~w~n", [Kind, Text]).

opts([quoted(true), portray(true), max_depth(14), spacing(next_argument)]).

run(File) :-
    set_prolog_flag(answer_write_options, [quoted(true), max_depth(14)]),
    read_file_to_terms(File, Commands, []),
    forall(nth1(N, Commands, C), ( format("@CMD\t~w~n", [N]), once(do(C)) ; true )),
    format("@DONE~n").

error_kind(time_limit_exceeded, timeout) :- !.
error_kind(lab_steps, steps) :- !.
error_kind(error(resource_error(_), _), stack) :- !.
error_kind(error(existence_error(procedure, _), _), unknown) :- !.
error_kind(error(instantiation_error, _), instantiation) :- !.
error_kind(_, other).

report(E) :-
    error_kind(E, Kind),
    (   Kind == timeout -> Text = 'the question ran for more than 3 seconds'
    ;   Kind == steps -> Text = 'the proof took too many steps'
    ;   catch(( phrase('$messages':translate_message(E), Lines),
                with_output_to(string(S), print_message_lines(current_output, '', Lines)),
                split_string(S, "\n", "\n ", P0), exclude(==(""), P0, P), atomic_list_concat(P, ' | ', Text) ),
              _, format(atom(Text), "~q", [E]))
    ),
    format("@ERR\t~w\t~w~n", [Kind, Text]).

guarded(Goal) :- catch(call_with_time_limit(3, Goal), E, (report(E), fail)).

parse(Text, Goal, Bindings) :-
    catch(term_string(Goal, Text, [variable_names(Bindings), module(user)]), E, (report(E), fail)).

% ---------------------------------------------------------------- the commands
do(load(File)) :-
    nb_setval(lab_capture, true),
    catch(load_files(user:File, [if(true)]), E, (print_message(error, E))),
    nb_setval(lab_capture, false),
    format("@LOADED~n").

do(goal(Text)) :-                        % change the facts quietly, for example retract(review)
    parse(Text, G, _), guarded(once(user:G)) -> true ; true.

do(ask(Text, Max)) :-                    % like the prompt ?- : the first Max answers
    (   parse(Text, G, Bs)
    ->  Max1 is Max + 1,
        (   guarded(findall(Bs, limit(Max1, user:G), Answers))
        ->  length(Answers, N),
            format("@COUNT\t~w~n", [N]),
            opts(O),
            forall(( nth1(I, Answers, A), I =< Max ),
                   ( exclude([_=V]>>(var(V)), A, Shown),
                     format("@SOL\t~W~n", [Shown, O]) ))
        ;   true
        )
    ;   true
    ).

do(rows(Text, Template)) :-              % for the checks: every answer as one row, the template written with ~q
    (   parse(Text, G, Bs), memberchk(Template=T, Bs)
    ->  (   guarded(findall(T, limit(200, user:G), Rows))
        ->  forall(member(R, Rows), format("@ROW\t~q~n", [R])), format("@END~n")
        ;   true
        )
    ;   format("@ERR\tother\tno variable ~w in the question~n", [Template])
    ).

do(trace(Text, Max)) :-                  % the proof of the first answer, port by port
    (   parse(Text, G, Bs)
    ->  nb_setval(lab_id, 0), nb_setval(lab_steps, 0), nb_setval(lab_max, Max),
        (   guarded(once(solve(G, 0, 0)))
        ->  opts(O), format("@RES\ttrue\t~W~n", [Bs, O])
        ;   format("@RES\tfalse~n")
        )
    ;   true
    ).

do(spy(Name/Arity)) :-                   % write every outermost call of Name/Arity with its result
    functor(Head, Name, Arity),
    nb_setval(lab_depth, 0),
    (   predicate_property(user:Head, defined)
    ->  wrap_predicate(user:Head, lab_spy, Wrapped, lab:spied(Head, Wrapped))
    ;   true
    ).

spied(Head, Wrapped) :-
    nb_getval(lab_depth, D), D1 is D + 1,
    setup_call_cleanup(nb_setval(lab_depth, D1), Wrapped, nb_setval(lab_depth, D)),
    ( D =:= 0 -> format("@SPY\t~q~n", [Head]) ; true ).

% ---------------------------------------------------------------- the tracer: a Prolog interpreter in Prolog
step :-
    nb_getval(lab_steps, S), S1 is S + 1, nb_setval(lab_steps, S1),
    nb_getval(lab_max, M), ( S1 > M -> throw(lab_steps) ; true ).

new_id(Id) :- nb_getval(lab_id, I), Id is I + 1, nb_setval(lab_id, Id).

ev(Port, Id, Parent, Goal, Extra) :-
    step, opts(O),
    format("@EV\t~w\t~w\t~w\t~W\t~W~n", [Port, Id, Parent, Goal, O, Extra, O]).

own(G) :-
    predicate_property(user:G, defined),
    \+ predicate_property(user:G, imported_from(_)),
    \+ predicate_property(user:G, built_in).

solve(V, _, _) :- var(V), !, throw(error(instantiation_error, _)).
solve(true, _, _) :- !.
solve(!, _, _) :- !.
solve((A, B), P, D) :- !, solve(A, P, D), solve(B, P, D).
solve((C -> T ; E), P, D) :- !, ( solve(C, P, D) -> solve(T, P, D) ; solve(E, P, D) ).
solve((A ; B), P, D) :- !, ( solve(A, P, D) ; solve(B, P, D) ).
solve((C -> T), P, D) :- !, ( solve(C, P, D) -> solve(T, P, D) ).
solve(\+ G, P, D) :- !,
    new_id(Id), ev(call, Id, P, (\+ G), ''), D1 is D + 1,
    (   \+ solve(G, Id, D1)
    ->  ( ev(exit, Id, P, (\+ G), '') ; ev(redo, Id, P, (\+ G), ''), fail )
    ;   ev(fail, Id, P, (\+ G), ''), fail
    ).
solve(G, P, D) :-
    own(G), !,
    new_id(Id), ev(call, Id, P, G, ''), D1 is D + 1,
    (   clause(user:G, Body, Ref), nth_clause(_, N, Ref),
        ev(try, Id, P, G, N-(G :- Body)),
        solve(Body, Id, D1),
        ( ev(exit, Id, P, G, '') ; ev(redo, Id, P, G, ''), fail )
    ;   ev(fail, Id, P, G, ''), fail
    ).
solve(G, P, _) :-                          % a built-in or library predicate: one step, not opened
    new_id(Id), ev(call, Id, P, G, builtin),
    (   call(user:G)
    *-> ( ev(exit, Id, P, G, builtin) ; ev(redo, Id, P, G, builtin), fail )
    ;   ev(fail, Id, P, G, builtin), fail
    ).
"""

_SWIPL = None
_WORK = _Path(_tempfile.mkdtemp(prefix="prolog_lab_"))
(_WORK / "lab_driver.pl").write_text(_DRIVER, encoding="utf-8")


def _find_swipl():
    """The path of the program swipl: on the PATH, in the usual places of Windows and macOS, or in Colab after apt-get."""
    found = _os.environ.get("SWIPL") or _shutil.which("swipl")
    if found:
        return found
    for place in [r"C:\Program Files\swipl\bin\swipl.exe", r"C:\Program Files (x86)\swipl\bin\swipl.exe",
                  "/Applications/SWI-Prolog.app/Contents/MacOS/swipl", "/opt/homebrew/bin/swipl", "/usr/local/bin/swipl"]:
        if _Path(place).exists():
            return place
    return None


def _setup():
    global _SWIPL
    _SWIPL = _find_swipl()
    if _SWIPL is None and ("google.colab" in sys.modules or _os.environ.get("COLAB_RELEASE_TAG")):
        print("Installing SWI-Prolog in Colab (once per session, about 30 seconds) ...")
        _subprocess.run("apt-get -qq update && apt-get -qq install -y swi-prolog-nox", shell=True,
                        stdout=_subprocess.DEVNULL, stderr=_subprocess.DEVNULL)
        _SWIPL = _find_swipl()
    if _SWIPL is None:
        print("SWI-Prolog was not found. Install it from https://www.swi-prolog.org/download/stable\n"
              "(Windows: tick 'Add swipl to the PATH'; macOS: brew install swi-prolog; Ubuntu: sudo apt install swi-prolog),\n"
              "then restart the kernel and run this cell again. Or open this notebook in Google Colab.")
        return
    out = _subprocess.run([_SWIPL, "-q", "-f", "none", "-g", "current_prolog_flag(version, V), format('~w', [V])", "-t", "halt"],
                          stdin=_subprocess.DEVNULL, capture_output=True, text=True, timeout=60)
    v = out.stdout.strip()
    if not v.isdigit():
        _SWIPL = None
        print("SWI-Prolog was found but did not start:\n" + (out.stderr or out.stdout).strip()[-500:])
        return
    print(f"SWI-Prolog {int(v) // 10000}.{int(v) // 100 % 100}.{int(v) % 100} is ready.")


class _Result:
    """The answers of one command: messages, errors, solutions, rows, events, spied calls."""

    def __init__(self):
        self.msgs, self.errors, self.sols, self.rows, self.events, self.spied = [], [], [], [], [], []
        self.count, self.res, self.res_bindings, self.complete = None, None, "", False

    @property
    def error(self):
        return self.errors[0] if self.errors else None


def _prolog(files, commands):
    """Run SWI-Prolog once: load the files, then run the commands. Returns one _Result per command."""
    if _SWIPL is None:
        raise RuntimeError("SWI-Prolog is not installed: run the first code cell of the notebook and read what it says.")
    cmds = [f"load({_q(_Path(f).resolve().as_posix())})." for f in files] + [c + "." for c in commands]
    cmd_file = _WORK / "commands.pl"
    cmd_file.write_text("\n".join(cmds) + "\n", encoding="utf-8")
    try:
        proc = _subprocess.run([_SWIPL, "-q", "--stack-limit=64m", "-f", "none",
                                "-g", f"lab:run({_q(cmd_file.as_posix())})", "-t", "halt", (_WORK / "lab_driver.pl").as_posix()],
                               stdin=_subprocess.DEVNULL, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        stdout, stderr = proc.stdout, proc.stderr
    except _subprocess.TimeoutExpired:
        stdout, stderr = "", "SWI-Prolog did not finish within 60 seconds."
    results, cur = [], None
    for line in stdout.splitlines():
        tag, _, rest = line.partition("\t")
        parts = rest.split("\t")
        if tag == "@CMD":
            cur = _Result()
            results.append(cur)
        elif cur is None:
            continue
        elif tag == "@MSG":
            cur.msgs.append((parts[0], parts[1] if len(parts) > 1 else ""))
        elif tag == "@ERR":
            cur.errors.append((parts[0], parts[1] if len(parts) > 1 else ""))
        elif tag == "@COUNT":
            cur.count = int(parts[0])
        elif tag == "@SOL":
            cur.sols.append(rest)
        elif tag == "@ROW":
            cur.rows.append(rest)
        elif tag == "@END":
            cur.complete = True
        elif tag == "@EV":
            cur.events.append({"port": parts[0], "id": int(parts[1]), "parent": int(parts[2]),
                               "goal": parts[3], "extra": parts[4] if len(parts) > 4 else ""})
        elif tag == "@RES":
            cur.res = parts[0] == "true"
            cur.res_bindings = parts[1] if len(parts) > 1 else ""
        elif tag == "@SPY":
            cur.spied.append(rest)
    while len(results) < len(cmds):
        r = _Result()
        r.errors.append(("crash", stderr.strip().splitlines()[-1] if stderr.strip() else "SWI-Prolog stopped."))
        results.append(r)
    return results


def _q(text):
    """A Prolog atom in quotes."""
    return "'" + str(text).replace("\\", "\\\\").replace("'", "\\'") + "'"


def _load_msgs(results, nfiles):
    return [m for r in results[:nfiles] for m in r.msgs]


# ------------------------------------------------------------------ the %%prolog cell: save, load, answer the ?- questions
_QUESTION = _re.compile(r"^\s*\?-\s*(.*?)\s*\.\s*(%.*)?$")


def _split_cell(text):
    """The clauses of the cell (saved in the file) and its questions (lines that begin with ?-)."""
    program, questions = ["% Written by the %%prolog cell of the notebook: line numbers are those of the cell."], []
    for line in text.splitlines():
        m = _QUESTION.match(line)
        if m:
            questions.append(m.group(1))
            program.append("")                   # keeps the line numbers of the file equal to those of the cell
        else:
            program.append(line)
    return "\n".join(program).rstrip() + "\n", questions


def _box(title, body, colour=INK):
    return (f"<div style='border-left:5px solid {colour};background:#f7f9fb;padding:8px 12px;margin:6px 0;"
            f"font:14px/1.45 system-ui,sans-serif;color:{INK}'><b>{title}</b>{body}</div>")


def _mono(text):
    return f"<pre style='margin:4px 0;font:14px/1.4 ui-monospace,Consolas,monospace;white-space:pre-wrap'>{text}</pre>"


def _explain(kind, text):
    """A Prolog error in plain words."""
    if kind == "unknown":
        m = _re.search(r"Unknown procedure: (\S+)", text)
        name = m.group(1) if m else "a predicate"
        return (f"Prolog does not know <code>{_esc(name)}</code>. Is the name spelt as in the facts, with the same number of "
                "arguments? Is the predicate written yet?")
    if kind == "stack":
        return ("The proof went deeper and deeper until the memory was full (stack overflow). Usually a rule calls itself "
                "<b>first</b>, before anything else (left recursion): put a fact or a smaller goal before the recursive call.")
    if kind == "timeout":
        return "The question ran for more than 3 seconds: probably an endless loop between your rules."
    if kind == "steps":
        return "The proof needed too many steps to animate."
    if kind == "instantiation":
        return ("Arguments are not sufficiently instantiated: a variable has no value yet where Prolog needs one, "
                "for example on the right of <code>is</code>. Compute the value before you use it.")
    return _esc(text)


def _show_answers(question, r, max_shown):
    lines = f"?- {_esc(question)}.\n"
    if r.error:
        kind, text = r.error
        return _box("", _mono(lines + f"<span style='color:{RED}'>ERROR: {_esc(text)}</span>") + f"<div>{_explain(kind, text)}</div>", RED)
    if r.count is None:
        return _box("", _mono(lines + "(no answer)"), AMBER)
    if r.count == 0:
        return _box("", _mono(lines + "<b>false.</b>"), SOFT)
    more = r.count > max_shown
    text = " ;\n".join(_pretty(s) for s in r.sols) + (" ;\n… (more answers)" if more else ".")
    return _box("", _mono(lines + f"<b>{_esc(text)}</b>"), GREEN)


def _pretty(sol):
    """['P'=ai,'Q'=x] as the prompt writes it: P = ai, Q = x"""
    inner = sol.strip()
    if inner in ("[]", ""):
        return "true"
    inner = inner[1:-1]
    parts, depth, cur = [], 0, ""
    for ch in inner:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    parts.append(cur)
    out = []
    for p in parts:
        name, _, value = p.partition("=")
        out.append(f"{name.strip().strip(chr(39))} = {value.strip()}")
    return ",\n".join(out)


_CHECKS = {}          # file name -> its check, filled below


def _prolog_cell(line, cell):
    """%%prolog name.pl   saves the cell as name.pl, loads it in SWI-Prolog, answers its ?- questions and checks it."""
    name = (line.split() or ["scratch.pl"])[0]
    if not name.endswith(".pl"):
        name += ".pl"
    program, questions = _split_cell(cell)
    path = _Path(name)
    path.write_text(program, encoding="utf-8")
    if _SWIPL is None:
        print("SWI-Prolog is not installed: run the first code cell and read what it says.")
        return
    results = _prolog([path], [f"ask({_q(q)}, 12)" for q in questions])
    load, answers = results[0], results[1:]
    if any(k == "error" for k, _ in load.msgs):
        questions = []                           # fix the file first: the answers of a half-loaded file only confuse
    parts = []
    for kind, text in load.msgs:
        text = text.replace(str(path.resolve().as_posix()), name).replace(str(path.resolve()), name)
        text = _re.sub(r"\S*[/\\]" + _re.escape(name), name, text)
        colour = RED if kind == "error" else AMBER
        hint = ""
        if "Singleton variables" in text:
            hint = "<br>A variable that occurs only once in a clause is usually a typing mistake. If you mean it, write <code>_</code> instead."
        elif "not together" in text:
            hint = "<br>Keep all clauses of one predicate together, one after the other."
        elif "Syntax error" in text:
            hint = "<br>Does every clause end with a full stop? Do constants begin with a small letter and variables with a capital?"
        parts.append(_box(f"{'Error' if kind == 'error' else 'Warning'} while loading {_esc(name)}: ", _esc(text) + hint, colour))
    if not load.msgs:
        parts.append(f"<div style='font:13px system-ui;color:{SOFT};margin:2px 0'>Saved and loaded <b>{_esc(name)}</b>"
                     f"{' · ' + _n(len(questions), 'question') if questions else ''}</div>")
    for q, r in zip(questions, answers):
        parts.append(_show_answers(q, r, 12))
    _show_html("".join(parts), "\n".join(_strip(p) for p in parts))
    check = _CHECKS.get(name)
    if check:
        check(path)


try:
    from IPython import get_ipython as _get_ipython
    if _get_ipython() is not None:
        _get_ipython().register_magic_function(_prolog_cell, "cell", "prolog")
except ImportError:
    pass


# ------------------------------------------------------------------ the animation of a proof: the goal tree, port by port
_PORT = {"call": ("CALL", "#1f63ad"), "exit": ("EXIT", GREEN), "fail": ("FAIL", RED), "redo": ("REDO", AMBER), "try": ("TRY", "#1f63ad")}


def _rename(events):
    """Prolog writes fresh variables as _123 or _G123. Name them _A, _B, ... in the order they appear."""
    names = {}

    def sub(m):
        if m.group(0) not in names:
            k = len(names)
            names[m.group(0)] = "_" + (chr(65 + k) if k < 26 else f"V{k}")
        return names[m.group(0)]
    pat = _re.compile(r"(?<![A-Za-z0-9_'])_G?\d+\b")
    for e in events:
        e["goal"] = pat.sub(sub, e["goal"])
        e["extra"] = pat.sub(sub, e["extra"])
    return events


def _clause_text(extra):
    """'2-(needs(a,b):-requires(a,_A),needs(_A,b))' -> (2, 'needs(a,b) :- requires(a,_A), needs(_A,b)')"""
    m = _re.match(r"(\d+)-\((.*)\)$", extra)
    if not m:
        return None, extra
    n, body = int(m.group(1)), m.group(2)
    head, sep, rest = body.partition(":-")
    if rest.strip() == "true":
        return n, head.strip()
    return n, f"{head.strip()} :- {rest.strip()}"


def _proof_frames(events, question, result):
    nodes, order = {}, []
    frames = [{"html": "", "info": f"<code>?- {_esc(question)}.</code> Press <b>Play</b>: Prolog proves the question goal by goal, "
                                    "from left to right, and tries the clauses from top to bottom."}]
    for k, e in enumerate(events):
        nid = e["id"]
        if e["port"] == "call":
            depth = nodes[e["parent"]]["depth"] + 1 if e["parent"] in nodes else 0
            nodes[nid] = {"goal": e["goal"], "state": "call", "depth": depth, "clause": "", "builtin": e["extra"] == "builtin"}
            order.append(nid)
            info = (f"<b>CALL</b> <code>{_esc(e['goal'])}</code>: " +
                    ("a built-in predicate, Prolog runs it directly." if e["extra"] == "builtin" else
                     "look for a clause whose head unifies with this goal."))
        elif e["port"] == "try":
            n, text = _clause_text(e["extra"])
            nodes[nid]["clause"] = f"clause {n}: {text}."
            nodes[nid]["state"] = "call"
            fact = ":-" not in text
            info = (f"<b>Unify</b> with clause {n}, θ applied: <code>{_esc(text)}.</code> " +
                    ("A fact: the goal is proved at once." if fact else "Its body becomes the new goals, left to right."))
        elif e["port"] == "exit":
            nodes[nid].update(goal=e["goal"], state="exit")
            info = f"<b>EXIT</b> <code>{_esc(e['goal'])}</code> is proved."
        elif e["port"] == "fail":
            nodes[nid]["state"] = "fail"
            if e["goal"].startswith("\\+"):
                info = f"<b>FAIL</b> <code>{_esc(e['goal'])}</code>: the goal inside <i>can</i> be proved, so \\+ fails."
            else:
                info = f"<b>FAIL</b> <code>{_esc(e['goal'])}</code>: no (more) clauses match. Prolog backtracks to the last choice."
        else:
            nodes[nid]["state"] = "redo"
            info = f"<b>REDO</b> <code>{_esc(e['goal'])}</code>: backtracking, look for another way to prove it."
        if e["port"] == "exit" and e["goal"].startswith("\\+"):
            info = f"<b>EXIT</b> <code>{_esc(e['goal'])}</code>: the goal inside cannot be proved, so \\+ succeeds (negation as failure)."
        rows = []
        for i in order:
            nd = nodes[i]
            label, colour = _PORT[nd["state"]]
            icon = {"exit": "✓", "fail": "✗", "redo": "↺", "call": "…"}[nd["state"]]
            now = i == nid
            clause = (f"<span style='color:{SOFT};font-size:12px;margin-left:10px'>{_esc(nd['clause'])}</span>"
                      if nd["clause"] else "")
            rows.append(f"<div style='padding:2px 6px;margin-left:{22 * nd['depth']}px;border-left:3px solid {colour};"
                        f"background:{'#dbe8f7' if now else 'transparent'};font:13px/1.5 ui-monospace,Consolas,monospace'>"
                        f"<b style='color:{colour}'>{icon}</b> {_esc(nd['goal'])}{clause}</div>")
        frames.append({"html": "".join(rows), "info": f"Step {k + 1}: " + info})
    if result is not None:
        frames[-1]["info"] += (" <b>The answer is true.</b>" if result else " <b>Nothing is left to try: the answer is false.</b>")
    legend = (f"<b style='color:#1f63ad'>…</b> being proved · <b style='color:{GREEN}'>✓</b> EXIT, proved · "
              f"<b style='color:{RED}'>✗</b> FAIL · <b style='color:{AMBER}'>↺</b> REDO, backtracking · "
              "indented: a goal of the body of the clause above")
    return frames, legend


def _animate_proof(path, question, max_steps=400):
    r = _prolog([path], [f"trace({_q(question)}, {max_steps})"])[1]
    events = _rename(r.events)
    if not events:
        return
    if r.error and r.error[0] == "steps":
        note = f" (the first {max_steps} steps)"
    else:
        note = ""
    frames, legend = _proof_frames(events, question, r.res if not r.error else None)
    if r.error and r.error[0] != "steps":
        frames[-1]["info"] += f" <b style='color:{RED}'>Stopped: {_explain(*r.error)}</b>"
    _player({"view": "frames", "title": f"?- {question}.   What Prolog did with your program{note}", "frames": frames,
             "legend": legend, "speed": "slow"})


# ------------------------------------------------------------------ the model answers, as Prolog text, one section per part
import base64 as _b64, zlib as _zlib
_REF_SOURCE = _zlib.decompress(_b64.b64decode("eNp9VFFr2zAQfvevuJeAsirZ9lroQxkphVEwSzGBNATZOqfabDmT5ISM/PidZDuR21I/iPjTd9/dfXfOBO6iBwxWKCyOwMShdRZuZ1Ap7Ti0Wrk5RM8E3CtCx9oLa0GVgRpe0ILQMjB8YERLajQ79LoB45T8oPA4j3SPCLU4QUck1Td5BuEuEBQh+71pDigTifuqOXnxEMzh5QZKg/gP51ftnkTCo0RetuNCIbRuHOQIvW4yGRtWNK3xPY4M04jSsh8c0qmvwODfVhnskZF1Q6O5N72g4xYESCIXbgirUbvPFJ+mHLrrp6v8hCgFVaYOV9lID5pyDCRJraxVeseWHC5poqzBwDBP6SmU550VohKmHhvxu6E1YPe9XuIrOwijRF5R7Zmd8gCRtbItHAEc7nvtAVtvOGw5fJ9/I/QCZufMbnryIFxjnaNh2WxFF1Tve5P9qhxE1SKsvAEZKB0w6krtdLChLydnGYdVlyB7qzWBlGVwRyJnUGEVDYXa6Ue9/KJl7btM/X6mGXwJILWIuqV9E041eivsH0b5FhzWbpY+cyhn6cPmM9NKpaWoKl8oG1rn4K+psRcaxyqM7OIKmbiY0uWjkhJ1L2LbetvNaL2aufNiM9xzWLqPOOWYUw69Pfvmlg6+AqPzJtyMLNONqUWlLHb8h8AvYz45ck31UzdHHSUK6xiNkZh+hP5nCAD6OA0gHadonAPlNchcXRwZmJKBXQgb0j1S8fRPglpeCul2KtpnekttZBH15lhqfa3z5D/4IonN")).decode()
_REF = {}
for _m in _re.finditer(r"^% =+ (\w+) =+\n(.*?)(?=^% =+ \w+ =+\n|\Z)", _REF_SOURCE, _re.S | _re.M):
    _REF[_m.group(1)] = _m.group(2).strip() + "\n"


def _with_reference(path, part):
    """The student's file with the student's own rules replaced by the model rules, to compute the right answers."""
    given = path.read_text(encoding="utf-8").split(_YOURS)[0]
    ref = _WORK / f"reference_{path.name}"
    ref.write_text(given + "\n" + _REF[part], encoding="utf-8")
    return ref


_YOURS = "% ---- your rules"


def _compare(path, part, questions, templates, setup=()):
    """Run the questions on the student's file and on the model; returns pairs (student result, model result)."""
    cmds = list(setup) + [f"rows({_q(q)}, {_q(t)})" for q, t in zip(questions, templates)]
    mine = _prolog([path], cmds)[1 + len(setup):]
    model = _prolog([_with_reference(path, part)], cmds)[1 + len(setup):]
    return list(zip(mine, model))


def _first_problem(report, path):
    """Errors while loading the file stop the check; warnings are only shown."""
    load = _prolog([path], [])[0]
    errors = [t for k, t in load.msgs if k == "error"]
    if errors:
        where = _re.sub(r"^\S*/", "", errors[0])
        report.fail(f"Your file has an error, so it was not fully loaded: {_esc(where[:200])}. Fix it first (see above).")
        return True
    return False


def _missing_rules(report, path, names):
    text = path.read_text(encoding="utf-8").split(_YOURS, 1)
    mine = text[1].split("\n", 1)[1] if len(text) > 1 and "\n" in text[1] else ""
    code_lines = [l for l in mine.splitlines() if l.strip() and not l.strip().startswith("%")]
    if not code_lines:
        report.missing(f"Write the rules for {', '.join(f'<code>{n}</code>' for n in names)} below the line "
                       f"<code>{_YOURS} ...</code>, then run the cell again.")
        return True
    return False


# ------------------------------------------------------------------ Part 1: Horn clauses and backward chaining
_P1_FACTS = ["lint", "unit", "review"]


def _p1_scenarios():
    """(what is changed, the commands that change it)"""
    return [("as given", []),
            ("with the fact freeze added", ["goal('assertz(freeze)')"]),
            ("without the fact review", ["goal('retract(review)')"]),
            ("without the fact unit", ["goal('retract(unit)')"])]


def check_release(path="release.pl"):
    """Asks your release rules four questions in four situations, then animates the proof of ?- deploy."""
    path = _Path(path)
    report = _Report("Part 1: the release rules")
    if _missing_rules(report, path, ["tests", "merge", "deploy"]) or _first_problem(report, path):
        return report.show()
    goals = ["tests", "merge", "deploy"]
    for situation, setup in _p1_scenarios():
        pairs = _compare(path, "release", [f"{g}, X = yes" for g in goals], ["X"] * 3, setup)
        for g, (mine, model) in zip(goals, pairs):
            if mine.error:
                report.fail(f"{situation}: <code>?- {g}.</code> gave an error. {_explain(*mine.error)}")
                return report.show()
            got, want = bool(mine.rows), bool(model.rows)
            if got != want:
                why = {("tests", True): "tests needs both lint and unit.",
                       ("merge", True): "merge needs tests <b>and</b> review: two goals in the body, joined by a comma.",
                       ("deploy", True): "deploy needs merge and <b>no</b> freeze: write <code>\\+ freeze</code>.",
                       }.get((g, got), f"{g} should follow from the other facts. Is the head of the rule spelt <code>{g}</code>?")
                if g == "deploy" and got and situation.startswith("with the fact freeze"):
                    why = "With freeze in the KB, deploy must fail. Did you write <code>\\+ freeze</code> in the body?"
                if got and setup and g != "deploy" and "retract" in setup[0]:
                    why = f"Is <code>{g}</code> written as a fact? It must be a rule: it holds only when its conditions hold."
                report.fail(f"{situation}: Prolog answers <b>{'true' if got else 'false'}</b> to <code>?- {g}.</code>, "
                            f"but it should be <b>{'true' if want else 'false'}</b>. {why}")
                return report.show()
        report.ok(f"{situation}: " + ", ".join(f"{g} {'✓' if bool(m.rows) else '✗'}" for g, (m, _) in zip(goals, pairs)))
    report.show()
    _animate_proof(path, "deploy")


_CHECKS["release.pl"] = check_release


# ------------------------------------------------------------------ Part 2: unification and recursion
def check_courses(path="courses.pl"):
    """Asks needs/2 and missing/3 eight questions, then animates the proof of ?- needs(neural_networks, calculus)."""
    path = _Path(path)
    report = _Report("Part 2: needs and missing")
    if _missing_rules(report, path, ["needs", "missing"]) or _first_problem(report, path):
        return report.show()
    tests = [("needs(programming_2, P)", "P", "needs"), ("needs(ai, P)", "P", "needs"),
             ("needs(neural_networks, calculus)", "yes", "needs"), ("needs(C, discrete_math)", "C", "needs"),
             ("needs(calculus, P)", "P", "needs"), ("needs(ai, ai)", "yes", "needs"),
             ("missing(bibek, ai, P)", "P", "missing"), ("missing(asha, neural_networks, P)", "P", "missing")]
    qs = [q if t != "yes" else f"{q}, Y = yes" for q, t, _ in tests]
    pairs = _compare(path, "courses", qs, [t if t != "yes" else "Y" for q, t, _ in tests])
    for (q, t, name), (mine, model) in zip(tests, pairs):
        if mine.error:
            kind, text = mine.error
            report.fail(f"<code>?- {_esc(q)}.</code> {_explain(kind, text)}")
            if kind in ("stack", "timeout"):
                report.info("Prolog proves the goals of a body from left to right. In <code>needs(C, P) :- needs(M, P), requires(C, M).</code> "
                            "the first goal is the same question again, so Prolog never gets to requires. Swap them.")
            return report.show()
        got, want = sorted(set(mine.rows)), sorted(set(model.rows))
        if t == "yes":
            got_s, want_s = ("true" if mine.rows else "false"), ("true" if model.rows else "false")
        else:
            got_s, want_s = ", ".join(got) or "false", ", ".join(want) or "false"
        if got != want:
            lost = [x for x in want if x not in got]
            extra = [x for x in got if x not in want]
            if name == "needs":
                why = ("Only the direct requirements? Add the recursive clause: C needs P if C requires M and M needs P."
                       if lost and not extra else "A course should not need itself or courses that are not below it.")
            else:
                why = (f"{_esc(', '.join(extra))} {'is' if len(extra) == 1 else 'are'} already passed: use <code>\\+ passed(S, P)</code>."
                       if extra else "Use needs/2, not requires/2: also the requirements of the requirements count.")
            report.fail(f"<code>?- {_esc(q)}.</code> Your answers: <b>{_esc(got_s)}</b>. Right: <b>{_esc(want_s)}</b>. {why}")
            return report.show()
        dup = len(mine.rows) - len(set(mine.rows))
        report.ok(f"<code>?- {_esc(q)}.</code> → {_esc(got_s)}" + (f" <span style='color:{SOFT}'>({dup} found twice)</span>" if dup else ""))
    report.show()
    _animate_proof(path, "needs(neural_networks, calculus)")


_CHECKS["courses.pl"] = check_courses


# ------------------------------------------------------------------ Part 3: a Bayesian network in Prolog
_VARS = ["burglary", "earthquake", "alarm", "john_calls", "mary_calls"]


def _floats(text):
    num = r"(?:(?<![\w)\]])-)?(?:\d+\.\d+(?:[eE][-+]?\d+)?|\d+[eE][-+]?\d+)"     # t-0.28 is a pair, not -0.28
    return [float(x) for x in _re.findall(num, text)]


def _assignment(values):
    return "[" + ",".join(f"{v}-{x}" for v, x in zip(_VARS, values)) + "]"


def check_bayes(path="alarm.pl"):
    """Checks joint/2 on two assignments and enumeration_ask/3 on three questions; animates the sum of the first one."""
    path = _Path(path)
    report = _Report("Part 3: joint and enumeration_ask")
    if _missing_rules(report, path, ["joint", "enumeration_ask"]) or _first_problem(report, path):
        return report.show()
    joint_tests = [["f", "f", "t", "t", "t"], ["t", "f", "t", "f", "t"]]
    pairs = _compare(path, "alarm", [f"joint({_assignment(a)}, P)" for a in joint_tests], ["P"] * 2)
    for a, (mine, model) in zip(joint_tests, pairs):
        text = ", ".join(("" if x == "t" else "¬") + v for v, x in zip(_VARS, a))
        if mine.error:
            report.fail(f"joint for P({text}): {_explain(*mine.error)}")
            return report.show()
        want = _floats(model.rows[0])[0]
        got = _floats(mine.rows[0]) if mine.rows else []
        if not got or abs(got[0] - want) > 1e-12:
            report.fail(f"P({text}) should be {want:.8f}, your joint/2 gave {_esc(mine.rows[0] if mine.rows else 'false')}. "
                        "Multiply <code>prob(V, X, A, PV)</code> for <b>every</b> variable V of <code>variables/1</code>, "
                        "with X its value in the assignment A.")
            return report.show()
        report.ok(f"P({text}) = {got[0]:.8f}")
    tests = [("burglary", "[john_calls-t, mary_calls-t]"), ("alarm", "[earthquake-t]"),
             ("earthquake", "[burglary-t, alarm-t]")]
    shown = None
    for X, e in tests:
        q = f"enumeration_ask({X}, {e}, D)"
        mine = _prolog([path], ["spy(joint/2)", f"rows({_q(q)}, 'D')"])[2]
        model = _prolog([_with_reference(path, "alarm")], [f"rows({_q(q)}, 'D')"])[1]
        terms = [s for s in mine.spied]
        if shown is None:
            shown = (X, e, terms, mine.rows[0] if mine.rows else "")
        if mine.error:
            report.fail(f"<code>?- {_esc(q)}.</code> {_explain(*mine.error)}")
            return report.show()
        want = _floats(model.rows[0])
        if not mine.rows:
            report.fail(f"<code>?- {_esc(q)}.</code> answered false. It should give D = {_esc(model.rows[0])}.")
            return report.show()
        row = mine.rows[0]
        got = _floats(row)
        if not _re.match(r"^\[t-.*,f-.*\]$", row.replace(" ", "")) or len(got) != 2:
            report.fail(f"<code>?- {_esc(q)}.</code> gave D = {_esc(row)}. Return the list <code>[t-PTrue, f-PFalse]</code>.")
            return report.show()
        if abs(got[0] - want[0]) > 1e-6:
            if abs(sum(got) - 1) > 1e-6:
                why = f"Your two numbers add up to {sum(got):.6f}, not 1: normalise, divide both by their sum."
            elif len(terms) < 2 ** (len(_VARS) - e.count("-")):
                why = "Sum the joint over <b>all</b> assignments of the hidden variables, once for X = t and once for X = f."
            else:
                why = "Each assignment must contain the evidence, the value of X and one assignment of the hidden variables."
            report.fail(f"<code>?- {_esc(q)}.</code> P({X} = t) is {got[0]:.4f} in your answer, but it is {want[0]:.4f}. {why}")
            shown = (X, e, terms, row)
            break
        report.ok(f"P({X} | {_esc(e[1:-1])}) = {got[0]:.4f}, from {_n(len(terms), 'call')} of your joint/2")
    report.show()
    if shown and shown[2]:
        X, e, terms, row = shown
        _animate_sum(X, e, terms)


def _animate_sum(X, e, terms):
    evidence = dict(p.split("-") for p in e.strip("[]").replace(" ", "").split(",") if p)
    hidden = [v for v in _VARS if v != X and v not in evidence]
    cols = "".join(f"<th>{h}</th>" for h in hidden)
    parsed = []
    for t in terms:
        m = _re.match(r"joint\(\[(.*)\],(.*)\)$", t.replace(" ", ""))
        if not m:
            continue
        a = dict(p.split("-", 1) for p in m.group(1).split(","))
        p = _floats(m.group(2))
        parsed.append((a, p[0] if p else 0.0))
    frames = []
    for k in range(len(parsed) + 2):
        sums, rows = {"t": 0.0, "f": 0.0}, []
        for i, (a, p) in enumerate(parsed[:k]):
            x = a.get(X, "?")
            if x in sums:
                sums[x] += p
            rows.append(f"<tr class='{'now' if i == k - 1 else ''}'><td><b>{x}</b></td>" +
                        "".join(f"<td>{a.get(h, '?')}</td>" for h in hidden) + f"<td>{p:.6f}</td></tr>")
        html = f"<table class='c3t'><tr><th>{X}</th>{cols}<th>P from your joint/2</th></tr>{''.join(rows)}</table>"
        html += f"<p>Σ for {X} = t: <b>{sums['t']:.6f}</b> · Σ for {X} = f: <b>{sums['f']:.6f}</b></p>"
        if k == len(parsed) + 1 and sums["t"] + sums["f"] > 0:
            tot = sums["t"] + sums["f"]
            html += f"<p>α = 1 / {tot:.6f} → P({X} = t | e) = <b>{sums['t'] / tot:.4f}</b>, P({X} = f | e) = <b>{sums['f'] / tot:.4f}</b></p>"
            info = "Normalise: divide both sums by their total."
        elif k == 0:
            info = "Press <b>Play</b>. Every row is one call of your joint/2: findall collected them by backtracking through assign/2."
        else:
            info = f"Call {min(k, len(parsed))} of {len(parsed)}"
        frames.append({"html": html, "info": info})
    _player({"view": "frames", "title": f"?- enumeration_ask({X}, {e}, D).   What your program summed", "frames": frames, "speed": "normal"})


_CHECKS["alarm.pl"] = check_bayes

_setup()

