"""Chapter 5 (Expert Systems) interactive deck: DocByte — NCIT's Laptop Help-Desk Expert.

Covers 100% of the Pokhara University CMP 342 syllabus (4 lecture hours):
  5.1 Definition and History of Expert System
  5.2 Architecture of Expert Systems
  5.3 Knowledge Representation in Expert System (5.3.1–5.3.5)
  5.4 Inference Mechanisms (5.4.1 Forward, 5.4.2 Backward)
  5.5 Knowledge Acquisition and Learning (incl. CBR, EBL, Analogy & rule anomalies)
  5.6 Applications of Expert Systems (+ Neuro-Symbolic LLM hybrid & wrap-up)

Reuses chapter2_deck helpers (mcq, note, quiz, render_notes, sim), section_break, and
scripts/chapter2/js/{00_common,01_sprites,70_teaching}.js.
"""

from pathlib import Path

from chapter2_deck import mcq, note, quiz, render_notes, sim
from section_break import section_break

SCRIPTS = Path(__file__).resolve().parent
SHARED_JS = ["00_common.js", "01_sprites.js", "70_teaching.js"]


def chapter5_assets():
    """Return (css, js): shared Chapter 2 toolkit first, then Chapter 5 files."""
    read = lambda p: p.read_text(encoding="utf-8")
    css = [SCRIPTS / "chapter2" / "chapter2.css", SCRIPTS / "chapter5" / "chapter5.css"]
    js = [SCRIPTS / "chapter2" / "js" / name for name in SHARED_JS] + sorted((SCRIPTS / "chapter5" / "js").glob("*.js"))
    return "\n".join(map(read, css)), "\n".join(map(read, js))


SECTIONS = [
    ("5.1", "Definition & History"),
    ("5.2", "Architecture"),
    ("5.3", "Knowledge Representation"),
    ("5.4", "Inference Mechanisms"),
    ("5.5", "Acquisition & Learning"),
    ("5.6", "Applications & Wrap-up"),
]


# ---------------------------------------------------------------------------
# Slide Bodies (short, visual, classroom-ready)
# ---------------------------------------------------------------------------

COVER = """
<div class="c2-cover">
  <div>
    <p class="c2-lead">In Chapter 4 we gave Sherlock AI logic, probabilities, frames and ontologies. Now meet <strong>DocByte</strong>, an expert system we build for NCIT’s computer help desk — capturing a senior technician’s expertise so juniors get fast, <strong>explained</strong> diagnoses.</p>
    <div class="c2-pills"><span class="c2-pill">4 lecture hours</span><span class="c2-pill">6 interactive experiments</span><span class="c2-pill">5 section checkpoints</span><span class="c2-pill">1 continuous story</span><span class="c2-pill">75-min Python lab</span></div>
    <p class="c2-small">CMP 342 · Pokhara University · NCIT BE Software Engineering · Chapter 5 of 7</p>
  </div>
  <div class="c2-cover-map">
    <div><b>5.1</b> Definition &amp; History (MYCIN)</div>
    <div><b>5.2</b> 6-Box Architecture &amp; Why/How</div>
    <div><b>5.3</b> 5 Representations (Logic → Frames)</div>
    <div><b>5.4</b> Forward &amp; Backward Chaining</div>
    <div><b>5.5</b> Knowledge Acquisition &amp; CBR</div>
    <div><b>5.6</b> Applications &amp; LLM Hybrids</div>
  </div>
</div>
"""

STORY = """
<div class="k5-story">
  <p class="k5-kicker">Chapter 5 Continuous Story · The NCIT Laptop Help Desk</p>
  <p class="c2-lead" style="margin:0"><strong>The problem:</strong> Senior technician <strong>Bikram Dai</strong> is leaving for a job abroad in two weeks. Every morning 20 students queue at the help desk with the <em>same</em> laptop faults — black screens, dead chargers, slow updates.</p>
</div>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>Why normal code falls short</h4><p>Hard-coded <code>if/else</code> scripts bury Bikram’s rules inside code. Every new laptop model breaks the script and nobody can ask <em>“Why?”</em></p></div>
  <div class="k5-pill-card amber"><h4>What DocByte must do</h4><p>Store Bikram’s rules clearly, reason step by step from symptoms, handle incomplete clues, and <strong>explain</strong> every recommendation.</p></div>
  <div class="k5-pill-card blue"><h4>What you will build</h4><p>The exact same laptop help-desk expert system in <strong>Lab 1</strong>: Forward Chaining, Backward Chaining, and Frame Inheritance.</p></div>
</div>
<div class="c2-callout tip"><strong>Ask the class:</strong> If you leave a company after 5 years, which knowledge leaves in your head — and how could a junior software engineer keep using it safely?</div>
"""

ROUTE = """
<p class="c2-lead"><strong>Syllabus aim:</strong> design and develop a rule-based expert system to solve a real-world problem — clearly, transparently, and step by step.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Hour</th><th>Syllabus Section</th><th>DocByte Milestone</th><th>Hands-on Activity</th></tr></thead>
<tbody>
<tr><td>1</td><td><strong>5.1</strong> Definition &amp; History<br><strong>5.2</strong> Architecture</td><td>Meet MYCIN &amp; draw the 6 boxes of DocByte</td><td>Exp 1: Mini-MYCIN CF · Exp 2: Ticket X-Ray</td></tr>
<tr><td>2</td><td><strong>5.3</strong> Knowledge Representation<br>(5.3.1–5.3.5)</td><td>Compare all 5 ways to store Bikram’s knowledge</td><td>Exp 3: Same laptop fact in 5 forms</td></tr>
<tr><td>3</td><td><strong>5.4</strong> Inference Mechanisms<br>(5.4.1 Forward, 5.4.2 Backward)</td><td>Turn symptoms into advice — and ask <em>“Why?”</em></td><td>Exp 4: Forward Chaining · Exp 5: Backward + Why?</td></tr>
<tr><td>4</td><td><strong>5.5</strong> Acquisition &amp; Learning<br><strong>5.6</strong> Applications &amp; Future</td><td>Interview Bikram, catch rule bugs, add CBR &amp; LLM hybrid</td><td>Exp 6: CBR Matcher &amp; Bug Detective + Summary</td></tr>
</tbody></table></div>
<div class="c2-callout"><strong>One rule to remember today:</strong> An Expert System separates <strong>WHAT we know</strong> (Knowledge Base) from <strong>HOW we think</strong> (Inference Engine) — and always explains <strong>WHY</strong>.</div>
"""

WHAT_IS_ES = """
<p class="c2-lead">An <strong>Expert System</strong> is an AI program that solves difficult problems in a <strong>narrow domain</strong> at the level of a human specialist — using explicit knowledge and logical reasoning.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Feature</th><th>Conventional Program</th><th>Expert System (DocByte)</th><th>Machine Learning Model</th></tr></thead>
<tbody>
<tr><td><strong>Where knowledge lives</strong></td><td>Hidden inside code (<code>if/else</code>)</td><td>Separate <strong>Knowledge Base</strong></td><td>Numerical weights learned from data</td></tr>
<tr><td><strong>Can it explain “Why?”</strong></td><td>Hard — must read source code</td><td><strong>Yes!</strong> Shows exact rule chain</td><td>Usually hard (black box)</td></tr>
<tr><td><strong>Change one rule</strong></td><td>Edit code, recompile, redeploy</td><td>Edit one rule sentence</td><td>Collect new data &amp; retrain</td></tr>
<tr><td><strong>Data needed</strong></td><td>Spec written by programmer</td><td>Human expert rules (small data)</td><td>Lots of labeled examples</td></tr>
<tr><td><strong>Best for</strong></td><td>Payroll, sorting, CRUD apps</td><td>Diagnostics, policy, compliance</td><td>Images, speech, noisy prediction</td></tr>
</tbody></table></div>
<div class="k5-grid-2">
  <div class="c2-callout tip"><strong>Key strength:</strong> High transparency, predictable audit trail, and preserved institutional knowledge even after experts retire.</div>
  <div class="c2-callout warn"><strong>Key limit:</strong> Narrow scope (“brittle” outside its domain) — DocByte knows laptops, not medical dosages!</div>
</div>
"""

HISTORY_ES = """
<p class="c2-lead">Expert systems were AI’s <strong>first major commercial success</strong> in the 1970s–1980s — and their ideas still power modern policy, tax, and hybrid AI systems.</p>
<div class="k5-timeline">
  <div class="k5-tl-item"><b>1965</b><span>DENDRAL</span>First famous expert system (Stanford): inferred molecular structures from mass-spec data.</div>
  <div class="k5-tl-item"><b>1972–76</b><span>MYCIN</span>Diagnosed bacterial blood infections (~450–600 IF–THEN rules) using <strong>Certainty Factors</strong> &amp; <strong>Why/How</strong>!</div>
  <div class="k5-tl-item"><b>1980</b><span>XCON (R1)</span>DEC’s hardware-configurator saved millions of dollars per year using forward-chaining rules.</div>
  <div class="k5-tl-item"><b>Late 1980s</b><span>2nd AI Winter</span>High maintenance cost, brittle rules &amp; the “knowledge acquisition bottleneck” slowed growth.</div>
  <div class="k5-tl-item"><b>2000s</b><span>Rule Engines</span>Drools, tax/visa engines, and fraud policies embedded expert-system rules inside software.</div>
  <div class="k5-tl-item"><b>2024+</b><span>LLM + Rules</span>Modern agents pair fluent LLMs with verified rule engines / knowledge bases for safe answers.</div>
</div>
<div class="c2-split">
  <div class="c2-callout"><strong>Exam favorite — MYCIN:</strong> Remember 4 facts: (1) Blood infection diagnosis, (2) Backward chaining, (3) Certainty Factors (−1 to +1), (4) Interactive <em>Why/How</em> explanation.</div>
  <div class="c2-callout warn"><strong>Why MYCIN wasn't deployed clinically:</strong> Not because it was inaccurate — its advice matched specialists! — but because of legal liability, slow manual data entry, and integration limits.</div>
</div>
"""

ARCH_DIAGRAM = """
<p class="c2-lead">Memorize these <strong>6 boxes</strong> — they appear in almost every Pokhara University Chapter 5 exam question (7–8 marks)!</p>
<svg class="k5-diagram" viewBox="0 0 960 285" role="img" aria-label="6-component Expert System architecture: User, User Interface, Inference Engine, Working Memory, Knowledge Base, Explanation Facility, Knowledge Acquisition, and Domain Expert.">
  <defs><marker id="k5arch" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#54697d"/></marker></defs>
  <rect x="20" y="96" width="122" height="84" rx="12" fill="#f2f6fa" stroke="#7d95ab" stroke-width="2.4"/>
  <text class="h" x="81" y="132">User</text><text class="s" x="81" y="152">(student /</text><text class="s" x="81" y="168">junior tech)</text>

  <rect x="192" y="96" width="138" height="84" rx="12" fill="#ebf4fc" stroke="#2a72b5" stroke-width="2.4"/>
  <text class="h" x="261" y="132">1. User</text><text class="h" x="261" y="152">Interface</text><text class="s" x="261" y="170">Q&amp;A / menus</text>

  <rect x="392" y="12" width="180" height="58" rx="10" fill="#e8f2fc" stroke="#3c7bb5" stroke-width="2.4"/>
  <text class="h" x="482" y="38">2. Working Memory</text><text class="s" x="482" y="56">current case facts only</text>

  <rect x="392" y="92" width="180" height="92" rx="14" fill="#fff5e0" stroke="#c98714" stroke-width="2.8"/>
  <text class="h" x="482" y="130">3. Inference</text><text class="h" x="482" y="150">Engine</text><text class="s" x="482" y="170">Forward / Backward</text>

  <rect x="392" y="208" width="180" height="60" rx="10" fill="#f2edfa" stroke="#7c5eb3" stroke-width="2.4"/>
  <text class="h" x="482" y="234">4. Explanation</text><text class="s" x="482" y="252">“Why?” &amp; “How?”</text>

  <rect x="636" y="18" width="174" height="92" rx="12" fill="#e5f5f2" stroke="#1e8a74" stroke-width="2.6"/>
  <text class="h" x="723" y="54">5. Knowledge</text><text class="h" x="723" y="74">Base (KB)</text><text class="s" x="723" y="94">rules, frames, facts</text>

  <rect x="636" y="156" width="174" height="92" rx="12" fill="#fdeee9" stroke="#c24d36" stroke-width="2.4"/>
  <text class="h" x="723" y="191">6. Knowledge</text><text class="h" x="723" y="211">Acquisition</text><text class="s" x="723" y="231">add &amp; check rules</text>

  <rect x="844" y="156" width="98" height="92" rx="12" fill="#f2f6fa" stroke="#7d95ab" stroke-width="2.2"/>
  <text class="h" x="893" y="190" style="font-size:13.5px">Domain</text><text class="h" x="893" y="208" style="font-size:13.5px">Expert</text><text class="s" x="893" y="226">+ Engineer</text>

  <g stroke="#54697d" stroke-width="2.4" fill="none">
    <path d="M144 138H186" marker-end="url(#k5arch)"/><path d="M332 138H386" marker-end="url(#k5arch)"/>
    <path d="M482 90V75" marker-end="url(#k5arch)"/><path d="M482 186V203" marker-end="url(#k5arch)"/>
    <path d="M574 122L630 78" marker-end="url(#k5arch)"/><path d="M723 154V116" marker-end="url(#k5arch)"/>
    <path d="M842 202H816" marker-end="url(#k5arch)"/>
  </g>
</svg>
<p class="c2-small" style="text-align:center"><strong>Notice the clean separation:</strong> Knowledge Base (long-term domain rules) ≠ Working Memory (temporary facts of <em>today’s</em> ticket) ≠ Inference Engine (reusable program).</p>
"""

ARCH_ROLES = """
<p class="c2-lead">Every component in DocByte has one clear job — just like a well-designed software architecture.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Component</th><th>What it does in DocByte</th><th>Analogy</th></tr></thead>
<tbody>
<tr><td><strong>Knowledge Base (KB)</strong></td><td>Stores permanent IF–THEN rules, facts, frames &amp; ontologies</td><td>The repair handbook</td></tr>
<tr><td><strong>Working Memory</strong></td><td>Holds symptoms &amp; derived facts for the <em>current</em> laptop ticket</td><td>Scratchpad / whiteboard</td></tr>
<tr><td><strong>Inference Engine</strong></td><td>Matches rules against facts &amp; fires conclusions (forward/backward)</td><td>The detective brain</td></tr>
<tr><td><strong>Explanation Facility</strong></td><td>Answers <strong>“How?”</strong> (rule trace) and <strong>“Why?”</strong> (why a question is asked)</td><td>Showing your proof</td></tr>
<tr><td><strong>Knowledge Acquisition</strong></td><td>Helps Knowledge Engineers capture, test &amp; update expert rules</td><td>Interview &amp; Git PR review</td></tr>
<tr><td><strong>User Interface (UI)</strong></td><td>Turns plain English symptoms into structured facts &amp; readable advice</td><td>Front help-desk counter</td></tr>
</tbody></table></div>
<div class="c2-split">
  <div class="c2-callout tip"><strong>HOW vs WHY (exam distinction!):</strong><br>• <strong>HOW?</strong> = backward trace showing which rules &amp; facts produced the answer.<br>• <strong>WHY?</strong> = forward trace explaining which goal a requested question helps prove.</div>
  <div class="c2-callout warn"><strong>Common exam mistake:</strong> Don’t merge KB and Working Memory! When the next student arrives, Working Memory is cleared, while the KB stays untouched.</div>
</div>
"""

KR_OVERVIEW = """
<p class="c2-lead">The syllabus lists <strong>five</strong> knowledge representation styles used inside expert systems. Real systems pick the one that best fits each piece of knowledge — or combine them.</p>
<div class="k5-grid-5">
  <div class="k5-pill-card"><h4>5.3.1 Logic</h4><p>Formal sentences (<code>∀, ∃, →</code>). Exact proofs, no ambiguity.</p></div>
  <div class="k5-pill-card amber"><h4>5.3.2 Rules</h4><p><code>IF ... THEN ...</code>. Best for troubleshooting &amp; policies.</p></div>
  <div class="k5-pill-card blue"><h4>5.3.3 Semantic Nets</h4><p>Nodes &amp; labeled edges (<code>IS-A</code>). Easy to draw &amp; read.</p></div>
  <div class="k5-pill-card"><h4>5.3.4 Ontologies</h4><p>Formal classes, properties &amp; OWL axioms shared across apps.</p></div>
  <div class="k5-pill-card amber"><h4>5.3.5 Frames</h4><p>Objects with slots, defaults &amp; exceptions (like OOP classes).</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Style</th><th>Strongest for</th><th>Watch out for</th></tr></thead>
<tbody>
<tr><td><strong>Logic-based</strong></td><td>Formal verification, exact deduction</td><td>Hard for non-programmers to write; slow proof search</td></tr>
<tr><td><strong>Rule-based</strong></td><td>Clear cause→action heuristics, easy explanations</td><td>Conflicts &amp; clutter when rules exceed hundreds</td></tr>
<tr><td><strong>Semantic net</strong></td><td>Visualizing relations &amp; hierarchies</td><td>Link meanings can be vague (subset vs member)</td></tr>
<tr><td><strong>Ontology-based</strong></td><td>Interoperability &amp; automatic clash detection</td><td>Takes time &amp; consensus to design carefully</td></tr>
<tr><td><strong>Frame-based</strong></td><td>Typical objects with defaults &amp; overrides</td><td>Hard to express “OR”, “NOT”, or “for all” cleanly</td></tr>
</tbody></table></div>
"""

KR_LOGIC_RULE = """
<p class="c2-lead"><strong>§5.3.1 Logic-based</strong> and <strong>§5.3.2 Rule-based</strong> representations are the backbone of deduction — and highlight a classic Pokhara University exam pair: <strong>Declarative vs Procedural knowledge</strong>.</p>
<div class="k5-grid-2">
  <div class="k5-sim-panel">
    <h4>5.3.1 Logic-Based (FOPL / Horn Clauses)</h4>
    <pre class="k5-code"><span class="kw">∀x</span> (FanSpins(x) ∧ BlackScreen(x) → DisplayFault(x))
<span class="kw">∀x</span> (DisplayFault(x) ∧ ExternalOK(x) → CableIssue(x))
FanSpins(<span class="val">L1</span>).  BlackScreen(<span class="val">L1</span>).  ExternalOK(<span class="val">L1</span>).</pre>
    <p class="c2-small">Backed by sound formal semantics, resolution &amp; Prolog.</p>
  </div>
  <div class="k5-sim-panel">
    <h4>5.3.2 Rule-Based (Production Rules)</h4>
    <pre class="k5-code"><span class="kw">RULE</span> R3:
  <span class="kw">IF</span>   fan_spins <span class="kw">AND</span> black_screen
  <span class="kw">THEN</span> display_fault   <span class="cm">(CF = 0.90)</span>
<span class="kw">RULE</span> R4:
  <span class="kw">IF</span>   display_fault <span class="kw">AND</span> external_ok
  <span class="kw">THEN</span> advise(<span class="val">"Check screen cable"</span>)</pre>
    <p class="c2-small">Human-readable, modular, easy to add Certainty Factors &amp; explanations.</p>
  </div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Declarative Knowledge (“KNOWING WHAT”)</th><th>Procedural Knowledge (“KNOWING HOW”)</th></tr></thead>
<tbody>
<tr><td>Facts &amp; rules stored separately: <code>IF disk_full THEN clean_disk</code></td><td>Step-by-step instructions embedded in code or procedures</td></tr>
<tr><td>Easy to inspect, reuse &amp; explain</td><td>Fast to execute, harder to modify or ask “Why?”</td></tr>
</tbody></table></div>
"""

KR_NET_FRAME = """
<p class="c2-lead"><strong>§5.3.3 Semantic Networks</strong> draw connections between concepts, while <strong>§5.3.5 Frame-based Systems</strong> bundle an object’s attributes into slots with <strong>default inheritance &amp; exceptions</strong>.</p>
<div class="k5-grid-2">
  <div>
    <h3>5.3.3 Semantic Network (NCIT Devices)</h3>
    <svg class="k5-diagram" viewBox="0 0 460 220" role="img" aria-label="Semantic net showing Ram's laptop is a Chromebook which is a Laptop which is a Device">
      <defs><marker id="k5sn" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#54697d"/></marker></defs>
      <path d="M120 170V132" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5sn)"/>
      <path d="M120 88V52" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5sn)"/>
      <path d="M196 32H296" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5sn)"/>
      <path d="M196 190H296" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5sn)"/>
      <rect x="44" y="12" width="152" height="40" rx="20" fill="#e5f5f2" stroke="#1e8a74" stroke-width="2.2"/><text class="h" x="120" y="37" style="font-size:14px">Laptop</text>
      <rect x="44" y="90" width="152" height="40" rx="20" fill="#fff5e0" stroke="#c98714" stroke-width="2.2"/><text class="h" x="120" y="115" style="font-size:14px">Chromebook</text>
      <rect x="44" y="170" width="152" height="40" rx="6" fill="#ebf4fc" stroke="#2a72b5" stroke-width="2.2"/><text class="h" x="120" y="195" style="font-size:14px">Ram's laptop</text>
      <rect x="300" y="12" width="136" height="40" rx="20" fill="#f7fafc" stroke="#7d95ab" stroke-width="2"/><text class="h" x="368" y="37" style="font-size:13px">Battery &amp; Keys</text>
      <rect x="300" y="170" width="136" height="40" rx="6" fill="#f7fafc" stroke="#7d95ab" stroke-width="2"/><text class="h" x="368" y="195" style="font-size:13px">Ram (owner)</text>
      <text class="s" x="155" y="75">is-a</text><text class="s" x="166" y="155">instance-of</text><text class="s" x="248" y="24">has-a</text><text class="s" x="248" y="182">owner</text>
    </svg>
  </div>
  <div>
    <h3>5.3.5 Frame-Based System (same as Lab 1!)</h3>
    <div class="k5-frame-card" style="margin-bottom:8px"><h5><span>Laptop</span><small>IS-A: Device</small></h5><dl>
      <div><dt>has_battery</dt><dd>True</dd></div><div><dt>can_install_apps</dt><dd>True (default)</dd></div><div><dt>warranty_years</dt><dd>1</dd></div>
    </dl></div>
    <div class="k5-frame-card"><h5><span>Ram’s laptop</span><small>IS-A: Chromebook</small></h5><dl>
      <div><dt>owner</dt><dd>Ram</dd></div><div><dt>can_install_apps</dt><dd>False <em>(overrides Laptop!)</em></dd></div><div><dt>has_battery</dt><dd>True <em>(inherited ↑)</em></dd></div>
    </dl></div>
  </div>
</div>
<div class="c2-callout tip"><strong>Inheritance rule:</strong> Look up the slot on the current object first. If missing, climb <code>is-a</code> links upward. <strong>The nearest value wins</strong> — making exceptions easy!</div>
"""

KR_ONTO = """
<p class="c2-lead"><strong>§5.3.4 Ontology-based Systems</strong> give an expert system a <strong>formally agreed vocabulary</strong> — so DocByte, the asset database, and the repair vendor all mean the exact same thing.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Building Block</th><th>What it defines</th><th>Example in DocByte</th></tr></thead>
<tbody>
<tr><td><strong>Classes</strong></td><td>Formal hierarchy of concepts</td><td><code>Chromebook ⊑ Laptop ⊑ Device</code></td></tr>
<tr><td><strong>Properties</strong></td><td>Typed relations (Domain → Range)</td><td><code>ownedBy : Device → Person</code></td></tr>
<tr><td><strong>Axioms / Constraints</strong></td><td>Rules that must always hold</td><td><code>Disjoint(Device, Person)</code>; every Device has 1 serial number</td></tr>
<tr><td><strong>Automated Reasoner</strong></td><td>Infers missing facts &amp; catches clashes</td><td>Flags error if someone logs <code>Ram ownedBy DellLaptop</code></td></tr>
</tbody></table></div>
<div class="c2-flowrow">
  <div><small>RDF</small><strong>Triples</strong><p>subject · predicate · object</p></div><span>→</span>
  <div><small>RDFS</small><strong>Hierarchies</strong><p>subClassOf, domain, range</p></div><span>→</span>
  <div><small>OWL</small><strong>Formal Axioms</strong><p>disjoint, cardinality</p></div><span>→</span>
  <div><small>SPARQL</small><strong>Queries</strong><p>search the knowledge graph</p></div>
</div>
"""

INF_FORWARD = """
<p class="c2-lead"><strong>§5.4.1 Forward Chaining</strong> is <strong>data-driven</strong>: start with observed facts in Working Memory and keep firing rules until no new fact appears.</p>
<svg class="k5-diagram" viewBox="0 0 920 130" role="img" aria-label="Forward chaining loop: Match rules, Conflict resolution, Fire rule, Add new fact to working memory, Repeat until stop">
  <defs><marker id="k5fc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#54697d"/></marker></defs>
  <rect x="20" y="28" width="170" height="72" rx="12" fill="#e8f2fc" stroke="#2a72b5" stroke-width="2.4"/><text class="h" x="105" y="60">1. Match</text><text class="s" x="105" y="80">find satisfied rules</text>
  <rect x="245" y="28" width="190" height="72" rx="12" fill="#fff5e0" stroke="#c98714" stroke-width="2.4"/><text class="h" x="340" y="60">2. Conflict Resolution</text><text class="s" x="340" y="80">pick 1 rule to fire</text>
  <rect x="490" y="28" width="170" height="72" rx="12" fill="#e5f5f2" stroke="#1e8a74" stroke-width="2.4"/><text class="h" x="575" y="60">3. Fire (Act)</text><text class="s" x="575" y="80">add conclusion to WM</text>
  <rect x="715" y="28" width="180" height="72" rx="12" fill="#f2edfa" stroke="#7c5eb3" stroke-width="2.4"/><text class="h" x="805" y="60">4. Repeat / Stop</text><text class="s" x="805" y="80">until no new facts</text>
  <g stroke="#54697d" stroke-width="2.4" fill="none"><path d="M192 64H239" marker-end="url(#k5fc)"/><path d="M437 64H484" marker-end="url(#k5fc)"/><path d="M662 64H709" marker-end="url(#k5fc)"/></g>
</svg>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>Specificity</h4><p>Fire the rule with the <strong>most conditions</strong> first (e.g., R8 over R9).</p></div>
  <div class="k5-pill-card amber"><h4>Recency</h4><p>Fire the rule matching the <strong>newest fact</strong> in Working Memory.</p></div>
  <div class="k5-pill-card blue"><h4>Priority / Salience</h4><p>Fire the rule with the <strong>highest expert priority</strong> (e.g., safety rules first).</p></div>
</div>
<div class="c2-callout tip"><strong>Best for:</strong> Monitoring, configuration (XCON), fraud alerts, and tickets where you have all symptoms up front and want every possible conclusion.</div>
"""

INF_BACKWARD = """
<p class="c2-lead"><strong>§5.4.2 Backward Chaining</strong> is <strong>goal-driven</strong>: start with a hypothesis (e.g., <code>replace_screen_cable?</code>) and work backwards — asking the user <em>only</em> the facts needed to prove it.</p>
<div class="k5-grid-2">
  <div>
    <svg class="k5-diagram" viewBox="0 0 460 220" role="img" aria-label="Backward chaining goal tree from replace_screen_cable to display_fault and external_ok to fan_spins and black_screen">
      <defs><marker id="k5bc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#54697d"/></marker></defs>
      <path d="M230 56L135 104" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5bc)"/>
      <path d="M230 56L340 104" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5bc)"/>
      <path d="M135 144L78 182" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5bc)"/>
      <path d="M135 144L198 182" stroke="#54697d" stroke-width="2.2" marker-end="url(#k5bc)"/>
      <rect x="108" y="14" width="244" height="42" rx="10" fill="#fff5e0" stroke="#c98714" stroke-width="2.4"/><text class="h" x="230" y="40" style="font-size:13.5px">Goal: replace_screen_cable? (R4)</text>
      <rect x="36" y="104" width="198" height="40" rx="10" fill="#ebf4fc" stroke="#2a72b5" stroke-width="2"/><text class="h" x="135" y="129" style="font-size:13px">display_fault? (R3)</text>
      <rect x="262" y="104" width="166" height="40" rx="10" fill="#e5f5f2" stroke="#1e8a74" stroke-width="2"/><text class="h" x="345" y="129" style="font-size:13px">Ask: external_ok?</text>
      <rect x="12" y="180" width="132" height="32" rx="8" fill="#e5f5f2" stroke="#1e8a74" stroke-width="1.8"/><text class="h" x="78" y="201" style="font-size:12px">Ask: fan_spins?</text>
      <rect x="154" y="180" width="144" height="32" rx="8" fill="#e5f5f2" stroke="#1e8a74" stroke-width="1.8"/><text class="h" x="226" y="201" style="font-size:12px">Ask: black_screen?</text>
    </svg>
  </div>
  <div class="table-wrap"><table class="k4-roomy">
  <thead><tr><th></th><th>Forward Chaining</th><th>Backward Chaining</th></tr></thead>
  <tbody>
  <tr><td><strong>Driven by</strong></td><td>Data (facts → conclusions)</td><td>Goal (hypothesis → facts)</td></tr>
  <tr><td><strong>Questions asked</strong></td><td>Uses all known facts</td><td>Asks only relevant facts</td></tr>
  <tr><td><strong>Direction</strong></td><td>Bottom-up</td><td>Top-down (recursive)</td></tr>
  <tr><td><strong>Typical use</strong></td><td>Alerts, config, rule engines</td><td>Medical / fault diagnosis, Prolog</td></tr>
  </tbody></table></div>
</div>
"""

KA_PROCESS = """
<p class="c2-lead"><strong>§5.5 Knowledge Acquisition</strong> is the hardest step in building DocByte — known as the <strong>knowledge acquisition bottleneck</strong>. Experts often solve problems instinctively and forget to mention steps.</p>
<div class="c2-flowrow">
  <div><small>1</small><strong>Identify</strong><p>scope laptop faults</p></div><span>→</span>
  <div><small>2</small><strong>Elicit</strong><p>interview Bikram Dai</p></div><span>→</span>
  <div><small>3</small><strong>Formalize</strong><p>write rules &amp; frames</p></div><span>→</span>
  <div><small>4</small><strong>Validate</strong><p>test old tickets</p></div><span>→</span>
  <div><small>5</small><strong>Maintain</strong><p>update &amp; version</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Elicitation Technique</th><th>How the Knowledge Engineer uses it</th><th>Best for</th></tr></thead>
<tbody>
<tr><td><strong>Structured Interview</strong></td><td>Prepared Q&amp;A covering common &amp; edge-case faults</td><td>Core concepts &amp; policies</td></tr>
<tr><td><strong>Protocol Analysis</strong></td><td>Expert “thinks aloud” while actually fixing a laptop</td><td>Uncovering hidden steps</td></tr>
<tr><td><strong>Case / Log Review</strong></td><td>Analyze 50 past help-desk tickets and fixes</td><td>Spotting frequent patterns</td></tr>
<tr><td><strong>Card Sorting / Repertory Grid</strong></td><td>Group similar symptoms &amp; faults together</td><td>Building frame hierarchies</td></tr>
<tr><td><strong>Rapid Prototyping</strong></td><td>Demo a tiny rule base early so experts spot errors fast</td><td>Refining edge cases</td></tr>
</tbody></table></div>
"""

KA_ANOMALIES = """
<p class="c2-lead">Before DocByte goes live, the Knowledge Engineer must check the rule base for <strong>four classic anomalies</strong> — otherwise wrong advice slips through with no syntax error.</p>
<div class="k5-grid-2">
  <div class="k5-pill-card red"><h4>1. Contradiction (Conflict)</h4><p>Two rules prove opposite conclusions from the same facts:<br><code>IF fan_spins ∧ black_screen THEN screen_ok</code><br><code>IF fan_spins ∧ black_screen THEN ¬screen_ok</code></p></div>
  <div class="k5-pill-card amber"><h4>2. Redundancy (Duplicate)</h4><p>Two rules produce the same result from identical conditions — wastes work and causes update drift when only one is edited.</p></div>
  <div class="k5-pill-card blue"><h4>3. Subsumption</h4><p><code>R8: IF no_power THEN dead_adapter</code><br><code>R9: IF no_power ∧ old_battery THEN dead_adapter</code><br>R8 always triggers first, making R9 dead weight unless prioritized.</p></div>
  <div class="k5-pill-card red"><h4>4. Circular / Infinite Cycle</h4><p><code>IF slow THEN check_ram</code><br><code>IF check_ram THEN slow</code><br>Can loop forever unless the engine prevents re-firing known facts!</p></div>
</div>
<div class="c2-callout tip"><strong>Software Engineering habit:</strong> Keep a regression test suite of past solved tickets. Every time you add a new rule, re-run all old tickets to make sure nothing broke.</div>
"""

KA_LEARNING = """
<p class="c2-lead">Traditional expert systems don’t automatically improve — so researchers added three <strong>learning mechanisms</strong> (all common in Pokhara University exams!).</p>
<div class="k5-grid-3">
  <div class="k5-pill-card">
    <h4>Case-Based Reasoning (CBR)</h4>
    <p>Store solved tickets and solve new ones by similarity — using the <strong>4 R’s cycle</strong>:</p>
    <ul style="margin:6px 0;padding-left:1.2em"><li><strong>Retrieve</strong> closest past case</li><li><strong>Reuse</strong> its solution</li><li><strong>Revise</strong> if tests fail</li><li><strong>Retain</strong> the new verified case</li></ul>
  </div>
  <div class="k5-pill-card amber">
    <h4>Explanation-Based Learning (EBL)</h4>
    <p>Learn a <strong>general rule</strong> from a <em>single</em> explained example — e.g., understanding why one container with a handle &amp; open top works as a <code>Cup</code>, generalizing to all similar cups.</p>
  </div>
  <div class="k5-pill-card blue">
    <h4>Learning by Analogy</h4>
    <p>Transfer a solution pattern from a familiar domain to a new one — e.g., using <em>water-pipe flow</em> rules to reason about <em>electrical circuits</em> or <em>network congestion</em>.</p>
  </div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th></th><th>Rule-Based Expert System</th><th>Case-Based Reasoning (CBR)</th></tr></thead>
<tbody>
<tr><td><strong>Knowledge unit</strong></td><td>General <code>IF–THEN</code> rules</td><td>Specific past solved cases</td></tr>
<tr><td><strong>Maintenance</strong></td><td>Harder as rules interact &amp; grow</td><td>Easy — just retain new verified cases</td></tr>
<tr><td><strong>Best when</strong></td><td>Clear laws/policies exist</td><td>Experts recall similar stories better than abstract rules</td></tr>
</tbody></table></div>
"""

APPLICATIONS = """
<p class="c2-lead"><strong>§5.6 Applications:</strong> Expert systems thrive wherever rules are explicit, mistakes are expensive, and <strong>auditability matters more than guesswork</strong>.</p>
<div class="k5-grid-3">
  <div class="k5-pill-card"><h4>Healthcare &amp; Triage</h4><p>MYCIN (blood infections), drug-interaction alerts, and clinical protocol checklists.</p></div>
  <div class="k5-pill-card blue"><h4>Software &amp; DevOps</h4><p>Static lint rules, CI/CD release gates, IAM access policies, and alert triage (like DocByte!).</p></div>
  <div class="k5-pill-card amber"><h4>Finance &amp; Tax</h4><p>Credit-policy checks, tax eligibility rules, insurance underwriting, and compliance auditing.</p></div>
  <div class="k5-pill-card"><h4>Hardware Configuration</h4><p>DEC’s XCON configured thousands of VAX server parts without incompatible combos.</p></div>
  <div class="k5-pill-card blue"><h4>Agriculture &amp; Local Use</h4><p>Pest/crop diagnosis wizards and irrigation advisories usable on low-end phones offline.</p></div>
  <div class="k5-pill-card amber"><h4>Help Desk &amp; Manufacturing</h4><p>Laptop/printer fault trees, telecom outage isolation, and factory sensor alarms.</p></div>
</div>
<div class="c2-callout warn"><strong>Honest limitations:</strong> Brittleness outside the narrow domain, no common sense, knowledge-acquisition bottleneck, and poor handling of raw pixels/speech (which is why Chapter 6 introduces <strong>Neural Networks</strong>!).</div>
"""

MODERN_HYBRID = """
<p class="c2-lead">Modern AI doesn’t throw Expert Systems away — it pairs <strong>LLMs</strong> (fluent language) with <strong>Rule Engines / Knowledge Bases</strong> (verified, auditable logic).</p>
<svg class="k5-diagram" viewBox="0 0 960 135" role="img" aria-label="User asks question to LLM Parser, which calls DocByte Rule Engine and Knowledge Base for a verified conclusion, then LLM explains clearly to User">
  <defs><marker id="k5hy" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#54697d"/></marker></defs>
  <rect x="16" y="28" width="128" height="76" rx="12" fill="#f2f6fa" stroke="#7d95ab" stroke-width="2.2"/><text class="h" x="80" y="62">Student</text><text class="s" x="80" y="82">messy English</text>
  <rect x="186" y="28" width="166" height="76" rx="12" fill="#ebf4fc" stroke="#2a72b5" stroke-width="2.2"/><text class="h" x="269" y="60">LLM Parser</text><text class="s" x="269" y="80">extracts symbols</text>
  <rect x="394" y="20" width="206" height="92" rx="14" fill="#e5f5f2" stroke="#1e8a74" stroke-width="2.6"/><text class="h" x="497" y="54">DocByte Engine</text><text class="s" x="497" y="74">IF–THEN rules + frames</text><text class="s" x="497" y="92">returns proof trace</text>
  <rect x="642" y="28" width="166" height="76" rx="12" fill="#fff5e0" stroke="#c98714" stroke-width="2.2"/><text class="h" x="725" y="60">LLM Explainer</text><text class="s" x="725" y="80">writes friendly reply</text>
  <rect x="848" y="28" width="96" height="76" rx="12" fill="#e5f5f2" stroke="#1e8a74" stroke-width="2.2"/><text class="h" x="896" y="60">Verified</text><text class="s" x="896" y="80">Answer ✓</text>
  <g stroke="#54697d" stroke-width="2.4" fill="none"><path d="M146 66H180" marker-end="url(#k5hy)"/><path d="M354 66H388" marker-end="url(#k5hy)"/><path d="M602 66H636" marker-end="url(#k5hy)"/><path d="M810 66H842" marker-end="url(#k5hy)"/></g>
</svg>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>When to choose…</th><th>Pure Expert System</th><th>Pure ML / LLM</th><th>Hybrid (LLM + Rule Engine)</th></tr></thead>
<tbody>
<tr><td><strong>Best scenario</strong></td><td>Strict policy/compliance with structured inputs</td><td>Unstructured images, text, noisy patterns</td><td>Natural-language Q&amp;A over strict business rules</td></tr>
</tbody></table></div>
"""

LAB_GUIDE = """
<p class="c2-lead">In <strong>Chapter 5 Lab 1</strong>, you build <strong>DocByte</strong> yourself in pure Python (standard library only, <strong>75 minutes · 25 marks</strong>).</p>
<div class="c2-timeline">
  <div><b>0–8 min</b><span><strong>Explore the Knowledge Base.</strong> Inspect <code>rules()</code>, <code>WorkingMemory</code>, and the laptop cases from today’s slides.</span></div>
  <div><b>8–30 min</b><span><strong>Part 1 · Forward chaining.</strong> Implement <code>forward_chain(rules, memory)</code> using match → fire → repeat until fixed point.</span></div>
  <div><b>30–55 min</b><span><strong>Part 2 · Backward chaining.</strong> Implement recursive <code>backward_chain(rules, memory, goal)</code> to test hypotheses.</span></div>
  <div><b>55–75 min</b><span><strong>Part 3 · Frame inheritance.</strong> Walk <code>is_a</code> links (<code>Ram's laptop → Chromebook → Laptop → Device</code>) so nearest slot wins!</span></div>
</div>
<div class="c2-callout tip"><strong>Notebook file:</strong> <code>labs/05_Expert_Systems/Lab_01_Expert_System_Forward_Backward_Chaining_Frames.ipynb</code> (keep <code>ch5_lab1_tools.py</code> in the same folder, or upload it to Google Colab).</div>
"""

SUMMARY = """
<p class="c2-lead"><strong>DocByte is ready before Bikram Dai leaves!</strong> Here is every syllabus section of Chapter 5 on one crisp review page:</p>
<div class="k5-summary-grid">
  <div class="k5-sum-box"><b>5.1 Definition &amp; History</b>Narrow specialist AI with separate KB &amp; engine. Remember <strong>DENDRAL</strong> (1965), <strong>MYCIN</strong> (1972, CFs + Why/How), <strong>XCON</strong> (1980).</div>
  <div class="k5-sum-box"><b>5.2 Architecture (6 Boxes)</b>User Interface · Working Memory · Inference Engine · Knowledge Base · Explanation Facility (Why/How) · Knowledge Acquisition.</div>
  <div class="k5-sum-box"><b>5.3 Representations (5)</b>(1) Logic, (2) IF–THEN Rules, (3) Semantic Nets, (4) Ontologies (RDF/OWL), (5) Frames (slots, defaults &amp; overrides).</div>
  <div class="k5-sum-box"><b>5.4 Inference Mechanisms</b><strong>Forward:</strong> data-driven + conflict resolution (specificity/recency/priority). <strong>Backward:</strong> goal-driven + asks only needed facts.</div>
  <div class="k5-sum-box"><b>5.5 Acquisition &amp; Learning</b>Knowledge Engineer fights the bottleneck via interviews, protocol analysis &amp; case logs. Check 4 anomalies. Learning via <strong>CBR (4 R’s)</strong>, EBL &amp; Analogy.</div>
  <div class="k5-sum-box"><b>5.6 Applications &amp; Future</b>Medicine, finance/tax, DevOps/lint, hardware config, help desks, agriculture — and modern <strong>LLM + Rule Engine</strong> hybrids.</div>
</div>
<div class="k5-quote">“<strong>Bikram Dai’s parting lesson:</strong> Rules are amazing when experts can explain them clearly. But how does a computer recognize a handwritten digit or a cracked laptop screen from raw pixels where <em>nobody</em> can write IF–THEN rules? <strong>That’s Chapter 6: Artificial Neural Networks!</strong>”</div>
"""

REVIEW = """
<div class="c2-split">
<div>
<h3>Exam-style review questions</h3>
<ol>
  <li>Draw and explain the complete 6-component architecture of an Expert System. How do Working Memory and the Knowledge Base differ?</li>
  <li>What is MYCIN? Explain Certainty Factors and the difference between <em>How?</em> and <em>Why?</em> explanations.</li>
  <li>Compare Logic-based, Rule-based, Semantic Net, Frame-based, and Ontology-based representations in an Expert System.</li>
  <li>Differentiate between Procedural and Declarative knowledge with one software engineering example of each.</li>
  <li>Trace Forward Chaining and Backward Chaining on a 5-rule troubleshooting knowledge base. State 3 conflict-resolution strategies.</li>
  <li>Explain the role of a Knowledge Engineer and describe 4 knowledge elicitation techniques.</li>
  <li>Explain Case-Based Reasoning (CBR) with its 4 R’s cycle. How does it differ from rule-based reasoning?</li>
</ol>
</div>
<div>
<h3>Further reading &amp; next chapter</h3>
<ul>
  <li>Russell, S. &amp; Norvig, P. <em>Artificial Intelligence: A Modern Approach</em> — Knowledge-Based Systems &amp; Uncertain Knowledge.</li>
  <li>Pokhara University, CMP 342 syllabus, Chapter 5 (Expert System).</li>
  <li>Chapter 5 Question Bank (12 Short + 10 Long practice questions with solutions).</li>
</ul>
<div class="c2-callout tip"><strong>Next chapter — Chapter 6: Artificial Neural Networks (12 hrs):</strong> When rules are impossible to write by hand (vision, speech, bug patterns), machines learn weights directly from data!</div>
</div>
</div>
"""


# ---------------------------------------------------------------------------
# Quizzes (Checkpoints 5.1–5.5 + Final Mixed Assessment)
# ---------------------------------------------------------------------------

CHECK_51 = [
    mcq("Which feature BEST separates an Expert System from a normal IF–ELSE program?", ["It runs faster", "Knowledge is stored separately from the inference engine and it explains reasoning", "It always uses GPUs", "It never needs testing"], 1,
        "Separating declarative rules (KB) from the inference engine enables updates and step-by-step Why/How explanations."),
    mcq("MYCIN (1972) is famous for introducing which combination of ideas?", ["CNNs and GPUs", "Backward chaining, Certainty Factors, and Why/How explanations", "Genetic algorithms and crossover", "Self-attention and Transformers"], 1,
        "MYCIN diagnosed bacterial blood infections using IF–THEN rules with Certainty Factors and interactive explanations."),
    mcq("Why did DEC's XCON expert system become historically important?", ["It proved computers could play Go", "It saved millions yearly configuring real VAX hardware using rules", "It replaced all databases", "It eliminated the need for testing"], 1,
        "XCON demonstrated massive commercial ROI for forward-chaining rule systems in the 1980s."),
    mcq("What caused the slowdown of first-generation expert systems in the late 1980s?", ["Rules were too easy to write", "Brittleness, maintenance cost, and the knowledge acquisition bottleneck", "They couldn't run on CPUs", "They had no explanation feature"], 1,
        "Capturing and maintaining thousands of interacting rules manually proved expensive and brittle outside narrow domains."),
]

CHECK_52 = [
    mcq("Which component stores facts and symptoms for ONLY the current laptop ticket?", ["Knowledge Base", "Working Memory", "Explanation Facility", "Knowledge Acquisition Module"], 1,
        "Working Memory is cleared after each case, whereas the Knowledge Base holds permanent domain rules."),
    mcq("A student asks DocByte: 'WHY are you asking whether my external monitor works?' Which component answers?", ["User Interface", "Working Memory", "Explanation Facility", "Knowledge Engineer"], 2,
        "The Explanation Facility answers both 'Why?' (current subgoal) and 'How?' (rules that proved the answer)."),
    mcq("What is the difference between a 'How?' and a 'Why?' explanation?", ["'How?' looks backward at fired rules; 'Why?' looks upward at the active goal", "They mean the exact same thing", "'Why?' is only for developers", "'How?' only works in neural networks"], 0,
        "How justifies a derived conclusion; Why explains why the system is asking the user for a missing fact."),
    mcq("If a new USB-C charger rule must be added, which component is used?", ["Knowledge Acquisition (updating the KB)", "Rewrite the Inference Engine", "Replace Working Memory", "Delete the User Interface"], 0,
        "Domain updates happen through Knowledge Acquisition into the KB — the inference engine stays unchanged."),
]

CHECK_53 = [
    mcq("Which representation is BEST for modeling 'Most laptops can install apps, except Chromebooks cannot'?", ["Truth table", "Frame-based system with default inheritance and override", "Linear regression", "Propositional clause only"], 1,
        "Frames naturally store default slot values at parent classes and allow child classes to override them."),
    mcq("Which knowledge type describes 'IF fan_spins AND black_screen THEN display_fault' stored outside code?", ["Procedural knowledge", "Declarative knowledge", "Tacit motor skill", "Random weights"], 1,
        "Declarative knowledge states what is true (facts/rules), separate from procedural step-by-step control code."),
    mcq("Which representation uses formal axioms (like Disjoint(Device, Person)) so a reasoner detects clashes across teams?", ["Simple semantic net", "Ontology (e.g., OWL)", "Plain text log", "CSV spreadsheet"], 1,
        "Ontologies provide formal logic-backed semantics enabling automated consistency checking and interoperability."),
    mcq("What is the main weak point of an informal Semantic Network?", ["Cannot be drawn visually", "Link labels like 'is-a' can have ambiguous meanings", "Requires a GPU", "Cannot show hierarchies"], 1,
        "Without formal semantics, 'is-a' might mean either subclass or instance-of, confusing different programs."),
    mcq("Which syllabus representation uses ∀, ∃, and predicates like DisplayFault(x) for exact formal deduction?", ["Logic-based representation", "Frame slots", "Bar charts", "CBR cases"], 0,
        "Predicate logic (FOPL) supports exact formal proofs over objects and general rules."),
]

CHECK_54 = [
    mcq("Forward chaining is best described as:", ["Goal-driven, top-down", "Data-driven: start from facts and fire matching rules until fixed point", "Random guessing", "Gradient descent"], 1,
        "Forward chaining moves from known facts in Working Memory to all derivable conclusions."),
    mcq("Two rules match at once: R8 has 2 conditions and R9 has 1 condition. Which conflict-resolution strategy picks R8?", ["Recency", "Specificity", "Random choice", "Alphabetical"], 1,
        "Specificity prefers the more specific rule with more conditions matching the current case."),
    mcq("Which chaining method avoids asking the user unrelated questions during diagnosis?", ["Forward chaining", "Backward chaining", "Uninformed BFS", "No chaining"], 1,
        "Backward chaining starts from a goal hypothesis and only asks about facts needed to confirm or reject it."),
    mcq("In Lab 1, backward_chain(rules, memory, goal) typically uses which programming pattern?", ["Recursion over subgoals", "Training epochs", "Convolutional kernels", "Sorting only"], 0,
        "To prove a goal, recursively prove all conditions of a rule whose conclusion matches that goal."),
    mcq("In a help-desk rule engine, when does forward chaining STOP?", ["After firing exactly one rule", "When a full pass fires zero new rules (fixed point)", "Only when memory is empty", "After 10 seconds"], 1,
        "Forward chaining runs match-act-repeat until no unsatisfied rule can add any new fact."),
]

CHECK_55 = [
    mcq("What is the 'knowledge acquisition bottleneck'?", ["RAM running out in Python", "Human experts find it hard to explicitly state all rules they use instinctively", "Too few users", "Slow HTML rendering"], 1,
        "Tacit expertise is tough to elicit, validate, and formalize into clean rules — making acquisition the slowest phase."),
    mcq("Watching Bikram Dai fix a laptop while he explains every thought aloud is called:", ["Protocol analysis", "K-fold cross validation", "Backpropagation", "Dropout"], 0,
        "Think-aloud protocol analysis captures subtle diagnostic steps experts often skip in standard interviews."),
    mcq("In Case-Based Reasoning (CBR), what is the correct order of the 4 R's?", ["Read, Run, Reset, Remove", "Retrieve, Reuse, Revise, Retain", "Retry, Repair, Report, Replace", "Rank, Route, Resolve, Record"], 1,
        "Retrieve similar case → Reuse its fix → Revise if needed → Retain the verified new case in the case base."),
    mcq("Rule A: IF slow THEN check_ram. Rule B: IF check_ram THEN slow. What anomaly is this?", ["Subsumption", "Redundancy", "Circular / infinite cycle", "Missing UI"], 2,
        "The rules form a loop; without duplicate-fact checks, a forward-chaining engine could cycle indefinitely."),
]

FINAL_CH5 = [
    mcq("In DocByte, which box holds permanent IF–THEN rules written with Bikram Dai?", ["Working Memory", "Knowledge Base", "User Interface", "Explanation Facility"], 1,
        "The Knowledge Base stores durable domain knowledge across all tickets."),
    mcq("What is MYCIN's formula for combining two positive evidences CF1 and CF2?", ["CF1 × CF2", "CF1 + CF2 × (1 − CF1)", "CF1 − CF2", "max(CF1, CF2) / 2"], 1,
        "MYCIN combines supporting positive evidence asymptotically toward +1 via CF1 + CF2(1 − CF1)."),
    mcq("Which two concepts let a Frame model 'Chromebooks are laptops, EXCEPT they cannot install desktop apps'?", ["Gradient & bias", "Default inheritance & override", "Crossover & mutation", "Padding & stride"], 1,
        "The child frame overrides the inherited default slot value from its parent frame."),
    mcq("Which inference strategy is ideal for a continuous server-alert engine reacting to incoming logs?", ["Forward chaining", "Backward chaining only", "Manual lookup", "No rules"], 0,
        "Incoming events (data) trigger all matching alert rules naturally via forward chaining."),
    mcq("When a Knowledge Engineer checks whether new rules break previously solved tickets, that is called:", ["Regression validation", "Pooling", "Unification", "Annealing"], 0,
        "Testing old solved cases ensures newly added rules didn't introduce regressions or conflicts."),
    mcq("Learning a general concept like 'Cup' from ONE explained example is called:", ["Explanation-Based Learning (EBL)", "K-means clustering", "Reinforcement learning", "Max pooling"], 0,
        "EBL extracts the essential causal conditions from a single explained example into a reusable rule."),
    mcq("Why combine an LLM with a Rule Engine / Knowledge Base today?", ["To remove the need for accurate rules", "LLM handles natural language while the rule engine guarantees auditable, checked conclusions", "To make answers slower", "To replace all databases"], 1,
        "Neuro-symbolic hybrids pair fluent communication with deterministic, explainable verification."),
    mcq("Which limitation of Expert Systems directly motivates studying Neural Networks in Chapter 6?", ["They cannot run on laptops", "They struggle when rules can't be written explicitly (e.g., raw images, speech, noisy data)", "They can never explain answers", "They require no domain knowledge"], 1,
        "Neural networks learn features and patterns directly from labeled/unlabeled data when explicit IF–THEN rules are infeasible."),
]


# ---------------------------------------------------------------------------
# Deck Assembly
# ---------------------------------------------------------------------------

def build_chapter5_slides():
    s = []

    def add(title, body, notes, demo=""):
        s.append({"title": title, "body": body, "notes": render_notes(notes), "demo": demo})

    def add_break(done, **kw):
        s.append(section_break(SECTIONS, done, **kw))

    # Intro
    add("Expert Systems", COVER, note(
        "Welcome to Chapter 5: Expert Systems. In Chapter 4 we learned how Sherlock AI represents knowledge and reasons logically and probabilistically. Now we turn those building blocks into a complete, practical software system called DocByte — built for NCIT's laptop help desk.",
        "Tax filing assistants, cloud IAM policy checkers, and medical triage checklists are everyday descendants of expert systems.",
        "Think of capturing a master chef's recipe book so anyone can cook the same dish and know why every spice is added.",
        "What is one repetitive troubleshooting job where a senior person always knows the answer in 30 seconds?",
        "IT help desk, printer errors, build failures, bike repair, academic advising.",
        "An expert system is just a big if-else file. No — the whole secret is separating rules from code and explaining every answer.",
        "Let's meet Bikram Dai and open DocByte's story.",
    ))

    add("Opening story • Bikram Dai is leaving NCIT!", STORY, note(
        "Senior technician Bikram Dai is leaving in two weeks. Every day, students bring laptops with the exact same faults: dead chargers, black screens, slow updates. If his knowledge stays only in his head, the help desk slows to a crawl.\n\nCan we write a normal Python script? Sure — until a new laptop arrives or someone asks 'Why are you telling me to replace the screen cable?'\n\nInstead, we will build DocByte: an expert system that stores Bikram's expertise cleanly, reasons forward and backward, explains every decision, and matches our 75-minute Lab 1!",
        "Institutional knowledge loss happens on every software engineering team when a senior dev leaves without documenting incident runbooks.",
        "A senior mechanic leaving a playbook for apprentices instead of locking it inside one sealed box.",
        "If you leave a team after 5 years, what kind of knowledge leaves with you?",
        "Shortcuts, failure patterns, edge cases, 'if symptom A and B happen together, check X first'.",
        "Expert systems replace humans completely. No — they support junior technicians and handle routine cases while escalating hard ones.",
        "Here is our four-hour plan covering every single syllabus topic from 5.1 to 5.6.",
    ))

    add("Chapter route • Four lecture hours (5.1–5.6)", ROUTE, note(
        "Look how cleanly all six syllabus sections map to four hours and six interactive experiments. Hour 1 covers Definition, History (including MYCIN) and the 6-box Architecture. Hour 2 compares all five knowledge representation styles (5.3.1–5.3.5). Hour 3 runs Forward and Backward Chaining live on the laptop help desk. Hour 4 tackles Knowledge Acquisition, Rule Anomalies, Learning (CBR/EBL/Analogy), Applications, and modern LLM + Rule Engine hybrids.",
        "Same structure as building a real microservice: context & history, architecture, data model, execution engine, knowledge pipeline, deployment.",
        "Four acts of building DocByte from scratch before Bikram Dai catches his flight.",
        "Which section do you think is hardest in real companies — writing the inference engine or capturing the rules?",
        "Capturing the rules! Writing forward/backward chaining takes ~30 lines of Python; interviewing experts takes weeks.",
        "The inference engine is the hardest part. Actually, knowledge acquisition is usually the true bottleneck.",
        "Let's begin Section 5.1: What is an expert system, and where did the idea come from?",
    ))

    # Section 5.1
    add("§5.1 What is an expert system? • Code vs rules vs ML", WHAT_IS_ES, note(
        "Walk through the 3-column table row by row. A conventional program hides logic inside code; an expert system keeps human-readable rules in a Knowledge Base and explains every decision; an ML model learns weights from large datasets and excels on messy inputs like images.\n\nMake sure students remember: an expert system is NOT meant to replace every program — it shines on narrow, rule-rich, explainable tasks.",
        "Compare a tax-calculation policy (expert system rules) vs spam image detection (ML) vs a payroll sum loop (conventional code).",
        "A doctor reading a transparent checklist vs a black-box lab machine that only prints '92%'.",
        "Would you build a blood-donation eligibility checker as an expert system or a deep neural network? Why?",
        "Expert system! Eligibility rules are explicit, regulated, and require exact explanations when a donor is deferred.",
        "ML is always smarter than rules. Not when rules are exact, data is tiny, and auditors demand proof.",
        "Now let's take a quick 2-minute tour through 60 years of expert system history.",
    ))

    add("§5.1 History • DENDRAL, MYCIN, XCON to modern hybrids", HISTORY_ES, note(
        "Highlight the three classic milestones students meet in Pokhara University exams: DENDRAL (1965, chemistry), MYCIN (1972, medicine — backward chaining, Certainty Factors, Why/How), and XCON (1980, hardware config saving millions).\n\nPause on why MYCIN mattered even though hospitals didn't deploy it widely: liability, manual typing, and trust — lessons that still apply to modern clinical AI today!",
        "Rule engines like Drools and cloud IAM policies quietly kept expert-system ideas alive right through the 'AI Winter'.",
        "Like classic relational databases — they stopped making headlines, then quietly ran the whole economy.",
        "Why did XCON succeed commercially even during times when academic AI was losing hype?",
        "Clear ROI, narrow domain (VAX part compatibility), structured inputs already in digital orders, and huge cost savings.",
        "MYCIN failed because it gave bad diagnoses. Actually it matched human infectious-disease specialists!",
        "Let's actually play with a tiny interactive MYCIN right now to see Certainty Factors and 'How?' in action.",
    ))

    add("Experiment 1 • Meet MYCIN: Certainty Factors & “How?”", sim("k5-mycin-sim",
        "Toggle patient symptoms and watch MYCIN combine uncertain evidence using <strong>Certainty Factors (CF)</strong> — then click <strong>HOW?</strong> to see the exact calculation."), note(
        "Toggle Fever + Chills on, notice CF = 0.455 (moderate — ask for a lab test). Now add High WBC and finally Blood Culture Positive — watch CF climb asymptotically toward 1.0 using MYCIN's formula CF1 + CF2(1 − CF1).\n\nClick 'Ask MYCIN: HOW did you calculate this?' — this transparency is the killer feature of expert systems!",
        "Notice this is a teaching illustration of the CF math, not clinical software.",
        "Adding three independent clues raises confidence sharply, but never carelessly claims 100.00% certainty.",
        "What happens if you combine CF1 = 0.50 and CF2 = 0.50?",
        "0.50 + 0.50 × (1 − 0.50) = 0.75 — not 1.00!",
        "Certainty Factors are the same as Bayes' rule probabilities. No — CFs were a pragmatic heuristic score from −1 to +1.",
        "Quick 4-question check on Section 5.1 before we open DocByte's 6-box architecture.",
        moves=["Ask the class to predict CF when WBC is toggled on before clicking.", "Click HOW? and read each formula line aloud."],
    ), demo="k5-mycin-sim")

    add("Checkpoint 5.1 • Definition and history", quiz("Four quick questions on §5.1. Predict before clicking!", CHECK_51), note(
        "Let students vote with fingers (1–4) before clicking each option.",
        "Checking understanding before building the architecture.",
        "A quick pit stop after Act 1.",
        "Which answer surprised you?",
        "Often why MYCIN mattered or why first-gen expert systems slowed down.",
        "History doesn't matter in software engineering. Understanding why rules hit maintenance limits keeps you from rebuilding the same mistakes!",
        "Now let's open the hood and draw DocByte's 6-box architecture.",
    ), demo="quiz")

    add_break(0,
        can_now=["explain how an expert system differs from normal code and ML", "describe DENDRAL, MYCIN (CF + Why/How) and XCON", "explain why 1980s expert systems slowed down"],
        question="What are the 6 boxes inside DocByte, and how do they talk to each other?",
        coming=["the 6-component exam architecture diagram", "Working Memory vs Knowledge Base", "interactive ticket X-Ray through all 6 boxes"],
        link="History gave us the blueprint; Section 5.2 opens the actual software architecture.",
        check=("Why does MYCIN combine two evidences with CF1 + CF2(1 − CF1) instead of CF1 + CF2?", "So combined certainty approaches +1 asymptotically and never exceeds +1."))

    # Section 5.2
    add("§5.2 Architecture • The 6 boxes inside DocByte", ARCH_DIAGRAM, note(
        "Tell students directly: draw this diagram cleanly in the exam! Point to the three core runtime boxes in the center — Working Memory (temporary facts for today's laptop), Inference Engine (the brain), and Knowledge Base (permanent rules) — plus UI on the left, Explanation Facility below, and Knowledge Acquisition connecting to Bikram Dai on the right.",
        "Think of MVC or clean architecture in SE: data, engine, UI, and admin pipeline are decoupled.",
        "Doctor (Expert) writes a protocol handbook (KB); nurse checks one patient chart (WM); checklist engine (IE) applies handbook to chart.",
        "Which box gets erased when Student #1 leaves and Student #2 walks up with a different laptop?",
        "Working Memory! The Knowledge Base stays untouched.",
        "Working Memory and KB are the same database table. Keep them conceptually separate!",
        "Let's summarize every box's exact job and the difference between HOW and WHY.",
    ))

    add("§5.2 Component roles • HOW vs WHY", ARCH_ROLES, note(
        "Emphasize the clean table analogies. Then drill the exam distinction between HOW (rule chain looking backward after a conclusion) and WHY (goal stack looking upward when DocByte asks the user a question).",
        "Audit logs in fintech/healthcare systems serve the exact role of the Explanation Facility.",
        "HOW = 'show your steps on a math test'; WHY = 'why do you need my receipt before approving this refund?'",
        "If DocByte asks 'Is the charger plugged in?', what does the student get if they press 'Why?'?",
        "It tells them which rule (R1) and which hypothesis (dead_adapter / replace_charger) that fact helps test.",
        "Explanation only means printing the final answer nicely. True explanation exposes the actual rules and facts used.",
        "Now let's watch one real laptop ticket travel through all 6 boxes.",
    ))

    add("Experiment 2 • Architecture X-Ray: follow a ticket", sim("k5-arch-xray",
        "Click <strong>Next step →</strong> to light up each component of DocByte as a real black-screen laptop ticket travels from student to explained answer."), note(
        "Step through 1 to 7 slowly. Point out Step 3 (Working Memory holds only this laptop's 3 facts), Step 4–5 (Inference Engine reads KB and writes derived facts back to Working Memory), Step 6 (Explanation), and Step 7 (Bikram Dai updates KB via Knowledge Acquisition with zero engine code changes!).",
        "Clean traceability from user message to final verified advice.",
        "Like following a parcel through a sorting hub with lights turning on at each station.",
        "In Step 7, when a new USB-C dock bug is added, how many lines of the Inference Engine change?",
        "Zero! Only the Knowledge Base gets a new rule.",
        "Adding a new rule requires recompiling the engine. Not in a properly separated expert system!",
        "Quick checkpoint on the 6-box architecture.",
        moves=["Ask a student to predict which box lights up next before clicking Next."],
    ), demo="k5-arch-xray")

    add("Checkpoint 5.2 • Architecture", quiz("Four quick questions on the 6-box architecture.", CHECK_52), note(
        "Vote first, discuss any split answers.",
        "Direct practice for 7–8 mark exam architecture questions.",
        "Checking the blueprint before storing knowledge inside it.",
        "Can anyone sketch all 6 boxes from memory in 30 seconds?",
        "UI, Working Memory, Inference Engine, Knowledge Base, Explanation Facility, Knowledge Acquisition.",
        "Skipping the Explanation Facility in the exam diagram costs easy marks.",
        "Now Section 5.3: how should DocByte represent Bikram's knowledge inside the KB?",
    ), demo="quiz")

    add_break(1,
        can_now=["draw and label all 6 components of an expert system", "separate Working Memory from the Knowledge Base", "distinguish HOW explanations from WHY explanations"],
        question="Which of the 5 knowledge representation formats fits each kind of expert knowledge?",
        coming=["5.3.1 Logic-based & 5.3.2 Rule-based systems", "5.3.3 Semantic nets & 5.3.5 Frame-based systems", "5.3.4 Ontology-based systems", "Exp 3: live 5-format switcher"],
        link="Now that we have the Knowledge Base box, Section 5.3 decides what format to write inside it.",
        check=("When a second student arrives at the help desk, what happens to Working Memory vs KB?", "Working Memory is cleared for the new case; the KB keeps all permanent rules."))

    # Section 5.3
    add("§5.3 Knowledge representation • All 5 syllabus forms", KR_OVERVIEW, note(
        "Point out that this slide covers ALL five syllabus subsections 5.3.1 through 5.3.5 at a glance so students see the full map before zooming in. Notice how Chapter 4 taught the mechanics — here we ask how an expert system chooses and combines them.",
        "Software engineers similarly combine SQL tables, policy rules, OOP classes, and API schemas in one app.",
        "Five different filing cabinets for five different kinds of office knowledge.",
        "If DocByte wants to describe typical laptop models with default battery & warranty slots, which form fits best?",
        "Frames (5.3.5)!",
        "One single format must store everything. Real expert systems frequently mix rules + frames + ontologies.",
        "Let's look closely at 5.3.1 Logic-based and 5.3.2 Rule-based first.",
    ))

    add("§5.3.1 Logic-based & §5.3.2 Rule-based systems", KR_LOGIC_RULE, note(
        "Compare the two code blocks directly — they express the exact same black-screen fault! Logic-based uses formal quantifiers and predicates; Rule-based uses modular IF–THEN production rules that are easier for technicians and stakeholders to read.\n\nHighlight the Declarative vs Procedural table at the bottom — this is a repeated Pokhara University exam question!",
        "SQL and CSS are declarative; C/Python loops are procedural.",
        "A recipe ingredient list + rule vs a step-by-step robot arm script.",
        "Is `IF disk_full THEN clean_disk` declarative or procedural?",
        "Declarative — it states a rule/relationship rather than low-level control-flow execution.",
        "Rules are just Python if statements. Rules are data objects read by a separate engine that chooses when/how to fire them.",
        "Now let's compare 5.3.3 Semantic Networks and 5.3.5 Frames.",
    ))

    add("§5.3.3 Semantic nets & §5.3.5 Frame-based systems", KR_NET_FRAME, note(
        "Point out the exact laptop hierarchy from Chapter 5 Lab 1: `Ram's laptop` → `Chromebook` → `Laptop` → `Device`. Show how `has_battery = True` is inherited upward, while `can_install_apps = False` overrides the parent default right on Chromebook/Ram's laptop!\n\nNote the classic exam phrase: 'the nearest value wins.'",
        "OOP class inheritance in Python/Java works almost identically to frame inheritance.",
        "A family tree (semantic net) vs each person's profile card (frame).",
        "If a student asks DocByte whether Ram's laptop has a battery, where does the value come from?",
        "Inherited from Laptop (`True`) because neither Ram's laptop nor Chromebook overrides it.",
        "Overriding a default causes a logical contradiction. In frames, overrides are intentional exceptions!",
        "Finally, 5.3.4: what if multiple systems need the exact same vocabulary?",
    ))

    add("§5.3.4 Ontology-based systems • Exact shared meaning", KR_ONTO, note(
        "Tie this smoothly back to Chapter 4: an ontology adds formal classes, typed properties (domain/range), and strict axioms (like Disjoint(Device, Person)) on top of a graph so an automated reasoner catches bad data automatically across multiple systems.",
        "SNOMED CT in healthcare and schema.org on the web are huge production ontologies.",
        "A signed dictionary agreed by NCIT, the repair vendor, and the asset inventory app.",
        "What happens if a clerk mistakenly enters `Ram ownedBy DellLaptop` with `ownedBy : Device → Person` and `Disjoint(Device, Person)`?",
        "The reasoner infers Ram is a Device (from domain) AND a Person — and flags an inconsistency!",
        "Ontologies are just pretty UML diagrams. OWL ontologies have formal logic semantics that machines actually verify.",
        "Experiment 3 lets you flip one laptop fact across all 5 representations instantly.",
    ))

    add("Experiment 3 • Same laptop fact in all 5 representations", sim("k5-rep-switch",
        "Click each tab (<strong>5.3.1 → 5.3.5</strong>) to see the <em>same</em> NCIT laptop knowledge encoded in all five syllabus representations — and when to pick each."), note(
        "Click through all five tabs rapidly once so students feel the contrast visually, then ask them which tab they would show to (a) Bikram Dai, (b) a formal verifier, and (c) an external vendor API.",
        "Seeing the exact same domain fact across formats cements exam compare-and-contrast answers.",
        "Translating one sentence into 5 languages.",
        "Which tab would you hand to a non-programmer technician to double-check?",
        "5.3.2 Rule-based or 5.3.3 Semantic net — easiest for domain experts to read and audit.",
        "Logic is always better because it is more formal. Readability and maintenance matter equally on real teams.",
        "Let's test Section 5.3 with a 5-question checkpoint.",
        moves=["Ask students to pick the best tab for 3 different audiences before clicking."],
    ), demo="k5-rep-switch")

    add("Checkpoint 5.3 • Five representations", quiz("Five questions covering §5.3.1–5.3.5.", CHECK_53), note(
        "Pause briefly on Q1 (Frames override) and Q2 (Declarative vs Procedural) since both appear frequently in PU papers.",
        "Exam-ready recall check.",
        "Checking the filing cabinets before running the reasoning engine.",
        "Which of the 5 formats was easiest to understand — and which felt strictest?",
        "Usually rules/nets feel easiest; logic/ontologies feel strictest.",
        "Semantic nets automatically detect contradictions. Only formal ontologies with axioms do that reliably.",
        "Now Section 5.4: how does DocByte's Inference Engine actually think?",
    ), demo="quiz")

    add_break(2,
        can_now=["contrast all 5 syllabus KR styles (logic, rules, nets, ontologies, frames)", "distinguish declarative from procedural knowledge", "explain default inheritance with overrides in frames"],
        question="Once Bikram's rules are stored, how does DocByte run them forward and backward?",
        coming=["5.4.1 Forward Chaining + Conflict Resolution", "5.4.2 Backward Chaining + 'Why are you asking?'", "Exp 4 & Exp 5: live laptop help-desk labs"],
        link="Representations are static memory; Section 5.4 brings them to life inside the Inference Engine.",
        check=("Why does a frame allow Chromebook to set can_install_apps = False even though Laptop says True?", "Frame inheritance uses defaults — a more specific child frame intentionally overrides its parent's default."))

    # Section 5.4
    add("§5.4.1 Forward chaining • Match, Resolve, Fire", INF_FORWARD, note(
        "Walk through the 4-box loop: Match → Conflict Resolution → Fire → Repeat until fixed point. Highlight the three Conflict Resolution strategies (Specificity, Recency, Priority/Salience) — because in real rule bases multiple rules fire at once!\n\nPoint out R8 vs R9 in our laptop lab: R8 checks both storage_bottleneck AND update_loop, so Specificity runs R8 before R9!",
        "Drools, spam filters, and AWS EventBridge rules all follow this exact data-driven match-act cycle.",
        "Dominoes falling forward once you push the initial symptom tiles.",
        "If two rules match and one is marked 'safety critical (priority 10)', which strategy fires it first?",
        "Priority / Salience conflict resolution.",
        "Forward chaining fires rules only once per pass in random order. Systematic conflict resolution makes traces reproducible.",
        "Let's run Forward Chaining live on three real NCIT laptop tickets!",
    ))

    add("Experiment 4 • Forward Chaining Lab (Laptop Help Desk)", sim("k5-fc-lab",
        "Load a laptop ticket (or toggle symptoms), switch the <strong>Conflict Resolution</strong> strategy, and click <strong>Fire Next Rule</strong> to watch Working Memory and the <strong>HOW?</strong> proof trace grow."), note(
        "Start with 'Slow after update'. Switch between Rule order (R1→R9) and Specificity — watch R8 vs R9! Click 'Fire Next Rule' one step at a time so students see R6 and R7 feed R8 in pass 2 (exact same case as Lab 1 Q1!). Then try 'Black screen' and 'Won't turn on'.",
        "Exact same rules and cases as Chapter 5 Lab 1 Part 1.",
        "Watch new blue 'derived' facts appear in Working Memory as each rule fires.",
        "In 'Slow after update', why can't R8 fire in the very first step?",
        "Because R8 requires derived facts storage_bottleneck (from R6) and update_loop (from R7)!",
        "Changing conflict resolution changes what is mathematically true. It changes the firing ORDER and which advice fires first.",
        "Now let's flip the direction around: §5.4.2 Backward Chaining!",
        moves=["Run 'Slow after update' step by step and ask the class which rule fires next.", "Switch strategy from 'Rule order' to 'Specificity' and compare."],
    ), demo="k5-fc-lab")

    add("§5.4.2 Backward chaining • Goal-driven & “Why?”", INF_BACKWARD, note(
        "Trace the goal tree from top to bottom: start with hypothesis `replace_screen_cable?`, notice R4 proves it if `display_fault` AND `external_ok`. DocByte recurses into `display_fault` (R3), then asks the user ONLY the leaf facts (`fan_spins`, `black_screen`, `external_ok`) — never asking about disk space or OS updates!\n\nConnect the comparison table directly to PU past papers.",
        "Prolog interpreters and medical diagnostic wizards use backward chaining so users aren't bombarded with 100 irrelevant questions.",
        "Starting from the culprit hypothesis on a detective board and checking only the clues that prove or rule it out.",
        "If the user says 'NO, the fan does NOT spin', does backward chaining still need to ask about `black_screen`?",
        "No! R3 requires BOTH fan_spins AND black_screen, so it short-circuits and rules out display_fault immediately.",
        "Backward chaining uses different rules than forward chaining. Exact same rules, searched from THEN back to IF!",
        "Try interviewing DocByte interactively in Experiment 5 — and hit 'Why are you asking?'!",
    ))

    add("Experiment 5 • Backward Chaining & “Why are you asking?”", sim("k5-bc-lab",
        "Pick a fault hypothesis and answer DocByte’s questions. At <strong>any</strong> question, click <strong>“Why are you asking?”</strong> to see the active goal stack — notice how it skips irrelevant symptoms!"), note(
        "Pick 'Check screen cable/panel?' and click 'Why are you asking?' on the very first prompt. Answer 'No' to `fan_spins` and watch DocByte immediately rule out the screen cable hypothesis without ever asking about `black_screen` or `external_ok`! Then switch to 'Replace charger?'.",
        "Matches Lab 1 Part 2's recursive backward_chain algorithm.",
        "Like a smart doctor asking 3 targeted questions instead of handing you a 50-question form.",
        "How many questions did DocByte ask to rule out 'screen cable' when you answered NO to fan_spins?",
        "Just one! Short-circuit evaluation saves user time.",
        "Backward chaining asks every question in the KB. It asks only what the current goal still needs.",
        "Let's check Section 5.4 with five quick questions.",
        moves=["Answer NO to fan_spins and highlight how fast DocByte stops.", "Click 'Why are you asking?' to demonstrate live goal-stack explanations."],
    ), demo="k5-bc-lab")

    add("Checkpoint 5.4 • Inference mechanisms", quiz("Five questions on Forward & Backward Chaining.", CHECK_54), note(
        "Discuss Q2 (Specificity) and Q4 (Recursion in Lab 1).",
        "Prepares students straight for Lab 1 Parts 1 and 2.",
        "Inference engine check complete!",
        "When would you mix BOTH forward and backward chaining in one help-desk app?",
        "Forward-chain initial ticket tags automatically, then backward-chain targeted follow-up questions!",
        "Forward chaining is always faster. When you have 1,000 rules and 1 narrow question, backward chaining saves huge work.",
        "Now Section 5.5: how do we actually get rules out of Bikram Dai's head — and keep them bug-free?",
    ), demo="quiz")

    add_break(3,
        can_now=["trace forward chaining with conflict resolution", "trace backward chaining from a goal with short-circuiting", "choose between forward and backward chaining for a real app"],
        question="How do we actually extract Bikram Dai's expertise, prevent rule bugs, and let DocByte learn new cases?",
        coming=["5.5 Knowledge acquisition & elicitation techniques", "4 classic rule-base anomalies", "CBR (4 R's), EBL & Analogy", "Exp 6: CBR Matcher & Bug Detective"],
        link="An empty inference engine is useless without clean, tested knowledge — that's Section 5.5.",
        check=("Which chaining direction naturally supports 'Why are you asking me this?'", "Backward chaining, because it always knows the exact goal and rule it is currently trying to prove."))

    # Section 5.5
    add("§5.5 Knowledge acquisition • The bottleneck & 5 techniques", KA_PROCESS, note(
        "Explain the 'knowledge acquisition bottleneck' vividly: ask Bikram Dai 'how do you fix a slow laptop?' and he'll say 'I just look at it!' Watch him fix three real laptops and you suddenly uncover 12 hidden checks.\n\nWalk through the 5 elicitation techniques — especially Structured Interviews, Think-Aloud Protocol Analysis, and Case Log Reviews (all exam favorites).",
        "Software requirements elicitation faces the exact same bottleneck when interviewing busy domain users.",
        "Like trying to write down how to ride a bicycle by interviewing a cyclist in a conference room.",
        "Which technique catches hidden steps that an expert forgets to mention during an interview?",
        "Protocol analysis (observing the expert solve a real case while thinking aloud) and reviewing past ticket logs.",
        "You can just email experts a form and get perfect rules. Early prototypes and observation catch far more edge cases.",
        "Once rules are written, what can silently go wrong inside the KB?",
    ))

    add("§5.5 Rule anomalies • Four bugs to catch before launch", KA_ANOMALIES, note(
        "Walk through the four classic anomalies with concrete DocByte examples: Contradiction, Redundancy, Subsumption, and Infinite Cycle. Emphasize the SE takeaway: rule bases need automated validation and regression ticket tests just like regular code!",
        "Linting and unit tests for business rule engines prevent silent production bugs.",
        "Like two road signs at the same intersection pointing LEFT and RIGHT simultaneously.",
        "Why doesn't a Python syntax checker catch R1 and R2 contradicting each other?",
        "Both rules are syntactically valid — only semantic/logical checking or test cases reveal the clash!",
        "Once a rule base works once, it stays clean forever. New rules interact unpredictably with old ones.",
        "Can DocByte also learn from new solved tickets without rewriting rules every week?",
    ))

    add("§5.5 Learning in expert systems • CBR, EBL & Analogy", KA_LEARNING, note(
        "Cover the three classic learning methods frequently tested in Pokhara University exams: Case-Based Reasoning (4 R's: Retrieve → Reuse → Revise → Retain), Explanation-Based Learning (generalizing a single explained example like 'Cup'), and Learning by Analogy (transferring structure from one domain to another).",
        "Modern help desks (Zendesk/ServiceNow 'similar tickets') are direct descendants of Case-Based Reasoning!",
        "CBR = looking up a solved Stack Overflow issue instead of re-deriving theory from scratch.",
        "In CBR, what happens when a retrieved fix almost works but needs one tweak for a MacBook?",
        "You **Revise** the solution, verify it works, and **Retain** the new MacBook case so next time it's instant!",
        "CBR requires rewriting abstract rules for every new exception. It stores concrete verified cases directly.",
        "Experiment 6 lets you play with BOTH a live CBR ticket matcher AND a rule-bug detective game!",
    ))

    add("Experiment 6 • CBR Matcher & Rule Bug Detective", sim("k5-cbr-lab",
        "Use Tab A to match a new laptop ticket against past solved cases and <strong>Retain</strong> it (4 R’s cycle). Switch to Tab B to diagnose <strong>3 buggy rule pairs</strong>."), note(
        "Toggle `fan_spins` + `black_screen` + `external_ok` in Tab A — watch Case #12 jump to 100% match. Add a custom symptom and hit 'Retain This Solved Ticket' to prove how CBR grows organically! Then switch to Tab B and let the class vote on all 3 buggy rule pairs.",
        "Hands-on feel for both CBR retrieval and rule validation.",
        "Two mini-games straight from a senior technician's daily work.",
        "If two tickets share 2 tags out of 4 total unique tags, what is the Jaccard similarity?",
        "2 / 4 = 50% match.",
        "Keeping duplicate or contradictory rules is harmless. In production, they cause flaky advice and loops.",
        "Quick 4-question checkpoint on Section 5.5 before our final section!",
        moves=["Retain one new custom ticket live so students see it appear immediately in the top 3 matches.", "Solve all 3 bug cards with class votes."],
    ), demo="k5-cbr-lab")

    add("Checkpoint 5.5 • Knowledge acquisition and learning", quiz("Four questions on acquisition, anomalies, and CBR.", CHECK_55), note(
        "Reinforce the 4 R's mnemonic and protocol analysis.",
        "Directly aligned with PU 7–8 mark past-paper questions.",
        "Almost done — Section 5.6 wraps up applications, modern LLM hybrids, and your lab!",
        "Which anomaly surprised you most?",
        "Often Subsumption — when a specific rule silently gets shadowed by a broader rule.",
        "Think-aloud protocol analysis slows down projects. It actually finds critical missing rules up front.",
        "Final section: §5.6 Applications, Limits, Modern LLM Hybrids & Lab 1!",
    ), demo="quiz")

    add_break(4,
        can_now=["explain the knowledge acquisition bottleneck and 5 elicitation techniques", "spot contradiction, redundancy, subsumption and cycles", "apply the CBR 4 R's cycle and explain EBL & analogy"],
        question="Where do expert systems still shine today — and how do they work beside modern LLMs?",
        coming=["5.6 Real-world applications & honest limits", "Modern Hybrid: LLM + Rule Engine", "Chapter 5 Lab 1 overview & one-page summary"],
        link="You know how to build and maintain DocByte — now let's see where it fits in modern AI engineering.",
        check=("What are the 4 R's of Case-Based Reasoning in order?", "Retrieve, Reuse, Revise, Retain."))

    # Section 5.6 & Wrap-up
    add("§5.6 Applications • Where expert systems shine today", APPLICATIONS, note(
        "Show students that expert systems are NOT dead museum pieces — they power lint rules, CI gates, tax compliance, IAM policies, drug-interaction alerts, and offline crop diagnostics. Close with the honest limitation that bridges directly to Chapter 6: what if nobody can write explicit rules (pixels, speech, noisy sensor streams)?",
        "Check your own CI/CD pipeline: ESLint, Ruff, and OPA policies are practical rule-based expert systems.",
        "Great for crisp checklists, risky for interpreting blurry photos.",
        "Give one software-engineering task suited to rules and one suited to Neural Networks.",
        "Rules: license/security policy checks, permission validation. Neural Networks: screenshot visual bug detection, voice transcription.",
        "Only deep learning matters now. Regulated software systems still require auditable, deterministic rules.",
        "Even better: what happens when you connect an LLM AND a rule engine together?",
    ))

    add("Modern AI • Expert System + LLM (Hybrid Architecture)", MODERN_HYBRID, note(
        "Walk left-to-right across the 5-box diagram: the student types messy English ('my screen died after I ran updates and the fan is loud'), the LLM translates that into structured symbols, DocByte executes auditable rules with a proof trace, and the LLM explains the verified result warmly back to the student!",
        "This neuro-symbolic pattern avoids LLM policy hallucinations in banking, healthcare, and university advising.",
        "The LLM is a fluent translator; DocByte is the strict rule-checking judge.",
        "If the LLM extracts the wrong symptom from messy English, is the final verified answer still guaranteed right?",
        "No! You must validate extracted symbols (and confirm them with the user) before trusting the rule output.",
        "Adding an LLM eliminates hallucinations automatically. Only grounding in checked rules + verified inputs reduces them!",
        "Now let's preview your 75-minute Python lab where you build DocByte yourself.",
    ))

    add("What to expect • Chapter 5 Lab 1 (Python)", LAB_GUIDE, note(
        "Preview `Lab_01_Expert_System_Forward_Backward_Chaining_Frames.ipynb`. Reassure students it uses pure Python standard library (zero GPU, zero heavy installs) and includes automatic animated checks for forward chaining, backward chaining, and frame inheritance!",
        "Runs smoothly locally in VS Code/Jupyter or via the Google Colab button on the course hub.",
        "Just like today's experiments, except now YOU write the engine inside 3 clean functions!",
        "Which data structure naturally represents `WorkingMemory` when we want fast membership tests and no duplicates?",
        "A Python `set`!",
        "The lab needs PyTorch. No — Chapters 3–5 use only Python's standard library.",
        "Here is your one-page printable summary cheat sheet for Chapter 5.",
    ))

    add("Chapter summary • One-page cheat sheet (5.1–5.6)", SUMMARY, note(
        "Pause here for 2 minutes and let students read/screenshot the 6 summary cards. Celebrate that DocByte is ready before Bikram Dai leaves — and read the parting quote to smoothly bridge into Chapter 6 (Artificial Neural Networks)!",
        "Handy revision snapshot the night before the Pokhara University exam.",
        "All 4 hours condensed into 6 memorable boxes.",
        "In 10 seconds, name one thing you could NOT do before today's chapter.",
        "Draw the 6-box architecture, explain Why vs How, run forward vs backward chaining, or apply CBR's 4 R's.",
        "Rules solve every AI problem. Next chapter shows how Neural Networks learn directly from raw data when rules fail!",
        "Let's close with an 8-question mixed Chapter 5 assessment.",
    ))

    add("Chapter 5 assessment • Mixed checkpoint", quiz("Eight questions across all 6 syllabus sections (5.1–5.6). Aim for 6+ / 8!", FINAL_CH5), note(
        "Give students 8–10 minutes to try alone or in pairs, then review the 2 trickiest questions on the board.",
        "Mirrors the style of Pokhara University short & conceptual exam questions.",
        "Final practice run before Lab 1 and the exam.",
        "Which question needed the most thought?",
        "Often Q2 (MYCIN CF formula), Q5 (regression validation), or Q7 (hybrid architecture).",
        "Memorizing definitions is enough. Be ready to trace rules and draw the 6-box diagram by hand!",
        "Finally, exam-style review questions and your bridge to Chapter 6.",
    ), demo="quiz")

    add("Review questions and transition to Chapter 6", REVIEW, note(
        "Point students to the Chapter 5 Question Bank (12 Short + 10 Long questions with model answers!) for full exam practice, and preview Chapter 6: Artificial Neural Networks.",
        "Connects directly to `question_bank.html` and the Chapter 5 lab.",
        "DocByte closes its doors with Bikram Dai smiling — and hands the baton to a learning brain in Chapter 6!",
        "Which of these 7 exam questions would you practice writing first tonight?",
        "Q1 (6-box architecture diagram) and Q5 (forward vs backward chaining trace) are the highest-yield exam classics.",
        "Expert systems and neural networks are enemies. Modern AI engineering combines both!",
        "See you in Chapter 6: Artificial Neural Networks!",
    ))

    return s
