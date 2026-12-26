"""hotair rank | poll | report | prepare"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from . import answers, poll, rank, report


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="hotair", description="Which AI skill should a learning company teach next?")
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("rank", help="rank the six skills for one crowd")
    c.add_argument("--who", choices=list(answers.CROWDS), default="all")
    c = sub.add_parser("poll", help="rank skills from your own community poll")
    c.add_argument("file", type=Path, help="CSV with person, skill, used, want_next")
    sub.add_parser("report", help="write the results, chart and pages")
    c = sub.add_parser("prepare", help="rebuild data/ from survey_results_public.csv")
    c.add_argument("survey", type=Path)
    x = p.parse_args(argv)
    try:
        cfg = report.config(x.root)
        if x.cmd == "poll":
            print(report.table(poll.run(x.file, cfg)))
        elif x.cmd == "prepare":
            logging.info("saved %s answers", f"{answers.prepare(x.survey, x.root / 'data', cfg['box_ticker_share']):,}")
        elif x.cmd == "report":
            s = report.write(x.root)
            logging.info("%s box-tickers left out, %s comes first", s["box_tickers"], s["crowds"]["all"]["order"][0])
        else:
            rows = answers.load(x.root / "data" / "answers.csv.gz")
            bad = answers.box_tickers(rows, cfg["box_ticker_share"])
            rows = [r for r, b in zip(rows, bad, strict=True) if not b and (x.who == "all" or r[x.who])]
            print(report.table(rank.rank(rows, cfg["resamples"], cfg["seed"], small=cfg["small_crowd"]), answers.NAMES))
    except (ValueError, FileNotFoundError) as err:
        logging.error("%s", err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
