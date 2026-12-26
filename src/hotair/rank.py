"""The ranking: first-timers who want a skill, times the share of past users who want to carry on."""
from __future__ import annotations

import math
from statistics import NormalDist

import numpy as np

from .answers import CROWDS, SKILLS, box_tickers


def _bits(rows: list[dict[str, int]], skills) -> np.ndarray:
    """people x skills x (used, first-timer, kept)"""
    a = np.array([[[x[f"{s}_used"] > 0, x[f"{s}_want"] > 0 and not x[f"{s}_used"], x[f"{s}_kept"] > 0] for s in skills] for x in rows])
    return a.astype(float)


def rank(rows: list[dict[str, int]], resamples: int = 2000, seed: int = 7, skills=tuple(SKILLS), small: int = 100) -> dict:
    if not rows:
        raise ValueError("no answers in this crowd")
    b, n = _bits(rows, skills), len(rows)
    used, new, kept = b.sum(0).T
    keep = np.divide(kept, used, out=np.zeros_like(kept), where=used > 0)
    # people with the same answers are drawn together, which is the same draw and far faster
    kinds, count = np.unique(b.reshape(n, -1), axis=0, return_counts=True)
    draw = np.random.default_rng(seed).multinomial(n, count / n, size=resamples).astype(float)
    t = (draw @ kinds).reshape(resamples, len(skills), 3)
    k2 = np.divide(t[..., 2], t[..., 0], out=np.zeros(t.shape[:2]), where=t[..., 0] > 0)
    s2 = t[..., 1] * k2
    wins = np.bincount(s2.argmax(1), minlength=len(skills)) / resamples
    q = lambda a: np.percentile(a, [2.5, 97.5], axis=0).T  # noqa: E731
    kr, sr = q(k2), q(s2)
    out = {}
    for i, s in enumerate(skills):
        out[s] = {"used": int(used[i]), "new": int(new[i]), "kept": int(kept[i]), "keep": round(float(keep[i]), 4),
                  "keep_range": [round(float(v), 4) for v in kr[i]], "stay": round(float(new[i] * keep[i]), 1),
                  "stay_range": [round(float(v), 1) for v in sr[i]], "wins": round(float(wins[i]), 4),
                  "hopefuls_per_user": round(float(new[i] / used[i]), 3) if used[i] else None, "small": bool(used[i] < small)}
    order = sorted(skills, key=lambda s: -out[s]["stay"])
    return {"people": n, "order": order, "skills": out}


def everyone(rows: list[dict[str, int]], cfg: dict) -> dict:
    bad = box_tickers(rows, cfg["box_ticker_share"])
    good = [x for x, b in zip(rows, bad, strict=True) if not b]
    go = lambda r: rank(r, cfg["resamples"], cfg["seed"], small=cfg["small_crowd"])  # noqa: E731
    crowds = {c: go([x for x in good if c == "all" or x[c]]) for c in CROWDS}
    a, b = (crowds["all"]["skills"][s] for s in crowds["all"]["order"][:2])
    strict = {f"{t:.0%}": rank([x for x, k in zip(rows, box_tickers(rows, t), strict=True) if not k], 200, cfg["seed"])["order"][0] for t in (0.5, 0.8, 1.0)}
    return {"answers": len(rows), "box_tickers": sum(bad), "crowds": crowds, "with_box_tickers": go(rows),
            "tipping_point": round(b["stay"] / a["new"], 4), "winner_by_box_ticker_rule": strict,
            "test_people_per_page": per_page(**cfg["test"])}


def per_page(baseline: float, lift: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Visitors each sign-up page needs, for a two-sided test of two rates."""
    if not (0 < baseline < 1 and 0 < lift < 1 - baseline):
        raise ValueError("baseline and lift must leave both rates between 0 and 1")
    z = NormalDist().inv_cdf
    a, b = baseline, baseline + lift
    m = (a + b) / 2
    top = z(1 - alpha / 2) * math.sqrt(2 * m * (1 - m)) + z(power) * math.sqrt(a * (1 - a) + b * (1 - b))
    return math.ceil((top / lift) ** 2)
