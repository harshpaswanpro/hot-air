import json
import re
from pathlib import Path

ROOT = Path(__file__).parents[1]


def test_page_carries_the_saved_numbers():
    page = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    d = json.loads(re.search(r"const D=(\{.*\});", page).group(1))
    s = json.loads((ROOT / "outputs" / "summary.json").read_text(encoding="utf-8"))
    assert d["crowds"] == s["crowds"] and d["ticked"] == s["box_tickers"]


def test_evidence_has_every_crowd():
    page = (ROOT / "docs" / "evidence.html").read_text(encoding="utf-8")
    assert page.count("<h2>") == 6 and "<!--" not in page


def test_memo_quotes_the_saved_numbers():
    memo = (ROOT / "memo.md").read_text(encoding="utf-8")
    s = json.loads((ROOT / "outputs" / "summary.json").read_text(encoding="utf-8"))
    a = s["crowds"]["all"]["skills"]
    for want in (f"{a['agents']['new']:,}", f"{a['agents']['keep']:.0%}", f"{a['memory']['keep']:.0%}", f"{s['tipping_point']:.0%}", f"{s['test_people_per_page']:,}", str(s["box_tickers"])):
        assert want in memo, want
