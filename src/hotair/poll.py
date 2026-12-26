"""Rank skills from your own community poll: one row per person and skill."""
from __future__ import annotations

import csv
from pathlib import Path

from .rank import rank

YES, NO = {"1", "yes", "y", "true"}, {"0", "no", "n", "false", ""}


def _yes(v: str | None, line: int) -> bool:
    v = (v or "").strip().lower()
    if v not in YES | NO:
        raise ValueError(f"line {line}: write yes or no, not {v!r}")
    return v in YES


def load(path: Path) -> tuple[list[dict[str, int]], list[str]]:
    if not path.exists():
        raise FileNotFoundError(f"{path} not found")
    people: dict[str, dict[str, tuple[bool, bool]]] = {}
    skills: list[str] = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        if missing := {"person", "skill", "used", "want_next"} - set(r.fieldnames or []):
            raise ValueError(f"{path.name}: column missing: {', '.join(sorted(missing))}")
        for n, x in enumerate(r, 2):
            who, s = (x["person"] or "").strip(), (x["skill"] or "").strip()
            if not who or not s:
                raise ValueError(f"line {n}: person or skill is empty")
            if s in people.setdefault(who, {}):
                raise ValueError(f"line {n}: {who} already answered about {s}")
            people[who][s] = _yes(x["used"], n), _yes(x["want_next"], n)
            if s not in skills:
                skills.append(s)
    if not people:
        raise ValueError(f"{path.name}: no answers")
    rows = []
    for a in people.values():
        row = {}
        for s in skills:
            used, want = a.get(s, (False, False))
            row |= {f"{s}_used": int(used), f"{s}_want": int(want), f"{s}_kept": int(used and want)}
        rows.append(row)
    return rows, skills


def run(path: Path, cfg: dict) -> dict:
    rows, skills = load(path)
    return rank(rows, cfg["resamples"], cfg["seed"], tuple(skills), cfg["small_crowd"])
