"""
DASHBOARD STREAMLIT - ANALYSE DES COÛTS D'ASSURANCE MÉDICALE
==============================================================

Application web interactive créée avec Streamlit.

Pour lancer l'application:
    streamlit run dashboard_app.py

Auteur: Data Analysis Team
Date: Octobre 2025
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np

from insights import compute_insights

# ============================================================================
# CONFIGURATION DE LA PAGE
# ============================================================================

st.set_page_config(
    page_title="Dashboard Assurance Médicale",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# STYLES CSS PERSONNALISÉS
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
# CHARGEMENT DES DONNÉES
# ============================================================================

@st.cache_data
def load_data():
    """Charge et met en cache les données"""
    df = pd.read_csv('data/insurance_clean.csv')
    return df

# Charger les données
df = load_data()

# Chiffres cités dans les textes: calculés sur l'ensemble des données, hors filtres
ins = compute_insights(df)

# ============================================================================
# HEADER
# ============================================================================

st.markdown('<h1 class="main-header">📊 Dashboard Analyse des Coûts d\'Assurance Médicale</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Hackathon Subject 2 - Medical Cost Personal Datasets | Dashboard Interactif Streamlit</p>', unsafe_allow_html=True)

# ============================================================================
# SIDEBAR - FILTRES
# ============================================================================

st.sidebar.header("🔍 Filtres")

# Filtre Statut Fumeur
smoker_filter = st.sidebar.multiselect(
    "Statut Fumeur",
    options=df['smoker'].unique(),
    default=df['smoker'].unique()
)

# Filtre Région
region_filter = st.sidebar.multiselect(
    "Région",
    options=df['region'].unique(),
    default=df['region'].unique()
)

# Filtre Sexe
sex_filter = st.sidebar.multiselect(
    "Sexe",
    options=df['sex'].unique(),
    default=df['sex'].unique()
)

# Filtre Âge
age_range = st.sidebar.slider(
    "Tranche d'Âge",
    min_value=int(df['age'].min()),
    max_value=int(df['age'].max()),
    value=(int(df['age'].min()), int(df['age'].max()))
)

# Filtre BMI
bmi_range = st.sidebar.slider(
    "Tranche de BMI",
    min_value=float(df['bmi'].min()),
    max_value=float(df['bmi'].max()),
    value=(float(df['bmi'].min()), float(df['bmi'].max()))
)

# Appliquer les filtres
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
st.sidebar.markdown(f"**Données affichées:** {len(df_filtered):,} / {len(df):,} observations")

# ============================================================================
# KPIS PRINCIPAUX
# ============================================================================

st.header("📈 Indicateurs Clés de Performance")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        label="👥 Total Assurés",
        value=f"{len(df_filtered):,}",
        delta=f"{len(df_filtered) - len(df):,}" if len(df_filtered) != len(df) else None
    )

with col2:
    avg_charges = df_filtered['charges'].mean()
    st.metric(
        label="💰 Charge Moyenne",
        value=f"${avg_charges:,.0f}",
        delta=f"${avg_charges - df['charges'].mean():,.0f}" if len(df_filtered) != len(df) else None
    )

with col3:
    median_charges = df_filtered['charges'].median()
    st.metric(
        label="📊 Charge Médiane",
        value=f"${median_charges:,.0f}",
        delta=f"${median_charges - df['charges'].median():,.0f}" if len(df_filtered) != len(df) else None
    )

with col4:
    smoker_pct = (df_filtered['smoker'] == 'yes').sum() / len(df_filtered) * 100 if len(df_filtered) > 0 else 0
    st.metric(
        label="🚬 Taux Fumeurs",
        value=f"{smoker_pct:.1f}%",
        delta=f"{smoker_pct - ((df['smoker'] == 'yes').sum() / len(df) * 100):.1f}%" if len(df_filtered) != len(df) else None
    )

st.markdown("---")

# ============================================================================
# ONGLETS PRINCIPAUX
# ============================================================================

tab1, tab2, tab3, tab4 = st.tabs(["📊 Vue d'Ensemble", "🔍 Analyse Détaillée", "🗺️ Analyse Régionale", "💡 Insights"])

# ============================================================================
# ONGLET 1: VUE D'ENSEMBLE
# ============================================================================

with tab1:
    st.header("Distribution des Charges Médicales")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Histogramme
        fig_hist = px.histogram(
            df_filtered, 
            x='charges', 
            nbins=50,
            title='Distribution des Charges',
            labels={'charges': 'Charges ($)', 'count': 'Fréquence'},
            color_discrete_sequence=['#1f77b4']
        )
        fig_hist.add_vline(x=avg_charges, line_dash="dash", line_color="red", 
                          annotation_text=f"Moyenne: ${avg_charges:,.0f}")
        fig_hist.add_vline(x=median_charges, line_dash="dash", line_color="green",
                          annotation_text=f"Médiane: ${median_charges:,.0f}")
        fig_hist.update_layout(height=400)
        st.plotly_chart(fig_hist, use_container_width=True)
    
    with col2:
        # Box plot par statut fumeur
        fig_box = px.box(
            df_filtered,
            x='smoker',
            y='charges',
            color='smoker',
            title='Impact du Statut Fumeur',
            labels={'smoker': 'Statut Fumeur', 'charges': 'Charges ($)'},
            color_discrete_map={'yes': '#d62728', 'no': '#2ca02c'}
        )
        fig_box.update_layout(height=400, showlegend=False)
        st.plotly_chart(fig_box, use_container_width=True)
    
    # Insights
    st.markdown(f"""
    <div class="insight-box">
        <h3>💡 Insights Clés</h3>
        <ul>
            <li>Les fumeurs coûtent <strong>{ins['smoker_ratio']:.1f}x plus cher</strong> que les non-fumeurs</li>
            <li>La distribution est <strong>asymétrique</strong> avec une longue queue à droite</li>
            <li>Les 20% d'assurés les plus coûteux génèrent {ins['top20_cost_share']:.0f}% des coûts totaux</li>
        </ul>
        <p><em>Calculé sur l'ensemble des {ins['count']:,} assurés, hors filtres.</em></p>
    </div>
    """, unsafe_allow_html=True)
    
    # Statistiques descriptives
    st.subheader("📊 Statistiques Descriptives")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("**Variables Numériques**")
        st.dataframe(df_filtered[['age', 'bmi', 'children', 'charges']].describe().round(2))
    
    with col2:
        st.markdown("**Répartition par Sexe**")
        sex_counts = df_filtered['sex'].value_counts()
        fig_sex = px.pie(values=sex_counts.values, names=sex_counts.index, title='Répartition par Sexe')
        st.plotly_chart(fig_sex, use_container_width=True)
    
    with col3:
        st.markdown("**Répartition par Région**")
        region_counts = df_filtered['region'].value_counts()
        fig_region_pie = px.pie(values=region_counts.values, names=region_counts.index, title='Répartition par Région')
        st.plotly_chart(fig_region_pie, use_container_width=True)

# ============================================================================
# ONGLET 2: ANALYSE DÉTAILLÉE
# ============================================================================

with tab2:
    st.header("Relations entre Variables")
    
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
            title='Relation Âge - Charges (taille = BMI)',
            labels={'age': 'Âge', 'charges': 'Charges ($)', 'smoker': 'Fumeur'},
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
            title='Relation BMI - Charges (taille = Âge)',
            labels={'bmi': 'BMI', 'charges': 'Charges ($)', 'smoker': 'Fumeur'},
            color_discrete_map={'yes': '#d62728', 'no': '#2ca02c'}
        )
        fig_bmi.update_layout(height=500)
        st.plotly_chart(fig_bmi, use_container_width=True)
    
    # Matrice de corrélation
    st.subheader("Matrice de Corrélation")
    
    numeric_cols = ['age', 'bmi', 'children', 'charges']
    corr_matrix = df_filtered[numeric_cols].corr()
    
    fig_corr = px.imshow(
        corr_matrix,
        text_auto='.3f',
        aspect='auto',
        color_continuous_scale='RdBu',
        color_continuous_midpoint=0,
        title='Corrélations entre Variables Numériques'
    )
    fig_corr.update_layout(height=400)
    st.plotly_chart(fig_corr, use_container_width=True)
    
    # Violin plots
    st.subheader("Distributions par Catégories")
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_violin_age = px.violin(
            df_filtered,
            x='age_category',
            y='charges',
            color='smoker',
            box=True,
            title='Distribution par Catégorie d\'Âge',
            labels={'age_category': 'Catégorie d\'Âge', 'charges': 'Charges ($)'},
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
            title='Distribution par Catégorie de BMI',
            labels={'bmi_category': 'Catégorie de BMI', 'charges': 'Charges ($)'},
            color_discrete_map={'yes': '#d62728', 'no': '#2ca02c'}
        )
        fig_violin_bmi.update_layout(height=400)
        st.plotly_chart(fig_violin_bmi, use_container_width=True)

# ============================================================================
# ONGLET 3: ANALYSE RÉGIONALE
# ============================================================================

with tab3:
    st.header("Analyse par Région")
    
    # Charges moyennes par région
    region_stats = df_filtered.groupby('region')['charges'].agg(['mean', 'median', 'count']).reset_index()
    region_stats.columns = ['region', 'mean_charges', 'median_charges', 'count']
    
    col1, col2 = st.columns(2)
    
    with col1:
        fig_region_bar = px.bar(
            region_stats,
            x='region',
            y='mean_charges',
            title='Charges Moyennes par Région',
            labels={'region': 'Région', 'mean_charges': 'Charge Moyenne ($)'},
            color='mean_charges',
            color_continuous_scale='Blues'
        )
        fig_region_bar.update_layout(height=400)
        st.plotly_chart(fig_region_bar, use_container_width=True)
    
    with col2:
        # Heatmap Région × Fumeur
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
            title='Charges Moyennes: Région × Statut Fumeur',
            labels={'x': 'Statut Fumeur', 'y': 'Région', 'color': 'Charges ($)'}
        )
        fig_heatmap.update_layout(height=400)
        st.plotly_chart(fig_heatmap, use_container_width=True)
    
    # Tableau récapitulatif
    st.subheader("📊 Tableau Récapitulatif par Région")
    
    region_summary = df_filtered.groupby('region').agg({
        'charges': ['mean', 'median', 'min', 'max'],
        'age': 'mean',
        'bmi': 'mean',
        'smoker': lambda x: (x == 'yes').sum() / len(x) * 100
    }).round(2)
    
    region_summary.columns = ['Charge Moyenne', 'Charge Médiane', 'Charge Min', 'Charge Max', 'Âge Moyen', 'BMI Moyen', '% Fumeurs']
    st.dataframe(region_summary.style.format({
        'Charge Moyenne': '${:,.0f}',
        'Charge Médiane': '${:,.0f}',
        'Charge Min': '${:,.0f}',
        'Charge Max': '${:,.0f}',
        'Âge Moyen': '{:.1f}',
        'BMI Moyen': '{:.1f}',
        '% Fumeurs': '{:.1f}%'
    }))

# ============================================================================
# ONGLET 4: INSIGHTS ET RECOMMANDATIONS
# ============================================================================

with tab4:
    st.header("💡 Insights Clés et Recommandations")
    
    st.caption(f"Chiffres calculés sur l'ensemble des {ins['count']:,} assurés, hors filtres. "
               "Associations observées dans les données: elles ne démontrent pas un lien de cause à effet.")

    # Facteurs étudiés
    st.subheader("🎯 Facteurs Étudiés")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        corr = ins['correlations']
        factors_data = {
            'Facteur': ['Statut Fumeur', 'Âge', 'BMI', 'Nombre d\'Enfants'],
            'Corrélation avec les charges': [
                f"{corr['smoker']:.3f}", f"{corr['age']:.3f}", f"{corr['bmi']:.3f}", f"{corr['children']:.3f}"
            ]
        }
        st.dataframe(pd.DataFrame(factors_data), use_container_width=True)
        st.caption("La région est une variable catégorielle: voir l'écart entre régions ci-contre.")
    
    with col2:
        st.markdown(f"""
        **Statut Fumeur** (Écart observé: +\\${ins['smoker_gap']:,.0f} / +{ins['smoker_gap_pct']:.0f}%)
        - Les fumeurs coûtent {ins['smoker_ratio']:.1f}x plus cher
        - Représentent {ins['smoker_population_share']:.1f}% de la population mais {ins['smoker_cost_share']:.0f}% des coûts
        
        **Âge** (Progression: +{ins['age_progression_pct']:.0f}%)
        - Charge moyenne des {ins['oldest_age_category']} ans comparée à celle des {ins['youngest_age_category']} ans
        
        **BMI** (Obésité: +{ins['obesity_gap_pct']:.0f}%)
        - Charge moyenne avec un IMC de 30 ou plus, comparée au reste des assurés
        - Chez les fumeurs: \\${ins['smoker_obese_mean']:,.0f} avec obésité, \\${ins['smoker_not_obese_mean']:,.0f} sans
        
        **Région** (Écart: \\${ins['region_gap']:,.0f})
        - {ins['most_expensive_region'].capitalize()}: charge moyenne la plus élevée
        - {ins['least_expensive_region'].capitalize()}: charge moyenne la plus basse
        
        **Nombre d'Enfants**
        - Corrélation très faible ({corr['children']:.3f})
        """)
    
    # Recommandations
    st.subheader("🚀 Recommandations Stratégiques")
    
    recommendations = pd.DataFrame({
        'Recommandation': [
            'Tarification différenciée fumeurs',
            'Programmes anti-tabac',
            'Gestion du poids',
            'Ajustements régionaux',
            'Offres bas risque'
        ],
        'Priorité': ['Haute', 'Haute', 'Moyenne', 'Moyenne', 'Haute']
    })
    
    st.dataframe(recommendations, use_container_width=True)
    
    # Profils à risque
    st.subheader("🎯 Profils à Risque Identifiés")
    
    def profile_charges(key):
        p = ins['profiles'][key]
        return (f"- Charges observées: \\${p['min']:,.0f} à \\${p['max']:,.0f} "
                f"(médiane \\${p['median']:,.0f}, {p['count']} assurés)")

    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        **🔴 Haut Risque**
        - Fumeur: OUI
        - Âge: > 45 ans
        - IMC: > 30
        {profile_charges('high')}
        - Action: Primes majorées
        """)
    
    with col2:
        st.markdown(f"""
        **🟡 Risque Modéré**
        - Fumeur: NON
        - Âge: 35-50 ans (bornes incluses)
        - IMC: 25-35 (bornes incluses)
        {profile_charges('moderate')}
        - Action: Primes standard
        """)
    
    with col3:
        st.markdown(f"""
        **🟢 Bas Risque**
        - Fumeur: NON
        - Âge: < 35 ans
        - IMC: 18.5 ≤ IMC < 25
        {profile_charges('low')}
        - Action: Primes attractives
        """)

# ============================================================================
# FOOTER
# ============================================================================

st.markdown("---")
st.markdown(f"""
<div style="text-align: center; color: #666; padding: 2rem 0;">
    <p><strong>Dashboard Interactif Streamlit</strong> | Hackathon Subject 2: Analyzing Medical Insurance Costs</p>
    <p>Données: Medical Cost Personal Datasets ({ins['count']:,} observations après nettoyage) | © 2025</p>
</div>
""", unsafe_allow_html=True)

