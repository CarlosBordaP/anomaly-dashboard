import plotly.express as px
import plotly.graph_objects as go
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import streamlit as st
from matplotlib_venn import venn3


# ─────────────────────────────────────────────────
#  EXECUTIVE OVERVIEW
# ─────────────────────────────────────────────────

def plot_heatmap(purchases):
    """Anomaly rate (%) by category × detection method — Heatmap."""
    cat_method = (
        purchases.groupby("category")
        .agg(
            Historical=("is_historical_anom", "mean"),
            Market=("is_market_anom", "mean"),
            ML_Forecast=("is_ml_anom", "mean"),
            Any=("is_any_anom", "mean"),
        )
        .mul(100)
        .reset_index()
        .rename(columns={"ML_Forecast": "ML Forecast"})
    )
    cat_melted = cat_method.melt(
        id_vars=["category"], var_name="Detection Method", value_name="Anomaly Rate (%)"
    )
    fig = px.density_heatmap(
        cat_melted,
        x="Detection Method",
        y="category",
        z="Anomaly Rate (%)",
        histfunc="avg",
        text_auto=".1f",
        color_continuous_scale="Blues",
    )
    fig.update_coloraxes(
        colorbar_title_text="Rate (%)", 
        colorbar_title_side="top",
        colorbar_thickness=15
    )
    fig.update_layout(
        title_text="",
        margin=dict(l=0, r=0, t=10, b=0),
        xaxis_title="", 
        yaxis_title="Category",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#ffffff")
    )
    return fig


def plot_anomaly_histogram(purchases):
    """Horizontal bar chart – products ranked by anomaly count (high → low)."""
    df_anom = purchases[purchases["is_any_anom"]]
    if df_anom.empty:
        return go.Figure()

    counts = df_anom["product_name"].value_counts().reset_index()
    counts.columns = ["product_name", "anomaly_count"]
    counts = counts.sort_values("anomaly_count", ascending=True).tail(10)

    fig = px.bar(
        counts,
        x="anomaly_count",
        y="product_name",
        orientation="h",
        labels={"anomaly_count": "# Anomalies", "product_name": ""},
        color="anomaly_count",
        color_continuous_scale="Blues",
        text_auto=True
    )
    fig.update_traces(textfont_size=12, textangle=0, textposition="outside", cliponaxis=False)
    fig.update_coloraxes(showscale=False)
    fig.update_layout(
        title_text="",
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#ffffff")
    )
    return fig


def plot_price_boxplots(purchases, top_n=15):
    """Boxplots of unit_price_base for top products; red dots = anomalies."""
    top_prods = purchases["product_name"].value_counts().head(top_n).index
    df_top = purchases[purchases["product_name"].isin(top_prods)].copy()
    order = (
        df_top.groupby("product_name")["unit_price_base"]
        .median()
        .sort_values(ascending=False)
        .index
    )

    fig = go.Figure()
    for col in order:
        df_col = df_top[df_top["product_name"] == col]
        fig.add_trace(
            go.Box(
                y=df_col["unit_price_base"],
                name=col,
                boxpoints="all",
                jitter=0.5,
                pointpos=-1.8,
                marker_color="lightblue",
                hoverinfo="y+name",
            )
        )
        df_anom = df_col[df_col["is_any_anom"]]
        if not df_anom.empty:
            fig.add_trace(
                go.Scatter(
                    x=[col] * len(df_anom),
                    y=df_anom["unit_price_base"],
                    mode="markers",
                    marker=dict(color="red", size=8, line=dict(color="darkred", width=1)),
                    name="Anomaly",
                    showlegend=False,
                    hovertext=df_anom["anomaly_flags"],
                )
            )

    fig.update_layout(
        title=f"Purchase Price Range (Top {top_n} Products) — Red = Anomaly",
        yaxis_title="Unit Price Base (CAD)",
        xaxis_title="Product",
        showlegend=False,
        xaxis=dict(tickangle=35),
    )
    return fig


def plot_category_boxplots(purchases):
    """Replicates notebook section 2.5 with Dashboard styling."""
    if purchases.empty:
        return go.Figure()

    # Calculate median for sorting
    order = (
        purchases.groupby("category")["unit_price_base"]
        .median()
        .sort_values(ascending=False)
        .index
    )

    fig = go.Figure()
    for cat in order:
        df_cat = purchases[purchases["category"] == cat]
        fig.add_trace(
            go.Box(
                y=df_cat["unit_price_base"],
                name=cat,
                boxpoints="outliers",
                marker=dict(color="#58a6ff", size=4),
                line=dict(width=1.5, color="#58a6ff"),
                fillcolor="rgba(88, 166, 255, 0.1)", # Subtle glassmorphism fill
            )
        )

    fig.update_layout(
        title_text="",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        yaxis=dict(
            title="Unit Price Base ($)",
            gridcolor="#30363d",
            zerolinecolor="#30363d",
            tickfont=dict(color="#8b949e")
        ),
        xaxis=dict(
            tickangle=35,
            tickfont=dict(color="#8b949e"),
            gridcolor="rgba(0,0,0,0)"
        ),
        showlegend=False,
        margin=dict(l=10, r=10, t=10, b=60),
        height=400,
    )
    return fig


def plot_venn_diagram(purchases):
    """Matplotlib Venn diagram styled for dark theme."""
    # Create figure with dark background
    fig, ax = plt.subplots(figsize=(6, 5), facecolor='#0b0e14')
    ax.set_facecolor('#0b0e14')
    
    set_hist = set(purchases[purchases["is_historical_anom"]]["purchase_fact_id"])
    set_mkt  = set(purchases[purchases["is_market_anom"]]["purchase_fact_id"])
    set_ml   = set(purchases[purchases["is_ml_anom"]]["purchase_fact_id"])

    v = venn3(
        [set_hist, set_mkt, set_ml],
        ("Historical", "Market", "ML Forecast"),
        ax=ax,
        set_colors=('#58a6ff', '#f85149', '#3fb950'), # blue, red, green
        alpha=0.6
    )
    
    # Customise text colors for dark theme
    if v:
        for text in v.set_labels:
            if text: text.set_color('#c9d1d9')
            if text: text.set_fontsize(10)
        for text in v.subset_labels:
            if text: text.set_color('#ffffff')
            if text: text.set_fontweight('bold')
            if text: text.set_fontsize(9)

    # ax.set_title("Anomaly Consensus (Detection Sources)", color='#ffffff', pad=20, fontsize=12, fontweight='bold')
    
    # Remove border/spines
    for spine in ax.spines.values():
        spine.set_visible(False)
        
    return fig


# ─────────────────────────────────────────────────
#  PRODUCT DEEP DIVE
# ─────────────────────────────────────────────────

def plot_bullet_chart(product_name, df_purchases, df_market):
    """Bullet gauge chart – last paid price vs recent market average."""
    df_p = df_purchases[df_purchases["product_name"] == product_name].sort_values(
        "date_id", ascending=False
    )
    df_m = df_market[df_market["product_name"] == product_name].sort_values(
        "date_id", ascending=False
    )
    if df_p.empty:
        return None

    last_price = df_p["unit_price_base"].iloc[0]
    avg_hist   = df_p["unit_price_base"].mean()
    ref_price  = df_m["price_base"].head(15).mean() if not df_m.empty else avg_hist

    fig = go.Figure(
        go.Indicator(
            mode="number+gauge+delta",
            value=last_price,
            domain={"x": [0.1, 1], "y": [0, 1]},
            title={
                "text": f"<b>{product_name}</b><br>"
                        "<span style='color:gray;font-size:0.8em'>Last Unit Price vs Market Avg</span>"
            },
            delta={
                "reference": ref_price,
                "position": "top",
                "increasing": {"color": "red"},
                "decreasing": {"color": "green"},
            },
            gauge={
                "shape": "bullet",
                "axis": {"range": [None, max(last_price, ref_price) * 1.5]},
                "threshold": {
                    "line": {"color": "black", "width": 3},
                    "thickness": 0.75,
                    "value": ref_price,
                },
                "steps": [
                    {"range": [0, ref_price * 0.8], "color": "lightgreen"},
                    {"range": [ref_price * 0.8, ref_price * 1.2], "color": "lightgray"},
                    {
                        "range": [ref_price * 1.2, max(last_price, ref_price) * 1.5],
                        "color": "mistyrose",
                    },
                ],
                "bar": {"color": "darkblue"},
            },
        )
    )
    fig.update_layout(height=150, margin={"t": 20, "b": 20, "l": 100})
    return fig


def plot_time_series(product_name, purchases, market):
    """Scatter + line chart of purchase prices flagged as anomalies, with StatCan overlay."""
    df_p = purchases[purchases["product_name"] == product_name].sort_values("date_id")
    fig = px.scatter(
        df_p,
        x="date_id",
        y="unit_price_base",
        color="is_any_anom",
        color_discrete_map={True: "red", False: "steelblue"},
        labels={"is_any_anom": "Anomaly", "date_id": "Date", "unit_price_base": "Price (CAD)"},
    )

    df_m = market[market["product_name"] == product_name].sort_values("date_id")
    if not df_m.empty:
        df_gov = df_m[df_m["source_type"] == "Government"]
        if not df_gov.empty:
            grp = df_gov.groupby("date_id")["price_base"].mean().reset_index()
            fig.add_trace(
                go.Scatter(
                    x=grp["date_id"],
                    y=grp["price_base"],
                    mode="lines",
                    name="StatCan Avg",
                    line=dict(color="orange", dash="dot"),
                )
            )
    fig.update_layout(hovermode="x unified", title_text="")
    return fig


def plot_monthly_spend(df_prod):
    """Vertical bar chart – total cost paid per month for the product."""
    df = df_prod.copy()
    if "date_id" in df.columns:
        df["date_id"] = pd.to_datetime(df["date_id"])
        df["month"] = df["date_id"].dt.to_period("M").astype(str)
    
    # Use line_total directly as requested
    cost_col = "line_total" if "line_total" in df.columns else "unit_price_base" # Fallback if missing
    
    monthly = df.groupby("month")[cost_col].sum().reset_index()
    
    fig = px.bar(
        monthly,
        x="month",
        y=cost_col,
        labels={"month": "Month", cost_col: "Total Spend (CAD)"},
        color=cost_col,
        color_continuous_scale="Blues",
        text=cost_col,
    )
    fig.update_traces(texttemplate='CAD $%{text:,.0f}', textposition='inside')
    fig.update_layout(
        title_text="",
        height=280,
        margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#ffffff"),
        showlegend=False,
        coloraxis_showscale=False,
    )
    return fig


# ─────────────────────────────────────────────────
#  ML FORECAST TIME SERIES
# ─────────────────────────────────────────────────

def plot_ml_forecast_timeseries(
    product_name: str,
    purchases: pd.DataFrame,
    market: pd.DataFrame,
    dim_product: pd.DataFrame,
    ml_forecasts: dict = None
):
    """
    Replicates the notebook's 'plot_best_model_forecast' chart in Plotly.

    Traces:
      • StatCan historic monthly prices (blue)
      • FF internal purchase history (purple markers)
      • ML Forecast 2026 predicted line (green dashed)  ← derived from market table
      • 95% Confidence Interval band (green shading)
    """
    # Resolve product_id
    prod_row = dim_product[dim_product["product_name"] == product_name]
    if prod_row.empty:
        return None
    pid = int(prod_row["product_id"].iloc[0])

    # ── StatCan historic (source_id=2, monthly government data) ──
    mkt_prod = market[market["product_id"] == pid].copy()
    mkt_prod["date_id"] = pd.to_datetime(mkt_prod["date_id"])
    mkt_prod["source_type"] = mkt_prod["source_type"].fillna("").str.upper()

    statcan_hist = mkt_prod[mkt_prod["source_type"] == "GOVERNMENT"].copy()
    if not statcan_hist.empty:
        statcan_hist["month"] = statcan_hist["date_id"].dt.to_period("M").dt.to_timestamp()
        statcan_monthly = (
            statcan_hist.groupby("month")["price_base"].mean().reset_index()
        )
    else:
        statcan_monthly = pd.DataFrame(columns=["month", "price_base"])

    # ── FF purchases monthly aggregation ──
    ff_prod = purchases[purchases["product_id"] == pid].copy()
    ff_prod["date_id"] = pd.to_datetime(ff_prod["date_id"])
    if not ff_prod.empty:
        ff_prod["month"] = ff_prod["date_id"].dt.to_period("M").dt.to_timestamp()
        ff_monthly = ff_prod.groupby("month")["unit_price_base"].mean().reset_index()
    else:
        ff_monthly = pd.DataFrame(columns=["month", "unit_price_base"])

    # ── Scraper data (use as proxy for "current market / forecast reference") ──
    scraper_data = mkt_prod[mkt_prod["source_type"] == "SCRAPING"].copy()
    if not scraper_data.empty:
        scraper_data["month"] = scraper_data["date_id"].dt.to_period("M").dt.to_timestamp()
        scraper_monthly = scraper_data.groupby("month")["price_base"].mean().reset_index()
    else:
        scraper_monthly = pd.DataFrame(columns=["month", "price_base"])

    # ── ML Forecasting Logic ──
    forecast_points = pd.DataFrame()
    best_std = 0.1
    if not dim_product[dim_product["product_name"] == product_name].empty and ml_forecasts:
        pid_str = str(int(pid))
        monthly_data = ml_forecasts.get("monthly", {}).get(pid_str)
        if monthly_data:
            forecast_points = pd.DataFrame(monthly_data.get("forecast", []))
            if not forecast_points.empty:
                forecast_points["month"] = pd.to_datetime(forecast_points["month"])
            best_std = monthly_data.get("val_residual_std", 0.1)

    # Apply historical banding for the StatCan part if needed
    statcan_monthly["ci_upper"] = statcan_monthly["price_base"] + 1.96 * best_std
    statcan_monthly["ci_lower"] = (statcan_monthly["price_base"] - 1.96 * best_std).clip(lower=0)

    fig = go.Figure()

    # 1. CI band (shaded area)
    if not statcan_monthly.empty:
        fig.add_trace(
            go.Scatter(
                x=list(statcan_monthly["month"]) + list(statcan_monthly["month"])[::-1],
                y=list(statcan_monthly["ci_upper"]) + list(statcan_monthly["ci_lower"])[::-1],
                fill="toself",
                fillcolor="rgba(0,160,80,0.15)",
                line=dict(color="rgba(0,0,0,0)"),
                hoverinfo="skip",
                showlegend=True,
                name="95% Confidence Band",
            )
        )
        # 2. StatCan historic line
        fig.add_trace(
            go.Scatter(
                x=statcan_monthly["month"],
                y=statcan_monthly["price_base"],
                mode="lines+markers",
                name="StatCan Historic (Gov.)",
                line=dict(color="steelblue", width=2),
                marker=dict(size=5),
            )
        )

    # 4. Projected ML Forecast (2026)
    if not forecast_points.empty:
        fig.add_trace(go.Scatter(
            x=pd.concat([forecast_points["month"], forecast_points["month"][::-1]]),
            y=pd.concat([forecast_points["ci_upper"], forecast_points["ci_lower"][::-1]]),
            fill="toself",
            fillcolor="rgba(63, 185, 80, 0.15)",
            line=dict(color="rgba(0,0,0,0)"),
            hoverinfo="skip",
            name="Forecast 95% CI",
        ))
        fig.add_trace(go.Scatter(
            x=forecast_points["month"],
            y=forecast_points["predicted_price"],
            mode="lines",
            name="ML Forecast 2026",
            line=dict(color="#3fb950", width=2, dash="dash"),
        ))

    # 4. FF historic purchases — individual scatter points
    if not ff_prod.empty:
        ff_anom   = ff_prod[ff_prod["is_any_anom"]]
        ff_normal = ff_prod[~ff_prod["is_any_anom"]]

        fig.add_trace(
            go.Scatter(
                x=ff_normal["date_id"],
                y=ff_normal["unit_price_base"],
                mode="markers",
                name="FF Purchase — Normal",
                marker=dict(color="mediumpurple", size=7, opacity=0.8),
            )
        )
        if not ff_anom.empty:
            fig.add_trace(
                go.Scatter(
                    x=ff_anom["date_id"],
                    y=ff_anom["unit_price_base"],
                    mode="markers",
                    name="FF Purchase — Anomaly",
                    marker=dict(
                        color="red", size=11, symbol="x",
                        line=dict(color="darkred", width=1.5),
                    ),
                )
            )

    fig.update_layout(
        title=f"ML Forecast View — {product_name}",
        xaxis_title="Date",
        yaxis_title="Price ($/unit base)",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


# ─────────────────────────────────────────────────
#  DETECTION METHODS — Charts
# ─────────────────────────────────────────────────

_DM_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#ffffff"),
    title_text="",
    margin=dict(l=0, r=0, t=10, b=0),
)


def dm_price_deviation_histogram(purchases, method_col: str):
    """Histogram of price deviation (%) for a given anomaly method."""
    df = purchases[purchases[method_col]].copy()
    if df.empty:
        return go.Figure()

    # Compute deviation from product mean
    mean_prices = purchases.groupby("product_name")["unit_price_base"].transform("mean")
    purchases_c = purchases.copy()
    purchases_c["deviation_pct"] = ((purchases_c["unit_price_base"] - mean_prices) / mean_prices) * 100
    df_dev = purchases_c[purchases_c[method_col]]

    fig = px.histogram(
        df_dev,
        x="deviation_pct",
        nbins=40,
        labels={"deviation_pct": "Price Deviation (%)"},
        color_discrete_sequence=["#58a6ff"],
    )
    fig.update_layout(
        **_DM_LAYOUT,
        height=320,
        xaxis=dict(title="Deviation from Product Mean (%)", gridcolor="#30363d"),
        yaxis=dict(title="Count", gridcolor="#30363d"),
        bargap=0.05,
    )
    return fig


def dm_top_anomaly_products(purchases, method_col: str, top_n=10):
    """Horizontal bar chart of products with most anomalies for a method."""
    df = purchases[purchases[method_col]]
    if df.empty:
        return go.Figure()

    counts = df["product_name"].value_counts().reset_index()
    counts.columns = ["product_name", "count"]
    counts = counts.sort_values("count", ascending=True).tail(top_n)

    fig = px.bar(
        counts,
        x="count",
        y="product_name",
        orientation="h",
        labels={"count": "Anomalies", "product_name": ""},
        color="count",
        color_continuous_scale="Blues",
        text_auto=True,
    )
    fig.update_traces(textfont_size=11, textposition="outside", cliponaxis=False)
    fig.update_coloraxes(showscale=False)
    fig.update_layout(**_DM_LAYOUT, height=320)
    return fig


def dm_purchase_vs_market_scatter(purchases, market):
    """Scatter: purchase unit price vs scraping market benchmark price."""
    # Include all market sources (Scraping and StatCan)
    mk = market.copy()
    if mk.empty:
        return go.Figure()
    mk["month"] = pd.to_datetime(mk["date_id"]).dt.to_period("M").astype(str)
    mk_avg = mk.groupby(["product_name", "month"])["price_base"].mean().reset_index()
    mk_avg = mk_avg.rename(columns={"price_base": "market_price"})

    pr = purchases[purchases["is_market_anom"]].copy()
    if pr.empty:
        return go.Figure()
    pr["month"] = pd.to_datetime(pr["date_id"]).dt.to_period("M").astype(str)
    merged = pr.merge(mk_avg, on=["product_name", "month"], how="inner")

    # Filter to OVERPRICE only (purchase price > market price)
    if not merged.empty:
        merged = merged[merged["unit_price_base"] > merged["market_price"]].copy()

    if merged.empty:
        return go.Figure()

    fig = px.scatter(
        merged,
        x="market_price",
        y="unit_price_base",
        color="category",
        labels={"market_price": "Market Benchmark (CAD)", "unit_price_base": "Purchase Price (CAD)"},
        hover_data=["product_name"],
    )
    # Add reference line (y=x)
    max_val = max(merged["market_price"].max(), merged["unit_price_base"].max()) * 1.1
    fig.add_trace(go.Scatter(
        x=[0, max_val], y=[0, max_val],
        mode="lines",
        line=dict(color="#8b949e", dash="dash", width=1),
        showlegend=False,
        hoverinfo="skip",
    ))
    fig.update_layout(
        **_DM_LAYOUT,
        height=320,
        xaxis=dict(gridcolor="#30363d", title="Market Benchmark (CAD)"),
        yaxis=dict(gridcolor="#30363d", title="Purchase Price (CAD)"),
        legend=dict(title="", font=dict(size=10)),
    )
    return fig


def dm_avg_price_diff_by_category(purchases, market):
    """Horizontal bar chart – average price difference (%) between purchase and scraping market by category."""
    # Include all market sources (Scraping and StatCan)
    mk = market.copy()
    if mk.empty:
        return go.Figure()
    mk["month"] = pd.to_datetime(mk["date_id"]).dt.to_period("M").astype(str)
    mk_avg = mk.groupby(["product_name", "month"])["price_base"].mean().reset_index()
    mk_avg = mk_avg.rename(columns={"price_base": "market_price"})

    pr = purchases[purchases["is_market_anom"]].copy()
    if pr.empty:
        return go.Figure()
    pr["month"] = pd.to_datetime(pr["date_id"]).dt.to_period("M").astype(str)
    merged = pr.merge(mk_avg, on=["product_name", "month"], how="inner")

    # Filter to OVERPRICE only (purchase price > market price)
    if not merged.empty:
        merged = merged[merged["unit_price_base"] > merged["market_price"]].copy()

    if merged.empty:
        return go.Figure()

    merged["diff_pct"] = ((merged["unit_price_base"] - merged["market_price"]) / merged["market_price"]) * 100
    cat_avg = merged.groupby("category")["diff_pct"].mean().sort_values().reset_index()

    colors = ["#f85149" if v > 0 else "#3fb950" for v in cat_avg["diff_pct"]]
    fig = go.Figure(go.Bar(
        x=cat_avg["diff_pct"],
        y=cat_avg["category"],
        orientation="h",
        marker_color=colors,
        text=cat_avg["diff_pct"].apply(lambda v: f"{v:+.1f}%"),
        textposition="auto",
    ))
    fig.update_layout(
        **_DM_LAYOUT,
        height=320,
        xaxis=dict(title="Avg Price Difference vs Market (%)", gridcolor="#30363d"),
        yaxis=dict(title=""),
    )
    return fig


def dm_ml_top_anomaly_products(df_ml, top_n=10):
    """Horizontal bar chart of products with most ML anomalies."""
    if df_ml.empty:
        return go.Figure()

    counts = df_ml["product_name"].value_counts().reset_index()
    counts.columns = ["product_name", "count"]
    counts = counts.sort_values("count", ascending=True).tail(top_n)

    fig = px.bar(
        counts,
        x="count",
        y="product_name",
        orientation="h",
        labels={"count": "Anomalies", "product_name": ""},
        color="count",
        color_continuous_scale="Greens",
        text_auto=True,
    )
    fig.update_traces(textfont_size=11, textposition="outside", cliponaxis=False)
    fig.update_coloraxes(showscale=False)
    fig.update_layout(**_DM_LAYOUT, height=500)
    return fig


def dm_forecast_vs_actual_ts(purchases, market, dim_product, product_names: list, ml_forecasts: dict = None):
    """Multi-product time series: actual purchase price vs forecast band using JSON data."""
    if not product_names:
        return go.Figure()

    if not product_names:
        return go.Figure()

    fig = go.Figure()
    pname = product_names[0]
    df_p = purchases[purchases["product_name"] == pname].sort_values("date_id")
    
    # 0. Historical StatCan Benchmarks (Source 2 or 3)
    # Check for Daily first (id 3), then fallback to Monthly (id 2)
    df_sc_daily = market[(market["product_name"] == pname) & (market["source_id"] == 3)].copy()
    if not df_sc_daily.empty:
        fig.add_trace(go.Scatter(
            x=df_sc_daily["date_id"],
            y=df_sc_daily["price_base"],
            mode="lines",
            name="STATCAN Daily Historic",
            line=dict(color="#58a6ff", width=1.5),
        ))
    else:
        # Fallback to Monthly Benchmark (id 2)
        df_sc_monthly = market[(market["product_name"] == pname) & (market["source_id"] == 2)].copy()
        if not df_sc_monthly.empty:
            df_sc_monthly["month"] = df_sc_monthly["date_id"].dt.to_period("M").dt.to_timestamp()
            df_sc_agg = df_sc_monthly.groupby("month")["price_base"].mean().reset_index().sort_values("month")
            
            fig.add_trace(go.Scatter(
                x=df_sc_agg["month"],
                y=df_sc_agg["price_base"],
                mode="lines+markers",
                name="STATCAN Monthly Benchmark",
                line=dict(color="#58a6ff", width=2, dash="dot"),
                marker=dict(size=4)
            ))

    # 1. ML Data from JSON
    has_ml = False
    model_name = "ML Model"
    granularity = "Historical"
    std = 0
    df_f = pd.DataFrame()
    data_source = None
    prod_row = dim_product[dim_product["product_name"] == pname]
    
    if not prod_row.empty and ml_forecasts:
        pid_str = str(int(prod_row["product_id"].iloc[0]))
        
        # Fetch entries
        daily_entry = ml_forecasts.get("daily", {}).get(pid_str)
        monthly_entry = ml_forecasts.get("monthly", {}).get(pid_str)

        # Strict Selection: Use Daily if available, otherwise Monthly. No mixing.
        if daily_entry:
            d_all = daily_entry.get("backtest", []) + daily_entry.get("forecast", [])
            df_f = pd.DataFrame(d_all)
            if not df_f.empty:
                df_f["date"] = pd.to_datetime(df_f.get("date"))
                df_f = df_f.sort_values("date")
                
            data_source = daily_entry
            granularity = "Daily"
            model_name = daily_entry.get("best_model", "Daily ML")
        elif monthly_entry:
            m_all = monthly_entry.get("backtest", []) + monthly_entry.get("forecast", [])
            df_f = pd.DataFrame(m_all)
            if not df_f.empty:
                df_f["date"] = pd.to_datetime(df_f.get("month", df_f.get("date")))
                df_f = df_f.sort_values("date")
                
            data_source = monthly_entry
            granularity = "Monthly"
            model_name = monthly_entry.get("best_model", "Monthly ML")
        else:
            data_source = None
            model_name = "ML Model"
            granularity = "Unknown"
            df_f = pd.DataFrame()

        if not df_f.empty:
            std = data_source.get("val_residual_std", 0) if data_source else 0
            
            # Use original date columns if present from JSON to avoid NaT issues
            df_f["date_clean"] = pd.to_datetime(df_f.get("date", df_f.get("month", df_f.index)))
            
            # Split backtest vs forecast
            df_bkt = df_f[df_f["backtest_pred"].notna()]
            df_fcst = df_f[df_f["predicted_price"].notna()]
            
            preds_full = df_f["backtest_pred"].fillna(df_f.get("predicted_price", np.nan))
            ci_up = preds_full + 1.96 * std
            ci_low = (preds_full - 1.96 * std).clip(lower=0)
            
            fig.add_trace(go.Scatter(
                x=pd.concat([df_f["date_clean"], df_f["date_clean"][::-1]]),
                y=pd.concat([ci_up, ci_low[::-1]]),
                fill='toself',
                fillcolor='rgba(63, 185, 80, 0.1)',
                line=dict(color='rgba(255,255,255,0)'),
                name=f"95% CI ({model_name})",
                hoverinfo="skip"
            ))
            
            if not df_bkt.empty:
                fig.add_trace(go.Scatter(
                    x=df_bkt["date_clean"],
                    y=df_bkt["backtest_pred"],
                    mode="lines",
                    name=f"{model_name} Backtest",
                    line=dict(color="#f0883e", dash="dot", width=2)
                ))

            if not df_fcst.empty:
                fig.add_trace(go.Scatter(
                    x=df_fcst["date_clean"],
                    y=df_fcst["predicted_price"],
                    mode="lines",
                    name=f"{model_name} 2026 Forecast",
                    line=dict(color="#3fb950", dash="dash", width=2.5)
                ))
            has_ml = True

    # 2. Actual Purchases (FF Historic - Purple in notebook)
    fig.add_trace(go.Scatter(
        x=df_p["date_id"],
        y=df_p["unit_price_base"],
        mode="lines+markers",
        name="Internal Price (FF)",
        line=dict(color="#d2a8ff", width=2.5),
        marker=dict(size=6, color="#d2a8ff", line=dict(width=1, color="#0d1117"))
    ))

    # 3. Dynamic Anomaly Detection (Notebook-consistent: monthly-aggregated CI)
    if has_ml and not df_p.empty and not prod_row.empty:
        pid_int = int(prod_row["product_id"].iloc[0])
        pid_str = str(pid_int)
        daily_entry = ml_forecasts.get("daily", {}).get(pid_str) if ml_forecasts else None
        monthly_entry = ml_forecasts.get("monthly", {}).get(pid_str) if ml_forecasts else None
        
        df_p_check = df_p.copy()
        df_p_check["purchase_month"] = pd.to_datetime(df_p_check["date_id"]).dt.to_period("M").dt.to_timestamp()
        
        if daily_entry:
            # Daily model: aggregate StatCan daily (source_id=3) prices by month
            sc = market[(market["product_id"] == pid_int) & (market["source_id"] == 3)].copy()
            if not sc.empty:
                sc["month"] = pd.to_datetime(sc["date_id"]).dt.to_period("M").dt.to_timestamp()
                bench = sc.groupby("month")["price_base"].mean().reset_index()
                bench.columns = ["month", "ml_pred"]
                d_std = daily_entry.get("val_residual_std", 0)
                bench["ci_up"] = bench["ml_pred"] + 1.96 * d_std
                bench["ci_low"] = (bench["ml_pred"] - 1.96 * d_std).clip(lower=0)
                
                df_p_val = df_p_check.merge(bench, left_on="purchase_month", right_on="month", how="left")
                real_anoms = df_p_val[
                    (df_p_val["unit_price_base"] > df_p_val["ci_up"]) |
                    (df_p_val["unit_price_base"] < df_p_val["ci_low"])
                ].dropna(subset=["ci_up"])
            else:
                real_anoms = pd.DataFrame()
        else:
            # Monthly model: use df_f (backtest+forecast) with merge_asof
            df_thresh = df_f.copy().sort_values("date")
            df_thresh["baseline"] = df_thresh["backtest_pred"].fillna(df_thresh.get("predicted_price", np.nan))
            df_thresh["ci_up"] = df_thresh["baseline"] + 1.96 * std
            df_thresh["ci_low"] = (df_thresh["baseline"] - 1.96 * std).clip(lower=0)
            
            df_p_val = pd.merge_asof(
                df_p_check.sort_values("date_id"),
                df_thresh[["date", "ci_up", "ci_low"]],
                left_on="date_id", right_on="date", direction="backward"
            )
            real_anoms = df_p_val[
                (df_p_val["unit_price_base"] > df_p_val["ci_up"]) |
                (df_p_val["unit_price_base"] < df_p_val["ci_low"])
            ].dropna(subset=["ci_up"])
        
        if not real_anoms.empty:
            fig.add_trace(go.Scatter(
                x=real_anoms["date_id"],
                y=real_anoms["unit_price_base"],
                mode="markers",
                name="Validated Anomaly",
                marker=dict(symbol="x", size=10, color="#f85149", line=dict(width=2))
            ))

    comparison_info = f"({granularity}: {model_name})" if has_ml else "(Historical Baseline)"
    fig.update_layout(
        xaxis=dict(title="Date", gridcolor="#30363d", color="#8b949e"),
        yaxis=dict(title="Unit Price (CAD)", gridcolor="#30363d", color="#8b949e"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        template="plotly_dark",
        height=480,
        margin=dict(l=40, r=20, t=60, b=40),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1, font=dict(size=10))
    )
    return fig
