"""Course-wide build settings, read from the .env file at the repository root.

MAX_PUBLISHED_CHAPTER is the last chapter students can see on the public site.
Chapters are released one at a time as they are taught: with
MAX_PUBLISHED_CHAPTER=4 the hub, slides list, labs, question bank, past papers,
exam guide, assessments and search show Chapters 0 (course orientation) to 4.

A value set in the shell wins over .env, e.g.
    MAX_PUBLISHED_CHAPTER=5 python3 generate_static_site.py
"""

from __future__ import annotations

import os
from pathlib import Path

COURSE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = COURSE_DIR / ".env"
LAST_CHAPTER = 7  # chapters in the course: 0 (orientation) to 7


def read_env_file(path: Path = ENV_FILE) -> dict[str, str]:
    """Parse simple KEY=VALUE lines; '#' starts a comment; quotes around values are dropped."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip().removeprefix("export ").strip()
        value = value.split(" #", 1)[0].strip().strip("'\"")
        values[key] = value
    return values


def setting(name: str, default: str | None = None) -> str | None:
    return os.environ.get(name) or read_env_file().get(name) or default


def max_published_chapter() -> int:
    raw = setting("MAX_PUBLISHED_CHAPTER")
    if raw is None:
        raise SystemExit(
            f"MAX_PUBLISHED_CHAPTER is not set. Add a line such as MAX_PUBLISHED_CHAPTER=3 to {ENV_FILE}"
        )
    try:
        value = int(raw)
    except ValueError:
        raise SystemExit(f"MAX_PUBLISHED_CHAPTER must be a whole number 0–{LAST_CHAPTER}, got {raw!r}") from None
    if not 0 <= value <= LAST_CHAPTER:
        raise SystemExit(f"MAX_PUBLISHED_CHAPTER must be between 0 and {LAST_CHAPTER}, got {value}")
    return value


MAX_PUBLISHED_CHAPTER = max_published_chapter()

# Google Form prefill template from scripts/submission_form.gs; empty = no Submit buttons.
SUBMISSION_FORM_PREFILL = setting("SUBMISSION_FORM_PREFILL", "") or ""

# Public GitHub repository and branch that serve the site (GitHub Pages); the "Open in Colab" buttons
# open notebooks from it. The branch may live in this same repository, e.g. SITE_BRANCH=ainn-release.
SITE_REPO = setting("SITE_REPO", "ainn-ncit/ainn-ncit.github.io") or "ainn-ncit/ainn-ncit.github.io"
SITE_BRANCH = setting("SITE_BRANCH", "main") or "main"


def site_url() -> str:
    """Address GitHub Pages serves SITE_REPO at: a user/org site or a project site."""
    owner, repo = SITE_REPO.split("/")
    return f"https://{repo}/" if repo.lower() == f"{owner.lower()}.github.io" else f"https://{owner}.github.io/{repo}/"
