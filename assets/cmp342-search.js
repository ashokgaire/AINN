/* CMP 342 course search: an Elasticsearch-style engine that runs in the browser.
 *
 * Index: window.CMP342_SEARCH (search_index.js, written by scripts/build_search_index.py) is a
 * list of documents; the inverted index is built from it on first use.
 *
 * Ranking: BM25 over three fields (title x4, tags x2, body x1), coordination (documents that
 * contain more of the query words rank higher), a small bonus when the whole query appears in the
 * title, and a small prior per content type.
 * Matching: lower-casing, accent folding, a light English stemmer, abbreviations and their long
 * forms (cnn = convolutional neural network, a* = a star, ...), prefix matching (backprop finds
 * backpropagation) and fuzzy matching for typos (hueristic finds heuristic).
 * Query syntax: "exact phrase", -exclude, +must, OR, and filters ch:3  type:past  year:2025.
 *
 * Pages use it in two ways:
 *   - a search box (nav button, "/" or Ctrl+K) that opens a quick-results panel, on every page;
 *   - the full results page, search.html, with facets, filters and paging.
 * Hub pages also call highlightTarget() so a link like question_bank.html?q=bayes#qb-4-s3
 * opens that answer and marks the words.
 */
(function (global) {
  "use strict";

  // ------------------------------------------------------------------ text analysis
  const STOP = new Set(("a an and are as at be been by can could did do does each for from had has have how i if in into " +
    "is it its me my no not of on or our so such than that the their them then there these they this those to was " +
    "we were what when where which while who whom why will with would you your").split(" "));

  // Abbreviation <-> long form. Both sides of every pair index to the same extra token.
  const ALIASES = {
    "astar": ["a star", "a*"],
    "cnn": ["convolutional neural network", "convolutional neural networks", "convnet", "convnets", "conv net"],
    "rnn": ["recurrent neural network", "recurrent neural networks"],
    "lstm": ["long short term memory"],
    "gru": ["gated recurrent unit"],
    "mlp": ["multilayer perceptron", "multi layer perceptron", "multilayer perceptrons"],
    "ann": ["artificial neural network", "artificial neural networks"],
    "bfs": ["breadth first search", "breadth first"],
    "dfs": ["depth first search", "depth first"],
    "dls": ["depth limited search", "depth limited"],
    "ids": ["iterative deepening search", "iterative deepening", "iddfs"],
    "ucs": ["uniform cost search", "uniform cost"],
    "gbfs": ["greedy best first search", "greedy best first"],
    "alphabeta": ["alpha beta", "alpha beta pruning", "αβ"],
    "ga": ["genetic algorithm", "genetic algorithms"],
    "csp": ["constraint satisfaction problem", "constraint satisfaction problems", "constraint satisfaction"],
    "fol": ["first order logic", "first order predicate logic", "fopl", "predicate logic"],
    "nlp": ["natural language processing"],
    "peas": ["performance environment actuators sensors", "performance measure environment actuators sensors"],
    "kmeans": ["k means"],
    "knn": ["k nearest neighbour", "k nearest neighbours", "k nearest neighbor", "k nearest neighbors"],
    "svm": ["support vector machine", "support vector machines"],
    "gan": ["generative adversarial network", "generative adversarial networks"],
    "rl": ["reinforcement learning"],
    "ml": ["machine learning"],
    "dl": ["deep learning"],
    "ai": ["artificial intelligence"],
    "sgd": ["stochastic gradient descent"],
    "gd": ["gradient descent"],
    "relu": ["rectified linear unit"],
    "bayesnet": ["bayesian network", "bayesian networks", "bayes net", "bayes nets", "belief network", "belief networks", "bayes network"],
    "dqn": ["deep q network", "deep q learning"],
    "lora": ["low rank adaptation"],
    "llm": ["large language model", "large language models"],
    "backprop": ["backpropagation", "back propagation", "backward propagation", "error backpropagation"],
    "hillclimb": ["hill climbing", "hill climb"],
    "meansend": ["means end analysis", "means ends analysis", "means end"],
    "cnf": ["conjunctive normal form"],
    "mdp": ["markov decision process", "markov decision processes"],
    "tsp": ["travelling salesman", "traveling salesman", "travelling salesperson"],
    "cf": ["certainty factor", "certainty factors"],
    "es": ["expert system", "expert systems"],
    "kb": ["knowledge base"],
    "xor": ["exclusive or"],
    "bptt": ["backpropagation through time"],
    "rlhf": ["reinforcement learning from human feedback"]
  };
  const IRREGULAR = {matrices: "matrix", vertices: "vertex", indices: "index", analyses: "analysis",
    hypotheses: "hypothesis", children: "child", criteria: "criterion", heuristics: "heuristic", data: "data",
    neurons: "neuron", bias: "bias", biases: "bias", axes: "axis", phenomena: "phenomenon"};

  function fold(s) {
    return String(s).toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, "")
      .replace(/α/g, "alpha").replace(/β/g, "beta").replace(/δ/g, "delta").replace(/η/g, "eta")
      .replace(/σ/g, "sigma").replace(/λ/g, "lambda").replace(/θ/g, "theta").replace(/γ/g, "gamma");
  }
  function stem(w) {
    if (IRREGULAR[w]) return IRREGULAR[w];
    if (w.length <= 3 || /^\d/.test(w)) return w;
    let s = w;
    if (s.length > 4 && s.endsWith("ies")) s = s.slice(0, -3) + "y";
    else if (s.endsWith("sses")) s = s.slice(0, -2);
    else if (/(ch|sh|x|z)es$/.test(s)) s = s.slice(0, -2);
    else if (s.endsWith("s") && !/(ss|us|is|as|os)$/.test(s)) s = s.slice(0, -1);
    if (s.length > 5 && s.endsWith("ing")) { s = s.slice(0, -3); if (/([^aeiouslz])\1$/.test(s)) s = s.slice(0, -1); }
    else if (s.length > 4 && s.endsWith("ed") && !s.endsWith("eed")) { s = s.slice(0, -2); if (/([^aeiouslz])\1$/.test(s)) s = s.slice(0, -1); }
    if (s.length > 7 && s.endsWith("ational")) s = s.slice(0, -7) + "ate";
    else if (s.length > 7 && s.endsWith("ization")) s = s.slice(0, -7) + "ize";
    else if (s.length > 6 && s.endsWith("ness")) s = s.slice(0, -4);
    else if (s.length > 5 && s.endsWith("ly")) s = s.slice(0, -2);
    if (s.length > 4 && s.endsWith("e")) s = s.slice(0, -1);
    return s;
  }
  // Words of a text, folded; "a*" kept as one word so it can map to astar.
  function words(text) {
    return fold(text).replace(/\ba\s?\*/g, " astar ").match(/[a-z0-9]+/g) || [];
  }
  // Alias phrases as word lists, indexed by first word.
  const PHRASES = new Map();
  const ALIAS_WORDS = {};
  for (const canon in ALIASES) {
    ALIAS_WORDS[canon] = new Set();
    for (const p of [canon, ...ALIASES[canon]]) {
      const ws = words(p);
      if (!ws.length) continue;
      ws.forEach(w => ALIAS_WORDS[canon].add(stem(w)));
      if (!PHRASES.has(ws[0])) PHRASES.set(ws[0], []);
      PHRASES.get(ws[0]).push({ws, canon});
    }
  }
  for (const list of PHRASES.values()) list.sort((a, b) => b.ws.length - a.ws.length);
  // Tokens of a text: stemmed words (stop words and single letters dropped) plus alias tokens.
  function analyze(text, keepStop) {
    const ws = words(text);
    const out = [];
    for (let i = 0; i < ws.length; i++) {
      const cands = PHRASES.get(ws[i]);
      if (cands) {
        for (const c of cands) {
          let ok = true;
          for (let k = 1; k < c.ws.length; k++) if (ws[i + k] !== c.ws[k]) { ok = false; break; }
          if (ok) { out.push(c.canon); break; }
        }
      }
      const w = ws[i];
      if (w.length < 2 && !/\d/.test(w)) continue;
      if (!keepStop && STOP.has(w)) continue;
      out.push(stem(w));
    }
    return out;
  }

  // Damerau-Levenshtein distance with an early exit above max.
  function editDistance(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    let prev2 = null, prev = Array.from({length: b.length + 1}, (_, j) => j);
    for (let i = 1; i <= a.length; i++) {
      const cur = [i];
      let rowMin = i;
      for (let j = 1; j <= b.length; j++) {
        let v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
        if (prev2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, prev2[j - 2] + 1);
        cur.push(v);
        if (v < rowMin) rowMin = v;
      }
      if (rowMin > max) return max + 1;
      prev2 = prev; prev = cur;
    }
    return prev[b.length];
  }

  // ------------------------------------------------------------------ the index
  const FIELD_WEIGHT = {h: 4, g: 2, x: 1};
  const TYPE_PRIOR = {past: 1.15, question: 1.06, slide: 1, guide: 1, lab: 0.95, assessment: 0.85};
  const K1 = 1.2, B = 0.6;

  function Engine(data) {
    this.docs = data.docs;
    this.types = data.types || {};
    this.scope = data.scope;
    this.postings = new Map();   // term -> [[doc, weighted tf], ...]
    this.surface = new Map();    // term -> Map(word -> count), to suggest real words
    this.len = new Float64Array(this.docs.length);
    let total = 0;
    this.docs.forEach((d, i) => {
      const tf = new Map();
      let n = 0;
      for (const f of ["h", "g", "x"]) {
        const toks = analyze(d[f] || "");
        n += toks.length * (f === "x" ? 1 : 0.5);
        for (const t of toks) tf.set(t, (tf.get(t) || 0) + FIELD_WEIGHT[f]);
      }
      for (const [t, w] of tf) {
        let p = this.postings.get(t);
        if (!p) this.postings.set(t, p = []);
        p.push([i, w]);
      }
      this.len[i] = n;
      total += n;
      d._n = " " + words(d.h + " " + (d.g || "") + " " + d.x).join(" ") + " ";
    });
    this.avg = total / Math.max(1, this.docs.length);
    this.vocab = [...this.postings.keys()].sort();
    for (const d of this.docs) {
      for (const w of (fold(d.h + " " + d.x).match(/[a-z][a-z0-9]+/g) || [])) {
        const t = stem(w);
        let m = this.surface.get(t);
        if (!m) this.surface.set(t, m = new Map());
        if (m.size < 6 || m.has(w)) m.set(w, (m.get(w) || 0) + 1);
      }
    }
  }

  Engine.prototype.df = function (t) { const p = this.postings.get(t); return p ? p.length : 0; };
  Engine.prototype.idf = function (t) {
    const N = this.docs.length, df = this.df(t);
    return Math.log(1 + (N - df + 0.5) / (df + 0.5));
  };
  Engine.prototype.prefixTerms = function (t, cap) {
    let lo = 0, hi = this.vocab.length;
    while (lo < hi) { const mid = (lo + hi) >> 1; if (this.vocab[mid] < t) lo = mid + 1; else hi = mid; }
    const out = [];
    for (let i = lo; i < this.vocab.length && this.vocab[i].startsWith(t); i++) if (this.vocab[i] !== t) out.push(this.vocab[i]);
    return out.sort((a, b) => this.df(b) - this.df(a)).slice(0, cap);
  };
  Engine.prototype.fuzzyTerms = function (t) {
    const max = t.length <= 4 ? 1 : 2;
    const out = [];
    for (const v of this.vocab) {
      if (Math.abs(v.length - t.length) > max || v === t) continue;
      if (v[0] !== t[0] && t.length < 7) continue;   // typos rarely hit the first letter
      const d = editDistance(t, v, max);
      if (d <= max) out.push({v, d});
    }
    return out.sort((a, b) => a.d - b.d || this.df(b.v) - this.df(a.v)).slice(0, 6);
  };
  Engine.prototype.surfaceOf = function (t) {
    const m = this.surface.get(t);
    if (!m) return t;
    return [...m.entries()].sort((a, b) => b[1] - a[1])[0][0];
  };

  // ------------------------------------------------------------------ query parsing
  const TYPE_ALIASES = {slide: "slide", slides: "slide", deck: "slide", lecture: "slide", reading: "slide",
    past: "past", paper: "past", papers: "past", pastpaper: "past", pastpapers: "past", pu: "past", old: "past",
    question: "question", questions: "question", qb: "question", bank: "question", practice: "question",
    guide: "guide", exam: "guide", lab: "lab", labs: "lab", notebook: "lab", colab: "lab",
    assessment: "assessment", assessments: "assessment", rubric: "assessment", project: "assessment", assignment: "assessment"};

  function parseQuery(q) {
    const out = {text: "", terms: [], must: [], not: [], phrases: [], notPhrases: [], filters: {type: [], ch: [], year: []}, or: false};
    let rest = String(q || "");
    rest = rest.replace(/(^|\s)(-?)"([^"]+)"/g, (_, sp, neg, p) => { (neg ? out.notPhrases : out.phrases).push(p); return " "; });
    rest = rest.replace(/(^|\s)(ch|chapter|type|in|year|y):(\S+)/gi, (_, sp, key, val) => {
      key = key.toLowerCase();
      for (const v of val.toLowerCase().split(",")) {
        if (key === "type" || key === "in") { const t = TYPE_ALIASES[v]; if (t) out.filters.type.push(t); }
        else if (key === "year" || key === "y") { if (/^\d{4}$/.test(v)) out.filters.year.push(v); }
        else if (/^\d$/.test(v)) out.filters.ch.push(v);
      }
      return " ";
    });
    if (/\sOR\s/.test(rest)) { out.or = true; rest = rest.replace(/\sOR\s/g, " "); }
    rest = rest.replace(/(^|\s)-(\S+)/g, (_, sp, w) => { out.not.push(...analyze(w)); return " "; });
    rest = rest.replace(/(^|\s)\+(\S+)/g, (_, sp, w) => { const t = analyze(w); out.must.push(...t); return " " + w; });
    out.text = rest.trim();
    const seen = new Set();
    // Words of the phrases are query terms too, so phrase documents also rank.
    for (const t of analyze(out.text + " " + out.phrases.join(" "), false)) if (!seen.has(t)) { seen.add(t); out.terms.push(t); }
    if (!out.terms.length && out.text) for (const t of analyze(out.text, true)) if (!seen.has(t)) { seen.add(t); out.terms.push(t); }
    out.trailing = /[a-z0-9]$/i.test(String(q || "")) ? out.terms[out.terms.length - 1] : null;
    return out;
  }
  function normPhrase(p) { return " " + words(p).join(" ") + " "; }

  // ------------------------------------------------------------------ search
  Engine.prototype.search = function (q, opts) {
    opts = opts || {};
    const t0 = performance.now();
    const pq = parseQuery(q);
    const filters = {
      type: new Set([...(opts.type || []), ...pq.filters.type]),
      ch: new Set([...(opts.ch || []), ...pq.filters.ch].map(String)),
      year: new Set([...(opts.year || []), ...pq.filters.year].map(String))
    };
    const scores = new Map(), matched = new Map(), hitTerms = new Map();
    const expansions = [];
    const suggestions = [];
    for (const t of pq.terms) {
      const exp = [[t, 1]];
      const df = this.df(t);
      // Prefix matching: always for the word being typed (weaker once it is a known word),
      // otherwise only for fragments that are rare or absent as whole words (backprop -> backpropagation).
      const w = t === pq.trailing ? (df >= 5 ? 0.35 : 0.8) : (df < 3 ? 0.55 : 0);
      if (w && t.length >= 3 && !/^\d+$/.test(t)) {
        for (const v of this.prefixTerms(t, 40)) exp.push([v, w]);
      }
      if (df < 3 && t.length >= 4 && !/\d/.test(t)) {
        const fz = this.fuzzyTerms(t);
        for (const {v, d} of fz) exp.push([v, d === 1 ? 0.5 : 0.35]);
        if (!df && fz.length) suggestions.push([t, fz[0].v]);
      }
      expansions.push(exp);
      const best = new Map();
      for (const [term, w] of exp) {
        const p = this.postings.get(term);
        if (!p) continue;
        const idf = this.idf(term);
        for (const [i, tf] of p) {
          const s = w * idf * (tf * (K1 + 1)) / (tf + K1 * (1 - B + B * this.len[i] / this.avg));
          if (s > (best.get(i) || 0)) best.set(i, s);
          let h = hitTerms.get(i);
          if (!h) hitTerms.set(i, h = new Set());
          h.add(term);
        }
      }
      for (const [i, s] of best) {
        scores.set(i, (scores.get(i) || 0) + s);
        matched.set(i, (matched.get(i) || 0) + 1);
      }
    }
    const nTerms = pq.terms.length;
    let ids;
    if (nTerms) ids = [...scores.keys()];
    else if (pq.phrases.length) ids = this.docs.map((_, i) => i);
    else if (filters.type.size || filters.ch.size || filters.year.size || opts.browse) ids = this.docs.map((_, i) => i);
    else ids = [];
    const phrases = pq.phrases.map(normPhrase).filter(p => p.trim());
    const notPhrases = pq.notPhrases.map(normPhrase).filter(p => p.trim());
    const qTitle = normPhrase(pq.text);
    const all = [];
    for (const i of ids) {
      const d = this.docs[i];
      if (phrases.some(p => !d._n.includes(p))) continue;
      if (notPhrases.some(p => d._n.includes(p))) continue;
      if (pq.not.length && pq.not.some(t => this.postings.get(t)?.some(([j]) => j === i))) continue;
      if (pq.must.length && pq.must.some(t => !(this.postings.get(t) || []).some(([j]) => j === i))) continue;
      let s = scores.get(i) || 0;
      if (nTerms) {
        const cover = (matched.get(i) || 0) / nTerms;
        s *= pq.or ? cover : cover * cover;
        if (nTerms > 1 && qTitle.trim() && normPhrase(d.h).includes(qTitle)) s *= 1.5;
        if (phrases.length) s *= 1.3;
        s *= TYPE_PRIOR[d.t] || 1;
      }
      all.push({i, s, cover: nTerms ? (matched.get(i) || 0) / nTerms : 1});
    }
    // Facet counts: each facet is counted with the other facets' filters applied (multi-select).
    const pass = (d, skip) =>
      (skip === "type" || !filters.type.size || filters.type.has(d.t)) &&
      (skip === "ch" || !filters.ch.size || filters.ch.has(String(d.c))) &&
      (skip === "year" || !filters.year.size || (d.m && d.m.y || []).some(y => filters.year.has(y)));
    const facets = {type: {}, ch: {}, year: {}};
    for (const r of all) {
      const d = this.docs[r.i];
      if (pass(d, "type")) facets.type[d.t] = (facets.type[d.t] || 0) + 1;
      if (pass(d, "ch") && d.c !== null && d.c !== undefined) facets.ch[d.c] = (facets.ch[d.c] || 0) + 1;
      if (pass(d, "year")) for (const y of (d.m && d.m.y) || []) facets.year[y] = (facets.year[y] || 0) + 1;
    }
    let results = all.filter(r => pass(this.docs[r.i]));
    if (opts.sort === "chapter" || !nTerms) {
      const order = {slide: 0, past: 1, question: 2, guide: 3, lab: 4, assessment: 5};
      results.sort((a, b) => {
        const da = this.docs[a.i], db = this.docs[b.i];
        return (da.c ?? 99) - (db.c ?? 99) || order[da.t] - order[db.t] || (nTerms ? b.s - a.s : a.i - b.i);
      });
    } else results.sort((a, b) => b.s - a.s || a.i - b.i);
    // Words to highlight: the matched index terms plus the long forms of matched abbreviations.
    const hl = new Set();
    for (const exp of expansions) for (const [term] of exp) {
      hl.add(term);
      if (ALIAS_WORDS[term]) for (const w of ALIAS_WORDS[term]) if (!STOP.has(w)) hl.add(w);
    }
    let didYouMean = null;
    if (suggestions.length) {
      let fixed = " " + fold(pq.text) + " ";
      for (const [bad, good] of suggestions) {
        const surf = this.surfaceOf(good);
        fixed = fixed.replace(new RegExp("(\\s)(" + bad + "[a-z]*)(?=\\s)"), "$1" + surf);
      }
      fixed = fixed.trim();
      if (fixed && fixed !== fold(pq.text).trim()) didYouMean = fixed;
    }
    return {query: pq, results, facets, hl, phrases: pq.phrases, didYouMean, ms: performance.now() - t0, total: results.length};
  };

  // ------------------------------------------------------------------ snippets and highlighting
  function esc(s) { return String(s).replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c])); }
  const WORD = /[A-Za-z0-9\u00C0-\u024F\u0370-\u03FF]+\*?/g;
  function isHit(word, hl, phraseWords) {
    const f = fold(word);
    if (f === "a*") return hl.has("astar");
    const w = f.replace(/\*$/, "");
    const s = stem(w);
    if (hl.has(s) || hl.has(w)) return true;
    for (const t of hl) if (t.length >= 4 && s.startsWith(t)) return true;
    return phraseWords && phraseWords.has(w);
  }
  function markText(text, hl, phraseWords) {
    let out = "", last = 0, m;
    WORD.lastIndex = 0;
    while ((m = WORD.exec(text))) {
      if (isHit(m[0], hl, phraseWords)) {
        out += esc(text.slice(last, m.index)) + "<mark>" + esc(m[0]) + "</mark>";
        last = m.index + m[0].length;
      }
    }
    return out + esc(text.slice(last));
  }
  function snippet(text, hl, phraseWords, size) {
    size = size || 34;
    const toks = [];
    let m;
    WORD.lastIndex = 0;
    while ((m = WORD.exec(text))) toks.push({a: m.index, b: m.index + m[0].length, hit: isHit(m[0], hl, phraseWords)});
    if (!toks.length) return "";
    let best = 0, bestScore = -1, cur = 0;
    const kinds = (i, j) => { const s = new Set(); for (let k = i; k < j; k++) if (toks[k].hit) s.add(fold(text.slice(toks[k].a, toks[k].b))); return s.size; };
    for (let k = 0; k < Math.min(size, toks.length); k++) cur += toks[k].hit;
    for (let i = 0; i + size <= toks.length || i === 0; i++) {
      if (i > 0) { cur += (toks[i + size - 1] ? toks[i + size - 1].hit : 0) - toks[i - 1].hit; }
      if (cur > 0 && cur >= bestScore) {
        const score = cur + 2 * kinds(i, Math.min(i + size, toks.length));
        if (score > bestScore) { bestScore = score; best = i; }
      }
      if (i + size >= toks.length) break;
    }
    const start = Math.max(0, best - 4);
    const end = Math.min(toks.length, start + size);
    const a = toks[start].a, b = toks[end - 1].b;
    return (start > 0 ? "… " : "") + markText(text.slice(a, b), hl, phraseWords) + (end < toks.length ? " …" : "");
  }
  function phraseWordSet(phrases) {
    const s = new Set();
    for (const p of phrases || []) for (const w of words(p)) s.add(w);
    return s;
  }

  // ------------------------------------------------------------------ loading
  const script = document.currentScript;
  const ASSET_BASE = script ? script.src.replace(/[^/]*$/, "") : "assets/";
  const PAGE_SCOPE = script && script.dataset.scope || "public";
  let enginePromise = null;
  function load() {
    if (enginePromise) return enginePromise;
    enginePromise = new Promise((resolve, reject) => {
      const ready = () => {
        try { resolve(new Engine(global.CMP342_SEARCH)); } catch (e) { reject(e); }
      };
      if (global.CMP342_SEARCH) return setTimeout(ready, 0);
      const s = document.createElement("script");
      s.src = (script && script.dataset.index) || "search_index.js";
      s.onload = ready;
      s.onerror = () => reject(new Error("Could not load the search index (search_index.js)."));
      document.head.append(s);
    });
    return enginePromise;
  }

  // Link to a result. Slide links get ?q= so the deck highlights the words; other pages too.
  // Words worth highlighting on the target page: the query without filters and exclusions.
  function highlightQuery(q) {
    const pq = parseQuery(q);
    return [pq.text, ...pq.phrases.map(p => '"' + p + '"')].join(" ").replace(/\s+/g, " ").trim();
  }
  function resultHref(d, q) {
    q = highlightQuery(q || "");
    if (!q) return d.u;
    const hash = d.u.indexOf("#");
    const base = hash < 0 ? d.u : d.u.slice(0, hash), frag = hash < 0 ? "" : d.u.slice(hash);
    return base + (base.includes("?") ? "&" : "?") + "q=" + encodeURIComponent(q) + frag;
  }
  function chapterLabel(c) { return c === 9 ? "Older syllabus" : c === null || c === undefined ? "Course-wide" : "Chapter " + c; }

  // ------------------------------------------------------------------ quick search panel
  const ICON = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>';
  let panel = null;
  function openPanel(initial) {
    if (!panel) panel = buildPanel();
    panel.root.classList.add("open");
    document.body.classList.add("cs-lock");
    if (typeof initial === "string") panel.input.value = initial;
    panel.input.focus();
    panel.input.select();
    panel.run();
  }
  function buildPanel() {
    const root = document.createElement("div");
    root.className = "cs-backdrop";
    root.innerHTML = `<div class="cs-panel" role="dialog" aria-modal="true" aria-label="Search the course">
      <div class="cs-head">${ICON}<input type="search" placeholder="Search slides, past papers, questions, labs…" aria-label="Search the course" autocomplete="off" spellcheck="false"><kbd>Esc</kbd></div>
      <div class="cs-meta"></div><div class="cs-list" role="listbox"></div>
      <div class="cs-foot"><span><kbd>↑</kbd><kbd>↓</kbd> choose · <kbd>Enter</kbd> open · <kbd>Shift</kbd>+<kbd>Enter</kbd> all results</span><a class="cs-all" href="search.html">All results and filters →</a></div></div>`;
    document.body.append(root);
    const input = root.querySelector("input"), list = root.querySelector(".cs-list"), meta = root.querySelector(".cs-meta"), all = root.querySelector(".cs-all");
    let sel = 0, items = [], timer = null;
    const close = () => { root.classList.remove("open"); document.body.classList.remove("cs-lock"); };
    async function run() {
      const q = input.value.trim();
      all.href = "search.html" + (q ? "?q=" + encodeURIComponent(q) : "");
      if (!q) {
        items = [];
        meta.innerHTML = 'Try <a href="#" data-q="alpha-beta pruning">alpha-beta pruning</a>, <a href="#" data-q="backprop">backprop</a>, <a href="#" data-q="type:past bayes">type:past bayes</a>, <a href="#" data-q="&quot;water jug&quot;">"water jug"</a> or <a href="#" data-q="cnn ch:7">cnn ch:7</a>.';
        list.innerHTML = "";
        return;
      }
      meta.textContent = "Searching…";
      let engine;
      try { engine = await load(); } catch (e) { meta.textContent = e.message; return; }
      if (input.value.trim() !== q) return;
      const r = engine.search(q);
      items = r.results.slice(0, 9).map(x => engine.docs[x.i]);
      sel = 0;
      const pw = phraseWordSet(r.phrases);
      meta.innerHTML = r.total
        ? `<strong>${r.total}</strong> result${r.total === 1 ? "" : "s"} · ${Object.entries(r.facets.type).map(([t, n]) => `${esc(engine.types[t] || t)} ${n}`).join(" · ")}`
        : `No results for “${esc(q)}”.` + (r.didYouMean ? ` Did you mean <a href="#" data-q="${esc(r.didYouMean)}">${esc(r.didYouMean)}</a>?` : "");
      if (r.total && r.didYouMean) meta.innerHTML += ` · Did you mean <a href="#" data-q="${esc(r.didYouMean)}">${esc(r.didYouMean)}</a>?`;
      list.innerHTML = items.map((d, k) => `<a class="cs-item${k === 0 ? " sel" : ""}" href="${esc(resultHref(d, q))}" role="option">
        <span class="cs-type t-${d.t}">${esc(engine.types[d.t] || d.t)}</span>
        <span class="cs-body"><span class="cs-title">${markText(d.h.length > 150 ? d.h.slice(0, 150) + "…" : d.h, r.hl, pw)}</span>
        <span class="cs-crumb">${esc(d.b)}</span><span class="cs-snip">${snippet(d.x, r.hl, pw, 26)}</span></span></a>`).join("");
    }
    input.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(run, 60); });
    input.addEventListener("keydown", e => {
      const links = list.querySelectorAll("a");
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault();
        if (!links.length) return;
        sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + links.length) % links.length;
        links.forEach((a, k) => a.classList.toggle("sel", k === sel));
        links[sel].scrollIntoView({block: "nearest"});
      } else if (e.key === "Enter") {
        e.preventDefault();
        if (e.shiftKey || !links.length) location.href = all.href;
        else location.href = links[sel].href;
      } else if (e.key === "Escape") close();
    });
    root.addEventListener("click", e => {
      const a = e.target.closest("[data-q]");
      if (a) { e.preventDefault(); input.value = a.dataset.q; run(); input.focus(); return; }
      if (e.target === root) close();
    });
    return {root, input, run, close};
  }

  // ------------------------------------------------------------------ search.html
  function mountPage(el) {
    const params = new URLSearchParams(location.search);
    const state = {
      q: params.get("q") || "",
      type: (params.get("type") || "").split(",").filter(Boolean),
      ch: (params.get("ch") || "").split(",").filter(Boolean),
      year: (params.get("year") || "").split(",").filter(Boolean),
      sort: params.get("sort") || "relevance",
      shown: 20
    };
    el.innerHTML = `
      <form class="sp-form" role="search"><label class="sp-box">${ICON}<input type="search" name="q" placeholder="Search everything: slides, readings, past papers, questions, labs…" autocomplete="off" spellcheck="false" aria-label="Search the course"></label>
      <button class="btn btn-primary" type="submit">Search</button></form>
      <div class="sp-chips" aria-label="Example searches"></div>
      <div class="sp-layout"><aside class="sp-side" aria-label="Filters"></aside><section class="sp-main" aria-live="polite"></section></div>`;
    const input = el.querySelector("input"), side = el.querySelector(".sp-side"), main = el.querySelector(".sp-main"), chips = el.querySelector(".sp-chips");
    input.value = state.q;
    const examples = ["alpha-beta pruning", "\"water jug\"", "backprop", "type:past bayes", "a* heuristic admissible", "cnn ch:7", "confusion matrix", "search -adversarial", "hueristic", "PEAS taxi", "year:2025", "genetic algorithm crossover"];
    chips.innerHTML = examples.map(x => `<button type="button" class="chip" data-q="${esc(x)}">${esc(x)}</button>`).join("");
    let engine = null, timer = null;
    function sync(push) {
      const p = new URLSearchParams();
      if (state.q) p.set("q", state.q);
      if (state.type.length) p.set("type", state.type.join(","));
      if (state.ch.length) p.set("ch", state.ch.join(","));
      if (state.year.length) p.set("year", state.year.join(","));
      if (state.sort !== "relevance") p.set("sort", state.sort);
      const url = location.pathname + (p.toString() ? "?" + p : "");
      (push ? history.pushState : history.replaceState).call(history, null, "", url);
      document.title = (state.q ? state.q + " · " : "") + "Search · CMP 342";
    }
    function facetBox(title, key, entries, label) {
      if (!entries.length) return "";
      return `<div class="sp-facet"><h3>${title}</h3>${entries.map(([v, n]) => {
        const on = state[key].includes(String(v));
        return `<label class="${on ? "on" : ""}${n ? "" : " zero"}"><input type="checkbox" data-facet="${key}" value="${esc(v)}" ${on ? "checked" : ""}><span>${esc(label(v))}</span><b>${n}</b></label>`;
      }).join("")}</div>`;
    }
    function render() {
      if (!engine) return;
      const q = state.q.trim();
      const browse = !q && (state.type.length || state.ch.length || state.year.length);
      if (!q && !browse) {
        side.innerHTML = "";
        main.innerHTML = helpHtml(engine);
        return;
      }
      const r = engine.search(q, {type: state.type, ch: state.ch, year: state.year, sort: state.sort, browse});
      const typeOrder = ["slide", "past", "question", "guide", "lab", "assessment"];
      const types = typeOrder.filter(t => engine.types[t]).map(t => [t, r.facets.type[t] || 0]).filter(([t, n]) => n || state.type.includes(t));
      const chs = Object.keys(r.facets.ch).concat(state.ch).filter((v, i, a) => a.indexOf(v) === i).sort((a, b) => a - b).map(c => [c, r.facets.ch[c] || 0]);
      const years = Object.keys(r.facets.year).concat(state.year).filter((v, i, a) => a.indexOf(v) === i).sort().reverse().map(y => [y, r.facets.year[y] || 0]);
      side.innerHTML = facetBox("Type", "type", types, t => engine.types[t] || t) +
        facetBox("Chapter", "ch", chs, c => c === "9" ? "Older syllabus" : "Chapter " + c) +
        facetBox("Year asked (past papers)", "year", years, y => y) +
        (state.type.length || state.ch.length || state.year.length ? '<button type="button" class="btn btn-ghost sp-clear">Clear filters</button>' : "");
      const pw = phraseWordSet(r.phrases);
      const page = r.results.slice(0, state.shown);
      const active = [...state.type.map(t => ["type", t, engine.types[t] || t]), ...state.ch.map(c => ["ch", c, c === "9" ? "Older syllabus" : "Chapter " + c]), ...state.year.map(y => ["year", y, y])];
      main.innerHTML = `<div class="sp-bar"><div><strong>${r.total}</strong> result${r.total === 1 ? "" : "s"}${q ? ` for “${esc(q)}”` : ""} <span class="sp-ms">(${r.ms.toFixed(0)} ms)</span>
          ${active.map(([k, v, l]) => `<button type="button" class="chip on" data-remove="${k}" data-v="${esc(v)}">${esc(l)} ×</button>`).join("")}</div>
          <label class="sp-sort">Sort <select><option value="relevance">Relevance</option><option value="chapter">Chapter order</option></select></label></div>
        ${r.didYouMean ? `<p class="sp-dym">Did you mean <a href="#" data-q="${esc(r.didYouMean)}">${esc(r.didYouMean)}</a>?</p>` : ""}
        ${r.total ? "" : `<div class="sp-empty"><h3>No matches.</h3><p>Check the spelling, use fewer words, remove a filter, or try a broader term (for example <em>search</em> instead of <em>iterative deepening A*</em>).</p></div>`}
        <ol class="sp-results">${page.map(x => resultHtml(engine.docs[x.i], r, pw, q)).join("")}</ol>
        ${r.total > state.shown ? `<button type="button" class="btn btn-ghost sp-more">Show more (${r.total - state.shown} left)</button>` : ""}`;
      main.querySelector(".sp-sort select").value = state.sort;
    }
    function resultHtml(d, r, pw, q) {
      const m = d.m || {};
      const badges = [];
      if (d.t === "past" && m.n) badges.push(`<span class="sp-badge hot">asked ${m.n}×</span>`);
      if (m.y && m.y.length) badges.push(`<span class="sp-badge">${esc(m.y.join(", "))}</span>`);
      if (m.k) badges.push(`<span class="sp-badge">${esc(m.k)}</span>`);
      return `<li class="sp-result"><div class="sp-top"><span class="cs-type t-${d.t}">${esc(engine.types[d.t] || d.t)}</span><span class="sp-ch">${esc(chapterLabel(d.c))}</span>${badges.join("")}</div>
        <a class="sp-title" href="${esc(resultHref(d, q))}">${markText(d.h.length > 220 ? d.h.slice(0, 220) + "…" : d.h, r.hl, pw)}</a>
        <div class="sp-crumb">${esc(d.b)}</div>
        <p class="sp-snip">${q ? snippet(d.x, r.hl, pw, 46) : esc(d.x.slice(0, 260)) + (d.x.length > 260 ? " …" : "")}</p></li>`;
    }
    el.addEventListener("submit", e => { e.preventDefault(); state.q = input.value; state.shown = 20; sync(true); render(); });
    input.addEventListener("input", () => { clearTimeout(timer); timer = setTimeout(() => { state.q = input.value; state.shown = 20; sync(false); render(); }, 90); });
    el.addEventListener("change", e => {
      const box = e.target.closest("[data-facet]");
      if (box) {
        const list = state[box.dataset.facet];
        const i = list.indexOf(box.value);
        if (box.checked && i < 0) list.push(box.value); else if (!box.checked && i >= 0) list.splice(i, 1);
        state.shown = 20; sync(true); render();
      } else if (e.target.closest(".sp-sort")) { state.sort = e.target.value; sync(false); render(); }
    });
    el.addEventListener("click", e => {
      const ex = e.target.closest("[data-q]");
      if (ex) { e.preventDefault(); state.q = ex.dataset.q; input.value = state.q; state.shown = 20; sync(true); render(); window.scrollTo({top: 0}); return; }
      const rm = e.target.closest("[data-remove]");
      if (rm) { const l = state[rm.dataset.remove]; l.splice(l.indexOf(rm.dataset.v), 1); sync(true); render(); return; }
      if (e.target.closest(".sp-clear")) { state.type = []; state.ch = []; state.year = []; sync(true); render(); return; }
      if (e.target.closest(".sp-more")) { state.shown += 20; render(); }
    });
    window.addEventListener("popstate", () => {
      const p = new URLSearchParams(location.search);
      state.q = p.get("q") || ""; input.value = state.q;
      state.type = (p.get("type") || "").split(",").filter(Boolean);
      state.ch = (p.get("ch") || "").split(",").filter(Boolean);
      state.year = (p.get("year") || "").split(",").filter(Boolean);
      render();
    });
    main.innerHTML = '<p class="sp-loading">Loading the course index…</p>';
    load().then(e => { engine = e; sync(false); render(); }).catch(e => { main.innerHTML = `<p class="sp-empty">${esc(e.message)}</p>`; });
    input.focus();
  }
  function helpHtml(engine) {
    const counts = {};
    for (const d of engine.docs) counts[d.t] = (counts[d.t] || 0) + 1;
    const chs = [...new Set(engine.docs.map(d => d.c).filter(c => c !== null && c !== 9))].sort((a, b) => a - b);
    return `<div class="sp-help">
      <h2>Search the whole course</h2>
      <p>${engine.docs.length} documents: ${Object.entries(counts).map(([t, n]) => `${n} ${esc((engine.types[t] || t).toLowerCase())}`).join(", ")} (chapters ${chs[0]}–${chs[chs.length - 1]}).
      Results open at the exact slide, question or answer, with your words highlighted.</p>
      <div class="sp-browse">${Object.keys(counts).map(t => `<button type="button" class="chip" data-q="type:${t}">Browse ${esc((engine.types[t] || t).toLowerCase())}</button>`).join("")}</div>
      <table class="sp-syntax"><thead><tr><th>Type</th><th>Finds</th></tr></thead><tbody>
        <tr><td><code>bayes network</code></td><td>Documents with these words; documents with all of them first. Plurals and word endings match (<em>networks</em>, <em>pruning</em>).</td></tr>
        <tr><td><code>backprop</code></td><td>Word beginnings match: <em>backpropagation</em>.</td></tr>
        <tr><td><code>cnn</code>, <code>a*</code>, <code>fopl</code></td><td>Abbreviations and their long forms find each other: <em>convolutional neural network</em>, <em>A star</em>, <em>first-order predicate logic</em>.</td></tr>
        <tr><td><code>hueristic</code></td><td>Small typos are forgiven, with a <em>Did you mean</em> suggestion.</td></tr>
        <tr><td><code>"water jug"</code></td><td>The exact phrase.</td></tr>
        <tr><td><code>search -adversarial</code></td><td>Leave out documents with a word; <code>+word</code> requires one.</td></tr>
        <tr><td><code>lstm OR gru</code></td><td>Either word, without preferring documents that have both.</td></tr>
        <tr><td><code>ch:3</code> <code>type:past</code> <code>year:2025</code></td><td>Filters, combinable: <code>type:past ch:4 year:2024</code>. Types: slide, past, question, guide, lab, assessment.</td></tr>
      </tbody></table>
      <p class="sp-tip">Press <kbd>/</kbd> or <kbd>Ctrl</kbd>+<kbd>K</kbd> on any course page for quick search; inside a slide deck the same keys search that chapter.</p></div>`;
  }

  // ------------------------------------------------------------------ hub pages: open and mark the linked item
  function highlightTarget() {
    const id = decodeURIComponent(location.hash.slice(1));
    const target = id && document.getElementById(id);
    if (!target) return;
    for (let el = target; el; el = el.parentElement) if (el.tagName === "DETAILS") el.open = true;
    target.querySelectorAll("details").forEach(d => { d.open = true; });
    const q = new URLSearchParams(location.search).get("q");
    if (q) {
      const pq = parseQuery(q);
      const hl = new Set(pq.terms);
      for (const t of pq.terms) if (ALIAS_WORDS[t]) for (const w of ALIAS_WORDS[t]) if (!STOP.has(w)) hl.add(w);
      const pw = phraseWordSet(pq.phrases);
      // A heading target stands for its section: the heading and what follows, up to the next heading.
      const roots = [target];
      if (/^H[1-4]$/.test(target.tagName)) {
        const level = Number(target.tagName[1]);
        for (let el = target.nextElementSibling; el && !(/^H[1-4]$/.test(el.tagName) && Number(el.tagName[1]) <= level); el = el.nextElementSibling) roots.push(el);
      }
      const nodes = [];
      for (const root of roots) {
        const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
          acceptNode: n => n.parentElement && !n.parentElement.closest("script,style,svg,mark,button") && n.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT
        });
        while (walker.nextNode()) nodes.push(walker.currentNode);
      }
      for (const n of nodes) {
        const html = markText(n.nodeValue, hl, pw);
        if (html.includes("<mark>")) { const span = document.createElement("span"); span.innerHTML = html; n.replaceWith(...span.childNodes); }
      }
    }
    target.classList.add("cs-target");
    setTimeout(() => target.scrollIntoView({block: "start", behavior: "smooth"}), 50);
  }

  // ------------------------------------------------------------------ wiring
  function init() {
    try { localStorage.setItem("cmp342_scope", PAGE_SCOPE); } catch (e) { /* storage may be blocked */ }
    document.querySelectorAll("[data-course-search]").forEach(b => b.addEventListener("click", e => { e.preventDefault(); openPanel(); }));
    const page = document.getElementById("search-page");
    if (page) mountPage(page);
    document.addEventListener("keydown", e => {
      const typing = ["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName) || document.activeElement.isContentEditable;
      if ((e.key === "/" && !typing) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k")) {
        e.preventDefault();
        if (page) { const i = page.querySelector("input"); i.focus(); i.select(); } else openPanel();
      } else if (e.key === "Escape" && panel && panel.root.classList.contains("open")) panel.close();
    });
    const hero = document.querySelector("[data-hero-search]");
    if (hero) hero.addEventListener("submit", e => { e.preventDefault(); const q = hero.querySelector("input").value.trim(); location.href = "search.html" + (q ? "?q=" + encodeURIComponent(q) : ""); });
    highlightTarget();
    window.addEventListener("hashchange", highlightTarget);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();

  global.CMP342Search = {load, Engine, analyze, stem, parseQuery, snippet, markText, open: openPanel, ASSET_BASE};
})(window);
