import pytest
from openpyxl import Workbook

from wavecheck import markets


def test_published_totals(raw):
    uk, canada = raw
    # The Home Office pivot table gives these four quarters for Q4 2025 to Q3 2026
    assert sum(m.get(2026, (0, 0))[0] for m in uk.values()) == 48422 + 29245 + 40032 + 223823
    assert sum(m.get(2026, (0, 0))[1] for m in uk.values()) == 34743 + 31772 + 29266 + 215564
    assert canada["Total unique persons"][2026][0] > 300_000


def test_years_end_in_september(tmp_path):
    wb = Workbook()
    for n, name in enumerate(("Data_Edu_D01", "Data_Edu_D02")):
        ws = wb.create_sheet(name)
        for r in (["t"], ["l"], ["Year", "Quarter", "Nationality", "Region", "Type", "Level", "N"]):
            ws.append(r)
        ws.append([2024, "2024 Q3", "Nepal", "", "", "", 10 - n])
        ws.append([2024, "2024 Q4", "Nepal", "", "", "", 7])
        ws.append([2025, "2025 Q1", "Nepal", "", "", "", 5])
    wb.save(tmp_path / "uk.xlsx")
    ca = Workbook()
    ws = ca.active
    pad = [None] * 14
    ws.append(["Canada"] + pad + [None] * 12)
    ws.append([None])
    ws.append(["Country", "2024"] + [None] * 11 + ["2025"] + [None] * 12)
    ws.append([None, "Q"])
    ws.append([None] + markets.MONTHS + markets.MONTHS)
    ws.append(["Korea, Republic of"] + ["10"] * 9 + ["1,000", "--", "5"] + ["1"] * 12)
    ca.save(tmp_path / "ca.xlsx")
    markets.prepare(tmp_path / "uk.xlsx", tmp_path / "ca.xlsx", tmp_path)
    uk = markets.load(tmp_path / "uk_study_visas.csv", markets.UK_HEAD)
    assert uk["Nepal"] == {2024: (10, 9), 2025: (12, 12)}
    canada = markets.load(tmp_path / "canada_study_permits.csv", markets.CA_HEAD)
    assert canada["South Korea"] == {2024: (90,), 2025: (1014,), 2026: (3,)}


@pytest.mark.parametrize("body", ["Nepal,2025,x,1", "Nepal,2025,-1,1", "Nepal,2025,1", "Nepal,2025,1,1\nNepal,2025,1,1", ""])
def test_bad_rows_stop_the_run(tmp_path, body):
    f = tmp_path / "x.csv"
    f.write_text(",".join(markets.UK_HEAD) + "\n" + body, encoding="utf-8")
    with pytest.raises(ValueError):
        markets.load(f, markets.UK_HEAD)
