"""Stand-alone page for the reinforcement learning playground of Chapter 2.

Writes interactive_slides/rl_waiter_playground.html: one file, no course or lecturer details in it.
The playground itself is scripts/chapter2/js/94_rl_waiter.js with scripts/chapter2/rl.css, as in the slides.
"""
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "chapter2"
OUTPUT = Path(__file__).resolve().parent.parent / "interactive_slides" / "rl_waiter_playground.html"

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Robot waiter playground</title>
<meta name="claude:search" content="Interactive reinforcement learning (Q-learning) playground. A robot waiter carries momo from the kitchen to a table and learns only from points. Floor squares rise as their learned value grows, so the trained robot walks uphill. People change the rewards, spill water, change curiosity and watch the route change. Looks like a small isometric restaurant on a turmeric-yellow page. Also known as a gridworld or FrozenLake demo.">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@700;800&family=Mukta:wght@400;500;700&display=swap">
<style>
:root{color-scheme:light;--ground:#f9bd2c;--ink:#2b1420;--soft:#5a3a1c;--panel:#fff3cf;--rule:#d99a12;--chilli:#c0261c;--on-chilli:#fff;--stage:#ffd468;--deep:#3a1638;--on-deep:#ffe9bd;--deep-soft:#e3bf9b;--got:#00695f;--guess:#5b39c9}
@media(prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--ground:#2a1029;--ink:#ffe9bd;--soft:#d9b48f;--panel:#3d1b3b;--rule:#6b3a63;--chilli:#ff6a4d;--on-chilli:#2a1029;--stage:#3a1838;--deep:#f9bd2c;--on-deep:#2b1420;--deep-soft:#5a3a1c;--got:#5fd6c6;--guess:#ab94ff}}
:root[data-theme=dark]{color-scheme:dark;--ground:#2a1029;--ink:#ffe9bd;--soft:#d9b48f;--panel:#3d1b3b;--rule:#6b3a63;--chilli:#ff6a4d;--on-chilli:#2a1029;--stage:#3a1838;--deep:#f9bd2c;--on-deep:#2b1420;--deep-soft:#5a3a1c;--got:#5fd6c6;--guess:#ab94ff}
*{box-sizing:border-box;min-width:0}
html{scroll-behavior:smooth}
body{margin:0;background:var(--ground);color:var(--ink);font:17px/1.55 Mukta,"Segoe UI",system-ui,sans-serif;overflow-x:clip}
.band{padding:clamp(20px,3vw,40px) max(16px,calc((100vw - 1240px)/2),3vw)}
h1,h2,h3{font-family:"Baloo 2",Mukta,"Segoe UI",system-ui,sans-serif;font-weight:800;line-height:1.08;margin:0;text-wrap:balance}
h1{font-size:clamp(32px,5vw,50px)}h2{font-size:clamp(26px,3.6vw,38px)}h3{font-size:22px}
p{margin:0}.lead{max-width:64ch;margin:6px 0 16px;font-size:18px}
RL_CSS
#play.rl{--rl-ink:var(--ink);--rl-soft:var(--soft);--rl-ground:var(--stage);--rl-panel:var(--panel);--rl-rule:var(--rule);--rl-believe:var(--guess);--rl-got:var(--got);--rl-bad:var(--chilli);--rl-font:Mukta,"Segoe UI",system-ui,sans-serif}
#play .rl-stage{border-radius:18px;min-height:480px}
#play .rl-side{gap:16px}
#play .rl-side h4{font-size:18px}#play button{min-height:44px;font-size:16px}#play .rl-stepper button{width:44px;min-height:44px}#play .rl-presets button{min-height:44px;font-size:15px}
#play .rl-rewards>div,#play .rl-say,#play .rl-count,#play .rl-eps,#play .rl-status{font-size:16px}#play .rl-tip,#play .rl-check{font-size:15px}
#play .rl-check{min-height:44px;bottom:2px}#play .rl-eps input{min-height:44px}
#play .button-primary{background:var(--chilli);border-color:var(--chilli);color:var(--on-chilli)}
#play .rl-status{font-size:18px;min-height:3.2em}
#play button:focus-visible,#play input:focus-visible,.try button:focus-visible{outline:3px solid var(--ink);outline-offset:2px}
@container (max-width:760px){#play .rl-stage{min-height:0}#play .rl-check{bottom:-2px}}
.deep{background:var(--deep);color:var(--on-deep)}
.try{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(20px,3vw,44px);margin-top:20px}
.try article{display:flex;flex-direction:column;gap:8px;align-items:flex-start}.try p{color:var(--deep-soft);flex:1}
.try button{font:700 16px Mukta,system-ui,sans-serif;min-height:44px;padding:8px 18px;border:0;border-radius:10px;background:var(--ground);color:var(--ink);cursor:pointer}
.rule{display:grid;grid-template-columns:1fr 1.15fr;gap:clamp(20px,4vw,56px);align-items:center}
.rule p+p{margin-top:10px}
.sums{display:grid;gap:8px;margin:0}
.sums div{display:grid;grid-template-columns:8.2em minmax(0,1fr) auto;gap:12px;align-items:baseline;background:var(--panel);border-radius:10px;padding:10px 16px}
.sums dt{font-weight:700}.sums dd{margin:0}.sums dd:last-child{font:800 24px "Baloo 2",system-ui,sans-serif}
pre{margin:16px 0 0;overflow-x:auto;background:var(--panel);border-radius:10px;padding:14px 16px;font:15px/1.6 ui-monospace,Menlo,Consolas,monospace}
@media(max-width:820px){.try,.rule{grid-template-columns:minmax(0,1fr)}}
@media(max-width:480px){.sums div{grid-template-columns:minmax(0,1fr) auto}.sums dd:nth-child(2){grid-column:1/-1;grid-row:2}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
</style>
</head>
<body>
<main>
<section class="band">
<h1>Teach a robot waiter</h1>
<p class="lead">Nobody shows this robot the way. It only gets points. The higher a square stands, the more points the robot expects from there, so a trained robot simply walks uphill.</p>
<div id="play" data-autoplay></div>
</section>
<section class="band deep">
<h2>Change the points, change the robot</h2>
<div class="try">
<article><h3>Make every step cost 6</h3><p>Will it hurry? It jumps into the nearest puddle. That loses 16 points, and the walk to the table loses 22. The robot is right. The points are wrong.</p><button type="button" data-try="hurt">Try it</button></article>
<article><h3>Reward only the table</h3><p>Now nothing tells the robot that it is getting closer. With 20% curiosity the first delivery comes at try 118, by luck.</p><button type="button" data-try="sparse">Try it</button></article>
<article><h3>Spill water on its route</h3><p>Let it learn first, then click a square on the route. The robot slips, corrects its guesses, and the hill moves to another way.</p><button type="button" data-try="spill">Try it</button></article>
</div>
</section>
<section class="band rule">
<div>
<h2>It corrects one guess per move</h2>
<p style="margin-top:10px">For every square and every move the robot keeps a guess: how many points will follow? After the move it compares the guess with what it got, and believes half of the surprise.</p>
<p>The rule is called Q-learning. The robot needs no map and no teacher, only points and many tries.</p>
</div>
<div>
<dl class="sums">
<div><dt>Its guess</dt><dd>points it expected</dd><dd>4</dd></div>
<div><dt>What it got</dt><dd>−1 for the step, plus 0.9 × 10 from the next square</dd><dd>8</dd></div>
<div><dt>The surprise</dt><dd>8 − 4</dd><dd>4</dd></div>
<div><dt>Its new guess</dt><dd>4 + half of the surprise</dd><dd>6</dd></div>
</dl>
<pre>surprise = reward + 0.9 * Q[new_state].max() - Q[state, action]
Q[state, action] += 0.5 * surprise</pre>
</div>
</section>
</main>
<script>
RL_JS
</script>
<script>
{
const root = document.getElementById("play");
window.Ch2Sims["rl-waiter"](root);
const press = selector => root.querySelector(selector).click();
const pause = () => { const run = root.querySelector('[data-r="run"]'); if (run.textContent === "Pause") run.click(); };
for (const b of document.querySelectorAll("[data-try]")) b.addEventListener("click", () => {
  const kind = b.dataset.try;
  pause();
  if (kind === "spill") {
    press('[data-preset="sensible"]');
    root.rl.train(60);
    const way = root.rl.route().path;
    const canvas = root.querySelector("canvas");
    root.rl.toggle(way[Math.floor(way.length / 2)]);
    canvas.focus({preventScroll: true});
    press('[data-speed="slow"]');
  } else {
    press(`[data-preset="${kind}"]`);
    press('[data-speed="turbo"]');
  }
  press('[data-r="run"]');
  root.scrollIntoView({block: "start"});
});
}
</script>
</body>
</html>
"""


def build():
    css = (ASSETS / "rl.css").read_text(encoding="utf-8").strip()
    js = "\n".join((ASSETS / "js" / name).read_text(encoding="utf-8").strip() for name in ("00_common.js", "94_rl_waiter.js"))
    return PAGE.replace("RL_CSS", css).replace("RL_JS", js)


if __name__ == "__main__":
    OUTPUT.write_text(build(), encoding="utf-8")
    print(f"Created: {OUTPUT} ({OUTPUT.stat().st_size // 1024} KB)")
