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
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# CUSTOM CSS STYLES
# ============================================================================

st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .insight-box {
        background: #e3f2fd;
        border-left: 4px solid #2196f3;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        padding: 0 2rem;
        font-size: 1.1rem;
    }
</style>
""", unsafe_allow_html=True)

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

st.markdown('<h1 class="main-header">📊 Medical Insurance Cost Analysis</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Hackathon Subject 2 - Medical Cost Personal Datasets | Interactive Streamlit dashboard</p>', unsafe_allow_html=True)

# ============================================================================
# SIDEBAR - FILTERS
# ============================================================================

st.sidebar.header("🔍 Filters")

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

# ============================================================================
# MAIN KPIS
# ============================================================================

st.header("📈 Key Figures")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="👥 Policyholders",
        value=f"{len(df_filtered):,}",
        delta=f"{len(df_filtered) - len(df):,}" if len(df_filtered) != len(df) else None
    )

with col2:
    avg_charges = df_filtered['charges'].mean()
    st.metric(
        label="💰 Mean charge",
        value=f"${avg_charges:,.0f}",
        delta=f"${avg_charges - df['charges'].mean():,.0f}" if len(df_filtered) != len(df) else None
    )

with col3:
    median_charges = df_filtered['charges'].median()
    st.metric(
        label="📊 Median charge",
        value=f"${median_charges:,.0f}",
        delta=f"${median_charges - df['charges'].median():,.0f}" if len(df_filtered) != len(df) else None
    )

with col4:
    smoker_pct = (df_filtered['smoker'] == 'yes').sum() / len(df_filtered) * 100 if len(df_filtered) > 0 else 0
    st.metric(
        label="🚬 Smoker rate",
        value=f"{smoker_pct:.1f}%",
        delta=f"{smoker_pct - ((df['smoker'] == 'yes').sum() / len(df) * 100):.1f}%" if len(df_filtered) != len(df) else None
    )

st.markdown("---")

# ============================================================================
# MAIN TABS
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🔍 Detailed Analysis", "🗺️ Regional Analysis", "💡 Insights"])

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
            color_discrete_sequence=['#1f77b4']
        )
        fig_hist.add_vline(x=avg_charges, line_dash="dash", line_color="red", 
                          annotation_text=f"Mean: ${avg_charges:,.0f}")
        fig_hist.add_vline(x=median_charges, line_dash="dash", line_color="green",
                          annotation_text=f"Median: ${median_charges:,.0f}")
        fig_hist.update_layout(height=400)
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
            color_discrete_map={'yes': '#d62728', 'no': '#2ca02c'}
        )
        fig_box.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)
    
    # Insights
    st.markdown(f"""
    <div class="insight-box">
        <h3>💡 Key Insights</h3>
        <ul>
            <li>Smokers are charged <strong>{ins['smoker_ratio']:.1f}x more</strong> than non-smokers on average</li>
            <li>The distribution is <strong>right-skewed</strong>, with a long tail of high charges</li>
            <li>The 20% most expensive policyholders account for {ins['top20_cost_share']:.0f}% of total charges</li>
        </ul>
        <p><em>Computed on all {ins['count']:,} policyholders, regardless of filters.</em></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Descriptive statistics
    st.subheader("📊 Descriptive Statistics")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Numeric variables**")
        st.dataframe(df_filtered[['age', 'bmi', 'children', 'charges']].describe().round(2))
    
    with col2:
        st.markdown("**Breakdown by sex**")
        sex_counts = df_filtered['sex'].value_counts()
        fig_sex = px.pie(values=sex_counts.values, names=sex_counts.index, title='Breakdown by sex')
        st.plotly_chart(fig_sex, use_container_width=True)
    
    with col3:
        st.markdown("**Breakdown by region**")
        region_counts = df_filtered['region'].value_counts()
        fig_region_pie = px.pie(values=region_counts.values, names=region_counts.index, title='Breakdown by region')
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
            color_discrete_map={'yes': '#d62728', 'no': '#2ca02c'}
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
            color_discrete_map={'yes': '#d62728', 'no': '#2ca02c'}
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
        color_continuous_scale='RdBu',
        color_continuous_midpoint=0,
        title='Correlations between numeric variables'
    )
    fig_corr.update_layout(height=400)
    st.plotly_chart(fig_corr, use_container_width=True)
    
    # Violin plots
    st.subheader("Distributions by Category")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_violin_age = px.violin(
            df_filtered,
            x='age_category',
            y='charges',
            color='smoker',
            box=True,
            title='Distribution by age category',
            labels={'age_category': 'Age category', 'charges': 'Charges ($)', 'smoker': 'Smoker'},
            color_discrete_map={'yes': '#d62728', 'no': '#2ca02c'}
        )
        fig_violin_age.update_layout(height=400)
        st.plotly_chart(fig_violin_age, use_container_width=True)
    
    with col2:
        fig_violin_bmi = px.violin(
            df_filtered,
            x='bmi_category',
            y='charges',
            color='smoker',
            box=True,
            title='Distribution by BMI category',
            labels={'bmi_category': 'BMI category', 'charges': 'Charges ($)', 'smoker': 'Smoker'},
            color_discrete_map={'yes': '#d62728', 'no': '#2ca02c'}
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
            color='mean_charges',
            color_continuous_scale='Blues'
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
            text_auto='$.0f',
            aspect='auto',
            color_continuous_scale='YlOrRd',
            title='Mean charges: region x smoker status',
            labels={'x': 'Smoker', 'y': 'Region', 'color': 'Charges ($)'}
        )
        fig_heatmap.update_layout(height=400)
        st.plotly_chart(fig_heatmap, use_container_width=True)
    
    # Summary table
    st.subheader("📊 Summary Table by Region")
    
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
    st.header("💡 Key Insights and Recommendations")
    
    st.caption(f"Figures computed on all {ins['count']:,} policyholders, regardless of filters. "
               "These are associations observed in the data: they do not establish cause and effect.")

    # Factors studied
    st.subheader("🎯 Factors Studied")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        corr = ins['correlations']
        factors_data = {
            'Factor': ['Smoker status', 'Age', 'BMI', 'Number of children'],
            'Correlation with charges': [
                f"{corr['smoker']:.3f}", f"{corr['age']:.3f}", f"{corr['bmi']:.3f}", f"{corr['children']:.3f}"
            ]
        }
        st.dataframe(pd.DataFrame(factors_data), use_container_width=True)
        st.caption("Region is a categorical variable: see the gap between regions alongside.")
    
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
    st.subheader("🚀 Suggested Actions")
    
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
    
    st.dataframe(recommendations, use_container_width=True)
    
    # Risk profiles
    st.subheader("🎯 Risk Profiles")
    
    def profile_charges(key):
        p = ins['profiles'][key]
        return (f"- Observed charges: \\${p['min']:,.0f} to \\${p['max']:,.0f} "
                f"(median \\${p['median']:,.0f}, {p['count']} policyholders)")

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        **🔴 High risk**
        - Smoker: yes
        - Age: over 45
        - BMI: over 30
        {profile_charges('high')}
        - Suggested action: higher premiums
        """)
    
    with col2:
        st.markdown(f"""
        **🟡 Moderate risk**
        - Smoker: no
        - Age: 35 to 50 (inclusive)
        - BMI: 25 to 35 (inclusive)
        {profile_charges('moderate')}
        - Suggested action: standard premiums
        """)
    
    with col3:
        st.markdown(f"""
        **🟢 Low risk**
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
st.markdown(f"""
<div style="text-align: center; color: #666; padding: 2rem 0;">
    <p><strong>Interactive Streamlit dashboard</strong> | Hackathon Subject 2: Analyzing Medical Insurance Costs</p>
    <p>Data: Medical Cost Personal Datasets ({ins['count']:,} policyholders after cleaning) | © 2025</p>
</div>
""", unsafe_allow_html=True)

