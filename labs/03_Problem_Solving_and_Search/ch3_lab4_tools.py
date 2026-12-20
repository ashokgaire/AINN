"""Tools for Chapter 3, Lab 4: the problem, the checks and the animation.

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

_PLAYER_JS = 'var C3P = (function () {\n  "use strict";\n  var INK = "#21374e", SOFT = "#5b6b7b", WALL = "#33475b", FLOOR = "#ffffff", MUD = "#c9a97a",\n      FRONT = "#f2b632", SEEN = "#8fcfcb", NOW = "#1f63ad", PATH = "#1d8a5b", BAD = "#c0392b";\n\n  function el(tag, cls, parent, text) {\n    var e = document.createElement(tag);\n    if (cls) e.className = cls;\n    if (text !== undefined) e.textContent = text;\n    if (parent) parent.appendChild(e);\n    return e;\n  }\n  function key(p) { return p[0] + "," + p[1]; }\n  function fmt(x) { return Math.abs(x) >= 10 ? x.toFixed(1) : x.toFixed(2); }\n\n  // ------------------------------------------------------------------ the shell: title, picture, buttons, one line of text\n  function mount(box, d) {\n    el("div", "c3p-title", box, d.title || "");\n    var stage = el("div", "c3p-stage", box);\n    var bar = el("div", "c3p-bar", box);\n    var info = el("div", "c3p-info", box);\n    var view = VIEWS[d.view](stage, d);\n    var n = view.steps, k = d.startAt === "end" ? n : 0, timer = null;\n    function b(label, title, f) { var x = el("button", "c3p-btn", bar, label); x.title = title; x.onclick = f; return x; }\n    var first = b("⏮", "to the start", function () { stop(); go(0); });\n    var back = b("◀", "one step back", function () { stop(); go(k - 1); });\n    var play = b("▶ Play", "play / pause", function () { timer ? stop() : start(); });\n    var next = b("▶|", "one step on", function () { stop(); go(k + 1); });\n    var last = b("⏭", "to the end", function () { stop(); go(n); });\n    var slider = el("input", "c3p-range", bar); slider.type = "range"; slider.min = 0; slider.max = n; slider.value = k;\n    slider.oninput = function () { stop(); go(+slider.value); };\n    var speed = el("select", "c3p-speed", bar);\n    [["slow", 600], ["normal", 220], ["fast", 60], ["very fast", 12]].forEach(function (o) {\n      var op = el("option", "", speed, o[0]); op.value = o[1]; if (o[0] === (d.speed || "normal")) op.selected = true;\n    });\n    var count = el("span", "c3p-count", bar);\n    function go(x) {\n      k = Math.max(0, Math.min(n, x)); slider.value = k; count.textContent = "step " + k + " / " + n;\n      view.draw(k); info.innerHTML = view.info(k);\n      if (k >= n) stop();\n    }\n    function tick() { if (k >= n) { stop(); return; } go(k + 1); timer = setTimeout(tick, +speed.value); }\n    function start() { if (k >= n) go(0); play.textContent = "⏸ Pause"; timer = setTimeout(tick, 10); }\n    function stop() { if (timer) clearTimeout(timer); timer = null; play.textContent = "▶ Play"; }\n    if (n === 0) { [first, back, play, next, last, slider, speed, count].forEach(function (x) { x.style.display = "none"; }); }\n    go(k);\n  }\n\n  // ------------------------------------------------------------------ Labs 1 and 2: the maze\n  function grid(stage, d) {\n    var size = Math.max(18, Math.min(40, Math.floor(760 / d.cols)));\n    var cv = el("canvas", "", stage); cv.width = d.cols * size; cv.height = d.rows * size;\n    var g = cv.getContext("2d");\n    var walls = {}, mud = {};\n    d.walls.forEach(function (p) { walls[key(p)] = 1; });\n    d.mud.forEach(function (p) { mud[key(p)] = 1; });\n    var n = d.visits.length + (d.visits.length ? 1 : 0);   // the last step shows the path\n    var legend = el("div", "c3p-legend", stage);\n    legend.innerHTML = sw(FRONT) + "frontier (known, not visited)" + sw(SEEN) + "visited" + sw(NOW, 1) + "visiting now" +\n      sw(PATH) + "path" + (d.mud.length ? sw(MUD) + "mud: a step costs 5" : "") + (d.ids ? " · the number: visits in this round" : " · the number: order of the visit");\n\n    function state(k) {\n      var known = {}, seen = {}, round = 0, last = null;\n      known[key(d.start)] = 1;\n      var m = Math.min(k, d.visits.length);\n      for (var i = 0; i < m; i++) {\n        var v = d.visits[i];\n        if (d.ids && i > 0 && key(v) === key(d.start)) { known = {}; known[key(d.start)] = 1; seen = {}; round++; }\n        seen[key(v)] = d.ids ? (seen[key(v)] || 0) + 1 : i + 1;\n        d.known[i].forEach(function (p) { known[key(p)] = 1; });\n        last = v;\n      }\n      return { known: known, seen: seen, round: round, last: last };\n    }\n    function draw(k) {\n      var s = state(k);\n      g.clearRect(0, 0, cv.width, cv.height);\n      for (var r = 0; r < d.rows; r++) for (var c = 0; c < d.cols; c++) {\n        var q = r + "," + c, x = c * size, y = r * size;\n        g.fillStyle = walls[q] ? WALL : s.seen[q] ? SEEN : s.known[q] ? FRONT : mud[q] ? MUD : FLOOR;\n        g.fillRect(x, y, size, size);\n        if (mud[q] && !walls[q] && (s.seen[q] || s.known[q])) { g.fillStyle = "rgba(120,80,30,.35)"; g.fillRect(x, y + size * .72, size, size * .28); }\n        if (!walls[q]) { g.strokeStyle = "#dfe6ec"; g.strokeRect(x + .5, y + .5, size - 1, size - 1); }\n        if (s.seen[q] && size >= 22) { text(g, s.seen[q], x + size / 2, y + size / 2 + 4, Math.floor(size * .36), INK, "400"); }\n      }\n      if (k >= n && d.path.length) {\n        g.globalAlpha = .55; g.strokeStyle = PATH; g.lineWidth = Math.max(3, size / 7); g.lineJoin = "round"; g.beginPath();\n        d.path.forEach(function (p, i) { var x = p[1] * size + size / 2, y = p[0] * size + size / 2; i ? g.lineTo(x, y) : g.moveTo(x, y); });\n        g.stroke(); g.lineWidth = 1; g.globalAlpha = 1;\n      }\n      if (s.last && k < n) { g.strokeStyle = NOW; g.lineWidth = 4; g.strokeRect(s.last[1] * size + 2, s.last[0] * size + 2, size - 4, size - 4); g.lineWidth = 1; }\n      label(d.start, "S"); label(d.goal, "G");\n      draw.s = s;\n    }\n    function label(p, t) {\n      var x = p[1] * size + size / 2, y = p[0] * size + size / 2;\n      g.fillStyle = "rgba(255,255,255,.85)"; g.beginPath(); g.arc(x, y, size * .34, 0, 7); g.fill();\n      text(g, t, x, y + size * .15, Math.floor(size * .45), t === "G" ? PATH : NOW, "800");\n    }\n    function info(k) {\n      var s = draw.s, front = Object.keys(s.known).filter(function (q) { return !s.seen[q]; }).length;\n      var round = d.ids ? "<b>Round " + (s.round + 1) + ", limit " + s.round + "</b> · " : "";\n      if (k === 0) return d.visits.length ? "Press <b>Play</b>, or step with <b>▶|</b>. The start is the only state in the frontier." :\n        (d.text || "");\n      if (k >= n) {\n        return round + "<b>Finished</b> after " + d.visits.length + " visits. " + (d.path.length ? "Path: " + (d.path.length - 1) +\n          " steps" + (d.cost !== null && d.mud.length ? ", cost " + d.cost : "") + "." : "<span style=\'color:" + BAD + "\'>No path returned.</span>");\n      }\n      var v = d.visits[k - 1];\n      return round + "Visit " + k + ": <b>(" + v[0] + ", " + v[1] + ")</b> · frontier: " + front + " · visited: " + Object.keys(s.seen).length;\n    }\n    return { steps: n, draw: draw, info: info };\n  }\n  function sw(colour, outline) {\n    return "<span class=\'c3p-sw\' style=\'" + (outline ? "border:3px solid " + colour + ";background:#fff" : "background:" + colour) + "\'></span>";\n  }\n  function text(g, t, x, y, px, colour, weight) {\n    g.font = weight + " " + px + "px system-ui,sans-serif"; g.fillStyle = colour; g.textAlign = "center"; g.fillText(t, x, y);\n  }\n\n  // ------------------------------------------------------------------ Lab 3: the landscape\n  var RAMP = [[36, 50, 74], [47, 111, 143], [79, 163, 124], [201, 194, 90], [246, 232, 170]];\n  function ramp(t) {\n    t = Math.max(0, Math.min(1, t)) * (RAMP.length - 1);\n    var i = Math.min(RAMP.length - 2, Math.floor(t)), f = t - i, a = RAMP[i], b = RAMP[i + 1];\n    return "rgb(" + [0, 1, 2].map(function (j) { return Math.round(a[j] + (b[j] - a[j]) * f); }).join(",") + ")";\n  }\n  function land(stage, d) {\n    var size = Math.max(8, Math.min(16, Math.floor(560 / d.w)));\n    var row = el("div", "c3p-row", stage);\n    var cv = el("canvas", "", row); cv.width = d.w * size; cv.height = d.h * size;\n    var g = cv.getContext("2d");\n    var bg = document.createElement("canvas"); bg.width = cv.width; bg.height = cv.height;\n    var bgc = bg.getContext("2d");\n    for (var r = 0; r < d.h; r++) for (var c = 0; c < d.w; c++) {\n      bgc.fillStyle = ramp(d.values[r * d.w + c] / d.vmax); bgc.fillRect(c * size, r * size, size, size);\n    }\n    var chart = null;\n    if (d.mode !== "hc") { chart = el("canvas", "", row); chart.width = 300; chart.height = cv.height; }\n    var legend = el("div", "c3p-legend", stage);\n    legend.innerHTML = "Colour = value: " + sw(ramp(0)) + "low " + sw(ramp(.5)) + sw(ramp(1)) + "high · ★ the highest point" +\n      (d.mode === "hc" && !d.runs.length ? "" : d.mode === "hc" ? " · each line is one climber: " + sw(PATH) + "reached ★ " + sw(BAD) + "stuck on a lower hill" :\n        d.mode === "sa" ? " · ○ the neighbour it tried: " + sw(PATH) + "accepted " + sw(BAD) + "rejected" : " · each dot is one individual");\n    var n = d.mode === "hc" ? (d.runs.length ? Math.max.apply(null, d.runs.map(function (t) { return t.length; })) - 1 : 0) :\n      d.mode === "sa" ? d.trail.length - 1 : d.gens.length - 1;\n    function px(p) { return [p[1] * size + size / 2, p[0] * size + size / 2]; }\n    function dot(p, rad, fill, stroke) {\n      var q = px(p); g.beginPath(); g.arc(q[0], q[1], rad, 0, 7);\n      if (fill) { g.fillStyle = fill; g.fill(); }\n      if (stroke) { g.strokeStyle = stroke; g.lineWidth = 2; g.stroke(); g.lineWidth = 1; }\n    }\n    function line(points, colour, width, alpha) {\n      if (points.length < 2) return;\n      g.globalAlpha = alpha || 1; g.strokeStyle = colour; g.lineWidth = width; g.beginPath();\n      points.forEach(function (p, i) { var q = px(p); i ? g.lineTo(q[0], q[1]) : g.moveTo(q[0], q[1]); });\n      g.stroke(); g.globalAlpha = 1; g.lineWidth = 1;\n    }\n    function star() { var q = px(d.peak); text(g, "★", q[0], q[1] + size * .45, Math.floor(size * 1.5), "#fff", "800"); }\n    function val(p) { return d.values[p[0] * d.w + p[1]]; }\n    function draw(k) {\n      g.drawImage(bg, 0, 0); star();\n      if (d.mode === "hc") {\n        d.runs.forEach(function (t) {\n          var part = t.slice(0, Math.min(k + 1, t.length)), end = part[part.length - 1], done = part.length === t.length;\n          var good = val(t[t.length - 1]) === d.best;\n          line(part, done ? (good ? PATH : BAD) : "#fff", 2.5);\n          dot(t[0], size * .25, "#fff");\n          dot(end, size * .38, done ? (good ? PATH : BAD) : NOW, "#fff");\n        });\n      } else if (d.mode === "sa") {\n        line(d.trail.slice(Math.max(0, k - 80), k + 1), "#fff", 2, .7);\n        dot(d.trail[k], size * .45, NOW, "#fff");\n        if (k < n) dot(d.props[k], size * .4, null, d.acc[k] ? PATH : BAD);\n      } else {\n        d.gens[k].forEach(function (p) { dot(p, size * .3, "#fff", INK); });\n      }\n      if (chart) drawChart(k);\n    }\n    function drawChart(k) {\n      var c = chart.getContext("2d"), W = chart.width, H = chart.height, L = 34, B = 22, T = 18;\n      c.clearRect(0, 0, W, H); c.font = "11px system-ui,sans-serif"; c.fillStyle = SOFT;\n      var series = d.mode === "sa" ? [[d.trail.map(val), NOW, "value of current"], [d.temps, "#b26b00", "temperature"]] :\n        [[d.bestv, PATH, "best"], [d.meanv, NOW, "mean"]];\n      var top = d.vmax, len = series[0][0].length;\n      c.strokeStyle = "#dfe6ec";\n      for (var i = 0; i <= 4; i++) { var y = T + (H - T - B) * i / 4; c.beginPath(); c.moveTo(L, y); c.lineTo(W - 4, y); c.stroke(); c.textAlign = "right"; c.fillText(Math.round(top * (1 - i / 4)), L - 4, y + 4); }\n      series.forEach(function (s, j) {\n        c.strokeStyle = s[1]; c.lineWidth = 2; c.beginPath();\n        s[0].forEach(function (v, i) { var x = L + (W - L - 4) * i / Math.max(1, len - 1), y = T + (H - T - B) * (1 - Math.min(v, top) / top); i ? c.lineTo(x, y) : c.moveTo(x, y); });\n        c.stroke(); c.lineWidth = 1; c.fillStyle = s[1]; c.textAlign = "left"; c.fillText("— " + s[2], L + 4 + j * 120, 12);\n      });\n      var x = L + (W - L - 4) * k / Math.max(1, len - 1);\n      c.strokeStyle = INK; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(x, T); c.lineTo(x, H - B); c.stroke(); c.setLineDash([]);\n      c.fillStyle = SOFT; c.textAlign = "center"; c.fillText(d.mode === "sa" ? "step" : "generation", W / 2, H - 6);\n    }\n    function info(k) {\n      if (d.mode === "hc" && !d.runs.length) return "The star is the highest point, value " + d.best + ". Every light bump is a local maximum.";\n      if (d.mode === "hc") {\n        var going = 0, top = 0;\n        d.runs.forEach(function (t) { if (k + 1 < t.length) going++; else if (val(t[t.length - 1]) === d.best) top++; });\n        return k >= n ? "<b>Finished.</b> " + top + " of " + d.runs.length + " climbers reached the highest point " + d.best +\n          ". The others stopped where no neighbour is higher." : "Step " + k + ": " + going + " of " + d.runs.length + " climbers still going up.";\n      }\n      if (d.mode === "sa") {\n        var cur = d.trail[k];\n        if (k >= n) return "<b>Finished</b> at (" + cur[0] + ", " + cur[1] + ") with value " + val(cur) + ". Highest point: " + d.best + ".";\n        var p = d.props[k], de = val(p) - val(cur);\n        return "Step " + (k + 1) + " · T = " + fmt(d.temps[k]) + " · value " + val(cur) + " → tries " + val(p) + " (ΔE = " + (de > 0 ? "+" : "") + de +\n          (de < 0 ? ", chance e<sup>ΔE/T</sup> = " + Math.exp(de / d.temps[k]).toFixed(2) : "") + ") · <b style=\'color:" + (d.acc[k] ? PATH : BAD) + "\'>" +\n          (d.acc[k] ? "accepted" : "rejected") + "</b>";\n      }\n      return "Generation " + k + " · best " + d.bestv[k] + " · mean " + d.meanv[k].toFixed(1) + " · highest point " + d.best +\n        (k >= n ? " · <b>finished</b>" : "");\n    }\n    return { steps: n, draw: draw, info: info };\n  }\n\n  // ------------------------------------------------------------------ Lab 4: the game tree\n  function tree(stage, d) {\n    var nodes = [], leaves = 0;\n    (function walk(t, depth, path, parent) {\n      var node = { path: path, depth: depth, parent: parent, leaf: typeof t === "number", utility: t, kids: [] };\n      nodes.push(node);\n      if (!node.leaf) t.forEach(function (c, i) { node.kids.push(walk(c, depth + 1, path.concat([i]), node)); });\n      else node.x = leaves++;\n      if (!node.leaf) node.x = (node.kids[0].x + node.kids[node.kids.length - 1].x) / 2;\n      return node;\n    })(d.tree, 0, [], null);\n    var byPath = {}, depthMax = 0, letter = 0;\n    nodes.forEach(function (n) { byPath[n.path.join(".")] = n; depthMax = Math.max(depthMax, n.depth); });\n    nodes.slice().sort(function (a, b) { return a.depth - b.depth || a.x - b.x; }).forEach(function (n) {\n      if (!n.leaf && n.depth > 0) n.name = String.fromCharCode(65 + letter++);\n      if (n.depth === 0) n.name = "root";\n    });\n    var gap = Math.max(26, Math.min(56, Math.floor(860 / Math.max(1, leaves)))), lev = 86, W = gap * leaves + 40, H = lev * depthMax + 70;\n    var NS = "http://www.w3.org/2000/svg";\n    var svg = document.createElementNS(NS, "svg"); svg.setAttribute("width", W); svg.setAttribute("height", H);\n    svg.setAttribute("viewBox", "0 0 " + W + " " + H); svg.style.maxWidth = "100%"; stage.appendChild(svg);\n    function X(n) { return 20 + gap * n.x + gap / 2; }\n    function Y(n) { return 34 + lev * n.depth; }\n    function mk(tag, a, parent) { var e = document.createElementNS(NS, tag); for (var k in a) e.setAttribute(k, a[k]); (parent || svg).appendChild(e); return e; }\n    nodes.forEach(function (n) {\n      if (n.parent) n.edge = mk("line", { x1: X(n.parent), y1: Y(n.parent) + 12, x2: X(n), y2: Y(n) - 14, "stroke-width": 2.5 });\n    });\n    var R = Math.min(18, gap * .42);\n    nodes.forEach(function (n) {\n      var x = X(n), y = Y(n), grp = mk("g", {});\n      n.shape = n.leaf ? mk("rect", { x: x - R * .8, y: y - R * .8, width: R * 1.6, height: R * 1.6, rx: 3, "stroke-width": 2.5 }, grp) :\n        mk("polygon", { points: n.depth % 2 === 0 ? [x, y - R, x + R * 1.1, y + R * .8, x - R * 1.1, y + R * .8].join(" ") :\n          [x, y + R, x + R * 1.1, y - R * .8, x - R * 1.1, y - R * .8].join(" "), "stroke-width": 2.5 }, grp);\n      n.label = mk("text", { x: x, y: y + (n.leaf ? 5 : n.depth % 2 === 0 ? 8 : 2), "text-anchor": "middle", "font-size": n.leaf ? 14 : 13, "font-weight": 700 }, grp);\n      if (!n.leaf) { n.name_el = mk("text", { x: x + R * 1.25, y: y - R * .5, "font-size": 12, fill: SOFT }, grp); n.name_el.textContent = n.name; }\n    });\n    var legend = el("div", "c3p-legend", stage);\n    legend.innerHTML = "▲ MAX to move · ▼ MIN to move · ■ end of the game, with its utility · " + sw(NOW, 1) + "the node now" + sw(SEEN) +\n      "value known" + (d.ab ? " · <span style=\'color:" + BAD + "\'>- - -</span> pruned, never looked at" : "");\n    var n = d.frames.length;\n    function draw(k) {\n      var st = {}, cur = null;\n      for (var i = 0; i < k; i++) { var f = d.frames[i]; st[f.p.join(".")] = f; cur = f; }\n      nodes.forEach(function (nd) {\n        var f = st[nd.path.join(".")], now = cur && cur.p.join(".") === nd.path.join(".") && k < n;\n        var pruned = k >= n && !f && d.complete;\n        nd.shape.setAttribute("fill", now ? "#dbe8f7" : f && (f.t === "exit" || f.t === "leaf") ? SEEN : "#fff");\n        nd.shape.setAttribute("stroke", now ? NOW : pruned ? "#c5d0da" : f ? INK : "#9fb3c4");\n        nd.shape.setAttribute("stroke-dasharray", pruned ? "4 3" : "");\n        nd.label.setAttribute("fill", pruned ? "#aab6c2" : INK);\n        nd.label.textContent = nd.leaf ? (f || k >= n || d.showLeaves ? nd.utility : "?") : f && f.t === "exit" && f.v !== null ? f.v : "";\n        if (nd.edge) {\n          nd.edge.setAttribute("stroke", pruned ? BAD : f ? INK : "#c5d0da");\n          nd.edge.setAttribute("stroke-dasharray", pruned ? "5 4" : "");\n        }\n      });\n      if (k >= n && d.best !== undefined && d.best !== null) {\n        var root = byPath[""], kid = root.kids[d.best];\n        if (kid) { kid.edge.setAttribute("stroke", PATH); kid.edge.setAttribute("stroke-width", 6); }\n      } else nodes.forEach(function (nd) { if (nd.edge) nd.edge.setAttribute("stroke-width", 2.5); });\n      draw.cur = cur;\n    }\n    function name(f) { var nd = byPath[f.p.join(".")]; return nd.leaf ? "a leaf" : (nd.depth % 2 === 0 ? "MAX node " : "MIN node ") + nd.name; }\n    function ab(f) { return d.ab && f.a !== undefined ? " · α = " + inf(f.a) + ", β = " + inf(f.b) : ""; }\n    function inf(v) { return v === null ? "?" : v >= 1e9 ? "+∞" : v <= -1e9 ? "−∞" : v; }\n    function info(k) {\n      if (k === 0) return "Press <b>Play</b>. The search starts at the root and goes down, left first.";\n      var f = d.frames[k - 1];\n      if (k >= n && d.done) return d.done;\n      if (f.t === "enter") return "Go down to " + name(f) + ab(f);\n      if (f.t === "leaf") return "Leaf: utility <b>" + f.v + "</b>" + ab(f);\n      return name(f) + " is finished: value <b>" + inf(f.v) + "</b>" + ab(f) + (f.cut ? " · <b style=\'color:" + BAD + "\'>α ≥ β: the other children are pruned</b>" : "");\n    }\n    return { steps: n, draw: draw, info: info };\n  }\n\n  // ------------------------------------------------------------------ any step-by-step picture, drawn in Python as HTML\n  function frames(stage, d) {\n    var box = el("div", "c3p-frame", stage);\n    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;\n    if (d.rows) {             // a table that grows: frame k shows the first k rows, the newest one marked\n      return { steps: d.rows.length + (d.post ? 1 : 0), draw: function (k) {\n          var rows = d.rows.slice(0, Math.min(k, d.rows.length)).map(function (r, i) {\n            return i === k - 1 ? r.replace("<tr", "<tr data-now=\'1\'").replace("class=\'", "class=\'now ") : r; });\n          box.innerHTML = d.pre + rows.join("") + d.mid + (k > d.rows.length ? d.post : "");\n        }, info: function (k) { return d.infos[Math.min(k, d.infos.length - 1)] || ""; } };\n    }\n    var n = Math.max(0, d.frames.length - 1);\n    return { steps: n, draw: function (k) { box.innerHTML = d.frames[k].html; },\n             info: function (k) { return d.frames[k].info || ""; } };\n  }\n\n  // ------------------------------------------------------------------ a map that changes: decision boundaries, loss surfaces\n  var MAPS = {\n    prob: [[47, 111, 175], [233, 238, 243], [214, 120, 40]],      // class 0 blue, 0.5 grey, class 1 orange\n    height: [[246, 232, 170], [79, 163, 124], [36, 50, 74]]        // low light, high dark (a loss surface)\n  };\n  function cmap(name, t) {\n    var m = MAPS[name || "prob"], s = Math.max(0, Math.min(1, t)) * 2, i = s < 1 ? 0 : 1, f = s - i, a = m[i], b = m[i + 1];\n    return [0, 1, 2].map(function (j) { return Math.round(a[j] + (b[j] - a[j]) * f); });\n  }\n  function field(stage, d) {\n    var W = d.size || 420, row = el("div", "c3p-row", stage);\n    var cv = el("canvas", "", row); cv.width = W; cv.height = W;\n    var g = cv.getContext("2d"), chart = null;\n    if (d.chart) { chart = el("canvas", "", row); chart.width = 320; chart.height = W; }\n    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;\n    var n = Math.max(d.fields ? d.fields.length : 1, d.infos ? d.infos.length : 1,\n                     (d.trails || []).reduce(function (m, t) { return Math.max(m, t.pts.length); }, 1)) - 1;\n    var img = g.createImageData(d.res, d.res), tmp = document.createElement("canvas"); tmp.width = tmp.height = d.res;\n    function X(x) { return (x - d.xr[0]) / (d.xr[1] - d.xr[0]) * W; }\n    function Y(y) { return W - (y - d.yr[0]) / (d.yr[1] - d.yr[0]) * W; }\n    function draw(k) {\n      var f = d.fields ? d.fields[Math.min(k, d.fields.length - 1)] : d.field;\n      for (var i = 0; i < f.length; i++) {\n        var v = typeof f === "string" ? (f.charCodeAt(i) - 35) / 0.9 : f[i];\n        var r = Math.floor(i / d.res), c = i % d.res, j = ((d.res - 1 - r) * d.res + c) * 4, col = cmap(d.cmap, v / 100);\n        img.data[j] = col[0]; img.data[j + 1] = col[1]; img.data[j + 2] = col[2]; img.data[j + 3] = 255;\n      }\n      tmp.getContext("2d").putImageData(img, 0, 0);\n      g.imageSmoothingEnabled = true; g.drawImage(tmp, 0, 0, W, W);\n      if (d.contour) { g.strokeStyle = "rgba(33,55,78,.8)"; g.lineWidth = 2; contour(typeof f === "string" ? Array.prototype.map.call(f, function (ch) { return (ch.charCodeAt(0) - 35) / 0.9; }) : f, 50); g.lineWidth = 1; }\n      (d.points || []).forEach(function (p) {\n        g.beginPath(); g.arc(X(p[0]), Y(p[1]), 5, 0, 7);\n        g.fillStyle = p[2] ? "#d6781f" : "#2f6faf"; g.fill(); g.strokeStyle = "#fff"; g.lineWidth = 1.5; g.stroke(); g.lineWidth = 1;\n      });\n      (d.trails || []).forEach(function (t) {\n        var pts = t.pts.slice(0, Math.min(k + 1, t.pts.length));\n        g.strokeStyle = t.colour; g.lineWidth = 2.5; g.beginPath();\n        pts.forEach(function (p, i) { i ? g.lineTo(X(p[0]), Y(p[1])) : g.moveTo(X(p[0]), Y(p[1])); }); g.stroke();\n        var e = pts[pts.length - 1]; g.beginPath(); g.arc(X(e[0]), Y(e[1]), 6, 0, 7); g.fillStyle = t.colour; g.fill();\n        g.strokeStyle = "#fff"; g.stroke(); g.lineWidth = 1;\n      });\n      if (d.mark) { g.font = "800 22px system-ui"; g.fillStyle = "#fff"; g.textAlign = "center"; g.fillText("★", X(d.mark[0]), Y(d.mark[1]) + 8); }\n      if (chart) lineChart(chart, d.chart, k);\n    }\n    function contour(f, level) {        // marching squares, only the 0.5 line of a probability map\n      var s = W / d.res;\n      for (var r = 0; r < d.res - 1; r++) for (var c = 0; c < d.res - 1; c++) {\n        var a = f[r * d.res + c], b = f[r * d.res + c + 1], e = f[(r + 1) * d.res + c], h = f[(r + 1) * d.res + c + 1];\n        var pts = [];\n        function cut(p, q, x1, y1, x2, y2) { if ((p - level) * (q - level) < 0) { var t = (level - p) / (q - p); pts.push([x1 + (x2 - x1) * t, y1 + (y2 - y1) * t]); } }\n        var x = (c + .5) * s, y = W - (r + .5) * s;\n        cut(a, b, x, y, x + s, y); cut(e, h, x, y - s, x + s, y - s); cut(a, e, x, y, x, y - s); cut(b, h, x + s, y, x + s, y - s);\n        if (pts.length >= 2) { g.beginPath(); g.moveTo(pts[0][0], pts[0][1]); g.lineTo(pts[1][0], pts[1][1]); g.stroke(); }\n      }\n    }\n    function info(k) { return d.infos ? d.infos[Math.min(k, d.infos.length - 1)] : ""; }\n    return { steps: n, draw: draw, info: info };\n  }\n  function lineChart(cv, ch, k) {\n    var c = cv.getContext("2d"), W = cv.width, H = cv.height, L = 40, B = 24, T = 22;\n    c.clearRect(0, 0, W, H); c.font = "11px system-ui,sans-serif";\n    var all = []; ch.series.forEach(function (s) { all = all.concat(s.values.filter(function (v) { return v !== null; })); });\n    var lo = ch.low !== undefined ? ch.low : Math.min.apply(null, all), hi = ch.high !== undefined ? ch.high : Math.max.apply(null, all);\n    if (hi <= lo) hi = lo + 1;\n    var len = Math.max.apply(null, ch.series.map(function (s) { return s.values.length; }));\n    c.strokeStyle = "#dfe6ec"; c.fillStyle = SOFT;\n    for (var i = 0; i <= 4; i++) {\n      var y = T + (H - T - B) * i / 4, v = hi - (hi - lo) * i / 4;\n      c.beginPath(); c.moveTo(L, y); c.lineTo(W - 4, y); c.stroke(); c.textAlign = "right";\n      c.fillText(Math.abs(v) >= 10 ? v.toFixed(0) : v.toFixed(2), L - 4, y + 4);\n    }\n    ch.series.forEach(function (s, j) {\n      c.strokeStyle = s.colour; c.lineWidth = 2; c.beginPath(); var on = false;\n      s.values.forEach(function (v, i) {\n        if (v === null) { on = false; return; }\n        var x = L + (W - L - 6) * i / Math.max(1, len - 1), y = T + (H - T - B) * (1 - (v - lo) / (hi - lo));\n        on ? c.lineTo(x, y) : c.moveTo(x, y); on = true;\n      });\n      c.stroke(); c.lineWidth = 1; c.fillStyle = s.colour; c.textAlign = "left"; c.fillText("— " + s.name, L + 2 + j * 110, 12);\n    });\n    var at = ch.cursor ? ch.cursor[Math.min(k, ch.cursor.length - 1)] : k, x = L + (W - L - 6) * at / Math.max(1, len - 1);\n    c.strokeStyle = INK; c.setLineDash([3, 3]); c.beginPath(); c.moveTo(x, T); c.lineTo(x, H - B); c.stroke(); c.setLineDash([]);\n    c.fillStyle = SOFT; c.textAlign = "center"; c.fillText(ch.xlabel || "", (W + L) / 2, H - 6);\n  }\n\n  // ------------------------------------------------------------------ only a chart: curves that grow with the steps\n  function chart(stage, d) {\n    var cv = el("canvas", "", stage); cv.width = d.width || 640; cv.height = d.height || 300;\n    if (d.legend) el("div", "c3p-legend", stage).innerHTML = d.legend;\n    var len = Math.max.apply(null, d.series.map(function (s) { return s.values.length; }));\n    return { steps: len - 1, draw: function (k) {\n        var cut = { series: d.series.map(function (s) { return { name: s.name, colour: s.colour, values: s.values.slice(0, k + 1).concat(new Array(Math.max(0, s.values.length - k - 1)).fill(null)) }; }),\n                    xlabel: d.xlabel, low: d.low, high: d.high };\n        var all = []; d.series.forEach(function (s) { all = all.concat(s.values); });\n        if (cut.low === undefined) cut.low = Math.min.apply(null, all);\n        if (cut.high === undefined) cut.high = Math.max.apply(null, all);\n        lineChart(cv, cut, k);\n      }, info: function (k) { return d.infos ? d.infos[Math.min(k, d.infos.length - 1)] : ""; } };\n  }\n\n  var VIEWS = { grid: grid, land: land, tree: tree, frames: frames, field: field, chart: chart };\n  return { mount: mount };\n})();\n'     # the builder puts the JavaScript of the player here
_PLAYER_CSS = '.c3p { font: 14px/1.4 system-ui, sans-serif; color: #21374e; background: #f7f9fb; border: 1px solid #dfe6ec; border-radius: 8px; padding: 10px 12px; margin: 6px 0; max-width: 980px; } .c3p-title { font-weight: 700; font-size: 15px; margin-bottom: 6px; } .c3p-stage canvas { display: block; border-radius: 4px; } .c3p-row { display: flex; gap: 14px; align-items: flex-start; flex-wrap: wrap; } .c3p-legend { color: #5b6b7b; font-size: 12.5px; margin: 6px 0 2px; } .c3p-sw { display: inline-block; width: 12px; height: 12px; border-radius: 2px; vertical-align: -1px; margin: 0 4px 0 10px; box-sizing: border-box; } .c3p-bar { display: flex; gap: 6px; align-items: center; margin-top: 8px; flex-wrap: wrap; } .c3p-btn { border: 1px solid #9fb3c4; background: #fff; color: #21374e; border-radius: 6px; padding: 3px 10px; cursor: pointer; font-size: 14px; } .c3p-btn:hover { background: #e8f0f7; } .c3p-range { flex: 1; min-width: 160px; } .c3p-speed { border: 1px solid #9fb3c4; border-radius: 6px; padding: 2px; } .c3p-count { color: #5b6b7b; font-size: 12.5px; min-width: 90px; text-align: right; } .c3p-info { margin-top: 6px; min-height: 1.4em; } .c3p-frame { overflow-x: auto; } .c3p-frame table.c3t { border-collapse: collapse; font: 13px/1.3 system-ui, sans-serif; } .c3p-frame table.c3t td, .c3p-frame table.c3t th { border: 1px solid #dfe6ec; padding: 3px 8px; text-align: center; } .c3p-frame table.c3t th { background: #eef2f5; } .c3p-frame .now { background: #dbe8f7 !important; outline: 2px solid #1f63ad; } .c3p-frame .yes { background: #d6f0e2; } .c3p-frame .no { background: #f8dcd8; } .c3p-frame .dim { color: #aab6c2; } .c3p-frame .cell { display: inline-block; width: 30px; height: 30px; line-height: 30px; text-align: center; font: 12px system-ui; border: 1px solid #fff; } .c3g { display: inline-block; vertical-align: top; font: 11px system-ui, sans-serif; } .c3g b { display: block; height: 0; } .c3g i { display: inline-block; font-style: normal; text-align: center; color: #21374e; border: 1px solid #fff; vertical-align: top; overflow: hidden; } .c3g i.d { color: #fff; } .c3g i.m { outline: 3px solid #f2b632; outline-offset: -3px; } .c3g i.w { background: #f8dcd8 !important; color: #c0392b; } .c3g.s30 i { width: 30px; height: 30px; line-height: 30px; } .c3g.s24 i { width: 24px; height: 24px; line-height: 24px; } .c3g.s26 i { width: 26px; height: 26px; line-height: 26px; } .c3g.s11 i { width: 12px; height: 12px; border-width: 0; }'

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
    """Shows one animation. data is a dict for player.js; its key 'view' chooses the picture: grid, land or tree."""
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


# ------------------------------------------------------------------ games: a tree from the lecture, and tic-tac-toe
import math

_TREES = {
    "slide": [[3, 12, 8], [2, 4, 6], [14, 5, 2]],                      # the tree of the lecture
    "small": [[4, 7], [1, 9]],
    "deep": [[[3, 0], [7, 2, 11]], [[11, 10], [12, 1]], [[4, 0], [9, 2]]],   # MAX, MIN, MAX, then the leaves
    "wide": [[8, 7, 3], [9, 1, 6], [2, 4, 1], [1, 3, 5], [3, 9, 2]],
    "one leaf": 6,
}


class GameTree:
    """A game written as a tree. A state is the way from the root: () is the root, (0,) its left child, (0, 2) ...

    game.to_move(state)       "MAX" or "MIN": who chooses here (the root is MAX)
    game.is_terminal(state)   True at a leaf: the game is over
    game.utility(state)       the number at a leaf: how good the end is for MAX
    game.actions(state)       the moves: 0, 1, 2 ... (0 is the left child)
    game.result(state, a)     the state after the move a
    """

    def __init__(self, name="slide"):
        self.name = name if isinstance(name, str) else "your tree"
        self.tree = _TREES[name] if isinstance(name, str) else name
        self.root = ()
        self._fresh()

    def _fresh(self, limit=200_000):
        self._log, self._budget = [], _Budget(limit)

    def __repr__(self):
        return f"GameTree({self.name!r})"

    def _node(self, state):
        t = self.tree
        for i in state:
            t = t[i]
        return t

    def to_move(self, state):
        return "MAX" if len(state) % 2 == 0 else "MIN"

    def is_terminal(self, state):
        self._budget.tick()
        self._log.append(tuple(state))
        return not isinstance(self._node(state), list)

    def utility(self, state):
        return self._node(state)

    def actions(self, state):
        return list(range(len(self._node(state))))

    def result(self, state, action):
        return tuple(state) + (action,)

    def _names(self):
        """The names of the inner nodes, as in the picture: A, B, C ... level by level, from the left."""
        names, level, letter = {(): "the root"}, [()], 0
        while level:
            nxt = []
            for s in level:
                if isinstance(self._node(s), list):
                    if s:
                        names[s] = chr(65 + letter)
                        letter += 1
                    nxt += [s + (i,) for i in range(len(self._node(s)))]
                else:
                    names[s] = f"the leaf {self._node(s)}"
            level = nxt
        return names


@_quiet
def tree(name="slide"):
    """Show a game tree. ▲ MAX chooses the largest value, ▼ MIN the smallest. The squares are the ends of the game."""
    game = GameTree(name)
    _player({"view": "tree", "title": f"Game tree '{name}'", "tree": game.tree, "frames": [], "ab": False, "showLeaves": True,
             "text": f"Game tree {name}"})


import base64 as _b64, zlib as _zlib
_REF_SOURCE = _zlib.decompress(_b64.b64decode("eNrNVkuL2zAQvvtXDN5LDI5ht+2hpl7opVBoe+qhUEpQknEi4keQZCdL2f/e0cOO7XU2zrIt9SFEGmk08803D57vS6EgZ2rred4aU8h5wXN2XNQsq3C2YTmGIBVTGMQe0MdT0JsRlwuFgk6zbObkcPm7gdsI1BYBizWUqfmr1XnNAYGqEoV9olI84+rBqTdHjFUSEvg5Zqe5JVBWmbKXQmBB0Hv+zj5vbmkDsEbxAKstz9Ze39S0FMCAO1vYSvGykM6WXz0oVLnIyxqdDJIE/K8ff/jx0Ckyd2YdCGDqdwNvIq+rgxdX67B63kaDCK9xxSU5NRJk3/ffRfCdgLJ+w4GrrQFuiVJZuGKzzpjY6C0LqMaMXA+NSOYsy7TM7H7+FpFWo93oSDQclyAEzCRqg7sQ6OuzkaCEsMOHJGP5cs2AxTCdIYFDhmX7LVuiYk/ZH1phMtepEvEiDUEfTJrlK2XHXTQ1Ey6RbyKtTFJRMFq/vCn8j3u5UttgzurwDIKjqLvDFscg6Gk0EqfVnar7J7iLFtwnRkHsDV1cCmQ7uDJJ9qIq0LC3pB9hmS6wGEal9k6OW9zg+s/k5HSozWs6/V8FZr10CvXfHsDPg2uA9XpgDNPnYmn5wnf4pBCRjZXqVmTgEiQysdri+lSCrGmMGojxYVeUhwJkCSkTbYnp+Nwldwg9mutKsnAVLoFvZYHX1fXrUuTFQRsSv2s2IaTtBrKkhnt7bSQXTjfCNrlYOJJfuuD+vw5+OJfrXf9c0LV7Q3J3Oog7TtS9gTl9hlqpIGNlM5gwTU99yLY6SbKGjjKEg+CKFxtYa/pZ0kqFe5MJCyXYCheO4P0+Yt+43C9OQTAXIrbf09A0++3vqbhnXKq27fmKdvwMWerToqbFSNN4DKZ2lonvYUEW+4/DuWzU9TMccFBMGLXaFuNGn6lzQ3PhKseOXDVA1o/BWKVzTraEH5kULA8H4V7yDTniRpRjDLf4Xrty1Ia3jcTYPu+K5n3Z8R9ThySMJGS8LRZ6Y+k2TP7+JW5NfZeIwXNOwCTPksJ7MutoDNvLljLd9rCq9Jj6iZHANhVLzOaZPk/bRs5Dy2UsqhwFiWbuYCcuB9JxhkOXy2XLqW6/btwYVOWwN0rR8hD0qn67e1LW7wBOS2daaJS0tbXdnDpAWFw5VfMMixYdmMPtmTnjBYmrOVJfZi6tyRraod9hqv8BjFtflw==")).decode()
_REF = {}
exec(_REF_SOURCE, _REF)


def _frames(name, ab):
    game = GameTree(name)
    frames = []
    if ab:
        _REF["_trace_alphabeta"](game, (), -math.inf, math.inf, frames)
    else:
        _REF["_trace_minimax"](game, (), frames)
    return frames


def _check_tree_search(value_fn, decision_fn, title, ab):
    report = _Report(title)
    shown = None
    ref_value = "alphabeta_value" if ab else "minimax_value"
    for name in ["slide", "small", "deep", "wide", "one leaf"]:
        game = GameTree(name)
        ok, value = _run(report, lambda: value_fn(game, ()))
        if not ok:
            return report.show()
        visits = game._log
        ref = GameTree(name)
        right = _REF["minimax_value"](ref, ())
        ref = GameTree(name)
        _REF[ref_value](ref, ())
        expected = ref._log
        names = game._names()
        if name == "deep":
            shown = (name, visits == expected, visits)
        if not visits:
            report.fail(f"Tree '{name}': your code never called <code>game.is_terminal(state)</code>. Ask it first, in every call.")
            break
        if value != right:
            report.fail(f"Tree '{name}': the root got the value {_esc(value)}, but the right value is {right}. " + _why_value(game, value_fn))
            break
        if visits != expected:
            report.fail(f"Tree '{name}': {_why_order(game, visits, expected, names, ab)}")
            break
        nodes = len(set(visits))
        report.ok(f"Tree '{name}': value {value}, {_n(nodes, 'node')} visited" +
                  (f", {_count_nodes(game) - nodes} pruned" if ab else ""))
    else:
        for name in ["slide", "small", "deep", "wide"]:
            game = GameTree(name)
            ok, move = _run(report, lambda: decision_fn(game, ()))
            if not ok:
                return report.show()
            best = _REF["minimax_decision"](GameTree(name), ())
            if move != best:
                report.fail(f"Tree '{name}': {decision_fn.__name__} chose the move {_esc(move)}, but the best move is {best} "
                            f"(to {GameTree(name)._names()[(best,)]}). Return the <b>action</b> whose child has the largest value.")
                break
        else:
            report.ok("The best move is right in all four trees, for example the move 0 (to A) in the tree of the lecture.")
    report.show()
    if shown:
        name, same, visits = shown
        game = GameTree(name)
        frames = _frames(name, ab) if same else [{"p": list(s), "t": "leaf" if not isinstance(game._node(s), list) else "enter",
                                                   "v": game._node(s) if not isinstance(game._node(s), list) else None} for s in visits]
        value = _REF["minimax_value"](GameTree(name), ())
        move = _REF["minimax_decision"](GameTree(name), ())
        _player({"view": "tree", "title": f"{title} on tree '{name}': what your code did" + ("" if same else " (only the order of your visits)"),
                 "tree": game.tree, "frames": frames, "ab": ab, "complete": same and ab, "best": move if same else None,
                 "done": f"<b>Finished.</b> The root has the value {value}. The best move is {move}, to {game._names()[(move,)]}." if same else None,
                 "speed": "slow", "text": title})
    return not report.failed


def _count_nodes(game):
    out, todo = 0, [()]
    while todo:
        s = todo.pop()
        out += 1
        if isinstance(game._node(s), list):
            todo += [s + (i,) for i in range(len(game._node(s)))]
    return out


def _why_value(game, value_fn):
    swapped = GameTree([[3, 12, 8], [2, 4, 6]])
    try:
        v = value_fn(swapped, ())
    except Exception:
        return ""
    if v == 6:
        return "Did you swap MAX and MIN? MAX takes the largest value, MIN the smallest. The root is MAX."
    if v == 12:
        return "Does every node take the largest value? MIN nodes take the <b>smallest</b>."
    return "Return the utility at a leaf, the largest child value at MAX and the smallest at MIN."


def _why_order(game, visits, expected, names, ab):
    if ab:
        full = GameTree(game.tree)
        _REF["minimax_value"](full, ())
        if visits == full._log:
            return ("the value is right, but you visited every node: nothing was pruned. After each child update α (at MAX) "
                    "or β (at MIN), and stop the loop with <code>break</code> as soon as α ≥ β. Pass α and β down to the children.")
        if len(visits) < len(expected) and visits == expected[:len(visits)]:
            return f"you stopped after {len(visits)} visits, but {len(expected)} were expected. Is α ≥ β the condition to stop?"
        extra = next((s for s in visits if s not in expected), None)
        if extra is not None:
            return (f"you visited {names.get(extra, extra)}, which alpha–beta prunes. Do you pass the α and β of this node to the "
                    "children, not −∞ and +∞ again?")
        missing = next((s for s in expected if s not in visits), None)
        if missing is not None:
            return f"you pruned {names.get(missing, missing)}, but it must be visited. Stop only when α ≥ β."
    i = next((i for i, (a, b) in enumerate(zip(visits, expected)) if a != b), min(len(visits), len(expected)))
    if len(visits) > len(expected) and visits[:len(expected)] == expected:
        return "you visited some nodes twice. Compute the value of every child once, and keep it in a variable."
    got = names.get(visits[i], visits[i]) if i < len(visits) else "nothing"
    want = names.get(expected[i], expected[i]) if i < len(expected) else "nothing"
    return f"visit {i + 1} was {got}, but {want} was expected. Go through the children with <code>game.actions(state)</code>, left first."


@_quiet
def check_minimax(minimax_value, minimax_decision):
    """Runs your minimax on five trees, checks the values and the best move, and animates the deep tree."""
    return _check_tree_search(minimax_value, minimax_decision, "Minimax", ab=False)


@_quiet
def check_alphabeta(alphabeta_value, alphabeta_decision):
    """Runs your alpha-beta on five trees: same values as minimax, and exactly the right nodes pruned."""
    return _check_tree_search(alphabeta_value, alphabeta_decision, "Alpha–beta pruning", ab=True)


# ------------------------------------------------------------------ tic-tac-toe
_LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]


class TicTacToe:
    """Tic-tac-toe. A state is a string of 9 squares, read row by row: 'X', 'O' or '.'. X is MAX and begins.

    The same five methods as GameTree: to_move, is_terminal, utility (+1 X wins, -1 O wins, 0 draw), actions (the free
    squares 0..8) and result.
    """

    def __init__(self):
        self.root = "." * 9
        self.nodes = 0

    def to_move(self, state):
        return "MAX" if state.count("X") == state.count("O") else "MIN"

    def _winner(self, state):
        for a, b, c in _LINES:
            if state[a] != "." and state[a] == state[b] == state[c]:
                return state[a]
        return None

    def is_terminal(self, state):
        self.nodes += 1
        return self._winner(state) is not None or "." not in state

    def utility(self, state):
        return {"X": 1, "O": -1, None: 0}[self._winner(state)]

    def actions(self, state):
        return [i for i, s in enumerate(state) if s == "."]

    def result(self, state, action):
        return state[:action] + ("X" if self.to_move(state) == "MAX" else "O") + state[action + 1:]


def _board(state, last=None, size=26):
    cells = "".join(f"<div style='width:{size}px;height:{size}px;display:flex;align-items:center;justify-content:center;"
                    f"font:700 {size * .6:.0f}px system-ui;background:{'#f2e3b3' if i == last else '#fff'};"
                    f"color:{'#1f63ad' if ch == 'X' else '#c0392b'}'>{'' if ch == '.' else ch}</div>" for i, ch in enumerate(state))
    return (f"<div style='display:inline-grid;grid-template-columns:repeat(3,{size}px);gap:2px;background:#9fb3c4;"
            f"padding:2px;margin:4px 6px 4px 0;border-radius:3px'>{cells}</div>")


@_quiet
def play(decision, start="." * 9):
    """Your decision function plays both sides of tic-tac-toe, from start to the end. Shows every board."""
    game, state, boards, moves = TicTacToe(), start, [], []
    report = _Report(f"Tic-tac-toe with {decision.__name__}")
    import time
    t = time.perf_counter()
    while not (game._winner(state) or "." not in state):
        ok, move = _run(report, lambda: decision(game, state), guard=False)
        if not ok:
            return report.show()
        if move not in game.actions(state):
            report.fail(f"{decision.__name__} returned {_esc(move)}, but the free squares are {game.actions(state)}.")
            return report.show()
        state = game.result(state, move)
        boards.append(_board(state, move))
        moves.append(move)
    seconds = time.perf_counter() - t
    result = {1: "X wins", -1: "O wins", 0: "a draw"}[game.utility(state)]
    _show_html(f"<div style='font:14px system-ui'>{''.join(boards)}</div><div style='font:14px system-ui;color:{INK}'>"
               f"<b>Result: {result}.</b> {game.nodes:,} nodes visited for {len(moves)} moves, {seconds:.1f} seconds.</div>",
               f"moves {moves}: {result}, {game.nodes} nodes, {seconds:.1f} s")
    return result


@_quiet
def count_nodes(*decisions, start="." * 9):
    """How many nodes does each decision function visit to choose the first move from this board?"""
    rows = []
    for decision in decisions:
        game = TicTacToe()
        report = _Report(decision.__name__)
        ok, timed = _run(report, lambda: _seconds(lambda: decision(game, start)), guard=False)
        if not ok:
            return report.show()
        move, seconds = timed
        rows.append((decision.__name__, f"{game.nodes:,}", move, f"{seconds:.2f} s"))
    head = ("decision", "nodes visited", "move chosen", "time")
    cells = "".join("<tr>" + "".join(f"<td style='padding:3px 12px;text-align:{'left' if j == 0 else 'right'}'>{_esc(v)}</td>"
                                     for j, v in enumerate(r)) + "</tr>" for r in rows)
    _show_html(("" if start == "." * 9 else _board(start)) + "<table style='border-collapse:collapse;font:14px system-ui,sans-serif'><tr>" +
               "".join(f"<th style='padding:3px 12px;border-bottom:2px solid #9fb3c4'>{h}</th>" for h in head) + f"</tr>{cells}</table>",
               "\n".join("  ".join(str(v) for v in r) for r in [head, *rows]))


def play_against(decision):
    """You play O against your decision function (X begins). Type the number of a free square, 0 to 8."""
    game, state = TicTacToe(), "." * 9
    while not (game._winner(state) or "." not in state):
        if game.to_move(state) == "MAX":
            state = game.result(state, decision(game, state))
        else:
            _show_html(_board(state, size=34) + "<div style='font:13px system-ui'>squares: 0 1 2 / 3 4 5 / 6 7 8</div>", state)
            move = input(f"Your move, a free square {game.actions(state)}: ").strip()
            if not move.isdigit() or int(move) not in game.actions(state):
                print("That square is not free. Try again.")
                continue
            state = game.result(state, int(move))
    _show_html(_board(state, size=34), state)
    print({1: "X, the computer, wins.", -1: "You win! Then the decision function has a mistake.", 0: "A draw."}[game.utility(state)])

