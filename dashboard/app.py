from __future__ import annotations

import hashlib
import hmac
import json
import secrets
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# 1. APP CONFIGURATION AND PATHS
# ============================================================
st.set_page_config(
    page_title="Sales Intelligence | Forecasting",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "processed"
OUTPUT_DIR = PROJECT_DIR / "outputs"
AUTH_DIR = Path(__file__).resolve().parent / ".auth"
AUTH_FILE = AUTH_DIR / "user.json"

BLUE = "#3454D1"
ORANGE = "#D97745"
INK = "#20243A"
MUTED = "#777C8D"
LINE = "#E8E6E0"


# ============================================================
# 2. THEME
# ============================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Playfair+Display:wght@500;600;700&display=swap');

    :root {
        --paper: #F7F6F2;
        --ink: #20243A;
        --muted: #777C8D;
        --blue: #3454D1;
        --orange: #D97745;
        --line: #E8E6E0;
    }

    .stApp { background: var(--paper); color: var(--ink); }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    [data-testid="stHeader"] { background: rgba(247,246,242,0.92); }
    [data-testid="stSidebar"] { background: #F0EFEA; border-right: 1px solid var(--line); }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--muted); }

    .brand { font-family: 'Playfair Display', Georgia, serif; font-size: 23px; font-weight: 700; color: var(--ink); letter-spacing: -0.5px; }
    .brand-sub { color: var(--orange); font-size: 9px; font-weight: 800; letter-spacing: 2px; margin-top: 3px; }
    .hero { position: relative; background: #FFFFFF; border: 1px solid var(--line); padding: 35px 38px; margin: 8px 0 25px 0; overflow: hidden; }
    .hero-label { color: var(--orange); font-size: 10px; font-weight: 800; letter-spacing: 2px; }
    .hero-title { color: var(--ink); font-family: 'Playfair Display', Georgia, serif; font-size: clamp(32px, 4vw, 47px); line-height: 1.12; margin-top: 12px; }
    .hero-description { color: var(--muted); font-size: 13px; max-width: 650px; margin-top: 10px; }
    .hero-index { position: absolute; right: 28px; bottom: 5px; color: #F1F0EC; font-family: 'Playfair Display', Georgia, serif; font-size: 92px; font-weight: 700; }
    [data-testid="stMetric"] { background: #FFFFFF; border: 1px solid var(--line); border-radius: 5px; padding: 18px 20px; min-height: 112px; }
    [data-testid="stMetricLabel"] { color: #858999; font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: 1px; }
    [data-testid="stMetricValue"] { color: var(--blue); font-size: 25px; font-weight: 800; }
    .section-heading { font-family: 'Playfair Display', Georgia, serif; color: var(--ink); font-size: 23px; font-weight: 600; margin-top: 25px; margin-bottom: 4px; }
    .section-caption { font-size: 12px; color: var(--muted); margin-bottom: 14px; }
    .editorial-card { background: #FFFFFF; border: 1px solid var(--line); border-radius: 5px; padding: 20px; min-height: 120px; }
    .editorial-card .number { color: var(--orange); font-size: 11px; font-weight: 800; letter-spacing: 1px; }
    .editorial-card h3 { font-family: 'Playfair Display', Georgia, serif; font-size: 19px; color: var(--ink); margin: 9px 0 5px 0; }
    .editorial-card p { color: var(--muted); font-size: 12px; margin: 0; }
    .insight { background: #F0F2FA; border-left: 3px solid var(--blue); padding: 15px 18px; border-radius: 2px; color: #424B70; font-size: 13px; margin: 12px 0; }
    .warning-note { background: #FBF0E8; border-left: 3px solid var(--orange); padding: 15px 18px; border-radius: 2px; color: #80583F; font-size: 13px; margin: 12px 0; }
    div[data-testid="stPlotlyChart"] { background: #FFFFFF; border: 1px solid var(--line); border-radius: 5px; padding: 7px; }
    .footer { border-top: 1px solid var(--line); margin-top: 35px; padding: 18px 0 5px 0; color: #9295A1; font-size: 10px; letter-spacing: 1px; text-align: center; }
    /* Premium split-screen local login */
    .login-brand-panel {
        min-height: 490px;
        box-sizing: border-box;
        padding: 42px 38px;
        border-radius: 8px;
        background: linear-gradient(145deg, #17243A 0%, #223653 58%, #304B70 100%);
        color: #FFFFFF;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        border: 1px solid #263A57;
    }
    .login-brand-kicker {
        color: #D8B77A;
        font-size: 10px;
        font-weight: 800;
        letter-spacing: 2.4px;
        text-transform: uppercase;
    }
    .login-brand-title {
        color: #FFFFFF;
        font-family: 'Playfair Display', Georgia, serif;
        font-size: clamp(32px, 3.2vw, 46px);
        line-height: 1.12;
        letter-spacing: -0.7px;
        margin: 46px 0 15px 0;
    }
    .login-brand-title span { color: #D8B77A; }
    .login-brand-copy {
        color: #D8DFE9;
        font-size: 13px;
        line-height: 1.8;
        max-width: 390px;
    }
    .login-brand-foot {
        color: #B8C4D5;
        font-size: 9px;
        font-weight: 700;
        letter-spacing: 1.7px;
        text-transform: uppercase;
        border-top: 1px solid rgba(255,255,255,0.18);
        padding-top: 17px;
        margin-top: 48px;
    }
    .login-form-heading {
        font-family: 'Playfair Display', Georgia, serif;
        color: var(--ink);
        font-size: 29px;
        font-weight: 600;
        margin: 5px 0 4px 0;
    }
    .login-form-copy { color: var(--muted); font-size: 12px; margin-bottom: 22px; }
    [data-testid="stTextInput"] label {
        color: #4E5669;
        font-size: 11px;
        font-weight: 700;
    }
    [data-testid="stTextInput"] input {
        background: #FFFFFF !important;
        color: #20243A !important;
        border: 1px solid #DADDE5 !important;
        border-radius: 5px !important;
        min-height: 44px;
    }
    [data-testid="stTextInput"] input:focus {
        border-color: #3454D1 !important;
        box-shadow: 0 0 0 1px #3454D1 !important;
    }
    .stButton > button, .stDownloadButton > button {
        border-radius: 5px;
        min-height: 44px;
        font-weight: 700;
        letter-spacing: 0.2px;
    }
    .stDownloadButton > button {
        background: #3454D1 !important;
        border: 1px solid #3454D1 !important;
        color: #FFFFFF !important;
        border-radius: 5px !important;
        font-weight: 700 !important;
        min-height: 44px !important;
    }
    .stDownloadButton > button:hover {
        background: #2946BC !important;
        border-color: #2946BC !important;
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"] {
        background: var(--blue);
        border-color: var(--blue);
        color: #FFFFFF;
    }
    .stButton > button[kind="primary"]:hover {
        background: #2946BC;
        border-color: #2946BC;
        color: #FFFFFF;
    }
    div[data-testid="stForm"] { border: 0; padding: 0; }
    @media (max-width: 800px) {
        .login-brand-panel { min-height: 300px; padding: 30px 26px; }
        .login-brand-title { margin-top: 28px; font-size: 34px; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# 3. BASIC LOCAL LOGIN (NO EMAIL IS SENT ANYWHERE)
# ============================================================
def password_digest(password: str, salt: bytes) -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 310_000)
    return digest.hex()


def read_user():
    if not AUTH_FILE.exists():
        return None
    try:
        return json.loads(AUTH_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def save_user(email: str, password: str) -> None:
    AUTH_DIR.mkdir(parents=True, exist_ok=True)
    salt = secrets.token_bytes(16)
    record = {
        "email": email.strip().lower(),
        "salt": salt.hex(),
        "password_hash": password_digest(password, salt),
    }
    AUTH_FILE.write_text(json.dumps(record, indent=2), encoding="utf-8")


def verify_user(email: str, password: str) -> bool:
    record = read_user()
    if not record:
        return False
    try:
        salt = bytes.fromhex(record["salt"])
        candidate = password_digest(password, salt)
        return (
            hmac.compare_digest(email.strip().lower(), record["email"])
            and hmac.compare_digest(candidate, record["password_hash"])
        )
    except (KeyError, ValueError, TypeError):
        return False


def render_login():
    # Keep the login screen visually distinct while preserving the dashboard theme.
    st.markdown(
        """
        <div style="text-align:center; margin: 2.2rem 0 1.8rem 0;">
            <div style="color:#D97745; font-size:9px; font-weight:800; letter-spacing:2.6px;">
                WEEKLY RETAIL SALES · ANALYTICS & FORECASTING
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    brand_col, form_col = st.columns([1.08, 0.92], gap="large")

    with brand_col:
        st.markdown(
            """
            <div class="login-brand-panel">
                <div>
                    <div class="login-brand-kicker">Sales / Intelligence</div>
                    <div class="login-brand-title">
                        Understand the numbers.<br>
                        <span>Anticipate what’s next.</span>
                    </div>
                    <div class="login-brand-copy">
                        A focused workspace for historical retail performance,
                        time-series forecasting and evidence-led business insights.
                    </div>
                </div>
                <div class="login-brand-foot">
                    Research &nbsp; · &nbsp; Analytics &nbsp; · &nbsp; Forecasting
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with form_col:
        with st.container(border=True):
            existing_user = read_user()
            if existing_user is None:
                st.markdown('<div class="login-brand-kicker">PERSONAL WORKSPACE</div>', unsafe_allow_html=True)
                st.markdown('<div class="login-form-heading">Create your access</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="login-form-copy">Set up your local account to enter the sales intelligence dashboard.</div>',
                    unsafe_allow_html=True,
                )
                with st.form("create_account_form"):
                    email = st.text_input("EMAIL ADDRESS", placeholder="you@example.com")
                    password = st.text_input("CREATE PASSWORD", type="password", placeholder="At least 8 characters")
                    confirm = st.text_input("CONFIRM PASSWORD", type="password", placeholder="Re-enter your password")
                    submitted = st.form_submit_button("Create account", type="primary", use_container_width=True)
                if submitted:
                    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
                        st.error("Please enter a valid email address.")
                    elif len(password) < 8:
                        st.error("Use a password with at least 8 characters.")
                    elif password != confirm:
                        st.error("The passwords do not match.")
                    else:
                        save_user(email, password)
                        st.session_state.authenticated = True
                        st.success("Your local account is ready.")
                        st.rerun()
            else:
                st.markdown('<div class="login-brand-kicker">PRIVATE PROJECT ACCESS</div>', unsafe_allow_html=True)
                st.markdown('<div class="login-form-heading">Welcome back.</div>', unsafe_allow_html=True)
                st.markdown(
                    '<div class="login-form-copy">Sign in to continue to your sales intelligence workspace.</div>',
                    unsafe_allow_html=True,
                )
                with st.form("login_form"):
                    email = st.text_input("EMAIL ADDRESS", placeholder="Enter your email")
                    password = st.text_input("PASSWORD", type="password", placeholder="Enter your password")
                    submitted = st.form_submit_button("Sign in", type="primary", use_container_width=True)
                if submitted:
                    if verify_user(email, password):
                        st.session_state.authenticated = True
                        st.rerun()
                    else:
                        st.error("Email or password is incorrect.")

            st.markdown(
                """
                <div style="border-top:1px solid #E8E6E0; margin-top:22px; padding-top:15px;
                            color:#858999; font-size:9px; line-height:1.7; letter-spacing:.5px;">
                    LOCAL ACCOUNT · PASSWORD HASHED ON THIS COMPUTER<br>
                    Your credentials are not sent to an external login service.
                </div>
                """,
                unsafe_allow_html=True,
            )



if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    render_login()
    st.stop()


# ============================================================
# 4. LOAD PROJECT DATA AFTER LOGIN
# ============================================================
@st.cache_data
def load_project_data():
    weekly = pd.read_csv(DATA_DIR / "weekly_sales.csv", parse_dates=["Date"])
    forecast = pd.read_csv(OUTPUT_DIR / "future_12_week_forecast.csv", parse_dates=["Date"])
    evaluation = pd.read_csv(OUTPUT_DIR / "model_evaluation.csv")
    weekly = weekly.sort_values("Date").reset_index(drop=True)
    forecast = forecast.sort_values("Date").reset_index(drop=True)
    return weekly, forecast, evaluation


try:
    weekly, forecast, evaluation = load_project_data()
except FileNotFoundError as error:
    st.error("A required project file is missing. Please run the data processing and forecasting scripts first.")
    st.caption(str(error))
    st.stop()
except Exception as error:
    st.error("Unable to load project data.")
    st.caption(str(error))
    st.stop()


# ============================================================
# 5. REUSABLE FUNCTIONS
# ============================================================
def money_crore(value):
    return f"₹{value / 10_000_000:,.2f} Cr"


def holiday_flag(value):
    return str(value).strip().lower() in ("true", "1", "yes")


def section(title, caption=""):
    st.markdown(f'<div class="section-heading">{title}</div>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="section-caption">{caption}</div>', unsafe_allow_html=True)


def hero(label, title, description, number):
    st.markdown(
        f'''<div class="hero"><div class="hero-label">{label}</div>
        <div class="hero-title">{title}</div><p class="hero-description">{description}</p>
        <div class="hero-index">{number}</div></div>''',
        unsafe_allow_html=True,
    )


def style_chart(fig, height=360):
    fig.update_layout(
        template="plotly_white",
        height=height,
        margin=dict(l=15, r=15, t=50, b=35),
        font=dict(family="DM Sans", color="#454B5B", size=12),
        title_font=dict(family="Playfair Display", color="#20243A", size=18),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        hoverlabel=dict(
            bgcolor="#FFFFFF",
            font_color="#20243A",
            bordercolor="#DADDE5",
            font_size=12
        ),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(color="#454B5B")
        )
    )

    fig.update_xaxes(
        showgrid=False,
        linecolor="#AEB4C0",
        tickfont=dict(color="#454B5B", size=11),
        title_font=dict(color="#20243A", size=12),
        automargin=True
    )

    fig.update_yaxes(
        gridcolor="#E6E8ED",
        zeroline=False,
        tickfont=dict(color="#454B5B", size=11),
        title_font=dict(color="#20243A", size=12),
        automargin=True
    )

    return fig


# ============================================================
# 6. SIDEBAR AND NAVIGATION
# ============================================================
st.sidebar.markdown('<div class="brand">SALES / INTELLIGENCE</div>', unsafe_allow_html=True)
st.sidebar.markdown('<div class="brand-sub">RESEARCH & FORECASTING</div>', unsafe_allow_html=True)
st.sidebar.markdown("**NAVIGATION**")
page = st.sidebar.radio(
    "Choose a section",
    ["Executive Overview", "Sales Performance", "Forecast Analysis", "Model Evaluation", "Business Insights", "Data & Security"],
    label_visibility="collapsed",
)
st.sidebar.divider()
st.sidebar.markdown(
    """<div class="section-caption">PROJECT<br><b>Weekly Retail Sales Forecasting</b><br><br>
    METHOD<br><b>Time-series analysis</b><br><br>FORECAST HORIZON<br><b>12 weekly observations</b><br><br>
    DATA PERIOD<br><b>2010 — 2012</b></div>""",
    unsafe_allow_html=True,
)
if st.sidebar.button("Sign out", use_container_width=True):
    st.session_state.authenticated = False
    st.rerun()
st.sidebar.caption("Academic Data Analytics Project")


# ============================================================
# 7. EXECUTIVE OVERVIEW
# ============================================================
if page == "Executive Overview":
    hero("EXECUTIVE BRIEFING / 01", "Sales, decoded.", "A data-led view of historical retail performance, forecasting and commercial patterns.", "01")
    total_sales = weekly["Weekly_Sales"].sum()
    average_sales = weekly["Weekly_Sales"].mean()
    highest_sales = weekly["Weekly_Sales"].max()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("TOTAL REVENUE", money_crore(total_sales))
    c2.metric("WEEKLY AVERAGE", money_crore(average_sales))
    c3.metric("HIGHEST WEEK", money_crore(highest_sales))
    c4.metric("OBSERVATIONS", f"{len(weekly):,}")
    section("The performance picture", "Weekly sales aggregated across the available stores and departments.")
    fig = px.area(weekly, x="Date", y="Weekly_Sales", labels={"Weekly_Sales": "Weekly Sales (₹)", "Date": "Week"})
    fig.update_traces(line=dict(color=BLUE, width=2.5), fillcolor="rgba(52,84,209,0.10)")
    st.plotly_chart(style_chart(fig, 390), use_container_width=True)
    section("Three dimensions of analysis")
    c1, c2, c3 = st.columns(3)
    cards = [
        ("01 / PERFORMANCE", "Understand sales", "Explore weekly trends, monthly patterns and revenue distribution."),
        ("02 / PREDICTION", "Look ahead", "Study the next twelve weekly projections and their uncertainty ranges."),
        ("03 / EVALUATION", "Measure accuracy", "Compare forecasting methods through a time-based test set."),
    ]
    for col, (number, title, description) in zip((c1, c2, c3), cards):
        with col:
            st.markdown(f'<div class="editorial-card"><div class="number">{number}</div><h3>{title}</h3><p>{description}</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="insight"><b>Analytical note:</b> Revenue figures are aggregated historical sales values. Forecasts are model estimates, not guaranteed business results.</div>', unsafe_allow_html=True)


# ============================================================
# 8. SALES PERFORMANCE
# ============================================================
elif page == "Sales Performance":
    hero("HISTORICAL ANALYSIS / 02", "The shape of demand.", "Explore weekly sales movement and how performance changes across the selected period.", "02")
    min_date, max_date = weekly["Date"].min().date(), weekly["Date"].max().date()
    start_date = st.sidebar.date_input("From", value=min_date, min_value=min_date, max_value=max_date)
    end_date = st.sidebar.date_input("To", value=max_date, min_value=min_date, max_value=max_date)
    if start_date > end_date:
        st.warning("The starting date must be before the ending date.")
        st.stop()
    filtered = weekly[(weekly["Date"].dt.date >= start_date) & (weekly["Date"].dt.date <= end_date)].copy()
    if filtered.empty:
        st.warning("No observations are available for this date range.")
        st.stop()
    c1, c2, c3 = st.columns(3)
    c1.metric("PERIOD SALES", money_crore(filtered["Weekly_Sales"].sum()))
    c2.metric("AVERAGE WEEK", money_crore(filtered["Weekly_Sales"].mean()))
    c3.metric("WEEKS ANALYSED", len(filtered))
    section("Weekly revenue trend")
    fig = px.line(filtered, x="Date", y="Weekly_Sales", labels={"Date": "Week", "Weekly_Sales": "Weekly Sales (₹)"})
    fig.update_traces(line=dict(color=BLUE, width=2.7))
    st.plotly_chart(style_chart(fig, 390), use_container_width=True)
    monthly = filtered.assign(Month=filtered["Date"].dt.to_period("M").astype(str)).groupby("Month", as_index=False)["Weekly_Sales"].sum()
    section("Monthly revenue distribution")
    monthly_fig = px.bar(monthly, x="Month", y="Weekly_Sales", labels={"Month": "Month", "Weekly_Sales": "Total Sales (₹)"})
    monthly_fig.update_traces(marker_color=ORANGE)
    st.plotly_chart(style_chart(monthly_fig, 350), use_container_width=True)
    st.download_button("Download filtered sales data", data=filtered.to_csv(index=False).encode("utf-8"), file_name="filtered_weekly_sales.csv", mime="text/csv")


# ============================================================
# 9. FORECAST ANALYSIS
# ============================================================
elif page == "Forecast Analysis":
    hero("PREDICTIVE MODELLING / 03", "What comes next?", "A twelve-week projection generated using the fitted seasonal time-series model.", "03")
    forecast_col = next((c for c in forecast.columns if c.lower() in ("forecast", "forecast_sales")), None)
    lower_col = next((c for c in forecast.columns if c.lower() in ("lower_ci", "lower_bound")), None)
    upper_col = next((c for c in forecast.columns if c.lower() in ("upper_ci", "upper_bound")), None)
    if forecast_col is None:
        st.error("Forecast values could not be identified.")
        st.stop()
    st.markdown('<div class="warning-note"><b>Forecast context:</b> The historical dataset ends in October 2012. These projections cover the following twelve weeks, not the current year 2026.</div>', unsafe_allow_html=True)
    section("Historical context and future projection")
    fig = go.Figure()
    history = weekly.tail(30)
    fig.add_trace(go.Scatter(x=history["Date"], y=history["Weekly_Sales"], mode="lines", name="Historical sales", line=dict(color=BLUE, width=2.7)))
    if lower_col and upper_col:
        fig.add_trace(go.Scatter(x=forecast["Date"], y=forecast[upper_col], mode="lines", line=dict(width=0), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=forecast["Date"], y=forecast[lower_col], mode="lines", fill="tonexty", fillcolor="rgba(217,119,69,0.14)", line=dict(width=0), name="Confidence interval"))
    fig.add_trace(go.Scatter(x=forecast["Date"], y=forecast[forecast_col], mode="lines+markers", name="Forecast", line=dict(color=ORANGE, width=3, dash="dash"), marker=dict(size=7)))
    fig.update_layout(xaxis_title="Week", yaxis_title="Weekly Sales (₹)")
    st.plotly_chart(style_chart(fig, 430), use_container_width=True)
    section("Forecast register")
    display = forecast.copy()
    display["Forecast (INR Crore)"] = (display[forecast_col] / 10_000_000).round(2)
    if lower_col:
        display["Lower Bound (INR Crore)"] = (display[lower_col] / 10_000_000).round(2)
    if upper_col:
        display["Upper Bound (INR Crore)"] = (display[upper_col] / 10_000_000).round(2)
    st.dataframe(display, use_container_width=True, hide_index=True)
    st.download_button("Download forecast report", data=forecast.to_csv(index=False).encode("utf-8"), file_name="sales_forecast_report.csv", mime="text/csv")
    st.caption("Confidence intervals represent model-estimated uncertainty under the fitted model assumptions.")


# ============================================================
# 10. MODEL EVALUATION
# ============================================================
elif page == "Model Evaluation":
    hero("MODEL VALIDATION / 04", "Accuracy matters.", "A comparative review of forecasting models on the same chronological holdout period.", "04")
    required = {"Model", "MAE", "RMSE", "MAPE_Percent"}
    if not required.issubset(evaluation.columns):
        st.error("The model evaluation file has unexpected columns.")
        st.stop()
    best = evaluation.loc[evaluation["RMSE"].idxmin()]
    c1, c2 = st.columns(2)
    c1.metric("LOWEST RMSE", f"{best['RMSE']:,.0f}")
    c2.metric("BEST PERFORMER", str(best["Model"]))
    section("Error comparison", "Lower values indicate smaller errors on the test set.")
    rmse_fig = px.bar(evaluation.sort_values("RMSE"), x="Model", y="RMSE", color="Model", color_discrete_sequence=[BLUE, ORANGE, "#A59BCB"], labels={"RMSE": "Root Mean Squared Error"})
    st.plotly_chart(style_chart(rmse_fig), use_container_width=True)
    c1, c2 = st.columns(2)
    with c1:
        mae_fig = px.bar(evaluation.sort_values("MAE"), x="Model", y="MAE", title="Mean Absolute Error", color_discrete_sequence=[BLUE])
        st.plotly_chart(style_chart(mae_fig), use_container_width=True)
    with c2:
        mape_fig = px.bar(evaluation.sort_values("MAPE_Percent"), x="Model", y="MAPE_Percent", title="Mean Absolute Percentage Error", color_discrete_sequence=[ORANGE])
        st.plotly_chart(style_chart(mape_fig), use_container_width=True)
    section("Model scorecard")
    st.dataframe(evaluation.sort_values("RMSE"), use_container_width=True, hide_index=True)
    st.markdown('<div class="warning-note"><b>Validation limitation:</b> Evaluation uses a twelve-week holdout period. Seasonal SARIMA parameter initialization also generated a limited-observation warning. Performance is preliminary and is not proof of long-term generalisation.</div>', unsafe_allow_html=True)


# ============================================================
# 11. BUSINESS INSIGHTS
# ============================================================
elif page == "Business Insights":
    hero("COMMERCIAL ANALYSIS / 05", "Beyond the numbers.", "Descriptive analysis of markdown data availability and holiday-related sales patterns.", "05")
    markdown_cols = [c for c in weekly.columns if c.lower().startswith("markdown") and not c.lower().endswith("_missing")]
    if markdown_cols:
        data = weekly.copy()
        data["Markdown_Status"] = data[markdown_cols].notna().any(axis=1)
        summary = data.groupby("Markdown_Status").agg(Weeks=("Weekly_Sales", "size"), Average_Sales=("Weekly_Sales", "mean"), Total_Sales=("Weekly_Sales", "sum")).reset_index()
        summary["Status"] = summary["Markdown_Status"].map({True: "Data available", False: "Data missing"})
        section("Markdown data availability")
        promo_fig = px.bar(summary, x="Status", y="Average_Sales", color="Status", color_discrete_sequence=[BLUE, ORANGE], labels={"Average_Sales": "Average Weekly Sales (₹)"})
        st.plotly_chart(style_chart(promo_fig), use_container_width=True)
        st.dataframe(summary.drop(columns=["Markdown_Status"]), use_container_width=True, hide_index=True)
        st.markdown('<div class="insight">Markdown data availability is not equivalent to confirmed promotional activity. Missing values do not establish that no promotion occurred.</div>', unsafe_allow_html=True)
    else:
        st.info("Markdown data is not present in this dataset.")
    section("Holiday and non-holiday comparison")
    holiday_data = weekly.copy()
    holiday_data["Holiday_Status"] = holiday_data["IsHoliday"].map(holiday_flag)
    holiday_summary = holiday_data.groupby("Holiday_Status").agg(Weeks=("Weekly_Sales", "size"), Average_Sales=("Weekly_Sales", "mean"), Total_Sales=("Weekly_Sales", "sum")).reset_index()
    holiday_summary["Week Type"] = holiday_summary["Holiday_Status"].map({True: "Holiday week", False: "Non-holiday week"})
    holiday_fig = px.bar(holiday_summary, x="Week Type", y="Average_Sales", color="Week Type", color_discrete_sequence=[ORANGE, BLUE], labels={"Average_Sales": "Average Weekly Sales (₹)"})
    st.plotly_chart(style_chart(holiday_fig), use_container_width=True)
    st.dataframe(holiday_summary.drop(columns=["Holiday_Status"]), use_container_width=True, hide_index=True)
    st.caption("These comparisons are descriptive, not causal evidence that holidays or promotions changed sales.")


# ============================================================
# 12. DATA QUALITY AND SECURITY
# ============================================================
elif page == "Data & Security":
    hero("GOVERNANCE & RELIABILITY / 06", "Trust the process.", "Review the quality of the prepared data, application boundaries and analytical limitations.", "06")
    c1, c2, c3 = st.columns(3)
    c1.metric("WEEKLY RECORDS", f"{len(weekly):,}")
    c2.metric("DATA COLUMNS", f"{len(weekly.columns)}")
    c3.metric("MISSING VALUES", f"{int(weekly.isna().sum().sum()):,}")
    section("Dataset profile")
    st.write(f"**Historical period:** {weekly['Date'].min().date()} to {weekly['Date'].max().date()}")
    quality = pd.DataFrame({"Column": weekly.columns, "Data Type": [str(weekly[c].dtype) for c in weekly.columns], "Missing Values": [int(weekly[c].isna().sum()) for c in weekly.columns]})
    st.dataframe(quality, use_container_width=True, hide_index=True)
    st.divider()
    section("Application access and privacy")
    practices = [
        ("01", "Local account", "The login is for this local project demo. No email or password is sent to an external authentication service."),
        ("02", "Password hashing", "The password is stored as a salted PBKDF2 hash, not as readable plain text."),
        ("03", "Private local file", "The account record is stored inside the project folder and should be excluded from GitHub."),
        ("04", "Read-only dashboard", "The dashboard reads prepared project CSV files and does not modify the raw dataset."),
    ]
    for number, title, description in practices:
        st.markdown(f'<div class="editorial-card"><div class="number">{number} / ACCESS PRACTICE</div><h3>{title}</h3><p>{description}</p></div>', unsafe_allow_html=True)
    st.markdown('<div class="warning-note">This is a basic local demonstration login, not a production-grade identity system. Keep the dashboard on your own computer and do not publish the local account file.</div>', unsafe_allow_html=True)
    section("Analytical limitations")
    st.markdown("""
    - The dataset contains historical observations from 2010–2012.
    - The forecast represents the twelve weeks after the dataset.
    - The test set contains only twelve weekly observations.
    - Seasonal model initialization reported a limited-data warning.
    - Missing markdown fields require careful interpretation.
    - Holiday comparisons do not establish causal relationships.
    """)


# ============================================================
# 13. FOOTER
# ============================================================
st.markdown(
    '<div class="footer">WEEKLY SALES INTELLIGENCE &nbsp; · &nbsp; FORECASTING & BUSINESS ANALYTICS<br><br>ACADEMIC DATA ANALYTICS PROJECT</div>',
    unsafe_allow_html=True,
)
