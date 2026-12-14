"""Explore observed insurance charges, compare profiles and inspect model errors."""

from html import escape
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import model
from insights import compute_insights

st.set_page_config(page_title="Medical insurance charges", layout="wide")

BLUE = "#257de0"
STATUS = {"no": ("Non-smokers", BLUE, "circle"), "yes": ("Smokers", "#f47230", "diamond")}
INK = "#191919"
MUTED = "#666666"
GRID = "#e7e7e7"
SURFACE = "#ffffff"
TREE = "Gradient-boosted trees"
AGE_WINDOW = 5
BMI_WINDOW = 3
MIN_MATCHES = 10
FILTER_KEYS = ("status_filter", "region_filter", "sex_filter", "age_filter", "bmi_filter")
CHART_CONFIG = {"displayModeBar": False, "scrollZoom": False, "responsive": True}


@st.cache_data(show_spinner=False)
def load_sample(path, modified):
    """Include the CSV timestamp in the cache key when the pipeline runs again."""
    data = pd.read_csv(path)
    return data, compute_insights(data)


@st.cache_resource(show_spinner=False)
def fit_profile_model(data):
    return model.make_models()[TREE].fit(data[model.FEATURES], data[model.TARGET])


@st.cache_data(show_spinner=False)
def validation(data):
    metrics, predictions, importance = model.evaluate(data)
    scores = pd.DataFrame({name: table.mean() for name, table in metrics.items()}).T
    return scores, predictions[TREE], importance


def nearby(data, profile):
    return data.loc[
        data.smoker.eq(profile["smoker"])
        & data.age.sub(profile["age"]).abs().le(AGE_WINDOW)
        & data.bmi.sub(profile["bmi"]).abs().round(10).le(BMI_WINDOW)
    ]


def money(amount):
    return f"{'-' if amount < 0 else ''}${abs(amount):,.0f}"


def html(content):
    st.markdown(content, unsafe_allow_html=True)


def table(columns, rows):
    """Render small tables without a nested scroll area or clipped headers."""
    head = "".join(f'<th scope="col">{escape(str(c))}</th>' for c in columns)
    body = "".join(
        "<tr>" + "".join(f"<td>{escape(str(value))}</td>" for value in row) + "</tr>" for row in rows
    )
    html(f'<table class="numbers"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>')


def chart(fig, height, key, *, right=8):
    fig.update_layout(
        template="none",
        height=height,
        margin={"l": 4, "r": right, "t": 8, "b": 4},
        font={"family": "system-ui, sans-serif", "size": 12, "color": MUTED},
        paper_bgcolor=SURFACE,
        plot_bgcolor=SURFACE,
        hoverlabel={"bgcolor": SURFACE, "bordercolor": GRID, "font_color": INK},
        hoverdistance=24,
        dragmode=False,
    )
    for axis in (fig.update_xaxes, fig.update_yaxes):
        axis(
            automargin=True,
            gridcolor=GRID,
            gridwidth=1,
            zerolinecolor="#c2c2c2",
            fixedrange=True,
            title_font_size=12,
            title_standoff=8,
        )
    st.plotly_chart(fig, theme=None, use_container_width=True, config=CHART_CONFIG, key=key)


def scatter(data, x, y, xlabel, ylabel, key, identity=False):
    fig = go.Figure()
    keys = []
    for status, (name, color, symbol) in STATUS.items():
        rows = data[data.smoker == status]
        if rows.empty:
            continue
        keys.append(f'<span><i class="{symbol}" style="background:{color}"></i>{name}</span>')
        x_format = "$%{x:,.0f}" if identity else "%{x:,}"
        fig.add_scatter(
            x=rows[x],
            y=rows[y],
            name=name,
            mode="markers",
            showlegend=False,
            marker={"color": color, "symbol": symbol, "size": 9, "line": {"width": 2, "color": SURFACE}},
            hovertemplate=(
                "<b>$%{y:,.0f}</b> "
                + ylabel.lower()
                + "<br>"
                + xlabel
                + " "
                + x_format
                + f"<br>{name}<extra></extra>"
            ),
        )
    html('<div class="legend">' + "".join(keys) + "</div>")
    if identity:
        limit = data[[x, y]].max().max() * 1.04
        fig.add_shape(
            type="line",
            x0=0,
            y0=0,
            x1=limit,
            y1=limit,
            layer="below",
            line={"color": MUTED, "dash": "dash", "width": 1.5},
        )
        fig.update_xaxes(range=[0, limit], tickformat="$~s")
        fig.update_yaxes(range=[0, limit])
    fig.update_xaxes(title=xlabel, nticks=5, showgrid=False, ticklabelstandoff=5)
    fig.update_yaxes(title=ylabel, tickformat="$~s", rangemode="tozero", nticks=6)
    chart(fig, 310, key)


def bars(values, key):
    """One series, sorted by value unless the caller supplies a natural order."""
    fig = go.Figure(
        go.Bar(
            x=values.values,
            y=values.index,
            orientation="h",
            marker={"color": BLUE, "cornerradius": 4},
            width=0.40,
            text=[money(v) if v >= 0 else "" for v in values],
            textposition="outside",
            textfont={"color": INK, "size": 12},
            cliponaxis=False,
            hovertemplate="<b>$%{x:,.0f}</b><br>%{y}<extra></extra>",
        )
    )
    scale = max(values.max(), 1)
    fig.update_xaxes(range=[min(0, values.min()), scale * 1.04], showticklabels=False, showgrid=False)
    fig.update_yaxes(autorange="reversed", type="category", showgrid=False, ticklabelstandoff=8)
    for label, change in values[values < 0].items():
        fig.add_annotation(
            x=0,
            y=label,
            text=money(change),
            xanchor="left",
            showarrow=False,
            font={"color": INK, "size": 12},
        )
    chart(fig, 52 * len(values) + 16, key, right=64)


def introduction(ins):
    def comparison(status, amount):
        label, color, _ = STATUS[status]
        maximum = max(ins["smoker_mean"], ins["nonsmoker_mean"])
        return (
            f'<div class="compare"><span>{label}</span><b>{money(amount)}</b></div>'
            f'<div class="track"><div style="width:{amount / maximum:.4%};background:{color}"></div></div>'
        )

    html(
        '<section class="lead"><div><div class="eyebrow">Full sample</div>'
        f"<h2>Smokers averaged <strong>{ins['smoker_ratio']:.1f}×</strong> the charges of non-smokers.</h2>"
        f"<p>Smokers made up {ins['smoker_population_share']:.1f}% of policyholders and accounted for "
        f"{ins['smoker_cost_share']:.0f}% of total charges.</p></div>"
        '<div class="comparison"><div class="eyebrow">Mean charge</div>'
        + comparison("no", ins["nonsmoker_mean"])
        + comparison("yes", ins["smoker_mean"])
        + "</div></section>"
    )


def reset_filters():
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)


def filters(data):
    with st.expander("Filter observations", expanded=False):
        left, middle, right = st.columns([1, 2, 1])
        chosen = {}
        for col, field, label, key in zip(
            (left, middle, right),
            ("smoker", "region", "sex"),
            ("Smoker status", "Region", "Sex"),
            FILTER_KEYS[:3],
        ):
            options = sorted(data[field].unique())
            chosen[field] = col.multiselect(
                label, options, default=options, key=key, format_func=str.capitalize
            )
        left, right = st.columns(2)
        ages = int(data.age.min()), int(data.age.max())
        bmis = float(data.bmi.min()), float(data.bmi.max())
        age = left.slider("Age range", *ages, value=ages, key=FILTER_KEYS[3])
        bmi = right.slider("BMI range", *bmis, value=bmis, key=FILTER_KEYS[4])
        st.button("Reset filters", on_click=reset_filters)
    mask = data.age.between(*age) & data.bmi.between(*bmi)
    for field, selection in chosen.items():
        mask &= data[field].isin(selection)
    return data.loc[mask]


def overview(data, ins):
    introduction(ins)
    rows = filters(data)
    if rows.empty:
        st.warning("No policyholder matches these filters. Widen the ranges or reset the filters.")
        return

    with st.container(key="figures"):
        cols = st.columns(4)
        cols[0].metric("Policyholders", f"{len(rows):,}")
        cols[1].metric("Mean charge", money(rows.charges.mean()))
        cols[2].metric("Median charge", money(rows.charges.median()))
        cols[3].metric("Smoker share", f"{rows.smoker.eq('yes').mean():.1%}")
    if len(rows) < len(data):
        st.caption(f"Showing {len(rows):,} of {len(data):,} observations. Expand the filters to reset.")

    left, right = st.columns([1.55, 1], gap="medium")
    with left, st.container(border=True, key="card_sample"):
        st.subheader(f"Charges reach {money(rows.charges.max())}")
        st.caption("Each point represents a policyholder in the selection.")
        scatter(rows, "age", "charges", "Age", "Charge", "observed")
    with right, st.container(border=True, key="card_regions"):
        regions = rows.groupby("region").charges.mean().sort_values(ascending=False)
        regions.index = regions.index.str.capitalize()
        if len(regions) > 1:
            st.subheader(f"The highest mean is in the {regions.index[0]}")
            st.caption("Mean charge by region in the selection.")
            bars(regions, "regions")
            st.caption(
                f"The gap between the {regions.index[0]} and the {regions.index[-1]} is "
                f"{money(regions.max() - regions.min())}. These means are unadjusted."
            )
        else:
            st.subheader(regions.index[0])
            st.metric("Regional mean", money(regions.iloc[0]))
            st.caption("Select more regions to compare their means.")

    with st.expander("Compare groups and inspect observations"):
        field = st.selectbox("Group by", ["Age", "BMI", "Region", "Children", "Sex", "Smoker status"])
        column = {"Age": "age_category", "BMI": "bmi_category", "Smoker status": "smoker"}.get(
            field, field.lower()
        )
        groups = rows.groupby(column).charges.agg(["size", "mean", "median"])
        if field in ("Age", "BMI"):
            groups = groups.loc[rows.groupby(column)[field.lower()].min().sort_values().index]
        table(
            [field, "Count", "Mean", "Median"],
            [(k, n, money(avg), money(mid)) for k, n, avg, mid in groups.itertuples()],
        )
        st.caption("Individual observations in the selection")
        st.dataframe(rows[model.FEATURES + [model.TARGET]], hide_index=True, use_container_width=True)
    st.caption("Associations in this sample do not establish cause and effect.")


def profile_explorer(data, scores):
    st.header("Explore an individual estimate")
    st.write(
        "Change a value to see how the estimate compares with similar people. Overview filters do not apply."
    )
    left, right = st.columns([1, 1.15], gap="medium")
    with left, st.container(border=True, key="card_inputs"):
        st.subheader("Profile")
        smoker = st.radio("Smoker", ["no", "yes"], format_func=str.capitalize, horizontal=True)
        age = st.slider("Age", int(data.age.min()), int(data.age.max()), int(data.age.median()))
        bmi = st.slider(
            "BMI",
            float(data.bmi.min()),
            float(data.bmi.max()),
            round(float(data.bmi.median()), 2),
            step=0.01,
        )
        children = st.slider(
            "Children", int(data.children.min()), int(data.children.max()), int(data.children.median())
        )
        a, b = st.columns(2)
        sex = a.selectbox("Sex", sorted(data.sex.unique()), format_func=str.capitalize)
        region = b.selectbox("Region", sorted(data.region.unique()), format_func=str.capitalize)
    profile = {
        "age": age,
        "bmi": bmi,
        "children": children,
        "smoker": smoker,
        "sex": sex,
        "region": region,
    }
    estimate = fit_profile_model(data).predict(pd.DataFrame([profile], columns=model.FEATURES))[0]
    matches = nearby(data, profile)
    with right:
        with st.container(border=True, key="card_estimate"):
            html('<div class="eyebrow">Gradient-boosted trees</div>')
            st.metric("Estimated charge", money(estimate))
            st.write(
                f"Mean absolute error across validation folds was **{money(scores.loc[TREE, 'mae'])}**."
            )
            st.caption("This average cannot tell you how far off an individual estimate will be.")
        with st.container(border=True, key="card_nearby"):
            st.subheader(
                f"{len(matches):,} similar " + ("policyholder" if len(matches) == 1 else "policyholders")
            )
            st.caption(
                f"Same smoker status, age ±{AGE_WINDOW} years and BMI ±{BMI_WINDOW} points. "
                "Sex, children and region can differ."
            )
            if len(matches) < MIN_MATCHES:
                st.write(
                    f"Fewer than {MIN_MATCHES} matches. The sample is too small to report a reliable median."
                )
            else:
                charges = matches.charges
                st.metric("Observed median", money(charges.median()))
                below = int(charges.lt(estimate).sum())
                share = below / len(matches)
                html(
                    f'<div class="track"><div style="width:{share:.4%};background:{BLUE}"></div></div>'
                    f'<p class="rank">{below} of {len(matches)} had charges below this estimate.</p>'
                )
                st.caption(f"Observed range from {money(charges.min())} to {money(charges.max())}.")
    st.caption("The trees were trained on the full sample. This is not a pricing tool.")


def model_view(data, scores, predicted, importance):
    best = scores.mae.idxmin()
    st.header(f"{best} had the lowest mean absolute error")
    st.write(
        f"All models used the same {model.N_SPLITS} shuffled folds. Each prediction below comes from a model trained without that row."
    )
    table(
        ["Model", "MAE", "RMSE", "R²"],
        [(name, money(row.mae), money(row.rmse), f"{row.r2:.3f}") for name, row in scores.iterrows()],
    )
    st.caption(
        "Fold averages. MAE is the mean absolute error. RMSE gives large errors more weight. R² compares the fit with a constant mean."
    )
    left, right = st.columns([1, 1.4], gap="medium")
    with left, st.container(border=True, key="card_importance"):
        top = {"smoker": "Smoker status", "bmi": "BMI"}.get(
            importance.idxmax(), importance.idxmax().capitalize()
        )
        st.subheader(f"{top} ranks first by importance")
        st.caption("Change in test-fold MAE after permuting each input to the trees.")
        values = importance.rename(index={"smoker": "Smoker", "bmi": "BMI"})
        values.index = [s if s == "BMI" else s.capitalize() for s in values.index]
        bars(values, "importance")
    with right, st.container(border=True, key="card_predicted"):
        errors = (data.charges - predicted).abs()
        st.subheader(f"Median absolute error is {money(errors.median())}")
        st.caption("Tree predictions above the dashed line exceed the observed charge.")
        scatter(
            data.assign(predicted=predicted),
            "charges",
            "predicted",
            "Observed charge",
            "Predicted charge",
            "predictions",
            identity=True,
        )
    with st.expander("Inspect importance and held-out predictions"):
        table(["Variable", "Change in MAE"], [(k, money(v)) for k, v in values.items()])
        st.dataframe(
            pd.DataFrame(
                {
                    "Smoker": data.smoker,
                    "Observed": data.charges,
                    "Predicted": predicted,
                    "Absolute error": errors,
                }
            ),
            hide_index=True,
            use_container_width=True,
        )
    st.subheader("Limits of the comparison")
    st.write(
        "The models used default settings on one public sample with no separate test set. Collection dates, "
        "medical history and contract details are unknown. Performance may differ in another population."
    )
    st.write(
        "Permutation measures how average error changes when an input is shuffled. A small change can "
        "hide large shifts in individual predictions. These comparisons cannot establish causation."
    )


def main():
    html(f"<style>{Path('dashboard.css').read_text(encoding='utf-8')}</style>")
    data, ins = load_sample(model.DATA_PATH, Path(model.DATA_PATH).stat().st_mtime_ns)
    html(
        '<div class="mast"><h1>Medical insurance charges</h1><span>United States &nbsp; / &nbsp; USD</span></div>'
    )
    overview_tab, profile_tab, model_tab = st.tabs(["Overview", "Profile explorer", "Model"])
    with overview_tab:
        overview(data, ins)
    scores, predictions, importance = validation(data)
    with profile_tab:
        profile_explorer(data, scores)
    with model_tab:
        model_view(data, scores, predictions, importance)
    st.caption(f"Medical Cost Personal Datasets · {len(data):,} policyholders after cleaning")


if __name__ == "__main__":
    main()
