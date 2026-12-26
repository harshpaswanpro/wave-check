from pathlib import Path

import pytest

from wavecheck import checks, report

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="session")
def cfg():
    return report.config(ROOT)


@pytest.fixture(scope="session")
def raw():
    return report.data(ROOT)


@pytest.fixture(scope="session")
def full(raw, cfg):
    return checks.study(*raw, cfg)
