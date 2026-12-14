"""Check the interactive results against the observed rows and model outputs."""

from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

import model

ROOT = Path(__file__).resolve().parents[1]
TREE = "Gradient-boosted trees"


@pytest.fixture
def app(monkeypatch):
    monkeypatch.chdir(ROOT)
    view = AppTest.from_file(str(ROOT / "dashboard_app.py"), default_timeout=120).run()
    assert not view.exception
    assert [tab.label for tab in view.tabs] == ["Overview", "Profile explorer", "Model"]
    return view


@pytest.fixture(scope="module")
def data():
    return pd.read_csv(ROOT / model.DATA_PATH)


def profile_metrics(app):
    assert not app.exception
    return {metric.label: metric.value for metric in app.tabs[1].metric}


def test_profile_estimate_and_neighbours(app, data):
    tab = app.tabs[1]
    tab.slider[0].set_value(40)
    tab.slider[1].set_value(28.0)
    tab.slider[2].set_value(2)
    tab.selectbox[0].set_value("male")
    tab.selectbox[1].set_value("southwest")
    tab.radio[0].set_value("no").run()
    fitted = model.make_models()[TREE].fit(data[model.FEATURES], data.charges)
    amounts = []
    for status in ("no", "yes"):
        app.tabs[1].radio[0].set_value(status).run()
        metrics = profile_metrics(app)
        row = pd.DataFrame([[40, "male", 28.0, 2, status, "southwest"]], columns=model.FEATURES)
        expected = fitted.predict(row)[0]
        assert metrics["Estimated charge"] == f"${expected:,.0f}"
        amounts.append(int(metrics["Estimated charge"][1:].replace(",", "")))
        peers = data.loc[
            data.age.between(35, 45) & data.bmi.between(25, 31) & data.smoker.eq(status),
            "charges",
        ]
        assert f"{len(peers)} similar policyholders" in [h.value for h in app.tabs[1].subheader]
        assert metrics["Observed median"] == f"${peers.median():,.0f}"
        assert any(f"${peers.min():,.0f} to ${peers.max():,.0f}" in c.value for c in app.tabs[1].caption)
    assert amounts[1] > amounts[0]


def test_sparse_profile_suppresses_observed_statistics(app, data):
    tab = app.tabs[1]
    tab.slider[0].set_value(18)
    tab.slider[1].set_value(53.0)
    tab.radio[0].set_value("yes").run()
    assert set(profile_metrics(app)) == {"Estimated charge"}
    count = len(data[(data.age <= 23) & (data.bmi >= 50) & data.smoker.eq("yes")])
    assert count < 10
    assert any(h.value.startswith(f"{count} similar") for h in app.tabs[1].subheader)
    assert any("too small" in b.value for b in app.tabs[1].markdown)
    assert not any("Observed range" in c.value for c in app.tabs[1].caption)


def test_neighbour_threshold(app, data):
    tab = app.tabs[1]
    tab.slider[1].set_value(21.0)
    tab.radio[0].set_value("yes")
    for age, count in [(23, 9), (24, 10)]:
        app.tabs[1].slider[0].set_value(age).run()
        peers = data.loc[
            data.age.between(age - 5, age + 5) & data.bmi.between(18, 24) & data.smoker.eq("yes"),
            "charges",
        ]
        assert len(peers) == count
        metrics = profile_metrics(app)
        assert any(h.value.startswith(f"{count} similar") for h in app.tabs[1].subheader)
        if count == 9:
            assert "Observed median" not in metrics
            assert any("too small" in b.value for b in app.tabs[1].markdown)
        else:
            assert metrics["Observed median"] == f"${peers.median():,.0f}"


def test_model_tab_matches_validation(app, data):
    metrics, predictions, importance = model.evaluate(data)
    tab = app.tabs[2]
    text = "\n".join(b.value for b in tab.markdown)
    for name, folds in metrics.items():
        mean = folds.mean()
        assert (
            f"<td>{name}</td><td>${mean.mae:,.0f}</td><td>${mean.rmse:,.0f}</td><td>{mean.r2:.3f}</td>"
        ) in text
    for name, value in importance.items():
        label = "BMI" if name == "bmi" else name.capitalize()
        amount = ("-" if value < 0 else "") + f"${abs(value):,.0f}"
        assert f"<td>{label}</td><td>{amount}</td>" in text
    observed = tab.dataframe[0].value
    npred = predictions[TREE]
    pd.testing.assert_series_equal(observed["Predicted"], npred, check_names=False)
    pd.testing.assert_series_equal(observed["Observed"], data.charges, check_names=False)
    assert any(f"${metrics[TREE].mae.mean():,.0f}" in b.value for b in app.tabs[1].markdown)


def test_combined_filters_and_reset_leave_the_profile_alone(app):
    initial = profile_metrics(app)
    app.multiselect(key="status_filter").set_value(["yes"])
    app.slider(key="age_filter").set_value((18, 19))
    app.slider(key="bmi_filter").set_value((50.0, 53.13)).run()
    assert not app.tabs[0].metric
    assert len(app.warning) == 1
    assert profile_metrics(app) == initial
    app.button[0].click().run()
    assert not app.warning
    assert app.tabs[0].metric[0].value == "1,337"
    assert profile_metrics(app) == initial
