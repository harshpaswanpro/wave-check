"""wavecheck market | list | report | prepare"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from . import checks, markets, report


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    p = argparse.ArgumentParser(prog="wavecheck", description="Which country's students can you count on?")
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("market", help="run the two checks on one country")
    c.add_argument("country")
    c.add_argument("--year", type=int, default=checks.LAST, help="use only what was known by this September")
    sub.add_parser("list", help="every country that passes both checks now")
    sub.add_parser("report", help="write the results, chart, Excel model and pages")
    c = sub.add_parser("prepare", help="rebuild data/ from the two official workbooks")
    c.add_argument("uk", type=Path)
    c.add_argument("canada", type=Path)
    x = p.parse_args(argv)
    try:
        if x.cmd == "prepare":
            logging.info("saved %s UK rows and %s Canada rows", *markets.prepare(x.uk, x.canada, x.root / "data"))
            return 0
        cfg = report.config(x.root)
        if x.cmd == "report":
            s = report.write(x.root)
            logging.info("big drops: %s of %s after a pass, %s of %s after a fail", *(s["score"][a][b] for a in ("passed", "failed") for b in ("drops", "cases")))
            return 0
        uk, canada = report.data(x.root)
        if x.cmd == "list":
            for r in checks.study(uk, canada, cfg)["now"]:
                if r["passed"]:
                    print(f"{r['country']:<16}{r['applications']:>8,}{r['change']:>+7.0%}   plan for {r['plan_low']:,} to {r['plan_high']:,}")
            return 0
        name = next((c for c in uk if c.lower() == x.country.lower()), None)
        if not name:
            raise ValueError(f"no UK data for {x.country}")
        k = checks.check(uk[name], x.year, cfg)
        print(f"{name}, year to September {x.year}: {uk[name][x.year][0]:,} applications")
        print(f"  worst change in two years  {k['worst_move']:+.0%}   {'pass' if k['calm'] else 'FAIL'}")
        print(f"  applicants who got a visa  {k['visa_share']:.0%}   {'pass' if k['visas'] else 'FAIL'}")
        print("  Count on it." if k["passed"] else "  Do not build on this one yet.")
    except (ValueError, FileNotFoundError, KeyError) as err:
        logging.error("%s", err)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
