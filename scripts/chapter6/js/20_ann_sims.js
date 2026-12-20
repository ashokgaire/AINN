/* Chapter 6 interactive simulations: Artificial Neural Networks (BugNet — the NCIT
   help desk learns from data). Runs 100% offline using window.Ch2Sims.util and
   reuses the generic k5 and c2 visual classes from the shared chapter stylesheets. */
(function () {
  "use strict";
  const Ch2 = (window.Ch2Sims = window.Ch2Sims || {});
  const U = Ch2.util;

  /* -----------------------------------------------------------------------
     Experiment 1: k6-ml-triage — sort NCIT tasks into supervised / unsupervised / RL
     ----------------------------------------------------------------------- */
  const TRIAGE_TASKS = [
    { task: "Predict which module will have bugs from 5 years of tickets", type: "supervised", why: "Labels exist (every past commit/ticket knows buggy or not) — classic supervised classification." },
    { task: "Group 10,000 help-desk tickets by hidden topic without labels", type: "unsupervised", why: "No target labels — clustering finds structure on its own." },
    { task: "Teach a vacuum robot to clean the NCIT lab rooms efficiently", type: "rl", why: "The agent learns from trial, error and reward — reinforcement learning (Chapter 2 callback!)." },
    { task: "Forecast next week's server load from past load curves", type: "supervised", why: "Historical data with known targets — supervised regression." },
    { task: "Flag strange network traffic that matches no known pattern", type: "unsupervised", why: "Anomaly detection: learn the 'normal' structure without labeling every intrusion." },
    { task: "Let a chatbot improve by scoring its answers with user feedback", type: "rl", why: "Policy improves through reward signals — reinforcement learning from human feedback." },
    { task: "Filter spam using thousands of labeled spam/ham examples", type: "supervised", why: "Labeled examples teach a decision boundary — supervised learning." },
    { task: "Detect duplicate bug reports by similarity only", type: "unsupervised", why: "Similarity/embedding clustering — no explicit labels needed." },
    { task: "Play tic-tac-toe against itself and improve each game", type: "rl", why: "Self-play with win/loss reward — RL (Chapter 3's minimax was the hand-written cousin!)." },
  ];

  Ch2["k6-ml-triage"] = function (root) {
    const answered = new Set();
    const TYPE_LABEL = { supervised: "Supervised", unsupervised: "Unsupervised", rl: "Reinforcement" };
    root.innerHTML = `
      <div class="c2-toolbar">
        <span class="c2-status" data-tt="score">Sorted 0 / ${TRIAGE_TASKS.length}</span>
        <button type="button" data-tt="reset">Reset</button>
      </div>
      <div class="k6-triage-grid" data-tt="grid"></div>
      <p class="c2-small">Vote first, then reveal. The same NCIT story appears in Chapter 2 (reflex agents), Chapter 5 (DocByte rules) and now as <em>learned</em> models — noticing the difference is the point of this game.</p>`;
    const grid = U.q(root, '[data-tt="grid"]');
    const score = U.q(root, '[data-tt="score"]');
    const render = () => {
      grid.innerHTML = TRIAGE_TASKS.map((t, i) => {
        const got = answered.has(i);
        return `<article class="k6-triage-card ${got ? (t._picked === t.type ? "k6-good" : "k6-bad") : ""}">
          <p class="k6-triage-task">${U.esc(t.task)}</p>
          <div class="c2-toolbar">
            ${["supervised", "unsupervised", "rl"].map(k => `<button type="button" data-task="${i}" data-pick="${k}" class="${t._picked === k ? "selected" : ""}">${TYPE_LABEL[k]}</button>`).join("")}
          </div>
          ${got ? `<p class="k6-triage-why"><strong>${TYPE_LABEL[t.type]}:</strong> ${U.esc(t.why)}</p>` : ""}
        </article>`;
      }).join("");
      score.textContent = `Sorted ${answered.size} / ${TRIAGE_TASKS.length}` +
        (answered.size === TRIAGE_TASKS.length ? " — all done! Note which NCIT jobs need labels and which do not." : "");
    };
    root.addEventListener("click", e => {
      const btn = e.target.closest("[data-pick]");
      if (btn) {
        TRIAGE_TASKS[Number(btn.dataset.task)]._picked = btn.dataset.pick;
        answered.add(Number(btn.dataset.task));
        render();
        return;
      }
      if (e.target.closest('[data-tt="reset"]')) {
        answered.clear();
        TRIAGE_TASKS.forEach(t => delete t._picked);
        render();
      }
    });
    render();
    return () => {};
  };
  /* -----------------------------------------------------------------------
     Experiment 2: k6-neuron-sim — one artificial neuron with live decision boundary
     ----------------------------------------------------------------------- */
  const NEURON_POINTS = [
    { x: 0.15, y: 0.2, buggy: true }, { x: 0.3, y: 0.55, buggy: true }, { x: 0.2, y: 0.8, buggy: true },
    { x: 0.5, y: 0.35, buggy: true }, { x: 0.4, y: 0.15, buggy: true },
    { x: 0.65, y: 0.75, buggy: false }, { x: 0.8, y: 0.2, buggy: false },
    { x: 0.85, y: 0.6, buggy: false }, { x: 0.55, y: 0.9, buggy: false }, { x: 0.9, y: 0.85, buggy: false },
  ];

  Ch2["k6-neuron-sim"] = function (root) {
    root.innerHTML = `
      <div class="c2-cols">
        <section class="k5-sim-panel">
          <h4>Inputs &amp; parameters</h4>
          <label class="c2-slider">x₁ (lines changed)<input type="range" min="0" max="1" step="0.01" value="0.8" data-n="x1"><output data-nout="x1">0.80</output></label>
          <label class="c2-slider">x₂ (author churn)<input type="range" min="0" max="1" step="0.01" value="0.4" data-n="x2"><output data-nout="x2">0.40</output></label>
          <label class="c2-slider">w₁<input type="range" min="-3" max="3" step="0.01" value="1.2" data-n="w1"><output data-nout="w1">1.20</output></label>
          <label class="c2-slider">w₂<input type="range" min="-3" max="3" step="0.01" value="0.8" data-n="w2"><output data-nout="w2">0.80</output></label>
          <label class="c2-slider">bias b<input type="range" min="-3" max="3" step="0.01" value="-1.0" data-n="b"><output data-nout="b">-1.00</output></label>
          <label class="c2-field c2-inline">Activation
            <select data-n="act">
              <option value="step">Step (perceptron)</option>
              <option value="sigmoid" selected>Sigmoid σ(z)</option>
              <option value="tanh">Tanh</option>
              <option value="relu">ReLU</option>
            </select>
          </label>
          <div class="c2-formula" data-n="formula"></div>
          <p class="c2-small">One neuron = one linear boundary. Slide the weights and watch the red line sweep across the module points — training is exactly this line moving.</p>
        </section>
        <section class="k5-sim-panel">
          <h4>Decision boundary (BugNet view)</h4>
          <div data-n="plot"></div>
          <p class="c2-small" data-n="verdict"></p>
        </section>
      </div>`;
    const get = name => Number(U.q(root, `[data-n="${name}"]`).value);
    const ACT = {
      step: z => (z >= 0 ? 1 : 0),
      sigmoid: z => 1 / (1 + Math.exp(-z)),
      tanh: z => Math.tanh(z),
      relu: z => Math.max(0, z),
    };
    const svg = U.svg("svg", { viewBox: "0 0 320 320", class: "k6-plot", role: "img", "aria-label": "Scatter plot of NCIT modules with the neuron decision boundary" }, null);
    U.q(root, '[data-n="plot"]').appendChild(svg);
    U.svg("rect", { x: 20, y: 20, width: 280, height: 280, fill: "#fbfdff", stroke: "#d5e2eb", rx: 8 }, svg);
    const boundary = U.svg("line", { stroke: "#c0412b", "stroke-width": 2.5, "stroke-dasharray": "7 5" }, svg);
    const dots = NEURON_POINTS.map(p => U.svg("circle", { r: 7, stroke: "#fff", "stroke-width": 2 }, svg));
    const px = v => 20 + v * 280;
    const draw = () => {
      const [x1, x2, w1, w2, b] = ["x1", "x2", "w1", "w2", "b"].map(get);
      const act = U.q(root, '[data-n="act"]').value;
      ["x1", "x2", "w1", "w2", "b"].forEach(k => { U.q(root, `[data-nout="${k}"]`).textContent = U.fmt(get(k), 2); });
      const z = x1 * w1 + x2 * w2 + b;
      U.q(root, '[data-n="formula"]').innerHTML =
        `z = (${U.fmt(x1)}×${U.fmt(w1)}) + (${U.fmt(x2)}×${U.fmt(w2)}) ${b >= 0 ? "+" : "−"} ${U.fmt(Math.abs(b))} = <strong>${U.fmt(z)}</strong><br>${act}(z) = <strong>${U.fmt(ACT[act](z), 3)}</strong>`;
      if (Math.abs(w2) > 1e-6) {
        boundary.setAttribute("x1", px(0)); boundary.setAttribute("y1", px(U.clamp(-(w1 * 0 + b) / w2, -0.1, 1.1)));
        boundary.setAttribute("x2", px(1)); boundary.setAttribute("y2", px(U.clamp(-(w1 * 1 + b) / w2, -0.1, 1.1)));
      } else {
        const xv = U.clamp(-b / (w1 || 1e-9), 0, 1);
        boundary.setAttribute("x1", px(xv)); boundary.setAttribute("y1", px(0));
        boundary.setAttribute("x2", px(xv)); boundary.setAttribute("y2", px(1));
      }
      let correct = 0;
      NEURON_POINTS.forEach((p, i) => {
        const pred = ACT[act](p.x * w1 + p.y * w2 + b) >= 0.5 ? 1 : 0;
        const ok = pred === (p.buggy ? 1 : 0);
        if (ok) correct++;
        dots[i].setAttribute("cx", px(p.x));
        dots[i].setAttribute("cy", px(p.y));
        dots[i].setAttribute("fill", ok ? (p.buggy ? "#c0412b" : "#1e8a74") : "#e0a030");
      });
      U.q(root, '[data-n="verdict"]').innerHTML = `This neuron classifies <strong>${correct} / ${NEURON_POINTS.length}</strong> modules correctly (red = buggy, teal = clean, amber = wrong). ${act === "step" ? "A step neuron can only draw ONE straight line — feed it XOR-like data and it fails: the 1969 perceptron limit that nearly starved neural-net research!" : "Smooth activations turn the hard line into a probability — cross-entropy then rewards calibrated confidence."}`;
    };
    root.addEventListener("input", draw);
    root.addEventListener("change", draw);
    draw();
    return () => {};
  };
  /* -----------------------------------------------------------------------
     Experiment 3: k6-backprop-trainer — live gradient descent on XOR (the
     classic problem a single perceptron cannot solve; hidden layers can).
     ----------------------------------------------------------------------- */
  const XOR_DATA = [[0, 0, 0], [0, 1, 1], [1, 0, 1], [1, 1, 0]];

  function sigmoid(z) { return 1 / (1 + Math.exp(-z)); }

  Ch2["k6-backprop-trainer"] = function (root) {
    root.innerHTML = `
      <div class="c2-cols">
        <section class="k5-sim-panel">
          <h4>Controls</h4>
          <div class="c2-toolbar">
            <button type="button" class="button-primary" data-bp="train">▶ Train</button>
            <button type="button" data-bp="step">Step (1 epoch)</button>
            <button type="button" data-bp="reset">Reset weights</button>
          </div>
          <label class="c2-slider">Learning rate η<input type="range" min="0.05" max="2" step="0.05" value="0.5" data-bp="lr"><output data-bpout="lr">0.50</output></label>
          <label class="c2-slider">Hidden neurons H<input type="range" min="1" max="6" step="1" value="2" data-bp="h"><output data-bpout="h">2</output></label>
          <div class="c2-formula" data-bp="status"></div>
          <p class="c2-small">XOR is not linearly separable — a single-layer perceptron can never fit it. Add hidden neurons and watch the loss fall: this is exactly why MLPs + backpropagation matter (§6.3.4).</p>
        </section>
        <section class="k5-sim-panel">
          <h4>Training loss (MSE)</h4>
          <div data-bp="curve"></div>
          <div class="c2-toolbar" data-bp="grid"></div>
        </section>
      </div>`;
    const svg = U.svg("svg", { viewBox: "0 0 340 180", class: "k6-curve", role: "img", "aria-label": "Training loss curve" }, null);
    U.q(root, '[data-bp="curve"]').appendChild(svg);
    U.svg("rect", { x: 30, y: 10, width: 300, height: 150, fill: "#fbfdff", stroke: "#d5e2eb", rx: 6 }, svg);
    const trainPath = U.svg("path", { fill: "none", stroke: "#108d91", "stroke-width": 2.4 }, svg);
    const gridHost = U.q(root, '[data-bp="grid"]');
    let W1 = [], B1 = [], W2 = [], B2 = 0, losses = [], timer = null, epochs = 0;
    const H = () => Number(U.q(root, '[data-bp="h"]').value);
    const lr = () => Number(U.q(root, '[data-bp="lr"]').value);
    const init = () => {
      const rng = U.rng(42);
      W1 = Array.from({ length: H() }, () => [rng() * 2 - 1, rng() * 2 - 1]);
      B1 = Array.from({ length: H() }, () => (rng() - 0.5) * 0.5);
      W2 = Array.from({ length: H() }, () => rng() * 2 - 1);
      B2 = 0; losses = []; epochs = 0;
    };
    const forward = (x1, x2) => {
      const h = W1.map((w, i) => sigmoid(w[0] * x1 + w[1] * x2 + B1[i]));
      const y = sigmoid(h.reduce((s, hv, i) => s + hv * W2[i], B2));
      return { h, y };
    };
    const epoch = () => {
      const gW1 = W1.map(w => [0, 0]), gB1 = B1.map(() => 0), gW2 = W2.map(() => 0);
      let gB2 = 0, loss = 0;
      for (const [x1, x2, t] of XOR_DATA) {
        const { h, y } = forward(x1, x2);
        loss += (y - t) ** 2;
        const dy = 2 * (y - t) * y * (1 - y);
        h.forEach((hv, i) => { gW2[i] += dy * hv; gB2 += dy; });
        h.forEach((hv, i) => {
          const dh = dy * W2[i] * hv * (1 - hv);
          gW1[i][0] += dh * x1; gW1[i][1] += dh * x2; gB1[i] += dh;
        });
      }
      const n = XOR_DATA.length, rate = lr() / n;
      W1 = W1.map((w, i) => [w[0] - rate * gW1[i][0], w[1] - rate * gW1[i][1]]);
      B1 = B1.map((b, i) => b - rate * gB1[i]);
      W2 = W2.map((w, i) => w - rate * gW2[i]);
      B2 -= rate * gB2;
      losses.push(loss / n);
      epochs++;
    };
    const paint = () => {
      U.q(root, '[data-bpout="lr"]').textContent = U.fmt(lr(), 2);
      U.q(root, '[data-bpout="h"]').textContent = String(H());
      const last = losses.length ? losses[losses.length - 1] : NaN;
      const acc = XOR_DATA.filter(([x1, x2, t]) => (forward(x1, x2).y >= 0.5 ? 1 : 0) === t).length;
      U.q(root, '[data-bp="status"]').innerHTML =
        `Epochs: <strong>${epochs}</strong> · Train MSE: <strong>${Number.isNaN(last) ? "—" : U.fmt(last, 4)}</strong> · Train accuracy: <strong>${acc}/4</strong>`;
      gridHost.innerHTML = XOR_DATA.map(([x1, x2, t]) => {
        const y = forward(x1, x2).y;
        const ok = (y >= 0.5 ? 1 : 0) === t;
        return `<span class="k6-weight-chip"><span>(${x1},${x2})→${t}</span><b style="color:${ok ? "#11845f" : "#c0412b"}">${U.fmt(y, 2)}</b></span>`;
      }).join("");
      const maxL = Math.max(...losses, 0.25);
      const pts = losses.map((l, i) => [30 + (i / Math.max(losses.length - 1, 1)) * 300, 160 - (Math.min(l, maxL) / maxL) * 140]);
      trainPath.setAttribute("d", pts.length > 1 ? "M" + pts.map(p => `${U.fmt(p[0], 1)} ${U.fmt(p[1], 1)}`).join("L") : "");
    };
    root.addEventListener("input", e => {
      if (e.target.dataset.bp === "h") { init(); paint(); } else paint();
    });
    root.addEventListener("click", e => {
      const act = e.target.dataset.bp;
      if (act === "train") {
        timer = timer ? null : setInterval(() => { for (let i = 0; i < 4; i++) epoch(); paint(); if (losses.length > 400) { clearInterval(timer); timer = null; U.q(root, '[data-bp="train"]').textContent = "▶ Train"; } }, 60);
        U.q(root, '[data-bp="train"]').textContent = timer ? "⏸ Pause" : "▶ Train";
      } else if (act === "step") { epoch(); paint(); }
      else if (act === "reset") {
        if (timer) { clearInterval(timer); timer = null; }
        U.q(root, '[data-bp="train"]').textContent = "▶ Train";
        init(); paint();
      }
    });
    init(); paint();
    return () => { if (timer) clearInterval(timer); };
  };
  /* -----------------------------------------------------------------------
     Experiment 4: k6-overfit-lab — fit a polynomial to noisy NCIT load data;
     knobs: model degree, L2 regularization λ, data size. Shows over/underfitting.
     ----------------------------------------------------------------------- */
  Ch2["k6-overfit-lab"] = function (root) {
    root.innerHTML = `
      <div class="c2-cols">
        <section class="k5-sim-panel">
          <h4>Model &amp; data knobs</h4>
          <label class="c2-slider">Polynomial degree D<input type="range" min="1" max="12" step="1" value="2" data-of="deg"><output data-ofout="deg">2</output></label>
          <label class="c2-slider">L2 penalty λ<input type="range" min="0" max="1" step="0.005" value="0" data-of="lam"><output data-ofout="lam">0.000</output></label>
          <label class="c2-slider">Training points N<input type="range" min="6" max="60" step="1" value="12" data-of="n"><output data-ofout="n">12</output></label>
          <div class="c2-toolbar">
            <button type="button" data-of="regen">🎲 New noisy dataset</button>
            <button type="button" data-of="bias">Toggle label noise</button>
          </div>
          <div class="c2-formula" data-of="status"></div>
          <p class="c2-small">True pattern: a gentle cubic of NCIT server load. With few points and a high degree the model memorises noise (overfitting); raise λ or lower D to generalise. Watch train vs validation error diverge.</p>
        </section>
        <section class="k5-sim-panel">
          <h4>Fit &amp; error curves</h4>
          <div data-of="plot"></div>
          <div data-of="curves"></div>
        </section>
      </div>`;
    const get = k => Number(U.q(root, `[data-of="${k}"]`).value);
    let pts = [], noisy = true;
    const rng = U.rng(7);
    const makeData = () => {
      const n = get("n");
      pts = Array.from({ length: n }, (_, i) => {
        const x = (i + 0.5) / n;
        let y = 0.25 + 0.5 * Math.sin(Math.PI * x) + 0.12 * x;
        if (noisy) y += (rng() - 0.5) * 0.34;
        return [x, U.clamp(y, 0, 1)];
      });
    };
    const fitPoly = (xs, ys, deg, lam) => {
      // normal equations with ridge: (XᵀX + λI) w = Xᵀy, solved by Gaussian elimination
      const m = deg + 1;
      const A = Array.from({ length: m }, () => Array(m).fill(0));
      const b = Array(m).fill(0);
      xs.forEach((x, i) => {
        const row = Array.from({ length: m }, (_, j) => Math.pow(x, j));
        row.forEach((v, j) => { b[j] += v * ys[i]; row.forEach((v2, k2) => { A[j][k2] += v * v2; }); });
      });
      for (let j = 0; j < m; j++) A[j][j] += lam * xs.length / 10 + 1e-9;
      // solve
      for (let i = 0; i < m; i++) {
        let p = i;
        for (let r = i + 1; r < m; r++) if (Math.abs(A[r][i]) > Math.abs(A[p][i])) p = r;
        [A[i], A[p]] = [A[p], A[i]]; [b[i], b[p]] = [b[p], b[i]];
        if (Math.abs(A[i][i]) < 1e-12) continue;
        for (let r = 0; r < m; r++) {
          if (r === i) continue;
          const f = A[r][i] / A[i][i];
          for (let c2 = i; c2 < m; c2++) A[r][c2] -= f * A[i][c2];
          b[r] -= f * b[i];
        }
      }
      return A.map((_, j) => { const diag = A[j][j]; return Math.abs(diag) < 1e-12 ? 0 : b[j] / diag; });
    };
    const evalPoly = (coef, x) => coef.reduce((s, c, j) => s + c * Math.pow(x, j), 0);
    const plotSvg = U.svg("svg", { viewBox: "0 0 340 200", class: "k6-curve", role: "img", "aria-label": "Polynomial fit to noisy server-load data" }, null);
    U.q(root, '[data-of="plot"]').appendChild(plotSvg);
    U.svg("rect", { x: 26, y: 10, width: 300, height: 160, fill: "#fbfdff", stroke: "#d5e2eb", rx: 6 }, plotSvg);
    const fitPath = U.svg("path", { fill: "none", stroke: "#108d91", "stroke-width": 2.4 }, plotSvg);
    const dotGroup = U.svg("g", {}, plotSvg);
    const curveSvg = U.svg("svg", { viewBox: "0 0 340 110", class: "k6-curve", role: "img", "aria-label": "Train vs validation error as degree grows" }, null);
    U.q(root, '[data-of="curves"]').appendChild(curveSvg);
    U.svg("rect", { x: 26, y: 6, width: 300, height: 90, fill: "#fbfdff", stroke: "#d5e2eb", rx: 6 }, curveSvg);
    const trainCurve = U.svg("path", { fill: "none", stroke: "#108d91", "stroke-width": 2 }, curveSvg);
    const valCurve = U.svg("path", { fill: "none", stroke: "#c0412b", "stroke-width": 2, "stroke-dasharray": "6 4" }, curveSvg);
    const px = x => 26 + x * 300, py = y => 170 - y * 160;
    const draw = () => {
      ["deg", "lam", "n"].forEach(k => { U.q(root, `[data-ofout="${k}"]`).textContent = k === "lam" ? U.fmt(get(k), 3) : String(get(k)); });
      makeData();
      const xs = pts.map(p => p[0]), ys = pts.map(p => p[1]);
      const deg = get("deg"), lam = get("lam");
      const coef = fitPoly(xs, ys, deg, lam);
      fitPath.setAttribute("d", Array.from({ length: 61 }, (_, i) => {
        const x = i / 60;
        return `${i ? "L" : "M"}${U.fmt(px(x), 1)} ${U.fmt(py(U.clamp(evalPoly(coef, x), -0.2, 1.2)), 1)}`;
      }).join(""));
      U.clear(dotGroup);
      pts.forEach(([x, y]) => U.svg("circle", { cx: px(x), cy: py(y), r: 4.5, fill: "#c98714", stroke: "#fff", "stroke-width": 1.5 }, dotGroup));
      // error-vs-degree curves (fit on the training points, evaluate on fresh clean data)
      const cleanX = Array.from({ length: 40 }, (_, i) => (i + 0.5) / 40);
      const cleanY = cleanX.map(x => 0.25 + 0.5 * Math.sin(Math.PI * x) + 0.12 * x);
      const tr = [], va = [];
      for (let d = 1; d <= 12; d++) {
        const c = fitPoly(xs, ys, d, lam);
        tr.push(Math.sqrt(xs.reduce((s, x, i) => s + (evalPoly(c, x) - ys[i]) ** 2, 0) / xs.length));
        va.push(Math.sqrt(cleanX.reduce((s, x, i) => s + (evalPoly(c, x) - cleanY[i]) ** 2, 0) / cleanX.length));
      }
      const maxE = Math.max(...tr, ...va, 0.15);
      const toPath = arr => "M" + arr.map((e, i) => `${U.fmt(26 + (i / 11) * 300, 1)} ${U.fmt(96 - (e / maxE) * 82, 1)}`).join("L");
      trainCurve.setAttribute("d", toPath(tr));
      valCurve.setAttribute("d", toPath(va));
      const overfit = va[deg - 1] > tr[deg - 1] * 1.6 + 0.02;
      const underfit = tr[deg - 1] > 0.18 && deg <= 2;
      U.q(root, '[data-of="status"]').innerHTML =
        `Degree ${deg}, λ=${U.fmt(lam, 3)}: train RMSE <strong>${U.fmt(tr[deg - 1], 3)}</strong> · held-out RMSE <strong>${U.fmt(va[deg - 1], 3)}</strong><br>` +
        (overfit ? "⚠ <strong>Overfitting</strong> — the fit memorises noise; lower D or raise λ." : underfit ? "⚠ <strong>Underfitting</strong> — the model is too simple for the pattern." : "✓ Healthy fit — train and held-out errors are close.");
    };
    root.addEventListener("input", draw);
    root.addEventListener("click", e => {
      const a = e.target.dataset.of;
      if (a === "regen") { makeData(); draw(); }
      if (a === "bias") { noisy = !noisy; draw(); }
    });
    draw();
    return () => {};
  };
  /* -----------------------------------------------------------------------
     Experiment 5: k6-eval-lab — confusion matrix & metrics on an imbalanced
     bug-prediction task. Threshold slider shows precision/recall/F1 trade-off.
     ----------------------------------------------------------------------- */
  const EVAL_CASES = (() => {
    const rng = U.rng(11);
    const cases = [];
    // 120 modules: 12% truly buggy (imbalanced!)
    for (let i = 0; i < 120; i++) {
      const buggy = rng() < 0.12;
      // score correlates with the label but is noisy
      const score = U.clamp((buggy ? 0.62 : 0.34) + (rng() - 0.5) * 0.55, 0, 1);
      cases.push({ buggy, score });
    }
    return cases;
  })();

  Ch2["k6-eval-lab"] = function (root) {
    root.innerHTML = `
      <div class="c2-cols">
        <section class="k5-sim-panel">
          <h4>Decision threshold</h4>
          <label class="c2-slider">Threshold t<input type="range" min="0.05" max="0.95" step="0.01" value="0.5" data-ev="t"><output data-evout="t">0.50</output></label>
          <div class="c2-toolbar">
            <button type="button" data-ev="t05">Set t = 0.50</button>
            <button type="button" data-ev="thigh">Set t = 0.80 (conservative)</button>
            <button type="button" data-ev="tlow">Set t = 0.20 (aggressive)</button>
          </div>
          <div data-ev="matrix"></div>
          <p class="c2-small">Only 12% of NCIT modules are truly buggy. A careless threshold can give 88% "accuracy" while catching <strong>zero</strong> bugs — this is why precision, recall and F1 exist (§6.6).</p>
        </section>
        <section class="k5-sim-panel">
          <h4>Metrics &amp; score histogram</h4>
          <div class="c2-formula" data-ev="metrics"></div>
          <div data-ev="hist"></div>
          <p class="c2-small" data-ev="verdict"></p>
        </section>
      </div>`;
    const getT = () => Number(U.q(root, '[data-ev="t"]').value);
    const draw = () => {
      const t = getT();
      U.q(root, '[data-evout="t"]').textContent = U.fmt(t, 2);
      let tp = 0, fp = 0, fn = 0, tn = 0;
      EVAL_CASES.forEach(c => {
        const pred = c.score >= t;
        if (c.buggy && pred) tp++;
        else if (!c.buggy && pred) fp++;
        else if (c.buggy && !pred) fn++;
        else tn++;
      });
      const prec = tp + fp ? tp / (tp + fp) : 0;
      const rec = tp + fn ? tp / (tp + fn) : 0;
      const f1 = prec + rec ? 2 * prec * rec / (prec + rec) : 0;
      const acc = (tp + tn) / EVAL_CASES.length;
      U.q(root, '[data-ev="matrix"]').innerHTML = `
        <table class="c2-table"><thead><tr><th></th><th>Predicted buggy</th><th>Predicted clean</th></tr></thead><tbody>
        <tr><td><strong>Actually buggy</strong></td><td class="k6-good">TP = ${tp}</td><td class="k6-bad">FN = ${fn}</td></tr>
        <tr><td><strong>Actually clean</strong></td><td class="k6-bad">FP = ${fp}</td><td class="k6-good">TN = ${tn}</td></tr>
        </tbody></table>`;
      U.q(root, '[data-ev="metrics"]').innerHTML =
        `Accuracy: <strong>${U.fmt(acc * 100, 1)}%</strong> · Precision: <strong>${U.fmt(prec * 100, 1)}%</strong><br>Recall: <strong>${U.fmt(rec * 100, 1)}%</strong> · F1: <strong>${U.fmt(f1 * 100, 1)}%</strong>`;
      // histogram of scores, split at threshold
      const bins = new Array(10).fill(0);
      EVAL_CASES.forEach(c => bins[Math.min(9, Math.floor(c.score * 10))]++);
      const maxB = Math.max(...bins, 1);
      const hsvg = U.svg("svg", { viewBox: "0 0 320 110", class: "k6-curve", role: "img", "aria-label": "Histogram of model scores with threshold line" }, null);
      U.q(root, '[data-ev="hist"]').innerHTML = "";
      U.q(root, '[data-ev="hist"]').appendChild(hsvg);
      bins.forEach((count, i) => {
        const h = (count / maxB) * 80;
        const isThresh = i / 10 <= t && (i + 1) / 10 > t;
        U.svg("rect", { x: 10 + i * 30, y: 92 - h, width: 24, height: Math.max(h, 1), fill: isThresh ? "#c98714" : (i / 10 < t ? "#b9d9ff" : "#67cfac"), rx: 3 }, hsvg);
      });
      U.svg("line", { x1: 10 + t * 300, y1: 6, x2: 10 + t * 300, y2: 96, stroke: "#c0412b", "stroke-width": 2.5, "stroke-dasharray": "5 4" }, hsvg);
      U.q(root, '[data-ev="verdict"]').innerHTML = rec === 0
        ? "⚠ <strong>Recall = 0!</strong> The threshold is so high that every buggy module is predicted clean — accuracy still looks great because the class is imbalanced. Classic trap."
        : fn > tp ? "⚠ Most real bugs are missed (FN &gt; TP). Lower the threshold if finding bugs matters more than false alarms."
        : fp > tp * 2 ? "⚠ Many false alarms (FP ≫ TP). Raising the threshold saves developer review time."
        : "✓ Balanced operation at this threshold — F1 is near its best for this score distribution.";
    };
    root.addEventListener("input", draw);
    root.addEventListener("click", e => {
      const a = e.target.dataset.ev;
      if (a === "t05") U.q(root, '[data-ev="t"]').value = 0.5;
      if (a === "thigh") U.q(root, '[data-ev="t"]').value = 0.8;
      if (a === "tlow") U.q(root, '[data-ev="t"]').value = 0.2;
      if (a) draw();
    });
    draw();
    return () => {};
  };
  /* -----------------------------------------------------------------------
     Experiment 6: k6-optimizer-race — gradient descent vs momentum vs Adam on
     a bumpy loss surface; learners see why optimizers matter (§6.5).
     ----------------------------------------------------------------------- */
  Ch2["k6-optimizer-race"] = function (root) {
    root.innerHTML = `
      <div class="c2-cols">
        <section class="k5-sim-panel">
          <h4>Race controls</h4>
          <div class="c2-toolbar">
            <button type="button" class="button-primary" data-op="run">▶ Race</button>
            <button type="button" data-op="step">Step</button>
            <button type="button" data-op="reset">Reset</button>
          </div>
          <label class="c2-slider">Learning rate η<input type="range" min="0.01" max="1" step="0.01" value="0.1" data-op="lr"><output data-opout="lr">0.10</output></label>
          <label class="c2-field c2-inline">Loss surface
            <select data-op="surface">
              <option value="smooth">Smooth bowl</option>
              <option value="bumpy" selected>Bumpy ravine</option>
              <option value="saddle">Saddle point</option>
            </select>
          </label>
          <div class="c2-formula" data-op="status"></div>
          <p class="c2-small">Three optimizers start from the same point: <strong>vanilla GD</strong>, <strong>momentum (β=0.9)</strong> and <strong>Adam</strong>. Bumpy surface + high η makes plain GD oscillate or diverge; momentum smooths it; Adam adapts per-direction.</p>
        </section>
        <section class="k5-sim-panel">
          <h4>Loss curves (log scale)</h4>
          <div data-op="curves"></div>
          <div data-op="legend"></div>
        </section>
      </div>`;
    const get = k => Number(U.q(root, `[data-op="${k}"]`).value);
    const surfaceFn = {
      smooth: (x, y) => 0.05 * (x * x + 2 * y * y),
      bumpy: (x, y) => 0.04 * (x * x + 3 * y * y) + 0.35 * Math.sin(3 * x) * Math.cos(2 * y) + 0.2,
      saddle: (x, y) => 0.3 * (x * x - y * y) + 0.02 * (x * x * x * x + y * y * y * y) + 0.5,
    };
    const grad = (f, x, y, h = 1e-4) => [(f(x + h, y) - f(x - h, y)) / (2 * h), (f(x, y + h) - f(x, y - h)) / (2 * h)];
    let states = null, timer = null, steps = 0;
    const RUNNERS = [
      { name: "GD", color: "#c0412b", init: [-1.2, 0.9] },
      { name: "Momentum", color: "#1f65a8", init: [-1.2, 0.9] },
      { name: "Adam", color: "#1e8a74", init: [-1.2, 0.9] },
    ];
    const reset = () => {
      const f = surfaceFn[U.q(root, '[data-op="surface"]').value];
      states = RUNNERS.map(r => ({ x: r.init[0], y: r.init[1], vx: 0, vy: 0, m1: 0, m2: 0, hist: [f(r.init[0], r.init[1])] }));
      steps = 0;
    };
    const tick = () => {
      const f = surfaceFn[U.q(root, '[data-op="surface"]').value];
      const eta = get("lr");
      states.forEach((s, i) => {
        const [gx, gy] = grad(f, s.x, s.y);
        if (i === 0) { s.x -= eta * gx; s.y -= eta * gy; }
        else if (i === 1) { // momentum
          s.vx = 0.9 * s.vx - eta * gx; s.vy = 0.9 * s.vy - eta * gy;
          s.x += s.vx; s.y += s.vy;
        } else { // Adam (β1=.9, β2=.999, bias-corrected)
          const b1 = 0.9, b2 = 0.999, t = steps + 1;
          s.m1 = b1 * s.m1 + (1 - b1) * gx;
          s.m2 = b2 * s.m2 + (1 - b2) * gx * gx;
          s.vx = s.m1 / (1 - Math.pow(b1, t)); s.vy = 0; // track x only for clarity; y handled below
          // simple symmetric Adam for y using separate moments stored on s
          s._m2y = s._m2y || 0; s._m1y = s._m1y || 0;
          s._m1y = b1 * s._m1y + (1 - b1) * gy;
          s._m2y = b2 * s._m2y + (1 - b2) * gy * gy;
          s.x -= eta * (s.m1 / (1 - Math.pow(b1, t))) / (Math.sqrt(s.m2 / (1 - Math.pow(b2, t))) + 1e-8);
          s.y -= eta * (s._m1y / (1 - Math.pow(b1, t))) / (Math.sqrt(s._m2y / (1 - Math.pow(b2, t))) + 1e-8);
        }
        s.x = U.clamp(s.x, -4, 4); s.y = U.clamp(s.y, -4, 4);
        s.hist.push(f(s.x, s.y));
      });
      steps++;
      paint();
    };
    const paint = () => {
      U.q(root, '[data-opout="lr"]').textContent = U.fmt(get("lr"), 2);
      const curves = U.q(root, '[data-op="curves"]');
      curves.innerHTML = "";
      const svg = U.svg("svg", { viewBox: "0 0 340 170", class: "k6-curve", role: "img", "aria-label": "Loss curves of three optimizers" }, null);
      curves.appendChild(svg);
      U.svg("rect", { x: 30, y: 8, width: 300, height: 145, fill: "#fbfdff", stroke: "#d5e2eb", rx: 6 }, svg);
      const allLoss = states.flatMap(s => s.hist.map(v => Math.max(v, 1e-6)));
      const lo = Math.log10(Math.min(...allLoss)), hi = Math.log10(Math.max(...allLoss, 10));
      const span = Math.max(hi - lo, 0.5);
      states.forEach(s => {
        const d = s.hist.map((v, i) => {
          const x = 30 + (i / Math.max(s.hist.length - 1, 1)) * 300;
          const y = 153 - ((Math.log10(Math.max(v, 1e-6)) - lo) / span) * 145;
          return `${i ? "L" : "M"}${U.fmt(x, 1)} ${U.fmt(U.clamp(y, 8, 153), 1)}`;
        }).join("");
        U.svg("path", { d, fill: "none", stroke: RUNNERS[states.indexOf(s)].color, "stroke-width": 2.2 }, svg);
      });
      const finals = states.map(s => s.hist[s.hist.length - 1]);
      U.q(root, '[data-op="legend"]').innerHTML = RUNNERS.map((r, i) =>
        `<span class="k6-weight-chip"><span style="color:${r.color}">■</span> ${r.name}</span><span class="k6-weight-chip">loss <b>${U.fmt(finals[i], 4)}</b></span>`).join(" ");
      const best = finals.indexOf(Math.min(...finals));
      const diverged = finals.some(v => !Number.isFinite(v) || v > 1e6);
      U.q(root, '[data-op="status"]').innerHTML =
        `Steps: <strong>${steps}</strong> · Best optimizer now: <strong>${RUNNERS[best].name}</strong>` +
        (diverged ? " · ⚠ at least one runner diverged — η is too large for this surface!" : "");
    };
    root.addEventListener("input", e => { if (e.target.dataset.op === "lr") paint(); });
    root.addEventListener("change", e => { if (e.target.dataset.op === "surface") { reset(); paint(); } });
    root.addEventListener("click", e => {
      const a = e.target.dataset.op;
      if (a === "run") {
        timer = timer ? null : setInterval(() => { for (let i = 0; i < 2; i++) tick(); if (steps > 120) { clearInterval(timer); timer = null; U.q(root, '[data-op="run"]').textContent = "▶ Race"; } }, 50);
        U.q(root, '[data-op="run"]').textContent = timer ? "⏸ Pause" : "▶ Race";
      } else if (a === "step") { tick(); }
      else if (a === "reset") {
        if (timer) { clearInterval(timer); timer = null; }
        U.q(root, '[data-op="run"]').textContent = "▶ Race";
        reset(); paint();
      }
    });
    reset(); paint();
    return () => { if (timer) clearInterval(timer); };
  };
})();