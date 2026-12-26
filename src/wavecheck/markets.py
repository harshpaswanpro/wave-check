"""Reads the two official workbooks and the small tables made from them.

Years end in September, so "2026" means October 2025 to September 2026.
"""
from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

UK_HEAD = ["country", "year_ending_september", "applications", "grants"]
CA_HEAD = ["country", "year_ending_september", "permits"]
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
# Canada and the UK spell some countries differently
SAME = {"China, People's Republic of": "China", "Korea, Republic of": "South Korea", "United States of America": "United States", "Hong Kong SAR": "Hong Kong"}


def _uk_sheet(ws) -> dict[tuple[str, int], int]:
    out: dict[tuple[str, int], int] = defaultdict(int)
    for r in ws.iter_rows(min_row=4, values_only=True):
        if not r[1]:
            continue
        year, quarter = int(r[1][:4]), int(r[1][-1])
        out[r[2], year + (quarter == 4)] += int(r[6])
    return out


def _number(x) -> int:
    x = str(x if x is not None else "").replace(",", "").strip()
    return 0 if x in ("", "--") else int(float(x))   # Canada hides 1 to 5 as --


def prepare(uk: Path, canada: Path, data: Path) -> tuple[int, int]:
    """Rebuild data/ from the two downloaded workbooks."""
    from openpyxl import load_workbook
    wb = load_workbook(uk, read_only=True, data_only=True)
    asked, given = _uk_sheet(wb["Data_Edu_D01"]), _uk_sheet(wb["Data_Edu_D02"])
    keys = sorted(k for k in asked.keys() | given.keys() if 2019 <= k[1] <= 2026)
    save(data / "uk_study_visas.csv", UK_HEAD, ([c, y, asked.get((c, y), 0), given.get((c, y), 0)] for c, y in keys))

    rows = [list(r) for r in load_workbook(canada, read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True)]
    year, cols = 0, []
    for j, h in enumerate(rows[4]):
        top = rows[2][j] if j < len(rows[2]) else None
        if j and top and str(top)[:4].isdigit():
            year = int(str(top)[:4])
        if h in MONTHS:
            cols.append((j, year + (MONTHS.index(h) > 8)))
    out: dict[tuple[str, int], int] = defaultdict(int)
    for r in rows[5:]:
        if len(r) > 20 and r[0] and r[1] not in (None, ""):
            name = str(r[0]).strip()
            for j, y in cols:
                if 2019 <= y <= 2026:
                    out[SAME.get(name, name), y] += _number(r[j])
    save(data / "canada_study_permits.csv", CA_HEAD, ([c, y, n] for (c, y), n in sorted(out.items())))
    return len(keys), len(out)


def save(path: Path, head: list[str], rows) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def load(path: Path, head: list[str]) -> dict[str, dict[int, tuple[int, ...]]]:
    """Return {country: {year: numbers}} and stop on anything odd."""
    out: dict[str, dict[int, tuple[int, ...]]] = defaultdict(dict)
    with path.open(encoding="utf-8") as f:
        r = csv.reader(f)
        if next(r, None) != head:
            raise ValueError(f"{path.name}: the columns must be {', '.join(head)}")
        for n, row in enumerate(r, 2):
            try:
                country, year, *nums = row[0], int(row[1]), *map(int, row[2:])
            except (ValueError, IndexError):
                raise ValueError(f"{path.name} line {n}: expected a country and whole numbers") from None
            if len(nums) != len(head) - 2 or min(nums) < 0 or not country:
                raise ValueError(f"{path.name} line {n}: missing or negative number")
            if year in out[country]:
                raise ValueError(f"{path.name} line {n}: {country} {year} appears twice")
            out[country][year] = tuple(nums)
    if not out:
        raise ValueError(f"{path.name}: no rows")
    return dict(out)
