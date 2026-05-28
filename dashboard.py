"""
dashboard.py
============
Dashboard interactif Plotly Dash pour l'analyse RFM e-commerce.

Fonctionnalités :
  - 4 KPIs : CA total, Nb clients, Panier moyen, Récence moyenne
  - Graphique 1 : Camembert des segments RFM
  - Graphique 2 : Barres CA + panier moyen par segment
  - Graphique 3 : Évolution mensuelle du CA (courbe)
  - Graphique 4 : Carte géographique des clients (lat/lon par segment)
  - Tableau filtrable des clients avec leurs scores RFM
  - Filtres : Dropdown segment, Dropdown pays

Prérequis : avoir exécuté pipeline.py (table rfm_enrichi remplie)
Lancement  : python dashboard.py  →  http://127.0.0.1:8050

Auteur : Amine Dari
"""

import os
import mysql.connector
import pandas as pd
from dotenv import load_dotenv

import dash
from dash import dcc, html, Input, Output, dash_table
import plotly.express as px
import plotly.graph_objects as go

load_dotenv()

# =============================================================================
# CONNEXION ET CHARGEMENT DES DONNÉES
# =============================================================================

def get_conn():
    """Retourne une connexion MySQL depuis les variables d'environnement."""
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "ecommerce_rfm")
    )


def load_rfm():
    """Charge la table rfm_enrichi dans un DataFrame pandas."""
    conn = get_conn()
    df = pd.read_sql("SELECT * FROM rfm_enrichi", conn)
    conn.close()
    return df


def load_monthly():
    """Charge les ventes mensuelles pour la courbe de tendance."""
    conn = get_conn()
    df = pd.read_sql("""
        SELECT
            DATE_FORMAT(date_commande, '%Y-%m') AS mois,
            COUNT(*) AS nb_commandes,
            ROUND(SUM(montant_total), 2) AS ca_mensuel
        FROM commandes
        WHERE statut = 'livree'
        GROUP BY DATE_FORMAT(date_commande, '%Y-%m')
        ORDER BY mois
    """, conn)
    conn.close()
    return df


# Chargement initial des données
df_rfm     = load_rfm()
df_monthly = load_monthly()

SEGMENTS = ["Tous"] + sorted(df_rfm["segment"].dropna().unique().tolist())
PAYS     = ["Tous"] + sorted(df_rfm["pays_code"].dropna().unique().tolist())

# Couleurs cohérentes avec le pipeline
COLORS = {
    'VIP':          '#2ecc71',
    'Fidele':       '#3498db',
    'A reactiver':  '#f39c12',
    'Endormi':      '#e74c3c',
}

# =============================================================================
# APPLICATION DASH
# =============================================================================

app = dash.Dash(
    __name__,
    title="Dashboard RFM — E-commerce Mode",
    suppress_callback_exceptions=True
)

app.layout = html.Div(
    style={"fontFamily": "Segoe UI, sans-serif", "backgroundColor": "#f4f6f9"},
    children=[

        # ── En-tête ──────────────────────────────────────────────────────────
        html.Div(
            style={"backgroundColor": "#2c3e50", "color": "white",
                   "padding": "22px 40px", "marginBottom": "24px"},
            children=[
                html.H1("📊 Dashboard RFM — E-commerce de Mode",
                        style={"margin": 0, "fontSize": "24px"}),
                html.P("Segmentation clients · Géolocalisation · Data Marketing",
                       style={"margin": "4px 0 0", "opacity": 0.65, "fontSize": "13px"}),
            ]
        ),

        # ── Filtres ──────────────────────────────────────────────────────────
        html.Div(
            style={"display": "flex", "gap": "24px", "padding": "0 40px 20px",
                   "alignItems": "flex-end"},
            children=[
                html.Div([
                    html.Label("Segment", style={"fontWeight": "600", "fontSize": "12px",
                                                  "color": "#666", "display": "block",
                                                  "marginBottom": "5px"}),
                    dcc.Dropdown(
                        id="dd-segment",
                        options=[{"label": s, "value": s} for s in SEGMENTS],
                        value="Tous",
                        clearable=False,
                        style={"width": "200px"}
                    )
                ]),
                html.Div([
                    html.Label("Pays", style={"fontWeight": "600", "fontSize": "12px",
                                               "color": "#666", "display": "block",
                                               "marginBottom": "5px"}),
                    dcc.Dropdown(
                        id="dd-pays",
                        options=[{"label": p, "value": p} for p in PAYS],
                        value="Tous",
                        clearable=False,
                        style={"width": "140px"}
                    )
                ]),
            ]
        ),

        # ── KPIs ─────────────────────────────────────────────────────────────
        html.Div(id="kpis",
                 style={"display": "flex", "gap": "16px", "padding": "0 40px 20px",
                        "flexWrap": "wrap"}),

        # ── Ligne 1 : Camembert + Barres ──────────────────────────────────────
        html.Div(
            style={"display": "flex", "gap": "16px", "padding": "0 40px 16px"},
            children=[
                html.Div(dcc.Graph(id="pie-segments"),
                         style={"flex": 1, "backgroundColor": "white", "borderRadius": "10px",
                                "padding": "12px", "boxShadow": "0 2px 8px rgba(0,0,0,.07)"}),
                html.Div(dcc.Graph(id="bar-segments"),
                         style={"flex": 2, "backgroundColor": "white", "borderRadius": "10px",
                                "padding": "12px", "boxShadow": "0 2px 8px rgba(0,0,0,.07)"}),
            ]
        ),

        # ── Ligne 2 : Courbe mensuelle + Carte ───────────────────────────────
        html.Div(
            style={"display": "flex", "gap": "16px", "padding": "0 40px 16px"},
            children=[
                html.Div(dcc.Graph(id="line-monthly"),
                         style={"flex": 1, "backgroundColor": "white", "borderRadius": "10px",
                                "padding": "12px", "boxShadow": "0 2px 8px rgba(0,0,0,.07)"}),
                html.Div(dcc.Graph(id="map-clients"),
                         style={"flex": 1, "backgroundColor": "white", "borderRadius": "10px",
                                "padding": "12px", "boxShadow": "0 2px 8px rgba(0,0,0,.07)"}),
            ]
        ),

        # ── Tableau filtrable ────────────────────────────────────────────────
        html.Div(
            style={"padding": "0 40px 40px"},
            children=[
                html.Div("Détail des clients", style={"fontWeight": "700", "fontSize": "15px",
                                                       "color": "#2c3e50", "marginBottom": "10px"}),
                html.Div(id="table-clients",
                         style={"backgroundColor": "white", "borderRadius": "10px",
                                "padding": "16px", "boxShadow": "0 2px 8px rgba(0,0,0,.07)"}),
            ]
        ),
    ]
)

# =============================================================================
# CALLBACK PRINCIPAL
# =============================================================================

@app.callback(
    Output("kpis",          "children"),
    Output("pie-segments",  "figure"),
    Output("bar-segments",  "figure"),
    Output("line-monthly",  "figure"),
    Output("map-clients",   "figure"),
    Output("table-clients", "children"),
    Input("dd-segment",     "value"),
    Input("dd-pays",        "value"),
)
def update_all(segment, pays):
    """
    Met à jour l'ensemble du dashboard lorsque l'utilisateur
    change un filtre (segment ou pays).
    """
    # ── Filtrage ──────────────────────────────────────────────────────────────
    df = df_rfm.copy()
    if segment != "Tous":
        df = df[df["segment"] == segment]
    if pays != "Tous":
        df = df[df["pays_code"] == pays]

    # ── KPIs ──────────────────────────────────────────────────────────────────
    ca_total     = df["montant_total"].sum()
    nb_clients   = len(df)
    panier_moyen = df["montant_total"].mean() if nb_clients > 0 else 0
    recence_moy  = df["recence_jours"].mean() if nb_clients > 0 else 0

    def kpi(title, value, color, icon):
        return html.Div(
            style={"backgroundColor": "white", "borderRadius": "10px",
                   "padding": "16px 20px", "flex": 1, "minWidth": "140px",
                   "boxShadow": "0 2px 8px rgba(0,0,0,.07)",
                   "borderLeft": f"5px solid {color}"},
            children=[
                html.Div(f"{icon}  {title}", style={"fontSize": "11px", "color": "#999",
                                                      "textTransform": "uppercase",
                                                      "letterSpacing": "0.5px",
                                                      "marginBottom": "6px"}),
                html.Div(value, style={"fontSize": "24px", "fontWeight": "700",
                                       "color": "#2c3e50"}),
            ]
        )

    kpis = [
        kpi("CA Total",        f"{ca_total:,.0f} €",     "#2ecc71", "💰"),
        kpi("Clients",         f"{nb_clients}",           "#3498db", "👥"),
        kpi("Panier Moyen",    f"{panier_moyen:,.0f} €", "#9b59b6", "🛒"),
        kpi("Récence Moy.",    f"{recence_moy:.0f} j",   "#e67e22", "📅"),
    ]

    # ── Camembert : segments ──────────────────────────────────────────────────
    counts = df["segment"].value_counts().reset_index()
    counts.columns = ["segment", "n"]
    fig_pie = px.pie(
        counts, names="segment", values="n",
        color="segment", color_discrete_map=COLORS,
        title="Répartition des segments", hole=0.4
    )
    fig_pie.update_traces(textposition="inside", textinfo="percent+label")
    fig_pie.update_layout(showlegend=False, margin=dict(t=45, b=5, l=5, r=5),
                          paper_bgcolor="white")

    # ── Barres : CA + panier moyen ────────────────────────────────────────────
    seg_agg = (
        df.groupby("segment")
        .agg(ca=("montant_total", "sum"),
             panier=("montant_total", "mean"),
             n=("nom", "count"))
        .reset_index()
        .sort_values("ca", ascending=False)
    )
    fig_bar = go.Figure()
    fig_bar.add_trace(go.Bar(
        x=seg_agg["segment"], y=seg_agg["ca"],
        name="CA Total (€)",
        marker_color=[COLORS.get(s, "#95a5a6") for s in seg_agg["segment"]],
        text=seg_agg["n"].apply(lambda x: f"{x} clients"),
        textposition="outside"
    ))
    fig_bar.add_trace(go.Scatter(
        x=seg_agg["segment"], y=seg_agg["panier"],
        name="Panier moyen (€)", mode="markers",
        marker=dict(size=12, color="white", line=dict(color="#2c3e50", width=2)),
        yaxis="y2"
    ))
    fig_bar.update_layout(
        title="CA et panier moyen par segment",
        yaxis=dict(title="CA Total (€)", gridcolor="#f0f0f0"),
        yaxis2=dict(title="Panier moyen (€)", overlaying="y", side="right"),
        legend=dict(orientation="h", y=1.1),
        paper_bgcolor="white", plot_bgcolor="white",
        margin=dict(t=55, b=60, l=10, r=10), xaxis_tickangle=-20
    )

    # ── Courbe mensuelle ──────────────────────────────────────────────────────
    fig_line = go.Figure()
    fig_line.add_trace(go.Scatter(
        x=df_monthly["mois"], y=df_monthly["ca_mensuel"],
        mode="lines+markers", name="CA mensuel",
        line=dict(color="#3498db", width=3),
        fill="tozeroy", fillcolor="rgba(52,152,219,0.1)"
    ))
    fig_line.add_trace(go.Bar(
        x=df_monthly["mois"], y=df_monthly["nb_commandes"],
        name="Commandes", marker_color="rgba(46,204,113,0.5)",
        yaxis="y2"
    ))
    fig_line.update_layout(
        title="Évolution mensuelle du CA",
        yaxis=dict(title="CA (€)", gridcolor="#f0f0f0"),
        yaxis2=dict(title="Nb commandes", overlaying="y", side="right"),
        paper_bgcolor="white", plot_bgcolor="white",
        legend=dict(orientation="h", y=1.1),
        margin=dict(t=55, b=40, l=10, r=10)
    )

    # ── Carte géographique ────────────────────────────────────────────────────
    # On utilise les coordonnées lat/lon enrichies via Nominatim dans le pipeline.
    # px.scatter_geo() place des points sur une vraie carte du monde.
    df_geo = df[df["lat"].notna() & df["lon"].notna()]
    fig_map = px.scatter_geo(
        df_geo,
        lat="lat", lon="lon",
        color="segment",
        color_discrete_map=COLORS,
        hover_name="nom",
        hover_data={"ville": True, "pays_code": True,
                    "montant_total": True, "segment": True,
                    "lat": False, "lon": False},
        size="montant_total",
        size_max=20,
        title="Carte des clients par segment",
        projection="natural earth"
    )
    fig_map.update_geos(
        showcoastlines=True, coastlinecolor="#ccc",
        showland=True, landcolor="#f8f8f8",
        showocean=True, oceancolor="#e8f4f8",
        showframe=False
    )
    fig_map.update_layout(
        paper_bgcolor="white",
        margin=dict(t=45, b=5, l=5, r=5),
        legend=dict(orientation="h", y=-0.05)
    )

    # ── Tableau filtrable ─────────────────────────────────────────────────────
    cols_affichees = ["nom", "ville", "pays_code", "segment",
                      "recence_jours", "frequence", "montant_total",
                      "score_r", "score_f", "score_m", "score_total"]
    df_table = df[cols_affichees].sort_values("score_total", ascending=False)

    table = dash_table.DataTable(
        data=df_table.to_dict("records"),
        columns=[{"name": c, "id": c} for c in cols_affichees],
        page_size=12,
        filter_action="native",   # filtre natif par colonne
        sort_action="native",     # tri natif
        style_table={"overflowX": "auto"},
        style_header={"backgroundColor": "#2c3e50", "color": "white",
                       "fontWeight": "600", "fontSize": "12px"},
        style_cell={"fontSize": "12px", "padding": "8px", "textAlign": "left",
                    "border": "1px solid #eee"},
        style_data_conditional=[
            {"if": {"filter_query": '{segment} = "VIP"'},
             "backgroundColor": "#eafaf1", "color": "#1a7a4a"},
            {"if": {"filter_query": '{segment} = "Fidele"'},
             "backgroundColor": "#ebf5fb", "color": "#1a5276"},
            {"if": {"filter_query": '{segment} = "A reactiver"'},
             "backgroundColor": "#fef9e7", "color": "#7d6608"},
            {"if": {"filter_query": '{segment} = "Endormi"'},
             "backgroundColor": "#fdedec", "color": "#922b21"},
        ]
    )

    return kpis, fig_pie, fig_bar, fig_line, fig_map, table


# =============================================================================
# LANCEMENT
# =============================================================================

if __name__ == "__main__":
    print("Dashboard lancé sur http://127.0.0.1:8050")
    print("Assurez-vous d'avoir exécuté pipeline.py en premier !")
    app.run(debug=True, host="127.0.0.1", port=8050)
