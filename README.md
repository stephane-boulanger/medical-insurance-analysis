# The itemized bill

[![CI](https://github.com/stephane-boulanger/medical-insurance-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/stephane-boulanger/medical-insurance-analysis/actions/workflows/ci.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**The same woman, 40 years old. Not a smoker: $7,132. A smoker: $21,236. A smoker with a BMI of 31 instead of 28: $38,434.**

A model that only gives a price is hard to trust. This one prints a receipt, with what each detail adds to the bill.

[**Open the page**](https://stephane-boulanger.github.io/medical-insurance-analysis/), flip the switch, and watch the total.

![A receipt for a woman of 40. One click makes her a smoker and the total goes from $7,132 to $21,236. A second click takes her BMI from 28 to 31 and the total reaches $38,434. Then a chart shows the jump at a BMI of 30](docs/demo.gif)

## Why I built it

It started in October 2025 as a two-day hackathon project with [@mehdialajhoury](https://github.com/mehdialajhoury), at the
PST&B / Developers Institute "Gen AI & Machine Learning" bootcamp. I joined that bootcamp after working in customer experience at
AXA Banque, SNCF Connect, Verisure and Accor Digital.

## What you can do on the page

- **Describe a person.** Six details, and a new receipt at every change.
- **Find the jump.** For smokers, the average bill goes from $21,363 under a BMI of 30 to $41,558 from 30 up. For non-smokers, it
  goes from $7,977 to $8,856.
- **Click any dot** on the chart to print the bill of one of the 1,337 people in the data.

## Results

How far off is each model, on people it had not seen?

| Model | Average miss |
|---|--:|
| Always say the average | $9,104 |
| Linear regression | $4,226 |
| **Gradient-boosted trees, the model of the page** | **$2,536** |

The data is simulated, from US Census statistics, so these numbers say nothing about real bills.
[All the figures, the method and the limits](docs/details.md)

## How it works

1. Clean the data and look at it, in five Python scripts.
2. Compare three models on the same five folds, with default settings.
3. Write the trees of the best one inside a single HTML file. No server, so the page never sleeps.
4. Compute each line of the receipt as a Shapley value. Tests check that the browser and scikit-learn give the same bills.

Python, pandas, scikit-learn, Streamlit for the first dashboard, and one HTML page with no library.

## Run it

The page works offline: download this repository and open `page/index.html`. The rest needs Python 3.11 or newer, and `make`.

```sh
make run         # the five steps, the report and the models
make page        # builds page/index.html
make test        # all the tests (Node is needed for the page)
make dashboard   # opens the Streamlit dashboard
```

---

Data: [Medical Cost Personal Datasets](https://www.kaggle.com/datasets/mirichoi0218/insurance), shared on Kaggle by Miri Choi under
the Open Database License. Code: [MIT license](LICENSE).
