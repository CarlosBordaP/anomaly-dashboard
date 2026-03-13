import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# Page config
st.set_page_config(
    page_title="UNFC | Anomaly Dashboard",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom Imports
from utils.data_loader import load_all_data
from components.graphs import (
    plot_heatmap,
    plot_price_boxplots,
    plot_category_boxplots,
    plot_venn_diagram,
    plot_time_series,
    plot_bullet_chart,
    plot_anomaly_histogram,
    plot_ml_forecast_timeseries,
    plot_monthly_spend,
    dm_price_deviation_histogram,
    dm_top_anomaly_products,
    dm_purchase_vs_market_scatter,
    dm_avg_price_diff_by_category,
    dm_ml_top_anomaly_products,
    dm_forecast_vs_actual_ts,
)

# ────────────────────────────────────────────────────────────────
#  UI STYLE & CUSTOM COMPONENTS
# ────────────────────────────────────────────────────────────────

def inject_custom_css():
    st.markdown("""
    <style>
    /* Dark Theme Sidebar */
    [data-testid="stSidebar"] {
        background-color: #0d1117;
        border-right: 1px solid #30363d;
    }
    
    /* Main background */
    .stApp {
        background-color: #0b0e14;
    }
    
    /* Metrics Card styling */
    .metric-card {
        background-color: #161b22;
        border: 1px solid #30363d;
        border-radius: 10px;
        padding: 20px;
        display: flex;
        flex-direction: column;
        justify-content: center;
        height: 140px;
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
    }
    
    .metric-header {
        display: flex;
        align-items: center;
        margin-bottom: 8px;
        gap: 8px;
    }
    
    .metric-icon {
        font-size: 1.2rem;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #58a6ff;
    }
    
    .metric-title {
        font-size: 0.8rem;
        color: #8b949e;
        font-weight: 500;
        text-transform: uppercase;
        letter-spacing: 0.4px;
    }
    
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 2px;
    }
    
    /* Value color indicators */
    .value-up { color: #3fb950 !important; }
    .value-down { color: #f85149 !important; }
    
    .metric-secondary {
        font-size: 0.8rem;
        font-weight: 400;
    }
    
    .secondary-up { color: #3fb950; }
    .secondary-down { color: #f85149; }
    .secondary-neutral { color: #8b949e; }
    
    /* --- SIDEBAR NAV REFACTOR (RADIO HACK) --- */
    /* Hide the radio circles and adjust spacing */
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] {
        display: none;
    }
    
    [data-testid="stSidebar"] [data-testid="stRadio"] > div {
        flex-direction: column;
        gap: 8px;
    }
    
    /* Style the radio labels as flat menu buttons */
    [data-testid="stSidebar"] [data-testid="stRadio"] label {
        white-space: nowrap !important;
        padding: 12px 16px !important;
        border-radius: 8px !important;
        margin: 0 !important;
        width: 100% !important;
        background-color: transparent !important;
        border: none !important;
        color: #8b949e !important;
        transition: all 0.3s ease !important;
        cursor: pointer !important;
        font-weight: 500 !important;
        font-size: 0.9rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
        display: flex !important;
        align-items: center !important;
    }
    
    /* Hover state for all labels */
    [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
        background-color: #21262d !important;
        color: #c9d1d9 !important;
        transform: translateY(-2px);
    }
    
    /* ACTIVE/SELECTED STATE - Button Style */
    [data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"] {
        background-color: #f0883e !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        box-shadow: 0 4px 10px rgba(240, 136, 62, 0.4) !important;
    }
    
    /* Hide the radio input itself */
    [data-testid="stSidebar"] [data-testid="stRadio"] input {
        display: none;
    }

    /* Sidebar standard items hidden */
    [data-testid="stSidebarNav"] {
        display: none;
    }

    /* Subtitle and Title Styling */
    .view-title {
        font-size: 1.4rem !important;
        font-weight: 700 !important;
        margin-top: 0px !important;
        margin-bottom: 5px !important;
    }

    .view-subtitle {
        color: #8b949e !important;
        font-size: 0.95rem !important;
        margin-bottom: 1.5rem !important;
    }

    /* Sidebar Footer Style */
    .sidebar-footer {
        color: #8b949e;
        font-size: 0.72rem;
        font-family: inherit;
        line-height: 1.3;
        margin-top: 10px;
    }
    
    .sidebar-footer b {
        color: #c9d1d9;
    }

    /* Reduce top padding */
    .st-emotion-cache-zy6yx3, 
    .main .block-container {
        padding: 1rem 1rem 2rem !important;
        max-width: 95% !important;
    }
    
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 1.5rem !important;
    }

    /* Style tabs */
    [data-testid="stTabs"] button[data-baseweb="tab"] {
        font-size: 1.1rem;
        padding-bottom: 12px;
        padding-top: 12px;
        padding-left: 24px;
        padding-right: 24px;
        color: #8b949e;
        border-radius: 8px 8px 0 0;
        margin-right: 10px;
        background-color: #161b22;
        border: 1px solid #30363d;
        border-bottom: none;
    }
    [data-testid="stTabs"] button[data-baseweb="tab"]:hover {
        background-color: #21262d;
    }
    [data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
        color: #f0883e !important;
        background-color: #0b0e14 !important;
        border-top: 3px solid #f0883e !important;
        border-bottom: none !important;
        font-weight: 800 !important;
    }
    </style>
    """, unsafe_allow_html=True)

def metric_card(title, value, secondary="", icon="📊", trend="none"):
    secondary_class = "secondary-neutral"
    value_class = ""
    if trend == "up": 
        secondary_class = "secondary-up"
        value_class = "value-up"
    elif trend == "down": 
        secondary_class = "secondary-down"
        value_class = "value-down"
    
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-header">
            <span class="metric-icon">{icon}</span>
            <span class="metric-title">{title}</span>
        </div>
        <div class="metric-value {value_class}">{value}</div>
        <div class="metric-secondary {secondary_class}">{secondary}</div>
    </div>
    """, unsafe_allow_html=True)

# ────────────────────────────────────────────────────────────────
#  HELPERS
# ────────────────────────────────────────────────────────────────

def fmt_currency(val: float) -> str:
    return f"CAD ${val:,.2f}"

# ────────────────────────────────────────────────────────────────
#  SIDEBAR NAVIGATION
# ────────────────────────────────────────────────────────────────

def build_sidebar():
    import os
    # Get the directory where app.py is located
    current_dir = os.path.dirname(os.path.abspath(__file__))
    logo_path = os.path.join(current_dir, "assets", "UNF.svg")
    
    try:
        st.sidebar.image(logo_path, use_container_width=True)
    except Exception as e:
        # Optional: st.sidebar.error(f"Logo not found at {logo_path}")
        pass
    
    st.sidebar.markdown(
        "<div style='padding: 10px 0 20px 0; text-align: left;'>"
        "<p style='color: #8b949e; font-size: 0.85rem; font-weight: 400; line-height: 1.4;'>"
        "Capstone Project based on <br><b>Familia Fine Foods</b><br>Burlington, ON"
        "</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    
    nav_options = {
        "Executive Overview": "overview",
        "Product Analysis": "product",
        "Anomaly Analysis": "methods"
    }
    
    choice = st.sidebar.radio(
        label="Dashboard Menu",
        options=list(nav_options.keys()),
        index=0,
        label_visibility="collapsed"
    )
    
    st.sidebar.markdown("<br><br>", unsafe_allow_html=True)
    st.sidebar.markdown("---")
    
    # Developer Footer
    st.sidebar.markdown(
        """
        <div class="sidebar-footer">
            Developed by<br>
            <b>Carlos Borda</b><br>
            <b>Sebastian Gonzalez</b><br>
            <b>Angee Morales</b><br>
            <b>Kelly Bolaños</b><br><br>
            <i>Master in Data Analytics</i><br>
            2026
        </div>
        """,
        unsafe_allow_html=True,
    )

    return nav_options[choice]

# ────────────────────────────────────────────────────────────────
#  VIEW 1 — EXECUTIVE OVERVIEW
# ────────────────────────────────────────────────────────────────

def view_overview(purchases: pd.DataFrame, market: pd.DataFrame):
    # ── Header ───────────────────────────────────────────────
    st.markdown(f"""
    <div style="display: flex; align-items: baseline; gap: 15px; border-bottom: 1px solid #30363d; padding-bottom: 10px; margin-bottom: 15px;">
        <h1 class="view-title" style="margin: 0 !important;">Executive Overview</h1>
        <div style="color: #8b949e; font-size: 0.85rem; line-height: 1.4; border-left: 1px solid #30363d; padding-left: 15px;">
            Executive overview of purchase price anomalies identified through historical trends, market benchmarking, and machine learning forecasts.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Metric Highlight Cards ───────────────────────────────
    df_anom = purchases[purchases["is_any_anom"]]
    purchases["n_methods"] = (
        purchases["is_historical_anom"].astype(int)
        + purchases["is_market_anom"].astype(int)
        + purchases["is_ml_anom"].astype(int)
    )
    consensus = (purchases["n_methods"] >= 2).sum()
    impact_est = (df_anom["unit_price_base"] * 0.15 * df_anom["qty_base"]).sum()
    
    # Calculate Total Amount Analyzed (Sum of all prices * quantities)
    total_spend = (purchases["unit_price_base"] * purchases["qty_base"]).sum()

    m1, m2, m3, m4 = st.columns(4)
    
    with m1:
        metric_card(
            title="Total Amount Analyzed (CAD)",
            value=fmt_currency(total_spend),
            secondary=f"{len(purchases)} purchase lines analyzed",
            icon="📄"
        )
    
    with m2:
        anom_pct = len(df_anom)/len(purchases)*100 if len(purchases) > 0 else 0
        metric_card(
            title="Anomalies Flagged",
            value=f"{len(df_anom):,}",
            secondary=f"↑ {anom_pct:.1f}% of lines",
            icon="🚨",
            trend="down" if anom_pct > 5 else "none"
        )
        
    with m3:
        metric_card(
            title="Consensus Anomalies",
            value=f"{consensus:,}",
            secondary="Flagged by ≥ 2 methods",
            icon="🤝",
            trend="down" if consensus > 0 else "none"
        )
        
    with m4:
        metric_card(
            title="Est. Overcharge Impact (CAD)",
            value=fmt_currency(impact_est),
            secondary="Estimated savings opportunity",
            icon="💰",
            trend="up" # Using Green to show positive opportunity
        )

    st.markdown('<hr style="margin: 10px 0; border: none; border-top: 1px solid #30363d; opacity: 0.3;">', unsafe_allow_html=True)

    # ── Charts Row ───────────────────────────────────────────
    r1c1, r1c2 = st.columns([1, 1])
    with r1c1:
        st.markdown("**Top Products by Anomaly Count**")
        st.plotly_chart(plot_anomaly_histogram(purchases), use_container_width=True)
    with r1c2:
        st.markdown("**Anomaly Rate by Category × Method**")
        st.plotly_chart(plot_heatmap(purchases), use_container_width=True)

    st.markdown('<hr style="margin: 10px 0; border: none; border-top: 1px solid #30363d; opacity: 0.3;">', unsafe_allow_html=True)

    r2c1, r2c2 = st.columns([1, 1.6])
    with r2c1:
        st.markdown("**Anomaly Source Consensus Diagram**")
        st.pyplot(plot_venn_diagram(purchases))
    with r2c2:
        st.markdown("**Price Distribution by Category**")
        if not purchases.empty:
            st.plotly_chart(plot_category_boxplots(purchases), use_container_width=True)

# ────────────────────────────────────────────────────────────────
#  VIEW 2 — PRODUCT PRICE ANALYSIS
# ────────────────────────────────────────────────────────────────

def view_product(purchases: pd.DataFrame, market: pd.DataFrame, dim_product: pd.DataFrame, ml_forecasts: dict):
    # ── Header ───────────────────────────────────────────────
    st.markdown(f"""
    <div style="display: flex; align-items: baseline; gap: 15px; border-bottom: 1px solid #30363d; padding-bottom: 10px; margin-bottom: 15px;">
        <h1 class="view-title" style="margin: 0 !important;">Product Price Analysis</h1>
        <div style="color: #8b949e; font-size: 0.85rem; line-height: 1.4; border-left: 1px solid #30363d; padding-left: 15px;">
            Detailed analysis of purchase price behavior for a selected product, including supplier activity, historical trends, and anomaly signals.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Filter Section (Compact) ─────────────────────────────
    fcol1, fcol2, fcol3 = st.columns([1, 1, 1.5])
    categories = ["All Categories"] + sorted(purchases["category"].dropna().unique())
    sel_cat = fcol1.selectbox("Category", categories, label_visibility="visible")

    df_filtered = purchases.copy()
    if sel_cat != "All Categories":
        df_filtered = df_filtered[df_filtered["category"] == sel_cat]

    vendors = ["All Vendors"] + sorted(df_filtered["vendor_name"].dropna().unique())
    sel_vendor = fcol2.selectbox("Vendor", vendors, label_visibility="visible")
    
    if sel_vendor != "All Vendors":
        df_filtered = df_filtered[df_filtered["vendor_name"] == sel_vendor]

    products = sorted(df_filtered["product_name"].dropna().unique())
    if not products:
        st.warning("No products available.")
        return
    sel_prod = fcol3.selectbox("Product", products, label_visibility="visible")

    # ── Core Data for selected product ──────────────────────
    df_prod = df_filtered[df_filtered["product_name"] == sel_prod]

    if df_prod.empty:
        st.warning("No data available for the selected product.")
        return

    # Compute KPIs
    avg_price     = df_prod["unit_price_base"].mean()
    last_price    = df_prod.sort_values("date_id")["unit_price_base"].iloc[-1]
    n_anomalies   = int(df_prod["is_any_anom"].sum())
    n_purchases   = len(df_prod)
    primary_vendor = (
        df_prod["vendor_name"].value_counts().index[0]
        if "vendor_name" in df_prod.columns and not df_prod["vendor_name"].dropna().empty
        else "N/A"
    )
    price_min = df_prod["unit_price_base"].min()
    price_max = df_prod["unit_price_base"].max()
    total_cost_paid = df_prod["line_total"].sum() if "line_total" in df_prod.columns else 0

    # Date range
    dates = pd.to_datetime(df_prod["date_id"], errors="coerce").dropna()
    if not dates.empty:
        period_str = f"{dates.min().strftime('%b %Y')} – {dates.max().strftime('%b %Y')}"
    else:
        period_str = "N/A"

    # ── Product Purchase Summary Card (Moved to Top) ─────────
    # Render a rich summary card using HTML
    anom_color = "#f85149" if n_anomalies > 0 else "#3fb950"
    st.markdown(f"""
    <div style="background:#161b22;border:1px solid #30363d;border-radius:12px;padding:15px 32px;
                box-shadow:0 4px 16px rgba(0,0,0,0.3);">
        <div style="display:grid;grid-template-columns:repeat(5,1fr);gap:24px;">
            <div>
                <div style="color:#8b949e;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:6px;">Purchase Period</div>
                <div style="color:#ffffff;font-size:1.1rem;font-weight:700;">{period_str}</div>
                <div style="color:#8b949e;font-size:0.78rem;margin-top:3px;">{n_purchases} invoice lines</div>
            </div>
            <div>
                <div style="color:#8b949e;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:6px;">Average Unit Price (CAD)</div>
                <div style="color:#ffffff;font-size:1.1rem;font-weight:700;">{fmt_currency(avg_price)}</div>
                <div style="color:#8b949e;font-size:0.78rem;margin-top:3px;">Range: {fmt_currency(price_min)} – {fmt_currency(price_max)}</div>
            </div>
            <div>
                <div style="color:#8b949e;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:6px;">Latest Purchase Price (CAD)</div>
                <div style="color:#ffffff;font-size:1.1rem;font-weight:700;">{fmt_currency(last_price)}</div>
                <div style="color:#8b949e;font-size:0.78rem;margin-top:3px;">Most recent invoice</div>
            </div>
            <div>
                <div style="color:#8b949e;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:6px;">Total Cost Paid (CAD)</div>
                <div style="color:#ffffff;font-size:1.1rem;font-weight:700;">{fmt_currency(total_cost_paid)}</div>
                <div style="color:#8b949e;font-size:0.78rem;margin-top:3px;">Cumulative line total</div>
            </div>
            <div>
                <div style="color:#8b949e;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.5px;margin-bottom:6px;">Primary Supplier</div>
                <div style="color:#ffffff;font-size:1.1rem;font-weight:700;">{primary_vendor}</div>
                <div style="color:#8b949e;font-size:0.78rem;margin-top:3px;">Highest purchase frequency</div>
            </div>
        </div>
        <div style="border-top:1px solid #30363d;margin:8px 0;"></div>
        <div style="display:flex;align-items:center;gap:12px;">
            <div>
                <span style="color:#8b949e;font-size:0.72rem;text-transform:uppercase;letter-spacing:0.5px;">Detected Anomalies</span>
                <span style="color:{anom_color};font-size:1.2rem;font-weight:700;margin-left:12px;">{n_anomalies}</span>
                <span style="color:#8b949e;font-size:0.82rem;margin-left:8px;">
                    {"Price irregularities flagged — review recommended." if n_anomalies > 0 else "No anomalies detected for this product."}
                </span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<hr style="margin: 10px 0; border: none; border-top: 1px solid #30363d; opacity: 0.3;">', unsafe_allow_html=True)

    # ── Row 1: Price Position + Price Trend ─────────────────
    dp1, dp2 = st.columns([1, 2])

    with dp1:
        st.markdown("**Price Position vs Market Benchmark (CAD)**")
        fig_bullet = plot_bullet_chart(sel_prod, df_prod, market)
        if fig_bullet:
            fig_bullet.update_layout(height=200)
            st.plotly_chart(fig_bullet, use_container_width=True)
        else:
            st.info("No market benchmark data available for this product.")

    with dp2:
        st.markdown("**Purchase Price Trend (CAD)**")
        fig_ts = plot_time_series(sel_prod, df_prod, market)
        fig_ts.update_layout(hovermode="x unified", title_text="", height=300)
        st.plotly_chart(fig_ts, use_container_width=True)

    st.markdown('<hr style="margin: 10px 0; border: none; border-top: 1px solid #30363d; opacity: 0.3;">', unsafe_allow_html=True)

    # ── Row 2: Monthly Total Spend + Category Comparison ──
    ctx1, ctx2 = st.columns(2)

    with ctx1:
        st.markdown("**Monthly Total Spend (CAD)**")
        st.plotly_chart(plot_monthly_spend(df_prod), use_container_width=True)

    with ctx2:
        st.markdown("**Category Price Comparison (CAD)**")
        if "category" in df_prod.columns and not df_prod["category"].dropna().empty:
            prod_category = df_prod["category"].iloc[0]
            df_cat_peers  = purchases[purchases["category"] == prod_category].copy()

            import plotly.graph_objects as go_ctx
            cat_summary = (
                df_cat_peers.groupby("product_name")["unit_price_base"]
                .mean()
                .sort_values()
                .reset_index()
            )
            cat_summary.columns = ["Product", "Avg Price"]
            colors = [
                "#f85149" if r["Product"] == sel_prod else "#58a6ff"
                for _, r in cat_summary.iterrows()
            ]
            fig_cat = go_ctx.Figure(go_ctx.Bar(
                x=cat_summary["Avg Price"],
                y=cat_summary["Product"],
                orientation="h",
                marker_color=colors,
                text=cat_summary["Avg Price"].apply(fmt_currency),
                textposition="auto",
                hovertemplate="%{y}: CAD %{x:.3f}<extra></extra>",
            ))
            fig_cat.update_layout(
                height=280,
                margin=dict(l=0, r=0, t=10, b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#ffffff"),
                xaxis=dict(title="Average Unit Price (CAD)", gridcolor="#30363d"),
                yaxis=dict(title="", gridcolor="rgba(0,0,0,0)"),
            )
            st.plotly_chart(fig_cat, use_container_width=True)

    st.markdown('<hr style="margin: 10px 0; border: none; border-top: 1px solid #30363d; opacity: 0.3;">', unsafe_allow_html=True)
    # ── Detailed Records ─────────────────────────────────────
    with st.expander("Invoice Records", expanded=False):
        # Prepare columns for display - filter to what exists to be safe
        table_cols = ["invoice_id", "date_id", "vendor_name", "unit_price_base", "line_total", "is_any_anom", "anomaly_flags"]
        available_cols = [c for c in table_cols if c in df_prod.columns]
        
        # Sort by date descending
        disp = df_prod.sort_values("date_id", ascending=False)[available_cols].copy()
        
        # Format Date to day only
        if "date_id" in disp.columns:
            disp["date_id"] = pd.to_datetime(disp["date_id"]).dt.strftime('%Y-%m-%d')
            
        # Rename for clean UI
        col_map = {
            "invoice_id": "Invoice ID",
            "date_id": "Date",
            "vendor_name": "Vendor",
            "unit_price_base": "Unit Price (CAD)",
            "line_total": "Total Cost (CAD)",
            "is_any_anom": "Anomaly",
            "anomaly_flags": "Flagged By"
        }
        disp = disp.rename(columns=col_map)
        
        st.dataframe(
            disp.style
                .applymap(lambda v: "color: #f85149; font-weight:bold" if v is True else "", subset=["Anomaly"] if "Anomaly" in disp.columns else [])
                .format({
                    "Unit Price (CAD)": "CAD ${:.3f}", 
                    "Total Cost (CAD)": "CAD ${:.2f}"
                }, na_rep="-"),
            use_container_width=True,
            hide_index=True
        )

# ────────────────────────────────────────────────────────────────
#  VIEW 3 — DETECTION METHODS EXPLORER
# ────────────────────────────────────────────────────────────────

def view_methods(purchases: pd.DataFrame, market: pd.DataFrame, dim_product: pd.DataFrame, ml_forecasts: dict):
    # Standard layout for Plotly charts in this view
    _DM_LAYOUT = dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#ffffff"),
        title_text="",
        margin=dict(l=0, r=0, t=10, b=0),
    )
    st.markdown(f"""
    <div style="display: flex; align-items: baseline; gap: 15px; border-bottom: 1px solid #30363d; padding-bottom: 10px; margin-bottom: 15px;">
        <h1 class="view-title" style="margin: 0 !important;">Anomaly Analysis</h1>
        <div style="color: #8b949e; font-size: 0.85rem; line-height: 1.4; border-left: 1px solid #30363d; padding-left: 15px;">
            Purchase prices are evaluated against historical trends, market benchmarks, and machine learning forecasts. Significant deviations are flagged as potential anomalies for further investigation.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tabs ─────────────────────────────────────────────────
    tab_hist, tab_mkt, tab_ml = st.tabs(["Historical", "Market Benchmark", "ML Forecast"])

    # ─── HELPERS (shared) ────────────────────────────────────
    def _method_description(text: str):
        st.markdown(f"""
        <div style="background:#161b22;border:1px solid #30363d;border-radius:8px;padding:12px 20px;margin-bottom:12px;">
            <span style="color:#8b949e;font-size:0.82rem;line-height:1.5;">{text}</span>
        </div>
        """, unsafe_allow_html=True)

    def _kpi_row(total_anom, anom_rate, avg_dev, n_affected, n_analyzed, n_total, label="Products"):
        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            metric_card("Overprice Anomalies", f"{total_anom:,}", icon="🚨", trend="down" if total_anom > 0 else "none")
        with k2:
            metric_card("Anomaly Rate", f"{anom_rate:.1f}%", secondary="of analyzed lines", icon="📊", trend="down" if anom_rate > 0 else "none")
        with k3:
            metric_card("Avg Overprice", f"{avg_dev:+.1f}%", secondary="above expected price", icon="📈")
        with k4:
            metric_card(
                "Product Coverage",
                f"{n_affected} / {n_analyzed}",
                secondary=f"with anomalies — of {n_total} total",
                icon="📦",
            )
        with k5:
            metric_card("Est. Impact (CAD)", fmt_currency(impact), secondary="Estimated exposure", icon="💰", trend="up")

    def _compute_kpis(df_anom, df_analyzed, method="Historical"):
        total_anom = len(df_anom)
        total_analyzed = len(df_analyzed)
        anom_rate  = (total_anom / total_analyzed * 100) if total_analyzed > 0 else 0
        n_affected = df_anom["product_name"].nunique()
        n_analyzed = df_analyzed["product_name"].nunique()
        
        # Avg deviation from product mean (as proxy if ML target is missing)
        if not df_anom.empty:
            means = purchases.groupby("product_name")["unit_price_base"].mean()
            df_dev = df_anom.copy()
            df_dev["_mean"] = df_dev["product_name"].map(means)
            
            # For ML, we only care about the overprice magnitude
            # If a record is an anomaly but below mean (rare for overpriced flags), 
            # we filter it out for the 'Avg Overprice' KPI to match user expectation
            if method == "ML":
                df_dev = df_dev[df_dev["unit_price_base"] > df_dev["_mean"]].copy()

            if not df_dev.empty:
                df_dev["_dev_pct"] = ((df_dev["unit_price_base"] - df_dev["_mean"]) / df_dev["_mean"]) * 100
                avg_dev = df_dev["_dev_pct"].mean()
                # Impact = cost paid above the expected baseline
                impact  = ((df_dev["unit_price_base"] - df_dev["_mean"]) * df_dev["qty_base"]).sum()
            else:
                avg_dev = impact = 0
        else:
            avg_dev = impact = 0
            
        return total_anom, anom_rate, avg_dev, n_affected, n_analyzed, impact

    def _deviation_color_style(val):
        """Apply color based on absolute deviation."""
        try:
            v = float(val.replace('%','').replace('+',''))
        except (ValueError, AttributeError):
            return ""
        if abs(v) > 10:
            return "color: #f85149; font-weight: bold;"
        elif abs(v) > 5:
            return "color: #f0883e; font-weight: bold;"
        return ""

    def _anomaly_detail_table(df_m, method_label):
        if df_m.empty:
            st.success(f"No {method_label} anomalies detected.")
            return

        # Prepare base columns
        disp = df_m[["date_id", "product_name", "vendor_name", "unit_price_base"]].copy()
        disp["date_id"] = pd.to_datetime(disp["date_id"]).dt.strftime('%Y-%m-%d')
        
        # Calculate deviation based on the specific method logic
        if method_label == "Market" and "market_benchmark" in df_m.columns:
            # Use the specific market benchmark for this anomaly
            disp["expected_price"] = df_m["market_benchmark"]
        else:
            # Default to historical mean for other methods (Historical, ML)
            historical_means = purchases.groupby("product_name")["unit_price_base"].mean()
            disp["expected_price"] = disp["product_name"].map(historical_means)

        disp["deviation_pct"] = ((disp["unit_price_base"] - disp["expected_price"]) / disp["expected_price"]) * 100
        
        # User requested Market Benchmark to ONLY show overprice (already filtered in parent, but double check here)
        if method_label == "Market":
            disp = disp[disp["deviation_pct"] > 0].copy()

        disp = disp.sort_values("date_id", ascending=False)
        disp.columns = ["Date", "Product", "Vendor", "Unit Price (CAD)", "Expected Price (CAD)", "Deviation (%)"]

        # Format
        formatted_disp = disp.copy()
        formatted_disp["Deviation (%)"] = formatted_disp["Deviation (%)"].apply(lambda v: f"{v:+.1f}%")

        styled = formatted_disp.style.format({
            "Unit Price (CAD)": "CAD ${:.3f}",
            "Expected Price (CAD)": "CAD ${:.3f}",
        }, na_rep="-").applymap(_deviation_color_style, subset=["Deviation (%)"])

        st.dataframe(styled, use_container_width=True, hide_index=True)

    def _ml_forecast_detail_table(df_anom):
        """Display Flagged ML Forecast Detail from pre-computed benchmark merge."""
        if df_anom.empty:
            st.success("No ML anomalies detected.")
            return

        rows = []
        for _, prow in df_anom.iterrows():
            pdate = pd.to_datetime(prow["date_id"])
            pdate_str = pdate.strftime('%Y-%m-%d')
            
            pred = prow.get("ml_predicted", np.nan)
            ci_low = prow.get("ci_lower", np.nan)
            ci_high = prow.get("ci_upper", np.nan)
            model_name = prow.get("model_name", "ML Model")
            
            is_above = prow["unit_price_base"] > ci_high if pd.notna(ci_high) else False
            is_below = prow["unit_price_base"] < ci_low if pd.notna(ci_low) else False
            
            status = "🔴 Above CI" if is_above else ("🔵 Below CI" if is_below else "⚪ Unknown")
            flagged = "🔴" if is_above else ("🔵" if is_below else "·")
            
            rows.append({
                "Date": pdate_str,
                "Product": prow["product_name"],
                "Vendor": prow["vendor_name"],
                "FF Price": prow["unit_price_base"],
                "ML Predicted": pred,
                "Flagged": flagged,
                "CI Lower": ci_low,
                "CI Upper": ci_high,
                "Model": model_name,
                "Status": status
            })

        if not rows:
            st.success("No validated ML anomalies for this specific selection.")
            return

        disp = pd.DataFrame(rows).sort_values("Date", ascending=False)
        
        def _color_status(v):
            if 'Above' in str(v): return 'color: #f85149;'
            elif 'Below' in str(v): return 'color: #58a6ff;'
            return ''
            
        st.dataframe(
            disp.style.format({
                "FF Price": "CAD ${:.2f}",
                "ML Predicted": "CAD ${:.2f}",
                "CI Lower": "CAD ${:.2f}",
                "CI Upper": "CAD ${:.2f}",
            }, na_rep="-").applymap(_color_status, subset=["Status"]),
            use_container_width=True, hide_index=True
        )
        st.caption(f"Showing {len(disp)} flagged records compared against ML specific expectations.")

    total_lines = len(purchases)
    _divider = '<hr style="margin: 10px 0; border: none; border-top: 1px solid #30363d; opacity: 0.3;">'

    # ═══════════════════════════════════════════════════════════
    #  TAB 1 — HISTORICAL
    # ═══════════════════════════════════════════════════════════
    with tab_hist:
        _method_description(
            "This method identifies anomalies by comparing purchase prices against the <b>historical price behavior</b> "
            "of the same product using statistical thresholds (Z-Score and IQR). "
            "A price is flagged when it falls outside the expected historical distribution."
        )

        df_hist = purchases[purchases["is_historical_anom"]].copy()
        total_products = purchases["product_name"].nunique()
        
        total_anom, anom_rate, avg_dev, n_affected, n_analyzed, impact = _compute_kpis(df_hist, purchases)
        _kpi_row(total_anom, anom_rate, avg_dev, n_affected, n_analyzed, total_products)

        st.markdown(_divider, unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Price Deviation Distribution**")
            st.plotly_chart(dm_price_deviation_histogram(purchases, "is_historical_anom"), use_container_width=True)
        with c2:
            st.markdown("**Products with Most Historical Anomalies**")
            st.plotly_chart(dm_top_anomaly_products(purchases, "is_historical_anom"), use_container_width=True)

        st.markdown(_divider, unsafe_allow_html=True)

        with st.expander("Detailed Anomaly Records — Historical", expanded=False):
            _anomaly_detail_table(df_hist, "Historical")

    # ═══════════════════════════════════════════════════════════
    #  TAB 2 — MARKET BENCHMARK (External Comparisons)
    # ═══════════════════════════════════════════════════════════
    with tab_mkt:
        _method_description(
            "This method identifies anomalies by comparing purchase prices against <b>external market benchmarks</b>, "
            "including web-scraped retail prices (No Frills, Food Basics, Metro) and official government indexes (StatCan Toronto). "
            "A purchase is flagged as an <b>overprice anomaly</b> when the paid price exceeds the relevant market "
            "benchmark by more than 20%."
        )

        # ── Step 1: Filter to purchases flagged in the database ──
        # Strictly follow the 'Market' flag in anomaly_flags
        df_mkt_flagged = purchases[purchases["is_market_anom"]].copy()
        
        # ── Step 2: Replicate Notebook Step 5 Detail Logic ──
        # We need to find the specific comparison(s) that triggered the flag
        SCRAPING_SOURCES = ['SCRAPE_NOFRILLS', 'SCRAPE_FOODBASICS', 'SCRAPE_METRO']
        MAX_DAYS = 7
        
        results = []
        for _, prow in df_mkt_flagged.iterrows():
            pid = prow['product_id']
            pdate = prow['date_id']
            pprice = prow['unit_price_base']
            
            # Find closest records in all market data for this product
            mkt_subset = market[market['product_id'] == pid]
            if mkt_subset.empty: continue
            
            # Group by source to find the closest match for each
            for src_name, src_group in mkt_subset.groupby('source_name'):
                time_diff = (src_group['date_id'] - pdate).abs()
                closest_idx = time_diff.idxmin()
                closest = src_group.loc[closest_idx]
                days_apart = time_diff.loc[closest_idx].days
                
                # Apply the same proximity filters as the notebook
                keep = False
                if src_name in SCRAPING_SOURCES and days_apart <= MAX_DAYS:
                    keep = True
                elif src_name == 'STATCAN_DAILY' and days_apart <= MAX_DAYS:
                    keep = True
                elif src_name == 'STATCAN_MONTHLY':
                    if closest['date_id'].year == pdate.year and closest['date_id'].month == pdate.month:
                        keep = True
                
                if keep:
                    m_price = closest['price_base']
                    dev = ((pprice - m_price) / m_price * 100) if m_price > 0 else 0
                    # Only keep the OVERPRICE ones (as requested by user previously)
                    if dev > 20:
                        results.append({
                            'purchase_fact_id': prow['purchase_fact_id'],
                            'Purchase Date': pdate,
                            'Product': prow['product_name'],
                            'Vendor': prow['vendor_name'],
                            'FF Price': pprice,
                            'Source': src_name,
                            'Market Date': closest['date_id'],
                            'Market Price': m_price,
                            'Market Deviation (%)': dev,
                            'Category': prow['category'],
                            'qty_base': prow['qty_base']
                        })

        df_mkt_detail = pd.DataFrame(results)
        
        # ── Step 3: KPIs ──
        # To match the notebook's "Flagged by Market: 103", we count unique purchase lines
        if not df_mkt_detail.empty:
            df_mkt_unique = df_mkt_detail.sort_values("Market Deviation (%)", ascending=False).drop_duplicates("purchase_fact_id")
        else:
            df_mkt_unique = pd.DataFrame()

        # "Total Products Analyzed" are those with any benchmark available
        analyzed_pnames = set(market["product_name"].unique())
        df_analyzed = purchases[purchases["product_name"].isin(analyzed_pnames)]
        
        total_purchases_analyzed = df_analyzed["purchase_fact_id"].nunique()
        n_anom = len(df_mkt_unique)
        n_products_affected = df_mkt_unique["Product"].nunique() if not df_mkt_unique.empty else 0
        anom_rate = (n_anom / total_purchases_analyzed * 100) if total_purchases_analyzed > 0 else 0
        
        if not df_mkt_unique.empty:
            avg_dev = df_mkt_unique["Market Deviation (%)"].mean()
            # Impact = Extra cost paid above benchmark (using the worst-case benchmark per purchase)
            impact = ((df_mkt_unique["FF Price"] - df_mkt_unique["Market Price"]) * df_mkt_unique["qty_base"]).sum()
        else:
            avg_dev = impact = 0

        k1, k2, k3, k4, k5 = st.columns(5)
        with k1:
            metric_card("Overprice Anomalies", f"{n_anom:,}", icon="🚨", trend="down" if n_anom > 0 else "none")
        with k2:
            metric_card("Anomaly Rate", f"{anom_rate:.1f}%", secondary="of benchmarked purchases", icon="📊", trend="down" if anom_rate > 0 else "none")
        with k3:
            metric_card("Avg Overprice", f"{avg_dev:+.1f}%", secondary="above benchmark", icon="📈")
        with k4:
            metric_card("Product Coverage", f"{n_products_affected} / {len(analyzed_pnames)}", secondary="with anomalies", icon="📦")
        with k5:
            metric_card("Est. Impact (CAD)", fmt_currency(impact), secondary="Estimated exposure", icon="💰", trend="up")

        st.markdown(_divider, unsafe_allow_html=True)

        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Purchase Price vs Market Benchmark**")
            # We use the unique comparison for the scatter to avoid duplicate points per purchase
            if not df_mkt_unique.empty:
                fig_scat = px.scatter(
                    df_mkt_unique, x="Market Price", y="FF Price", color="Category",
                    hover_data=["Product"], labels={"Market Price": "Benchmark (CAD)", "FF Price": "Paid (CAD)"}
                )
                max_v = max(df_mkt_unique["FF Price"].max(), df_mkt_unique["Market Price"].max()) * 1.1
                fig_scat.add_trace(go.Scatter(x=[0, max_v], y=[0, max_v], mode="lines", line=dict(dash="dash", color="grey"), showlegend=False))
                fig_scat.update_layout(**_DM_LAYOUT, height=320)
                st.plotly_chart(fig_scat, use_container_width=True)
            else:
                st.info("No anomalies to display in scatter.")
        with c2:
            st.markdown("**Avg Price Difference by Category**")
            if not df_mkt_unique.empty:
                cat_data = df_mkt_unique.groupby("Category")["Market Deviation (%)"].mean().sort_values().reset_index()
                fig_cat = px.bar(cat_data, x="Market Deviation (%)", y="Category", orientation="h", color_discrete_sequence=["#f85149"])
                fig_cat.update_layout(**_DM_LAYOUT, height=320)
                st.plotly_chart(fig_cat, use_container_width=True)
            else:
                st.info("No anomalies to display in bar chart.")

        st.markdown(_divider, unsafe_allow_html=True)

        with st.expander("Flagged Market Comparisons Detail", expanded=True):
            if df_mkt_detail.empty:
                st.success("No detailed market anomalies found.")
            else:
                table_disp = df_mkt_detail.drop(columns=["Category", "qty_base"]).copy()
                table_disp["Purchase Date"] = table_disp["Purchase Date"].dt.strftime('%Y-%m-%d')
                table_disp["Market Date"] = table_disp["Market Date"].dt.strftime('%Y-%m-%d')
                
                st.dataframe(
                    table_disp.style.format({
                        "FF Price": "CAD ${:.2f}",
                        "Market Price": "CAD ${:.2f}",
                        "Market Deviation (%)": "{:+.1f}%"
                    }).applymap(_deviation_color_style, subset=["Market Deviation (%)"]),
                    use_container_width=True, hide_index=True
                )


    # ═══════════════════════════════════════════════════════════
    #  TAB 3 — ML FORECAST
    # ═══════════════════════════════════════════════════════════
    with tab_ml:
        _method_description(
            "This method uses a <b>Machine Learning time-series model</b> trained on historical government data (Statistics Canada) "
            "and enriched with seasonality and inflation features. "
            "A price is flagged when it falls outside the model's 95% confidence interval for the predicted price."
        )

        # ── Build monthly-aggregated ML benchmark from StatCan data ──
        # Replicates the notebook's logic: for daily-model products, average
        # StatCan daily prices by month; for monthly-model products use the
        # forecast point directly. Then compare FF price against CI.
        def _build_ml_benchmark(purchases_df, market_df, ml_cfg):
            daily_cfg = ml_cfg.get("daily", {})
            monthly_cfg = ml_cfg.get("monthly", {})
            all_pids = set(daily_cfg.keys()) | set(monthly_cfg.keys())
            
            rows = []
            for pid_str in all_pids:
                pid_int = int(pid_str)
                d_data = daily_cfg.get(pid_str)
                m_data = monthly_cfg.get(pid_str)
                
                if d_data:
                    # Daily model product: aggregate StatCan daily (source_id=3) prices by month
                    sc = market_df[(market_df["product_id"] == pid_int) & (market_df["source_id"] == 3)].copy()
                    if sc.empty:
                        continue
                    sc["month"] = pd.to_datetime(sc["date_id"]).dt.to_period("M").dt.to_timestamp()
                    monthly_avg = sc.groupby("month")["price_base"].mean().reset_index()
                    std = d_data.get("val_residual_std", 0)
                    for _, r in monthly_avg.iterrows():
                        rows.append({
                            "product_id": pid_int, "month": r["month"],
                            "ml_predicted": r["price_base"], "std": std,
                            "ci_lower": max(0, r["price_base"] - 1.96 * std),
                            "ci_upper": r["price_base"] + 1.96 * std,
                            "model_name": d_data.get("best_model", "Daily ML"),
                            "source": "Daily"
                        })
                elif m_data:
                    # Monthly model: use backtest + forecast points from ml_forecasts.json
                    std = m_data.get("val_residual_std", 0)
                    pts = m_data.get("backtest", []) + m_data.get("forecast", [])
                    for pt in pts:
                        dt = pd.to_datetime(pt.get("month", pt.get("date")))
                        pred = pt.get("backtest_pred", pt.get("predicted_price"))
                        if pred is not None:
                            rows.append({
                                "product_id": pid_int, "month": dt,
                                "ml_predicted": pred, "std": std,
                                "ci_lower": max(0, pred - 1.96 * std),
                                "ci_upper": pred + 1.96 * std,
                                "model_name": m_data.get("best_model", "Monthly ML"),
                                "source": "Monthly"
                            })
            return pd.DataFrame(rows)

        ml_bench = _build_ml_benchmark(purchases, market, ml_forecasts)
        
        # Merge purchases with ML benchmark by (product_id, purchase_month)
        purch_eval = purchases.copy()
        purch_eval["purchase_month"] = pd.to_datetime(purch_eval["date_id"]).dt.to_period("M").dt.to_timestamp()
        
        purch_ml = purch_eval.merge(
            ml_bench, left_on=["product_id", "purchase_month"],
            right_on=["product_id", "month"], how="left"
        )
        
        # Flag: FF price falls OUTSIDE the 95% CI
        # Flag: FF price falls OUTSIDE the 95% CI
        # For the dashboard, we only consider OVERPRICE anomalies (above upper CI)
        purch_ml["is_ml_validated"] = (
            (purch_ml["unit_price_base"] > purch_ml["ci_upper"])
        ).fillna(False)
        
        df_ml = purch_ml[purch_ml["is_ml_validated"]].copy()
        
        df_ml_analyzed = purch_ml[purch_ml["ci_upper"].notna()]
        total_products_analyzed = df_ml_analyzed["product_name"].nunique()
        total_products_overall = purchases["product_name"].nunique()
        
        total_anom = len(df_ml)
        total_analyzed = len(df_ml_analyzed)
        anom_rate = (total_anom / total_analyzed * 100) if total_analyzed > 0 else 0
        n_affected = df_ml["product_name"].nunique()
        
        if not df_ml.empty:
            df_ml["_dev_pct"] = ((df_ml["unit_price_base"] - df_ml["ml_predicted"]) / df_ml["ml_predicted"]) * 100
            avg_dev = df_ml["_dev_pct"].mean()
            # Impact = Extra cost paid above ML forecast baseline (ML Predicted price)
            impact = ((df_ml["unit_price_base"] - df_ml["ml_predicted"]) * df_ml["qty_base"]).sum()
        else:
            avg_dev = impact = 0
            
        _kpi_row(total_anom, anom_rate, avg_dev, n_affected, total_products_analyzed, total_products_overall)

        st.markdown(_divider, unsafe_allow_html=True)

        # Forecast vs Actual + Error Distribution
        flagged_products = sorted(df_ml["product_name"].dropna().unique())
        
        c1, c2 = st.columns([1.6, 1])
        with c1:
            st.markdown("**ML Forecast vs Actual Purchase Price**")
            sel_prod_name = st.selectbox("Select flagged product", flagged_products, label_visibility="collapsed")
            st.plotly_chart(dm_forecast_vs_actual_ts(purchases, market, dim_product, [sel_prod_name], ml_forecasts), use_container_width=True)
        with c2:
            st.markdown("**Products with Most ML Anomalies**")
            st.plotly_chart(dm_ml_top_anomaly_products(df_ml), use_container_width=True)

        st.markdown(_divider, unsafe_allow_html=True)

        with st.expander("Flagged ML Forecast Detail", expanded=True):
            df_ml_filtered = df_ml[df_ml["product_name"] == sel_prod_name]
            _ml_forecast_detail_table(df_ml_filtered)

# ────────────────────────────────────────────────────────────────
#  MAIN
# ────────────────────────────────────────────────────────────────

def main():
    inject_custom_css()
    try:
        dim_product, dim_vendor, dim_source, purchases, market, ml_forecasts = load_all_data()
    except Exception as exc:
        st.error(f"Error: {exc}")
        st.stop()
    
    view = build_sidebar()
    if view == "overview": view_overview(purchases, market)
    elif view == "product": view_product(purchases, market, dim_product, ml_forecasts)
    elif view == "methods": view_methods(purchases, market, dim_product, ml_forecasts)

if __name__ == "__main__":
    main()
