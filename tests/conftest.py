from pathlib import Path

import pytest

from hotair import answers, report

ROOT = Path(__file__).parents[1]


@pytest.fixture(scope="session")
def cfg():
    return report.config(ROOT)


@pytest.fixture(scope="session")
def rows():
    return answers.load(ROOT / "data" / "answers.csv.gz")


@pytest.fixture
def person():
    def make(**k):
        return dict.fromkeys(answers.HEAD, 0) | k
    return make
