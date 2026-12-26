"""An Excel market size model with live formulas, so anyone can change the inputs."""
from __future__ import annotations

from pathlib import Path


def write(path: Path, s: dict, cfg: dict) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    m, sc = cfg["model"], s["score"]
    bold, head, inp = Font(bold=True), PatternFill("solid", fgColor="06324A"), PatternFill("solid", fgColor="FFF1B8")
    wb = Workbook()
    a = wb.active
    a.title = "Inputs"
    rows = [("Wave Check market model", None, None), ("Yellow cells are inputs. The first three are examples, not facts. Replace them with your own.", None, None), (None, None, None),
            ("Share of applicants who need an English test", m["need_a_test"], "Example"), ("Share of those who choose your test", m["choose_us"], "Example"), ("Fee per test, USD", m["fee_usd"], "Example"),
            (None, None, None), ("Next-year change", "Low", "High"),
            ("Country passed both checks", sc["passed"]["low"], sc["passed"]["high"]), ("Country failed a check", sc["failed"]["low"], sc["failed"]["high"]),
            ("Low and high are the middle half of what happened to 77 past cases.".replace("77", str(sc["passed"]["cases"] + sc["failed"]["cases"])), None, None)]
    for r in rows:
        a.append(r)
    a["A1"].font = Font(bold=True, size=15)
    for c in ("A8", "B8", "C8"):
        a[c].font = bold
    for c in ("B4", "B5", "B6", "B9", "C9", "B10", "C10"):
        a[c].fill = inp
        a[c].number_format = "#,##0" if c == "B6" else "0%"
    a.column_dimensions["A"].width = 62
    b = wb.create_sheet("Markets")
    b.append(["Country", "UK applications, year to Sep 2026", "Change in a year", "Visa share", "Passed both checks", "Next year, low", "Next year, high", "Tests sold, low", "Tests sold, high", "Sales USD, low", "Sales USD, high"])
    for i, r in enumerate(s["now"], 2):
        b.append([r["country"], r["applications"], r["change"], r["visa_share"], "Yes" if r["passed"] else "No",
                  f'=ROUND(B{i}*(1+IF(E{i}="Yes",Inputs!$B$9,Inputs!$B$10)),0)', f'=ROUND(B{i}*(1+IF(E{i}="Yes",Inputs!$C$9,Inputs!$C$10)),0)',
                  f"=ROUND(F{i}*Inputs!$B$4*Inputs!$B$5,0)", f"=ROUND(G{i}*Inputs!$B$4*Inputs!$B$5,0)", f"=H{i}*Inputs!$B$6", f"=I{i}*Inputs!$B$6"])
    n = len(s["now"]) + 1
    b.append(["Total", *[f"=SUM({get_column_letter(c)}2:{get_column_letter(c)}{n})" if c in (2, 6, 7, 8, 9, 10, 11) else None for c in range(2, 12)]])
    for c in b[1]:
        c.font, c.fill, c.alignment = Font(bold=True, color="FFFFFF"), head, Alignment(wrap_text=True, vertical="center")
    for c in b[n + 1]:
        c.font = bold
    for row in b.iter_rows(min_row=2, max_row=n + 1):
        for c in row[1:]:
            c.number_format = "0%" if c.column in (3, 4) else "#,##0"
    b.column_dimensions["A"].width = 20
    for c in range(2, 12):
        b.column_dimensions[get_column_letter(c)].width = 15
    b.freeze_panes = "B2"
    c = wb.create_sheet("Sources")
    for r in (["What", "Where"], ["UK applications and grants", "Home Office, Immigration System Statistics, year ending September 2026, Edu_D01 and Edu_D02"],
              ["Note", "2026 figures are provisional. Main applicants applying from outside the UK."], ["Next-year range", "Middle half of the changes that followed 2023, 2024 and 2025. A planning range, not a forecast."]):
        c.append(r)
    c.column_dimensions["A"].width, c.column_dimensions["B"].width = 30, 100
    wb.save(path)
