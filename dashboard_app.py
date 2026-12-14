"""
STREAMLIT DASHBOARD - MEDICAL INSURANCE COST ANALYSIS
======================================================

Interactive web application built with Streamlit.

To launch the application:
    streamlit run dashboard_app.py

Author: Data Analysis Team
Date: October 2025
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

from insights import compute_insights

# ============================================================================
# PAGE CONFIGURATION
# ============================================================================

st.set_page_config(
    page_title="Medical Insurance Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CUSTOM CSS STYLES
# ============================================================================

st.markdown("""
<style>
    .insight-box {
        background: #f5f5f5;
        border-left: 3px solid #191919;
        padding: 0.75rem 1.25rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    .insight-box h3 {
        font-size: 1.1rem;
        margin: 0 0 0.25rem 0;
        padding: 0;
    }
</style>
""", unsafe_allow_html=True)

# Colours: one fixed colour per smoker status (colour-blind safe pair), one hue for magnitudes
SMOKER_COLORS = {'no': '#257de0', 'yes': '#f47230'}
SMOKER_ORDER = {
    'smoker': ['no', 'yes'],
    'age_category': ['18-25', '26-35', '36-45', '46-55', '56+'],
    'bmi_category': ['Underweight', 'Normal', 'Overweight', 'Obese', 'Extremely Obese'],
}
BLUE = '#257de0'
BLUE_SCALE = ['#cce3fd', '#6aabf1', '#257de0', '#0e3d7e']
DIVERGING_SCALE = ['#ec4647', '#efefef', '#257de0']

# ============================================================================
# DATA LOADING
# ============================================================================

@st.cache_data
def load_data():
    """Load and cache the data"""
    df = pd.read_csv('data/insurance_clean.csv')
    return df

# Load the data
df = load_data()

# Figures quoted in the text: computed on the full dataset, regardless of filters
ins = compute_insights(df)

# ============================================================================
# HEADER
# ============================================================================

st.title("Medical insurance cost analysis")
st.caption(f"Public Medical Cost Personal Datasets file, {ins['count']:,} policyholders after cleaning. "
           "Use the filters in the sidebar; the charts and key figures follow them.")

# ============================================================================
# SIDEBAR - FILTERS
# ============================================================================

st.sidebar.header("Filters")

# Smoker status filter
smoker_filter = st.sidebar.multiselect(
    "Smoker status",
    options=df['smoker'].unique(),
    default=df['smoker'].unique()
)

# Region filter
region_filter = st.sidebar.multiselect(
    "Region",
    options=df['region'].unique(),
    default=df['region'].unique()
)

# Sex filter
sex_filter = st.sidebar.multiselect(
    "Sex",
    options=df['sex'].unique(),
    default=df['sex'].unique()
)

# Age filter
age_range = st.sidebar.slider(
    "Age range",
    min_value=int(df['age'].min()),
    max_value=int(df['age'].max()),
    value=(int(df['age'].min()), int(df['age'].max()))
)

# BMI filter
bmi_range = st.sidebar.slider(
    "BMI range",
    min_value=float(df['bmi'].min()),
    max_value=float(df['bmi'].max()),
    value=(float(df['bmi'].min()), float(df['bmi'].max()))
)

# Apply the filters
df_filtered = df[
    (df['smoker'].isin(smoker_filter)) &
    (df['region'].isin(region_filter)) &
    (df['sex'].isin(sex_filter)) &
    (df['age'] >= age_range[0]) &
    (df['age'] <= age_range[1]) &
    (df['bmi'] >= bmi_range[0]) &
    (df['bmi'] <= bmi_range[1])
]

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Rows shown:** {len(df_filtered):,} / {len(df):,} policyholders")

if df_filtered.empty:
    st.warning("No policyholder matches these filters. Widen the filters in the sidebar to see the charts.")
    st.stop()

# ============================================================================
# MAIN KPIS
# ============================================================================

st.header("Key Figures")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="Policyholders",
        value=f"{len(df_filtered):,}",
        delta=f"{len(df_filtered) - len(df):,}" if len(df_filtered) != len(df) else None
    )

with col2:
    avg_charges = df_filtered['charges'].mean()
    st.metric(
        label="Mean charge",
        value=f"${avg_charges:,.0f}",
        delta=f"${avg_charges - df['charges'].mean():,.0f}" if len(df_filtered) != len(df) else None
    )

with col3:
    median_charges = df_filtered['charges'].median()
    st.metric(
        label="Median charge",
        value=f"${median_charges:,.0f}",
        delta=f"${median_charges - df['charges'].median():,.0f}" if len(df_filtered) != len(df) else None
    )

with col4:
    smoker_pct = (df_filtered['smoker'] == 'yes').sum() / len(df_filtered) * 100 if len(df_filtered) > 0 else 0
    st.metric(
        label="Smoker rate",
        value=f"{smoker_pct:.1f}%",
        delta=f"{smoker_pct - ((df['smoker'] == 'yes').sum() / len(df) * 100):.1f}%" if len(df_filtered) != len(df) else None
    )

st.markdown("---")

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Detailed Analysis", "Regional Analysis", "Insights"])

# ============================================================================
# TAB 1: OVERVIEW
# ============================================================================

with tab1:
    st.header("Distribution of Medical Charges")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Histogram
        fig_hist = px.histogram(
            df_filtered, 
            x='charges', 
            nbins=50,
            title='Distribution of charges',
            labels={'charges': 'Charges ($)', 'count': 'Frequency'},
            color_discrete_sequence=[BLUE]
        )
        fig_hist.add_vline(x=avg_charges, line_dash="dash", line_color="#191919", line_width=1.5,
                          annotation_text=f"Mean: ${avg_charges:,.0f}", annotation_position="top right")
        fig_hist.add_vline(x=median_charges, line_dash="dot", line_color="#191919", line_width=1.5,
                          annotation_text=f"Median: ${median_charges:,.0f}", annotation_position="top left")
        fig_hist.update_layout(height=400, yaxis_title='Policyholders', margin=dict(t=70))
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with col2:
        # Box plot by smoker status
        fig_box = px.box(
            df_filtered,
            x='smoker',
            y='charges',
            color='smoker',
            title='Charges by smoker status',
            labels={'smoker': 'Smoker', 'charges': 'Charges ($)'},
            color_discrete_map=SMOKER_COLORS,
            category_orders=SMOKER_ORDER
        )
        fig_box.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)
    
    # Insights
    st.markdown(f"""
    <div class="insight-box">
        <h3>Key Insights</h3>
        <ul>
            <li>Smokers are charged <strong>{ins['smoker_ratio']:.1f}x more</strong> than non-smokers on average</li>
            <li>The distribution is <strong>right-skewed</strong>, with a long tail of high charges</li>
            <li>The 20% most expensive policyholders account for {ins['top20_cost_share']:.0f}% of total charges</li>
        </ul>
        <p><em>Computed on all {ins['count']:,} policyholders, regardless of filters.</em></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Descriptive statistics
    st.subheader("Descriptive Statistics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Numeric variables**")
        st.dataframe(df_filtered[['age', 'bmi', 'children', 'charges']].describe().round(2))
    
    with col2:
        st.markdown("**Breakdown by sex**")
        sex_counts = df_filtered['sex'].value_counts()
        fig_sex = px.bar(x=sex_counts.values, y=sex_counts.index, orientation='h', text=sex_counts.values,
                         labels={'x': 'Policyholders', 'y': ''}, color_discrete_sequence=[BLUE])
        fig_sex.update_layout(height=260, margin=dict(t=10))
        st.plotly_chart(fig_sex, use_container_width=True)
    
    with col3:
        st.markdown("**Breakdown by region**")
        region_counts = df_filtered['region'].value_counts()
        fig_region_pie = px.bar(x=region_counts.values, y=region_counts.index, orientation='h', text=region_counts.values,
                                labels={'x': 'Policyholders', 'y': ''}, color_discrete_sequence=[BLUE])
        fig_region_pie.update_layout(height=260, margin=dict(t=10))
        st.plotly_chart(fig_region_pie, use_container_width=True)

# ============================================================================
# TAB 2: DETAILED ANALYSIS
# ============================================================================

with tab2:
    st.header("Relationships Between Variables")
    
    # Scatter plots
    col1, col2 = st.columns(2)
    
    with col1:
        fig_age = px.scatter(
            df_filtered,
            x='age',
            y='charges',
            color='smoker',
            size='bmi',
            hover_data=['sex', 'region', 'children'],
            title='Age vs charges (marker size = BMI)',
            labels={'age': 'Age', 'charges': 'Charges ($)', 'smoker': 'Smoker'},
            color_discrete_map=SMOKER_COLORS,
            category_orders=SMOKER_ORDER
        )
        fig_age.update_layout(height=500)
        st.plotly_chart(fig_age, use_container_width=True)
    
    with col2:
        fig_bmi = px.scatter(
            df_filtered,
            x='bmi',
            y='charges',
            color='smoker',
            size='age',
            hover_data=['sex', 'region', 'children'],
            title='BMI vs charges (marker size = age)',
            labels={'bmi': 'BMI', 'charges': 'Charges ($)', 'smoker': 'Smoker'},
            color_discrete_map=SMOKER_COLORS,
            category_orders=SMOKER_ORDER
        )
        fig_bmi.update_layout(height=500)
        st.plotly_chart(fig_bmi, use_container_width=True)
    
    # Correlation matrix
    st.subheader("Correlation Matrix")
    
    numeric_cols = ['age', 'bmi', 'children', 'charges']
    corr_matrix = df_filtered[numeric_cols].corr()
    
    fig_corr = px.imshow(
        corr_matrix,
        text_auto='.3f',
        aspect='auto',
        color_continuous_scale=DIVERGING_SCALE,
        zmin=-1,
        zmax=1,
        title='Correlations between numeric variables'
    )
    fig_corr.update_layout(height=400)
    st.plotly_chart(fig_corr, use_container_width=True)
    
    # Violin plots
    st.subheader("Distributions by Category")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_violin_age = px.box(
            df_filtered,
            x='age_category',
            y='charges',
            color='smoker',
            title='Distribution by age category',
            labels={'age_category': 'Age category', 'charges': 'Charges ($)', 'smoker': 'Smoker'},
            color_discrete_map=SMOKER_COLORS,
            category_orders=SMOKER_ORDER
        )
        fig_violin_age.update_layout(height=400)
        st.plotly_chart(fig_violin_age, use_container_width=True)
    
    with col2:
        fig_violin_bmi = px.box(
            df_filtered,
            x='bmi_category',
            y='charges',
            color='smoker',
            title='Distribution by BMI category',
            labels={'bmi_category': 'BMI category', 'charges': 'Charges ($)', 'smoker': 'Smoker'},
            color_discrete_map=SMOKER_COLORS,
            category_orders=SMOKER_ORDER
        )
        fig_violin_bmi.update_layout(height=400)
        st.plotly_chart(fig_violin_bmi, use_container_width=True)

# ============================================================================
# TAB 3: REGIONAL ANALYSIS
# ============================================================================

with tab3:
    st.header("Analysis by Region")
    
    # Mean charges by region
    region_stats = df_filtered.groupby('region')['charges'].agg(['mean', 'median', 'count']).reset_index()
    region_stats.columns = ['region', 'mean_charges', 'median_charges', 'count']
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_region_bar = px.bar(
            region_stats,
            x='region',
            y='mean_charges',
            title='Mean charges by region',
            labels={'region': 'Region', 'mean_charges': 'Mean charge ($)'},
            color_discrete_sequence=[BLUE]
        )
        fig_region_bar.update_layout(height=400)
        st.plotly_chart(fig_region_bar, use_container_width=True)
    
    with col2:
        # Heatmap region x smoker
        pivot_region_smoker = df_filtered.pivot_table(
            values='charges',
            index='region',
            columns='smoker',
            aggfunc='mean'
        )
        
        fig_heatmap = px.imshow(
            pivot_region_smoker,
            text_auto='$,.0f',
            aspect='auto',
            color_continuous_scale=BLUE_SCALE,
            title='Mean charges: region x smoker status',
            labels={'x': 'Smoker', 'y': 'Region', 'color': 'Charges ($)'}
        )
        fig_heatmap.update_layout(height=400)
        st.plotly_chart(fig_heatmap, use_container_width=True)
    
    # Summary table
    st.subheader("Summary Table by Region")
    
    region_summary = df_filtered.groupby('region').agg({
        'charges': ['mean', 'median', 'min', 'max'],
        'age': 'mean',
        'bmi': 'mean',
        'smoker': lambda x: (x == 'yes').sum() / len(x) * 100
    }).round(2)
    
    region_summary.columns = ['Mean charge', 'Median charge', 'Min charge', 'Max charge', 'Mean age', 'Mean BMI', '% smokers']
    st.dataframe(region_summary.style.format({
        'Mean charge': '${:,.0f}',
        'Median charge': '${:,.0f}',
        'Min charge': '${:,.0f}',
        'Max charge': '${:,.0f}',
        'Mean age': '{:.1f}',
        'Mean BMI': '{:.1f}',
        '% smokers': '{:.1f}%'
    }))

# ============================================================================
# TAB 4: INSIGHTS AND RECOMMENDATIONS
# ============================================================================

with tab4:
    st.header("Key Insights and Recommendations")
    
    st.caption(f"Figures computed on all {ins['count']:,} policyholders, regardless of filters. "
               "These are associations observed in the data: they do not establish cause and effect.")

    # Factors studied
    st.subheader("Factors Studied")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        corr = ins['correlations']
        factors_data = {
            'Factor': ['Smoker status', 'Age', 'BMI', 'Number of children'],
            'Correlation': [
                f"{corr['smoker']:.3f}", f"{corr['age']:.3f}", f"{corr['bmi']:.3f}", f"{corr['children']:.3f}"
            ]
        }
        st.dataframe(pd.DataFrame(factors_data), use_container_width=True, hide_index=True)
        st.caption("Correlation with charges. Region is a categorical variable: see the gap between regions alongside.")
    
    with col2:
        st.markdown(f"""
        **Smoker status** (observed gap: +\\${ins['smoker_gap']:,.0f} / +{ins['smoker_gap_pct']:.0f}%)
        - Smokers are charged {ins['smoker_ratio']:.1f}x more on average
        - They are {ins['smoker_population_share']:.1f}% of policyholders and {ins['smoker_cost_share']:.0f}% of total charges
        
        **Age** (increase: +{ins['age_progression_pct']:.0f}%)
        - Mean charge of the {ins['oldest_age_category']} age group compared with the {ins['youngest_age_category']} group
        
        **BMI** (obesity: +{ins['obesity_gap_pct']:.0f}%)
        - Mean charge with a BMI of 30 or more, compared with the other policyholders
        - Among smokers: \\${ins['smoker_obese_mean']:,.0f} with obesity, \\${ins['smoker_not_obese_mean']:,.0f} without
        
        **Region** (gap: \\${ins['region_gap']:,.0f})
        - {ins['most_expensive_region'].capitalize()}: highest mean charge
        - {ins['least_expensive_region'].capitalize()}: lowest mean charge
        
        **Number of children**
        - Very weak correlation ({corr['children']:.3f})
        """)
    
    # Recommendations
    st.subheader("Suggested Actions")
    
    recommendations = pd.DataFrame({
        'Suggestion': [
            'Smoker-specific pricing',
            'Smoking cessation programmes',
            'Weight management support',
            'Regional adjustments',
            'Offers for low-risk profiles'
        ],
        'Priority': ['High', 'High', 'Medium', 'Medium', 'High']
    })
    
    st.dataframe(recommendations, use_container_width=True, hide_index=True)
    
    # Risk profiles
    st.subheader("Risk Profiles")
    
    def profile_charges(key):
        p = ins['profiles'][key]
        return (f"- Observed charges: \\${p['min']:,.0f} to \\${p['max']:,.0f} "
                f"(median \\${p['median']:,.0f}, {p['count']} policyholders)")

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        **High risk**
        - Smoker: yes
        - Age: over 45
        - BMI: over 30
        {profile_charges('high')}
        - Suggested action: higher premiums
        """)
    
    with col2:
        st.markdown(f"""
        **Moderate risk**
        - Smoker: no
        - Age: 35 to 50 (inclusive)
        - BMI: 25 to 35 (inclusive)
        {profile_charges('moderate')}
        - Suggested action: standard premiums
        """)
    
    with col3:
        st.markdown(f"""
        **Low risk**
        - Smoker: no
        - Age: under 35
        - BMI: 18.5 ≤ BMI < 25
        {profile_charges('low')}
        - Suggested action: attractive premiums
        """)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.caption(f"Data: Medical Cost Personal Datasets ({ins['count']:,} policyholders after cleaning). "
           "Built for a two-day hackathon in October 2025, maintained since.")
