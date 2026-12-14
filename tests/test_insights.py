"""Tests for the figures quoted in the dashboard (insights.py)."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

from insights import compute_insights  # noqa: E402

# Six policyholders with figures that can be checked by hand.
ROWS = [
    # age, bmi, children, smoker, region, charges, age_category
    (20, 22.0, 0, "no", "northeast", 1000.0, "18-25"),
    (30, 32.0, 1, "no", "northwest", 2000.0, "26-35"),
    (40, 28.0, 2, "no", "southeast", 3000.0, "36-45"),
    (50, 28.0, 0, "yes", "southeast", 10000.0, "46-55"),
    (60, 35.0, 1, "yes", "southwest", 20000.0, "56+"),
    (60, 24.0, 3, "no", "southwest", 4000.0, "56+"),
]


@pytest.fixture
def small():
    return pd.DataFrame(
        ROWS, columns=["age", "bmi", "children", "smoker", "region", "charges", "age_category"]
    )


def test_smoker_figures(small):
    ins = compute_insights(small)
    assert ins["count"] == 6
    assert ins["smoker_mean"] == 15000
    assert ins["nonsmoker_mean"] == 2500
    assert ins["smoker_ratio"] == 6
    assert ins["smoker_gap"] == 12500
    assert ins["smoker_gap_pct"] == 500
    assert ins["smoker_population_share"] == pytest.approx(100 * 2 / 6)
    assert ins["smoker_cost_share"] == 75  # 30,000 out of 40,000


def test_top_20_percent_cost_share(small):
    # 20% of 6 rows rounds to 1 row: the 20,000 charge out of 40,000
    assert compute_insights(small)["top20_cost_share"] == 50


def test_age_obesity_and_region_figures(small):
    ins = compute_insights(small)
    assert (ins["youngest_age_category"], ins["oldest_age_category"]) == ("18-25", "56+")
    assert ins["age_progression_pct"] == pytest.approx(1100)  # 12,000 vs 1,000
    assert ins["obesity_gap_pct"] == pytest.approx((11000 / 4500 - 1) * 100)
    assert ins["smoker_obese_mean"] == 20000
    assert ins["smoker_not_obese_mean"] == 10000
    assert ins["most_expensive_region"] == "southwest"  # mean 12,000
    assert ins["least_expensive_region"] == "northeast"  # mean 1,000
    assert ins["region_gap"] == 11000


def test_correlations_match_numpy(small):
    corr = compute_insights(small)["correlations"]
    charges = small["charges"].to_numpy()
    smoker = (small["smoker"] == "yes").to_numpy().astype(float)
    assert corr["smoker"] == pytest.approx(np.corrcoef(smoker, charges)[0, 1])
    for column in ("age", "bmi", "children"):
        assert corr[column] == pytest.approx(np.corrcoef(small[column].to_numpy(), charges)[0, 1])


def test_risk_profiles(small):
    profiles = compute_insights(small)["profiles"]
    assert profiles["high"] == {"count": 1, "min": 20000, "median": 20000, "max": 20000}
    assert profiles["moderate"] == {"count": 1, "min": 3000, "median": 3000, "max": 3000}
    assert profiles["low"] == {"count": 1, "min": 1000, "median": 1000, "max": 1000}


def test_dashboard_runs_and_shows_computed_figures(monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.chdir(REPO)
    ins = compute_insights(pd.read_csv(REPO / "data" / "insurance_clean.csv"))
    app = AppTest.from_file(str(REPO / "dashboard_app.py"), default_timeout=120).run()
    assert not app.exception
    text = "\n".join(block.value for block in app.markdown)
    assert f"{ins['smoker_ratio']:.1f}x plus cher" in text
    assert f"{ins['smoker_cost_share']:.0f}% des coûts" in text
    assert f"{ins['count']:,} observations" in text
