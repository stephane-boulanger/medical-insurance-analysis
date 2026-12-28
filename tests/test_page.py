"""Check the page: the model in the browser must give the same bills as scikit-learn, and every receipt must add up."""

import json
import re
import shutil
import subprocess
from itertools import permutations
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

import build_page
import model

ROOT = Path(__file__).resolve().parents[1]
PAGE = (ROOT / "page/index.html").read_text(encoding="utf-8")
DETAILS = ["sex", "smoker", "region", "age", "bmi", "children"]  # the order in bill.js
DETAIL_OF = [0, 1, 2, 2, 2, 3, 4, 5]


@pytest.fixture(scope="module")
def data():
    return pd.read_csv(ROOT / model.DATA_PATH)


@pytest.fixture(scope="module")
def saved():
    return json.loads(re.search(r"^const D = (\{.*\}), \$ = ", PAGE, re.M)[1])


def run_page(trees, people):
    """Receipts computed by the page's own script."""
    if not shutil.which("node"):
        pytest.skip("Node is needed to run the page's script")
    script = (
        (ROOT / "page/bill.js").read_text(encoding="utf-8")
        + "const { model, people } = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
        + "console.log(JSON.stringify(people.map(p => { const bill = itemize(model, p); return { bill, printed: wholeDollars(bill), alone: estimate(model, p) } })))"
    )
    run = subprocess.run(
        ["node", "-e", script], input=json.dumps({"model": trees, "people": people}), capture_output=True, text=True, check=True
    )
    return json.loads(run.stdout)


@pytest.fixture(scope="module")
def bills(data, saved):
    return run_page(saved["model"], data[model.FEATURES].to_dict("records"))


def test_the_browser_gives_the_same_bills_as_scikit_learn(data, bills):
    fitted = model.make_models()[build_page.TREE].fit(data[model.FEATURES], data[model.TARGET])
    gap = np.abs(fitted.predict(data[model.FEATURES]) - [b["bill"]["total"] for b in bills])
    # Another version of scikit-learn can break a tie between two splits differently: a few dollars, on a few people
    assert np.median(gap) < 1 and gap.mean() < 10
    assert all(b["alone"] == pytest.approx(b["bill"]["total"]) for b in bills)


def test_every_receipt_adds_up(bills):
    for b in bills:
        assert b["bill"]["average"] + sum(b["bill"]["lines"]) == pytest.approx(b["bill"]["total"])
        assert b["printed"]["average"] + sum(b["printed"]["lines"]) == b["printed"]["total"] == int(np.floor(b["bill"]["total"] + 0.5))
        assert all(abs(whole - exact) < 1.01 for whole, exact in zip(b["printed"]["lines"], b["bill"]["lines"]))


def test_the_first_line_is_the_average_bill(data, bills):
    assert bills[0]["bill"]["average"] == pytest.approx(data.charges.mean(), abs=1)


def test_the_lines_are_shapley_values(data, saved, bills):
    """The slow way: tell the six details in each of the 720 orders, and average what each one adds."""

    def average(tree, row, known):
        if not isinstance(tree, list):
            return tree
        column, threshold, share, left, right = tree
        if DETAIL_OF[column] in known:
            return average(left if row[column] <= threshold else right, row, known)
        return share * average(left, row, known) + (1 - share) * average(right, row, known)

    for i in (0, 1, 700):
        p = data.iloc[i]
        row = np.float32(
            [p.sex == "male", p.smoker == "yes", *(p.region == r for r in ("northwest", "southeast", "southwest")), p.age, p.bmi, p.children]
        )
        seen = {}

        def bill(known):
            if known not in seen:
                seen[known] = sum(average(tree, row, known) for tree in saved["model"]["trees"])
            return seen[known]

        added = np.zeros(6)
        for order in permutations(range(6)):
            for k, detail in enumerate(order):
                added[detail] += bill(frozenset(order[: k + 1])) - bill(frozenset(order[:k]))
        assert bills[i]["bill"]["lines"] == pytest.approx(added / 720, abs=0.01)


def test_the_page_is_up_to_date(data, saved):
    fresh = json.loads(json.dumps(build_page.page_data(data)))
    assert {k: v for k, v in fresh.items() if k != "model"} == {k: v for k, v in saved.items() if k != "model"}
    template = (ROOT / "page/template.html").read_text(encoding="utf-8").replace("/*BILL*/", (ROOT / "page/bill.js").read_text(encoding="utf-8"))
    before, after = template.split("/*DATA*/")
    assert PAGE.startswith(before) and PAGE.endswith(after)


def test_similar_people_follow_the_same_rule_as_the_dashboard():
    dashboard = (ROOT / "dashboard_app.py").read_text(encoding="utf-8")
    for name in ("AGE_WINDOW", "BMI_WINDOW", "MIN_MATCHES"):
        assert int(re.search(rf"^{name} = (\d+)$", dashboard, re.M)[1]) == getattr(build_page, name)


def test_the_readme_gives_the_figures_of_the_page(saved):
    woman = {"sex": "female", "region": "southeast", "age": 40, "bmi": 28, "children": 1, "smoker": "no"}
    people = [woman, {**woman, "smoker": "yes"}, {**woman, "smoker": "yes", "bmi": 31}]
    first, smoker, heavier = (f"${b['printed']['total']:,}" for b in run_page(saved["model"], people))
    readme = " ".join((ROOT / "README.md").read_text(encoding="utf-8").split())
    (calm, calm_up), (hot, hot_up) = ([f"${m:,}" for m in saved["means"][s]] for s in ("no", "yes"))
    for sentence in (
        f"Not a smoker: {first}. A smoker: {smoker}. A smoker with a BMI of 31 instead of 28: {heavier}.",
        f"the total goes from {first} to {smoker}. A second click takes her BMI from 28 to 31 and the total reaches {heavier}",
        f"goes from {hot} under a BMI of 30 to {hot_up} from 30 up. For non-smokers, it goes from {calm} to {calm_up}",
        f"one of the {len(saved['people']):,} people in the data",
        *(f"${miss:,}" for miss in saved["errors"].values()),
    ):
        assert sentence in readme, sentence


def test_the_page_asks_nothing_from_the_network():
    assert not re.search(r"<(script|link|img|iframe)[^>]+(src|href)=[\"']https?:", PAGE)
    assert not re.search(r"fetch\(|XMLHttpRequest|sendBeacon|WebSocket", PAGE)
