"""Turns the survey into one short row per person, and loads it back with checks."""
from __future__ import annotations

import csv
import gzip
import logging
from collections import defaultdict
from pathlib import Path

log = logging.getLogger(__name__)
SKILLS = {  # short code: (survey columns, plain name)
    "agents": ("AIOrch", "AI agents"),
    "automation": ("AIAutomate", "Workflow automation"),
    "coding": ("AICodeAgent", "Coding assistants"),
    "evals": ("AIObs", "Testing AI"),
    "memory": ("AIMem", "AI memory"),
    "nocode": ("AINoCode", "No-code builders"),
}
NAMES = {k: v[1] for k, v in SKILLS.items()}
CROWDS = {"all": "Everyone", "india": "India", "students": "Students", "course": "Course takers", "sometimes": "People who code now and then"}
PARTS = {"used": "HaveWorkedWith", "want": "WantToUseNext6Months", "kept": "Admired"}
HEAD = ["india", "students", "course", "sometimes"] + [f"{s}_{p}" for s in SKILLS for p in PARTS]


def _items(cell: str) -> list[str]:
    return [] if cell in ("", "NA") else [x.strip() for x in cell.split(";") if x.strip()]


def prepare(survey: Path, out: Path, share: float) -> int:
    """Raw survey (122 MB) to data/answers.csv.gz and data/tools.csv. No free text and no ids are kept."""
    people, tools = [], defaultdict(lambda: [0, 0, 0])
    lists = []
    with survey.open(encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        need = {c + p for c, _ in SKILLS.values() for p in PARTS.values()} | {"Country", "Employment", "LearnAIHow", "CodeMain"}
        if missing := need - set(r.fieldnames or []):
            raise ValueError(f"this is not the 2026 survey file, columns missing: {sorted(missing)[:3]}")
        for x in r:
            code = x["CodeMain"]
            row = [int(x["Country"] == "India"), int(x["Employment"] == "Student"), int("Online Courses" in x["LearnAIHow"]),
                   int(code not in ("", "NA") and "primary" not in code)]
            mine = {s: {p: _items(x[c + col]) for p, col in PARTS.items()} for s, (c, _) in SKILLS.items()}
            people.append(row + [len(mine[s][p]) for s in SKILLS for p in PARTS])
            lists.append(mine)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "answers.csv.gz").open("wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0, filename="") as z:
        z.write("\n".join([",".join(HEAD)] + [",".join(map(str, p)) for p in people]).encode() + b"\n")
    goods = [dict(zip(HEAD, p, strict=True)) for p in people]
    ticked = box_tickers(goods, share)
    for mine, bad in zip(lists, ticked, strict=True):
        if bad:
            continue
        for s, m in mine.items():
            for t in m["used"]:
                tools[s, t][0] += 1
            for t in m["kept"]:
                tools[s, t][2] += 1
            if not m["used"]:
                for t in m["want"]:
                    tools[s, t][1] += 1
    with (out / "tools.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["skill", "tool", "used", "first_timers_who_want_it", "used_and_want_again"])
        w.writerows([s, t, *v] for (s, t), v in sorted(tools.items(), key=lambda i: (list(SKILLS).index(i[0][0]), -i[1][1], i[0][1])))
    return len(people)


def load(path: Path) -> list[dict[str, int]]:
    if not path.exists():
        raise FileNotFoundError(f"{path} not found")
    with gzip.open(path, "rt", encoding="utf-8") as f:
        r = csv.reader(f)
        if next(r, None) != HEAD:
            raise ValueError(f"{path.name}: unexpected columns")
        rows = [dict(zip(HEAD, map(int, x), strict=True)) for x in r]
    if not rows:
        raise ValueError(f"{path.name}: no answers")
    for n, x in enumerate(rows, 2):
        for s in SKILLS:
            if min(x[f"{s}_used"], x[f"{s}_want"], x[f"{s}_kept"]) < 0 or x[f"{s}_kept"] > min(x[f"{s}_used"], x[f"{s}_want"]):
                raise ValueError(f"{path.name} line {n}: {s} says more tools kept than used or wanted")
    log.info("%s answers loaded", f"{len(rows):,}")
    return rows


def box_tickers(rows: list[dict[str, int]], share: float) -> list[bool]:
    """People who ticked nearly every tool in a group, which says nothing about what they want."""
    top = {(s, p): max(x[f"{s}_{p}"] for x in rows) for s in SKILLS for p in ("used", "want")}
    return [any(n > 2 and x[f"{s}_{p}"] >= share * n for (s, p), n in top.items()) for x in rows]
