# Medical insurance cost analysis

[![CI](https://github.com/stephane-boulanger/medical-insurance-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/stephane-boulanger/medical-insurance-analysis/actions/workflows/ci.yml)

Analysis of individual medical insurance charges in the US: a five-step Python pipeline, a cross-validated
model and an interactive Streamlit dashboard. Group project built in two days (22–23 October 2025) for
Hackathon #1 of the PST&B / Developers Institute "Gen AI & Machine Learning" bootcamp, with
[@mehdialajhoury](https://github.com/mehdialajhoury).

**Live dashboard:** https://medical-insurance-charges-explorer.streamlit.app (hosted on Streamlit Community Cloud; it sleeps when unused and may take a minute to wake up)

![Streamlit dashboard](docs/dashboard.png)

## Explore the dashboard

- **Overview** compares charges by smoker status across the full sample. Filter the observations below
  by smoker status, region, sex, age and BMI. Use **Reset filters** to restore the full sample.
- **Profile explorer** estimates a charge using the trees fitted on all rows. It compares the result
  with people of the same smoker status within five years of age and three BMI points, including
  the endpoints. With fewer than ten matches, it reports only the count. This is not a pricing tool.
- **Model** compares the three models on held-out folds. Inspect the predictions, absolute errors
  and permutation importance. Overview filters do not change the training sample or the evaluation.

## What it shows

Figures computed by the pipeline on the cleaned dataset (1,337 policyholders after removing one duplicate):

- Smoking status dominates everything else: smokers are charged about $32,050 on average, non-smokers about $8,441.
- Age and BMI matter far less on their own (correlation with charges: 0.30 and 0.20).
- Mean charge is $13,279 for a median of $9,386: the distribution is strongly right-skewed.
- Regional gaps are modest: from about $12,350 (southwest) to $14,735 (southeast).

The full write-up is in [`outputs/insights_report.md`](outputs/insights_report.md); it is generated from the data by `report.py`.

## Model

`model.py` predicts charges from the six original variables and compares three models with the same 5-fold
cross-validation, scikit-learn defaults and no tuning:

| Model | Mean absolute error | R² |
|---|---|---|
| Mean baseline | about $9,100 | -0.01 |
| Linear regression | about $4,200 | 0.74 |
| Gradient-boosted trees | about $2,500 | 0.85 |

Smoker status is by far the variable the tree model relies on most, then age and BMI. Full results, error by
group and limits: [`outputs/model_results.md`](outputs/model_results.md), written by `make run`.

## Quick start

Requires Python 3.11+ and `make`.

```bash
make run         # creates .venv, installs dependencies, runs the 5 analysis steps, the report and the model
make test        # runs the tests of the cleaning step, the dashboard figures, the report and the model (pytest)
make dashboard   # opens the interactive dashboard on http://localhost:8501
```

Without `make`:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
MPLBACKEND=Agg .venv/bin/python run_all.py && .venv/bin/python report.py && .venv/bin/python model.py
.venv/bin/python -m streamlit run dashboard_app.py
```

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
share descriptive figures from `insights.py`. `create_interactive_map_v2.py` builds a
standalone Plotly map of average charges by US region (the map loads Plotly from its CDN, so it needs a connection).

## Data

`data/insurance.csv` is the public *Medical Cost Personal Datasets* file (1,338 rows, 7 columns: age, sex, BMI,
children, smoker, region, charges). It contains no names or identifiers.

Source: [Kaggle, `mirichoi0218/insurance`](https://www.kaggle.com/datasets/mirichoi0218/insurance), published by
Miri Choi. Kaggle lists its license as "Database: Open Database, Contents: Database Contents". The file is
redistributed here with that attribution and is not covered by the MIT license below.

## Limits

- One public dataset of 1,337 rows: the analysis describes associations, and the model errors are
  cross-validated estimates on that dataset only (see the limits in `outputs/model_results.md`).
- Tests cover the cleaning step (duplicate removal, age and BMI categories, missing values), the figures
  quoted in the dashboard text (`insights.py`), the consistency of the tracked report with the data and the
  model evaluation. AppTest covers profile changes, sparse matches, model values and filter recovery.
  The tests do not check chart layout or the regional analysis script.
- The dashboard, the charts, the script output and the report are in English. Three documents from the hackathon
  remain in French: [`README.fr.md`](README.fr.md), `GUIDE_STREAMLIT.md` and `GUIDE_VISUALISATIONS.md`; they describe
  the project as delivered in October 2025 and are not kept up to date. Chart file names are still in French.

## License

Code: [MIT](LICENSE). Data: see [Data](#data).

## Changes since the hackathon

December 2026 maintenance, on top of the original history: dependency ranges updated (the pipeline now runs on
current pandas and Matplotlib), one-command launch, English README, tests, dashboard figures computed from the
data, English labels, a cross-validated model, continuous integration (tests and the full pipeline on
Python 3.11 and 3.14), and a dashboard with a profile explorer and model diagnostics. The French report delivered
at the hackathon was replaced by a generated English report because
it contained figures unsupported by the data. The original remains available in the git history.
