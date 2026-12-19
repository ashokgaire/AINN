"""Tools for Chapter 6, Lab 2: the problem, the checks and the animation.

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


# ------------------------------------------------------------------ which source files will have a bug? Evaluate a network honestly.
import numpy as np

FEATURES = ["lines of code", "complexity", "changes last month", "authors", "test coverage"]


def bug_data(n=600, noise_features=0, seed=0):
    """n source files. X: the five metrics, scaled (mean 0, sd 1), plus noise_features columns of pure noise.
    y = 1: a bug was reported in this file within three months (about one file in five)."""
    rng = np.random.default_rng(seed)
    Z = rng.normal(0, 1, (n, 5))
    logit = 0.5 * Z[:, 0] + 1.3 * Z[:, 1] + 1.1 * Z[:, 2] + 0.6 * Z[:, 3] - 1.2 * Z[:, 4] - 2.0 + 0.8 * Z[:, 1] * Z[:, 2]
    y = (rng.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    X = np.c_[Z, rng.normal(0, 1, (n, noise_features))] if noise_features else Z
    return X.round(3), y


class _Net:
    """A small network: inputs -> hidden (tanh) -> 1 (sigmoid), trained with Adam on all the data."""

    def __init__(self, inputs, hidden, seed):
        rng = np.random.default_rng(seed)
        self.p = {"W1": rng.normal(0, 1 / np.sqrt(inputs), (inputs, hidden)), "b1": np.zeros(hidden),
                  "W2": rng.normal(0, 1 / np.sqrt(hidden), (hidden, 1)), "b2": np.zeros(1)}
        self.rng = rng

    def proba(self, X):
        A1 = np.tanh(X @ self.p["W1"] + self.p["b1"])
        return (1 / (1 + np.exp(-(A1 @ self.p["W2"] + self.p["b2"])))).ravel()

    def __call__(self, X, threshold=0.5):
        return (self.proba(X) >= threshold).astype(int)


def _loss(net, X, y):
    out = np.clip(net.proba(X), 1e-9, 1 - 1e-9)
    return float(-np.mean(y * np.log(out) + (1 - y) * np.log(1 - out)))


def train_network(X, y, hidden=16, epochs=300, lr=0.02, l2=None, lam=0.0, dropout=None, p=0.0, seed=0, X_val=None, y_val=None):
    """Train the ready network. l2 and dropout: your functions from Part 3 (or None). Returns the network;
    net(X) gives predictions 0/1, net.proba(X) probabilities, net.history the losses (train, validation) of every epoch."""
    net = _Net(X.shape[1], hidden, seed)
    m = {k: np.zeros_like(v) for k, v in net.p.items()}
    v = {k: np.zeros_like(v) for k, v in net.p.items()}
    yy = y.reshape(-1, 1).astype(float)
    net.history = []
    for t in range(1, epochs + 1):
        raw = np.tanh(X @ net.p["W1"] + net.p["b1"])
        A1, mask = raw, None
        if dropout is not None and p > 0:
            A1, mask = dropout(raw, p, net.rng)             # your function: switch units off while training
        A2 = 1 / (1 + np.exp(-(A1 @ net.p["W2"] + net.p["b2"])))
        dZ2 = (A2 - yy) / len(X)
        g = {"W2": A1.T @ dZ2, "b2": dZ2.sum(0)}
        dA1 = dZ2 @ net.p["W2"].T
        if mask is not None:
            dA1 = dA1 * mask / (1 - p)
        dZ1 = dA1 * (1 - raw ** 2)
        g["W1"], g["b1"] = X.T @ dZ1, dZ1.sum(0)
        if l2 is not None and lam > 0:
            _, extra = l2(net.p, lam)
            g = {k: g[k] + extra[k] for k in g}
        for k in net.p:
            m[k] = 0.9 * m[k] + 0.1 * g[k]
            v[k] = 0.999 * v[k] + 0.001 * g[k] ** 2
            net.p[k] = net.p[k] - lr * (m[k] / (1 - 0.9 ** t)) / (np.sqrt(v[k] / (1 - 0.999 ** t)) + 1e-8)
        net.history.append((_loss(net, X, y), _loss(net, X_val, y_val) if X_val is not None else None))
    return net


def quick_model(X, y):
    """A ready train_fn for cross-validation: trains the network and returns it (a function X -> predictions 0/1)."""
    return train_network(X, y, hidden=8, epochs=150, lr=0.03)


import base64 as _b64, zlib as _zlib
_REF_SOURCE = _zlib.decompress(_b64.b64decode("eNp9Vk1v4zYQvftXTN2L5CiqnWMKbxEUyLFYtAG6gGEItETZjCRSJalkvYvee96f2F/SR1LWR+KuABsUOZw3M28+JJpWaUuya9ozMUOyXSwWBS8pV7LsjFAya5jV4nN0zqzueELnrNW8iO8XhGe5XP6qOmnJnjiVqtNUCVkYUiUxaV65NiltaEuH7ng8U9QqI6x44XFCa+zmNWeSIsmPzO+mUOfV5g1Ovy6fPi7vaZ3Q8nFY/NYvnvziby9dKk02oZaEpC+ivW6pe0QJoe0WFjFZkPXL8TQA7xzqnm6c1PD86HzDFUaas9p5M9zi9RWt6/daH69pZVSy2nBiNdPNFZXr7xqKYFxT2QhjePHGSMOvOHq57080t52WOOgTALHLhU8ALFhdZ+UmypuR94+X84SCgLf1cZPSAxXixR/R4UxfuFZ0BL2G1gPBtk2odD/p0qAPejIEKhn889KDKRC2Lf1EEf5voCB2lPZr7yQg1n0gkII+KUUN5FcsanY88iKhk3qlhkmku+YhMX/pA+C9mEPICYScQ0xRQn57rAlAIYoLcoAoXS3c0Wri0eqCC8hx96bf9ejvtwdDpsy1bwlBeDc9mVVWqrrIUJsi5yaCSDUyWVHLhDZwWTOBI8uNjZ1nEOefESbNzqjjJ/jpjiCtrfHRq1ybMDzvXPnSoVZ5ZRAPZrH/wjXyN01J3m5IyZwP5PdyWzSb1CvPTFsLG/lXJo88krEzsC/uunCyu/1Q68IVehCsJtXtbdv22ndiPx44twIczM2Z5RK/aNdLPu+91uepVhf2Z/phS2IfD3q8KSlrWy6LaBaseMqDF7t0Ua2MyV5YLQoH+QlNCZ4lwaQM2TWQ8OSNBMcV/fvPN9R0sC4AuH2XZjXza/S2iqxoOFj5PYD6U+FOQ0JWqEQyudKQucQ9vM5jOfHC+f8mT2ouo0/xmCzuaVTBfZX0LkSfdn6Joj33q5jmj290ncwtkvOeSs5gMgy5/eByFkhuH90BJbBZjA3KdYZ3Q2jnLAWUt8JBu9d45Kh3uSfpf3rY7m4/Yyxc6imr7zLcZbU9R0h01oCCmk36Hl5g6F2Iv4+16Ro/8FCX5q8OdeGqXhxPKJJIqjAbD4IZbhBK1yQFTo6aFYJjcjoWOIrlTB6OW64HxnpDEIlLrbtrjsKv4+iTuJQQcqzjjsJgdCosb0w0H35OMjXWle+rsKdo+ecyno+FCyCmwsXPlasbuBgFhNWK7uLZHW/SzuneU7i2CtZ8Z/zM7wDATQmT1aLiAWfGT29VEq71PBVataqz0QMmPzqePI4U/QHv8hM4KYkzLDopLDmPkW/qwA4C3Qbh/hnEs5p7fhT+0AIxrzauE298EbbxUF/4SHklQDXMVON3inuD/QBP0TkK1UQPqTmxlsf0YUvt1IcHRMWLe+230B2ULf4DGCHJUQ==")).decode()
_REF = {"np": np}
exec(_REF_SOURCE, _REF)


# ------------------------------------------------------------------ Part 1: confusion matrix, precision, recall, F1
@_quiet
def check_metrics(confusion_matrix, precision_recall_f1):
    report = _Report("Confusion matrix, precision, recall, F1")
    y_true = [1, 1, 1, 0, 0, 0, 0, 1, 0, 0]
    y_pred = [1, 0, 1, 1, 0, 0, 0, 0, 0, 1]
    ok, cm = _run(report, lambda: confusion_matrix(y_true, y_pred))
    if not ok:
        return report.show()
    want = _REF["confusion_matrix"](y_true, y_pred)
    if not isinstance(cm, dict) or {k: cm.get(k) for k in want} != want:
        swapped = isinstance(cm, dict) and cm.get("FP") == want["FN"] and cm.get("FN") == want["FP"]
        report.fail(f"For 10 files you counted {_esc(cm)}, but it is {want}. " +
                    ("FP and FN are swapped: a false positive is a <b>clean</b> file that we flagged (predicted 1, true 0)." if swapped else
                     "TP: predicted 1 and true 1. FP: predicted 1, true 0. FN: predicted 0, true 1. TN: both 0."))
        return report.show()
    report.ok(f"Confusion matrix of 10 files: {cm}")
    for cm_test in [want, {"TP": 0, "FP": 0, "FN": 3, "TN": 7}, {"TP": 5, "FP": 0, "FN": 0, "TN": 5}]:
        ok, got = _run(report, lambda: precision_recall_f1(cm_test))
        if not ok:
            return report.show()
        exp = _REF["precision_recall_f1"](cm_test)
        if not (isinstance(got, tuple) and len(got) == 3 and np.allclose(got, exp)):
            hint = ("Precision and recall are swapped: precision = TP / (TP + FP), recall = TP / (TP + FN)."
                    if isinstance(got, tuple) and len(got) == 3 and np.allclose(got[:2], exp[1::-1]) else
                    "A model that flags nothing has TP + FP = 0: return 0 instead of dividing by zero." if cm_test["TP"] == 0 else
                    "F1 = 2 · P · R / (P + R).")
            report.fail(f"For {cm_test}: you returned {_esc(got)}, but it is ({exp[0]:.3f}, {exp[1]:.3f}, {exp[2]:.3f}). {hint}")
            return report.show()
    report.ok("Precision, recall and F1 are right, also for a model that never says 'buggy' (no division by zero).")
    report.show()


@_quiet
def threshold_sweep(confusion_matrix, precision_recall_f1):
    """A ready network predicts a probability of a bug for 200 test files. Move the threshold and watch your metrics."""
    report = _Report("Threshold sweep")
    ok, _ = _run(report, lambda: precision_recall_f1(confusion_matrix([1, 0], [1, 1])))
    if not ok:
        return report.show()
    X, y = bug_data(800, seed=1)
    net = train_network(X[:600], y[:600], hidden=12, epochs=250)
    prob = net.proba(X[600:])
    yt = y[600:]
    frames, ps, rs = [], [], []
    for th in np.round(np.arange(0.05, 0.96, 0.05), 2):
        cm = confusion_matrix(list(yt), list((prob >= th).astype(int)))
        p, r, f = precision_recall_f1(cm)
        ps.append(p)
        rs.append(r)
        acc = (cm["TP"] + cm["TN"]) / len(yt)
        box = lambda name, colour: f"<td style='background:{colour};width:110px;height:54px'><b>{name}</b><br>{cm[name]}</td>"
        matrix = (f"<table class='c3t'><tr><th></th><th>predicted buggy</th><th>predicted clean</th></tr>"
                  f"<tr><th>really buggy</th>{box('TP', '#d6f0e2')}{box('FN', '#f8dcd8')}</tr>"
                  f"<tr><th>really clean</th>{box('FP', '#f8e6c8')}{box('TN', '#eef2f5')}</tr></table>")
        bars = "".join(f"<div style='margin:4px 0'><span style='display:inline-block;width:80px'>{n}</span>"
                       f"<span style='display:inline-block;height:14px;width:{int(220 * v)}px;background:{c};vertical-align:middle'></span> {v:.2f}</div>"
                       for n, v, c in [("precision", p, "#1f63ad"), ("recall", r, "#d6781f"), ("F1", f, "#1d8a5b"), ("accuracy", acc, "#9fb3c4")])
        pts = " ".join(f"{20 + 200 * rr:.0f},{220 - 200 * pp:.0f}" for pp, rr in zip(ps, rs))
        curve = (f"<svg width='240' height='240' style='font:11px system-ui'><rect x='20' y='20' width='200' height='200' fill='#fff' stroke='#dfe6ec'/>"
                 f"<polyline points='{pts}' fill='none' stroke='#21374e' stroke-width='2'/><circle cx='{20 + 200 * r:.0f}' cy='{220 - 200 * p:.0f}' r='5' fill='#1f63ad'/>"
                 f"<text x='120' y='236' text-anchor='middle'>recall</text><text x='8' y='120' transform='rotate(-90 8 120)' text-anchor='middle'>precision</text></svg>")
        frames.append({"html": f"<div style='display:flex;gap:20px;flex-wrap:wrap;align-items:center'>{matrix}<div>{bars}</div>{curve}</div>",
                       "info": f"Threshold <b>{th:.2f}</b>: a file is flagged as buggy if the network gives it at least {th:.0%}. "
                               f"{cm['TP'] + cm['FP']} of 200 files flagged."})
    _player({"view": "frames", "title": "Your metrics while the threshold moves from 0.05 to 0.95", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 2: k-fold cross-validation
@_quiet
def check_folds(k_fold_indices):
    report = _Report("k-fold indices")
    for n, k in [(10, 5), (11, 3), (600, 5)]:
        ok, folds = _run(report, lambda: k_fold_indices(n, k))
        if not ok:
            return report.show()
        want = _REF["k_fold_indices"](n, k)
        try:
            folds = [(np.asarray(a).tolist(), np.asarray(b).tolist()) for a, b in folds]
        except Exception:
            report.fail("Return a list of k pairs (train indices, test indices).")
            return report.show()
        if len(folds) != k:
            report.fail(f"k_fold_indices({n}, {k}) gave {len(folds)} folds, not {k}.")
            return report.show()
        tested = sorted(i for _, te in folds for i in te)
        for i, ((tr, te), (wtr, wte)) in enumerate(zip(folds, want)):
            if set(tr) & set(te):
                report.fail(f"Fold {i + 1} of k_fold_indices({n}, {k}): the indices {sorted(set(tr) & set(te))[:5]} are in train <b>and</b> test. "
                            "A model must never be tested on files it was trained on.")
                return report.show()
        if tested != list(range(n)):
            report.fail(f"k_fold_indices({n}, {k}): every file must be in the test part exactly once. Use <code>np.array_split(np.arange(n), k)</code>.")
            return report.show()
        if [te for _, te in folds] != [list(w) for _, w in want]:
            report.fail(f"k_fold_indices({n}, {k}): the test blocks must be consecutive, in order: {[list(w) for _, w in want][:2]} …")
            return report.show()
    report.ok("Every index is tested exactly once, never trained and tested in the same fold. Also with n = 11, k = 3 (sizes 4, 4, 3).")
    report.show()


@_quiet
def check_cross_validation(cross_validate):
    """Runs your cross-validation with 5 folds on 600 files and animates the folds."""
    report = _Report("Cross-validation")
    X, y = bug_data(600)
    ok, scores = _run(report, lambda: cross_validate(X, y, 5, quick_model), guard=False)
    if not ok:
        return report.show()
    want = _REF["cross_validate"](X, y, 5, quick_model)
    if not hasattr(scores, "__len__") or len(scores) != 5:
        report.fail("Return a list with one F1 score per fold, 5 in all.")
        return report.show()
    if not np.allclose(scores, want, atol=1e-9):
        report.fail(f"Your scores {np.round(scores, 3)} differ from {np.round(want, 3)}. For each fold: model = train_fn(X[train], y[train]), "
                    "predictions = model(X[test]), then your confusion_matrix with y[test] and the F1 of precision_recall_f1.")
        return report.show()
    report.ok("F1 of the 5 folds: " + ", ".join(f"{s:.3f}" for s in scores) + f". Mean {np.mean(scores):.3f}, spread ± {np.std(scores):.3f}.")
    report.show()
    frames = []
    for i in range(6):
        strip = "".join(f"<span style='display:inline-block;width:110px;height:26px;line-height:26px;text-align:center;margin-right:2px;"
                        f"background:{'#f2b632' if j == i - 1 else '#8fcfcb' if i else '#eef2f5'}'>{'test' if j == i - 1 else 'train' if i else 'files ' + str(120 * j) + '–' + str(120 * j + 119)}</span>"
                        for j in range(5))
        bars = "".join(f"<div><span style='display:inline-block;width:60px'>fold {j + 1}</span><span style='display:inline-block;height:14px;width:{int(300 * s)}px;"
                       f"background:#1d8a5b;vertical-align:middle'></span> {s:.3f}</div>" for j, s in enumerate(scores[:i]))
        frames.append({"html": f"<div>{strip}</div><div style='margin-top:10px'>{bars}</div>",
                       "info": "600 files in 5 blocks of 120." if i == 0 else f"Fold {i}: train on 480 files, test on block {i}: F1 = {scores[i - 1]:.3f}" +
                               (f" · mean of all five: <b>{np.mean(scores):.3f}</b>" if i == 5 else "")})
    _player({"view": "frames", "title": "5-fold cross-validation: what your code did", "frames": frames, "speed": "slow"})


# ------------------------------------------------------------------ Part 3: regularization
@_quiet
def check_l2(l2_penalty):
    report = _Report("L2 penalty")
    params = {"W1": np.array([[1.0, -2.0], [0.5, 0.0]]), "b1": np.array([3.0, 3.0]), "W2": np.array([[2.0], [-1.0]]), "b2": np.array([5.0])}
    ok, got = _run(report, lambda: l2_penalty(params, 0.1))
    if not ok:
        return report.show()
    pen, grads = _REF["l2_penalty"](params, 0.1)
    try:
        my_pen, my_grads = got
        my_pen = float(my_pen)
    except Exception:
        report.fail("Return two things: the penalty (a number) and a dict of gradients.")
        return report.show()
    if abs(my_pen - pen) > 1e-9:
        with_b = 0.05 * sum(float(np.sum(v ** 2)) for v in params.values())
        report.fail(f"The penalty should be {pen:.4f}, you have {my_pen:.4f}. " +
                    ("You also punished the biases: only the weights W1, W2 count." if abs(my_pen - with_b) < 1e-9 else "penalty = λ/2 · (sum of all squared weights)."))
        return report.show()
    for k in params:
        if k not in my_grads or not np.allclose(my_grads[k], grads[k]):
            report.fail(f"The gradient for {k} should be {np.round(grads[k], 3).tolist()}: λ · W for weights, zeros for biases.")
            return report.show()
    report.ok(f"penalty = {pen:.4f}, gradients λ · W for W1 and W2, zero for the biases.")
    report.show()


@_quiet
def check_dropout(dropout):
    report = _Report("Dropout")
    A = np.ones((2000, 10))
    ok, got = _run(report, lambda: dropout(A, 0.3, np.random.default_rng(0)), guard=False)
    if not ok:
        return report.show()
    try:
        out, mask = got
        out, mask = np.asarray(out, float), np.asarray(mask)
    except Exception:
        report.fail("Return two things: the new activations and the mask.")
        return report.show()
    off = 1 - mask.mean()
    if out.shape != A.shape:
        report.fail("The output must have the same shape as A.")
    elif abs(off - 0.3) > 0.02:
        report.fail(f"{off:.0%} of the units were switched off, but p = 0.3 means 30 %. mask = rng.random(A.shape) &gt;= p.")
    elif abs(out.mean() - 1) > 0.03:
        report.fail(f"The mean activation became {out.mean():.2f} instead of 1. Divide the kept units by (1 − p): inverted dropout keeps the expected value.")
    elif np.any(out[~mask.astype(bool)] != 0):
        report.fail("Switched-off units must be exactly 0.")
    else:
        report.ok(f"{off:.1%} of the units off, the others scaled by 1/0.7, the mean stays {out.mean():.3f}.")
    report.show()


@_quiet
def compare_regularization(l2_penalty, dropout):
    """Few files and many noisy columns: the network overfits. Train it three times and watch the validation loss."""
    report = _Report("Regularization")
    ok, _ = _run(report, lambda: (l2_penalty({"W1": np.ones((2, 2)), "b1": np.zeros(2)}, 0.1), dropout(np.ones((2, 2)), 0.5, np.random.default_rng(0))))
    if not ok:
        return report.show()
    X, y = bug_data(700, noise_features=25, seed=4)
    Xt, yt, Xv, yv = X[:120], y[:120], X[120:], y[120:]
    runs = [("no regularization", dict(), "#c0392b"), ("L2, λ = 0.03", dict(l2=l2_penalty, lam=0.03), "#1f63ad"),
            ("dropout, p = 0.5", dict(dropout=dropout, p=0.5), "#1d8a5b")]
    series, rows = [], []
    for name, kw, colour in runs:
        net = train_network(Xt, yt, hidden=64, epochs=400, lr=0.01, seed=1, X_val=Xv, y_val=yv, **kw)
        tr, va = zip(*net.history)
        series.append({"name": name + " (val)", "values": [round(v, 4) for v in va[::4]], "colour": colour})
        if not kw:
            series.append({"name": "no reg. (train)", "values": [round(v, 4) for v in tr[::4]], "colour": "#e8a29a"})
        f1 = _REF["precision_recall_f1"](_REF["confusion_matrix"](yv, net(Xv)))[2]
        rows.append((name, f"{tr[-1]:.3f}", f"{va[-1]:.3f}", f"{min(va):.3f} (epoch {int(np.argmin(va)) + 1})", f"{f1:.3f}"))
    head = ("training", "train loss", "validation loss at the end", "lowest validation loss", "validation F1")
    _show_html("<table style='border-collapse:collapse;font:14px system-ui'><tr>" +
               "".join(f"<th style='padding:3px 10px;border-bottom:2px solid #9fb3c4'>{h}</th>" for h in head) + "</tr>" +
               "".join("<tr>" + "".join(f"<td style='padding:3px 10px'>{v}</td>" for v in r) + "</tr>" for r in rows) + "</table>",
               "\n".join("  ".join(r) for r in [head, *rows]))
    _player({"view": "chart", "title": "Loss on the validation files while training (120 training files, 30 columns, 25 of them noise)",
             "series": series, "xlabel": "epoch (× 4)", "low": 0, "speed": "fast",
             "infos": [f"Epoch {4 * k}" for k in range(100)]})

