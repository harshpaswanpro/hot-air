from pathlib import Path

import pytest

from hotair import poll
from hotair.__main__ import main

ROOT = Path(__file__).parents[1]


def save(p, text):
    p.write_text("person,skill,used,want_next\n" + text, encoding="utf-8")
    return p


def test_poll(tmp_path, cfg):
    r = poll.run(save(tmp_path / "p.csv", "a,Agents,yes,yes\nb,Agents,no,yes\nb,Memory,1,0\nc,Memory,,Y\n"), cfg)
    assert r["people"] == 3 and r["order"] == ["Agents", "Memory"]
    assert r["skills"]["Agents"]["stay"] == 1 and r["skills"]["Memory"]["stay"] == 0


@pytest.mark.parametrize("text,why", [("a,X,maybe,no\n", "line 2: write yes or no"), ("a,X,1,1\na,X,1,1\n", "already answered"), (",X,1,1\n", "empty"), ("", "no answers")])
def test_bad_polls(tmp_path, text, why):
    with pytest.raises(ValueError, match=why):
        poll.load(save(tmp_path / "p.csv", text))


def test_missing_column(tmp_path):
    (tmp_path / "p.csv").write_text("person,skill\n")
    with pytest.raises(ValueError, match="column missing: used, want_next"):
        poll.load(tmp_path / "p.csv")


def test_commands(capsys):
    assert main(["--root", str(ROOT), "poll", str(ROOT / "data" / "sample_poll.csv")]) == 0
    assert main(["--root", str(ROOT), "rank", "--who", "students"]) == 0
    out = capsys.readouterr().out
    assert out.count("Likely stayers") == 2 and out.index("Workflow automation") < out.index("AI agents")
    assert main(["--root", str(ROOT), "poll", "nope.csv"]) == 1
