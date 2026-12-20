"""Deep links, search-term highlighting and an in-deck search panel for the chapter decks.

Injected into every deck by generate_chapter_web_decks.build_chapter_html:

- ``#N`` in the URL opens slide N (1-based) and the URL follows the slide being shown, so any
  slide can be bookmarked or shared.
- ``?q=words`` highlights those words on the slides (the course search page links this way) and
  opens a closed depth reading when the match is inside it.
- ``/`` or Ctrl+K (or the Search button) opens a panel that searches this chapter's slides,
  readings included, and offers the same query on the course-wide search page.

The CSS and script are plain strings: they are inserted after the template's ``{{``/``}}``
unescaping, so they use single braces.
"""

CSS = """
.deck-search-backdrop{position:fixed;inset:0;z-index:60;background:#0f1d2e66;backdrop-filter:blur(3px);display:none;align-items:flex-start;justify-content:center;padding:8vh 16px 16px}
.deck-search-backdrop.open{display:flex}
.deck-search{width:min(760px,100%);max-height:80vh;display:flex;flex-direction:column;background:#fff;border:1px solid #d3deea;border-radius:16px;box-shadow:0 30px 80px #0f1d2e40;overflow:hidden;color:#17263a}
.deck-search-head{display:flex;align-items:center;gap:10px;padding:14px 16px;border-bottom:1px solid #e1e8f0}
.deck-search-head svg{flex:none;color:#087f8c}
.deck-search-head input{flex:1;border:0;outline:0;font-size:1.12rem;color:#17263a;background:transparent;min-width:0}
.deck-search-head kbd,.deck-search-foot kbd{font:600 .72rem ui-monospace,monospace;border:1px solid #cfdae6;border-bottom-width:2px;border-radius:5px;padding:1px 5px;color:#4b6178;background:#f6f9fc}
.deck-search-meta{padding:8px 16px;font-size:.8rem;color:#60748a;border-bottom:1px solid #eef2f7}
.deck-search-results{overflow-y:auto;padding:6px}
.deck-search-results a{display:block;text-decoration:none;color:inherit;padding:10px 12px;border-radius:10px;border:1px solid transparent}
.deck-search-results a.sel,.deck-search-results a:hover{background:#eef8f7;border-color:#bfe3df}
.deck-search-results .r-top{display:flex;gap:8px;align-items:baseline}
.deck-search-results .r-num{flex:none;font:700 .74rem ui-monospace,monospace;color:#087f8c;background:#e5f5f3;border-radius:6px;padding:1px 6px}
.deck-search-results .r-title{font-weight:700;color:#1b2f47}
.deck-search-results .r-snip{display:block;margin-top:3px;font-size:.86rem;color:#566b80;line-height:1.45}
.deck-search-results mark,.deck-hit{background:#ffe58a;color:inherit;border-radius:3px;padding:0 1px}
.deck-hit.current{outline:2px solid #e0a200}
.deck-search-empty{padding:22px 16px;color:#60748a;font-size:.92rem}
.deck-search-foot{display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;padding:10px 16px;border-top:1px solid #e1e8f0;font-size:.8rem;color:#60748a;background:#fafcfe}
.deck-search-foot a{color:#087f8c;font-weight:700;text-decoration:none}
.hl-chip{display:none;align-items:center;gap:6px;font-size:.8rem;color:#5b4300;background:#fff4c9;border:1px solid #f0d77a;border-radius:999px;padding:3px 4px 3px 10px;max-width:260px}
.hl-chip.on{display:inline-flex}
.hl-chip span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hl-chip button{border:0;background:#f0d77a;color:#5b4300;border-radius:999px;width:20px;height:20px;line-height:18px;padding:0;font-weight:800}
@media(max-width:680px){.hl-chip{display:none!important}}
"""

SCRIPT = r"""
(function () {
  const STOP = new Set("a an and are as at be by can do does for from how in into is it its of on or that the this to was what when where which who why will with".split(" "));
  const lecturer = new URLSearchParams(location.search).has("lecturer");
  function norm(s) { return String(s).toLowerCase().normalize("NFKD").replace(/[\u0300-\u036f]/g, ""); }
  function stem(w) {
    if (w.length > 4 && w.endsWith("ies")) return w.slice(0, -3) + "y";
    if (w.length > 5 && w.endsWith("ing")) return w.slice(0, -3);
    if (w.length > 4 && w.endsWith("ed")) return w.slice(0, -2);
    if (w.length > 4 && /(ch|sh|x|ss)es$/.test(w)) return w.slice(0, -2);
    if (w.length > 3 && w.endsWith("s") && !/(ss|us|is)$/.test(w)) return w.slice(0, -1);
    return w;
  }
  function queryTerms(q) {
    const words = norm(q).match(/[a-z0-9]+\*?/g) || [];
    const out = [];
    for (const w of words) {
      if (STOP.has(w) && words.length > 1) continue;
      const t = w.endsWith("*") ? w : stem(w);
      if (t && !out.includes(t)) out.push(t);
    }
    return out;
  }
  function esc(s) { return s.replace(/[&<>"]/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;"}[c])); }
  function termRegex(terms) {
    if (!terms.length) return null;
    const parts = terms.map(t => t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + (t.endsWith("*") ? "" : "[a-z0-9]*"));
    return new RegExp("(^|[^a-z0-9])(" + parts.join("|") + ")", "gi");
  }

  // Plain text of every slide, built once, from an inert document so nothing loads or runs.
  let texts = null;
  function slideTexts() {
    if (texts) return texts;
    const parser = new DOMParser();
    texts = slides.map(slide => {
      const doc = parser.parseFromString("<div>" + slide.body + (slide.notes || "") + "</div>", "text/html");
      doc.querySelectorAll("script,style" + (lecturer ? "" : ",.lecturer-only")).forEach(n => n.remove());
      doc.querySelectorAll("td,th,li,p,div,h1,h2,h3,h4,dt,dd,tr,summary,br,figcaption").forEach(n => n.append(" "));
      const body = (doc.body.textContent || "").replace(/\s+/g, " ").trim();
      return {title: slide.title, body, ntitle: norm(slide.title), nbody: norm(body)};
    });
    return texts;
  }
  function countHits(text, term) {
    const re = termRegex([term]);
    let n = 0;
    while (re.exec(text) && n < 25) n++;
    return n;
  }
  function searchSlides(q) {
    const terms = queryTerms(q);
    if (!terms.length) return {terms, hits: [], partial: false};
    const scored = slideTexts().map((t, i) => {
      let score = 0, matched = 0;
      for (const term of terms) {
        const inTitle = countHits(t.ntitle, term), inBody = countHits(t.nbody, term);
        if (inTitle || inBody) matched++;
        score += inTitle * 8 + Math.min(inBody, 12) + (inBody ? 2 : 0);
      }
      return {i, score: score * (matched / terms.length), matched};
    }).filter(r => r.matched);
    const all = scored.filter(r => r.matched === terms.length);
    const hits = (all.length ? all : scored).sort((a, b) => b.score - a.score || a.i - b.i);
    return {terms, hits, partial: !all.length && scored.length > 0};
  }
  function snippet(text, terms) {
    const re = termRegex(terms);
    const m = re ? re.exec(norm(text)) : null;
    const at = m ? m.index + m[1].length : 0;
    const start = Math.max(0, at - 70);
    let s = text.slice(start, start + 220);
    if (start > 0) s = "…" + s.slice(s.indexOf(" ") + 1);
    if (start + 220 < text.length) s = s.slice(0, s.lastIndexOf(" ")) + " …";
    return markString(s, terms);
  }
  function markString(s, terms) {
    const re = termRegex(terms);
    if (!re) return esc(s);
    // Match on the normalised copy (same length for Latin text) and mark the original.
    const n = norm(s);
    if (n.length !== s.length) return esc(s);
    let out = "", last = 0, m;
    while ((m = re.exec(n))) {
      const a = m.index + m[1].length, b = a + m[2].length;
      out += esc(s.slice(last, a)) + "<mark>" + esc(s.slice(a, b)) + "</mark>";
      last = b;
    }
    return out + esc(s.slice(last));
  }

  // ---- highlighting on the slide itself ----
  let highlight = (new URLSearchParams(location.search).get("q") || "").trim();
  const chip = document.createElement("span");
  chip.className = "hl-chip";
  chip.innerHTML = '<span></span><button type="button" aria-label="Clear highlighting" title="Clear highlighting">×</button>';
  document.querySelector(".top-actions").prepend(chip);
  chip.querySelector("button").addEventListener("click", () => setHighlight(""));
  function setHighlight(q) {
    highlight = q.trim();
    chip.classList.toggle("on", !!highlight);
    chip.querySelector("span").textContent = highlight ? "Highlighting: " + highlight : "";
    updateUrl();
    showSlide(current);
  }
  function markStage() {
    const terms = queryTerms(highlight);
    const re = termRegex(terms);
    if (!re) return;
    const walker = document.createTreeWalker(stage, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const p = node.parentElement;
        if (!p || p.closest("script,style,svg,textarea,mark,button,select")) return NodeFilter.FILTER_REJECT;
        if (!lecturer && p.closest(".lecturer-only")) return NodeFilter.FILTER_REJECT;
        return node.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });
    const nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    let first = null;
    for (const node of nodes) {
      const s = node.nodeValue, n = norm(s);
      if (n.length !== s.length) continue;
      re.lastIndex = 0;
      let m, last = 0;
      const frag = document.createDocumentFragment();
      while ((m = re.exec(n))) {
        const a = m.index + m[1].length, b = a + m[2].length;
        frag.append(s.slice(last, a));
        const mark = document.createElement("mark");
        mark.className = "deck-hit";
        mark.textContent = s.slice(a, b);
        frag.append(mark);
        first = first || mark;
        last = b;
      }
      if (last) { frag.append(s.slice(last)); node.replaceWith(frag); }
    }
    if (first) {
      const details = first.closest("details");
      if (details) details.open = true;
      first.classList.add("current");
      setTimeout(() => first.scrollIntoView({block: "center", behavior: "smooth"}), 60);
    }
  }

  // ---- deep links ----
  function updateUrl() {
    const params = new URLSearchParams(location.search);
    if (highlight) params.set("q", highlight); else params.delete("q");
    const search = params.toString().replace(/=(&|$)/g, "$1");
    history.replaceState(null, "", location.pathname + (search ? "?" + search : "") + "#" + (current + 1));
  }
  window.afterShowSlide = function () {
    updateUrl();
    if (highlight) markStage();
  };
  function slideFromHash() {
    const m = location.hash.match(/^#(\d+)$/);
    return m ? Number(m[1]) - 1 : null;
  }
  window.addEventListener("hashchange", () => {
    const i = slideFromHash();
    if (i !== null && i !== current) showSlide(i);
  });

  // ---- search panel ----
  const backdrop = document.createElement("div");
  backdrop.className = "deck-search-backdrop";
  backdrop.innerHTML = `<div class="deck-search" role="dialog" aria-modal="true" aria-label="Search this chapter">
    <div class="deck-search-head"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>
      <input type="search" placeholder="Search ${esc(chapter.short_title || chapter.title)} — slides and readings" aria-label="Search this chapter" autocomplete="off" spellcheck="false"><kbd>Esc</kbd></div>
    <div class="deck-search-meta"></div>
    <div class="deck-search-results" role="listbox"></div>
    <div class="deck-search-foot"><span><kbd>↑</kbd> <kbd>↓</kbd> choose · <kbd>Enter</kbd> open · <kbd>/</kbd> search</span><a class="course-link" href="#">Search the whole course →</a></div>
  </div>`;
  document.body.append(backdrop);
  const input = backdrop.querySelector("input");
  const list = backdrop.querySelector(".deck-search-results");
  const meta = backdrop.querySelector(".deck-search-meta");
  const courseLink = backdrop.querySelector(".course-link");
  const courseSearch = localStorage.getItem("cmp342_scope") === "review" ? "../review/search.html" : "../search.html";
  let sel = 0, shown = [];
  function render() {
    const q = input.value.trim();
    courseLink.href = courseSearch + (q ? "?q=" + encodeURIComponent(q) : "");
    if (!q) {
      shown = [];
      meta.textContent = slides.length + " slides in this chapter. Type a word, a formula name or an algorithm.";
      list.innerHTML = "";
      return;
    }
    const {terms, hits, partial} = searchSlides(q);
    shown = hits.slice(0, 40);
    sel = 0;
    meta.textContent = hits.length
      ? (partial ? "No slide has every word — closest matches: " : "") + hits.length + " slide" + (hits.length === 1 ? "" : "s")
      : "";
    if (!hits.length) {
      list.innerHTML = '<div class="deck-search-empty">No slide in this chapter mentions “' + esc(q) + '”. Try the whole course search below.</div>';
      return;
    }
    const t = slideTexts();
    list.innerHTML = shown.map((h, k) => `<a href="#${h.i + 1}" data-i="${h.i}" role="option" class="${k === 0 ? "sel" : ""}">
      <span class="r-top"><span class="r-num">${String(h.i + 1).padStart(2, "0")}</span><span class="r-title">${markString(t[h.i].title, terms)}</span></span>
      <span class="r-snip">${snippet(t[h.i].body, terms)}</span></a>`).join("");
  }
  function choose(i) {
    const q = input.value.trim();
    close();
    highlight = q;
    chip.classList.toggle("on", !!highlight);
    chip.querySelector("span").textContent = highlight ? "Highlighting: " + highlight : "";
    showSlide(i);
  }
  function open() {
    backdrop.classList.add("open");
    if (!input.value && highlight) input.value = highlight;
    render();
    input.focus();
    input.select();
  }
  function close() { backdrop.classList.remove("open"); }
  input.addEventListener("input", render);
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
      if (shown[sel]) choose(shown[sel].i);
    } else if (e.key === "Escape") { close(); }
  });
  list.addEventListener("click", e => {
    const a = e.target.closest("a[data-i]");
    if (a) { e.preventDefault(); choose(Number(a.dataset.i)); }
  });
  backdrop.addEventListener("click", e => { if (e.target === backdrop) close(); });
  document.getElementById("search-button").addEventListener("click", open);
  document.addEventListener("keydown", e => {
    const typing = ["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName);
    if ((e.key === "/" && !typing) || ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k")) { e.preventDefault(); open(); }
    else if (e.key === "Escape" && backdrop.classList.contains("open")) close();
  });

  if (highlight) { chip.classList.add("on"); chip.querySelector("span").textContent = "Highlighting: " + highlight; }
  const start = slideFromHash();
  showSlide(start === null ? 0 : start);
})();
"""
