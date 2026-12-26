import csv
import gzip

import pytest

from hotair import answers

COLS = [c + p for c, _ in answers.SKILLS.values() for p in answers.PARTS.values()]


def survey(path, *people):
    head = ["Country", "Employment", "LearnAIHow", "CodeMain", *COLS]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, head, restval="NA")
        w.writeheader()
        w.writerows(people)
    return path


def test_survey_becomes_short_rows(tmp_path):
    f = survey(tmp_path / "s.csv",
               {"Country": "India", "Employment": "Student", "AIOrchHaveWorkedWith": "LangChain;CrewAI", "AIOrchWantToUseNext6Months": "LangChain", "AIOrchAdmired": "LangChain", "CodeMain": "I create code occasionally"},
               {"Country": "France", "LearnAIHow": "Books;Online Courses or Certification (all)", "AIOrchWantToUseNext6Months": "DSPy", "CodeMain": "I create code as a primary part of my job"})
    assert answers.prepare(f, tmp_path, .8) == 2
    a, b = answers.load(tmp_path / "answers.csv.gz")
    assert (a["india"], a["students"], a["sometimes"], a["agents_used"], a["agents_want"], a["agents_kept"]) == (1, 1, 1, 2, 1, 1)
    assert (b["india"], b["course"], b["sometimes"], b["agents_used"], b["agents_want"]) == (0, 1, 0, 0, 1)
    tools = {(t["skill"], t["tool"]): t for t in csv.DictReader((tmp_path / "tools.csv").open(encoding="utf-8"))}
    assert tools["agents", "DSPy"]["first_timers_who_want_it"] == "1"
    assert tools["agents", "LangChain"]["first_timers_who_want_it"] == "0"


def test_wrong_file_is_refused(tmp_path):
    (tmp_path / "x.csv").write_text("a,b\n1,2\n")
    with pytest.raises(ValueError, match="not the 2026 survey"):
        answers.prepare(tmp_path / "x.csv", tmp_path, .8)


def test_impossible_row_is_refused(tmp_path, person):
    row = person(agents_kept=1)
    with gzip.open(tmp_path / "a.csv.gz", "wt") as f:
        f.write(",".join(answers.HEAD) + "\n" + ",".join(str(row[h]) for h in answers.HEAD) + "\n")
    with pytest.raises(ValueError, match="line 2: agents"):
        answers.load(tmp_path / "a.csv.gz")


def test_missing_file():
    from pathlib import Path
    with pytest.raises(FileNotFoundError):
        answers.load(Path("nope.gz"))


def test_box_tickers(person):
    rows = [person(memory_want=9), person(memory_want=8), person(memory_want=7), person(memory_want=1), person(agents_used=2)]
    assert answers.box_tickers(rows, .8) == [True, True, False, False, False]


def test_real_answers(rows, cfg):
    assert len(rows) == 30903
    assert sum(answers.box_tickers(rows, cfg["box_ticker_share"])) == 493
