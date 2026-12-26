"""Writes the results, tables, chart, Excel model and pages."""
from __future__ import annotations

import html
import json
from pathlib import Path

import yaml

from . import checks, markets, model

HERE = Path(__file__).parent


def config(root: Path) -> dict:
    cfg = yaml.safe_load((root / "config.yml").read_text(encoding="utf-8"))
    if not (0 <= cfg["max_fall"] < 1 and 0 < cfg["min_visa_share"] <= 1 and cfg["min_applications"] >= 300):
        raise ValueError("config.yml: max_fall and min_visa_share must be between 0 and 1, and min_applications at least 300")
    return cfg


def data(root: Path) -> tuple[dict, dict]:
    return markets.load(root / "data" / "uk_study_visas.csv", markets.UK_HEAD), markets.load(root / "data" / "canada_study_permits.csv", markets.CA_HEAD)


def pct(x: float) -> str:
    return f"{x:+.0%}".replace("-", "\u2212")


def _chart(s: dict, path: Path) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ink, coral, teal = "#06324a", "#e2452a", "#0a8f8f"
    fig, axes = plt.subplots(2, 3, figsize=(11, 6.2), facecolor="#f3fbfb")
    yrs = range(2021, 2027)
    for ax, (c, b) in zip(axes.flat, s["boards"].items(), strict=True):
        v, col = b["applications"], teal if b["change"] >= 0 else coral
        ax.set_facecolor("#f3fbfb")
        ax.fill_between(yrs, v, color=col, alpha=.16, lw=0)
        ax.plot(yrs, v, color=col, lw=2.4)
        ax.plot(2026, v[-1], "o", color=col, ms=8, mec="#f3fbfb", mew=2)
        ax.set_ylim(0, max(v) * 1.12)
        ax.set_xlim(2020.8, 2026.25)
        ax.set_title(f"{c}  {pct(b['change'])}", loc="left", fontsize=13, weight="bold", color=ink)
        ax.set_yticks([0, max(v)], ["0", f"{max(v):,}"], fontsize=9, color="#4b6b7a")
        ax.set_xticks([2021, 2026], ["2021", "2026"], fontsize=9, color="#4b6b7a")
        ax.tick_params(length=0)
        for e in ax.spines.values():
            e.set_visible(False)
    fig.suptitle("Four big waves broke in 2026. Turkey and Vietnam kept rising.", x=.02, ha="left", fontsize=17, weight="bold", color=ink)
    fig.text(.02, .015, "UK study visa applications, years ending September. Each panel has its own scale. Percent: change in the last year. Source: Home Office.", fontsize=9.5, color="#4b6b7a")
    fig.subplots_adjust(left=.065, right=.985, top=.86, bottom=.1, hspace=.38, wspace=.28)
    fig.savefig(path, dpi=130)
    plt.close(fig)


def _tick(ok: bool) -> str:
    return "<b class=y>Pass</b>" if ok else "<b class=x>Fail</b>"


def _evidence(s: dict) -> str:
    e = html.escape
    now = "".join(f"<tr><th scope=row>{e(r['country'])}</th><td>{r['applications']:,}<td>{pct(r['change'])}<td>{pct(r['worst_move'])} {_tick(r['calm'])}<td>{r['visa_share']:.0%} {_tick(r['visas'])}<td>{r['plan_low']:,} to {r['plan_high']:,}</tr>" for r in s["now"])
    past = "".join(f"<tr><th scope=row>{e(r['country'])}</th><td>{r['year']}<td>{pct(r['worst_move'])} {_tick(r['calm'])}<td>{r['visa_share']:.0%} {_tick(r['visas'])}<td>{pct(r['next_change'])}{' <b class=x>big drop</b>' if r['big_drop'] else ''}</tr>" for r in sorted(s["history"], key=lambda r: (-r["year"], r["country"])))
    grid = "".join(f"<tr><th scope=row>{r['min_applications']:,}</th><td>{r['max_fall']:.0%}<td>{r['min_visa_share']:.0%}<td>{r['passed_share']:.0%} of {r['passed_cases']}<td>{r['failed_share']:.0%} of {r['failed_cases']}</tr>" for r in s["grid"])
    year = "".join(f"<tr><th scope=row>{int(y)} to {int(y) + 1}</th><td>{v['passed']['drops']} of {v['passed']['cases']}<td>{v['failed']['drops']} of {v['failed']['cases']}</tr>" for y, v in s["by_year"].items())
    page = (HERE / "evidence.html").read_text(encoding="utf-8")
    for k, v in {"NOW": now, "PAST": past, "GRID": grid, "YEAR": year}.items():
        page = page.replace(f"<!--{k}-->", v)
    return page


def write(root: Path) -> dict:
    cfg = config(root)
    s = checks.study(*data(root), cfg)
    for d in ("outputs", "assets", "docs"):
        (root / d).mkdir(exist_ok=True)
    (root / "outputs" / "summary.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8", newline="\n")
    for name, rows in (("markets_now.csv", s["now"]), ("past_cases.csv", s["history"]), ("other_settings.csv", s["grid"])):
        markets.save(root / "outputs" / name, list(rows[0]), (r.values() for r in rows))
    model.write(root / "outputs" / "market_model.xlsx", s, cfg)
    _chart(s, root / "assets" / "findings.png")
    page = (HERE / "site.html").read_text(encoding="utf-8")
    if page.count("/*DATA*/null") != 1:
        raise ValueError("site.html must hold /*DATA*/null once")
    light = {k: s[k] for k in ("total", "boards", "score", "fastest", "misses")}
    light["steady"] = [{k: r[k] for k in ("country", "applications", "change")} for r in s["now"] if r["passed"]]
    (root / "docs" / "index.html").write_text(page.replace("/*DATA*/null", json.dumps(light, separators=(",", ":"))), encoding="utf-8", newline="\n")
    (root / "docs" / "evidence.html").write_text(_evidence(s), encoding="utf-8", newline="\n")
    return s
