"""Publish the student site to its own public GitHub Pages repository.

The Slides repository stays private (it holds lab solutions, scripts and unreleased
chapters). This script copies only what the public pages actually link to, for the
chapters released by MAX_PUBLISHED_CHAPTER in ../.env, into a local clone of the
site repository (SITE_REPO in .env, e.g. ainn-ncit/ainn-ncit.github.io).

    python3 deploy_site.py            # rebuild, copy, show what would change (no commit)
    python3 deploy_site.py --push     # ...then commit and push: the live site updates

The clone lives next to this repository: ../../<repo name>, e.g. NCIT/ainn-ncit.github.io.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

import course_config
import generate_static_site
import lab_setup_cells

COURSE_DIR = Path(__file__).resolve().parent.parent
REPO = course_config.SITE_REPO
SITE_DIR = COURSE_DIR.parent / REPO.split("/")[1]
BRANCH = course_config.SITE_BRANCH

ENTRY_PAGES = ["index.html", "lecture_slides.html", "search.html", "past_papers.html",
               "question_bank.html", "exam_guide.html", "assessments.html", "submit.html"]
ALWAYS = [".nojekyll", "search_index.js"]
KEEP_IN_SITE = {".git", "CNAME"}  # never deleted from the clone
FORBIDDEN = re.compile(r"(^|/)(lab_solutions|review|scripts|archive)/|solution|\.env$|Lecturer_Guide", re.I)


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if value and name in ("href", "src", "data-nb"):
                self.links.append(value)


def local_target(page: Path, link: str) -> Path | None:
    parts = urlsplit(link)
    if parts.scheme or parts.netloc or not parts.path or link.startswith(("#", "mailto:", "javascript:")):
        return None
    base = COURSE_DIR if link == parts.path and page.parent == COURSE_DIR else page.parent
    target = (base / unquote(parts.path)).resolve()
    return target if COURSE_DIR in target.parents and target.is_file() else None


def collect_files() -> list[Path]:
    seen: set[Path] = set()
    queue = [COURSE_DIR / p for p in ENTRY_PAGES if (COURSE_DIR / p).is_file()]
    for extra in ALWAYS:
        seen.add(COURSE_DIR / extra)
    seen.update((COURSE_DIR / "assets").glob("*"))
    while queue:
        page = queue.pop()
        if page in seen and page.suffix != ".html":
            continue
        if page in seen:
            continue
        seen.add(page)
        if page.suffix != ".html":
            continue
        parser = LinkParser()
        parser.feed(page.read_text(encoding="utf-8"))
        for link in parser.links:
            # data-nb notebook paths are relative to the site root
            target = local_target(page, link) or local_target(COURSE_DIR / "index.html", link)
            if target and target not in seen:
                queue.append(target)
    # files that the notebooks' setup cells download from the site
    import json
    site = lab_setup_cells.site_url()
    for nb in [p for p in seen if p.suffix == ".ipynb"]:
        for cell in json.loads(nb.read_text(encoding="utf-8"))["cells"]:
            if lab_setup_cells.TAG in cell.get("metadata", {}).get("tags", []):
                for url in re.findall(r'"(https?://[^"]+)"', "".join(cell["source"])):
                    if url.startswith(site):
                        seen.add(COURSE_DIR / url[len(site):])
    return sorted(p for p in seen if p.is_file())


def check(files: list[Path]) -> None:
    rels = [p.relative_to(COURSE_DIR).as_posix() for p in files]
    bad = [r for r in rels if FORBIDDEN.search(r)]
    max_ch = course_config.MAX_PUBLISHED_CHAPTER
    for r in rels:
        m = re.search(r"(?:chapter_|labs/|lectures/)0?(\d)", r)
        if m and int(m.group(1)) > max_ch:
            bad.append(r)
    if bad:
        sys.exit("Refusing to publish files that must stay private or unreleased:\n  " + "\n  ".join(bad))


def run(*cmd: str, cwd: Path = SITE_DIR) -> str:
    return subprocess.run(cmd, cwd=cwd, check=True, text=True, capture_output=True).stdout


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--push", action="store_true", help="commit and push to GitHub (updates the live site)")
    args = ap.parse_args()

    generate_static_site.main()
    files = collect_files()
    check(files)

    if not (SITE_DIR / ".git").is_dir():
        url = f"git@github.com:{REPO}.git"
        print(f"Cloning {url} into {SITE_DIR} ...")
        subprocess.run(["git", "clone", url, str(SITE_DIR)], check=True)

    for item in SITE_DIR.iterdir():
        if item.name not in KEEP_IN_SITE:
            shutil.rmtree(item) if item.is_dir() else item.unlink()
    for src in files:
        dest = SITE_DIR / src.relative_to(COURSE_DIR)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    (SITE_DIR / "README.md").write_text(
        "# CMP 342 · Artificial Intelligence & Neural Network (NCIT)\n\n"
        f"Course website: https://{REPO.split('/')[1]}/\n\n"
        "Generated from the private course repository by `scripts/deploy_site.py`. "
        "Do not edit files here by hand; they are replaced on every deploy.\n",
        encoding="utf-8",
    )

    run("git", "add", "-A")
    status = run("git", "status", "--short")
    size = sum(p.stat().st_size for p in files) / 1e6
    print(f"\n{len(files)} files ({size:.1f} MB), Chapters 0–{course_config.MAX_PUBLISHED_CHAPTER}, in {SITE_DIR}")
    if not status.strip():
        print("Nothing changed since the last deploy.")
        return
    print(f"{len(status.splitlines())} changed files:\n" + "\n".join(status.splitlines()[:40]))
    if not args.push:
        print("\nPreview only. Run with --push to publish.")
        return
    run("git", "commit", "-m", f"Publish course site (Chapters 0–{course_config.MAX_PUBLISHED_CHAPTER})")
    subprocess.run(["git", "push", "origin", f"HEAD:{BRANCH}"], cwd=SITE_DIR, check=True)
    print(f"\nPushed. The site updates in about a minute: https://{REPO.split('/')[1]}/")


if __name__ == "__main__":
    main()
