"""Tests for the predictive models (model.py)."""

import sys
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))

import model  # noqa: E402


@pytest.fixture(scope="module")
def cleaned():
    return pd.read_csv(REPO / "data" / "insurance_clean.csv")


@pytest.fixture(scope="module")
def evaluation(cleaned):
    return model.evaluate(cleaned)


def test_predictors_are_the_original_variables_only(cleaned):
    raw_columns = set(pd.read_csv(REPO / "data" / "insurance.csv").columns)
    assert set(model.FEATURES) == raw_columns - {model.TARGET}
    assert not [name for name in model.FEATURES if "charges" in name]


def test_every_row_gets_exactly_one_out_of_fold_prediction(cleaned, evaluation):
    _, predictions, _ = evaluation
    for out_of_fold in predictions.values():
        assert len(out_of_fold) == len(cleaned)
        assert out_of_fold.notna().all()


def test_each_model_beats_the_previous_one(evaluation):
    metrics, _, _ = evaluation
    mae = {name: table["mae"].mean() for name, table in metrics.items()}
    assert mae["Gradient-boosted trees"] < mae["Linear regression"] < mae["Mean baseline"]
    # Loose bounds: they catch a broken pipeline, not a small change of library version
    assert mae["Gradient-boosted trees"] < 3000
    assert abs(metrics["Mean baseline"]["r2"].mean()) < 0.05
    assert metrics["Gradient-boosted trees"]["r2"].mean() > 0.8


def test_fold_metrics_cover_every_fold(evaluation):
    metrics, _, _ = evaluation
    for table in metrics.values():
        assert len(table) == model.N_SPLITS


def test_smoker_status_is_the_most_important_variable(evaluation):
    _, _, importance = evaluation
    assert importance.index[0] == "smoker"
    assert set(importance.index) == set(model.FEATURES)
