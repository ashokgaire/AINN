/* Chapter 7 interactive simulations: Deep Learning — CNN digit vision and
   RNN/LSTM server-load forecasting for the NCIT story. Runs 100% offline using
   window.Ch2Sims.util; reuses the generic k5 and c2 visual classes. */
(function () {
  "use strict";
  const Ch2 = (window.Ch2Sims = window.Ch2Sims || {});
  const U = Ch2.util;

  /* -----------------------------------------------------------------------
     Experiment 1: k7-conv-filter — apply 3x3 kernels to a paintable pixel grid
     ----------------------------------------------------------------------- */
  const PRESET_KERNELS = {
    edge: { name: "Edge detect", k: [[0, -1, 0], [-1, 4, -1], [0, -1, 0]] },
    blur: { name: "Box blur", k: [[1 / 9, 1 / 9, 1 / 9], [1 / 9, 1 / 9, 1 / 9], [1 / 9, 1 / 9, 1 / 9]] },
    sharpen: { name: "Sharpen", k: [[0, -1, 0], [-1, 5, -1], [0, -1, 0]] },
    emboss: { name: "Emboss", k: [[-2, -1, 0], [-1, 1, 1], [0, 1, 2]] },
    sobel_x: { name: "Sobel X (vertical edge)", k: [[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]] },
  };
  const DIGIT_GRID = [
    [0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 1, 0, 0],
    [0, 0, 0, 0, 1, 0, 0],
    [0, 0, 0, 0, 1, 0, 0],
    [0, 0, 1, 1, 1, 0, 0],
    [0, 1, 0, 0, 1, 0, 0],
    [0, 0, 1, 1, 1, 0, 0],
  ];

  Ch2["k7-conv-filter"] = function (root) {
    let grid = DIGIT_GRID.map(row => row.slice());
    let kernelName = "edge";
    root.innerHTML = `
      <div class="c2-toolbar">
        <span class="c2-seg-label">3×3 kernel:</span>
        ${Object.entries(PRESET_KERNELS).map(([id, v]) => `<button type="button" data-cv="${id}" class="${id === kernelName ? "selected" : ""}">${v.name}</button>`).join("")}
        <button type="button" data-cv="reset">Reset image</button>
      </div>
      <div class="k7-conv-host">
        <div class="k7-gridwrap"><small class="c2-seg-label">Input (click cells to paint)</small><div class="k7-grid" data-cv="in" style="grid-template-columns:repeat(7,26px)"></div></div>
        <div class="k7-gridwrap"><small class="c2-seg-label">Kernel</small><div class="k7-kernel" data-cv="kernel"></div></div>
        <div class="k7-gridwrap"><small class="c2-seg-label">Feature map (stride 1, valid)</small><div class="k7-grid" data-cv="out" style="grid-template-columns:repeat(5,26px)"></div></div>
      </div>
      <p class="c2-small" data-cv="status"></p>`;
    const drawKernel = () => {
      const host = U.q(root, '[data-cv="kernel"]');
      host.innerHTML = PRESET_KERNELS[kernelName].k.flat().map(v =>
        `<div class="k7-cell ${v === 0 ? "" : v > 0 ? "on" : "hot"}">${Number.isInteger(v) ? v : v.toFixed(2)}</div>`).join("");
    };
    const drawInput = () => {
      const host = U.q(root, '[data-cv="in"]');
      host.innerHTML = grid.map((row, r) => row.map((v, c) =>
        `<div class="k7-cell ${v ? "on" : ""} paintable" data-r="${r}" data-c="${c}">${v}</div>`).join("")).join("");
    };
    const convolve = () => {
      const k = PRESET_KERNELS[kernelName].k;
      const out = [];
      for (let r = 0; r < grid.length - 2; r++) {
        const row = [];
        for (let c = 0; c < grid[0].length - 2; c++) {
          let s = 0;
          for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) s += grid[r + i][c + j] * k[i][j];
          row.push(s);
        }
        out.push(row);
      }
      const maxAbs = Math.max(...out.flat().map(Math.abs), 1e-9);
      U.q(root, '[data-cv="out"]').innerHTML = out.map(row => row.map(v => {
        const n = v / maxAbs;
        const cls = Math.abs(n) > 0.66 ? (n > 0 ? "on" : "hot") : Math.abs(n) > 0.33 ? "warm" : "";
        return `<div class="k7-cell ${cls}">${Math.abs(v) < 0.01 ? "0" : v.toFixed(1)}</div>`;
      }).join("")).join("");
      U.q(root, '[data-cv="status"]').innerHTML =
        `<strong>${PRESET_KERNELS[kernelName].name}</strong>: each output cell = sum of 9 input×kernel products. A CNN learns these kernels from data instead of hand-coding them — that is §7.1.2. Paint different shapes into the input and re-apply!`;
    };
    const redraw = () => { drawKernel(); drawInput(); convolve(); };
    root.addEventListener("click", e => {
      const cell = e.target.closest(".paintable");
      if (cell) {
        grid[Number(cell.dataset.r)][Number(cell.dataset.c)] ^= 1;
        drawInput(); convolve();
        return;
      }
      const btn = e.target.closest("[data-cv]");
      if (!btn) return;
      if (btn.dataset.cv === "reset") { grid = DIGIT_GRID.map(r => r.slice()); redraw(); }
      else if (PRESET_KERNELS[btn.dataset.cv]) {
        kernelName = btn.dataset.cv;
        root.querySelectorAll("[data-cv]").forEach(b => { if (PRESET_KERNELS[b.dataset.cv]) b.classList.toggle("selected", b.dataset.cv === kernelName); });
        redraw();
      }
    });
    redraw();
    return () => {};
  };
  /* -----------------------------------------------------------------------
     Experiment 2: k7-pooling-lab — max vs average pooling on a feature map
     ----------------------------------------------------------------------- */
  Ch2["k7-pooling-lab"] = function (root) {
    const feat = [
      [3, 1, 0, 2, 4],
      [1, 5, 2, 0, 1],
      [0, 2, 6, 1, 0],
      [2, 0, 1, 3, 2],
    ];
    root.innerHTML = `
      <div class="c2-toolbar">
        <span class="c2-seg-label">Pooling:</span>
        <button type="button" data-pl="max" class="selected">Max pool 2×2</button>
        <button type="button" data-pl="avg">Average pool 2×2</button>
        <button type="button" data-pl="stride1">Stride 1 (max)</button>
      </div>
      <div class="k7-conv-host">
        <div class="k7-gridwrap"><small class="c2-seg-label">Feature map (after ReLU)</small><div class="k7-grid" data-pl="feat" style="grid-template-columns:repeat(5,34px)"></div></div>
        <div class="k7-gridwrap"><small class="c2-seg-label">Pooled output</small><div class="k7-grid" data-pl="out" style="grid-template-columns:repeat(3,34px)"></div></div>
      </div>
      <p class="c2-small" data-pl="status"></p>`;
    const draw = mode => {
      U.q(root, '[data-pl="feat"]').innerHTML = feat.map(row => row.map(v =>
        `<div class="k7-cell ${v >= 5 ? "hot" : v >= 3 ? "warm" : v ? "on" : ""}" style="width:34px">${v}</div>`).join("")).join("");
      const out = [];
      const stride = mode === "stride1" ? 1 : 2;
      for (let r = 0; r + stride <= feat.length; r += stride) {
        const row = [];
        for (let c = 0; c + stride <= feat[0].length; c += stride) {
          const win = [feat[r][c], feat[r][c + 1], feat[r + 1][c], feat[r + 1][c + 1]];
          row.push(mode === "avg" ? win.reduce((s, v) => s + v, 0) / 4 : Math.max(...win));
        }
        out.push(row);
      }
      U.q(root, '[data-pl="out"]').innerHTML = out.map(row => row.map(v =>
        `<div class="k7-cell ${v >= 4 ? "hot" : v >= 2 ? "warm" : v ? "on" : ""}" style="width:34px">${mode === "avg" ? v.toFixed(2) : v}</div>`).join("")).join("");
      U.q(root, '[data-pl="status"]').innerHTML = mode === "avg"
        ? "<strong>Average pooling</strong> smooths the map — good for texture statistics, but it blurs away the sharp '5' spike."
        : mode === "stride1"
          ? "<strong>Stride 1</strong> keeps more spatial detail (bigger output) at extra compute cost — trade-off seen in real CNNs (§7.1.2)."
          : "<strong>Max pooling</strong> keeps the strongest activation in each 2×2 window — the classic choice for shape detection. Output shrinks 4×, cutting compute for later layers.";
    };
    root.addEventListener("click", e => {
      const btn = e.target.closest("[data-pl]");
      if (!btn || !btn.dataset.pl || btn.dataset.pl === "feat" || btn.dataset.pl === "out" || btn.dataset.pl === "status") return;
      root.querySelectorAll("[data-pl]").forEach(b => { if (["max", "avg", "stride1"].includes(b.dataset.pl)) b.classList.toggle("selected", b === btn); });
      draw(btn.dataset.pl);
    });
    draw("max");
    return () => {};
  };
  /* -----------------------------------------------------------------------
     Experiment 3: k7-rnn-unroll — unroll a simple RNN over an NCIT server-load
     sequence; step through hidden states and see the running prediction.
     ----------------------------------------------------------------------- */
  const LOAD_SEQ = [0.2, 0.3, 0.5, 0.8, 0.9, 0.6, 0.4, 0.3, 0.5, 0.75, 0.95, 0.6];

  Ch2["k7-rnn-unroll"] = function (root) {
    let h = 0, t = 0, timer = null;
    root.innerHTML = `
      <div class="c2-toolbar">
        <button type="button" class="button-primary" data-rn="run">▶ Unroll</button>
        <button type="button" data-rn="step">Step</button>
        <button type="button" data-rn="reset">Reset</button>
        <label class="c2-slider" style="flex:1;min-width:220px">RNN weight w_h<input type="range" min="-1.5" max="1.5" step="0.05" value="0.8" data-rn="wh"><output data-rnout="wh">0.80</output></label>
      </div>
      <div class="k7-seq" data-rn="strip"></div>
      <div class="k7-bars" data-rn="bars"></div>
      <p class="c2-small" data-rn="status"></p>
      <p class="c2-small">h_t = tanh(w_h·h_{t-1} + x_t); prediction ŷ_t = h_t. The hidden state is the network's <strong>memory</strong> — slide w_h negative to see it oscillate, or watch a strong positive w_h carry load spikes forward (§7.2.1).</p>`;
    const wh = () => Number(U.q(root, '[data-rn="wh"]').value);
    const paint = () => {
      U.q(root, '[data-rnout="wh"]').textContent = U.fmt(wh(), 2);
      U.q(root, '[data-rn="strip"]').innerHTML = LOAD_SEQ.map((x, i) =>
        `<div class="k7-step ${i < t ? "active" : ""}"><small>t=${i + 1}</small><strong>x=${x.toFixed(2)}</strong></div>`).join('<span style="color:#94a6b6">→</span>');
      const vals = LOAD_SEQ.slice(0, t).map((_, i) => {
        // recompute hidden states from scratch for the current w_h
        let hh = 0;
        for (let j = 0; j <= i; j++) hh = Math.tanh(wh() * hh + LOAD_SEQ[j]);
        return hh;
      });
      U.q(root, '[data-rn="bars"]').innerHTML = vals.map((v, i) =>
        `<div class="k7-bar ${v >= 0 ? "pos" : "neg"}" style="height:${Math.abs(v) * 100}%"><span>${i + 1}</span></div>`).join("");
      U.q(root, '[data-rn="status"]').innerHTML = t === 0
        ? "Hidden state h₀ = 0. Press <strong>Step</strong> to feed the first server-load reading."
        : `After t=${t}: h = <strong>${U.fmt(vals[vals.length - 1], 3)}</strong> · next-load forecast ŷ = <strong>${U.fmt(vals[vals.length - 1], 2)}</strong>` +
          (t === LOAD_SEQ.length ? " — sequence complete! An LSTM adds gates so this memory survives longer (§7.2.2)." : "");
    };
    const step = () => { if (t < LOAD_SEQ.length) { t++; paint(); } else if (timer) { clearInterval(timer); timer = null; U.q(root, '[data-rn="run"]').textContent = "▶ Unroll"; } };
    root.addEventListener("input", e => { if (e.target.dataset.rn === "wh") paint(); });
    root.addEventListener("click", e => {
      const a = e.target.dataset.rn;
      if (a === "run") {
        timer = timer ? null : setInterval(step, 420);
        U.q(root, '[data-rn="run"]').textContent = timer ? "⏸ Pause" : "▶ Unroll";
      } else if (a === "step") step();
      else if (a === "reset") {
        if (timer) { clearInterval(timer); timer = null; }
        U.q(root, '[data-rn="run"]').textContent = "▶ Unroll";
        t = 0; paint();
      }
    });
    paint();
    return () => { if (timer) clearInterval(timer); };
  };
  /* -----------------------------------------------------------------------
     Experiment 4: k7-lstm-gates — forget/input/output gates on a toy sequence;
     learners see why LSTM memory survives where a plain RNN fades.
     ----------------------------------------------------------------------- */
  const LSTM_SEQ = [1, 0, 1, 0, 0, 1, 1, 0]; // e.g. "spike in load" events

  Ch2["k7-lstm-gates"] = function (root) {
    let t = 0, timer = null;
    root.innerHTML = `
      <div class="c2-toolbar">
        <button type="button" class="button-primary" data-lg="run">▶ Run sequence</button>
        <button type="button" data-lg="step">Step</button>
        <button type="button" data-lg="reset">Reset</button>
        <label class="c2-slider" style="flex:1;min-width:220px">Forget-gate bias b_f<input type="range" min="-2" max="2" step="0.1" value="1" data-lg="bf"><output data-lgout="bf">1.0</output></label>
      </div>
      <div class="k7-gate-row" data-lg="gates"></div>
      <div class="k7-seq" data-lg="strip"></div>
      <p class="c2-small" data-lg="status"></p>
      <p class="c2-small">Teaching LSTM (one cell): f_t = σ(b_f + x_t), i_t = σ(−b_f + x_t), c_t = f_t·c_{t-1} + i_t·x_t, o_t = σ(b_f), ŷ_t = o_t·tanh(c_t). With <strong>b_f &gt; 0</strong> the cell remembers long; with <strong>b_f &lt; 0</strong> it forgets fast — the gate bias literally controls memory horizon (§7.2.2).</p>`;
    const bf = () => Number(U.q(root, '[data-lg="bf"]').value);
    const sig = z => 1 / (1 + Math.exp(-z));
    const paint = () => {
      U.q(root, '[data-lgout="bf"]').textContent = U.fmt(bf(), 1);
      // recompute states for current bias
      let c = 0; const states = [];
      for (let i = 0; i < t; i++) {
        const x = LSTM_SEQ[i];
        const f = sig(bf() + x), inn = sig(-bf() + x);
        c = f * c + inn * x;
        states.push({ x, f, i: inn, c, y: sig(bf()) * Math.tanh(c) });
      }
      const last = states[states.length - 1];
      U.q(root, '[data-lg="gates"]').innerHTML = last ? `
        <div class="k7-gate"><small>forget f_t</small><strong>${U.fmt(last.f, 2)}</strong></div>
        <div class="k7-gate"><small>input i_t</small><strong>${U.fmt(last.i, 2)}</strong></div>
        <div class="k7-gate"><small>cell c_t</small><strong>${U.fmt(last.c, 2)}</strong></div>
        <div class="k7-gate"><small>output ŷ_t</small><strong>${U.fmt(last.y, 2)}</strong></div>`
        : `<div class="k7-gate"><small>cell c</small><strong>0.00</strong></div><div class="k7-gate"><small>—</small><strong>waiting…</strong></div><div class="k7-gate"><small>—</small><strong>—</strong></div><div class="k7-gate"><small>—</small><strong>—</strong></div>`;
      U.q(root, '[data-lg="strip"]').innerHTML = LSTM_SEQ.map((x, i) =>
        `<div class="k7-step ${i < t ? "active" : ""}"><small>t=${i + 1}</small><strong>${x ? "▮" : "▯"}</strong><small>c=${i < t ? U.fmt(states[i].c, 2) : "—"}</small></div>`).join('<span style="color:#94a6b6">→</span>');
      U.q(root, '[data-lg="status"]').innerHTML = t === 0
        ? "Cell state c₀ = 0. Step through the event sequence and watch c grow or decay."
        : `t=${t}: cell state <strong>${U.fmt(last.c, 2)}</strong>. ` +
          (bf() > 0.5 ? "High forget bias → the cell holds memory across many steps (long-range dependence!)." :
           bf() < -0.5 ? "Negative forget bias → the cell wipes itself quickly; only recent inputs matter." :
           "Neutral gates → memory decays at a moderate rate.");
    };
    const step = () => { if (t < LSTM_SEQ.length) { t++; paint(); } else if (timer) { clearInterval(timer); timer = null; U.q(root, '[data-lg="run"]').textContent = "▶ Run sequence"; } };
    root.addEventListener("input", e => { if (e.target.dataset.lg === "bf") paint(); });
    root.addEventListener("click", e => {
      const a = e.target.dataset.lg;
      if (a === "run") {
        timer = timer ? null : setInterval(step, 480);
        U.q(root, '[data-lg="run"]').textContent = timer ? "⏸ Pause" : "▶ Run sequence";
      } else if (a === "step") step();
      else if (a === "reset") {
        if (timer) { clearInterval(timer); timer = null; }
        U.q(root, '[data-lg="run"]').textContent = "▶ Run sequence";
        t = 0; paint();
      }
    });
    paint();
    return () => { if (timer) clearInterval(timer); };
  };
  /* -----------------------------------------------------------------------
     Experiment 5: k7-transfer-lab — training from scratch vs transfer learning
     as the labelled dataset grows (teaching curves, §7.3.1).
     ----------------------------------------------------------------------- */
  Ch2["k7-transfer-lab"] = function (root) {
    root.innerHTML = `
      <div class="c2-cols">
        <section class="k5-sim-panel">
          <h4>Dataset size &amp; strategy</h4>
          <label class="c2-slider">Labelled images N<input type="range" min="10" max="5000" step="10" value="200" data-tl="n"><output data-tlout="n">200</output></label>
          <div class="c2-formula" data-tl="status"></div>
          <p class="c2-small">Teaching model: accuracy ≈ asymptote · (1 − e^(−N/τ)). From scratch needs τ ≈ 900 labelled samples per class to shine; a <strong>pretrained backbone</strong> (transfer learning) starts with τ ≈ 60 because its filters already detect edges and textures. Drag N and compare — this is why the Final Assignment fine-tunes a pretrained Qwen instead of training from scratch!</p>
        </section>
        <section class="k5-sim-panel">
          <h4>Test accuracy vs data</h4>
          <div data-tl="curves"></div>
          <div class="c2-toolbar">
            <span class="k7-chip"><span style="color:#c0412b">■</span> From scratch</span>
            <span class="k7-chip"><span style="color:#1e8a74">■</span> Transfer (pretrained)</span>
          </div>
        </section>
      </div>`;
    const N = () => Number(U.q(root, '[data-tl="n"]').value);
    const acc = (n, tau, asymptote) => asymptote * (1 - Math.exp(-n / tau));
    const draw = () => {
      const n = N();
      U.q(root, '[data-tlout="n"]').textContent = String(n);
      const aScratch = acc(n, 900, 0.97), aTransfer = acc(n, 60, 0.99);
      U.q(root, '[data-tl="status"]').innerHTML =
        `N = ${n}: scratch <strong>${U.fmt(aScratch * 100, 1)}%</strong> · transfer <strong>${U.fmt(aTransfer * 100, 1)}%</strong><br>` +
        (n < 300 ? "⚠ Tiny data: transfer learning wins by a mile — frozen features + a small fine-tuned head."
          : n < 1500 ? "Moderate data: transfer still ahead, but scratch is catching up."
            : "Large data: scratch can now match transfer — at the cost of far more compute and weeks of training.");
      const svg = U.svg("svg", { viewBox: "0 0 340 180", class: "k7-curve", role: "img", "aria-label": "Accuracy versus dataset size for scratch and transfer learning" }, null);
      U.q(root, '[data-tl="curves"]').innerHTML = "";
      U.q(root, '[data-tl="curves"]').appendChild(svg);
      U.svg("rect", { x: 34, y: 10, width: 296, height: 150, fill: "#fbfdff", stroke: "#d5e2eb", rx: 6 }, svg);
      const xs = Array.from({ length: 60 }, (_, i) => 10 + Math.pow(i / 59, 2) * 4990);
      const path = (tau, asy) => "M" + xs.map((x, i) => {
        const px = 34 + (Math.log10(x) - 1) / (Math.log10(5000) - 1) * 296;
        const py = 160 - acc(x, tau, asy) * 150;
        return `${U.fmt(px, 1)} ${U.fmt(py, 1)}`;
      }).join("L");
      U.svg("path", { d: path(900, 0.97), fill: "none", stroke: "#c0412b", "stroke-width": 2.4 }, svg);
      U.svg("path", { d: path(60, 0.99), fill: "none", stroke: "#1e8a74", "stroke-width": 2.4 }, svg);
      const mx = 34 + (Math.log10(n) - 1) / (Math.log10(5000) - 1) * 296;
      U.svg("line", { x1: mx, y1: 10, x2: mx, y2: 160, stroke: "#c98714", "stroke-width": 2, "stroke-dasharray": "5 4" }, svg);
      U.svg("circle", { cx: mx, cy: 160 - aScratch * 150, r: 5, fill: "#c0412b" }, svg);
      U.svg("circle", { cx: mx, cy: 160 - aTransfer * 150, r: 5, fill: "#1e8a74" }, svg);
    };
    root.addEventListener("input", e => { if (e.target.dataset.tl === "n") draw(); });
    draw();
    return () => {};
  };
  /* -----------------------------------------------------------------------
     Experiment 6: k7-cnn-pipeline — step a small image through
     conv → ReLU → pool → flatten → FC → softmax and watch shapes shrink.
     ----------------------------------------------------------------------- */
  const PIPE_IMAGE = [
    [0, 0, 0, 0, 0, 0, 0, 0],
    [0, 1, 1, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 0, 1, 0, 0, 0, 0],
    [0, 0, 1, 1, 1, 0, 0, 0],
    [0, 1, 0, 0, 1, 0, 0, 0],
    [0, 0, 1, 1, 1, 0, 0, 0],
    [0, 0, 0, 0, 0, 0, 0, 0],
  ];

  Ch2["k7-cnn-pipeline"] = function (root) {
    let stage = 0;
    const STAGES = ["Input", "Conv 3×3", "ReLU", "Max pool 2×2", "Flatten", "FC → softmax"];
    root.innerHTML = `
      <div class="c2-toolbar">
        <button type="button" class="button-primary" data-cp="next">Next stage →</button>
        <button type="button" data-cp="back">← Back</button>
        <button type="button" data-cp="reset">Reset</button>
        <span class="c2-status" data-cp="status"></span>
      </div>
      <div class="k7-conv-host" data-cp="view"></div>
      <p class="c2-small" data-cp="note"></p>`;
    const NOTES = [
      "<strong>Input:</strong> one 8×8 grayscale channel. A colour image would be 3 channels (R,G,B) — the conv layer learns 3×3×3 kernels.",
      "<strong>Convolution:</strong> a 3×3 kernel slides over the image (stride 1). Here the kernel is [[1,1,1],[1,0,-1],[-1,-1,-1]]-style edge detector; real CNNs <em>learn</em> hundreds of such kernels.",
      "<strong>ReLU:</strong> max(0, z) per cell — nonlinearity! Without it, stacking layers would collapse into one linear map (§6.3.2.2).",
      "<strong>Max pooling:</strong> 2×2 windows shrink the map 4× while keeping the strongest activations — translation tolerance and fewer parameters downstream (§7.1.2).",
      "<strong>Flatten:</strong> the 3-D tensor becomes one long vector — the bridge between feature extraction and the classifier.",
      "<strong>Fully connected → softmax:</strong> every vector element influences every class logit; softmax turns logits into probabilities. Cross-entropy then drives the gradient (§6.4.2).",
    ];
    const grid = (mat, cls) => `<div class="k7-grid" style="grid-template-columns:repeat(${mat[0].length},${cls === "small" ? 22 : 26}px)">${mat.flat().map(v => {
      const n = typeof v === "number" ? v : 0;
      const c = Math.abs(n) > 0.66 ? (n > 0 ? "on" : "hot") : Math.abs(n) > 0.33 ? "warm" : "";
      return `<div class="k7-cell ${c}" ${cls === "small" ? 'style="width:22px;height:22px"' : ""}>${typeof v === "number" ? (Number.isInteger(v) ? v : v.toFixed(1)) : v}</div>`;
    }).join("")}</div>`;
    const convStep = img => {
      const k = [[1, 0, -1], [1, 0, -1], [1, 0, -1]]; // vertical edge detector
      const out = [];
      for (let r = 0; r < img.length - 2; r++) {
        const row = [];
        for (let c = 0; c < img[0].length - 2; c++) {
          let s = 0;
          for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) s += img[r + i][c + j] * k[i][j];
          row.push(s);
        }
        out.push(row);
      }
      return out;
    };
    const relu = m => m.map(row => row.map(v => Math.max(0, v)));
    const pool = m => {
      const out = [];
      for (let r = 0; r < m.length; r += 2) {
        const row = [];
        for (let c = 0; c < m[0].length; c += 2) row.push(Math.max(m[r][c], m[r][c + 1], m[r + 1][c], m[r + 1][c + 1]));
        out.push(row);
      }
      return out;
    };
    const draw = () => {
      const view = U.q(root, '[data-cp="view"]');
      let html = "";
      if (stage >= 0) html += `<div class="k7-gridwrap"><small class="c2-seg-label">${STAGES[0]}</small>${grid(PIPE_IMAGE)}</div>`;
      if (stage >= 1) {
        const conv = convStep(PIPE_IMAGE);
        html += `<div class="k7-gridwrap"><small class="c2-seg-label">${STAGES[1]}</small>${grid(conv, "small")}</div>`;
        if (stage >= 2) {
          const act = relu(conv);
          html += `<div class="k7-gridwrap"><small class="c2-seg-label">${STAGES[2]}</small>${grid(act, "small")}</div>`;
          if (stage >= 3) {
            const pooled = pool(act);
            html += `<div class="k7-gridwrap"><small class="c2-seg-label">${STAGES[3]}</small>${grid(pooled)}</div>`;
            if (stage >= 4) {
              const flat = pooled.flat();
              html += `<div class="k7-gridwrap"><small class="c2-seg-label">${STAGES[4]} (n=${flat.length})</small><div class="k7-seq">${flat.map(v => `<span class="k7-chip">${typeof v === "number" ? v.toFixed(1) : v}</span>`).join("")}</div></div>`;
              if (stage >= 5) {
                const logits = flat.map((v, i) => v * (0.8 + 0.3 * ((i * 7) % 5) / 4));
                const mx = Math.max(...logits);
                const exps = logits.map(l => Math.exp(l - mx));
                const sum = exps.reduce((s, v) => s + v, 0);
                const probs = exps.map(e => e / sum);
                const classes = ["digit 1", "digit 7", "noise", "other"];
                html += `<div class="k7-gridwrap"><small class="c2-seg-label">${STAGES[5]}</small><div class="k7-seq">${probs.map((p, i) => `<span class="k7-chip"><span>${classes[i % classes.length]}</span><b>${(p * 100).toFixed(1)}%</b></span>`).join("")}</div></div>`;
              }
            }
          }
        }
      }
      view.innerHTML = html;
      U.q(root, '[data-cp="status"]').textContent = `Stage ${stage + 1} / ${STAGES.length}: ${STAGES[stage]}`;
      U.q(root, '[data-cp="note"]').innerHTML = NOTES[stage];
    };
    root.addEventListener("click", e => {
      const a = e.target.dataset.cp;
      if (a === "next") { stage = Math.min(stage + 1, STAGES.length - 1); draw(); }
      else if (a === "back") { stage = Math.max(stage - 1, 0); draw(); }
      else if (a === "reset") { stage = 0; draw(); }
    });
    draw();
    return () => {};
  };
})();