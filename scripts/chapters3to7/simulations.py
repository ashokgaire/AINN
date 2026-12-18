"""The simulations of Chapters 3 to 7 as small pages, built with the toolkit, the robot and the styles of the Chapter 2 slides.

page("search") returns the HTML. The notebook puts the settings (maps, experiments, or numbers from the student's own
network) into the place of the word CONFIG, see simulation() in common_tools.py.
"""
import base64
import zlib
from pathlib import Path

from chapter2.robot_labs.sim_page import ASSETS, BASE
from chapter2.robot_labs.sim_page import page as chapter2_page

HERE = Path(__file__).resolve().parent
CONFIG = '<script type="application/json" data-config>CONFIG</script>'


def page(name):
    if name == "quiz":
        return chapter2_page("quiz")                 # the same checkpoint as in Chapter 2
    read = lambda path: path.read_text(encoding="utf-8")
    css = BASE + "\n".join([read(ASSETS / "chapter2.css"), read(ASSETS / "labs.css"), read(HERE / "js" / "labs.css"), *(read(path) for path in [HERE / "js" / f"{name}.css"] if path.exists())])
    js = "\n".join([*(read(ASSETS / "js" / f) for f in ("00_common.js", "01_sprites.js")), *(read(HERE / "js" / f) for f in ("guide.js", f"{name}.js"))])
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{name}</title><style>{css}</style></head>
<body><div class="slide-body"><div class="demo c2-sim" data-demo="{name}">{CONFIG}</div></div>
<script>{js}</script>
<script>
const root = document.querySelector("[data-demo]");
window.Ch2Sims["{name}"](root);
const fit = () => {{ try {{ window.frameElement.style.height = Math.ceil(document.body.scrollHeight) + 4 + "px"; }} catch (error) {{ /* the frame keeps its first height */ }} }};
new ResizeObserver(fit).observe(document.body);
fit();
</script></body></html>"""


def packed(name):
    return base64.b64encode(zlib.compress(page(name).encode("utf-8"), 9)).decode()
