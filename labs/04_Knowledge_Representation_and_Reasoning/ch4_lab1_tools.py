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


# ------------------------------------------------------------------ propositional logic: sentences as Python tuples
import itertools
import re

_OPS = {"not": "¬", "and": " ∧ ", "or": " ∨ ", "implies": " ⇒ ", "iff": " ⇔ "}


def expr(text):
    """Read a sentence: expr("(A & B) => ~C"). Operators: ~ not, & and, | or, => implies, <=> iff.

    The result is a tuple: ("implies", ("and", "A", "B"), ("not", "C")). A symbol is a string."""
    tokens = re.findall(r"<=>|=>|[~&|()]|[A-Za-z_][A-Za-z_0-9]*", text)
    pos = [0]

    def peek():
        return tokens[pos[0]] if pos[0] < len(tokens) else None

    def take(t=None):
        tok = peek()
        if t and tok != t:
            raise SyntaxError(f"expected {t} in {text!r}")
        pos[0] += 1
        return tok

    def iff():
        left = implies()
        while peek() == "<=>":
            take()
            left = ("iff", left, implies())
        return left

    def implies():
        left = disj()
        if peek() == "=>":
            take()
            return ("implies", left, implies())
        return left

    def disj():
        parts = [conj()]
        while peek() == "|":
            take()
            parts.append(conj())
        return parts[0] if len(parts) == 1 else ("or", *parts)

    def conj():
        parts = [unary()]
        while peek() == "&":
            take()
            parts.append(unary())
        return parts[0] if len(parts) == 1 else ("and", *parts)

    def unary():
        if peek() == "~":
            take()
            return ("not", unary())
        if peek() == "(":
            take()
            inside = iff()
            take(")")
            return inside
        tok = take()
        if tok is None or not re.match(r"[A-Za-z_]", tok):
            raise SyntaxError(f"a symbol is missing in {text!r}")
        return tok

    out = iff()
    if peek() is not None:
        raise SyntaxError(f"unexpected {peek()!r} in {text!r}")
    return out


def conjoin(*sentences):
    """One sentence that says all of them: the KB."""
    return sentences[0] if len(sentences) == 1 else ("and", *sentences)


def symbols_in(*sentences):
    """The symbols in these sentences, sorted: symbols_in(kb, alpha)."""
    out = set()

    def walk(s):
        if isinstance(s, str):
            out.add(s)
        else:
            for a in s[1:]:
                walk(a)
    for s in sentences:
        walk(s)
    return sorted(out)


def show(sentence):
    """The sentence in the usual notation."""
    if isinstance(sentence, str):
        return sentence
    op, *args = sentence
    if op == "not":
        inner = show(args[0])
        return "¬" + (inner if isinstance(args[0], str) or args[0][0] == "not" else f"({inner})")
    return _OPS[op].join(show(a) if isinstance(a, str) or a[0] == "not" else f"({show(a)})" for a in args)


def negate(literal):
    """'P' -> '~P' and '~P' -> 'P'."""
    return literal[1:] if literal.startswith("~") else "~" + literal


def clause(text):
    """A clause from text: clause("~A | B") -> frozenset({'~A', 'B'})."""
    return frozenset(t.replace(" ", "") for t in text.split("|") if t.strip()) if text.strip() else frozenset()


def show_clause(c):
    return "□ (empty clause)" if not c else " ∨ ".join(l.replace("~", "¬") for l in sorted(c, key=lambda l: (l.lstrip("~"), l)))


def to_cnf(sentence):
    """The clauses (a set of frozensets of literals) of a sentence."""
    def elim(s):
        if isinstance(s, str):
            return s
        op, *a = s
        a = [elim(x) for x in a]
        if op == "implies":
            return ("or", ("not", a[0]), a[1])
        if op == "iff":
            return ("and", ("or", ("not", a[0]), a[1]), ("or", a[0], ("not", a[1])))
        return (op, *a)

    def nnf(s, neg=False):
        if isinstance(s, str):
            return ("not", s) if neg else s
        op, *a = s
        if op == "not":
            return nnf(a[0], not neg)
        if op in ("and", "or"):
            op2 = {"and": "or", "or": "and"}[op] if neg else op
            return (op2, *[nnf(x, neg) for x in a])
        raise ValueError(op)

    def clauses(s):
        if isinstance(s, str):
            return {frozenset([s])}
        op, *a = s
        if op == "not":
            return {frozenset(["~" + a[0]])}
        if op == "and":
            return set().union(*[clauses(x) for x in a])
        out = {frozenset()}
        for x in a:
            out = {c | d for c in out for d in clauses(x)}
        return out
    return {c for c in clauses(nnf(elim(sentence))) if not any(negate(l) in c for l in c)}


# ------------------------------------------------------------------ the knowledge bases of the lab
_RULES = ["Lint & Unit => Tests", "Tests & Review => Merge", "Merge & ~Freeze => Deploy"]
KB_FACTS = {"release": ["Lint", "Unit", "Review"], "frozen": ["Lint", "Unit", "Review", "Freeze"]}


def release_kb(name="release"):
    """The KB of the release pipeline: the three rules and the facts of this situation, as one sentence."""
    return conjoin(*[expr(r) for r in _RULES], *KB_FACTS[name])


import base64 as _b64, zlib as _zlib
_REF_SOURCE = _zlib.decompress(_b64.b64decode("eNqlVk1v4zYQvftXTL0Xyqu6SY9CjUWLtkDRyx6KIoBhGLRMx0woUiUpf6zj/94ZkvqwstmgaC6RxeHjzHtvOJJVbawH6YX1xig3mUy2Yge1WnvbCOaE9kKXIofKbIXKigng33Q6/cNBuwYUCVLHkE/xH1S8diAOwp7BnauNUeAN/EWRxsLvXDkxR5gAJ3cgndTOc0QbHOm8zQr4+t8H4Al30r6ywjc2ZbFsUVZh2dQ5zLh9dLDo0m6PNjUsFjDVxk+LMRa+7Kig7cu7VcvEaDvX29fbuVKs295uhB0SwIkvQhzjGPsVGH3+rzCyqpUUbvoWfUMidyQGGK3OcNwLDX4voLaikvhWuqgulhfel0aXqnHS6LhtnCr7BmMZKX+zdv8Wm3K3e03DG7C04VuollMhf3PViN+sNZbtpo1+1uao8TRhucesLqa+TrPkfe/XaBEulWPPmxxFrPe8N/6fv0BajSuUdXpwXSdE38dGwJ/HvSz3gDtTSOf86ODgyvi0lnpwaIghnQ+UvSOorlHntTXbpvRsSU2Vx5bCyq2oBfcLJTRLmFlqog8pLWuOYHZBTkzG78HzjeqVjFkvYCsR/IusW5g8ZZFlXajsLwpKOulBXrmxAdVye4GMlA25v29UjvZrsHmtOHH0tyiIUh+qjwr0lkzARE1S1Qpn1EGwUuZQPvV6/qwUlIo3Dvn1e+7xjErAzpoKShlqKZ9gc4aSLielpH7EVqFGoAwqsgJSWnNpiVNF8mASncDpVO1J4+WqEzQFkqKlLIaEavHIvWApIAsRT2PWWtA5r2uhtwzT/SK0E55hffA9XNL2awYvwLAAfDUCvmZJyERVD9qPgPCu8djtLFGUwz8Neqin71cTeBMkBcMrWXjiIUVnqVVCQFtyAPgEn63BQCTWil3jOR3SsdbqQZe1Zx3YC1z6QpepnpjPKrv2PsFUWg+G1YCpxTHhxbKxJ5UIBunJJRmDUK1Lglbx+bb5UP6N1CFrh5S6PsscfsxWHeLt/oD/lpZ47sijN4Fojb74YIt+a/GqVYhwUdX+nLgsQvNobzm1NWY9GbfXsGOG74m3l0hcf2B269gj/LRoRSve62KUZU9dhNsK/IGjBo3w5q3QLbSewFxwZ/Lok5HarxFhwzcSDXZmG42XgXPyUVNv9j79zE73Oczn8xxOGmdGmnLhCiXH4rpEg9XcUn3sQdK4wuuSZjhefFbSHdn3NY4puJ/fDS5oS5Js9LyLHdgKZgtaqhkuDtNb4u/VTb7DjqxTkUI3Fc0pVG3N3XMo8SHHy1xu6TtmWOMDltC9R1xUnfSGS/B5LD/QGp6vBbimCkwEImPB9HMvt4jR153TW/ocshVHt/cDLAViyxwiD2MWyCAH+G4BD6EnD6Erw4SMWa7aa7JRHmEu147SE4WxwXAbzA5vPKcZdZck+H9zMhaRjWZTrwrlNZu1GSP5BZzwe3LWTcgI0A/I6w1QTPbj4n23Dr54iI/laUVGpe1hJQ45NB78ACyFUFEr+NjuiNVlt/2WRBt663IqEtwM7RnozvEh3ioINEf+Ksewkn8BsaOvVg==")).decode()
_REF = {"symbols_in": symbols_in, "negate": negate}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: truth tables
_PL_TESTS = [("A & B", {"A": True, "B": False}), ("A | B", {"A": False, "B": True}), ("~A", {"A": True}),
             ("A => B", {"A": False, "B": False}), ("A => B", {"A": True, "B": False}), ("A <=> B", {"A": False, "B": False}),
             ("A <=> B", {"A": True, "B": False}), ("A & B & C", {"A": True, "B": True, "C": True}),
             ("(A | B) & ~(C => A)", {"A": False, "B": True, "C": True}), ("~~A", {"A": False})]


@_quiet
def check_pl_true(pl_true):
    report = _Report("pl_true")
    for text, model in _PL_TESTS:
        s = expr(text)
        ok, got = _run(report, lambda: pl_true(s, model))
        if not ok:
            return report.show()
        want = _REF["pl_true"](s, model)
        if got is not want and got != want:
            where = ", ".join(f"{k} = {v}" for k, v in model.items())
            hint = {"implies": "A ⇒ B is false only when A is true and B is false.",
                    "iff": "A ⇔ B is true when both have the same value.",
                    "and": "With more than two parts, all of them must be true: use all(...) over args.",
                    "or": "With more than two parts, one true part is enough: any(...) over args.",
                    "not": "Look at the operator 'not'."}.get(s[0] if isinstance(s, tuple) else "", "")
            report.fail(f"<code>{_esc(show(s))}</code> with {where}: you returned {_esc(got)}, but it is {want}. {hint}")
            return report.show()
    report.ok(f"All {len(_PL_TESTS)} sentences, also ⇒, ⇔ and three parts of ∧, have the right value.")
    report.show()


def _truth_table(kb, alpha, calls):
    """Frames: one row of the truth table after the other, in the order in which your code evaluated them."""
    symbols = symbols_in(kb, alpha)
    rows, order = {}, []
    for (sentence, model), value in calls:
        key = tuple(model.get(s) for s in symbols)
        if key not in rows:
            rows[key] = {}
            order.append(key)
        rows[key]["kb" if sentence == kb else "alpha" if sentence == alpha else "other"] = value
    head = "".join(f"<th>{s}</th>" for s in symbols) + f"<th>KB</th><th>α = {_esc(show(alpha))}</th>"
    tf = lambda v: "" if v is None else ("T" if v else "F")
    body, infos = [], ["Press <b>Play</b>: every row is one model, in the order your code tried them."]
    for key in order:
        r = rows[key]
        cls = "no" if r.get("kb") and r.get("alpha") is False else "yes" if r.get("kb") else "dim"
        body.append(f"<tr class='{cls}'>" + "".join(f"<td>{tf(v)}</td>" for v in key) +
                    f"<td><b>{tf(r.get('kb'))}</b></td><td><b>{tf(r.get('alpha'))}</b></td></tr>")
        infos.append(f"Model {len(infos)}: " + ", ".join(f"{s} = {tf(v)}" for s, v in zip(symbols, key)) +
                     (" · KB is true here" if r.get("kb") else " · KB is false here, α does not matter"))
    return {"pre": f"<table class='c3t'><tr>{head}</tr>", "rows": body, "mid": "</table>", "post": "", "infos": infos}


_ENTAIL_TESTS = [("release", "Merge"), ("release", "Deploy"), ("frozen", "Deploy"), ("frozen", "~Deploy"),
                 ("release", "Freeze"), ("frozen", "Tests & Review")]


@_quiet
def check_tt_entails(tt_entails):
    """Runs your tt_entails on six questions about the release pipeline and animates the truth table of the first."""
    report = _Report("Truth-table entailment")
    shown = None
    for name, query in _ENTAIL_TESTS:
        kb, alpha = release_kb(name), expr(query)
        calls = []
        original = _with_spy(tt_entails, "pl_true", calls)
        if original is None:
            report.missing("Write and run <code>pl_true</code> first: tt_entails calls it.")
            return report.show()
        try:
            ok, got = _run(report, lambda: tt_entails(kb, alpha))
        finally:
            _restore(tt_entails, "pl_true", original)
        if not ok:
            return report.show()
        want = _REF["tt_entails"](kb, alpha)
        top = [c for c in calls if c[0][0] in (kb, alpha)]
        if shown is None:
            shown = (kb, alpha, top)
        if not top:
            report.fail("Your tt_entails never called <code>pl_true(kb, model)</code> or <code>pl_true(alpha, model)</code>.")
            return report.show()
        if got != want:
            if want:
                report.fail(f"KB '{name}' and α = {_esc(show(alpha))}: you returned {got}, but α is true in every model in which KB is true. "
                            "Return False only for a model with KB true and α false. Did you look at all 2<sup>n</sup> models?")
            else:
                bad = next(m for m in (dict(zip(symbols_in(kb, alpha), v)) for v in itertools.product([True, False], repeat=len(symbols_in(kb, alpha))))
                           if _REF["pl_true"](kb, m) and not _REF["pl_true"](alpha, m))
                report.fail(f"KB '{name}' and α = {_esc(show(alpha))}: you returned {got}, but in the model " +
                            ", ".join(f"{k} = {'T' if v else 'F'}" for k, v in bad.items()) + " KB is true and α is false.")
            shown = (kb, alpha, top)
            break
        models = len({tuple(sorted(m.items())) for (s, m), _ in top})
        report.ok(f"KB '{name}' ⊨ {_esc(show(alpha))}? {got}. You looked at {models} of {2 ** len(symbols_in(kb, alpha))} models.")
    report.show()
    if shown:
        kb, alpha, calls = shown
        _player({"view": "frames", "title": f"Truth table: does KB entail {show(alpha)}? What your code did",
                 **_truth_table(kb, alpha, calls), "speed": "fast",
                 "legend": "Green row: KB true and α true · red row: KB true and α false (a counterexample) · grey: KB false"})


# ------------------------------------------------------------------ Part 2: resolution
_RES_KB = [clause("~Lint | ~Unit | Tests"), clause("~Tests | ~Review | Merge"), clause("Lint"), clause("Unit"), clause("Review")]


@_quiet
def check_resolve(resolve):
    report = _Report("resolve")
    tests = [("~A | B", "A", ["B"]), ("A | B", "~B | C", ["A | C"]), ("A | B", "C | D", []),
             ("A | ~B", "~A | B", ["~B | B", "A | ~A"]), ("~A", "A", [""])]
    for a, b, want in tests:
        ci, cj = clause(a), clause(b)
        ok, got = _run(report, lambda: resolve(ci, cj))
        if not ok:
            return report.show()
        try:
            got_set = {frozenset(c) for c in got}
        except TypeError:
            report.fail(f"resolve({show_clause(ci)}, {show_clause(cj)}) must return a list of clauses (frozensets). You returned {_esc(repr(got))}.")
            return report.show()
        want_set = {clause(w) for w in want}
        if got_set != want_set:
            report.fail(f"resolve({_esc(show_clause(ci))}, {_esc(show_clause(cj))}) gave " +
                        (", ".join(_esc(show_clause(c)) for c in got_set) or "nothing") + ", but it should give " +
                        (", ".join(_esc(show_clause(c)) for c in want_set) or "nothing") +
                        ". For every literal of ci whose negation is in cj: (ci without it) ∪ (cj without its negation).")
            return report.show()
    report.ok("Five pairs, also one without a resolvent, one with two, and ¬A with A giving the empty clause □.")
    report.show()


def _proof(log, start):
    """The derivation of □ that the search found: each clause with its two parents."""
    parent = {}
    for (ci, cj), out in log:
        for c in out:
            c = frozenset(c)
            if c not in parent and c not in start:
                parent[c] = (frozenset(ci), frozenset(cj))
    if frozenset() not in parent:
        return []
    steps, todo, seen = [], [frozenset()], set()
    while todo:
        c = todo.pop()
        if c in seen or c in start:
            continue
        seen.add(c)
        steps.append((c, parent[c]))
        todo += list(parent[c])
    return steps[::-1]


@_quiet
def check_resolution(pl_resolution):
    """Runs your resolution on five questions and animates the proof it found."""
    report = _Report("Resolution")
    shown = None
    for query in ["Merge", "Tests", "Deploy", "~Review", "~Merge"]:
        log = []
        original = _with_spy(pl_resolution, "resolve", log)
        if original is None:
            report.missing("Write and run <code>resolve</code> first: pl_resolution calls it.")
            return report.show()
        try:
            ok, got = _run(report, lambda: pl_resolution(set(_RES_KB), query))
        finally:
            _restore(pl_resolution, "resolve", original)
        if not ok:
            return report.show()
        want = _REF["pl_resolution"](set(_RES_KB), query)
        if not log:
            report.fail("Your pl_resolution never called <code>resolve(ci, cj)</code>.")
            return report.show()
        if got != want:
            if want:
                report.fail(f"KB ⊨ {query}? You returned {got}, but it is entailed. Did you add the clause ¬{query} "
                            "(<code>frozenset([negate(query)])</code>) and return True when resolve gives the empty clause?")
            else:
                report.fail(f"KB ⊨ {query}? You returned {got}, but it is not entailed. Return False when a round brings no new clause.")
            break
        derived = len({frozenset(c) for _, out in log for c in out})
        report.ok(f"KB ⊨ {_esc(query.replace('~', '¬'))}? {got}, after {len(log)} pairs and {derived} different resolvents.")
        if got and shown is None:
            shown = (query, log)
    report.show()
    if shown:
        query, log = shown
        start = set(_RES_KB) | {frozenset([negate(query)])}
        steps = _proof(log, start)
        names = {c: f"C{i + 1}" for i, c in enumerate(sorted(start, key=show_clause))}
        base = "".join(f"<tr><td>{names[c]}</td><td>{_esc(show_clause(c))}</td><td class='dim'>{'¬ query' if c == frozenset([negate(query)]) else 'KB'}</td></tr>"
                       for c in sorted(start, key=lambda c: names[c]))
        frames = []
        for k in range(len(steps) + 1):
            rows = []
            for i, (c, (a, b)) in enumerate(steps[:k]):
                names.setdefault(c, f"R{i + 1}")
                cls = "now" if i == k - 1 else ("yes" if not c else "")
                rows.append(f"<tr class='{cls}'><td>{names[c]}</td><td><b>{_esc(show_clause(c))}</b></td><td>from {names.get(a, '?')} and {names.get(b, '?')}</td></tr>")
            info = (f"Start: the KB and the negated query ¬{query}. Your search tried {len(log)} pairs; here is the proof it found." if k == 0 else
                    f"Resolve {names.get(steps[k - 1][1][0])} and {names.get(steps[k - 1][1][1])}" +
                    (": the <b>empty clause</b>. KB ∧ ¬query is impossible, so KB ⊨ " + query + "." if not steps[k - 1][0] else "."))
            frames.append({"html": f"<table class='c3t'><tr><th>name</th><th>clause</th><th>where from</th></tr>{base}{''.join(rows)}</table>", "info": info})
        _player({"view": "frames", "title": f"Resolution proof of {query}: what your code found", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 3: a Bayesian network
class BayesNet:
    """The burglar alarm network of the lecture.

    bn.variables                  ['Burglary', 'Earthquake', 'Alarm', 'JohnCalls', 'MaryCalls'], parents before children
    bn.parents(var)               the parents of var
    bn.p(var, value, assignment)  P(var = value | the values of its parents in assignment)
    """
    _CPT = {"Burglary": ((), {(): 0.001}), "Earthquake": ((), {(): 0.002}),
            "Alarm": (("Burglary", "Earthquake"), {(True, True): 0.95, (True, False): 0.94, (False, True): 0.29, (False, False): 0.001}),
            "JohnCalls": (("Alarm",), {(True,): 0.90, (False,): 0.05}),
            "MaryCalls": (("Alarm",), {(True,): 0.70, (False,): 0.01})}

    def __init__(self):
        self.variables = list(self._CPT)
        self._budget = _Budget(100_000)

    def parents(self, var):
        return list(self._CPT[var][0])

    def p(self, var, value, assignment):
        self._budget.tick()
        parents, table = self._CPT[var]
        p_true = table[tuple(assignment[q] for q in parents)]
        return p_true if value else 1 - p_true


def network():
    """Show the network and its tables."""
    bn = BayesNet()
    rows = []
    for v in bn.variables:
        parents, table = bn._CPT[v]
        cells = "".join(f"<tr><td>{', '.join(('' if b else '¬') + p[0] for p, b in zip(parents, k)) or '—'}</td><td>{t}</td></tr>" for k, t in table.items())
        rows.append(f"<div style='display:inline-block;vertical-align:top;margin:0 14px 10px 0'><b>{v}</b>"
                    f"<table class='c3t'><tr><th>parents</th><th>P({v} = true)</th></tr>{cells}</table></div>")
    graph = ("<svg width='420' height='190' style='font:13px system-ui'>" +
             "".join(f"<line x1='{a[0]}' y1='{a[1]}' x2='{b[0]}' y2='{b[1]}' stroke='#9fb3c4' stroke-width='2'/>" for a, b in
                     [((90, 30), (210, 95)), ((330, 30), (210, 95)), ((210, 95), (100, 160)), ((210, 95), (320, 160))]) +
             "".join(f"<rect x='{x - 55}' y='{y - 15}' width='110' height='30' rx='14' fill='#fff' stroke='#21374e'/><text x='{x}' y='{y + 5}' text-anchor='middle'>{t}</text>"
                     for x, y, t in [(90, 30, "Burglary"), (330, 30, "Earthquake"), (210, 95, "Alarm"), (100, 160, "JohnCalls"), (320, 160, "MaryCalls")]) + "</svg>")
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'>{graph}<br>{''.join(rows)}</div></div>", "the burglar alarm network")


@_quiet
def check_joint(joint_probability):
    report = _Report("Joint probability")
    tests = [{"Burglary": False, "Earthquake": False, "Alarm": True, "JohnCalls": True, "MaryCalls": True},
             {"Burglary": True, "Earthquake": False, "Alarm": True, "JohnCalls": False, "MaryCalls": True}]
    for a in tests:
        ok, got = _run(report, lambda: joint_probability(BayesNet(), a))
        if not ok:
            return report.show()
        want = _REF["joint_probability"](BayesNet(), a)
        text = ", ".join(("" if v else "¬") + k[0].lower() for k, v in a.items())
        if not isinstance(got, (int, float)) or abs(got - want) > 1e-12:
            report.fail(f"P({text}) should be {want:.8f}, you got {_esc(got)}. Multiply P(xi | parents) for <b>every</b> variable, "
                        "with <code>bn.p(var, assignment[var], assignment)</code>.")
            return report.show()
        report.ok(f"P({text}) = {got:.8f}")
    report.show()


@_quiet
def check_enumeration(enumeration_ask):
    """Three questions to the network. Animates the sum of your first answer term by term."""
    report = _Report("Inference by enumeration")
    tests = [("Burglary", {"JohnCalls": True, "MaryCalls": True}), ("Alarm", {"Earthquake": True}),
             ("Earthquake", {"Burglary": True, "Alarm": True})]
    shown = None
    for X, e in tests:
        log = []
        original = _with_spy(enumeration_ask, "joint_probability", log)
        if original is None:
            report.missing("Write and run <code>joint_probability</code> first: enumeration_ask calls it.")
            return report.show()
        try:
            ok, got = _run(report, lambda: enumeration_ask(BayesNet(), X, e))
        finally:
            _restore(enumeration_ask, "joint_probability", original)
        if not ok:
            return report.show()
        want = _REF["enumeration_ask"](BayesNet(), X, e)
        text = f"P({X} | " + ", ".join(f"{k} = {v}" for k, v in e.items()) + ")"
        if shown is None:
            shown = (X, e, log, got)
        if not isinstance(got, dict) or set(got) != {True, False}:
            report.fail(f"{text}: return a dict with the keys True and False. You returned {_esc(repr(got)[:60])}.")
            break
        if abs(got[True] - want[True]) > 1e-6:
            total = got[True] + got[False]
            if abs(total - 1) > 1e-6:
                why = f"Your two numbers add up to {total:.6f}, not 1: normalise, divide both by their sum."
            elif len(log) < 2 ** (len(BayesNet().variables) - len(e)):
                why = "Sum the joint probability over <b>all</b> values of the hidden variables, for X = True and for X = False."
            else:
                why = "Each term must contain the evidence, the value of X and one combination of the hidden variables."
            report.fail(f"{text}: you got {got[True]:.4f} for True, but it is {want[True]:.4f}. {why}")
            shown = (X, e, log, got)
            break
        report.ok(f"{text} = {got[True]:.4f}, from {len(log)} terms of the joint distribution.")
    report.show()
    if shown:
        X, e, log, got = shown
        hidden = [v for v in BayesNet().variables if v != X and v not in e]
        cols = "".join(f"<th>{h}</th>" for h in hidden)
        frames, sums = [], {True: 0.0, False: 0.0}
        for k in range(len(log) + 2):
            rows = []
            sums = {True: 0.0, False: 0.0}
            for i, ((bn, a), p) in enumerate(log[:k]):
                sums[a[X]] += p
                rows.append(f"<tr class='{'now' if i == k - 1 else ''}'><td><b>{'T' if a[X] else 'F'}</b></td>" +
                            "".join(f"<td>{'T' if a[h] else 'F'}</td>" for h in hidden) + f"<td>{p:.6f}</td></tr>")
            table = f"<table class='c3t'><tr><th>{X}</th>{cols}<th>P(all variables)</th></tr>{''.join(rows)}</table>"
            s = (f"<p>Σ for {X} = T: <b>{sums[True]:.6f}</b> · Σ for {X} = F: <b>{sums[False]:.6f}</b></p>")
            if k == len(log) + 1 and sums[True] + sums[False] > 0:
                t = sums[True] + sums[False]
                s += f"<p>α = 1 / {t:.6f} → P({X} = T | e) = <b>{sums[True] / t:.4f}</b>, P({X} = F | e) = <b>{sums[False] / t:.4f}</b></p>"
                info = "Normalise: divide both sums by their total."
            elif k == 0:
                info = "Press <b>Play</b>. Every row is one call of your joint_probability."
            else:
                info = f"Term {min(k, len(log))} of {len(log)}"
            frames.append({"html": table + s, "info": info})
        _player({"view": "frames", "title": f"P({X} | {', '.join(e)}): what your code summed", "frames": frames, "speed": "normal"})

