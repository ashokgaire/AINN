"""Chapter 4 (Knowledge Representation and Reasoning) interactive deck: slides, checkpoints, lecturer notes.

generate_chapter_web_decks.py renders these slides into one self-contained HTML page. The simulations are in
scripts/chapter4/js/ (10_logic.js holds all reasoning, without page access) and their styles in
scripts/chapter4/chapter4.css. Basic layout classes, helpers and the quiz engine are shared with Chapter 2.

Every reasoning method also gets an "Algorithm and diagram" slide (chapter4_algorithms.py) and a pen-and-paper
classwork with the solution in the lecturer notes (chapter4_classwork.py). Both have a step-by-step player
(scripts/chapter4/js/80_steps.js).
"""

from pathlib import Path

from chapter2_deck import mcq, note, quiz, render_notes, sim
from chapter4_algorithms import SLIDES as ALGORITHM_SLIDES
from chapter4_classwork import CLASSWORK
from chapter4_steps import solution_html
from section_break import section_break

SCRIPTS = Path(__file__).resolve().parent
SHARED_JS = ["00_common.js", "01_sprites.js", "70_teaching.js"]


def chapter4_assets():
    """Return (css, js): the shared toolkit of Chapter 2 first, then the files of Chapter 4."""
    read = lambda path: path.read_text(encoding="utf-8")
    css = [SCRIPTS / "chapter2" / "chapter2.css", SCRIPTS / "chapter4" / "chapter4.css"]
    js = [SCRIPTS / "chapter2" / "js" / name for name in SHARED_JS] + sorted((SCRIPTS / "chapter4" / "js").glob("*.js"))
    return "\n".join(map(read, css)), "\n".join(map(read, js))


# ---------------------------------------------------------------------------
# Slide bodies
# ---------------------------------------------------------------------------

COVER = """
<div class="c2-cover">
  <div>
    <p class="c2-lead">In Chapter 3 our agent searched a map it was given. Now meet <strong>Sherlock AI</strong>, a university detective system: it receives clues, stores facts and rules, reasons when evidence is uncertain, connects knowledge, and must explain every conclusion.</p>
    <div class="c2-pills"><span class="c2-pill">4 lecture hours</span><span class="c2-pill">10 interactive simulations</span><span class="c2-pill">8 algorithms + worked classworks</span><span class="c2-pill">one continuous detective case</span><span class="c2-pill">checkpoint after every section</span></div>
    <p class="c2-small">CMP 342 · Pokhara University · NCIT BE Software Engineering · Chapter 4 of 7</p>
  </div>
  <div class="c2-cover-map">
    <div><b>Act 1–2</b> Memory &amp; Logic (4.1.1–4.1.2)</div>
    <div><b>Act 3</b> Inference &amp; Resolution (4.1.3)</div>
    <div><b>Act 4–5</b> Uncertainty &amp; Bayes Nets (4.2)</div>
    <div><b>Act 6–7</b> Semantic Nets &amp; Frames (4.3.1)</div>
    <div><b>Act 8</b> Ontologies &amp; Modern AI (4.3.2)</div>
    <div><b>Finale</b> Verdict &amp; SE Applications</div>
  </div>
</div>
"""

CASE_FILE = """
<div class="k4-case">
  <p class="k4-case-kicker">Continuous Case File · Sherlock AI at NCIT</p>
  <p class="c2-lead" style="margin:0"><strong>The task:</strong> “A laptop has disappeared from the computer laboratory. Find out who might have taken it — and justify your reasoning.”</p>
</div>
<ul class="k4-clues">
  <li><b>Clue 1:</b> Student <strong>Asha</strong> entered the laboratory.</li>
  <li><b>Clue 2:</b> Student <strong>Ram</strong> entered the laboratory.</li>
  <li><b>Clue 3:</b> The laboratory was locked after <strong>5 PM</strong>.</li>
  <li><b>Clue 4:</b> Only <strong>authorized</strong> students can access the laboratory.</li>
  <li><b>Clue 5:</b> Asha <strong>has</strong> laboratory access permission.</li>
  <li><b>Clue 6:</b> Ram <strong>does not have</strong> laboratory access permission.</li>
  <li><b>Clue 7:</b> The <strong>security camera</strong> stopped working yesterday.</li>
</ul>
<div class="c2-split">
  <div class="c2-callout warn"><strong>Stop and think:</strong> Can Sherlock AI immediately conclude that Asha stole the laptop? <strong>No.</strong> Entering a lab with permission does not prove theft.</div>
  <div class="c2-callout tip"><strong>What Sherlock AI must learn:</strong> (1) represent what it knows, (2) prove what follows, (3) weigh uncertain clues, and (4) organise reusable knowledge.</div>
</div>
"""

ROUTE = """
<p class="c2-lead"><strong>Syllabus aim:</strong> represent the knowledge of a domain and apply inference rules to draw conclusions.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Hour</th><th>Sherlock AI Act</th><th>Syllabus</th><th>The question of the hour</th><th>You experiment with</th></tr></thead>
<tbody>
<tr><td>1</td><td>Act 1–2: Memory &amp; Logic</td><td>4.1.1 Syntax<br>4.1.2 Semantics</td><td>How do I write knowledge so a machine can not misunderstand it?</td><td>the courtyard, sentence trees, possible worlds, quantifiers</td></tr>
<tr><td>2</td><td>Act 3: Reasoning Detective</td><td>4.1.3 Inference &amp; resolution</td><td>What follows from the clues, and how do I prove it?</td><td>the lab door, chaining, clause form, contradiction</td></tr>
<tr><td>3</td><td>Act 4–5: Handling Doubt</td><td>4.2.1 Probability<br>4.2.1.1 Bayesian nets</td><td>What do I believe when evidence is incomplete?</td><td>the courtyard again, 1000 days, a 4-event network</td></tr>
<tr><td>4</td><td>Act 6–8: Organising Knowledge</td><td>4.3.1 Nets &amp; frames<br>4.3.2 Ontologies</td><td>Which form fits which knowledge?</td><td>inheritance with exceptions, a reasoner that spots clashes</td></tr>
</tbody></table></div>
<div class="c2-split">
<div><h3>At the end you can</h3><ul>
<li>write facts and rules in propositional and predicate logic,</li>
<li>decide with worlds, rules or resolution whether a sentence follows,</li>
<li>update a belief with Bayes' rule and read a Bayesian network,</li>
<li>choose between logic, probability, nets, frames and an ontology.</li></ul></div>
<div class="c2-callout"><strong>One colour code for the whole chapter.</strong> Green is true or proved, red is false, grey is unknown, and amber is what the computer uses right now. The most important colour today is <strong>grey</strong>.</div>
</div>
"""

KNOWLEDGE = """
<p class="c2-lead">A <strong>knowledge-based agent</strong> like Sherlock AI keeps what it knows apart from the program that reasons with it. Change a campus rule, and the engine stays the same.</p>
<svg class="k4-tellask" viewBox="0 0 980 250" role="img" aria-label="People, cameras and databases TELL the knowledge base facts and rules. The inference engine reads the knowledge base and answers ASK queries with yes, no or unknown and a reason.">
  <defs><marker id="k4-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#5b7088"/></marker></defs>
  <g fill="#fff" stroke="#9fb6cb" stroke-width="2.5"><rect x="8" y="70" width="180" height="110" rx="14"/><rect x="280" y="24" width="248" height="202" rx="14" fill="#e3f6ee" stroke="#4bb08a"/><rect x="610" y="70" width="170" height="110" rx="14" fill="#fff4dc" stroke="#e3a544"/></g>
  <text class="h" x="98" y="110">The world</text><text class="s" x="98" y="136">security logs, ID db,</text><text class="s" x="98" y="156">officers, sensors</text>
  <text class="h" x="404" y="56">Knowledge base (KB)</text><text class="s" x="404" y="92">Facts: Student(Asha), EnteredLab(Asha)</text><text class="s" x="404" y="114">HasAccess(Asha), Student(Ram)</text><text class="s" x="404" y="150">Rules: Student(x) → HasIDCard(x)</text><text class="s" x="404" y="172">HasAccess(x) → Authorized(x)</text>
  <text class="h" x="695" y="112">Inference</text><text class="h" x="695" y="134">engine</text><text class="s" x="695" y="160">same engine for any domain</text>
  <text class="h" x="900" y="98">yes</text><text class="h" x="900" y="130">no</text><text class="h" x="900" y="162">unknown</text><text class="s" x="900" y="190">+ explanation</text>
  <g stroke="#5b7088" stroke-width="3" fill="none"><path d="M192 125H272" marker-end="url(#k4-a)"/><path d="M532 112H602" marker-end="url(#k4-a)"/><path d="M606 142H536" marker-end="url(#k4-a)"/><path d="M784 125H846" marker-end="url(#k4-a)"/></g>
  <text x="232" y="112">TELL</text><text x="568" y="98">read</text><text x="568" y="166">derive</text><text x="814" y="112">ASK</text>
</svg>
<div class="c2-split">
  <div class="c2-callout"><strong>TELL &amp; ASK:</strong> <code>TELL(KB, Student(Asha))</code> and <code>TELL(KB, Student(x) → HasIDCard(x))</code> teach Sherlock AI. Then <code>ASK(KB, HasIDCard(Asha))</code> derives <strong>TRUE</strong> without ever storing it directly.</div>
  <div class="table-wrap"><table class="k4-roomy">
  <thead><tr><th></th><th>Hard-coded <code>if</code> statements</th><th>A knowledge base</th></tr></thead>
  <tbody>
  <tr><td><strong>Rule changes</strong></td><td>edit, test and redeploy code</td><td>update one sentence in the KB</td></tr>
  <tr><td><strong>“Why?”</strong></td><td>read source code</td><td>show exact facts and rules used</td></tr>
  </tbody></table></div>
</div>
"""

SEMANTICS = """
<p class="c2-lead"><strong>Semantics</strong> says when a sentence is true. Most connectives are easy. The arrow is the one that surprises people, so read it as a <strong>promise</strong>: “If it rains, I carry an umbrella.”</p>
<div class="k4-promise">
  <figure><svg viewBox="0 0 200 104" aria-hidden="true"><rect width="200" height="104" fill="#a9bccd"/><path d="M40 40l-7 22M70 24l-7 22M150 28l-7 22M172 50l-7 22M52 72l-6 18M160 78l-5 16" stroke="#2f6fab" stroke-width="4" stroke-linecap="round"/><path d="M62 52Q100 6 138 52Z" fill="#c0412b"/><path d="M100 30V78" stroke="#21374e" stroke-width="4"/><circle cx="100" cy="66" r="9" fill="#d9a37a"/><path d="M86 104Q88 78 100 78T114 104Z" fill="#21374e"/></svg><figcaption><b>Rain, umbrella</b>T → T is <b class="c2-good">true</b><br>Promise kept.</figcaption></figure>
  <figure class="broken"><svg viewBox="0 0 200 104" aria-hidden="true"><rect width="200" height="104" fill="#a9bccd"/><path d="M40 40l-7 22M70 24l-7 22M150 28l-7 22M172 50l-7 22M52 72l-6 18M160 78l-5 16M104 18l-6 18M124 40l-6 18M86 38l-5 15" stroke="#2f6fab" stroke-width="4" stroke-linecap="round"/><circle cx="100" cy="66" r="9" fill="#d9a37a"/><path d="M86 104Q88 78 100 78T114 104Z" fill="#21374e"/></svg><figcaption><b>Rain, no umbrella</b>T → F is <b class="c2-bad">false</b><br>The only broken promise.</figcaption></figure>
  <figure><svg viewBox="0 0 200 104" aria-hidden="true"><rect width="200" height="104" fill="#bfe3f5"/><circle cx="34" cy="28" r="14" fill="#f4b740"/><path d="M62 52Q100 6 138 52Z" fill="#c0412b"/><path d="M100 30V78" stroke="#21374e" stroke-width="4"/><circle cx="100" cy="66" r="9" fill="#d9a37a"/><path d="M86 104Q88 78 100 78T114 104Z" fill="#21374e"/></svg><figcaption><b>Dry, umbrella</b>F → T is <b class="c2-good">true</b><br>Nobody promised to leave it at home.</figcaption></figure>
  <figure><svg viewBox="0 0 200 104" aria-hidden="true"><rect width="200" height="104" fill="#bfe3f5"/><circle cx="34" cy="28" r="14" fill="#f4b740"/><circle cx="100" cy="66" r="9" fill="#d9a37a"/><path d="M86 104Q88 78 100 78T114 104Z" fill="#21374e"/></svg><figcaption><b>Dry, no umbrella</b>F → F is <b class="c2-good">true</b><br>The promise was not tested.</figcaption></figure>
</div>
<div class="table-wrap k4-fit"><table class="k4-roomy">
<thead><tr><th>P</th><th>Q</th><th>¬P (not)</th><th>P ∧ Q (and)</th><th>P ∨ Q (or)</th><th>P → Q (if … then)</th><th>P ↔ Q (exactly when)</th></tr></thead>
<tbody><tr><td>T</td><td>T</td><td>F</td><td>T</td><td>T</td><td>T</td><td>T</td></tr><tr><td>T</td><td>F</td><td>F</td><td>F</td><td>T</td><td><strong>F</strong></td><td>F</td></tr><tr><td>F</td><td>T</td><td>T</td><td>F</td><td>T</td><td>T</td><td>F</td></tr><tr><td>F</td><td>F</td><td>T</td><td>F</td><td>F</td><td>T</td><td>T</td></tr></tbody></table></div>
<div class="c2-callout warn"><strong>The arrow is not a cause.</strong> Think of a rule like “If you submit your assignment (P), you receive marks (Q)”: only submitting and getting zero marks breaks the promise. Not submitting leaves the promise unbroken.</div>
"""

TRUE_FALSE_UNKNOWN = """
<p class="c2-lead">Suppose Sherlock AI runs <code>ASK(KB, StoleLaptop(Ram))</code>, and the KB has <strong>no evidence</strong> that Ram stole it. Does that mean Ram is innocent?</p>
<div class="k4-status-grid">
  <div class="k4-status t"><h4>Green · True</h4><p>We know it directly or have <strong>proved</strong> it from the KB.</p><p class="c2-small">Example: <code>Authorized(Asha)</code></p></div>
  <div class="k4-status f"><h4>Red · False</h4><p>We have <strong>proved the opposite</strong> (its negation follows).</p><p class="c2-small">Example: <code>¬HasAccess(Ram)</code></p></div>
  <div class="k4-status u"><h4>Grey · Unknown</h4><p>We do <strong>not</strong> have enough information to prove either side.</p><p class="c2-small">Example: <code>StoleLaptop(Ram)</code></p></div>
</div>
<div class="c2-split">
  <div class="c2-callout"><strong>Open World Assumption (OWA):</strong> what is not known to be true stays <strong>unknown</strong>. Sherlock AI, medical allergies, and detective investigations must use OWA.</div>
  <div class="c2-callout warn"><strong>Closed World Assumption (CWA):</strong> what is not in the database is treated as <strong>false</strong> (e.g., an airline flight timetable). A missing student payment record does not always mean the student didn't pay — the sync might be delayed!</div>
</div>
<div class="c2-callout tip"><strong>Remember:</strong> Absence of evidence is <em>not</em> the same as evidence of absence.</div>
"""

PREDICATE = """
<p class="c2-lead">Propositional logic cannot handle thousands of university students without copying every rule. <strong>Predicate logic</strong> lets Sherlock AI use objects, relations, variables, and quantifiers.</p>
<div class="c2-cards k4-five">
  <div class="c2-card"><span class="c2-kicker">Constant</span><h4>Asha, Ram, AI</h4><p>The name of one specific object.</p></div>
  <div class="c2-card"><span class="c2-kicker">Variable</span><h4>x, y</h4><p>Stands for any object in the domain.</p></div>
  <div class="c2-card"><span class="c2-kicker">Predicate</span><h4>Student(x), Passed(x, AI)</h4><p>A property or relation. Evaluates to true or false.</p></div>
  <div class="c2-card"><span class="c2-kicker">Function</span><h4>teacherOf(AI)</h4><p>Points to an object (not true or false).</p></div>
  <div class="c2-card"><span class="c2-kicker">Quantifier</span><h4>∀x, ∃x</h4><p>For all x (∀). There exists at least one x (∃).</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy k4-wrap">
<thead><tr><th>In English</th><th>In predicate logic</th><th>Pattern to remember</th></tr></thead>
<tbody>
<tr><td>Asha entered the lab.</td><td><code>EnteredLab(Asha)</code></td><td>ground fact: no variable, no quantifier</td></tr>
<tr><td>Every student has an ID card.</td><td><code>∀x Student(x) → HasID(x)</code></td><td><strong>∀</strong> goes with <strong>→</strong></td></tr>
<tr><td>Some student plays football.</td><td><code>∃x Student(x) ∧ PlaysFootball(x)</code></td><td><strong>∃</strong> goes with <strong>∧</strong></td></tr>
<tr><td>No unauthorized student may enter.</td><td><code>¬∃x (Student(x) ∧ ¬Authorized(x) ∧ EnteredLab(x))</code></td><td>same as <code>∀x (Student(x) ∧ EnteredLab(x)) → Authorized(x)</code></td></tr>
<tr><td>Who passed and is enrolled is eligible.</td><td><code>∀x Passed(x, Programming) ∧ Enrolled(x, AI) → Eligible(x)</code></td><td>one rule for all 24+ students</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Preview of Unification:</strong> If the KB stores <code>Likes(Asha, AI)</code> and Sherlock AI asks <code>Likes(x, AI)</code>, matching finds the substitution <code>{x / Asha}</code>.</div>
"""

INFERENCE = """
<p class="c2-lead">A truth table with n letters has 2<sup>n</sup> rows. <strong>Inference rules</strong> let Sherlock AI reason directly from the shape of sentences.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Rule</th><th>From</th><th>you get</th><th>Example</th></tr></thead>
<tbody>
<tr><td><strong>Modus ponens</strong></td><td><code>P → Q</code>, <code>P</code></td><td><code>Q</code></td><td>If it rains, the ground is wet. It rains. So the ground is wet.</td></tr>
<tr><td><strong>Modus tollens</strong></td><td><code>P → Q</code>, <code>¬Q</code></td><td><code>¬P</code></td><td>The ground is not wet. So it does not rain.</td></tr>
<tr><td><strong>And-elimination</strong></td><td><code>P ∧ Q</code></td><td><code>P</code></td><td>Asha passed and is enrolled. So Asha passed.</td></tr>
<tr><td><strong>Universal instantiation</strong></td><td><code>∀x P(x)</code></td><td><code>P(Asha)</code></td><td>The rule holds for every student, so also for Asha.</td></tr>
<tr><td><strong>Resolution</strong></td><td><code>P ∨ Q</code>, <code>¬Q ∨ R</code></td><td><code>P ∨ R</code></td><td>One rule that is enough for a complete proof method.</td></tr>
<tr><td class="c2-bad">Not a rule!</td><td><code>P → Q</code>, <code>Q</code></td><td class="c2-bad">nothing about P</td><td>The ground is wet. Perhaps the sprinkler was on.</td></tr>
</tbody></table></div>
<div class="c2-split">
  <div class="c2-callout"><strong>KB ⊨ α (entails) vs KB ⊢ α (derives):</strong> <code>⊨</code> is about meaning across all worlds; <code>⊢</code> is a step-by-step mechanical proof on symbols.</div>
  <div class="c2-callout tip"><strong>Trusting a detective:</strong> <strong>Sound</strong> = never invents a wrong conclusion (no false evidence). <strong>Complete</strong> = never misses a logically supported conclusion.</div>
</div>
"""

BACKWARD_CHAINING = """
<p class="c2-lead">Forward chaining derives <em>every</em> possible fact. What if the administrator asks Sherlock AI one specific question: <strong>“Can Asha access the library?”</strong></p>
<svg class="k4-tellask" viewBox="0 0 980 185" role="img" aria-label="Backward chaining starts at Goal CanRegisterLibrary(Asha), checks HasIdentity(Asha), checks Person(Asha), and grounds out in the known fact Student(Asha).">
  <defs><marker id="k4-bc" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#5b7088"/></marker></defs>
  <g fill="#fff" stroke="#9fb6cb" stroke-width="2.5">
    <rect x="20" y="45" width="215" height="90" rx="14" fill="#fff4dc" stroke="#e3a544"/>
    <rect x="275" y="45" width="200" height="90" rx="14"/>
    <rect x="515" y="45" width="185" height="90" rx="14"/>
    <rect x="740" y="45" width="215" height="90" rx="14" fill="#e3f6ee" stroke="#4bb08a"/>
  </g>
  <text class="h" x="127" y="80">Goal (Query)</text><text class="s" x="127" y="106">CanRegisterLibrary(Asha)?</text>
  <text class="h" x="375" y="80">Subgoal 1</text><text class="s" x="375" y="106">HasIdentity(Asha)?</text>
  <text class="h" x="607" y="80">Subgoal 2</text><text class="s" x="607" y="106">Person(Asha)?</text>
  <text class="h" x="847" y="80">Known Fact ✓</text><text class="s" x="847" y="106">Student(Asha) is in KB</text>
  <g stroke="#5b7088" stroke-width="3" fill="none"><path d="M238 90H270" marker-end="url(#k4-bc)"/><path d="M478 90H510" marker-end="url(#k4-bc)"/><path d="M703 90H735" marker-end="url(#k4-bc)"/></g>
</svg>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th></th><th>Forward chaining</th><th>Backward chaining</th></tr></thead>
<tbody>
<tr><td><strong>Starts with</strong></td><td>known facts in working memory</td><td>a goal or query to test</td></tr>
<tr><td><strong>Direction</strong></td><td>data-driven (facts → new conclusions)</td><td>goal-driven (goal → supporting facts)</td></tr>
<tr><td><strong>Best when</strong></td><td>you want all consequences (rule engines, fraud alerts)</td><td>you answer one focused question (Prolog, diagnosis)</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Wait for Chapter 5:</strong> You will build both forward and backward chaining in full when we turn Sherlock AI into a complete expert system.</div>
"""

UNCERTAINTY = """
<p class="c2-lead">Sherlock AI receives a midnight alert: a student entered the lab while the security camera was broken. Can logic prove wrongdoing? No — real investigations have too many exceptions and missing facts.</p>
<div class="c2-cards">
  <div class="c2-card"><span class="c2-kicker">Too much work</span><h4>Laziness</h4><p>The complete list of conditions and exceptions would never end.</p></div>
  <div class="c2-card"><span class="c2-kicker">No theory</span><h4>Theoretical ignorance</h4><p>For many domains nobody knows the exact deterministic laws.</p></div>
  <div class="c2-card"><span class="c2-kicker">No data</span><h4>Practical ignorance</h4><p>The camera stopped yesterday — we cannot observe everything in this case.</p></div>
</div>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th></th><th>Logic</th><th>Probability</th></tr></thead>
<tbody>
<tr><td><strong>A sentence in the world is</strong></td><td>true or false</td><td>true or false, just the same</td></tr>
<tr><td><strong>Sherlock AI holds</strong></td><td>proved, disproved or unknown</td><td>a degree of belief between 0 and 1</td></tr>
<tr><td><strong>New evidence</strong></td><td>adds conclusions, never retracts one</td><td>can raise or lower every belief</td></tr>
<tr><td><strong>Good for</strong></td><td>lab access rules, type systems, proofs</td><td>sensor alerts, diagnosis, spam, fraud</td></tr>
</tbody></table></div>
<div class="c2-callout warn"><strong>70% rain (or 30% suspicion) does not mean “half true”.</strong> The event happens or it does not. The number describes what Sherlock AI knows.</div>
"""

BAYES = """
<p class="c2-lead">A sensor tells us how often it signals <em>when an event occurs</em>. Sherlock AI wants the reverse: how likely is the cause <em>given the alarm</em>? <strong>Bayes' rule</strong> flips the direction.</p>
<div class="k4-math"><span class="a">P(Rain | Signal)</span> = <span class="b">P(Signal | Rain)</span> × <span class="c">P(Rain)</span> ÷ P(Signal)</div>
<div class="c2-cards">
  <div class="c2-card"><span class="c2-kicker">Prior</span><h4>P(Rain) = 0.20</h4><p>The belief before the evidence.</p></div>
  <div class="c2-card"><span class="c2-kicker">Likelihood</span><h4>P(Signal | Rain) = 0.90</h4><p>How well rain explains the signal.</p></div>
  <div class="c2-card"><span class="c2-kicker">Evidence</span><h4>P(Signal) = 0.26</h4><p>All ways to get a signal: 0.9 × 0.2 + 0.1 × 0.8.</p></div>
  <div class="c2-card"><span class="c2-kicker">Posterior</span><h4>P(Rain | Signal) = 0.69</h4><p>Belief after evidence: 0.18 ÷ 0.26.</p></div>
</div>
<div class="c2-split">
  <div class="c2-callout warn"><strong>Never ignore the base rate!</strong> A build test has 95% fault detection and 5% false alarms, but only 2% of builds have faults. Then <code>P(Fault | Alarm) = (0.95 × 0.02) ÷ (0.95 × 0.02 + 0.05 × 0.98) = 27.94%</code>. Same in cybersecurity malware alerts!</div>
  <div class="c2-callout"><strong>Three rules you need:</strong><br>• <code>P(¬A) = 1 − P(A)</code><br>• <code>P(A ∧ B) = P(A | B) × P(B)</code><br>• Total probability: <code>P(B) = P(B|A)P(A) + P(B|¬A)P(¬A)</code></div>
</div>
"""

NETWORK = """
<p class="c2-lead">A <strong>Bayesian network</strong> connects causes and symptoms in a directed acyclic graph (DAG): one node per variable, arrows for direct dependencies, and one small CPT per node.</p>
<div class="c2-split">
<svg class="k4-two-nets" viewBox="0 0 480 300" role="img" aria-label="Rain points to Sensor and to Wet ground. Sprinkler points to Wet ground.">
  <defs><marker id="k4-b" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#5b7088" stroke="none"/></marker></defs>
  <path d="M126 88L92 190" marker-end="url(#k4-b)"/><path d="M180 82L288 190" marker-end="url(#k4-b)"/><path d="M356 88L334 188" marker-end="url(#k4-b)"/>
  <rect x="72" y="36" width="140" height="50" rx="25"/><rect x="290" y="36" width="140" height="50" rx="25"/><rect x="12" y="192" width="140" height="50" rx="25"/><rect x="250" y="192" width="150" height="50" rx="25"/>
  <text x="142" y="67">Rain</text><text x="360" y="67">Sprinkler</text><text x="82" y="223">Sensor</text><text x="325" y="223">Wet ground</text>
  <text class="s" x="142" y="24">P(R) = 0.2 · 1 number</text><text class="s" x="360" y="24">P(S) = 0.3 · 1 number</text><text class="s" x="82" y="262">2 numbers: R, ¬R</text><text class="s" x="325" y="262">4 numbers: each (R, S)</text>
</svg>
<div>
<div class="c2-callout"><strong>University server example:</strong> Sherlock AI could model <code>High CPU</code> &amp; <code>Database Overload</code> → <code>Slow API Response</code> → <code>Request Timeout</code> as an illustrative dependency DAG (exact edges and CPTs depend on the system).</div>
<div class="c2-callout tip"><strong>Explaining away:</strong> When a fire alarm rings, fire and cooking smoke both look plausible. Once a kitchen smoke sensor fires, belief in a real fire drops — the alternative cause explains the evidence.</div>
</div>
</div>
<div class="k4-math">P(R, S, Sensor, Wet) = P(R) × P(S) × P(Sensor | R) × P(Wet | R, S)</div>
<p class="c2-small"><strong>Compactness:</strong> 4 binary variables need 2<sup>4</sup> − 1 = 15 numbers in a full joint table, vs 1 + 1 + 2 + 4 = <strong>8</strong> here. An arrow shows dependency, not proof of causation without experiments.</p>
"""

NETS_FRAMES = """
<p class="c2-lead">Now Sherlock AI organises thousands of university entities — students, labs, and missing laptops — using <strong>Semantic Networks</strong> (connections) and <strong>Frames</strong> (structured objects with slots).</p>
<div class="c2-split">
<div><h3>Semantic net (Knowledge graph)</h3>
<svg class="k4-two-nets" viewBox="0 0 480 230" role="img" aria-label="Robo-1 is an instance of Delivery robot, which is a Robot. Robot has wheels. Robo-1 is in the library.">
  <defs><marker id="k4-c" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#5b7088" stroke="none"/></marker></defs>
  <path d="M120 94V68" marker-end="url(#k4-c)"/><path d="M120 176V150" marker-end="url(#k4-c)"/><path d="M192 42H318" marker-end="url(#k4-c)"/><path d="M192 200H318" marker-end="url(#k4-c)"/>
  <rect x="50" y="18" width="140" height="46" rx="23"/><rect x="40" y="98" width="160" height="46" rx="23"/><rect x="50" y="178" width="140" height="44" rx="6"/><rect x="324" y="18" width="120" height="46" rx="23"/><rect x="324" y="178" width="120" height="44" rx="6"/>
  <text x="120" y="47">Robot</text><text x="120" y="127">Delivery robot</text><text x="120" y="206">Robo-1</text><text x="384" y="47">wheels</text><text x="384" y="206">Library</text>
  <text class="s" x="148" y="86">IS-A</text><text class="s" x="172" y="168">INSTANCE-OF</text><text class="s" x="254" y="34">HAS-A</text><text class="s" x="254" y="192">PART/LOC</text>
</svg>
<p class="c2-small">Core links: <code>IS-A</code> (subclass), <code>INSTANCE-OF</code> (member), <code>HAS-A</code>, <code>PART-OF</code> — the ancestor of Google Knowledge Graphs.</p></div>
<div><h3>Frames: object slots &amp; exceptions</h3>
<div class="table-wrap k4-fit"><table class="k4-roomy"><thead><tr><th colspan="2">Laptop · IS-A: Computer (Portable = Usually)</th></tr></thead><tbody>
<tr><td>Brand / CPU</td><td>Dell · Intel i7 · 16 GB RAM</td></tr><tr><td>Owner / Lab</td><td>University · Computer Lab</td></tr><tr><td>Portable</td><td><strong>Yes</strong> <small>(overrides Desktop = No)</small></td></tr><tr><td>Range (Robo-1)</td><td>if needed: battery × 5 km</td></tr></tbody></table></div>
<p class="c2-small">Unlike strict logic, a frame's <strong>default inheritance</strong> can be overridden by a more specific exception (next simulation).</p></div>
</div>
"""

ONTOLOGY = """
<p class="c2-lead">Suppose Hospital A calls someone a <strong>Patient</strong> and Hospital B calls them a <strong>Medical Record Owner</strong>. An <strong>ontology</strong> creates a shared, formally defined vocabulary so systems agree.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Part</th><th>Meaning</th><th>Sherlock AI's University Ontology</th></tr></thead>
<tbody>
<tr><td><strong>Classes</strong></td><td>kinds of things, in a hierarchy</td><td>Person, Student, Teacher, Course, Department, Laboratory, Laptop</td></tr>
<tr><td><strong>Properties</strong></td><td>relations with a domain and a range</td><td><code>enrolledIn</code> (Student → Course), <code>hasAccess</code> (Student → Laboratory)</td></tr>
<tr><td><strong>Axioms</strong></td><td>constraints that always hold</td><td>Every Student is a Person; nothing is both a Person and a Course</td></tr>
<tr><td><strong>Individuals</strong></td><td>real objects, stored as triples</td><td>Asha · enrolledIn · AI; MissingLaptop · locatedIn · ComputerLab</td></tr>
</tbody></table></div>
<div class="c2-flowrow">
  <div><small>RDF</small><strong>Facts as triples</strong><p>subject, property, object</p></div><span>→</span>
  <div><small>RDFS</small><strong>Simple hierarchy</strong><p>subclasses, domain, range</p></div><span>→</span>
  <div><small>OWL</small><strong>Rich axioms</strong><p>disjoint, exactly one, defined classes</p></div><span>→</span>
  <div><small>SPARQL</small><strong>Questions</strong><p>search the triples by pattern</p></div>
</div>
<div class="c2-split">
<div class="c2-callout"><strong>More than a net.</strong> OWL has a precise meaning in logic, so a <strong>reasoner</strong> can infer new facts and find contradictions automatically.</div>
<div class="c2-callout warn"><strong>Domain and range do not validate input.</strong> Writing “AI enrolledIn Asha” makes the reasoner conclude AI is a Student — until a disjointness axiom catches the clash.</div>
</div>
"""

COMPARE = """
<p class="c2-lead">No form is the best one. Ask what you must <strong>express</strong>, which <strong>questions</strong> come in, and who must <strong>maintain</strong> it.</p>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Form</th><th>Strong at</th><th>Weak at</th><th>Choose it when</th></tr></thead>
<tbody>
<tr><td><strong>Propositional logic</strong></td><td>simple, always decidable, very fast solvers</td><td>no objects, so many copies of a rule</td><td>a fixed set of yes/no conditions, such as product options</td></tr>
<tr><td><strong>Predicate logic</strong></td><td>objects, relations, general rules, exact proofs</td><td>a proof search may never stop; no degrees of belief</td><td>rules about many objects must be exact</td></tr>
<tr><td><strong>Bayesian network</strong></td><td>noisy evidence, several possible causes</td><td>needs numbers; exact answers can be slow in large networks</td><td>you diagnose or predict from uncertain signs</td></tr>
<tr><td><strong>Semantic net</strong></td><td>easy to draw and to discuss</td><td>the meaning of links can be vague</td><td>you explore and explain how things are connected</td></tr>
<tr><td><strong>Frames</strong></td><td>typical objects with defaults and procedures</td><td>hard to say “or”, “not” or “for all”</td><td>you know the typical case and its exceptions</td></tr>
<tr><td><strong>Ontology</strong></td><td>shared vocabulary, automatic checks</td><td>takes long to build and to agree on</td><td>several systems or teams must mean the same thing</td></tr>
</tbody></table></div>
<div class="c2-callout tip"><strong>Real systems mix them.</strong> A clinic can use an ontology for the names of diseases, rules for the dose limits, and probabilities for the diagnosis.</div>
"""

SHERLOCK_VERDICT = """
<p class="c2-lead">Remember our missing laptop case? Let’s see how <strong>Sherlock AI</strong> brings all six representations together — and why it refuses to jump to a false accusation.</p>
<div class="k4-stages">
  <div><b>1. Knowledge Base</b>Stores <code>Student(Asha)</code>, <code>EnteredLab(Asha)</code>, <code>HasAccess(Asha)</code>, <code>LaptopMissing</code>.</div>
  <div><b>2. Logical Reasoning</b>Applies <code>HasAccess(x) → Authorized(x)</code> to derive <code>Authorized(Asha)</code>.</div>
  <div><b>3. Uncertainty</b>Camera stopped yesterday. Assigns belief, never confuses suspicion with proof.</div>
  <div><b>4. Semantic Network</b>Connects <code>Asha → Student → Person → UniversityMember</code>.</div>
  <div><b>5. Laptop Frame</b>Stores <code>Owner: University</code>, <code>Location: ComputerLab</code>, <code>Status: Missing</code>.</div>
  <div><b>6. University Ontology</b>Defines formal rules over <code>Student</code>, <code>Lab</code>, <code>Authorization</code>, <code>Ownership</code>.</div>
</div>
<div class="c2-split">
  <div class="c2-callout warn"><strong>Final verdict:</strong> Can Sherlock AI accuse Asha of stealing the laptop? <strong>No.</strong> It proved she entered with authorization — it did <em>not</em> prove theft.</div>
  <div class="c2-callout tip"><strong>Three lessons to keep:</strong> (1) Representation is not reasoning. (2) Unknown is not false. (3) Intelligence requires justifying conclusions.</div>
</div>
<div class="k4-quote">“In the previous chapters we taught machines how to search and act. Here we teach machines how to know, understand and reason — because an intelligent system must explain <strong>why</strong> its answers make sense.”</div>
"""

SYSTEMS = """
<p class="c2-lead">Every idea in Chapter 4 powers real production software — and modern <strong>LLM + Knowledge Base</strong> agents combine language fluency with verified reasoning.</p>
<svg class="k4-tellask" viewBox="0 0 980 140" role="img" aria-label="User asks AI Agent/LLM, which retrieves from Knowledge Base (Facts and Rules), passes to a Logical Reasoner (Prolog) for a verified conclusion, and explains it back to the user.">
  <defs><marker id="k4-m" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#5b7088"/></marker></defs>
  <g fill="#fff" stroke="#9fb6cb" stroke-width="2.5">
    <rect x="8" y="25" width="120" height="82" rx="12"/><rect x="165" y="25" width="175" height="82" rx="12" fill="#eef4fb" stroke="#3f74b5"/>
    <rect x="378" y="16" width="210" height="100" rx="12" fill="#e3f6ee" stroke="#4bb08a"/><rect x="626" y="25" width="175" height="82" rx="12" fill="#fff4dc" stroke="#e3a544"/>
    <rect x="838" y="25" width="132" height="82" rx="12" fill="#e3f6ee" stroke="#4bb08a"/>
  </g>
  <text class="h" x="68" y="60">User</text><text class="s" x="68" y="82">asks question</text>
  <text class="h" x="252" y="58">AI Agent / LLM</text><text class="s" x="252" y="80">parses &amp; explains</text>
  <text class="h" x="483" y="48">Knowledge Base</text><text class="s" x="483" y="72">Facts + Rules</text><text class="s" x="483" y="94">(policies / KG / RAG)</text>
  <text class="h" x="713" y="58">Reasoner</text><text class="s" x="713" y="80">Prolog / OWL / SAT</text>
  <text class="h" x="904" y="58">Verified</text><text class="s" x="904" y="80">conclusion</text>
  <g stroke="#5b7088" stroke-width="2.8" fill="none"><path d="M132 66H159" marker-end="url(#k4-m)"/><path d="M344 66H372" marker-end="url(#k4-m)"/><path d="M592 66H620" marker-end="url(#k4-m)"/><path d="M805 66H832" marker-end="url(#k4-m)"/></g>
</svg>
<div class="table-wrap"><table class="k4-roomy">
<thead><tr><th>Chapter 4 concept</th><th>Where Software Engineers use it</th></tr></thead>
<tbody>
<tr><td><strong>Propositional logic &amp; Resolution</strong></td><td>Boolean conditions, access-control policies, Conda/npm SAT dependency solvers</td></tr>
<tr><td><strong>Predicate logic &amp; Unification</strong></td><td>Formal constraints, type inference (Haskell/OCaml/TypeScript), Prolog</td></tr>
<tr><td><strong>Forward chaining</strong></td><td>Business rule engines, fraud/cybersecurity malware behaviour detection</td></tr>
<tr><td><strong>Probability &amp; Bayes' nets</strong></td><td>Spam filters, diagnostic tools, risk scoring, false-alarm triage</td></tr>
<tr><td><strong>Nets, Frames &amp; Ontologies</strong></td><td>Knowledge graphs, domain/OOP modelling, SNOMED CT healthcare interoperability</td></tr>
<tr><td><strong>Knowledge Base + LLM</strong></td><td>RAG, Knowledge Graph RAG, and verifiable AI agents (accurate facts + rules still required!)</td></tr>
</tbody></table></div>
"""

TUTORIAL = """
<p class="c2-lead">In the lab you implement truth-table entailment, CNF resolution, and Bayesian network inference — in <strong>Python</strong> or in <strong>SWI-Prolog</strong>. <strong>75 minutes, guided (25 marks).</strong></p>
<div class="c2-timeline">
  <div><b>0–10 min</b><span><strong>Warm-up on paper.</strong> Four students hold one rule each and fire when all conditions appear on the board.</span></div>
  <div><b>10–30 min</b><span><strong>Propositional logic &amp; CNF resolution.</strong> Implement <code>pl_true</code>, truth-table entailment, and clause resolution (or Horn rules in Prolog).</span></div>
  <div><b>30–50 min</b><span><strong>Bayesian network inference.</strong> Compute joint probabilities and <code>enumeration_ask</code> on the release-pipeline / sensor network.</span></div>
  <div><b>50–75 min</b><span><strong>Test &amp; animate.</strong> Run the self-check cells to watch the proof trace and enumeration tree animate step by step.</span></div>
</div>
<div class="c2-split">
<div><h3>What to expect</h3><ul>
<li>Open either <code>Lab_01_Logic_and_Bayesian_Reasoning.ipynb</code> (Python) or <code>Lab_01_Logic_and_Bayesian_Reasoning_Prolog.ipynb</code> (Prolog).</li>
<li>Found in <code>labs/04_Knowledge_Representation_and_Reasoning/</code> with <code>ch4_lab1_tools.py</code>.</li>
<li>Every function is checked automatically with a step-by-step animation.</li></ul></div>
<div><h3>Before you come</h3><ul>
<li>Review the 4-step CNF conversion and resolution refutation algorithm.</li>
<li>Review Bayes' rule and inference by enumeration on paper.</li>
<li>Runs offline in Jupyter/VS Code or directly in Google Colab.</li></ul></div>
</div>
"""

REVIEW = """
<div class="c2-split">
<div>
<h3>Exam-style review questions</h3>
<ol>
  <li>Distinguish the syntax and the semantics of propositional logic. Give one example for each.</li>
  <li>Show with a truth table that P → Q and ¬P ∨ Q are equivalent.</li>
  <li>Translate into predicate logic: “Every student who passed Programming may use some lab.” Explain the choice of → and ∧.</li>
  <li>Convert (P ∧ Q) → R into clause form, and prove R from P, Q and this rule by resolution refutation.</li>
  <li>Explain the difference between “not derived” and “false”. Where does the closed-world assumption matter?</li>
  <li>A fault occurs in 2% of builds. A test detects 95% of the faults and gives 5% false alarms. How likely is a fault after an alarm?</li>
  <li>Draw a Bayesian network for a slow web page with two causes and two symptoms. How many numbers does it need?</li>
  <li>Represent a laptop as a semantic net and as a frame with one default and one exception. What does an ontology add?</li>
</ol>
</div>
<div>
<h3>Further reading</h3>
<ul>
  <li>Russell, S. &amp; Norvig, P. <em>Artificial Intelligence: A Modern Approach</em>: the chapters on logical agents, first-order logic, knowledge representation and probabilistic reasoning. The courtyard of this chapter follows their “wumpus world”.</li>
  <li>W3C, <em>OWL 2 Web Ontology Language Primer</em>: a gentle start with a family as the example.</li>
  <li>Pokhara University, CMP 342 syllabus, Chapter 4.</li>
</ul>
<div class="c2-callout tip"><strong>Next chapter:</strong> who writes the rules, and in which order do they fire? In Chapter 5 we ask a real expert and build an expert system with forward and backward chaining.</div>
</div>
</div>
"""

# ---------------------------------------------------------------------------
# Checkpoints
# ---------------------------------------------------------------------------

CHECK_LOGIC = [
    mcq("Which line is a correct sentence of propositional logic?", ["P ∧ → Q", "¬(P ∨ Q) → R", "P Q ∨", "(P → Q"], 1,
        "The other three break the syntax: two connectives side by side, a connective without a right part, and a bracket that is never closed."),
    mcq("The knowledge base says: “If it rains, the ground is wet” and “The ground is wet”. What follows about rain?", ["It rains", "It does not rain", "Nothing. Both are possible", "The knowledge base is contradictory"], 2,
        "There is a world with a wet ground and no rain, for example after the sprinkler. One counterexample is enough.", "predict"),
    mcq("“Every robot has a battery.” Which translation is correct?", ["∀x Robot(x) ∧ HasBattery(x)", "∃x Robot(x) → HasBattery(x)", "∀x Robot(x) → HasBattery(x)", "∃x Robot(x) ∧ HasBattery(x)"], 2,
        "The first one claims that everything in the world is a robot. After ∀ use →, after ∃ use ∧."),
    mcq("Resolve ¬Rain ∨ Wet with ¬Wet ∨ Cancelled. What is the new clause?", ["¬Rain ∨ Cancelled", "Rain ∨ Cancelled", "Wet", "The empty clause"], 0,
        "Wet and ¬Wet cancel. Everything else stays in the new clause.", "predict"),
    mcq("A resolution proof of α starts by adding ¬α. What does the empty clause tell us?", ["α is unknown", "¬α can not be true together with the knowledge base, so α follows", "The knowledge base has no facts", "α is false"], 1,
        "The empty clause is a contradiction. If the knowledge base itself is consistent, only the assumption ¬α can be the reason."),
    mcq("A procedure derives only true conclusions, but it misses some. It is…", ["complete, but not sound", "sound and complete", "neither sound nor complete", "sound, but not complete"], 3,
        "Sound means no wrong conclusions. Complete means no missing conclusions."),
]

CHECK_PROBABILITY = [
    mcq("A sensor detects 90% of rainy days. It gives a signal. Is the chance of rain 90%?", ["Yes, by definition", "Only if the prior and the false alarms happen to fit", "No, it is always less than 50%", "No, it is always higher"], 1,
        "90% is P(Signal | Rain). P(Rain | Signal) also depends on how common rain is and on the false alarms."),
    mcq("Rain 1%, hits 90%, false alarms 10%. The sensor gives a signal. About how likely is rain?", ["90%", "50%", "8%", "1%"], 2,
        "Of 1000 days, 9 rainy days and 99 dry days give a signal. 9 of 108 is about 8%. Most signals are false alarms.", "predict"),
    mcq("The ground is wet. Then we learn that the sprinkler was on. What happens to P(Rain)?", ["It rises", "It falls", "It stays the same", "It becomes 0"], 1,
        "The sprinkler already explains the water. This is called explaining away. Rain is still possible, so the value is not 0.", "predict"),
    mcq("A yes/no event has three yes/no parents. How many numbers does its table need?", ["3", "4", "8", "15"], 2,
        "One number for each combination of the parents: 2 × 2 × 2 = 8. P(false) is 1 minus that number."),
    mcq("In our network, we know that it rains. Does the rain sensor now change the belief about the wet ground?", ["Yes, always", "Only if the sensor is broken", "Only if the sprinkler is on", "No, they are conditionally independent given rain"], 3,
        "The sensor and the ground are connected only through rain. When rain is known, the sensor adds nothing."),
]

CHECK_FORMS = [
    mcq("A lift controller has 12 yes/no conditions, and you must prove that the door never opens while the lift moves.", ["Semantic net", "Propositional logic", "Bayesian network", "Frames"], 1,
        "A fixed number of yes/no conditions and an exact proof: this is the strength of propositional logic and SAT solvers.", "classify"),
    mcq("A help desk wants to know the most likely reason for “the printer does not print” from a few uncertain signs.", ["Bayesian network", "Ontology", "Propositional logic", "Frames"], 0,
        "Several possible causes and noisy evidence: we need degrees of belief.", "classify"),
    mcq("Five hospitals want to exchange patient records, and “heart attack” must mean the same thing everywhere.", ["Frames", "Bayesian network", "Ontology", "A truth table"], 2,
        "A shared and exact vocabulary is the purpose of an ontology.", "classify"),
    mcq("A shop describes typical phones. Most have one SIM slot, some models are exceptions, and the price is calculated when somebody asks.", ["Bayesian network", "Frames", "Resolution", "Propositional logic"], 1,
        "Defaults, exceptions and an if-needed procedure in a slot: this is what frames are made for.", "classify"),
    mcq("A bird can fly. A penguin is a bird. The frame of the penguin has “can fly: no”. What is the answer for a penguin?", ["Yes, because birds can fly", "Both, so there is a contradiction", "Unknown", "No, because the nearest value wins"], 3,
        "The value in the special frame replaces the inherited default. In plain logic, the two rules would contradict each other.", "predict"),
    mcq("The ontology says: enrolledIn goes from Student to Course. The data says: Bibek enrolledIn AI. What can a reasoner add?", ["Bibek is a Student and AI is a Course", "Nothing, because Bibek has no type", "An error message", "Bibek passed AI"], 0,
        "Domain and range lead to new facts. They do not work like a check of an input form."),
]

FINAL = [
    mcq("What is the main advantage of a knowledge base that is separate from the inference engine?", ["It is always faster", "It needs no facts", "Knowledge can change without changing the program", "It can not contain mistakes"], 2,
        "The engine stays the same. Facts and rules are data that people can read and correct."),
    mcq("P is false and Q is true. Which sentence is false?", ["P → Q", "P ∨ Q", "¬P", "P ↔ Q"], 3,
        "↔ needs the same value on both sides. P → Q is true, because the promise was not tested."),
    mcq("A sentence is true in some worlds and false in others. It is…", ["valid", "satisfiable, but not valid", "unsatisfiable", "not a sentence"], 1,
        "Valid means true in all worlds, unsatisfiable means true in none."),
    mcq("How many rows has the truth table of a sentence with five different letters?", ["10", "25", "32", "64"], 2,
        "Each letter doubles the number of rows: 2 to the power of 5 is 32."),
    mcq("∃y ∀x Helps(x, y) is true. What about ∀x ∃y Helps(x, y)?", ["It is true too", "It is false", "It can be true or false", "It has no truth value"], 0,
        "If everybody helps the same person, then everybody helps somebody. The other direction does not hold.", "predict"),
    mcq("Which clauses do you get from (P ∨ Q) → R?", ["P ∨ Q ∨ R", "¬P ∨ ¬Q ∨ R", "¬P ∨ R and ¬Q ∨ R", "P ∨ R and Q ∨ R"], 2,
        "Remove the arrow: ¬(P ∨ Q) ∨ R. Move ¬ inwards: (¬P ∧ ¬Q) ∨ R. Distribute: (¬P ∨ R) ∧ (¬Q ∨ R)."),
    mcq("The rules do not derive MayStart(Bibek). The system uses the open-world assumption. What is the correct answer?", ["Bibek may start", "It is unknown", "Bibek may not start", "There is an error"], 1,
        "Not proved does not mean false. Only a closed-world system would answer no."),
    mcq("Prior 0.5, hits 0.8, false alarms 0.2. What is the belief after one signal?", ["0.50", "0.64", "0.80", "0.96"], 2,
        "0.8 × 0.5 = 0.40 and 0.2 × 0.5 = 0.10. The result is 0.40 ÷ 0.50 = 0.80.", "predict"),
    mcq("Which drawing can not be a Bayesian network?", ["A → B → C → A", "A → B and A → C", "A → C and B → C", "A, B and C without arrows"], 0,
        "The arrows form a circle. A Bayesian network must be acyclic."),
    mcq("What does an ontology in OWL offer that a simple semantic net does not?", ["Coloured nodes", "A precise meaning, so that a reasoner can infer facts and find contradictions", "Probabilities for each link", "It needs no people to agree on terms"], 1,
        "The links and classes have a definition in logic. People must still agree on the terms, and that is the slow part."),
]


# ---------------------------------------------------------------------------
# Deck
# ---------------------------------------------------------------------------


SECTIONS = [("4.1", "Logic and inference"), ("4.2", "Reasoning under uncertainty"), ("4.3", "Nets, frames and ontologies")]


def build_chapter4_slides():
    s = []

    def add_break(done, **kw):
        s.append(section_break(SECTIONS, done, **kw))

    def add(title, body, notes, demo=""):
        s.append({"title": title, "body": body, "notes": render_notes(notes), "demo": demo})

    def add_algorithm(key, then):
        """The algorithm slide, then its classwork. `then` is the transition of the classwork: it leads on to
        where the lecture continues."""
        title, body, notes, demo = ALGORITHM_SLIDES[key]()
        c_title, c_body, c_notes, solution = CLASSWORK[key]()
        c_notes["transition"] = then
        add(title, body, notes, demo)
        rendered = render_notes(c_notes).replace('<div class="notes-content">', '<div class="notes-content">' + solution_html(solution), 1)
        s.append({"title": c_title, "body": c_body, "notes": rendered, "demo": f"k4-cw-{key}"})

    add("Knowledge Representation and Reasoning", COVER, note(
        "Welcome to Chapter 4. In Chapter 2 we met agents, and in Chapter 3 we gave them search. Both times, somebody had already written the world into the program: the map, the walls, the prices.\n\nNow meet Sherlock AI, our university detective system. A laptop has disappeared from the computer lab. Sherlock AI must store clues, prove what follows from rules, handle uncertainty when cameras fail, and connect university knowledge — and always explain why its conclusions make sense.",
        "A library system knows your name, your books and the rules. Nobody stored the sentence “this student may borrow one more book”. The system works it out.",
        "A detective does not get the solution. The detective gets facts, knows some rules about people, and combines them.",
        "What do you know right now, although nobody ever told you directly?",
        "For example: it is daytime in another classroom too, or my friend is not at home because the friend sits here. We combine facts with general rules all the time.",
        "Knowledge is the same as data. Data becomes knowledge when the system can use it to draw conclusions.",
        "Let's open Sherlock AI's case file first.",
    ))

    add("Opening story • Sherlock AI and the missing laptop", CASE_FILE, note(
        "Imagine we are building an intelligent detective system for NCIT called Sherlock AI. This morning the administrator gives it a case: a laptop disappeared from the computer lab.\n\nRead the seven clues on the slide. Asha entered, Ram entered, the lab locked after 5 PM, only authorized students can access it, Asha has permission, Ram does not, and the security camera stopped working yesterday.\n\nBefore we write any math, let's ask a human question: can Sherlock AI immediately conclude that Asha stole the laptop? No! Entering a laboratory — especially with permission — does not prove theft. To solve this without guessing, Sherlock AI needs four skills: representing knowledge, proving conclusions, reasoning under uncertainty, and organising reusable concepts.",
        "Incident response in software engineering works the exact same way: access logs show who logged in, not who deployed a bug or leaked a key.",
        "A detective collecting witness statements on a whiteboard before deciding who is a suspect.",
        "Can Sherlock AI immediately conclude that Asha stole the laptop? Why or why not?",
        "No. EnteredLab(Asha) and HasAccess(Asha) prove she could enter legally; they do not prove she took the laptop.",
        "Sherlock AI should accuse whoever has the most facts against them. No — an intelligent agent must separate suspicion from proof.",
        "First, let's test Sherlock AI on a small grid of clues where worlds can be ruled out one by one.",
        moves=["Read the 7 clues aloud and let the class vote: did Asha steal it?", "Connect each of the 4 skills at the bottom to one lecture hour."],
    ))

    add("Opening mission • Which square is safe?", sim("k4-yard",
        "<strong>Think of this like Sherlock AI with hidden clues (like Minesweeper):</strong> the robot can't <em>see</em> open drains on a monsoon night — it can only hear water next door. Watch how <strong>clues + rules</strong> shrink 8+ million possible worlds into <strong>Proved Safe (✓)</strong>, <strong>Proved Drain (✕)</strong>, and <strong>Unknown (?)</strong>."), note(
        "It is a monsoon night in the courtyard. Some drain covers are gone, and the light is off. Our robot must bring a parcel to the library. It can not see an open drain, but it can hear the water when a drain beside it is open.\n\nFirst you play without help. The robot stands at A1 and hears nothing. Which squares are safe, and why? Say the reason, not only the square.\n\nNow I switch on “Show what can be proved”. Green squares are proved safe. Red ones are proved open. A question mark means: the robot does not know. Look at the number of maps. Before the first step there are more than eight million possible courtyards. The silence at A1 already leaves only two million, and every new sound removes more of them. This is what reasoning does: it removes worlds that can not be true.",
        "A network engineer finds a broken cable in the same way. Nobody sees the cable, but each computer that still answers excludes some places.",
        "The game Minesweeper. You never see the mine, but the numbers around it leave only one place for it.",
        "The robot hears water at B2. Is C2 an open drain?",
        "Perhaps. At least one neighbour of B2 is open. It is proved only when all the other neighbours are known to be safe.",
        "A square without proof is dangerous. No: it is unknown. This difference will follow us through the whole chapter.",
        "The robot did not search a map this time. It used knowledge. Here is the plan for the four hours.",
        moves=["Courtyard 1 without help: let the class vote on the first three steps. Ask for a reason each time.", "Switch on “Show what can be proved” and press “One proved step” until the robot hears water for the first time. Point at the squares with a question mark.", "Continue until the first red square. Point at it and read the reason aloud.", "Then press “Robot goes alone”. It arrives after 12 steps and has proved all four open drains.", "Leave Courtyard 2 for later. There the proofs end too early, and we need it in hour 3."],
    ), demo="k4-yard")

    add("Chapter route • Four lecture hours", ROUTE, note(
        "Here is our plan. In the first hour we learn to write knowledge down, and to say exactly what it means. In the second hour we let the machine prove things. In the third hour proofs are not enough, and we need probabilities. In the fourth hour we compare other forms: nets, frames and ontologies.\n\nPlease remember the colours. Green means true or proved. Red means false. Grey means unknown. Many programs, and many people, mix up red and grey.",
        "The same four questions come up when you design a database with business rules: which words, which rules, what is uncertain, and who shares it.",
        "Learning a language: first the grammar, then the meaning, then a discussion, and finally different kinds of texts.",
        "Which hour do you expect to need most as a software engineer?",
        "All answers are fine. Many students say hour 4, because of databases and APIs. Come back to this question at the end.",
        "Logic is only mathematics. It is also inside package managers, compilers and access rules.",
        "First: what is a knowledge base?",
    ))

    add("§4.1 What is a knowledge base? • Tell and ask", KNOWLEDGE, note(
        "A knowledge-based agent has two parts. The knowledge base holds sentences: facts such as “A1 is quiet” and rules such as “the neighbours of a quiet square are safe”. The inference engine combines them. We can do two things with it. We can tell it something new, and we can ask a question.\n\nThe important idea is the separation. The engine does not know anything about drains. If we give it the rules of a library, the same engine works for a library.\n\nLook at the second row of the table. A program that is full of if-statements can not explain itself. A knowledge base can show which facts and rules it used.",
        "Access rules in a cloud system are written as policies, separate from the program. An auditor can read them, and the same engine checks all of them.",
        "A cook and a recipe book. The cook can stay the same when you change the book.",
        "Name one rule of our college that changes nearly every year. Would you write it into the code or into a knowledge base?",
        "Fees, deadlines and the minimum attendance are good examples. Rules that change often belong outside the code.",
        "The engine makes the system correct. It does not: if a fact is wrong, the engine will derive wrong conclusions without any error message.",
        "To tell a machine something, we need a language that can not be misunderstood. Its grammar is called syntax.",
    ))

    add("§4.1.1 Syntax • Simulation 1: build a sentence", sim("k4-parser",
        "The <strong>syntax</strong> decides which rows of symbols are sentences. Write one, look at its tree, and then at its truth table."), note(
        "Propositional logic has letters for simple statements and five connectives: not, and, or, if-then, exactly-when. The syntax is the grammar. It says which rows of symbols are sentences, and how they are built.\n\nLook at the tree. The letters are at the bottom, and every connective joins the parts below it. The computer evaluates it from the bottom to the top, exactly as it does with an arithmetic expression. Not binds strongest, then and, then or, then the arrow, and the double arrow is the weakest.\n\nNow the last example, P and arrow Q. It is not false. It is not a sentence at all, so it has no truth value. This is the difference between syntax and semantics.\n\nOn the right you see the semantics. Each row is one possible world. A sentence that is true in all rows is called valid. If it is true in no row, it is unsatisfiable.",
        "A compiler does the same with your program: first the grammar, and only then the meaning. A missing bracket is a syntax error and has nothing to do with a wrong result.",
        "“Dog the quickly” is not a false statement. It is not a statement.",
        "Is (P → Q) ∧ P ∧ ¬Q true in any world?",
        "No. P → Q together with P needs Q to be true, but the sentence also says ¬Q. The table shows F in all four rows, so it is unsatisfiable. Keep it in mind for resolution.",
        "False and meaningless are the same. A sentence can be false, but a wrong row of symbols is neither true nor false.",
        "The truth table of the arrow looks strange to many people. Let's look at it once more.",
        moves=["Start with P → Q and click the second row. Ask why the tree becomes red at the top.", "Try the second example. It is valid: this is one of De Morgan's laws.", "Write P ∧ Q ∨ R, then P ∧ (Q ∨ R). Compare the trees.", "Last, the broken example. Read the message aloud."],
    ), demo="k4-parser")

    add("§4.1.2 Semantics • The arrow is a promise", SEMANTICS, note(
        "The meaning of a sentence is simply: in which worlds is it true? For not, and, or we have no problem. The arrow needs a story.\n\nI promise you: if it rains, I carry an umbrella. When can you call me a liar? Only on a day on which it rains and I have no umbrella. On a dry day you can not complain, with or without umbrella. So the arrow is false in exactly one case, when the left side is true and the right side is false.\n\nNow we can also see that P arrow Q means the same as not-P or Q. We will need this form soon.",
        "A contract: “If the delivery is late, you get a discount.” If the delivery is on time, the seller keeps the contract in any case.",
        "A police officer who checks “who drinks alcohol must be 18” only looks at people who drink, and at people under 18. All others can not break the rule.",
        "“If 2 + 2 = 5, then Kathmandu is in Europe.” True or false?",
        "True as a logical sentence, because the left side is false. It sounds odd because in daily speech we expect a connection. The logical arrow does not claim one.",
        "P → Q means that P causes Q. The arrow only forbids one combination of truth values.",
        "One sentence is easy. Now we take several sentences together and ask what follows.",
        moves=["Cover the captions of the four pictures and let the class vote: promise kept or broken?", "Ask two students to defend the third picture."],
    ))

    add("Simulation 2 • Possible worlds and entailment", sim("k4-worlds",
        "Every sentence that you <strong>tell</strong> the knowledge base removes worlds. A query <strong>follows</strong> if it is true in all worlds that are left."), note(
        "Here are all possible worlds for three statements: it rains, the ground is wet, the match is cancelled. Three letters, so eight worlds.\n\nEach sentence of the knowledge base removes the worlds that do not fit. With our three sentences only one world is left, and in it the match is cancelled. So the knowledge base entails C. We write it with this sign, the double turnstile.\n\nNow I remove “It rains” and add “The ground is wet”. Does it follow that it rains? Look, there is a world with a wet ground and no rain. One counterexample is enough. This is the most common mistake in reasoning, and we have just seen why it is wrong.\n\nAt last we add all sentences, also “the match is not cancelled”. No world is left. Now every query follows, also the opposite. A knowledge base with a contradiction can prove everything, so it is worth nothing.",
        "A SAT solver checks a chip design like this: it looks for one world in which the safety rule is broken. If there is none, the rule holds.",
        "A quiz show with eight doors. Every hint closes some doors. You know the answer when all open doors show the same thing.",
        "Tell: R → W, W → C and ¬C. What follows about rain?",
        "It does not rain. No match cancelled, so the ground is not wet, so it does not rain. This is modus tollens, two times.",
        "More sentences mean more possible worlds. It is the opposite: knowledge removes possibilities.",
        "Let's write this check as an algorithm, in the form that you need in the exam.",
        moves=["Start: three sentences are on. Ask for C.", "Switch off R, switch on W, ask for R. Point at the counterexample.", "Only R → W, W → C and ¬C: ask for ¬R.", "Switch on all five: contradiction."],
    ), demo="k4-worlds")

    add_algorithm("tt", "Now let's slow down for the single most important lesson of Hour 1: the difference between False and Unknown.")

    add("§4.1.2 True, false and unknown • Open vs closed world", TRUE_FALSE_UNKNOWN, note(
        "Slow down here — this is the most important lesson of the first hour. Suppose Sherlock AI asks: did Ram steal the laptop? The knowledge base has no evidence that Ram stole it. Can we conclude that Ram did NOT steal it?\n\nNo! We have not proved he stole it, and we have not proved he did not. Green means proved true. Red means proved false. Grey means unknown.\n\nIn a Closed World Assumption, anything missing from the database is treated as false — great for a flight schedule. In an Open World Assumption, anything missing stays unknown — essential for detective work, medical allergies, and unsynchronized payment databases.",
        "You check a university portal for a student's fee payment and get no record. Does that prove the student never paid? Not if the bank sync is delayed.",
        "A courtroom verdict: 'not guilty' (not proved) is not the same as proving someone was elsewhere.",
        "Is absence of evidence the same as evidence of absence?",
        "No. Missing proof means Unknown, unless you explicitly adopt the Closed World Assumption.",
        "Unknown means 50-50 probability. No — logic's Unknown just says 'not entailed either way'.",
        "Propositional logic is clear, but how does Sherlock AI handle rules for thousands of students? That takes predicate logic.",
        moves=["Pause for 60 seconds and let students debate: 'Is absence of evidence the same as evidence of absence?'", "Point at the three colours: Green, Red, Grey."],
    ))

    add("§4.1 Predicate logic • Objects, relations and “for all”", PREDICATE, note(
        "Propositional logic sees a sentence as one block. “Asha passed” and “Bibek passed” are two letters that have nothing in common. For a class of 24 students I would write every rule 24 times.\n\nPredicate logic opens the block. It has names for objects, variables, predicates for properties and relations, functions that point to an object, and two quantifiers: for all, and there is.\n\nLook at the table. There is one pattern that you should learn by heart. “Every” goes with the arrow. “Some” goes with and. In the next simulation you will see what happens if you mix them up.",
        "A database query uses the same ideas. A table is a predicate, a row is a fact, and EXISTS in SQL is the second quantifier.",
        "A form with empty fields. The propositional version is a filled form for each person, and the predicate version is the form itself.",
        "How do you write “Every course has a teacher”?",
        "∀x Course(x) → ∃y Teaches(y, x). First for all courses, then there is a person. Each course may have a different one.",
        "A function is the same as a predicate. teacherOf(AI) is a person. Teaches(Bibek, AI) is true or false.",
        "Now let's test the quantifiers on four people.",
    ))

    add("Simulation 3 • Every, some, and the order of words", sim("k4-quantifiers",
        "Four people, six sentences. Change the world with a click and watch which sentences stay true."), note(
        "Dipa is a visitor, not a student. The other three are students, and all passed. So “every student passed” is true. For Dipa the left side of the arrow is false, so the arrow is true. Dipa can not break the rule.\n\nNow the second sentence, with “and” instead of the arrow. It is false, because it also says that Dipa is a student. That is the usual mistake.\n\nThe fourth sentence is the other usual mistake. It wants to say “some student passed”, but it uses the arrow. Make all three students fail: it is still true, because of Dipa, who is not a student.\n\nThen we take two quantifiers. Everybody helps somebody: every row needs one T. There is one person whom everybody helps: one column must be full. The same words in another order, and a different meaning.",
        "“Every request is handled by some server” and “some server handles every request” are two very different systems. The second one has a problem when this server stops.",
        "“Everybody has a mother” is true. “There is somebody who is the mother of everybody” is not.",
        "How many counterexamples do you need to show that a sentence with ∀ is false? How many witnesses for ∃?",
        "One and one. To show the opposite, you must check everybody.",
        "If there are no students, “every student passed” is false. It is true, because nobody breaks the rule. Try it: make all four people visitors.",
        "We can write knowledge now. In the second hour the computer draws conclusions from it.",
        moves=["First sentence: click “Passed” of Bibek. One counterexample, and it is false.", "Sentences 1 and 2 with the start world: ask for the difference before you click.", "Sentence 4: make all three students “not passed”. It is still true.", "Two quantifiers: press “Everybody helps the next person”, then “Everybody helps Dipa”, and compare both sentences."],
    ), demo="k4-quantifiers")

    add("§4.1.3 Inference • From sentences to new sentences", INFERENCE, note(
        "We could always draw the truth table. But with 30 letters it has more than a billion rows. Inference rules are the shortcut. They look only at the form of the sentences.\n\nModus ponens is the one that you use every day: if P then Q, P, so Q. Modus tollens goes backwards: the result is missing, so the condition is missing too. And look at the red line. If the result is there, we know nothing about the condition.\n\nPlease take two words with you. Sound: the procedure never tells a lie. Complete: it never misses anything. We want both. And two signs: the double line is about meaning, the single line is about a derivation. A good procedure makes them the same.",
        "Debugging uses modus tollens: “If the service runs, port 8080 answers. Port 8080 does not answer. So the service does not run.”",
        "A sound witness never lies, and a complete witness tells everything. In court you want both.",
        "A student says: “If I study, I pass. I passed. So I studied.” What do you answer?",
        "It is the red line in the table. The student may have passed for another reason, for example an easy exam.",
        "An inference rule can give a wrong result if the topic is difficult. It can not: the rule is always right, but a premise can be wrong.",
        "Let's put two rules at the door of our lab.",
    ))

    add("Simulation 4 • Who may start the lab?", sim("k4-door",
        "Three students, three rules, one door. Every rule fires with a <strong>substitution</strong> such as {x / Asha}. Watch three different answers: derived, false and unknown."), note(
        "This is the door of the robotics lab, and it is the same example as in your tutorial. The facts are on the left. On the right we have three rules, each written once for all students.\n\nI press “Fire one rule”. Rule 1 finds that Asha passed Programming and is enrolled. It puts Asha in the place of x. This is called a substitution, and finding a fitting one is called unification. A new fact appears, and now rule 2 can use it. One conclusion feeds the next one.\n\nLook at the doors at the end. Asha may start: derived. For Chandra we can prove the opposite, because the office has blocked the access: false. And Bibek? There is no proof for it and no proof against it. The safety form is missing. The correct answer is: unknown.\n\nNow I switch to the closed world. The system says no to Bibek. This is an assumption, not a proof. Both readings are useful, but you have to know which one your program uses.",
        "A train timetable uses the closed world: if a train is not in the list, there is none. A medical record should use the open world: an allergy that is not written down may still exist.",
        "A guest list at a wedding is closed. A list of people who like momo is open.",
        "Which reading do you want for an allergy list in a hospital, and which one for a list of people with a key?",
        "Open world for allergies: not written means ask again. Closed world for keys: not on the list means no access.",
        "The program did not say yes, so the answer is no. “Not derived” and “false” are two different results.",
        "How did the machine find out that x is Asha? This matching is called unification.",
        moves=["Fire the rules one by one, and let the class name x before you press.", "Compare the three doors, then switch between open and closed world.", "Give Bibek the safety form and fire again.", "Give Chandra “passed Programming” and fire: the knowledge base proves both, start and not start. This is a contradiction, and Chapter 5 will deal with it."],
    ), demo="k4-door")

    add_algorithm("unify", "With unification we can write down the whole procedure of the lab door: forward chaining.")
    add_algorithm("fc", "Forward chaining derives everything from the facts. What if Sherlock AI only wants to check one specific question?")

    add("§4.1.3 Backward chaining • Goal-driven reasoning", BACKWARD_CHAINING, note(
        "Forward chaining starts from all facts and fires every rule until nothing new appears. That is great for rule engines and fraud alerts, but wasteful if the administrator only asks one question: 'Can Asha register for the library?'\n\nBackward chaining starts from the goal and asks: what must be true for this to hold? It works backwards through HasIdentity(Asha) and Person(Asha) until it hits the known fact Student(Asha).\n\nCompare the two: forward chaining is data-driven; backward chaining is goal-driven (and it is how Prolog answers queries).",
        "A help-desk diagnostic tool or a Prolog interpreter doesn't compute every fact in the universe — it starts from your query and searches backwards for evidence.",
        "Starting at the destination on a maze and tracing backwards to your starting point.",
        "When would Sherlock AI prefer forward chaining over backward chaining?",
        "When new sensor logs arrive continuously and we want to trigger alerts immediately (forward); when investigating one suspect or answering one user query (backward).",
        "Backward chaining uses different rules from forward chaining. No — it uses the exact same rules, searched in reverse.",
        "Now let's learn a method that proves conclusions using contradiction: resolution.",
    ))

    add("§4.1.3 Clause form • One shape for every sentence", sim("k4-clauses",
        "Resolution reads only <strong>clauses</strong>: letters, with or without ¬, joined by ∨. Every sentence can be rewritten into clauses. Four steps are enough."), note(
        "Resolution is a proof method with only one rule. The price is that all sentences must have the same shape: a list of clauses, and each clause is a long “or”. This form is called conjunctive normal form, CNF.\n\nWe take rule 1 of the lab. First we would remove the double arrows, but there are none. Then we remove the arrow: not (passed and enrolled), or eligible. We move the “not” inwards, and “and” becomes “or”. This is De Morgan. There is nothing to distribute, and we have one clause.\n\nNow the second example. It is the rule of the courtyard: the robot hears water exactly when the left or the right square is open. One sentence becomes three clauses.\n\nFor predicate logic there is one more step in this chain: the quantifiers must go. Variables with “for all” simply stay as variables, and “there is” gets a new name, a so-called Skolem constant or function.",
        "Every SAT solver reads its problems in this form. The standard file format is a plain list of clauses.",
        "Before you add fractions, you bring them to the same denominator. The value stays the same, and the work becomes easy.",
        "How many clauses do we get from ¬(P → Q)?",
        "Two: P and ¬Q. A broken promise means that the condition is true and the result is false.",
        "The new form means something else. Each step keeps the meaning, so the truth table stays the same.",
        "Here are the four steps once more, as an exam algorithm.",
        moves=["Example 1: press “Next step” and ask for each result before you show it.", "Example 2 is the rule of the courtyard. Let students write the three clauses on paper first.", "Let a student type an own sentence."],
    ), demo="k4-clauses")

    add_algorithm("cnf", "All sentences have the same shape now. Let's prove something.")

    add("Simulation 5 • Prove it by contradiction", sim("k4-resolution",
        "Assume the <strong>opposite</strong> of the goal. Then click two clauses with an opposite pair, such as Form and ¬Form: the pair cancels and the rest stays."), note(
        "Here is the trick. I want to prove that Asha is eligible. So I claim the opposite: Asha is not eligible. Then I look for a contradiction. If I find one, my claim was impossible, so Asha is eligible.\n\nThe only rule is this one. Take two clauses, in which one has a letter and the other has the same letter with “not”. Cancel the pair, and write down everything that is left. If nothing is left, we get the empty clause, the little box. That is the contradiction.\n\nNow the third question: may Asha start without the form? We try every pair, and no empty clause appears. So it does not follow. Be careful: this does not prove that Asha may not start.\n\nThe last question is nice. Either the bus or the bicycle, and both are on time. We do not know which one it is, but we can prove that the arrival is on time. The rules at the lab door could not do this, because they need a definite fact to fire.",
        "The programming language Prolog answers questions with resolution. It also starts from the denied question.",
        "Proof by contradiction at home: “Suppose the key is in the bag. I emptied the bag. Nothing fell out. So it is not in the bag.”",
        "Why do we add the opposite of the goal, and not the goal itself?",
        "Adding the goal would assume what we want to show. Adding the opposite tests whether a world without the goal is possible. If it is not, the goal follows.",
        "If there are two opposite pairs, I can cancel both at once. You can not. One step removes one pair. With two pairs, the result is always true and does not help.",
        "Now the proof as the exam wants it: the algorithm and the tree.",
        moves=["“Is Asha eligible?”: let students call the numbers of the two cards.", "“May Asha start?”: groups race for the empty clause. The shortest proof has five steps.", "“Without the form?”: let them try for a minute, then press “Show a proof”.", "“Bus or bicycle?”: ask who is sure that it can be proved before you start."],
    ), demo="k4-resolution")

    add_algorithm("res", "Let's check hour 1 and 2 with six questions.")

    add("Checkpoint 4.1 • Logic and inference", quiz("Answer for yourself first, then compare with your neighbour. The explanation appears after each answer.", CHECK_LOGIC), note(
        "Six questions on the first two hours. Please answer alone first, and then compare with your neighbour. If you have different answers, try to convince each other before you click.\n\nThe second question is the most important one. If it was difficult, we go back to the possible worlds for a minute.",
        "Job interviews for software engineers often contain a question such as number two, hidden in a story about access rights.",
        "Like a fire drill: better to find the weak point now than in the exam.",
        "Which explanation surprised you?",
        "Often question 2 or 6. For question 6, repeat the two words sound and complete with the example of the witness.",
        "The goal is a high score. The goal is to find the point that you can not explain yet.",
        "Back to the courtyard. This time the proofs will not be enough.",
        moves=["Let the class vote with fingers (1 to 4) before each click.", "If more than a third miss question 2, open Simulation 2 again."],
    ), demo="quiz")

    add_break(0,
        can_now=["write facts and rules in propositional and predicate logic", "decide entailment with a truth table of possible worlds", "prove a sentence with forward chaining, unification and resolution"],
        question="What do I believe when nothing can be proved?",
        coming=["why logic alone is not enough", "Bayes' rule", "Bayesian networks and inference by enumeration"],
        link="Logic splits every sentence into proved, disproved and unknown. Probability puts a number on the unknown, so the agent can still choose.",
        check=("In the courtyard, a square is neither proved safe nor proved open. What does logic say, and what does probability add?", "Logic says only “unknown”. Probability says how likely it is to be open, so the robot can pick the least risky square."))

    add("§4.2 When nothing can be proved • Simulation 6", sim("k4-yard-chance",
        "In Courtyard 2 the robot has visited every square that it could prove safe. It still has to reach the library, and the proofs have ended."), note(
        "Here is the second courtyard. The robot has already visited every square that it could prove safe. Next to them are four squares, and logic gives the same answer for all four: unknown. If the robot uses only logic, it stands here all night.\n\nBut are the four squares really equal? Switch the chances off, and vote. Then switch them on again. One square has 20 percent, two have 31, and one has 86 percent.\n\nWhere do these numbers come from? We take all maps that still fit, and give each map a weight. Maps with many open drains are less likely if open drains are rare. Then we add up the weight of the maps in which this square is open.\n\nProbability does not make the square safe. It helps the robot to choose the smallest risk. Sometimes it will still fall in. That was bad luck, not a bad decision. Do you remember this difference from Chapter 2?",
        "A doctor can often not prove a disease from the first signs. The doctor starts with the test or the treatment that has the best expected result.",
        "Crossing a river on stones in the fog: you do not know which stone is loose, but you do not choose blindly.",
        "Why is the square with 86 percent so dangerous?",
        "It is B4. It can explain two sounds at the same time, at A4 and at B3. Otherwise two separate drains would have to be open, and that is less likely.",
        "Unknown means 50 to 50. Unknown only means that there is no proof. The chances can be very different.",
        "So we need a language for degrees of belief. First: why does logic stop here?",
        moves=["Switch “Show the chances” off before the class sees the numbers, and vote. Then switch it on.", "Press “One step by the robot”. It takes D2, hears nothing, and the proofs work again.", "Start again, and move the slider for open drains to 50%. Ask why the numbers move.", "If somebody asks: the robot is allowed to assume that each unknown square is open with 20%, independent of the others."],
    ), demo="k4-yard-chance")

    add("§4.2 Reasoning under uncertainty • Why logic is not enough", UNCERTAINTY, note(
        "Let's try to write a rule: if the page is slow, the database is overloaded. Wrong, it can be the network. So we add the network, and the large picture, and the old laptop. The list never ends.\n\nThere are three reasons. The complete list is too much work. Often nobody knows the exact theory. And even if we know it, we can not measure everything.\n\nProbability puts all of this into one number. Please look at the third row of the table. In logic, a new fact can never remove a conclusion. In probability, new evidence can move a belief up or down. That is how people think as well.",
        "A monitoring system does not say “the disk is broken”. It says “94 percent, please check”.",
        "A weather forecast does not promise anything, and you still take the right jacket.",
        "The forecast says 70 percent rain, and it stays dry. Was the forecast wrong?",
        "Not necessarily. On three of ten such days it stays dry. You can judge a forecast only after many days.",
        "Probability describes a world that is half true. The world is definite. The number describes our knowledge about it.",
        "There is one rule that tells us how evidence changes a belief.",
    ))

    add("§4.2.1 Probabilistic reasoning • Bayes' rule", BAYES, note(
        "We have a rain sensor. The data sheet tells us: when it rains, it signals in 90 percent of the cases. But I stand in front of the sensor, it signals, and I want to know whether it rains. That is the other direction.\n\nBayes' rule turns it round. We need three things. How likely was rain before? This is the prior. How well does rain explain the signal? This is the likelihood. And how often do we get a signal at all, with or without rain?\n\nLet's calculate it together. Rain and signal: 0.9 times 0.2 is 0.18. No rain, but a signal: 0.1 times 0.8 is 0.08. Together 0.26. So 0.18 divided by 0.26, and that is 69 percent. Not 90.",
        "A medical test, a spam filter and a fraud alarm have the same form: a hit rate, a false alarm rate and a base rate.",
        "Nearly every lecturer has a laptop, but not nearly everybody with a laptop is a lecturer.",
        "Which of the three numbers does a data sheet usually not tell you?",
        "The prior. The sensor does not know the climate of your town. You have to bring this number.",
        "P(A | B) and P(B | A) are the same. This mistake is so common that it has a name in court: the prosecutor's fallacy.",
        "Formulas are easy to forget. A picture with 1000 days is not.",
        moves=["Write the four numbers on the board and let students calculate 0.18 and 0.08 themselves.", "Collect guesses before you show the result."],
    ))

    add("Simulation 7 • One thousand days", sim("k4-bayes",
        "Each square is one day. Blue days are rainy, the others are dry. Guess first: after a signal, how likely is rain?"), note(
        "Here are 1000 days. 200 are rainy, 800 are dry. The sensor gives a signal on 180 rainy days, dark blue, and on 80 dry days, orange. These orange days are the false alarms.\n\nNow we keep only the days with a signal. This is what “given the signal” means: all other days are gone. 260 days are left, and on 180 of them it rains. 69 percent.\n\nNow a dry month. Rain is rare, one percent. The sensor is the same. Look: after a signal, the chance of rain is only 8 percent. Nearly all signals are false alarms, because there are so many dry days.\n\nAnd with a second sensor? The belief after the first signal is the new starting point. 69 becomes 95 percent. But only if the two sensors make their mistakes independently. If both are wet from the same broken pipe, the second one tells us nothing new.",
        "Security alarms: real attacks are rare, so even a good detector produces mostly false alarms. Teams then stop reading them.",
        "A fishing net that also catches old shoes. If there are many shoes and few fish, the net is full of shoes.",
        "Which number would you improve first: 90 percent hits, or 10 percent false alarms?",
        "The false alarms. With 1 percent instead of 10, the result rises from 69 to 96 percent. With 100 percent hits it only rises to 71.",
        "A sensor that is 90 percent right gives an answer that is 90 percent sure. It depends on how common the event is.",
        "The same calculation as six steps for the exam.",
        moves=["Collect guesses on the board. Then press “Keep only the days with a signal”.", "Press “dry month”, collect new guesses, filter again: 8 percent.", "Back to the start values: filter, then press “A second sensor also gives a signal”.", "“useless sensor”: the belief stays at 20 percent. Ask why."],
    ), demo="k4-bayes")

    add_algorithm("bayes", "One cause and one sign. Real problems have several causes and several signs.")

    add("§4.2.1.1 Bayesian networks • A drawing with numbers", NETWORK, note(
        "The ground is wet. It can be the rain or the sprinkler. Rain also triggers the sensor. We draw a node for each event and an arrow for each direct influence. Then every node gets a small table.\n\nRain has no arrow coming in, so it needs one number. The wet ground has two parents, so it needs four numbers, one for each combination.\n\nWhy do we do this? Without the drawing we would need one big table with 16 rows, that is 15 free numbers. With the drawing, eight numbers are enough. With 20 events the big table has more than a million. The missing arrows save the work, because each missing arrow says: these two have no direct connection.\n\nAnd a warning: an arrow in this drawing is not yet a proof that one thing causes the other.",
        "Help systems for printers have used such networks: causes such as “cable” or “no paper”, and signs such as “the light blinks”.",
        "A family tree of events. If you know the parents, the grandparents tell you nothing new.",
        "How many numbers do we need if we add “Street is slippery” with one arrow from “Wet ground”?",
        "Two more, so ten: one for wet and one for not wet.",
        "More arrows are always better. Every arrow costs numbers, and you must know or measure them.",
        "Let's ask the network some questions.",
        moves=["Let students draw the network on paper before you show the slide: causes at the top, signs at the bottom.", "Count the numbers together: 1 + 1 + 2 + 4."],
    ))

    add("Simulation 8 • Ask a Bayesian network", sim("k4-network",
        "Click a node to say what you have observed. The other beliefs move, with the arrows and against them."), note(
        "Follow the five buttons from left to right. First we have no evidence, and rain has 20 percent.\n\nThen we look out of the window: the ground is wet. Both causes become more likely. Rain goes from 20 to 46 percent, the sprinkler from 30 to 62. We reason from the effect back to its causes. This is diagnosis.\n\nNow somebody tells us: the sprinkler was on. What happens to the rain? It falls back to 24 percent. Nobody told us anything about the rain. But the water has an explanation now, so we need the rain less. This is called explaining away, and no simple rule of logic can do it.\n\nButton four shows the opposite case. If we know nothing about the ground, the sprinkler does not change the rain at all.\n\nAnd button five: when we already know that it rains, the sensor is not interesting any more for the ground.",
        "The lights in the house are off. You think of a power cut. Then you see that the neighbours have light, and you think of your own fuse.",
        "Two suspects and one broken window. When one confesses, the other one looks less guilty.",
        "Predict before I click: the ground is wet, and the rain sensor gives no signal. What about the sprinkler?",
        "It rises to about 82 percent. Rain becomes unlikely, 9 percent, so something else must explain the water.",
        "Beliefs move only in the direction of the arrows. Evidence also moves them backwards, from an effect to its causes.",
        "How did the network find 46 percent? By enumeration.",
        moves=["Go through the five buttons and let the class predict up, down or same each time.", "Click the nodes yourself: wet ground true, sensor false.", "Select “Wet ground” and set P(wet | no rain, no sprinkler) from 5 to 50 percent. The evidence “wet” becomes almost worthless."],
    ), demo="k4-network")

    add_algorithm("enum", "Five questions on probability.")

    add("Checkpoint 4.2 • How sure are you?", quiz("Five questions. For question 2, count days on paper before you click.", CHECK_PROBABILITY), note(
        "Five questions on probability. Please do question 2 on paper. Imagine 1000 days, as in the simulation. It takes one minute.\n\nFor question 3, think of the two suspects and the broken window.",
        "Doctors and engineers get question 2 wrong very often if they use percentages, and much less often if they count cases.",
        "A thermometer for your understanding, not a mark.",
        "Who had 90 percent for question 2, and who can explain the mistake?",
        "The hit rate was used as the answer. The rare event and the false alarms were forgotten.",
        "Probability is only guessing. The calculation is exact. The uncertainty is in the input numbers.",
        "Logic and probability need sentences or tables. People often prefer to draw.",
        moves=["Question 2: write 10 rainy days and 990 dry days on the board, and let the class fill in the signals."],
    ), demo="quiz")

    add_break(1,
        can_now=["update a belief with Bayes' rule", "read a Bayesian network and its tables", "compute a probability by enumeration"],
        question="Which form of knowledge fits which problem?",
        coming=["semantic nets and frames", "inheritance with exceptions", "ontologies: a shared and exact vocabulary", "a comparison of all forms"],
        link="Logic and probability say how to reason. Nets, frames and ontologies say how to organise the things and words that the reasoning is about.",
        check=("Which part of Bayes' rule is the belief before the evidence?", "The prior, P(cause)."))

    add("§4.3.1 Semantic nets and frames • Things and connections", NETS_FRAMES, note(
        "Here is the same knowledge in two forms. On the left a semantic net: nodes and links with names. You see the connections at once. On the right a frame: everything about one thing in one place, like a form with fields. The fields are called slots.\n\nBoth have the same strong idea: inheritance. We do not store “wheels” for each robot. We store it once, for Robot, and all robots get it. If one kind is different, we write the exception there, and the nearest value wins.\n\nYou know this already. A class in Java or Python is a grandchild of the frame. A slot with a procedure that runs when somebody asks is a method or a property.\n\nThe weak point is the meaning of the links. “Is a” between Robo-1 and Delivery robot means: is a member. Between Delivery robot and Robot it means: is a kind of. In our drawings we use two names for it.",
        "The profile page of a shop product: fixed fields, typical values, and some fields that are calculated.",
        "A net is a map of a city, and a frame is the address card of one house.",
        "Where do you store “robots need electricity”: at Robo-1, at Delivery robot or at Robot?",
        "At Robot, the most general place where it is true. Then it is stored once and inherited by all.",
        "Inheritance in frames is strict, as in logic. It is a default. A more special frame may replace it.",
        "Let's send some questions up this hierarchy.",
    ))

    add("Simulation 9 • Inheritance with exceptions", sim("k4-frames",
        "Ask about a robot. If the answer is not stored there, the search climbs one level and tries again."), note(
        "We ask: what does Cheel-7 move on? A cheel is a kite, the bird, and Cheel-7 is a drone. There is no value at Cheel-7 itself, so the search goes one level up, to Drone. There it finds propellers, and it stops. It never reaches the wheels of Robot. The nearest value wins.\n\nNow I remove this exception. I ask again. The answer is wheels. The system is not broken, and it does not give an error. It uses the default, and for a drone the default is wrong. This is the danger of defaults: a forgotten exception looks like a normal answer.\n\nLook also at the range. This value is not stored anywhere. The slot has a small procedure, and it calculates the range from the battery when somebody asks.\n\nCompare left and right. The path in the net and the path in the frames are the same.",
        "The settings of a program: general settings, then settings of the project, then settings of the user. The nearest one wins.",
        "House rules: the family rule holds unless the grandmother has her own rule.",
        "What is the max load of Robo-1, and what is it after we remove the value at Delivery robot?",
        "20 kg, stored at Delivery robot. After that 10 kg, the default of Robot.",
        "An inherited value is certain. It is only the typical value until somebody writes an exception.",
        "Here is the search of the simulation, written as an algorithm.",
        moves=["Cheel-7, “moves on”: let the class say where the search stops.", "Remove the exception of the drone and ask again: wrong, and no error message.", "Robo-1, “uses the lift”: the search climbs two levels.", "Ask for “range” with both robots."],
    ), demo="k4-frames")

    add_algorithm("inherit", "Nets and frames are easy to draw. What if ten teams must use exactly the same words?")

    add("§4.3.2 Ontologies • A shared and exact vocabulary", ONTOLOGY, note(
        "Two programs want to exchange data about our college. One says student, the other says learner. One thinks that a lab is a room, the other thinks that a lab is a course. An ontology ends this discussion. It defines the words: the classes, the relations between them, and the rules that always hold.\n\nThe data itself has a very simple form: subject, property, object. Asha, enrolledIn, AI. These are triples. On top of them we have languages of growing power: RDF for the triples, RDFS for simple hierarchies, OWL for rich rules, and SPARQL to ask questions.\n\nThe difference from a semantic net is the exact meaning. OWL is based on a kind of logic, so a reasoner can conclude new facts and find contradictions.\n\nOne point confuses many software engineers. Domain and range are not a validation of the input. If I write that the course AI is enrolled in Asha, the reasoner believes me, and concludes that AI is a student.",
        "Web pages can describe a recipe, an event or a product with the shared vocabulary of schema.org, so that search engines understand the page.",
        "A dictionary that all people at the table have signed. After that, nobody can say “I meant something else”.",
        "What must two universities agree on before they can exchange student records?",
        "Words and rules: what counts as a course, how credits are counted, whether a person can be a student twice, and which identifier is used.",
        "An ontology is a database. A database stores rows. An ontology says what the rows mean, and the two are often used together.",
        "Let's switch on a reasoner and make a mistake on purpose.",
    ))

    add("Simulation 10 • A reasoner finds what nobody wrote", sim("k4-ontology",
        "The data has only names and arrows. Switch the reasoner off and on, and then add a mistake."), note(
        "Look at the data. It never says that Asha is a person. I switch the reasoner off and look for every Person: no result. The computer sees only names and arrows.\n\nNow I switch it on. Asha is enrolled in something, so Asha is a student. Every student is a person. So Asha is a person. The reasoner also explains each step.\n\nNext, Bibek also enrols in Data Mining. Now Bibek is a teacher and a student, and the ontology has a word for that: teaching assistant. Nobody entered it.\n\nNow the mistake. Somebody mixed up the order: AI enrolledIn Asha. The reasoner concludes that AI is a student, so a person. But AI is also a course, and nothing can be both. Inconsistent. The mistake was found because of the axiom that keeps persons and courses apart. Without this axiom the reasoner would simply accept that a course is a person.",
        "Medical ontologies are checked by a reasoner before each new version is published, because nobody can check hundreds of thousands of terms by hand.",
        "A careful reader who takes every sentence seriously, also the silly ones.",
        "Which axiom found the mistake, and what would happen without it?",
        "“Nothing is both a Person and a Course”. Without it, AI would quietly be a student and Asha a course.",
        "The reasoner repairs the mistake. It only reports that the sentences can not all be true. A person must decide which one is wrong.",
        "We have seen six forms of knowledge. Which one do we take?",
        moves=["Reasoner off, find every Person. Then on.", "Add “Bibek enrolledIn DataMining” and find every TeachingAssistant.", "Add “AI enrolledIn Asha”. Let the class explain the contradiction before you read it.", "Remove it, and add “RobotLab belongsTo DataMining”: a Lab has exactly one Course."],
    ), demo="k4-ontology")

    add("Compare • Which form fits?", COMPARE, note(
        "This table is the summary of the chapter. Please do not learn it by heart. Learn the three questions: what must I express, which questions will come in, and who maintains it?\n\nRead the column “Weak at”. Every form pays a price. Propositional logic is fast, but it has no objects. Predicate logic can say nearly everything, but a proof search may run for ever. Bayesian networks handle doubt, but somebody has to bring the numbers. Nets are easy to read and easy to misread. Frames love typical cases. Ontologies are exact, but people must agree first, and that takes time.\n\nIn practice you combine them.",
        "A clinic: an ontology for the names of diseases, rules for the dose limits, and probabilities for the diagnosis.",
        "Screwdriver, hammer and saw. Nobody asks which tool is the best one.",
        "Your semester project has rules about deadlines, a list of people and an uncertain bug report. Which forms do you use?",
        "For example predicate logic or simple rules for the deadlines, frames or a database for the people, and probabilities for the cause of the bug.",
        "The most expressive language is the best choice. More expressive often means slower and harder to maintain.",
        "Now you choose: six situations.",
    ))

    add("Checkpoint 4.3 • Choose the representation", quiz("Four situations from practice and two questions on inheritance and ontologies.", CHECK_FORMS), note(
        "Six questions. In the first four you choose the form of knowledge for a real task. Do not look for a key word. Ask yourself: is the knowledge certain, are there typical cases, and who shares it?\n\nWork in pairs. One of you defends the answer, and the other attacks it.",
        "Architecture meetings have exactly this form: a short description, several possible tools, and a reason for the choice.",
        "Choosing clothes: first look at the weather, then at the wardrobe.",
        "Could you defend a second answer for one of the situations?",
        "Yes, often. For the phones, an ontology also works if many shops share the data. A good reason counts more than the label.",
        "There is always exactly one correct form. In the quiz there is a best one. In practice the reason decides.",
        "Where do these ideas run today?",
        moves=["Let two groups argue for different answers in the question about the phones."],
    ), demo="quiz")

    add_break(2,
        can_now=["draw a semantic net and a frame with slots", "resolve inheritance with an exception", "explain what an ontology adds and choose the right form for a task"],
        question="Did Sherlock AI solve the missing laptop case — and where do software engineers use these tools?",
        coming=["Sherlock AI's final verdict on the missing laptop", "traditional AI + modern LLMs in software engineering", "the lab, mixed assessment and review questions"],
        link="All three sections stored knowledge and drew conclusions from it. Now let's bring Sherlock AI back to the missing laptop and see how these tools power modern AI engineering.",
        check=("Match the form to the task: a medical diagnosis from symptoms; package dependencies that must hold exactly; a shared vocabulary for ten hospitals.", "Bayesian network; logic (rules and inference); ontology."),
        next_title="Sherlock AI's verdict, practice and assessment")

    add("Case closed? • Sherlock AI solves the investigation", SHERLOCK_VERDICT, note(
        "Let's return to the missing laptop case from slide 2 and see what Sherlock AI has achieved across all six stages.\n\nIt stored the facts in a Knowledge Base, derived Authorized(Asha) via logical rules, refused to turn a broken camera and midnight entry into false certainty via probability, linked Asha in a Semantic Network, described the missing Dell laptop in a Frame, and grounded everything in a University Ontology.\n\nSo: can Sherlock AI accuse Asha? No! It proved she was authorized to enter — it did not prove she took the laptop. Remember the three lessons: representation is not reasoning, unknown is not false, and an intelligent system must explain why its answers make sense.",
        "Every audit log or incident investigation in software engineering follows this discipline: prove what the logs entail, quantify what is uncertain, and never invent a culprit.",
        "A careful detective closing a case report with 'insufficient evidence for theft, authorization confirmed'.",
        "Which of the six stages stopped Sherlock AI from falsely accusing Asha?",
        "Both Logical Reasoning (Open World: Authorized does not entail StoleLaptop) and Uncertainty (broken camera means incomplete evidence).",
        "A smart AI should always give a definite suspect. Never — knowing what you do not know is the foundation of trustworthy AI.",
        "Where do you use these exact tools as software engineers — especially alongside modern LLMs?",
    ))

    add("In practice • Systems that you already use", SYSTEMS, note(
        "Let's look at some systems. When you install a package with Conda, the versions and their conditions become clauses, and a SAT solver looks for a combination that fits. That is hour two of this chapter.\n\nA compiler for Haskell finds the types that you did not write. It uses unification, the matching that we saw at the lab door.\n\nA simple spam filter is a Bayesian network with one cause and many effects.\n\nAnd today's language models? They are very good with text, but they can write something wrong in a perfect sentence. That is why many systems connect them to a knowledge base. The model handles the language, and the knowledge base supplies facts that somebody can check.",
        "Ask an assistant that has access to the timetable of the college, and ask the same question without access. Compare the two answers.",
        "The model is a good speaker, and the knowledge base is a careful librarian. Together they answer better than alone.",
        "Where in your own project is knowledge hidden inside the code?",
        "Typical places: limits in if-statements, lists of allowed roles, special cases for one customer.",
        "Language models have made knowledge bases unnecessary. A model gives no proof and no reliable “I do not know”. For rules, money and safety, we still need facts that can be checked.",
        "Now you build one yourself, in the tutorial.",
    ))

    add("What to expect • The lab of Chapter 4", TUTORIAL, note(
        "The Chapter 4 lab takes 75 minutes (25 marks) and offers both a Python notebook and a SWI-Prolog notebook in labs/04_Knowledge_Representation_and_Reasoning/.\n\nWe start with a 10-minute paper warm-up where four students act as rules. Then you implement truth-table entailment, CNF conversion and resolution (or Horn rules in Prolog), and inference by enumeration on a Bayesian network.\n\nEvery check cell runs tests and animates your proof trace or enumeration tree step by step.",
        "Professional teams also test rules on paper with the experts before somebody writes a program.",
        "A rehearsal without costumes, and then the play.",
        "What is the difference between “the program does not derive it” and “it is false”?",
        "Not derived means that there is no proof with these facts. False means that the opposite is proved. Expect this question again in the lab.",
        "There is little code to write, so it is easy. The difficult part is the explanation of the trace and of the assumptions.",
        "Ten questions about the whole chapter.",
        moves=["Show Lab_01_Logic_and_Bayesian_Reasoning.ipynb and the Prolog option for a minute on the projector.", "Point out the Google Colab link on the course website."],
    ))

    add("Chapter assessment • Mixed checkpoint", quiz("Ten questions on the whole chapter. Aim for at least 8 of 10.", FINAL), note(
        "Ten questions on all four hours. Take about twelve minutes. Use paper for the clauses in question 6 and for the calculation in question 8.\n\nIf you have eight or more, you are ready for the tutorial and for Chapter 5. With less, write down the numbers of the questions that you missed, and go back to the simulation of that section.",
        "Teams review their rules before a release, because a wrong rule gives wrong answers without an error message.",
        "The last practice match before the real one.",
        "Which two questions would you use in an exam, and why?",
        "Good answers name questions that need a reason, such as 5, 6 or 7, and not only a definition.",
        "If the score is good, I can skip the tutorial. Recognising an answer is easier than writing a correct rule base.",
        "Review questions and reading for home.",
        moves=["After the test, ask for the two questions with the most mistakes and solve them on the board."],
    ), demo="quiz")

    add("Review questions and further reading", REVIEW, note(
        "These questions have the style of the exam. For question 6, count builds and not percentages. If you take 1000 builds, 20 have a fault and the test finds 19 of them. Of the 980 good builds, 49 give a false alarm. 19 of 68 is about 28 percent.\n\nThe courtyard in this chapter follows a famous example in the book by Russell and Norvig, the wumpus world. If you liked it, read their version. It goes further than ours.",
        "Keep your answers to questions 3 and 4. You can use the same rules in the expert system of Chapter 5.",
        "A map of the chapter for the evening before the exam.",
        "Which question would you like to solve together now?",
        "Choose question 4 or 6 if nobody answers. Both have a clear result that students can check.",
        "Reading the answers is enough. Write at least the translation and the proof by hand.",
        "In Chapter 5 we ask a real expert, and we see what happens when the rules disagree.",
        moves=["Question 7, a possible answer: causes “database overloaded” and “slow network”, symptoms “page slow” (both causes) and “ping slow” (network only). 1 + 1 + 4 + 2 = 8 numbers."],
    ))
    return s
