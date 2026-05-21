import pandas as pd
import numpy as np
from scipy import stats
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

import dash
from dash import dcc, html, Input, Output, callback
import dash_bootstrap_components as dbc

# ── Carga e tratamento dos dados ────────────────────────────────────────────
df = pd.read_csv("ecommerce_estatistica.csv")

# Mapear Qtd_Vendidos para número
qtd_map = {"+5": 5, "+25": 25, "+50": 50, "+100": 100,
           "+1000": 1000, "+10mil": 10000, "+50mil": 50000}
df["Qtd_Vendidos_Num"] = df["Qtd_Vendidos"].map(qtd_map)

# Simplificar Gênero
def simplifica_genero(g):
    g = str(g).strip().lower()
    if "masculino" in g or "menino" in g:    return "Masculino"
    if "feminino" in g or "menina" in g or "gordinha" in g: return "Feminino"
    if "beb" in g:                           return "Infantil"
    if "infantil" in g:                      return "Infantil"
    return "Unissex/Outros"

df["Genero_Clean"] = df["Gênero"].apply(simplifica_genero)

# Simplificar Temporada
def simplifica_temporada(t):
    t = str(t).lower()
    if "primavera" in t and "outono" in t:   return "Todas"
    if "primavera" in t:                      return "Primavera/Verão"
    if "outono" in t:                         return "Outono/Inverno"
    return "Não Definido"

df["Temporada_Clean"] = df["Temporada"].apply(simplifica_temporada)

CORES = ["#4361EE", "#F72585", "#4CC9F0", "#7209B7", "#3A0CA3",
         "#560BAD", "#480CA8", "#3F37C9", "#4895EF", "#4CC9F0"]

CARD_STYLE = {
    "borderRadius": "12px",
    "boxShadow": "0 2px 12px rgba(0,0,0,0.08)",
    "border": "none",
    "marginBottom": "24px",
}

# ── KPIs ────────────────────────────────────────────────────────────────────
total_produtos  = len(df)
preco_medio     = df["Preço"].mean()
nota_media      = df["Nota"].mean()
desconto_medio  = df["Desconto"].mean()
total_marcas    = df["Marca"].nunique()

# ── App ─────────────────────────────────────────────────────────────────────
app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP, dbc.icons.FONT_AWESOME],
    title="E-commerce Analytics",
)

# ── Layout ───────────────────────────────────────────────────────────────────
app.layout = dbc.Container([

    # Header
    dbc.Row([
        dbc.Col([
            html.Div([
                html.H1("📦 E-commerce Analytics", className="mb-1",
                        style={"fontWeight": "800", "color": "#1a1a2e"}),
                html.P("Dashboard de análise exploratória — Produtos de Moda",
                       className="text-muted mb-0"),
            ], className="py-4")
        ])
    ]),

    # KPI Cards
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.P("Total de Produtos", className="text-muted mb-1", style={"fontSize": "13px"}),
                html.H3(f"{total_produtos}", style={"fontWeight": "800", "color": "#4361EE"}),
            ])
        ], style=CARD_STYLE), md=2),
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.P("Preço Médio", className="text-muted mb-1", style={"fontSize": "13px"}),
                html.H3(f"R$ {preco_medio:.2f}", style={"fontWeight": "800", "color": "#F72585"}),
            ])
        ], style=CARD_STYLE), md=3),
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.P("Nota Média", className="text-muted mb-1", style={"fontSize": "13px"}),
                html.H3(f"⭐ {nota_media:.2f}", style={"fontWeight": "800", "color": "#F7A825"}),
            ])
        ], style=CARD_STYLE), md=2),
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.P("Desconto Médio", className="text-muted mb-1", style={"fontSize": "13px"}),
                html.H3(f"{desconto_medio:.1f}%", style={"fontWeight": "800", "color": "#4CC9F0"}),
            ])
        ], style=CARD_STYLE), md=3),
        dbc.Col(dbc.Card([
            dbc.CardBody([
                html.P("Marcas Únicas", className="text-muted mb-1", style={"fontSize": "13px"}),
                html.H3(f"{total_marcas}", style={"fontWeight": "800", "color": "#7209B7"}),
            ])
        ], style=CARD_STYLE), md=2),
    ], className="g-3"),

    # Filtros
    dbc.Card([
        dbc.CardBody([
            dbc.Row([
                dbc.Col([
                    html.Label("Filtrar por Gênero", className="fw-semibold mb-1"),
                    dcc.Dropdown(
                        id="filtro-genero",
                        options=[{"label": "Todos", "value": "Todos"}] +
                                [{"label": g, "value": g} for g in sorted(df["Genero_Clean"].unique())],
                        value="Todos",
                        clearable=False,
                    )
                ], md=4),
                dbc.Col([
                    html.Label("Filtrar por Temporada", className="fw-semibold mb-1"),
                    dcc.Dropdown(
                        id="filtro-temporada",
                        options=[{"label": "Todas", "value": "Todas"}] +
                                [{"label": t, "value": t} for t in sorted(df["Temporada_Clean"].unique())],
                        value="Todas",
                        clearable=False,
                    )
                ], md=4),
                dbc.Col([
                    html.Label("Faixa de Preço (R$)", className="fw-semibold mb-1"),
                    dcc.RangeSlider(
                        id="filtro-preco",
                        min=int(df["Preço"].min()),
                        max=int(df["Preço"].max()),
                        step=10,
                        value=[int(df["Preço"].min()), int(df["Preço"].max())],
                        marks={
                            int(df["Preço"].min()): f"R${int(df['Preço'].min())}",
                            int(df["Preço"].max()): f"R${int(df['Preço'].max())}",
                        },
                        tooltip={"placement": "bottom", "always_visible": True},
                    )
                ], md=4),
            ])
        ])
    ], style={**CARD_STYLE, "background": "#f8f9fa"}),

    # Linha 1: Histograma + Pizza
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader(html.B("📊 Distribuição de Preços"), style={"background": "white", "border": "none"}),
            dbc.CardBody(dcc.Graph(id="grafico-histograma", config={"displayModeBar": False}))
        ], style=CARD_STYLE), md=8),
        dbc.Col(dbc.Card([
            dbc.CardHeader(html.B("🥧 Produtos por Gênero"), style={"background": "white", "border": "none"}),
            dbc.CardBody(dcc.Graph(id="grafico-pizza", config={"displayModeBar": False}))
        ], style=CARD_STYLE), md=4),
    ]),

    # Linha 2: Dispersão + Densidade
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader(html.B("🔵 Nota × Número de Avaliações"), style={"background": "white", "border": "none"}),
            dbc.CardBody(dcc.Graph(id="grafico-dispersao", config={"displayModeBar": False}))
        ], style=CARD_STYLE), md=6),
        dbc.Col(dbc.Card([
            dbc.CardHeader(html.B("〰️ Densidade de Descontos"), style={"background": "white", "border": "none"}),
            dbc.CardBody(dcc.Graph(id="grafico-densidade", config={"displayModeBar": False}))
        ], style=CARD_STYLE), md=6),
    ]),

    # Linha 3: Barras + Mapa de Calor
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader(html.B("📦 Top 10 Marcas por Nº de Produtos"), style={"background": "white", "border": "none"}),
            dbc.CardBody(dcc.Graph(id="grafico-barras", config={"displayModeBar": False}))
        ], style=CARD_STYLE), md=6),
        dbc.Col(dbc.Card([
            dbc.CardHeader(html.B("🔥 Mapa de Calor — Correlações"), style={"background": "white", "border": "none"}),
            dbc.CardBody(dcc.Graph(id="grafico-heatmap", config={"displayModeBar": False}))
        ], style=CARD_STYLE), md=6),
    ]),

    # Linha 4: Regressão (full width)
    dbc.Row([
        dbc.Col(dbc.Card([
            dbc.CardHeader(html.B("📉 Regressão Linear: Desconto × Preço"), style={"background": "white", "border": "none"}),
            dbc.CardBody(dcc.Graph(id="grafico-regressao", config={"displayModeBar": False}))
        ], style=CARD_STYLE), md=12),
    ]),

    # Footer
    html.Hr(),
    html.P("Dashboard desenvolvido com Dash + Plotly · Dataset: E-commerce de Moda",
           className="text-center text-muted py-2", style={"fontSize": "13px"}),

], fluid=True, style={"backgroundColor": "#f0f2f5", "minHeight": "100vh", "padding": "0 24px"})


# ── Helper: filtrar df ───────────────────────────────────────────────────────
def filtrar(genero, temporada, preco_range):
    dff = df.copy()
    if genero != "Todos":
        dff = dff[dff["Genero_Clean"] == genero]
    if temporada != "Todas":
        dff = dff[dff["Temporada_Clean"] == temporada]
    dff = dff[(dff["Preço"] >= preco_range[0]) & (dff["Preço"] <= preco_range[1])]
    return dff


# ── Callbacks ────────────────────────────────────────────────────────────────
@app.callback(
    Output("grafico-histograma", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-temporada", "value"),
    Input("filtro-preco", "value"),
)
def update_histograma(genero, temporada, preco_range):
    dff = filtrar(genero, temporada, preco_range)
    fig = px.histogram(
        dff, x="Preço", nbins=28,
        color_discrete_sequence=["#4361EE"],
        labels={"Preço": "Preço (R$)", "count": "Nº de Produtos"},
        opacity=0.85,
    )
    fig.add_vline(x=dff["Preço"].mean(), line_dash="dash", line_color="#F72585",
                  annotation_text=f"Média R${dff['Preço'].mean():.2f}",
                  annotation_position="top right")
    fig.add_vline(x=dff["Preço"].median(), line_dash="dot", line_color="#4CC9F0",
                  annotation_text=f"Mediana R${dff['Preço'].median():.2f}",
                  annotation_position="top left")
    fig.update_layout(
        xaxis_title="Preço (R$)", yaxis_title="Número de Produtos",
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=20, b=40, l=40, r=20), showlegend=False,
    )
    return fig


@app.callback(
    Output("grafico-pizza", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-temporada", "value"),
    Input("filtro-preco", "value"),
)
def update_pizza(genero, temporada, preco_range):
    dff = filtrar(genero, temporada, preco_range)
    contagem = dff["Genero_Clean"].value_counts().reset_index()
    contagem.columns = ["Gênero", "Quantidade"]
    fig = px.pie(
        contagem, values="Quantidade", names="Gênero",
        color_discrete_sequence=CORES,
        hole=0.35,
    )
    fig.update_traces(textposition="inside", textinfo="percent+label",
                      pull=[0.04] * len(contagem))
    fig.update_layout(
        showlegend=False,
        plot_bgcolor="white", paper_bgcolor="white",
        margin=dict(t=20, b=20, l=20, r=20),
    )
    return fig


@app.callback(
    Output("grafico-dispersao", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-temporada", "value"),
    Input("filtro-preco", "value"),
)
def update_dispersao(genero, temporada, preco_range):
    dff = filtrar(genero, temporada, preco_range)
    fig = px.scatter(
        dff, x="N_Avaliações", y="Nota",
        color="Preço", color_continuous_scale="Viridis",
        hover_data=["Marca", "Preço", "Desconto"],
        labels={"N_Avaliações": "Nº de Avaliações", "Nota": "Nota Média"},
        opacity=0.7,
        size_max=12,
    )
    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        xaxis_title="Número de Avaliações", yaxis_title="Nota Média (0–5)",
        margin=dict(t=20, b=40, l=40, r=20),
    )
    return fig


@app.callback(
    Output("grafico-densidade", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-temporada", "value"),
    Input("filtro-preco", "value"),
)
def update_densidade(genero, temporada, preco_range):
    dff = filtrar(genero, temporada, preco_range)
    fig = go.Figure()

    # KDE geral
    from scipy.stats import gaussian_kde
    x_range = np.linspace(dff["Desconto"].min(), dff["Desconto"].max(), 200)
    kde_all = gaussian_kde(dff["Desconto"])
    fig.add_trace(go.Scatter(
        x=x_range, y=kde_all(x_range),
        fill="tozeroy", name="Todos",
        line=dict(color="#4361EE", width=2.5),
        fillcolor="rgba(67,97,238,0.15)",
    ))

    cores_genero = {"Masculino": "#F72585", "Feminino": "#4CC9F0", "Infantil": "#7209B7"}
    for gen, cor in cores_genero.items():
        sub = dff[dff["Genero_Clean"] == gen]["Desconto"]
        if len(sub) >= 5:
            kde = gaussian_kde(sub)
            fig.add_trace(go.Scatter(
                x=x_range, y=kde(x_range),
                name=gen, line=dict(color=cor, width=1.8, dash="dash"),
            ))

    fig.add_vline(x=dff["Desconto"].mean(), line_dash="dot", line_color="red",
                  annotation_text=f"Média: {dff['Desconto'].mean():.1f}%",
                  annotation_position="top right")
    fig.update_layout(
        xaxis_title="Desconto (%)", yaxis_title="Densidade",
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", y=1.02, x=0),
        margin=dict(t=40, b=40, l=40, r=20),
    )
    return fig


@app.callback(
    Output("grafico-barras", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-temporada", "value"),
    Input("filtro-preco", "value"),
)
def update_barras(genero, temporada, preco_range):
    dff = filtrar(genero, temporada, preco_range)
    top = dff["Marca"].value_counts().head(10).reset_index()
    top.columns = ["Marca", "Quantidade"]
    top = top.sort_values("Quantidade")

    fig = px.bar(
        top, x="Quantidade", y="Marca",
        orientation="h",
        color="Quantidade",
        color_continuous_scale=["#c7d2fe", "#4361EE"],
        text="Quantidade",
        labels={"Quantidade": "Nº de Produtos", "Marca": ""},
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        showlegend=False, coloraxis_showscale=False,
        margin=dict(t=20, b=40, l=40, r=60),
        xaxis_title="Número de Produtos",
    )
    return fig


@app.callback(
    Output("grafico-heatmap", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-temporada", "value"),
    Input("filtro-preco", "value"),
)
def update_heatmap(genero, temporada, preco_range):
    dff = filtrar(genero, temporada, preco_range)
    cols  = ["Nota", "N_Avaliações", "Desconto", "Preço", "Qtd_Vendidos_Num"]
    labs  = ["Nota", "Nº Aval.", "Desconto", "Preço", "Qtd Vendidos"]
    corr  = dff[cols].corr()
    corr.index = labs
    corr.columns = labs

    # Triângulo inferior + diagonal
    mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
    corr_masked = corr.where(~mask)

    fig = px.imshow(
        corr_masked,
        color_continuous_scale="RdBu_r",
        zmin=-1, zmax=1,
        text_auto=".2f",
        aspect="auto",
    )
    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        coloraxis_colorbar=dict(title="r"),
        margin=dict(t=20, b=20, l=20, r=20),
        xaxis_title="", yaxis_title="",
    )
    fig.update_traces(textfont_size=13)
    return fig


@app.callback(
    Output("grafico-regressao", "figure"),
    Input("filtro-genero", "value"),
    Input("filtro-temporada", "value"),
    Input("filtro-preco", "value"),
)
def update_regressao(genero, temporada, preco_range):
    dff = filtrar(genero, temporada, preco_range)
    dff_reg = dff[dff["Preço"] <= dff["Preço"].quantile(0.97)].copy()

    fig = px.scatter(
        dff_reg, x="Desconto", y="Preço",
        color="Genero_Clean",
        color_discrete_sequence=CORES,
        hover_data=["Marca", "Nota"],
        labels={"Desconto": "Desconto (%)", "Preço": "Preço (R$)", "Genero_Clean": "Gênero"},
        opacity=0.6,
        trendline="ols",
        trendline_scope="overall",
        trendline_color_override="#1a1a2e",
    )

    # Estatísticas
    slope, intercept, r, p, _ = stats.linregress(dff_reg["Desconto"], dff_reg["Preço"])
    fig.add_annotation(
        x=0.02, y=0.96, xref="paper", yref="paper",
        text=f"R²={r**2:.3f}  |  p={p:.4f}  |  coef={slope:.2f}",
        showarrow=False,
        bgcolor="lightyellow", bordercolor="gray", borderwidth=1,
        font=dict(size=12), align="left",
    )
    fig.update_layout(
        plot_bgcolor="white", paper_bgcolor="white",
        legend=dict(orientation="h", y=1.02, x=0),
        margin=dict(t=40, b=40, l=40, r=20),
    )
    return fig


if __name__ == "__main__":
    app.run(debug=True, port=8050)
