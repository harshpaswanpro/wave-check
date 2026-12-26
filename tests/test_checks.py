import json

import pytest
from conftest import ROOT

from wavecheck import checks


def m(*asked, share=1.0):
    return {2023 + i: (a, round(a * share)) for i, a in enumerate(asked)}


def test_both_checks_must_pass(cfg):
    assert checks.check(m(1000, 960, 1000), 2025, cfg)["passed"]
    assert not checks.check(m(1000, 940, 2000), 2025, cfg)["calm"]
    assert not checks.check(m(1000, 1000, 1000, share=.9), 2025, cfg)["passed"]


def test_only_the_past_is_used(cfg):
    a, b = m(1000, 1000, 1000, 10), m(1000, 1000, 1000, 9000)
    assert checks.check(a, 2025, cfg) == checks.check(b, 2025, cfg)


def test_missing_history_is_an_error(cfg):
    with pytest.raises(ValueError):
        checks.check({2025: (10, 10)}, 2025, cfg)


def test_headline_numbers(full):
    s = full["score"]
    assert (s["passed"]["drops"], s["passed"]["cases"], s["failed"]["drops"], s["failed"]["cases"]) == (5, 33, 19, 44)
    assert all(r["after"] < 0 for r in full["fastest"])
    b = full["boards"]
    assert b["Pakistan"]["change"] == pytest.approx(-.585, abs=.001)
    assert [c for c in b if b[c]["then"]["passed"]] == [c for c in b if b[c]["change"] > 0] == ["Turkey", "Vietnam"]


def test_pass_beats_fail_in_every_setting(full):
    assert len(full["grid"]) == 18
    assert all(r["passed_share"] < r["failed_share"] for r in full["grid"])


def test_saved_results_are_current(full):
    assert json.loads((ROOT / "outputs" / "summary.json").read_text(encoding="utf-8")) == json.loads(json.dumps(full))
