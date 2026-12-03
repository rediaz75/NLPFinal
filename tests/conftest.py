"""Shared pytest setup: import path, NLTK data, a static server for site/."""

from __future__ import annotations

import functools
import http.server
import os
import socket
import sys
import threading
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
FIXTURES = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "pipeline"))
if not os.environ.get("NLTK_DATA") and (ROOT / "nltk_data").exists():
    os.environ["NLTK_DATA"] = str(ROOT / "nltk_data")
    import nltk

    nltk.data.path.insert(0, str(ROOT / "nltk_data"))

CHROMIUM = "/opt/pw-browsers/chromium"


@pytest.fixture(scope="session")
def vocab() -> list[str]:
    lines = (ROOT / "pipeline" / "patterns" / "skills.txt").read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip()]


@pytest.fixture(scope="session")
def nlp(vocab):
    import spacy_stage

    return spacy_stage.load_nlp(vocab)


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keep test output short
        pass


@pytest.fixture(scope="session")
def site_url() -> str:
    """Serve site/ like Netlify would (static files only). Override with SITE_URL."""
    if os.environ.get("SITE_URL"):
        yield os.environ["SITE_URL"].rstrip("/")
        return
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    handler = functools.partial(_QuietHandler, directory=str(SITE))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{port}"
    server.shutdown()


@pytest.fixture(scope="session")
def browser_type_launch_args(browser_type_launch_args):
    """Use the pre-installed Chromium when it exists (no `playwright install`)."""
    if Path(CHROMIUM).exists():
        return {**browser_type_launch_args, "executable_path": CHROMIUM}
    return browser_type_launch_args
