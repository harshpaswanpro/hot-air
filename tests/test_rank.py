import json
from pathlib import Path

import pytest

from hotair import rank

ROOT = Path(__file__).parents[1]


def test_by_hand(person):
    rows = [person(agents_used=1, agents_want=1, agents_kept=1), person(agents_used=1), person(agents_want=2), person(agents_want=1), person(memory_want=1)]
    x = rank.rank(rows, 100)
    a = x["skills"]["agents"]
    assert (a["used"], a["new"], a["kept"], a["keep"], a["stay"]) == (2, 2, 1, .5, 1.0)
    assert x["skills"]["memory"]["keep"] == 0 and x["skills"]["memory"]["hopefuls_per_user"] is None
    assert x["order"][0] == "agents" and a["small"]


def test_empty_crowd():
    with pytest.raises(ValueError, match="no answers"):
        rank.rank([])


def test_same_seed_same_answer(rows):
    assert rank.rank(rows[:3000], 200, 1) == rank.rank(rows[:3000], 200, 1)


@pytest.fixture(scope="module")
def full(rows, cfg):
    return rank.everyone(rows, cfg)


def test_findings(full):
    a = full["crowds"]["all"]
    assert a["people"] == 30410 and a["order"][0] == "agents" and a["skills"]["agents"]["wins"] > .9
    assert max(a["skills"], key=lambda s: a["skills"][s]["hopefuls_per_user"]) == "memory"
    assert a["skills"]["memory"]["keep_range"][1] < a["skills"]["agents"]["keep_range"][0]
    assert full["crowds"]["students"]["order"][0] == "automation"
    assert full["crowds"]["india"]["order"][0] == "agents"
    assert set(full["winner_by_box_ticker_rule"].values()) == {"agents"}


def test_ranges_hold_the_result(full):
    for r in full["crowds"].values():
        assert sum(x["wins"] for x in r["skills"].values()) == pytest.approx(1, abs=.001)
        for x in r["skills"].values():
            assert x["stay_range"][0] <= x["stay"] <= x["stay_range"][1]


def same(a, b, name=""):
    """Counts must match exactly. Sampled numbers may move a little, because numpy versions draw differently."""
    if isinstance(a, dict):
        assert a.keys() == b.keys(), name
        for k in a:
            same(a[k], b[k], f"{name}/{k}")
    elif name.endswith("_range"):
        assert a == pytest.approx(b, rel=.06, abs=.02), name
    elif name.endswith("/wins"):
        assert a == pytest.approx(b, abs=.05), name
    else:
        assert a == b, name


def test_saved_summary_is_current(full):
    s = json.loads((ROOT / "outputs" / "summary.json").read_text(encoding="utf-8"))
    s.pop("first_lesson")
    same(s, json.loads(json.dumps(full)))


def test_sample_size():
    assert rank.per_page(.05, .02) == 2213  # textbook two-rate formula
    with pytest.raises(ValueError):
        rank.per_page(.9, .2)
