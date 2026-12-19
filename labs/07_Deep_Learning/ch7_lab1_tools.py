"""Tools for Chapter 7, Lab 1: the problem, the checks and the animation.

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


# ------------------------------------------------------------------ shared by the deep learning labs: grids, small charts, a loader
import numpy as np


def _cells(m, low=None, high=None, mark=(), wrong=(), fmt="{:.0f}", size=30, colour=(31, 99, 173)):
    """A matrix as coloured squares with numbers. mark: cells with a yellow frame; wrong: cells in red. Compact markup."""
    m = np.asarray(m, float)
    low = float(np.nanmin(m)) if low is None else low
    high = float(np.nanmax(m)) if high is None else high
    span = (high - low) or 1.0
    out = [f"<span class='c3g s{size}'>"]
    for r in range(m.shape[0]):
        if r:
            out.append("<b></b>")
        for c in range(m.shape[1]):
            v = m[r, c]
            cls = ("w" if (r, c) in wrong else "") + (" m" if (r, c) in mark else "")
            if np.isnan(v):
                out.append(f"<i class='{cls}' style='background:#f4f6f8'></i>" if cls else "<i style='background:#f4f6f8'></i>")
                continue
            t = min(1.0, max(0.0, (v - low) / span))
            a = 0.08 + 0.85 * t
            bg = "#%02x%02x%02x" % tuple(round(255 + (k - 255) * a) for k in colour)
            if t > 0.55:
                cls = (cls + " d").strip()
            attr = f" class='{cls.strip()}'" if cls.strip() else ""
            out.append(f"<i{attr} style='background:{bg}'>{fmt.format(v)}</i>")
    out.append("</span>")
    return "".join(out)


def _svg_lines(series, width=560, height=220, low=None, high=None, xlabel=""):
    """A small line chart for a frame: series = [(name, values, colour), ...]."""
    vals = [v for _, vs, _ in series for v in vs if v is not None]
    low = min(vals) if low is None else low
    high = max(vals) if high is None else high
    high = high if high > low else low + 1
    n = max(len(vs) for _, vs, _ in series)
    X = lambda i: 40 + (width - 50) * i / max(1, n - 1)
    Y = lambda v: 15 + (height - 40) * (1 - (v - low) / (high - low))
    out = [f"<svg width='{width}' height='{height}' style='font:11px system-ui'>"]
    for k in range(5):
        v = low + (high - low) * k / 4
        out.append(f"<line x1='40' x2='{width - 10}' y1='{Y(v):.1f}' y2='{Y(v):.1f}' stroke='#dfe6ec'/><text x='35' y='{Y(v) + 4:.1f}' text-anchor='end' fill='#5b6b7b'>{v:.2g}</text>")
    for j, (name, vs, colour) in enumerate(series):
        pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vs) if v is not None)
        out.append(f"<polyline points='{pts}' fill='none' stroke='{colour}' stroke-width='2'/>"
                   f"<text x='{45 + 150 * j}' y='11' fill='{colour}'>— {name}</text>")
    out.append(f"<text x='{width / 2}' y='{height - 4}' text-anchor='middle' fill='#5b6b7b'>{xlabel}</text></svg>")
    return "".join(out)


class _Loader:
    """Batches (inputs, labels) as torch tensors. Calls on_epoch() each time a new pass over the data begins."""

    def __init__(self, X, y, batch=64, shuffle=True, seed=0, on_epoch=None):
        self.X, self.y, self.batch, self.shuffle, self.on_epoch = X, y, batch, shuffle, on_epoch
        self.gen = np.random.default_rng(seed)

    def __iter__(self):
        if self.on_epoch:
            self.on_epoch()
        order = self.gen.permutation(len(self.X)) if self.shuffle else np.arange(len(self.X))
        for s in range(0, len(order), self.batch):
            i = order[s:s + self.batch]
            yield self.X[i], self.y[i]

    def __len__(self):
        return (len(self.X) + self.batch - 1) // self.batch


# ------------------------------------------------------------------ convolutional networks: handwritten digits, 8 x 8 pixels
import torch
from torch import nn

_DIGITS = None


def digits():
    """1797 handwritten digits of 8 x 8 pixels (values 0 .. 1), and their labels 0 .. 9."""
    global _DIGITS
    if _DIGITS is None:
        from sklearn.datasets import load_digits
        d = load_digits()
        _DIGITS = (d.images / 16.0, d.target)
    return _DIGITS


KERNELS = {"vertical edge": np.array([[1, 0, -1], [1, 0, -1], [1, 0, -1]], float),
           "horizontal edge": np.array([[1, 1, 1], [0, 0, 0], [-1, -1, -1]], float),
           "blur": np.full((3, 3), 1 / 9),
           "diagonal": np.array([[2, 1, 0], [1, 0, -1], [0, -1, -2]], float)}


def show_digit(i=7):
    images, labels = digits()
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'><b>Digit {labels[i]}</b> (image {i}), pixel values × 10:<br>"
               f"{_cells(images[i] * 10, 0, 10, colour=(33, 55, 78))}</div></div>", str(images[i]))


import base64 as _b64, zlib as _zlib
_REF_SOURCE = _zlib.decompress(_b64.b64decode("eNrFVk1v2zgQvftXDJIL1TqM5aZBEMAL7HZ7a4vF7t4MQ2AkyiZCkQRJxU5//Q4/ZFlJ3KKnFUBL4gzfDN/jjCw6o60H1XfmGZgDZWYiTXlt692stbpLj5DnlZrNZg1vodbqadkQ0bEtn8Mjt4rL4n4GeF1cXPwjRcPB73i2gH7iNr7HBUCUBsOaRqjtHJy3wbssKHxmGEr33vQeVuD6DnSbl+yFavQe3mVEilFitMcdht+jd553O2Z4tCBOhcZwC/YIk8zrxQaucCW8h3I+MZTRsA+GAQOXKkO/c6sdIaeYRRFdWm3BglBgmdry5JGZGMz11Lw/MecgazuHepNC4bYTr2t7bzGTsMP6vg5P+82RgBTcct9bFRCyLpbLnhxygGxFzI4dRIe4izkciuyKc5XRWpK2YwZlEN/5ajlq+C+qJZndcufhicmeBy046vgcXeGQbg9S148U/gg3B40GpX2UWzIDJGu7ir7FUbQX0oQERmWur6P3/HS6PE7/P7KEVNYWyQ8p3JMgS1nkV3Q5GupTwybQTt4QqpbMOfhTbIX/9O0bUYp+1U0veU4giFNVQglfVcRx2Z4k5nrDLSno0V6MJvSkoS7LwI2in1KJ4gm/Gyq0iiJ/mA/Ft8Jc8bqEEuW8iwOufstPOF5jLyfYCFze/hj8MiLdxBGwy9vhdQoeTmLC/soOf+ELwi8L+PF1CTsmn7iDHRfbnQemGmwUjd9Nsds6IX8RijNLMIV3sAwD018UZ7Fvb0JrfODWxcQXEHXjbnZUCU/RntkmihQqa9TpEM78sC8SeyiNtTmqhGVaFG/FvXvF0M/RlmfRIuHLMCZwB9pK5j1XpPwZyy9IOcLkM50pxgR+AQbZdLW2KB2RGuvADV3JWyZU1emGSxJ/5yA1azhWIje63rlV+RGn7GpBF+XYrX5vWBflr7EhuCuuvNXmmcLfKcfw6ek4U4iFlXdsZBFx7ErGiw7PsEV6EsdxhgbslAs1zLKOezwSpIhZSJsKMOBWrcrVEXL4nFL4go9k9MENr2C9ObaoauxBaXsnZyiFjISclLnXniEpte5VaIJIwxwWk74WPx4O02MPXLoQIDH4or0Nu41NtNpa1pDiLaVoAN1yH0nUsoHgKpBhN8GLzK4GIhJf6TvmiiGXAvGWdCibqFfwf4VDH1j9GCvrfHV+oBC8DJLMtswLrc5sz3luzuFcwg2F3jTMp78r+9hHpglFwuF92hoVnnckdHiJpZN3NXFPwgT3NxzSEaDMGK4akpCv05LJdyL5zf4DzumyJA==")).decode()
_REF = {}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: convolution
@_quiet
def check_conv2d(conv2d):
    """Tests your convolution and animates the kernel sliding over a digit."""
    report = _Report("Convolution")
    rng = np.random.default_rng(0)
    for shape, kshape in [((5, 5), (3, 3)), ((6, 4), (2, 3)), ((4, 4), (1, 1))]:
        image, kernel = rng.integers(-3, 4, shape).astype(float), rng.integers(-2, 3, kshape).astype(float)
        ok, got = _run(report, lambda: conv2d(image, kernel))
        if not ok:
            return report.show()
        want = _REF["conv2d"](image, kernel)
        got = np.asarray(got, float)
        if got.shape != want.shape:
            report.fail(f"A {shape[0]} × {shape[1]} image and a {kshape[0]} × {kshape[1]} kernel give an output of {want.shape[0]} × {want.shape[1]} "
                        f"(H − kh + 1, W − kw + 1), but yours is {got.shape[0]} × {got.shape[1]}.")
            return report.show()
        if not np.allclose(got, want):
            flipped = _REF["conv2d"](image, kernel[::-1, ::-1])
            why = ("You flipped the kernel. That is the convolution of mathematics; CNNs use the kernel as it is (cross-correlation)."
                   if np.allclose(got, flipped) else
                   "out[r, c] = sum of image[r:r+kh, c:c+kw] * kernel: the window starts at row r and column c.")
            report.fail(f"Image {shape[0]} × {shape[1]}, kernel {kshape[0]} × {kshape[1]}: out[0, 0] should be {want[0, 0]:g}, you have {got[0, 0]:g}. {why}")
            return report.show()
    report.ok("Three images, also a kernel that is not square and a 1 × 1 kernel.")
    report.show()
    images, _ = digits()
    img, k = images[7] * 10, KERNELS["vertical edge"]
    ok, out = _run(_Report(""), lambda: np.asarray(conv2d(img, k), float))
    want = _REF["conv2d"](img, k)
    frames = []
    for step in range(want.size + 1):
        shown = np.full(want.shape, np.nan)
        wrong = set()
        for j in range(step):
            r, c = divmod(j, want.shape[1])
            shown[r, c] = out[r, c]
            if abs(out[r, c] - want[r, c]) > 1e-6:
                wrong.add((r, c))
        if step:
            r, c = divmod(step - 1, want.shape[1])
            window = {(r + i, c + j) for i in range(3) for j in range(3)}
            terms = " + ".join(f"{img[r + i, c + j]:.0f}·" + (f"{k[i, j]:.0f}" if k[i, j] > 0 else f"({k[i, j]:.0f})".replace("-", "−")) for i in range(3) for j in range(3) if k[i, j])
            info = f"out[{r}, {c}] = {terms} = <b>{out[r, c]:.0f}</b>"
        else:
            window, info = set(), "Press <b>Play</b>: the kernel slides over the digit, row by row."
        html = (f"<div style='display:flex;gap:24px;flex-wrap:wrap;align-items:flex-start'><div><b>image</b><br>{_cells(img, 0, 10, mark=window, colour=(33, 55, 78))}</div>"
                f"<div><b>kernel</b><br>{_cells(k, -1, 1)}</div><div><b>your output</b><br>{_cells(shown, -25, 25, mark={divmod(step - 1, want.shape[1])} if step else (), wrong=wrong, colour=(214, 120, 40))}</div></div>")
        frames.append({"html": html, "info": info})
    _player({"view": "frames", "title": "Your conv2d: the vertical-edge kernel on the digit 7", "frames": frames, "speed": "normal"})


@_quiet
def show_feature_maps(conv2d):
    """Your conv2d with four kernels on the same digit: four feature maps."""
    images, _ = digits()
    img = images[7] * 10
    blocks = []
    for name, k in KERNELS.items():
        report = _Report(name)
        ok, out = _run(report, lambda: np.asarray(conv2d(img, k), float))
        if not ok:
            return report.show()
        top = max(1.0, np.abs(out).max())
        blocks.append(f"<div style='margin:0 14px 10px 0'><b>{name}</b><br>{_cells(out, -top, top, size=24, colour=(214, 120, 40))}</div>")
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame' style='display:flex;flex-wrap:wrap'>"
               f"<div style='margin:0 14px 10px 0'><b>digit</b><br>{_cells(img, 0, 10, size=24, colour=(33, 55, 78))}</div>{''.join(blocks)}</div></div>", "feature maps")


# ------------------------------------------------------------------ Part 2: ReLU and max pooling
@_quiet
def check_pooling(relu, max_pool):
    report = _Report("ReLU and max pooling")
    x = np.array([[-2.0, 3.0], [0.5, -0.1]])
    ok, got = _run(report, lambda: relu(x))
    if not ok:
        return report.show()
    if not np.allclose(got, [[0, 3], [0.5, 0]]):
        report.fail(f"relu({x.tolist()}) should be [[0, 3], [0.5, 0]], you have {np.asarray(got).tolist()}. ReLU keeps positive values and makes negative ones 0: <code>np.maximum(0, x)</code>.")
        return report.show()
    report.ok("relu keeps positive values and makes negative ones 0.")
    rng = np.random.default_rng(1)
    for shape, size in [((4, 4), 2), ((6, 6), 3), ((5, 5), 2)]:
        f = rng.integers(0, 10, shape).astype(float)
        ok, got = _run(report, lambda: max_pool(f, size))
        if not ok:
            return report.show()
        want = _REF["max_pool"](f, size)
        got = np.asarray(got, float)
        if got.shape != want.shape:
            report.fail(f"A {shape[0]} × {shape[1]} map with size {size} gives {want.shape[0]} × {want.shape[1]} (blocks do not overlap; a leftover row is dropped), but yours is {got.shape[0]} × {got.shape[1]}.")
            return report.show()
        if not np.allclose(got, want):
            avg = np.array([[f[r * size:(r + 1) * size, c * size:(c + 1) * size].mean() for c in range(want.shape[1])] for r in range(want.shape[0])])
            report.fail(f"max_pool of a {shape[0]} × {shape[1]} map: the first block should give {want[0, 0]:g}, you have {got[0, 0]:g}. " +
                        ("That is the average; max pooling takes the largest value." if np.allclose(got, avg) else "Take <code>.max()</code> of fmap[r*size:(r+1)*size, c*size:(c+1)*size]."))
            return report.show()
    report.ok("max_pool is right, also with size 3 and with a 5 × 5 map.")
    report.show()
    images, _ = digits()
    fmap = _REF["relu"](_REF["conv2d"](images[7] * 10, KERNELS["vertical edge"]))
    ok, out = _run(_Report(""), lambda: np.asarray(max_pool(fmap, 2), float))
    frames = []
    for step in range(out.size + 1):
        shown = np.full(out.shape, np.nan)
        for j in range(step):
            shown[divmod(j, out.shape[1])] = out[divmod(j, out.shape[1])]
        if step:
            r, c = divmod(step - 1, out.shape[1])
            block = {(2 * r + i, 2 * c + j) for i in range(2) for j in range(2)}
            info = f"Block rows {2 * r}–{2 * r + 1}, columns {2 * c}–{2 * c + 1}: the largest value is <b>{out[r, c]:.0f}</b>"
        else:
            block, info = set(), "The ReLU of the vertical-edge map: 6 × 6. Pooling keeps the largest value of each 2 × 2 block."
        frames.append({"html": f"<div style='display:flex;gap:24px'><div><b>feature map after ReLU</b><br>{_cells(fmap, 0, 25, mark=block, colour=(214, 120, 40))}</div>"
                               f"<div><b>your max_pool</b><br>{_cells(shown, 0, 25, colour=(214, 120, 40))}</div></div>", "info": info})
    _player({"view": "frames", "title": "Your max_pool: 6 × 6 → 3 × 3", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 3: a CNN in PyTorch
def _split():
    images, labels = digits()
    X = torch.tensor(images, dtype=torch.float32).unsqueeze(1)
    y = torch.tensor(labels)
    return X[:1400], y[:1400], X[1400:], y[1400:]


@_quiet
def check_model(DigitCNN):
    report = _Report("The network")
    torch.manual_seed(0)
    ok, model = _run(report, lambda: DigitCNN(), guard=False)
    if not ok:
        return report.show()
    x = torch.zeros(5, 1, 8, 8)
    try:
        with torch.no_grad():
            out = model(x)
    except RuntimeError as e:
        msg = str(e).split("\n")[0]
        why = ("<code>x.flatten()</code> also flattens the batch: all 5 images become one long row. Use <code>x.flatten(1)</code>."
               if "1x" in msg else
               "After two poolings the 8 × 8 image is 2 × 2 with 16 channels: flatten gives 16 · 2 · 2 = 64 numbers for the Linear layer.")
        report.fail(f"The forward pass fails: <code>{_esc(msg[:160])}</code>. {why}")
        return report.show()
    if tuple(out.shape) != (5, 10):
        report.fail(f"For 5 images the output must be 5 × 10 (ten scores per image), but it is {tuple(out.shape)}.")
        return report.show()
    n = sum(p.numel() for p in model.parameters())
    report.ok(f"5 images → output 5 × 10. The network has {n:,} parameters" + (" (the same as the plan: 80 + 1,168 + 650)." if n == 1898 else "."))
    report.show()


@_quiet
def check_training(DigitCNN, train_model, epochs=15):
    """Trains your network with your train_model and shows how the accuracy on 397 new digits grows."""
    report = _Report("Training the CNN")
    Xtr, ytr, Xte, yte = _split()
    torch.manual_seed(0)
    ok, model = _run(report, lambda: DigitCNN(), guard=False)
    if not ok:
        return report.show()
    accs = []

    def evaluate():
        was = model.training
        model.eval()
        with torch.no_grad():
            accs.append(float((model(Xte).argmax(1) == yte).float().mean()))
        model.train(was)
    loader = _Loader(Xtr, ytr, batch=64, seed=0, on_epoch=evaluate)
    ok, losses = _run(report, lambda: train_model(model, loader, epochs=epochs, lr=0.01), guard=False)
    if not ok:
        return report.show()
    evaluate()
    if not isinstance(losses, list) or len(losses) != epochs:
        report.fail(f"Return a list with the mean loss of every epoch: {epochs} numbers.")
        return report.show()
    if len(accs) != epochs + 1:
        report.fail(f"Your train_model went over the data {len(accs) - 1} times, but epochs = {epochs}.")
        return report.show()
    if losses[-1] > losses[0] * 0.6 or accs[-1] < 0.85:
        report.fail(f"The loss went from {losses[0]:.3f} to {losses[-1]:.3f} and the test accuracy is {accs[-1]:.0%}. In every batch: "
                    "<code>optimizer.zero_grad()</code>, loss, <code>loss.backward()</code>, <code>optimizer.step()</code>.")
    else:
        report.ok(f"Loss from {losses[0]:.3f} to {losses[-1]:.3f}. Accuracy on 397 digits it has never seen: {accs[0]:.0%} before training, <b>{accs[-1]:.1%}</b> after.")
    report.show()
    _player({"view": "chart", "title": "Your training: loss (training digits) and accuracy (new digits) per epoch",
             "series": [{"name": "loss", "values": [None] + [round(float(l), 4) for l in losses], "colour": "#c0392b"},
                        {"name": "accuracy", "values": [round(a, 4) for a in accs], "colour": "#1d8a5b"}],
             "xlabel": "epoch", "low": 0, "speed": "slow",
             "infos": [f"Epoch {k}: accuracy on new digits {accs[k]:.1%}" + (f", mean loss {losses[k - 1]:.3f}" if k else " (random weights)") for k in range(epochs + 1)]})
    model.eval()
    with torch.no_grad():
        pred = model(Xte).argmax(1).numpy()
        maps = torch.relu(model.conv1(Xte[:1]))[0].numpy() if hasattr(model, "conv1") else None
    cm = np.zeros((10, 10))
    for t, p in zip(yte.numpy(), pred):
        cm[t, p] += 1
    head = "<div style='font:12px system-ui'>rows: the true digit 0–9 · columns: the prediction 0–9</div>"
    part = f"<div style='margin-right:20px'><b>Confusion matrix</b>{head}{_cells(cm, 0, cm.max(), size=26)}</div>"
    if maps is not None:
        part += ("<div><b>The 8 feature maps of conv1 for the first test digit</b><br>" +
                 "".join(f"<span style='display:inline-block;margin:0 10px 10px 0'>{_cells(m, 0, max(1e-6, m.max()), fmt='', size=11, colour=(214, 120, 40))}</span>" for m in maps) + "</div>")
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame' style='display:flex;flex-wrap:wrap'>{part}</div></div>", "confusion matrix")

