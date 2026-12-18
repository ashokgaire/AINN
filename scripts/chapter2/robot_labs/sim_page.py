"""One simulation of the Chapter 2 slides as a small page of its own, so that a notebook can show it.

page(4) returns the HTML of Simulation 4, page("quiz") the checkpoint. packed(4) returns the same page compressed, as the notebooks store it.
The scripts and styles are the ones of the slides, so a simulation is the same in both places.
"""
import base64
import zlib
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent
PARTS = {  # number: (name of the simulation, its scripts, its extra styles)
    1: ("builder", ["10_builder.js"], []),
    2: ("rationality", ["80_xray_core.js", "88_room_engine.js", "93_rationality.js"], ["xray.css"]),
    3: ("classify", ["30_classify.js"], []),
    4: ("five-agents", ["40_architectures.js", "41_lab_guide.js"], ["labs.css"]),
    5: ("learning", ["50_learning.js"], []),
    "quiz": ("quiz", ["70_teaching.js"], []),        # the checkpoint: the notebook puts the questions into the page
}
QUESTIONS = '<script type="application/json" data-quiz>QUESTIONS</script>'
BASE = """
:root{color-scheme:light;--ink:#17263a;--muted:#60748a;--panel:#fff;--line:#d8e2ed;--teal:#087f8c;--gold:#a96a12}
*{box-sizing:border-box}
body{margin:0;background:#f0f7fa;color:#354b61;font:16px/1.5 Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
button,select,input,textarea{font:inherit}button{cursor:pointer}
.slide-body strong{color:#1a2e47}.slide-body table{width:100%;border-collapse:collapse}
.slide-body th,.slide-body td{border:1px solid #d7e1eb;padding:10px;text-align:left;vertical-align:top}.slide-body th{background:#edf4fb;color:#087f8c}.slide-body tr:nth-child(even) td{background:#f7f9fc}
.demo{padding:12px 14px 14px}
.demo button,.demo select{border:1px solid #ccd9e5;background:#fff;color:#324d65;border-radius:8px;padding:9px 12px;box-shadow:0 2px 5px #1c34440a}
.demo button:hover,.demo button.selected{border-color:#65b9b4;color:#087f8c;background:#e8f8f6}
.demo button.button-primary{background:#108d91;color:#fff;border-color:#108d91;font-weight:750}.demo button.button-primary:hover{background:#087d84}
.demo.c2-sim{margin-top:0}
/* a notebook is narrower than a slide, but two columns still fit */
@media(max-width:1000px){.c2-sim .c2-cols-even:has(.c2-table){grid-template-columns:1fr!important}}
@media(min-width:820px){.c2-sim .c2-cols{grid-template-columns:minmax(0,1.08fr) minmax(0,1fr)!important}.c2-sim .c2-cols-even:not(:has(.c2-table)){grid-template-columns:repeat(2,minmax(0,1fr))!important}.c2-sim .c2-cols-3{grid-template-columns:repeat(3,minmax(0,1fr))!important}.lg-steps{grid-template-columns:.8fr 1.08fr 1.1fr 1.55fr!important}}
"""


def page(number):
    name, scripts, styles = PARTS[number]
    read = lambda path: path.read_text(encoding="utf-8")
    css = BASE + "\n".join(read(ASSETS / f) for f in ["chapter2.css", *styles])
    js = "\n".join(read(ASSETS / "js" / f) for f in ["00_common.js", "01_sprites.js", *scripts])
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Simulation {number}</title><style>{css}</style></head>
<body><div class="slide-body"><div class="demo c2-sim" data-demo="{name}">{QUESTIONS if number == "quiz" else ""}</div></div>
<script>{js}</script>
<script>
const root = document.querySelector("[data-demo]");
window.Ch2Sims["{name}"](root);
const fit = () => {{ try {{ window.frameElement.style.height = Math.ceil(document.body.scrollHeight) + 4 + "px"; }} catch (error) {{ /* the frame keeps its first height */ }} }};
new ResizeObserver(fit).observe(document.body);
fit();
</script></body></html>"""


def packed(number):
    return base64.b64encode(zlib.compress(page(number).encode("utf-8"), 9)).decode()
