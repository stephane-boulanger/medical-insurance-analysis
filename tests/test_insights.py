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


def test_risk_profile_statistics_and_boundaries(small):
    extra = pd.DataFrame(
        [
            # high risk: smoker, age > 45, BMI > 30
            (46, 30.1, 0, "yes", "southeast", 30000.0, "46-55"),
            (64, 40.0, 0, "yes", "southeast", 50000.0, "56+"),
            (45, 40.0, 0, "yes", "southeast", 99000.0, "36-45"),  # age 45 excluded
            (50, 30.0, 0, "yes", "southeast", 99000.0, "46-55"),  # BMI 30 excluded
            # moderate risk: non-smoker, 35 <= age <= 50, 25 <= BMI <= 35
            (35, 25.0, 0, "no", "northwest", 5000.0, "26-35"),
            (50, 35.0, 0, "no", "northwest", 9000.0, "46-55"),
            (51, 30.0, 0, "no", "northwest", 99000.0, "46-55"),  # age 51 excluded
            # low risk: non-smoker, age < 35, 18.5 <= BMI < 25
            (34, 18.5, 0, "no", "northeast", 2000.0, "26-35"),
            (34, 24.99, 0, "no", "northeast", 6000.0, "26-35"),
            (34, 25.0, 0, "no", "northeast", 99000.0, "26-35"),  # BMI 25 excluded
            (35, 22.0, 0, "no", "northeast", 99000.0, "26-35"),  # age 35 excluded
        ],
        columns=small.columns,
    )
    profiles = compute_insights(pd.concat([small, extra], ignore_index=True))["profiles"]
    assert profiles["high"] == {"count": 3, "min": 20000, "median": 30000, "max": 50000}
    assert profiles["moderate"] == {"count": 3, "min": 3000, "median": 5000, "max": 9000}
    assert profiles["low"] == {"count": 3, "min": 1000, "median": 2000, "max": 6000}


def test_dashboard_runs_and_shows_computed_figures(monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.chdir(REPO)
    ins = compute_insights(pd.read_csv(REPO / "data" / "insurance_clean.csv"))
    app = AppTest.from_file(str(REPO / "dashboard_app.py"), default_timeout=120).run()
    assert not app.exception
    text = "\n".join(block.value for block in app.markdown)
    assert f"{ins['smoker_ratio']:.1f}×</strong> the charges of non-smokers" in text
    assert f"{ins['smoker_cost_share']:.0f}% of total charges" in text
    captions = "\n".join(block.value for block in app.caption)
    assert f"{ins['count']:,} policyholders after cleaning" in captions


def test_dashboard_handles_filters_that_match_no_row(monkeypatch):
    from streamlit.testing.v1 import AppTest

    monkeypatch.chdir(REPO)
    app = AppTest.from_file(str(REPO / "dashboard_app.py"), default_timeout=120).run()
    smoker_filter = app.multiselect(key="status_filter")

    smoker_filter.set_value([]).run()
    assert not app.exception
    assert len(app.warning) == 1
    assert not app.tabs[0].metric
    assert "No policyholder matches" in app.warning[0].value
    assert "nan" not in "\n".join(block.value for block in app.markdown)

    app.multiselect(key="status_filter").set_value(["yes"]).run()
    assert not app.exception
    assert not app.warning
    assert app.tabs[0].metric[0].value == "274"
    app.button[0].click().run()
    assert not app.exception
    assert app.tabs[0].metric[0].value == "1,337"


def test_tracked_report_matches_the_data(monkeypatch):
    from report import build_report

    cleaned = pd.read_csv(REPO / "data" / "insurance_clean.csv")
    tracked = (REPO / "outputs" / "insights_report.md").read_text(encoding="utf-8")
    assert build_report(cleaned) == tracked
