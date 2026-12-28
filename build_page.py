"""Write page/index.html: the itemized bill, with the fitted trees and the data inside one file.

The page needs no server, so it never sleeps. It uses the same data and the same model as the dashboard.

Usage:
    python build_page.py
"""

import json
from pathlib import Path

import pandas as pd

import model
from insights import OBESITY_BMI, compute_insights

PAGE = Path("page")
TREE = "Gradient-boosted trees"
AGE_WINDOW, BMI_WINDOW, MIN_MATCHES = 5, 3, 10  # the same "similar people" as in dashboard_app.py


def as_lists(tree, rate, node=0):
    """One scikit-learn tree as nested lists. bill.js reads this format."""
    if tree.children_left[node] == -1:
        return round(float(tree.value[node, 0, 0]) * rate, 2)
    left, right = tree.children_left[node], tree.children_right[node]
    share = tree.weighted_n_node_samples[left] / tree.weighted_n_node_samples[node]
    return [
        int(tree.feature[node]),
        float(tree.threshold[node]),
        round(float(share), 5),
        as_lists(tree, rate, left),
        as_lists(tree, rate, right),
    ]


def export_model(fitted):
    boosting = fitted[-1]
    return {
        "start": float(boosting.init_.constant_[0][0]),
        "trees": [as_lists(step[0].tree_, boosting.learning_rate) for step in boosting.estimators_],
    }


def page_data(data):
    metrics, _, _ = model.evaluate(data)
    ins = compute_insights(data)
    smoker, obese = data.smoker.eq("yes"), data.bmi.ge(OBESITY_BMI)
    return {
        "model": export_model(model.make_models()[TREE].fit(data[model.FEATURES], data[model.TARGET])),
        "people": [
            [int(r.age), int(r.sex == "male"), round(float(r.bmi), 2), int(r.children), int(r.smoker == "yes"), r.region, round(float(r.charges))]
            for r in data.itertuples()
        ],
        "errors": {name: round(float(table["mae"].mean())) for name, table in metrics.items()},
        "smokers": {"share": round(ins["smoker_population_share"], 1), "of charges": round(ins["smoker_cost_share"])},
        "means": {
            name: [round(float(data.charges[rows & ~obese].mean())), round(float(data.charges[rows & obese].mean()))]
            for name, rows in (("no", ~smoker), ("yes", smoker))
        },
        "similar": {"age": AGE_WINDOW, "bmi": BMI_WINDOW, "at least": MIN_MATCHES},
    }


def build(data):
    template = (PAGE / "template.html").read_text(encoding="utf-8")
    parts = {
        "/*BILL*/": (PAGE / "bill.js").read_text(encoding="utf-8"),
        "/*DATA*/": json.dumps(page_data(data), separators=(",", ":")),
    }
    for mark, text in parts.items():
        assert template.count(mark) == 1, mark
        template = template.replace(mark, text)
    return template


if __name__ == "__main__":
    html = build(pd.read_csv(model.DATA_PATH))
    (PAGE / "index.html").write_text(html, encoding="utf-8")
    print(f"✓ Page written: {PAGE / 'index.html'} ({len(html) // 1024} KB)")
