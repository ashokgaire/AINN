"""Tools for Chapter 5, Lab 1: the problem, the checks and the animation.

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
_PLAYER_CSS = '.c3p { font: 14px/1.4 system-ui, sans-serif; color: #21374e; background: #f7f9fb; border: 1px solid #dfe6ec; border-radius: 8px; padding: 10px 12px; margin: 6px 0; max-width: 980px; } .c3p-title { font-weight: 700; font-size: 15px; margin-bottom: 6px; } .c3p-stage canvas { display: block; border-radius: 4px; } .c3p-row { display: flex; gap: 14px; align-items: flex-start; flex-wrap: wrap; } .c3p-legend { color: #5b6b7b; font-size: 12.5px; margin: 6px 0 2px; } .c3p-sw { display: inline-block; width: 12px; height: 12px; border-radius: 2px; vertical-align: -1px; margin: 0 4px 0 10px; box-sizing: border-box; } .c3p-bar { display: flex; gap: 6px; align-items: center; margin-top: 8px; flex-wrap: wrap; } .c3p-btn { border: 1px solid #9fb3c4; background: #fff; color: #21374e; border-radius: 6px; padding: 3px 10px; cursor: pointer; font-size: 14px; } .c3p-btn:hover { background: #e8f0f7; } .c3p-range { flex: 1; min-width: 160px; } .c3p-speed { border: 1px solid #9fb3c4; border-radius: 6px; padding: 2px; } .c3p-count { color: #5b6b7b; font-size: 12.5px; min-width: 90px; text-align: right; } .c3p-info { margin-top: 6px; min-height: 1.4em; } .c3p-frame { overflow-x: auto; } .c3p-frame table.c3t { border-collapse: collapse; font: 13px/1.3 system-ui, sans-serif; } .c3p-frame table.c3t td, .c3p-frame table.c3t th { border: 1px solid #dfe6ec; padding: 3px 8px; text-align: center; } .c3p-frame table.c3t th { background: #eef2f5; } .c3p-frame .now { background: #dbe8f7 !important; outline: 2px solid #1f63ad; } .c3p-frame .yes { background: #d6f0e2; } .c3p-frame .no { background: #f8dcd8; } .c3p-frame .dim { color: #aab6c2; } .c3p-frame .cell { display: inline-block; width: 30px; height: 30px; line-height: 30px; text-align: center; font: 12px system-ui; border: 1px solid #fff; } .c3g { display: inline-block; vertical-align: top; font: 11px system-ui, sans-serif; } .c3g b { display: block; height: 0; } .c3g i { display: inline-block; font-style: normal; text-align: center; color: #21374e; border: 1px solid #fff; vertical-align: top; overflow: hidden; } .c3g i.d { color: #fff; } .c3g i.m { outline: 3px solid #f2b632; outline-offset: -3px; } .c3g i.w { background: #f8dcd8 !important; color: #c0392b; } .c3g.s30 i { width: 30px; height: 30px; line-height: 30px; } .c3g.s24 i { width: 24px; height: 24px; line-height: 24px; } .c3g.s26 i { width: 26px; height: 26px; line-height: 26px; } .c3g.s11 i { width: 11px; height: 11px; border-width: 0; }'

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


# ------------------------------------------------------------------ an expert system for the laptop help desk
import sys as _sys


class Rule:
    """IF all conditions THEN conclusion.   rule.name, rule.conditions (a list), rule.conclusion"""

    def __init__(self, name, conditions, conclusion):
        self.name, self.conditions, self.conclusion = name, list(conditions), conclusion

    def __repr__(self):
        return f"{self.name}: IF {' AND '.join(self.conditions)} THEN {self.conclusion}"


RULES = [
    Rule("R0", ["storage_problem", "update_indexing"], "advice: buy a larger disk"),
    Rule("R1", ["no_lights", "charger_light_off"], "power_fault"),
    Rule("R2", ["power_fault"], "advice: try another charger"),
    Rule("R3", ["fan_spins", "screen_black", "external_monitor_works"], "display_fault"),
    Rule("R4", ["display_fault"], "advice: replace the screen cable"),
    Rule("R5", ["fan_spins", "screen_black", "beeps"], "memory_fault"),
    Rule("R6", ["memory_fault"], "advice: reseat the RAM"),
    Rule("R7", ["boots", "slow", "disk_full"], "storage_problem"),
    Rule("R8", ["storage_problem"], "advice: free disk space"),
    Rule("R9", ["boots", "slow", "high_cpu", "recent_update"], "update_indexing"),
    Rule("R10", ["update_indexing"], "advice: wait one hour after the update"),
    Rule("R11", ["boots", "wifi_off", "others_online"], "wifi_disabled"),
    Rule("R12", ["wifi_disabled"], "advice: switch the wifi on"),
]
CASES = {
    "black screen": ["fan_spins", "screen_black", "external_monitor_works"],
    "slow after update": ["boots", "slow", "disk_full", "high_cpu", "recent_update"],
    "dead": ["no_lights", "charger_light_off"],
    "no wifi": ["boots", "wifi_off"],
    "beeping": ["fan_spins", "screen_black", "beeps", "boots", "wifi_off", "others_online"],
}


class WorkingMemory:
    """The facts that are known now.   fact in memory   memory.add(fact, rule)   memory.facts"""

    def __init__(self, facts):
        self.facts = list(facts)
        self._log, self._budget, self._watch = [], _Budget(50_000), None

    def __contains__(self, fact):
        self._budget.tick()
        depth = 0
        if self._watch is not None:
            f = _sys._getframe(1)
            while f is not None:
                depth += f.f_code is self._watch
                f = f.f_back
        self._log.append(("test", fact, depth))
        return fact in self.facts

    def add(self, fact, rule=None):
        self._budget.tick()
        self._log.append(("add", fact, getattr(rule, "name", "?")))
        if fact not in self.facts:
            self.facts.append(fact)

    def __repr__(self):
        return f"WorkingMemory({self.facts})"


def rules():
    """Show the rules of the help desk."""
    rows = "".join(f"<tr><td><b>{r.name}</b></td><td style='text-align:left'>IF {' AND '.join(r.conditions)}</td>"
                   f"<td style='text-align:left'>THEN <b>{_esc(r.conclusion)}</b></td></tr>" for r in RULES)
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'><table class='c3t'>{rows}</table></div></div>",
               "\n".join(map(repr, RULES)))


import base64 as _b64, zlib as _zlib
_REF_SOURCE = _zlib.decompress(_b64.b64decode("eNqlVU2L2zAQvftXDNmLDcbQ9mYwy25hoZceyt5KCYo9jkUUaZHkmPTjv3dGcmLH3SxNq0MSNKN5857eKA220Bo7CNus605Indpeocthj3tjj1mZAK3VavUkLQIe0B6BM2DojEOojW6kl0Y7EBQXSsFOm0Hn0GsvFWgTs0XTUAZoHKAVtS/gC/reavAdjkgFYQSsoZN04Nn2GLF5tQTeQAVPQjmcdo2N1aUO366EG9Yd7IWvu2S+J9tQqCBateod8SIGnuvHJkHohkmm9WyP26hPPRSTIlmZLDFHqqRGusDJw+nsSqck2R+1TpqwUsmMADccYjepMQLR4U7qLV9UCc6blwtYGy8tskiSpCHzbES9u+aeHLZGqBwcoq5aa76jdujTbHLVR6FDDmwQXqw5ECPK2wdfsFHcTOdB+i4EAsb9yS9EOVQ4J5a3035XkDmDcQNqsiB8lniGxZxuV5iwaAmopa0VlvBASiONxmMOj+PPhyX6ZPr/M3yEf89UQxHfCQ/RgQ26oCyTS94YhqoKKeVyaHgk3jZCHV0AP+EHV/iV3TI2y2uYCwP/tO7gQ8GP0yCO4E20Hkg/enqLfn0Qqsd0t8nJkGKP1L4yfjLuM6kVUsC0IcRMxkypO7TSIz8VhoaJlZVuTbfOyhTAZzXSe+l8PELW1q6Az0ZjnOBxuxPkf794GWNIujDofGTSi/tw9CTsNkX4mYbcbH6jp1ZDvHxtukPkK39+m17agFnFWEHypCsmtMrm18G9jAJScCd1szbtXMFaeNxe/Kl8cmNplugUJsoOVZsDGWSDygy0wS1fynj/16oQ67H/6ozxKvOLl/REeaHlNfJxSH8DYDoFbA==")).decode()
_REF = {}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: forward chaining
def _forward_frames(case, start, adds):
    fired = {}
    frames = []
    for k in range(len(adds) + 1):
        fired = {name: i + 1 for i, (fact, name) in enumerate(adds[:k])}
        new = [fact for fact, _ in adds[:k]]
        rule_rows = "".join(
            f"<tr class='{'now' if k and RULES_BY.get(adds[k - 1][1]) is r else 'yes' if r.name in fired else ''}'>"
            f"<td><b>{r.name}</b></td><td style='text-align:left'>IF {' AND '.join(r.conditions)}</td>"
            f"<td style='text-align:left'>THEN {_esc(r.conclusion)}</td><td>{('fired ' + str(fired[r.name])) if r.name in fired else ''}</td></tr>"
            for r in RULES)
        memory = "".join(f"<div class='c3chip'>{_esc(f)}</div>" for f in start) + "".join(
            f"<div class='c3chip {'c3new' if i == k - 1 else 'c3got'}'>{_esc(f)}</div>" for i, f in enumerate(new))
        html = (f"<div style='display:flex;gap:18px;flex-wrap:wrap'><table class='c3t'><tr><th>rule</th><th>IF</th><th>THEN</th><th></th></tr>{rule_rows}</table>"
                f"<div style='min-width:230px'><b>Working memory</b><br>{memory}</div></div>")
        info = (f"Case '{case}': the observations are in working memory. Press <b>Play</b>." if k == 0 else
                f"Step {k}: {adds[k - 1][1]} fires and adds <b>{_esc(adds[k - 1][0])}</b>.")
        frames.append({"html": html, "info": info})
    if frames:
        frames[-1]["info"] += " No rule can add anything new: finished." if adds else " No rule fires."
    return frames


RULES_BY = {r.name: r for r in RULES}
_CHIP = ("<style>.c3chip{display:block;margin:3px 0;padding:3px 8px;border-radius:12px;background:#eef2f5;font:13px system-ui}"
         ".c3new{background:#dbe8f7;outline:2px solid #1f63ad}.c3got{background:#d6f0e2}</style>")


@_quiet
def check_forward(forward_chain):
    """Runs your forward chaining on five cases and animates the first one."""
    report = _Report("Forward chaining")
    shown = None
    for case, facts in CASES.items():
        memory = WorkingMemory(facts)
        ok, got = _run(report, lambda: forward_chain(RULES, memory))
        if not ok:
            return report.show()
        want = _REF["forward_chain"](RULES, WorkingMemory(facts)).facts
        adds = [(e[1], e[2]) for e in memory._log if e[0] == "add"]
        if shown is None:
            shown = (case, facts, adds)
        if got is not memory:
            report.fail(f"Case '{case}': return the working memory itself.")
            return report.show()
        known = set(facts)
        for fact, name in adds:
            rule = RULES_BY.get(name)
            if rule is None:
                report.fail(f"Case '{case}': you added {_esc(fact)} without a rule. Call <code>memory.add(rule.conclusion, rule)</code>.")
                return report.show()
            missing = [c for c in rule.conditions if c not in known]
            if missing:
                report.fail(f"Case '{case}': {name} fired, but its condition {_esc(missing[0])} was not known yet. A rule fires only when <b>all</b> conditions are in memory.")
                return report.show()
            if fact in known:
                report.fail(f"Case '{case}': {name} added {_esc(fact)} a second time. Fire a rule only if its conclusion is not known yet, or the loop never stops.")
                return report.show()
            known.add(fact)
        if set(memory.facts) != set(want):
            lost = [f for f in want if f not in memory.facts]
            report.fail(f"Case '{case}': {_esc(lost[0])} was never added, but a rule can derive it. Repeat the pass over all rules "
                        "until a whole pass fires nothing: a new fact can make an earlier rule true.")
            shown = (case, facts, adds)
            break
        new = [f for f, _ in adds]
        report.ok(f"Case '{case}': {len(adds)} rules fired → " + (", ".join(_esc(f) for f in new if f.startswith("advice")) or "no advice"))
    report.show()
    if shown:
        case, facts, adds = shown
        frames = _forward_frames(case, facts, adds)
        for f in frames:
            f["html"] = _CHIP + f["html"]
        _player({"view": "frames", "title": f"Forward chaining, case '{case}': what your code did", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 2: backward chaining
_CIRCLE = [Rule("C1", ["b"], "a"), Rule("C2", ["a"], "b"), Rule("C3", ["c"], "a")]


@_quiet
def check_backward(backward_chain):
    """Asks your backward chaining eight questions and animates the search for the first goal."""
    report = _Report("Backward chaining")
    tests = [("black screen", "advice: replace the screen cable"), ("black screen", "advice: reseat the RAM"),
             ("slow after update", "advice: buy a larger disk"), ("dead", "advice: try another charger"),
             ("no wifi", "advice: switch the wifi on"), ("beeping", "fan_spins"), ("beeping", "advice: reseat the RAM")]
    shown = None
    for case, goal in tests:
        memory = WorkingMemory(CASES[case])
        memory._watch = backward_chain.__code__
        ok, got = _run(report, lambda: backward_chain(RULES, memory, goal))
        if not ok:
            return report.show()
        want = _REF["backward_chain"](RULES, WorkingMemory(CASES[case]), goal)
        if shown is None:
            shown = (case, goal, memory._log)
        if got != want:
            report.fail(f"Case '{case}', goal <b>{_esc(goal)}</b>: you returned {_esc(got)}, but it is {want}. " +
                        ("Try every rule whose conclusion is the goal, and prove <b>all</b> its conditions with backward_chain."
                         if want else "A rule helps only if all its conditions can be proved."))
            shown = (case, goal, memory._log)
            break
        tested = [e[1] for e in memory._log if e[0] == "test"]
        report.ok(f"Case '{case}': {_esc(goal)}? {got} ({_n(len(tested), 'fact')} looked up)")
    else:
        memory = WorkingMemory(["c0"])
        memory._watch = backward_chain.__code__
        try:
            ok, got = _run(report, lambda: backward_chain(_CIRCLE, memory, "a"))
        except RecursionError:
            ok, got = False, None
            report.fail("Rules C1: b → a and C2: a → b form a circle, and your search went round it forever (RecursionError). "
                        "Pass the set of goals you are already trying, <code>seen</code>, and return False for a goal in it.")
        if ok and got is not False:
            report.fail(f"With the circle b → a, a → b and no facts, the goal a cannot be proved, but you returned {_esc(got)}.")
        elif ok:
            report.ok("A circle of rules (b → a, a → b) does not trap your search.")
    report.show()
    if shown:
        case, goal, log = shown
        tests_ = [e for e in log if e[0] == "test"]
        base = min((d for _, _, d in tests_), default=1)
        rows, infos = [], [f"Case '{case}': prove <b>{_esc(goal)}</b>. Press <b>Play</b>."]
        known = set(CASES[case])
        for _, fact, depth in tests_:
            provable = _REF["backward_chain"](RULES, WorkingMemory(CASES[case]), fact)
            mark = "✓ known fact" if fact in known else ("✓ provable" if provable else "✗ cannot be proved")
            cls = "yes" if provable else "no"
            rows.append(f"<tr class='{cls}'><td style='text-align:left;padding-left:{10 + 26 * (depth - base)}px'>{_esc(fact)}</td><td>{mark}</td></tr>")
            rules_for = [r.name for r in RULES if r.conclusion == fact]
            infos.append(f"Is <b>{_esc(fact)}</b> known? " + ("Yes, it is an observation." if fact in known else
                         f"No. Rules that conclude it: {', '.join(rules_for) or 'none'}."))
        _player({"view": "frames", "title": f"Backward chaining for '{goal}': what your code asked",
                 "pre": "<table class='c3t'><tr><th>goal (indented: a condition of the goal above)</th><th></th></tr>",
                 "rows": rows, "mid": "</table>", "post": "", "infos": infos, "speed": "slow"})


# ------------------------------------------------------------------ Part 3: frames and inheritance
_FRAMES = {
    "Device": {"has_battery": False, "can_install_apps": True, "warranty_years": 1},
    "Laptop": {"is_a": "Device", "has_battery": True, "has_keyboard": True},
    "Tablet": {"is_a": "Device", "has_battery": True, "has_keyboard": False},
    "Desktop": {"is_a": "Device", "has_keyboard": True},
    "Chromebook": {"is_a": "Laptop", "can_install_apps": False},
    "Gaming laptop": {"is_a": "Laptop", "warranty_years": 2},
    "Ram's laptop": {"is_a": "Chromebook", "owner": "Ram"},
    "Sita's laptop": {"is_a": "Gaming laptop", "owner": "Sita"},
    "Lab PC 07": {"is_a": "Desktop", "location": "Lab 2"},
}
_POS = {"Device": (330, 30), "Laptop": (170, 110), "Tablet": (330, 110), "Desktop": (490, 110), "Chromebook": (90, 190),
        "Gaming laptop": (250, 190), "Ram's laptop": (90, 270), "Sita's laptop": (250, 270), "Lab PC 07": (490, 190)}


class FrameBase:
    """Frames with slots.   kb.slots(frame) -> the dict of the slots written in this frame only (is_a: the parent)"""

    def __init__(self):
        self._log, self._budget = [], _Budget(10_000)

    def slots(self, frame):
        self._budget.tick()
        self._log.append(frame)
        return dict(_FRAMES[frame])

    @property
    def frames(self):
        return list(_FRAMES)


def _net(visited, answer_at=None):
    edges = "".join(f"<line x1='{_POS[f][0]}' y1='{_POS[f][1] - 14}' x2='{_POS[s['is_a']][0]}' y2='{_POS[s['is_a']][1] + 14}' "
                    f"stroke='{'#1f63ad' if f in visited and s['is_a'] in visited else '#9fb3c4'}' stroke-width='{3 if f in visited and s['is_a'] in visited else 1.5}' marker-end='url(#arr)'/>"
                    for f, s in _FRAMES.items() if "is_a" in s)
    nodes = ""
    for f, (x, y) in _POS.items():
        fill = "#d6f0e2" if f == answer_at else "#dbe8f7" if f in visited else "#fff"
        local = ", ".join(f"{k}: {v}" for k, v in _FRAMES[f].items() if k != "is_a")
        nodes += (f"<g><rect x='{x - 72}' y='{y - 14}' width='144' height='28' rx='6' fill='{fill}' stroke='#21374e'/>"
                  f"<text x='{x}' y='{y + 5}' text-anchor='middle' font-weight='700'>{_esc(f)}</text>"
                  f"<title>{_esc(local)}</title></g>")
    return (f"<svg width='600' height='300' style='font:12px system-ui'><defs><marker id='arr' markerWidth='8' markerHeight='8' refX='7' refY='4' orient='auto'>"
            f"<path d='M0,0 L8,4 L0,8 z' fill='#9fb3c4'/></marker></defs>{edges}{nodes}</svg>")


def frames_net():
    """Show the frames: an arrow means is_a. Hover over a frame to see its own slots."""
    rows = "".join(f"<tr><td><b>{_esc(f)}</b></td><td style='text-align:left'>{_esc(', '.join(f'{k}: {v}' for k, v in s.items()))}</td></tr>" for f, s in _FRAMES.items())
    _show_html(f"<style>{_PLAYER_CSS}</style><div class='c3p'><div class='c3p-frame'>{_net(set())}<table class='c3t'>{rows}</table></div></div>", "frames")


@_quiet
def check_frames(get_value, is_kind_of):
    """Asks your functions about the devices and animates the walk up the is_a chain for one question."""
    report = _Report("Frames and inheritance")
    tests = [("Ram's laptop", "owner"), ("Ram's laptop", "has_battery"), ("Ram's laptop", "can_install_apps"),
             ("Sita's laptop", "warranty_years"), ("Lab PC 07", "has_battery"), ("Tablet", "has_keyboard"), ("Laptop", "colour")]
    shown = None
    for frame, slot in tests:
        kb = FrameBase()
        ok, got = _run(report, lambda: get_value(kb, frame, slot))
        if not ok:
            return report.show()
        want = _REF["get_value"](FrameBase(), frame, slot)
        if (frame, slot) == ("Ram's laptop", "can_install_apps") or shown is None:
            shown = (frame, slot, list(kb._log), got)
        if got != want or type(got) is not type(want):
            report.fail(f"{_esc(frame)} . {slot}: you returned {_esc(repr(got))}, but it is {_esc(repr(want))}. " +
                        ("Walk up: look in the frame first, then in its is_a parent, and so on. The <b>nearest</b> value wins: a Chromebook overrides the Device default."
                         if want is not None else "No frame on the chain has this slot: return None."))
            shown = (frame, slot, list(kb._log), got)
            break
        report.ok(f"{_esc(frame)} . {slot} = {_esc(repr(got))} (looked at {_n(len(kb._log), 'frame')})")
    else:
        for frame, cat in [("Ram's laptop", "Laptop"), ("Ram's laptop", "Device"), ("Tablet", "Laptop"), ("Lab PC 07", "Lab PC 07")]:
            ok, got = _run(report, lambda: is_kind_of(FrameBase(), frame, cat))
            if not ok:
                return report.show()
            want = _REF["is_kind_of"](FrameBase(), frame, cat)
            if got != want:
                report.fail(f"is_kind_of({_esc(frame)}, {cat}): you returned {_esc(got)}, but it is {want}. Follow is_a up to the top; a frame is also a kind of itself.")
                break
        else:
            report.ok("is_kind_of is right, also through two is_a steps and for the frame itself.")
    report.show()
    if shown:
        frame, slot, log, got = shown
        frames = [{"html": _net(set()), "info": f"Question: <b>{_esc(frame)} . {slot}</b>? Press <b>Play</b>."}]
        for k in range(1, len(log) + 1):
            here = log[k - 1]
            has = slot in _FRAMES.get(here, {})
            frames.append({"html": _net(set(log[:k]), here if has else None),
                           "info": f"Look in <b>{_esc(here)}</b>: " + (f"it has {slot} = {_esc(_FRAMES[here][slot])}. Done." if has else
                                   f"no {slot} here" + (f", go up to {_FRAMES[here]['is_a']}." if "is_a" in _FRAMES.get(here, {}) else ", and there is no parent.")) })
        _player({"view": "frames", "title": f"Inheritance: {frame} . {slot}, what your code looked at", "frames": frames, "speed": "slow"})

