"""Tools for Chapter 6, Lab 1: the problem, the checks and the animation.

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


# ------------------------------------------------------------------ neural networks from scratch, with numpy
import numpy as np


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def bce_loss(out, y):
    """The mean binary cross-entropy of the outputs out (probabilities) and the labels y (0 or 1)."""
    out = np.clip(out, 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(out) + (1 - y) * np.log(1 - out)))


def init_params(hidden=8, seed=0):
    """Small random weights for the network 2 -> hidden -> 1."""
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, 1, (2, hidden)), "b1": np.zeros(hidden),
            "W2": rng.normal(0, 1, (hidden, 1)) * 0.5, "b2": np.zeros(1)}


def review_data():
    """40 pull requests: x[0] = test coverage, x[1] = size of the change (both scaled to -1 .. 1). y = 1: accepted."""
    rng = np.random.default_rng(3)
    X = rng.uniform(-1, 1, (60, 2))
    score = X[:, 0] - 0.6 * X[:, 1] - 0.1
    keep = np.abs(score) > 0.15                          # a clear margin: the classes can be separated by a line
    X = X[keep][:40]
    return X.round(2), (X[:, 0] - 0.6 * X[:, 1] - 0.1 > 0).astype(int)


GATES = {name: (np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype=float), np.array(out))
         for name, out in [("AND", [0, 0, 0, 1]), ("OR", [0, 1, 1, 1]), ("XOR", [0, 1, 1, 0])]}


def xor_data(n=160, seed=1):
    """Four clouds: top right and bottom left are class 0, the other two class 1. No line can separate them."""
    rng = np.random.default_rng(seed)
    centres = np.array([[1, 1], [-1, -1], [1, -1], [-1, 1]]) * 1.1
    labels = np.array([0, 0, 1, 1])
    k = rng.integers(0, 4, n)
    X = centres[k] + rng.normal(0, 0.38, (n, 2))
    return X, labels[k].reshape(-1, 1).astype(float)


def _grid(xr, yr, res):
    xs, ys = np.linspace(*xr, res), np.linspace(*yr, res)
    gx, gy = np.meshgrid(xs, ys)          # row r = y value r (from the bottom)
    return np.c_[gx.ravel(), gy.ravel()]


def _field_of(fn, xr, yr, res=40):
    """The map as a string, one printable character per cell: chr(35 + level), level 0 .. 90 (small for the notebook file)."""
    return "".join(chr(35 + int(round(90 * min(1.0, max(0.0, float(v)))))) for v in fn(_grid(xr, yr, res)))


def show_data(name="review"):
    """Show a data set: 'review' (pull requests), 'xor'."""
    X, y = review_data() if name == "review" else xor_data()
    y = np.ravel(y)
    xr = yr = [-1.2, 1.2] if name == "review" else [-2.4, 2.4]
    _player({"view": "field", "title": f"Data set '{name}': orange = class 1, blue = class 0", "res": 2, "field": [50] * 4,
             "xr": xr, "yr": yr, "points": [[float(a), float(b), int(c)] for (a, b), c in zip(X, y)], "infos": [""]})


import base64 as _b64, zlib as _zlib
_REF_SOURCE = _zlib.decompress(_b64.b64decode("eNqNVk1v20YQvetXTJVDSZtiRKYBYhcK6kt7LBAYsGHBEZbkWCIsLpndlSg76O/qvb+sM7tLirTsNjrY+zVv3ryZ2WVZNbUyIHdV8wRCg2wmk0mBD9AoLMrcBG0EWQSH8HIC9JtOpwmUD9DCP3/DAc4hg88wjwC3GmEe07Y9ptDslAR7VDZxUVucQ9gZ+PPelVGilKsGVY6NUbUMbiN4Isymzjd6kRL8Vi3mcXLkcL1BOJ6HLQolS7kGtdtiDF+cd0OHtqU2UD+ADSO8BGHssjaCghayAPFgUAHuUT0BHkTVEEAXBdvAggN4RlXr4DbWG9HgMrkPIwp2Dq//3kESew9taTZgjS3ghtjU5GgBy6CN87p5CkLmdW93H2oFKyglKCHXGLjwfcz8q8haPKIm83m/yEaHCMjbGg0bP5eN1Y+CfZNfGkMtsYvXa8C61PRHTYaHUSnysOgczE7q4iX2hxjOE5IHyGyWjLBawmmpBLYKzjzwGRXR2zx/iaGq9+gzKXGExqnJRmij7V6t84X39dNQt0E6YtE0KItglJKwP0klfFSeIN7Udcj8YwwC2k1N6to82kqod1RzHdg4FoXicdg5nppvEEpyK1QRNEKJSkdwe+yE390WNEJrLnSWSqJpa/UIKcw+E1JRoITACLkJeSGBQJfrqi6LcNQqxK7ZuabgaS7yzbEV7hJS+xZ+A0dhOb1JpvckfjfNaGoPXiWuY9hdcJc4Ge9SWqSdgXk6Nk87cz7p6QV3aTjU5CqN4Pv0KpleElYE06uUR+lfXqRM5I9jlewtYuM46vWHEkWJ0vRiVSgkZKUU1Jc5Naqe0a6iOrCt5S4Gi4jUJL0ekuXw18G8izxy9K3HJRO9j/pJF2BhtQjo4Ix6FN4T0o/83nWikGgjlg70xgkcX5PE5MEtZrxIs1jvqkAcSr2YOz0LmyRmMk5IfO0p2m06dAZBQjx5dAZp+H8UOec/B88hWbOZLYHn8Kunc2NLyFNMPEVHJDmh6FP+nevskm0p35kdZjy8Se1qyqt2mPVl4B6Tatv4V8TV/+LT4D2Zdy/Kxwg0YkFOT+oDCtQ5/69dd7heLoQRZGJGjdNXh+6bp3t27Lh2nenfGCbRl5FTnzQoZWlWbhY4xo6aU4Mh7L2//LGXglrZVx7ZnF4e/TmH291/WY4rXgms+dPgClyTKOz+P1ts9CRJUoQJuoOXo8vOlxwfuSfQ0XTmrnPr0C0Ny6Fz63j7hK+LlTbY8IPEZpzaYzr/lPzYY8MJWL9I7cuvlXbo3YOLQlQv4On2Nshe6JlAIxKqows3THl4ccGVphcJzj69zuOKMGMHAyXVDPB76j4Vqgj2roh+hV1T2BPuSlbHepPYQtuTtzjLqeH7lPpuuFZNWV9LkqIaLJ67vrY7oQ942Mj2TvTl26mmh8j7Hjk9Iu/HyGmPzJfHKXKpQH/bCYUOuVpt6ONsMaT5fkCTQY6hhqeXT1bS12teK4W5KWtpMfdjzP0YM32B+WotOFpkRW+a/qZMYDH5Q5aSHE7+BeroF7M=")).decode()
_REF = {"sigmoid": sigmoid, "bce_loss": bce_loss, "init_params": init_params, "np": np}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: the perceptron
@_quiet
def check_predict(predict):
    report = _Report("predict")
    for w, b, x, want in [([1, 1], -1.5, [1, 1], 1), ([1, 1], -1.5, [1, 0], 0), ([2, -1], 0, [1, 2], 0), ([0.5, 0.5], 0, [-1, -1], 0),
                          ([1, 0], -0.5, [0.7, 9], 1)]:
        ok, got = _run(report, lambda: predict(np.array(w, float), b, np.array(x, float)))
        if not ok:
            return report.show()
        if got != want:
            report.fail(f"predict(w={w}, b={b}, x={x}): w · x + b = {np.dot(w, x) + b:g}, so the answer is {want}, but you returned {_esc(got)}. "
                        "Return 1 only when w · x + b is <b>greater</b> than 0.")
            return report.show()
    report.ok("Five points, also one exactly on the line (w · x + b = 0 gives 0).")
    report.show()


@_quiet
def check_perceptron(train_perceptron):
    """Trains your perceptron on the pull requests and on three logic gates, and animates how the line moves."""
    report = _Report("Perceptron")
    X, y = review_data()
    ok, hist = _run(report, lambda: train_perceptron(X, y, epochs=20, lr=0.1))
    if not ok:
        return report.show()
    ref = _REF["train_perceptron"](X, y, epochs=20, lr=0.1)
    try:
        mine = [(np.asarray(w, float), float(b)) for w, b in hist]
    except Exception:
        report.fail("Return a list of pairs (w, b): the start, and one pair after every example.")
        return report.show()
    for i, ((w1, b1), (w2, b2)) in enumerate(zip(mine, ref)):
        if not (np.allclose(w1, w2) and abs(b1 - b2) < 1e-9):
            if i == 0:
                report.fail(f"The first pair must be the start: w = [0, 0], b = 0. You have w = {w1}, b = {b1}.")
            else:
                d_mine, d_ref = mine[i][0] - mine[i - 1][0], ref[i][0] - ref[i - 1][0]
                db_mine, db_ref = mine[i][1] - mine[i - 1][1], ref[i][1] - ref[i - 1][1]
                if np.allclose(d_mine, -d_ref) and np.any(d_ref):
                    why = "Your line moved the wrong way: error = target − prediction, and w = w + lr · error · x."
                elif np.allclose(d_mine, d_ref) and db_ref and not db_mine:
                    why = "w changed correctly, but b did not: also b = b + lr · error."
                elif np.any(d_mine) and not np.any(d_ref):
                    why = "The prediction was right here, so nothing should change (error = 0)."
                else:
                    why = "After every example: error = target − predict(w, b, x); then w and b change by lr · error · x and lr · error."
                report.fail(f"Pair {i + 1} (after example {(i - 1) % len(X) + 1} of epoch {(i - 1) // len(X) + 1}): you have w = {np.round(w1, 3)}, "
                            f"b = {b1:.3f}, but it should be w = {np.round(w2, 3)}, b = {b2:.3f}. {why}")
            _perceptron_movie(X, y, mine[:i + 1], "Perceptron: what your code did, up to the first difference")
            return report.show()
    if len(mine) != len(ref):
        report.fail(f"You returned {len(mine)} pairs, but {len(ref)} were expected. Append (w, b) after <b>every</b> example, "
                    "and stop after the first epoch without a mistake.")
        return report.show()
    epochs = (len(ref) - 1) // len(X)
    report.ok(f"Pull requests: the line separates all 40 after {epochs} epochs ({len(ref) - 1} examples).")
    for gate, (Xg, yg) in GATES.items():
        ok, hist = _run(report, lambda: train_perceptron(Xg, yg, epochs=25, lr=0.1))
        if not ok:
            return report.show()
        w, b = hist[-1]
        right = sum(_REF["predict"](np.asarray(w), b, x) == t for x, t in zip(Xg, yg))
        if gate == "XOR":
            if len(hist) != 25 * 4 + 1:
                report.fail(f"XOR: there is no line, so training must stop after 25 epochs (101 pairs). You returned {len(hist)}.")
                return report.show()
            report.info(f"XOR: after 25 epochs still only {right} of 4 right. No line can separate XOR: Part 2 needs a hidden layer.")
        else:
            report.ok(f"{gate}: {right} of 4 right after {(len(hist) - 1) // 4} epochs.")
    report.show()
    _perceptron_movie(X, y, mine, "Perceptron on the pull requests: what your code did")


def _perceptron_movie(X, y, hist, title):
    xr = yr = [-1.2, 1.2]
    step = max(1, len(hist) // 150)
    picks = list(range(0, len(hist), step))
    if picks[-1] != len(hist) - 1:
        picks.append(len(hist) - 1)
    fields, infos, wrong = [], [], []
    for i in picks:
        w, b = hist[i]
        fields.append(_field_of(lambda G: (G @ w + b > 0).astype(float), xr, yr))
        bad = int(sum((np.dot(w, x) + b > 0) != t for x, t in zip(X, y)))
        wrong.append(bad)
        where = "start" if i == 0 else f"epoch {(i - 1) // len(X) + 1}, example {(i - 1) % len(X) + 1}"
        infos.append(f"{where} · w = [{w[0]:.2f}, {w[1]:.2f}], b = {b:.2f} · <b>{bad}</b> of {len(X)} on the wrong side")
    _player({"view": "field", "title": title, "res": 40, "fields": fields, "xr": xr, "yr": yr, "contour": True,
             "points": [[float(a), float(c), int(t)] for (a, c), t in zip(X, y)], "infos": infos,
             "chart": {"series": [{"name": "wrong side", "values": wrong, "colour": "#c0392b"}], "xlabel": "step", "low": 0},
             "legend": "x: test coverage → · y: size of the change ↑ · orange = accepted, blue = rejected · the line: w · x + b = 0"})


# ------------------------------------------------------------------ Part 2: a multilayer perceptron with backpropagation
def _example_params(hidden=5, seed=7):
    rng = np.random.default_rng(seed)
    return {"W1": rng.normal(0, 1, (2, hidden)), "b1": rng.normal(0, .5, hidden),
            "W2": rng.normal(0, 1, (hidden, 1)), "b2": rng.normal(0, .5, 1)}


@_quiet
def check_forward(forward):
    report = _Report("Forward pass")
    params = _example_params()
    X, _ = xor_data(6, seed=4)
    ok, got = _run(report, lambda: forward(params, X))
    if not ok:
        return report.show()
    want, cache = _REF["forward"](params, X)
    if not (isinstance(got, tuple) and len(got) == 2 and isinstance(got[1], dict)):
        report.fail("Return two things: the output A2 and a dict cache, for example <code>return A2, {\"A1\": A1, \"A2\": A2}</code>.")
        return report.show()
    out, c = got
    out = np.asarray(out)
    if out.shape != want.shape:
        report.fail(f"The output has the shape {out.shape}, but it must be {want.shape}: one probability per example. Use X @ W1 (not W1 @ X).")
    elif not np.allclose(out, want, atol=1e-6):
        hint = ("Your outputs are not between 0 and 1: use sigmoid at the end." if out.min() < 0 or out.max() > 1 else
                "Use tanh in the hidden layer and sigmoid at the output, and add b1 and b2.")
        report.fail(f"For the first example the output is {float(out[0, 0]):.4f}, but it should be {want[0, 0]:.4f}. {hint}")
    elif "A1" not in c or not np.allclose(c["A1"], cache["A1"]):
        report.fail("The cache must contain A1 = tanh(X @ W1 + b1): backward needs it.")
    else:
        report.ok(f"6 examples, 5 hidden units: the outputs and A1 are right, for example {float(out[0, 0]):.4f}.")
    report.show()


@_quiet
def check_backward(backward):
    """Compares your gradients with numerical gradients: (L(p + h) − L(p − h)) / 2h for every single number."""
    report = _Report("Backpropagation")
    params = _example_params()
    X, y = xor_data(8, seed=5)
    _, cache = _REF["forward"](params, X)
    ok, grads = _run(report, lambda: backward(params, X, y, {k: v.copy() for k, v in cache.items()}))
    if not ok:
        return report.show()
    if not isinstance(grads, dict):
        report.fail("Return a dict with the gradients: <code>{\"W1\": dW1, \"b1\": db1, \"W2\": dW2, \"b2\": db2}</code>.")
        return report.show()

    def loss(p):
        return bce_loss(_REF["forward"](p, X)[0], y)
    h = 1e-5
    for name in ["W2", "b2", "W1", "b1"]:
        num = np.zeros_like(params[name])
        for idx in np.ndindex(params[name].shape):
            p1 = {k: v.copy() for k, v in params.items()}
            p2 = {k: v.copy() for k, v in params.items()}
            p1[name][idx] += h
            p2[name][idx] -= h
            num[idx] = (loss(p1) - loss(p2)) / (2 * h)
        mine = np.asarray(grads.get(name, np.nan), float)
        if mine.shape != num.shape:
            report.fail(f"d{name} has the shape {mine.shape}, but {name} has the shape {num.shape}. The gradient has the shape of its parameter."
                        + (" For b, sum over the examples: <code>.sum(axis=0)</code>." if name.startswith("b") else " Check the transposes: dW2 = A1.T @ dZ2."))
            return report.show()
        err = np.max(np.abs(mine - num)) / (np.max(np.abs(num)) + 1e-12)
        if err > 1e-4:
            ratio = np.sum(mine * num) / (np.sum(num * num) + 1e-12)
            if abs(ratio - X.shape[0]) < 0.05 * X.shape[0]:
                why = f"Yours is {X.shape[0]} times too large: the loss is a mean, so divide dZ2 by n."
            elif abs(ratio + 1) < 0.05:
                why = "Yours has the wrong sign: dZ2 = A2 − y."
            elif name in ("W1", "b1"):
                why = "The output layer is right, so look at the hidden layer: dZ1 = (dZ2 @ W2.T) * (1 − A1²)."
            else:
                why = "dZ2 = (A2 − y) / n, dW2 = A1.T @ dZ2, db2 = dZ2.sum(axis=0)."
            report.fail(f"d{name} differs from the numerical gradient (relative error {err:.2g}). {why}")
            return report.show()
        report.ok(f"d{name} agrees with the numerical gradient (relative error {err:.1e}).")
    report.show()


@_quiet
def check_train_mlp(train_mlp):
    """Trains your network on the XOR clouds and animates the decision boundary while it learns."""
    report = _Report("Training the network")
    X, y = xor_data()
    snaps = []
    original = _with_spy(train_mlp, "backward", snaps, copy=lambda a: ({k: np.array(v, float) for k, v in a[0].items()},))
    if original is None:
        report.missing("Write and run <code>backward</code> first: train_mlp calls it.")
        return report.show()
    try:
        ok, got = _run(report, lambda: train_mlp(X, y, hidden=8, epochs=2000, lr=0.5), guard=False)
    finally:
        _restore(train_mlp, "backward", original)
    if not ok:
        return report.show()
    try:
        params, losses = got
        losses = [float(l) for l in losses]
    except Exception:
        report.fail("Return two things: the parameters and the list of losses, <code>return params, losses</code>.")
        return report.show()
    if len(losses) != 2000:
        report.fail(f"The list has {len(losses)} losses, but there were 2000 epochs: append the loss once per epoch.")
        return report.show()
    if not snaps:
        report.fail("Your train_mlp never called <code>backward</code>.")
        return report.show()
    acc = float(np.mean((_REF["forward"](params, X)[0] > 0.5) == y))
    if losses[-1] > losses[0] * 0.5:
        report.fail(f"The loss went only from {losses[0]:.3f} to {losses[-1]:.3f}. Subtract lr · gradient from every parameter: "
                    "<code>params[name] = params[name] - lr * grads[name]</code>.")
    elif acc < 0.9:
        report.fail(f"Only {acc:.0%} of the points are right after training.")
    else:
        report.ok(f"Loss from {losses[0]:.3f} down to {losses[-1]:.3f}. {acc:.0%} of the 160 points are on the right side.")
        report.info("The perceptron could not learn XOR. The hidden layer bends the boundary.")
    report.show()
    xr = yr = [-2.4, 2.4]
    picks = sorted(set(list(range(0, min(200, len(snaps)), 5)) + list(range(200, len(snaps), 40)) + [len(snaps) - 1]))
    fields, infos, cursor = [], [], []
    for i in picks:
        p = snaps[i][0][0]
        fields.append(_field_of(lambda G: _REF["forward"](p, G)[0].ravel(), xr, yr))
        infos.append(f"Epoch {i + 1} · loss {losses[min(i, len(losses) - 1)]:.3f}")
        cursor.append(i)
    _player({"view": "field", "title": "Your network learning XOR: the colour is the output probability", "res": 40, "fields": fields,
             "xr": xr, "yr": yr, "contour": True, "points": [[float(a), float(b), int(c)] for (a, b), c in zip(X, y.ravel())],
             "infos": infos, "chart": {"series": [{"name": "loss", "values": [round(l, 4) for l in losses[::10]], "colour": "#1f63ad"}],
                                       "xlabel": "epoch (× 10)", "low": 0, "cursor": [c // 10 for c in cursor]},
             "legend": "orange = class 1, blue = class 0 · the line is where the output is 0.5"})


# ------------------------------------------------------------------ Part 3: gradient descent and Adam
_ROT = np.array([[np.cos(0.61), -np.sin(0.61)], [np.sin(0.61), np.cos(0.61)]])
_A = _ROT @ np.diag([10.0, 0.25]) @ _ROT.T           # a long, narrow, tilted valley: 40 times steeper across than along
_START = np.array([-2.6, 2.4])


def valley_loss(w):
    return float(0.5 * w @ _A @ w)


def valley_grad(w):
    return _A @ w


@_quiet
def check_gd_step(gd_step):
    report = _Report("Gradient descent step")
    ok, got = _run(report, lambda: gd_step(np.array([1.0, 2.0]), np.array([0.5, -1.0]), 0.1))
    if not ok:
        return report.show()
    if not np.allclose(got, [0.95, 2.1]):
        report.fail(f"gd_step([1, 2], grad=[0.5, −1], lr=0.1) should be [0.95, 2.1], you returned {_esc(got)}. Go <b>against</b> the gradient: w − lr · grad.")
    else:
        report.ok("gd_step([1, 2], grad=[0.5, −1], lr=0.1) = [0.95, 2.1]")
    report.show()


@_quiet
def check_adam_step(adam_step):
    report = _Report("Adam step")
    w, state = _START.copy(), {"m": np.zeros(2), "v": np.zeros(2), "t": 0}
    rw, rstate = _START.copy(), {"m": np.zeros(2), "v": np.zeros(2), "t": 0}
    for i in range(30):
        g = valley_grad(w)
        ok, w_new = _run(report, lambda: adam_step(w, g, state, 0.3), guard=False)
        if not ok:
            return report.show()
        rw = _REF["adam_step"](rw, valley_grad(rw), rstate, 0.3)
        w = np.asarray(w_new, float)
        if not np.allclose(w, rw, atol=1e-8):
            if state.get("t", 0) == 0:
                why = "state['t'] is still 0: add 1 to it at the start of every step."
            elif i == 0 and np.allclose(np.abs(w - _START), 0.03 * np.abs(np.sign(g)), atol=1e-3):
                why = "Your first step has the size 0.03, not 0.3: did you forget the bias correction m / (1 − β1<sup>t</sup>) and v / (1 − β2<sup>t</sup>)?"
            else:
                why = "m = β1·m + (1 − β1)·g, v = β2·v + (1 − β2)·g², the bias correction, then w − lr · m̂ / (√v̂ + ε). Store m, v, t in state."
            report.fail(f"Step {i + 1}: you have w = {np.round(w, 5)}, but it should be {np.round(rw, 5)}. {why}")
            return report.show()
    report.ok(f"30 steps on the valley are right. Start {_START}, after 30 steps {np.round(w, 3)}.")
    report.show()


@_quiet
def race_optimizers(gd_step, adam_step, steps=60, lr_gd=0.18, lr_adam=0.3):
    """Both optimizers start at the same point of the valley. Watch their paths."""
    xr, yr = [-3.2, 3.2], [-3.2, 3.2]
    grid = _grid(xr, yr, 50)
    values = 0.5 * np.einsum("ij,jk,ik->i", grid, _A, grid)
    top = np.log1p(values).max()
    field = [int(100 * np.log1p(v) / top) for v in values]
    paths, losses = {}, {}
    for name, fn in [("gd", lambda w, g, s: gd_step(w, g, lr_gd)), ("adam", lambda w, g, s: adam_step(w, g, s, lr_adam))]:
        report = _Report(name)
        w, state, path = _START.copy(), {"m": np.zeros(2), "v": np.zeros(2), "t": 0}, [_START.copy()]
        for _ in range(steps):
            ok, w = _run(report, lambda: np.asarray(fn(w, valley_grad(w), state), float), guard=False)
            if not ok:
                return report.show()
            path.append(w)
        paths[name], losses[name] = path, [valley_loss(p) for p in path]
    infos = [f"Step {k} · gradient descent: loss {losses['gd'][k]:.3f} · Adam: loss {losses['adam'][k]:.3f}" for k in range(steps + 1)]
    _player({"view": "field", "title": "Gradient descent (red) and Adam (blue) in a narrow valley", "res": 50, "field": field, "cmap": "height",
             "xr": xr, "yr": yr, "mark": [0, 0], "infos": infos,
             "trails": [{"pts": [[float(a), float(b)] for a, b in paths["gd"]], "colour": "#c0392b"},
                        {"pts": [[float(a), float(b)] for a, b in paths["adam"]], "colour": "#1f63ad"}],
             "chart": {"series": [{"name": "GD", "values": [round(np.log10(l + 1e-6), 3) for l in losses["gd"]], "colour": "#c0392b"},
                                  {"name": "Adam", "values": [round(np.log10(l + 1e-6), 3) for l in losses["adam"]], "colour": "#1f63ad"}],
                       "xlabel": "step (y: log10 of the loss)"},
             "legend": "Dark = high loss, light = low · ★ the minimum", "speed": "slow"})

