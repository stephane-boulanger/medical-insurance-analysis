"""Figures shown in the dashboard text, computed from the cleaned dataset.

Kept free of Streamlit so the figures can be tested and recomputed on their own.
"""

OBESITY_BMI = 30

# Risk profiles described in the dashboard: (key, row filter)
PROFILES = {
    "high": lambda df: (df["smoker"] == "yes") & (df["age"] > 45) & (df["bmi"] > 30),
    "moderate": lambda df: (df["smoker"] == "no") & df["age"].between(35, 50) & df["bmi"].between(25, 35),
    "low": lambda df: (df["smoker"] == "no") & (df["age"] < 35) & (df["bmi"] >= 18.5) & (df["bmi"] < 25),
}


def compute_insights(df):
    """Return the figures quoted in the dashboard, as plain Python numbers and strings."""
    charges = df["charges"]
    is_smoker = df["smoker"] == "yes"
    is_obese = df["bmi"] >= OBESITY_BMI

    smoker_mean = charges[is_smoker].mean()
    nonsmoker_mean = charges[~is_smoker].mean()

    top20 = charges.nlargest(round(0.2 * len(df)))

    by_age = df.groupby("age_category")["charges"].mean()
    youngest = df.loc[df["age"].idxmin(), "age_category"]
    oldest = df.loc[df["age"].idxmax(), "age_category"]

    by_region = df.groupby("region")["charges"].mean()

    profiles = {}
    for key, rule in PROFILES.items():
        selected = charges[rule(df)]
        profiles[key] = {
            "count": int(len(selected)),
            "min": float(selected.min()),
            "median": float(selected.median()),
            "max": float(selected.max()),
        }

    return {
        "count": int(len(df)),
        "smoker_mean": float(smoker_mean),
        "nonsmoker_mean": float(nonsmoker_mean),
        "smoker_ratio": float(smoker_mean / nonsmoker_mean),
        "smoker_gap": float(smoker_mean - nonsmoker_mean),
        "smoker_gap_pct": float((smoker_mean / nonsmoker_mean - 1) * 100),
        "smoker_population_share": float(is_smoker.mean() * 100),
        "smoker_cost_share": float(charges[is_smoker].sum() / charges.sum() * 100),
        "top20_cost_share": float(top20.sum() / charges.sum() * 100),
        "correlations": {
            "smoker": float(is_smoker.astype(int).corr(charges)),
            "age": float(df["age"].corr(charges)),
            "bmi": float(df["bmi"].corr(charges)),
            "children": float(df["children"].corr(charges)),
        },
        "youngest_age_category": str(youngest),
        "oldest_age_category": str(oldest),
        "age_progression_pct": float((by_age[oldest] / by_age[youngest] - 1) * 100),
        "obesity_gap_pct": float((charges[is_obese].mean() / charges[~is_obese].mean() - 1) * 100),
        "smoker_obese_mean": float(charges[is_smoker & is_obese].mean()),
        "smoker_not_obese_mean": float(charges[is_smoker & ~is_obese].mean()),
        "most_expensive_region": str(by_region.idxmax()),
        "least_expensive_region": str(by_region.idxmin()),
        "region_gap": float(by_region.max() - by_region.min()),
        "profiles": profiles,
    }
