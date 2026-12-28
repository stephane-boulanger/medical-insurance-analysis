# The itemized bill: figures, method and limits

[Back to the README](../README.md)

## The receipt

- `build_page.py` fits the same model as `model.py`, on all rows, and writes its 100 trees inside `page/index.html`.
- `page/bill.js` reads the trees in the browser. `tests/test_page.py` runs it on the 1,337 people and compares every bill with
  scikit-learn.
- Each line of the receipt is a Shapley value: what a detail adds, averaged over every order in which the six details could be
  told. When a detail is not known yet, a tree averages its two branches by the number of people in each. A test computes a few
  receipts the slow way, over the 720 orders.
- The first line is the average bill. The lines are rounded so that every receipt adds up to the dollar.
- "Similar people" follows the rule of the dashboard, without the person on the receipt: same smoker status, age within 5 years, BMI within 3 points. Below 10
  people, the page says so instead of giving a median.

## Run it without `make`

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
MPLBACKEND=Agg .venv/bin/python run_all.py && .venv/bin/python report.py && .venv/bin/python model.py
.venv/bin/python build_page.py
.venv/bin/python -m streamlit run dashboard_app.py
```

## The Streamlit dashboard

`make dashboard` opens it on your computer. It also has [an online copy](https://medical-insurance-charges-explorer.streamlit.app)
that sleeps when nobody uses it, and can take a minute to wake up.

![Streamlit dashboard](dashboard.png)


- **Overview** compares charges by smoker status across the full sample. Filter the observations below
  by smoker status, region, sex, age and BMI. Use **Reset filters** to restore the full sample.
- **Profile explorer** estimates a charge using the trees fitted on all rows. It compares the result
  with people of the same smoker status within five years of age and three BMI points, including
  the endpoints. With fewer than ten matches, it reports only the count. This is not a pricing tool.
- **Model** compares the three models on held-out folds. Inspect the predictions, absolute errors
  and permutation importance. Overview filters do not change the training sample or the evaluation.

## What it shows

Figures computed by the pipeline on the cleaned dataset (1,337 policyholders after removing one duplicate):

- Smoking status dominates everything else (correlation with charges: 0.79): smokers are 20.5% of the policyholders, but
  49% of the total charges.
- Age and BMI matter far less on their own (correlation with charges: 0.30 and 0.20).
- Mean charge is $13,279 for a median of $9,386: the distribution is strongly right-skewed.
- Regional gaps are modest: from about $12,350 (southwest) to $14,735 (southeast).

The full write-up is in [`outputs/insights_report.md`](../outputs/insights_report.md); it is generated from the data by `report.py`.

## Model

`model.py` predicts charges from the six original variables and compares three models with the same 5-fold
cross-validation, scikit-learn defaults and no tuning:

| Model | Mean absolute error | R² |
|---|---|---|
| Mean baseline | about $9,100 | -0.01 |
| Linear regression | about $4,200 | 0.74 |
| Gradient-boosted trees | about $2,500 | 0.85 |

Smoker status is by far the variable the tree model relies on most, then age and BMI. Full results, error by
group and limits: [`outputs/model_results.md`](../outputs/model_results.md), written by `make run`.

## How it works

| Step | Script | Output |
|---|---|---|
| 1. Exploratory analysis | `scripts/1_eda.py` | distributions, outliers, 3 charts in `visualizations/eda/` |
| 2. Cleaning and feature engineering | `scripts/2_preprocessing.py` | `data/insurance_clean.csv` (age, BMI and charge categories) |
| 3. Feature exploration | `scripts/3_feature_exploration.py` | correlations, statistical tests, charts in `visualizations/features/` |
| 4. Visualisations | `scripts/4_visualizations.py` | more Matplotlib / Seaborn charts in `visualizations/features/` (15 with step 3) |
| 5. Regional analysis | `scripts/5_regional_analysis.py` | 3 charts in `visualizations/regional/` |

`run_all.py` runs the five steps in order and stops at the first failure. `dashboard_app.py` reads the cleaned
data and caches the full-sample fit and cross-validation separately. The dashboard and `report.py`
share descriptive figures from `insights.py`. `create_interactive_map.py` builds a
standalone Plotly map of average charges by US region (the map loads Plotly from its CDN, so it needs a connection).

## Data

`data/insurance.csv` is the public *Medical Cost Personal Datasets* file (1,338 rows, 7 columns: age, sex, BMI,
children, smoker, region, charges). It contains no names or identifiers.

Source: [Kaggle, `mirichoi0218/insurance`](https://www.kaggle.com/datasets/mirichoi0218/insurance), published by
Miri Choi. Kaggle lists its license as "Database: Open Database, Contents: Database Contents". The file is
redistributed here with that attribution and is not covered by the MIT license below.

## Limits

- **The data is simulated.** The `insurance` file comes from Brett Lantz's book *Machine Learning with R*. The
  [documentation of an R package that ships it](https://www.rdocumentation.org/packages/liver/versions/1.29/topics/insurance)
  says it was simulated from US Census Bureau statistics. The jump past a BMI of 30 is a fact about this file, not about medicine.
- The analysis describes associations, and the model errors are cross-validated estimates on that dataset only (see the
  limits in `outputs/model_results.md`).
- On the page, a person of the data set gets a bill from a model that has seen them. The average error of $2,536 comes from
  people it had not seen.
- Tests cover the cleaning step (duplicate removal, age and BMI categories, missing values), the figures
  quoted in the dashboard text (`insights.py`), the consistency of the tracked report with the data and the
  model evaluation. AppTest covers profile changes, sparse matches, model values and filter recovery.
  The tests do not check chart layout or the regional analysis script.

## License

Code: [MIT](../LICENSE). Data: see [Data](#data).

## Changes since the hackathon

Maintenance on top of the original history: dependency ranges updated (the pipeline now runs on
current pandas and Matplotlib), one-command launch, English README, tests, dashboard figures computed from the
data, English labels, a cross-validated model, continuous integration (tests and the full pipeline on
Python 3.11 and 3.14), and a dashboard with a profile explorer and model diagnostics. The report is now in English
and generated from the data, so its figures can be traced. The original French report remains in the git history.
