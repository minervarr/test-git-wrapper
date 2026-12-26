"""Shared test helpers."""

from __future__ import annotations

import os
import sys
from pathlib import Path

# The build tooling lives in this repository (test_GitWrapper/scripts); the program it builds is in
# the sibling repository src_GitWrapper (override with GW_SRC_DIR).
SRC_DIR = Path(os.environ.get("GW_SRC_DIR", Path(__file__).resolve().parents[2] / "src_GitWrapper"))
SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
for _p in (SCRIPTS_DIR / "src", SCRIPTS_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))


class ScriptedReader:
    """A ``reader`` that hands out pre-set answers and records the prompts.

    The package's prompt helpers all take an injectable reader precisely so the
    interactive paths can be tested without a terminal.
    """

    def __init__(self, *answers: str) -> None:
        self.answers = list(answers)
        self.prompts: list[str] = []

    def __call__(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self.answers:
            raise AssertionError(f"unexpected extra prompt: {prompt!r}")
        return self.answers.pop(0)
