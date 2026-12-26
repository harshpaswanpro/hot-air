"""Writes the results, tables, chart and pages."""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path

import yaml

from . import answers, rank
from .answers import CROWDS, NAMES

COLOUR = {"agents": "#d8342b", "automation": "#e89a0c", "coding": "#0e7c7b", "evals": "#2f6fc4", "memory": "#8a4fb0", "nocode": "#5f8f2f"}
HERE = Path(__file__).parent


def config(root: Path) -> dict:
    cfg = yaml.safe_load((root / "config.yml").read_text(encoding="utf-8"))
    if not 0 < cfg["box_ticker_share"] <= 1 or cfg["resamples"] < 100:
        raise ValueError("config.yml: box_ticker_share must be 0 to 1 and resamples at least 100")
    return cfg


def table(r: dict, names: dict[str, str] | None = None) -> str:
    names = names or {s: s for s in r["skills"]}
    w = max(len(names[s]) for s in r["order"]) + 2
    out = [f"{r['people']:,} people", "", f"{'':<{w}}{'New':>7}{'Stay':>7}{'Likely stayers':>17}{'Comes first':>13}"]
    for s in r["order"]:
        x = r["skills"][s]
        out.append(f"{names[s]:<{w}}{x['new']:>7,}{x['keep']:>7.0%}{x['stay']:>17,.0f}{x['wins']:>13.0%}{'  few past users' if x['small'] else ''}")
    return "\n".join(out)


def _csv(path: Path, head: list[str], rows) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def _chart(s: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    a = s["crowds"]["all"]
    o = a["order"][::-1]
    fig, ax = plt.subplots(figsize=(10, 4.8), facecolor="#fff8ec")
    ax.set_facecolor("#fff8ec")
    for i, k in enumerate(o):
        x = a["skills"][k]
        ax.barh(i, x["new"], .56, color="#ecdfd0")
        ax.barh(i, x["stay"], .56, color=COLOUR[k])
        ax.plot(x["stay_range"], [i, i], color="#2b1733", lw=1.4)
        ax.text(x["new"] + 10, i, f"{x['new']} want to try it, about {x['stay']:.0f} would stay ({x['keep']:.0%})", va="center", fontsize=10.5, color="#2b1733")
    ax.set_yticks(range(len(o)), [NAMES[k] for k in o], fontsize=11.5, color="#2b1733")
    ax.set_xlim(0, 1640)
    ax.xaxis.set_visible(False)
    ax.tick_params(length=0)
    for e in ax.spines.values():
        e.set_visible(False)
    fig.suptitle("AI agents would keep the most first-timers. AI memory is mostly hot air.", x=.02, ha="left", fontsize=15, weight="bold", color="#2b1733")
    fig.text(.02, .025, f"{a['people']:,} answers, Stack Overflow Developer Survey 2026. Pale bar: never used it, want to in 6 months. Line: 95% range.", fontsize=9, color="#6b5a70")
    fig.subplots_adjust(left=.19, right=.985, top=.88, bottom=.1)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def _evidence(s: dict, tools: list[dict]) -> str:
    e = html.escape
    out = []
    for c, r in s["crowds"].items():
        rows = "".join(f"<tr><th scope=row><i style='background:{COLOUR[k]}'></i>{e(NAMES[k])}</th><td>{x['used']:,}<td>{x['new']:,}<td>{x['keep']:.1%} <small>{x['keep_range'][0]:.0%} to {x['keep_range'][1]:.0%}</small>"
                       f"<td>{x['stay']:.0f} <small>{x['stay_range'][0]:.0f} to {x['stay_range'][1]:.0f}</small><td>{x['wins']:.0%}</tr>" for k in r["order"] for x in [r["skills"][k]])
        few = [NAMES[k] for k in r["order"] if r["skills"][k]["small"]]
        note = f"<p class=n>Fewer than 100 past users, so treat as a hint: {e(', '.join(few))}.</p>" if few else ""
        out.append(f"<h2>{e(CROWDS[c])}: {e(NAMES[r['order'][0]])} first</h2><p>{r['people']:,} people</p><div class=t><table><tr><th>Skill<th>Used it<th>First-timers who want it<th>Users who want to carry on<th>Likely stayers<th>Comes first</tr>{rows}</table></div>{note}")
    top = "".join(f"<tr><th scope=row>{e(NAMES[k])}</th><td class=l>" + ", ".join(f"{e(t['tool'])} ({int(t['first_timers_who_want_it']):,})" for t in tools if t["skill"] == k and int(t["first_timers_who_want_it"]) > 0)[:5000] + "</tr>" for k in s["crowds"]["all"]["order"])
    page = (HERE / "evidence.html").read_text(encoding="utf-8")
    return page.replace("<!--TABLES-->", "".join(out)).replace("<!--TOOLS-->", top).replace("<!--DROP-->", f"{s['box_tickers']:,}")


def write(root: Path) -> dict:
    cfg = config(root)
    s = rank.everyone(answers.load(root / "data" / "answers.csv.gz"), cfg)
    with (root / "data" / "tools.csv").open(encoding="utf-8") as f:
        tools = list(csv.DictReader(f))
    s["first_lesson"] = [t["tool"] for t in tools if t["skill"] == s["crowds"]["all"]["order"][0]][:3]
    for d in ("outputs", "assets", "docs"):
        (root / d).mkdir(exist_ok=True)
    (root / "outputs" / "summary.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8", newline="\n")
    _csv(root / "outputs" / "ranking.csv", ["crowd", "people", "place", "skill", "used", "first_timers", "carry_on_share", "carry_on_low", "carry_on_high", "likely_stayers", "stayers_low", "stayers_high", "comes_first_share"],
         ([c, r["people"], i, k, x["used"], x["new"], x["keep"], *x["keep_range"], x["stay"], *x["stay_range"], x["wins"]]
          for c, r in s["crowds"].items() for i, k in enumerate(r["order"], 1) for x in [r["skills"][k]]))
    _chart(s, root / "assets" / "findings.png")
    page = (HERE / "site.html").read_text(encoding="utf-8")
    if page.count("/*DATA*/null") != 1:
        raise ValueError("site.html must hold /*DATA*/null once")
    light = {"answers": s["answers"], "ticked": s["box_tickers"], "crowds": s["crowds"], "raw": s["with_box_tickers"], "tip": s["tipping_point"], "test": s["test_people_per_page"], "tools": s["first_lesson"]}
    (root / "docs" / "index.html").write_text(page.replace("/*DATA*/null", json.dumps(light, separators=(",", ":"))), encoding="utf-8", newline="\n")
    (root / "docs" / "evidence.html").write_text(_evidence(s, tools), encoding="utf-8", newline="\n")
    return s
