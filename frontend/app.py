import streamlit as st
import sqlite3
import pandas as pd
import subprocess
import os
import sys
import time
import plotly.graph_objects as go
import yfinance as yf

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="SENTINEL — BMAI Inventory",
    layout="wide",
    page_icon="⬡",
    initial_sidebar_state="expanded"
)

# --- INJECT CUSTOM CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    background-color: #070B14;
    color: #E2E8F0;
}
.stApp {
    background: linear-gradient(135deg, #070B14 0%, #0D1421 50%, #070B14 100%);
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 2rem 3rem; max-width: 100%; }

.hero-header {
    background: linear-gradient(90deg, rgba(0,212,255,0.08) 0%, rgba(0,255,136,0.05) 100%);
    border: 1px solid rgba(0,212,255,0.2);
    border-radius: 16px;
    padding: 2rem 2.5rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.hero-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #00D4FF, #00FF88, transparent);
}
.hero-title {
    font-family: 'Space Mono', monospace;
    font-size: 2.2rem;
    font-weight: 700;
    background: linear-gradient(90deg, #00D4FF, #00FF88);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin: 0;
    letter-spacing: -1px;
}
.hero-subtitle {
    color: #64748B;
    font-size: 0.9rem;
    margin-top: 0.4rem;
    font-family: 'Space Mono', monospace;
    letter-spacing: 2px;
    text-transform: uppercase;
}
.hero-badge {
    display: inline-block;
    background: rgba(0,255,136,0.1);
    border: 1px solid rgba(0,255,136,0.3);
    color: #00FF88;
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    padding: 0.2rem 0.8rem;
    border-radius: 100px;
    margin-right: 0.5rem;
    letter-spacing: 1px;
}
.metric-card {
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1.5rem;
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}
.metric-card:hover {
    border-color: rgba(0,212,255,0.3);
    background: rgba(0,212,255,0.05);
    transform: translateY(-2px);
}
.metric-value {
    font-family: 'Space Mono', monospace;
    font-size: 2rem;
    font-weight: 700;
    color: #00D4FF;
}
.metric-label {
    font-size: 0.75rem;
    color: #64748B;
    text-transform: uppercase;
    letter-spacing: 2px;
    margin-top: 0.3rem;
}
.metric-icon { font-size: 1.5rem; margin-bottom: 0.5rem; }

/* ── PRICE CARD ── */
.price-card {
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 12px;
    padding: 1.2rem 1.5rem;
    margin-bottom: 0.75rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    transition: all 0.3s ease;
}
.price-card:hover {
    border-color: rgba(0,212,255,0.2);
    background: rgba(0,212,255,0.03);
}
.price-material {
    font-size: 0.85rem;
    color: #CBD5E1;
    font-weight: 500;
}
.price-symbol {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    color: #475569;
    margin-top: 0.15rem;
}
.price-value {
    font-family: 'Space Mono', monospace;
    font-size: 1.1rem;
    font-weight: 700;
    color: #00D4FF;
    text-align: right;
}
.price-change-pos {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    color: #00FF88;
    text-align: right;
}
.price-change-neg {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    color: #FF4444;
    text-align: right;
}
.price-na {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    color: #475569;
}

.status-row {
    display: flex;
    align-items: center;
    gap: 0.75rem;
    padding: 0.75rem 1rem;
    background: rgba(255,255,255,0.02);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 8px;
    margin-bottom: 0.5rem;
}
.status-dot {
    width: 8px; height: 8px;
    border-radius: 50%;
    background: #00FF88;
    box-shadow: 0 0 8px #00FF88;
    animation: pulse 2s infinite;
    flex-shrink: 0;
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
}
.status-label { font-size: 0.85rem; color: #CBD5E1; flex-grow: 1; }
.status-tag {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    color: #00FF88;
    background: rgba(0,255,136,0.1);
    padding: 0.15rem 0.5rem;
    border-radius: 4px;
}
.stock-item { margin-bottom: 1.2rem; }
.stock-header {
    display: flex;
    justify-content: space-between;
    margin-bottom: 0.4rem;
    font-size: 0.85rem;
}
.stock-name { color: #CBD5E1; font-weight: 500; }
.stock-value { font-family: 'Space Mono', monospace; color: #00D4FF; }
.stock-bar-bg {
    height: 6px;
    background: rgba(255,255,255,0.06);
    border-radius: 100px;
    overflow: hidden;
}
.stock-bar-fill { height: 100%; border-radius: 100px; }
.stButton > button {
    background: linear-gradient(135deg, #00D4FF, #00FF88) !important;
    color: #070B14 !important;
    font-family: 'Space Mono', monospace !important;
    font-weight: 700 !important;
    font-size: 0.85rem !important;
    letter-spacing: 1px !important;
    border: none !important;
    border-radius: 8px !important;
    padding: 0.75rem 1.5rem !important;
    width: 100% !important;
    transition: all 0.3s ease !important;
    text-transform: uppercase !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(0,212,255,0.3) !important;
}
[data-testid="stSidebar"] {
    background: rgba(7,11,20,0.95) !important;
    border-right: 1px solid rgba(255,255,255,0.06) !important;
}
[data-testid="stSidebar"] .block-container { padding: 2rem 1.5rem !important; }
.section-header {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: #475569;
    margin-bottom: 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid rgba(255,255,255,0.06);
}
.log-terminal {
    background: #020408;
    border: 1px solid rgba(0,212,255,0.15);
    border-radius: 12px;
    padding: 1.5rem;
    font-family: 'Space Mono', monospace;
    font-size: 0.78rem;
    line-height: 1.8;
    color: #00FF88;
    max-height: 300px;
    overflow-y: auto;
    white-space: pre-wrap;
}
.alert-banner {
    background: rgba(255,184,0,0.08);
    border: 1px solid rgba(255,184,0,0.25);
    border-left: 3px solid #FFB800;
    border-radius: 8px;
    padding: 0.75rem 1rem;
    font-size: 0.85rem;
    color: #FFB800;
    margin-bottom: 1rem;
}
hr { border-color: rgba(255,255,255,0.06) !important; }
</style>
""", unsafe_allow_html=True)

# --- DATABASE ---
DB_PATH = "/home/aayush/Desktop/Agentic_Blockchain_BMAI_System/factory_master.db"

def get_inventory():
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query("SELECT * FROM inventory", conn)
        conn.close()
        return df
    except:
        return pd.DataFrame()

def get_stock_color(pct):
    if pct >= 70: return "#00FF88"
    if pct >= 35: return "#FFB800"
    return "#FF4444"

# --- LIVE PRICES ---
# Maps your material names to Yahoo Finance ticker symbols
MATERIAL_TICKERS = {
    "Copper":    ("HG=F",  "USD/lb"),
    "Gold":      ("GC=F",  "USD/oz"),
    "Silver":    ("SI=F",  "USD/oz"),
    "Palladium": ("PA=F",  "USD/oz"),
    "Crude Oil": ("CL=F",  "USD/bbl"),
}

@st.cache_data(ttl=60)  # Cache for 60 seconds — refreshes every minute
def fetch_live_prices():
    """
    Fetches real-time commodity prices from Yahoo Finance.
    Cached for 60 seconds so we don't hammer the API on every rerun.
    """
    prices = {}
    for material, (ticker, unit) in MATERIAL_TICKERS.items():
        try:
            data = yf.Ticker(ticker)
            info = data.fast_info
            price = info.last_price
            prev_close = info.previous_close
            change_pct = ((price - prev_close) / prev_close * 100) if prev_close else 0
            prices[material] = {
                "price": price,
                "change_pct": change_pct,
                "unit": unit,
                "ticker": ticker
            }
        except Exception as e:
            prices[material] = {
                "price": None,
                "change_pct": None,
                "unit": unit,
                "ticker": ticker
            }
    return prices

# --- HERO HEADER ---
st.markdown("""
<div class="hero-header">
    <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:1rem;">
        <div>
            <h1 class="hero-title">⬡ SENTINEL</h1>
            <p class="hero-subtitle">Blockchain-Monitored Agentic AI · Factory Operations</p>
            <div style="margin-top:1rem;">
                <span class="hero-badge">LIVE</span>
                <span class="hero-badge">HYPERLEDGER FABRIC</span>
                <span class="hero-badge">QWEN 2.5</span>
            </div>
        </div>
        <div style="text-align:right;">
            <div style="font-family:'Space Mono',monospace; font-size:0.7rem; color:#475569;">SYSTEM TIME</div>
            <div style="font-family:'Space Mono',monospace; font-size:1.1rem; color:#00D4FF;">
""" + time.strftime("%H:%M:%S · %d %b %Y") + """
            </div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# --- FETCH DATA ---
df = get_inventory()

# --- TOP METRICS ROW ---
if not df.empty:
    material_col = 'material'
    stock_col = 'stock_level'
    min_col = 'min_required' if 'min_required' in df.columns else None

    total_items = len(df)
    critical = int((df[stock_col] < df[min_col]).sum()) if min_col else 0
    healthy = total_items - critical
    total_stock = float(df[stock_col].sum())

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="metric-card"><div class="metric-icon">📦</div><div class="metric-value">{total_items}</div><div class="metric-label">Total Materials</div></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="metric-card"><div class="metric-icon">✅</div><div class="metric-value" style="color:#00FF88">{healthy}</div><div class="metric-label">Healthy Stock</div></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="metric-card"><div class="metric-icon">⚠️</div><div class="metric-value" style="color:#FFB800">{critical}</div><div class="metric-label">Critical Alerts</div></div>', unsafe_allow_html=True)
    with c4:
        st.markdown(f'<div class="metric-card"><div class="metric-icon">📊</div><div class="metric-value">{total_stock:,.0f}</div><div class="metric-label">Total Units</div></div>', unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# --- MAIN LAYOUT ---
left, right = st.columns([3, 1], gap="large")

with left:
    # ── INVENTORY CHART ──
    st.markdown('<div class="section-header">Live Inventory Levels</div>', unsafe_allow_html=True)

    if not df.empty:
        material_col = 'material'
        stock_col = 'stock_level'
        min_col = 'min_required' if 'min_required' in df.columns else None

        colors = [get_stock_color(
            (row[stock_col] / max(row[min_col], 1) * 100) if min_col else 100
        ) for _, row in df.iterrows()]

        fig = go.Figure()

        if min_col:
            fig.add_trace(go.Bar(
                name='Minimum Required',
                x=df[material_col],
                y=df[min_col],
                marker_color='rgba(255,255,255,0.06)',
                marker_line_color='rgba(255,255,255,0.15)',
                marker_line_width=1,
            ))

        fig.add_trace(go.Bar(
            name='Current Stock',
            x=df[material_col],
            y=df[stock_col],
            marker_color=colors,
            marker_line_color='rgba(0,0,0,0)',
            text=[f"<b>{v:.1f}</b>" for v in df[stock_col]],
            textposition='outside',
            textfont=dict(family='Space Mono', size=14, color='white'),
        ))

        fig.update_layout(
            barmode='overlay',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='DM Sans', color='#64748B'),
            xaxis=dict(showgrid=False, tickfont=dict(family='DM Sans', size=11, color='#94A3B8'), linecolor='rgba(255,255,255,0.06)'),
            yaxis=dict(showgrid=True, gridcolor='rgba(255,255,255,0.04)', tickfont=dict(family='Space Mono', size=10, color='#475569'), linecolor='rgba(255,255,255,0.06)'),
            legend=dict(orientation='h', yanchor='bottom', y=1.02, xanchor='right', x=1, font=dict(size=11, color='#64748B'), bgcolor='rgba(0,0,0,0)'),
            margin=dict(l=0, r=0, t=60, b=0),
            height=340,
        )
        st.plotly_chart(fig, use_container_width=True)

        # ── MATERIAL DETAIL BARS ──
        st.markdown('<div class="section-header" style="margin-top:1.5rem;">Material Detail</div>', unsafe_allow_html=True)

        for _, row in df.iterrows():
            mat = row[material_col]
            stock = float(row[stock_col])
            min_req = float(row[min_col]) if min_col else 50
            pct = min(stock / max(min_req, 1) * 100, 100)
            color = get_stock_color(pct)
            status = "CRITICAL" if pct < 35 else ("LOW" if pct < 70 else "OPTIMAL")
            st.markdown(f"""
            <div class="stock-item">
                <div class="stock-header">
                    <span class="stock-name">{mat}</span>
                    <span class="stock-value">{stock:.1f} / {min_req:.1f} units</span>
                </div>
                <div class="stock-bar-bg">
                    <div class="stock-bar-fill" style="width:{pct:.1f}%; background:{color};"></div>
                </div>
                <div style="font-size:0.7rem; color:{color}; margin-top:0.2rem;
                            font-family:'Space Mono',monospace;">{status} · {pct:.0f}%</div>
            </div>
            """, unsafe_allow_html=True)

    else:
        st.markdown('<div class="alert-banner">⚠ Database connection failed.</div>', unsafe_allow_html=True)

    # ── LIVE MARKET PRICES ──
    st.markdown('<div class="section-header" style="margin-top:2rem;">Live Market Prices</div>', unsafe_allow_html=True)

    with st.spinner("Fetching live commodity prices..."):
        prices = fetch_live_prices()

    fetched_at = time.strftime("%H:%M:%S")
    st.markdown(f'<div style="font-family:Space Mono,monospace; font-size:0.65rem; color:#334155; margin-bottom:1rem;">LAST FETCHED · {fetched_at} · AUTO-REFRESH 60s</div>', unsafe_allow_html=True)

    for material, data in prices.items():
        price = data["price"]
        change = data["change_pct"]
        unit = data["unit"]
        ticker = data["ticker"]

        if price is not None:
            change_html = f'<span class="price-change-pos">▲ {change:.2f}%</span>' if change >= 0 else f'<span class="price-change-neg">▼ {abs(change):.2f}%</span>'
            price_str = f"${price:,.2f}"
        else:
            change_html = '<span class="price-na">N/A</span>'
            price_str = "—"

        st.markdown(f"""
        <div class="price-card">
            <div>
                <div class="price-material">{material}</div>
                <div class="price-symbol">{ticker} · {unit}</div>
            </div>
            <div style="text-align:right;">
                <div class="price-value">{price_str}</div>
                {change_html}
            </div>
        </div>
        """, unsafe_allow_html=True)

with right:
    # ── SYSTEM STATUS ──
    st.markdown('<div class="section-header">System Status</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="status-row"><div class="status-dot"></div><span class="status-label">Qwen 2.5 Brain</span><span class="status-tag">ONLINE</span></div>
    <div class="status-row"><div class="status-dot"></div><span class="status-label">Hyperledger Fabric</span><span class="status-tag">ONLINE</span></div>
    <div class="status-row"><div class="status-dot"></div><span class="status-label">SQLite MCP Server</span><span class="status-tag">ONLINE</span></div>
    <div class="status-row"><div class="status-dot"></div><span class="status-label">Blockchain Monitor</span><span class="status-tag">ONLINE</span></div>
    <div class="status-row"><div class="status-dot"></div><span class="status-label">Market Data Feed</span><span class="status-tag">ONLINE</span></div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">Active Policy</div>', unsafe_allow_html=True)
    st.markdown("""
    <div style="background:rgba(0,212,255,0.05); border:1px solid rgba(0,212,255,0.15);
                border-radius:8px; padding:1rem; font-family:'Space Mono',monospace;
                font-size:0.75rem; color:#00D4FF; line-height:1.8;">
        ROLE: Human Governor<br>
        MAX_ORDER: $5,000<br>
        TRIGGER: stock &lt; min_required<br>
        ACTION: auto_restock<br>
        CONSENSUS: 2/2 peers
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">Pipeline</div>', unsafe_allow_html=True)
    for icon, name, detail in [("👁","Perception","DB + API"),("🧠","Reasoning","Qwen 2.5"),("⬡","Governance","Hyperledger"),("⚡","Action","MCP Layer")]:
        st.markdown(f"""
        <div style="display:flex; align-items:center; gap:0.75rem; padding:0.6rem 0;
                    border-bottom:1px solid rgba(255,255,255,0.04);">
            <span style="font-size:1.1rem;">{icon}</span>
            <div>
                <div style="font-size:0.85rem; color:#CBD5E1; font-weight:500;">{name}</div>
                <div style="font-size:0.7rem; color:#475569; font-family:'Space Mono',monospace;">{detail}</div>
            </div>
            <div style="margin-left:auto; width:6px; height:6px; border-radius:50%;
                        background:#00FF88; box-shadow:0 0 6px #00FF88;"></div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── PRICE MINI TICKER IN SIDEBAR ──
    st.markdown('<div class="section-header">Market Ticker</div>', unsafe_allow_html=True)
    if 'prices' in dir():
        for material, data in prices.items():
            price = data["price"]
            change = data["change_pct"]
            color = "#00FF88" if (change or 0) >= 0 else "#FF4444"
            arrow = "▲" if (change or 0) >= 0 else "▼"
            price_str = f"${price:,.2f}" if price else "—"
            change_str = f"{arrow} {abs(change):.2f}%" if change is not None else "N/A"
            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; padding:0.4rem 0;
                        border-bottom:1px solid rgba(255,255,255,0.04); font-size:0.75rem;">
                <span style="color:#94A3B8;">{material[:8]}</span>
                <div style="text-align:right;">
                    <span style="font-family:'Space Mono',monospace; color:#00D4FF;">{price_str}</span>
                    <br>
                    <span style="font-family:'Space Mono',monospace; color:{color}; font-size:0.65rem;">{change_str}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("""
    <div style="font-family:'Space Mono',monospace; font-size:1.1rem; font-weight:700;
                color:#00D4FF; margin-bottom:0.25rem;">⬡ SENTINEL</div>
    <div style="font-size:0.7rem; color:#475569; letter-spacing:2px;
                text-transform:uppercase; margin-bottom:2rem;">Control Panel</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="section-header">Governor Controls</div>', unsafe_allow_html=True)

    if st.button("⬡ TRIGGER AI REASONING CYCLE"):
        with st.spinner("Initializing pipeline..."):
            current_dir = os.path.dirname(os.path.abspath(__file__))
            script_path = os.path.join(current_dir, "..", "conceptualization_layer", "agents", "supervisor.py")
            result = subprocess.run(
                [sys.executable, "-u", script_path],
                capture_output=True, text=True,
                env=os.environ.copy()
            )
            st.session_state['last_log'] = result.stdout
            st.session_state['last_error'] = result.stderr
            if result.returncode == 0:
                with st.spinner("Syncing ledger... 6s"):
                    time.sleep(6)
                st.success("✅ Cycle complete!")
                st.rerun()
            else:
                st.error("Pipeline error — check logs below")

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown('<div class="section-header">Quick Stats</div>', unsafe_allow_html=True)

    if not df.empty:
        material_col = 'material'
        stock_col = 'stock_level'
        min_col = 'min_required' if 'min_required' in df.columns else None
        for _, row in df.iterrows():
            stock = float(row[stock_col])
            min_req = float(row[min_col]) if min_col else 50
            pct = min(stock / max(min_req, 1) * 100, 100)
            color = get_stock_color(pct)
            mat_short = row[material_col].split('(')[0].strip()[:15]
            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; align-items:center;
                        padding:0.4rem 0; border-bottom:1px solid rgba(255,255,255,0.04);
                        font-size:0.78rem;">
                <span style="color:#94A3B8;">{mat_short}</span>
                <span style="font-family:'Space Mono',monospace; color:{color};">{stock:.1f}</span>
            </div>
            """, unsafe_allow_html=True)

# --- LOGS SECTION ---
st.markdown("<br>", unsafe_allow_html=True)
st.markdown('<div class="section-header">Execution Logs</div>', unsafe_allow_html=True)

if 'last_log' in st.session_state and st.session_state['last_log']:
    st.markdown(f'<div class="log-terminal">{st.session_state["last_log"]}</div>', unsafe_allow_html=True)
    if st.session_state.get('last_error'):
        st.markdown(f'<div class="log-terminal" style="border-color:rgba(255,68,68,0.2); color:#FF4444; margin-top:0.5rem;">{st.session_state["last_error"]}</div>', unsafe_allow_html=True)
else:
    st.markdown("""
    <div style="text-align:center; padding:3rem; color:#334155;
                font-family:'Space Mono',monospace; font-size:0.8rem; letter-spacing:2px;">
        AWAITING PIPELINE TRIGGER
    </div>
    """, unsafe_allow_html=True)