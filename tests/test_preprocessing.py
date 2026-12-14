"""Tests for the cleaning step (scripts/2_preprocessing.py).

The script is run as a black box, exactly as run_all.py runs it: from a
``scripts/`` working directory, reading ``../data/insurance.csv`` and writing
``../data/insurance_clean.csv``. Each test gets its own temporary copy, so the
files tracked in the repository are never touched.
"""

import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "2_preprocessing.py"
RAW_DATA = REPO / "data" / "insurance.csv"

COLUMNS = ["age", "sex", "bmi", "children", "smoker", "region", "charges"]


def run_cleaning(tmp_path, raw):
    """Run the cleaning script on ``raw`` and return the cleaned DataFrame."""
    (tmp_path / "data").mkdir()
    (tmp_path / "scripts").mkdir()
    raw.to_csv(tmp_path / "data" / "insurance.csv", index=False)
    subprocess.run(
        [sys.executable, str(SCRIPT)],
        cwd=tmp_path / "scripts",
        check=True,
        capture_output=True,
    )
    return pd.read_csv(tmp_path / "data" / "insurance_clean.csv")


def make_raw(rows):
    return pd.DataFrame(rows, columns=COLUMNS)


@pytest.fixture(scope="module")
def cleaned_real(tmp_path_factory):
    return run_cleaning(tmp_path_factory.mktemp("real"), pd.read_csv(RAW_DATA))


def test_real_dataset_loses_exactly_its_one_duplicate(cleaned_real):
    raw = pd.read_csv(RAW_DATA)
    assert raw.duplicated().sum() == 1
    assert len(cleaned_real) == len(raw) - 1
    assert cleaned_real[COLUMNS].duplicated().sum() == 0


def test_real_dataset_has_no_missing_value_after_cleaning(cleaned_real):
    assert cleaned_real.isnull().sum().sum() == 0


def test_real_dataset_keeps_original_values(cleaned_real):
    raw = pd.read_csv(RAW_DATA).drop_duplicates().reset_index(drop=True)
    pd.testing.assert_frame_equal(cleaned_real[COLUMNS], raw)


def test_duplicate_rows_are_removed(tmp_path):
    row = [40, "male", 27.0, 1, "no", "northwest", 6000.0]
    other = [52, "female", 31.0, 2, "yes", "southeast", 39000.0]
    cleaned = run_cleaning(tmp_path, make_raw([row, other, row]))
    assert len(cleaned) == 2
    assert cleaned[COLUMNS].duplicated().sum() == 0


@pytest.mark.parametrize(
    "age, expected",
    [
        (18, "18-25"),
        (25, "18-25"),
        (26, "26-35"),
        (35, "26-35"),
        (36, "36-45"),
        (45, "36-45"),
        (46, "46-55"),
        (55, "46-55"),
        (56, "56+"),
        (64, "56+"),
    ],
)
def test_age_category_boundaries(tmp_path, age, expected):
    rows = [
        [age, "male", 27.0, 1, "no", "northwest", 6000.0],
        [30, "female", 22.0, 0, "yes", "southeast", 20000.0],
    ]
    cleaned = run_cleaning(tmp_path, make_raw(rows))
    assert cleaned.loc[0, "age_category"] == expected


@pytest.mark.parametrize(
    "bmi, expected",
    [
        (16.0, "Underweight"),
        (18.5, "Underweight"),
        (18.6, "Normal"),
        (25.0, "Normal"),
        (25.1, "Overweight"),
        (30.0, "Overweight"),
        (30.1, "Obese"),
        (35.0, "Obese"),
        (35.1, "Extremely Obese"),
        (53.1, "Extremely Obese"),
    ],
)
def test_bmi_category_boundaries(tmp_path, bmi, expected):
    rows = [
        [40, "male", bmi, 1, "no", "northwest", 6000.0],
        [30, "female", 22.0, 0, "yes", "southeast", 20000.0],
    ]
    cleaned = run_cleaning(tmp_path, make_raw(rows))
    assert cleaned.loc[0, "bmi_category"] == expected


def test_real_dataset_categories_cover_every_row(cleaned_real):
    assert set(cleaned_real["age_category"]) == {"18-25", "26-35", "36-45", "46-55", "56+"}
    assert set(cleaned_real["bmi_category"]) == {
        "Underweight",
        "Normal",
        "Overweight",
        "Obese",
        "Extremely Obese",
    }


def test_missing_values_are_filled(tmp_path):
    rows = [
        [20, "male", 22.0, 0, "no", "northwest", 2000.0],
        [40, "female", None, 1, "no", "northwest", 7000.0],
        [60, "male", 40.0, 2, "yes", None, 45000.0],
        [35, "female", 28.0, 3, "no", "southeast", 6000.0],
    ]
    cleaned = run_cleaning(tmp_path, make_raw(rows))
    assert len(cleaned) == 4
    assert cleaned.isnull().sum().sum() == 0
    assert cleaned.loc[1, "bmi"] == 28.0  # median of 22, 40, 28 (their mean is 30)
    assert cleaned.loc[2, "region"] == "northwest"  # most frequent region
