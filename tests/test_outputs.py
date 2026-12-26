import json
import re
import shutil

import pytest
from conftest import ROOT
from openpyxl import load_workbook

from wavecheck import report
from wavecheck.__main__ import main


@pytest.fixture(scope="module")
def built(tmp_path_factory):
    d = tmp_path_factory.mktemp("w")
    shutil.copytree(ROOT / "data", d / "data")
    shutil.copy(ROOT / "config.yml", d)
    assert main(["--root", str(d), "report"]) == 0
    return d


def test_model_formulas_give_the_planning_range(built, full, cfg):
    wb = load_workbook(built / "outputs" / "market_model.xlsx")
    ws, a = wb["Markets"], wb["Inputs"]
    for i, r in enumerate(full["now"], 2):
        row = 9 if r["passed"] else 10
        assert ws[f"A{i}"].value == r["country"]
        assert "Inputs!$B$9,Inputs!$B$10" in ws[f"F{i}"].value and f"B{i}*" in ws[f"F{i}"].value
        assert round(r["applications"] * (1 + a[f"B{row}"].value)) == r["plan_low"]
        assert round(r["applications"] * (1 + a[f"C{row}"].value)) == r["plan_high"]
    n = len(full["now"]) + 1
    assert ws[f"K{n + 1}"].value == f"=SUM(K2:K{n})"
    assert a["B4"].value == cfg["model"]["need_a_test"]


def test_pages_hold_the_data_and_are_current(built):
    for f in ("index.html", "evidence.html"):
        new = (built / "docs" / f).read_text(encoding="utf-8")
        assert new == (ROOT / "docs" / f).read_text(encoding="utf-8")
        assert "<!--" not in new and "/*DATA*/" not in new
    d = json.loads(re.search(r"const D=(\{.*?\});\n", (built / "docs" / "index.html").read_text(encoding="utf-8")).group(1))
    assert len(d["boards"]) == 6


def test_prose_matches_the_results(full):
    b, s = full["boards"], full["score"]
    for f in ("README.md", "memo.md"):
        t = (ROOT / f).read_text(encoding="utf-8")
        for c, x in b.items():
            assert f"{x['applications'][-1]:,}" in t and report.pct(x["change"]) in t, (f, c)
        assert f"{s['passed']['drops']} of {s['passed']['cases']}" in t and f"{s['failed']['drops']} of {s['failed']['cases']}" in t


def test_command_line(capsys):
    r = ["--root", str(ROOT)]
    assert main([*r, "market", "turkey"]) == 0
    assert "Count on it" in capsys.readouterr().out
    assert main([*r, "market", "Pakistan", "--year", "2025"]) == 0
    assert "FAIL" in capsys.readouterr().out
    assert main([*r, "list"]) == 0
    assert "Vietnam" in capsys.readouterr().out
    assert main([*r, "market", "Atlantis"]) == 1
