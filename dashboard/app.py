import io
import os
import re
import uuid
from datetime import date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
try:
    from product_tracking import (
        build_tracking_records, latest_status, load_history,
        render_product_tracking, search_records, tracking_history_path,
    )
except ModuleNotFoundError:
    from dashboard.product_tracking import (
        build_tracking_records, latest_status, load_history,
        render_product_tracking, search_records, tracking_history_path,
    )


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEMO_DATASET = PROJECT_ROOT / "data" / "Surin_Automotive_DRL_Demo_Dataset_550_Rows.xlsx"
CLEANED_DIR = PROJECT_ROOT / "results" / "cleaned_data"
CHARTS_DIR = PROJECT_ROOT / "results" / "charts"
UPLOAD_DIR = PROJECT_ROOT / "dashboard" / "uploads"

CLEANED_CSV = CLEANED_DIR / "cleaned_inventory_data.csv"
CLEANED_XLSX = CLEANED_DIR / "cleaned_inventory_data.xlsx"
MODULE1_SUMMARY = CLEANED_DIR / "module1_summary.csv"

APP_TITLE = "Surin Automotive - AI Inventory Optimization"
APP_SUBTITLE = "Risk-Aware Deep Reinforcement Learning for Dynamic Safety Stock Optimization"


st.set_page_config(
    page_title="Surin Automotive - AI Inventory Optimization",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_styles() -> None:
    st.markdown(
        """
        <style>
            :root {
                --navy: #102f49;
                --navy-2: #0b2236;
                --steel: #2f6f95;
                --blue: #1f7ab8;
                --line: #d8e3ea;
                --soft: #f4f7fa;
                --text: #162635;
                --muted: #607283;
                --success: #198754;
                --warning: #d9822b;
                --danger: #c83f49;
            }

            #MainMenu, footer {
                visibility: hidden;
            }
            header { background: transparent !important; }

            .stApp {
                background: #f4f7fa;
                color: var(--text);
                font-family: Arial, Inter, "Segoe UI", sans-serif;
                font-size: 15px;
            }

            .stApp * {
                font-family: Arial, Inter, "Segoe UI", sans-serif;
                letter-spacing: 0;
            }

            .block-container {
                max-width: none;
                padding: 1rem clamp(1.15rem, 2vw, 2.2rem) 2rem;
            }

            .metric-card {
                background: #ffffff;
                border: 1px solid #d8e3ea;
                border-left: 4px solid #1f7ab8;
                border-radius: 8px;
                box-shadow: 0 5px 16px rgba(16, 47, 73, 0.06);
                display: flex;
                flex-direction: column;
                gap: 0.4rem;
                height: 142px;
                justify-content: center;
                overflow: hidden;
                padding: 0.9rem 1rem;
            }
            .metric-card span { color: #607283; font-size: 0.9rem; font-weight: 750; }
            .metric-card strong { color: #102f49; font-size: 1.9rem; line-height: 1.15; }
            .metric-card small { color: #607283; font-size: 0.84rem; }
            div[class*="st-key-kpi_card_"] [data-testid="stButton"] button {
                align-items: flex-start;
                background: #2563eb;
                border: 1px solid #1d4ed8;
                border-radius: 12px;
                box-shadow: 0 7px 18px rgba(16, 47, 73, 0.14);
                color: #ffffff;
                display: flex;
                height: 154px;
                justify-content: center;
                padding: 1rem 1.1rem;
                text-align: left;
                transition: box-shadow .18s ease, transform .18s ease, filter .18s ease;
                white-space: pre-line;
            }
            div[class*="st-key-kpi_card_"] [data-testid="stButton"] button:hover {
                box-shadow: 0 13px 26px rgba(16, 47, 73, 0.2);
                color: #ffffff;
                filter: brightness(1.08);
                transform: translateY(-2px);
            }
            div[class*="st-key-kpi_card_"] [data-testid="stButton"] button p,
            div[class*="st-key-kpi_card_"] [data-testid="stButton"] button strong,
            div[class*="st-key-kpi_card_"] [data-testid="stButton"] button span {
                color: #ffffff !important;
                line-height: 1.4;
            }
            div[class*="st-key-kpi_card_"] [data-testid="stButton"] button h1,
            div[class*="st-key-kpi_card_"] [data-testid="stButton"] button h2,
            div[class*="st-key-kpi_card_"] [data-testid="stButton"] button h3 {
                color: #ffffff !important;
                font-size: 1.65rem !important;
                font-weight: 850 !important;
                line-height: 1.1 !important;
                margin: .15rem 0 !important;
            }
            div[class*="st-key-kpi_card_total_products"] [data-testid="stButton"] button { background:#2563eb; border-color:#1d4ed8; }
            div[class*="st-key-kpi_card_total_orders"] [data-testid="stButton"] button { background:#7c3aed; border-color:#6d28d9; }
            div[class*="st-key-kpi_card_total_demand"] [data-testid="stButton"] button { background:#0891b2; border-color:#0e7490; }
            div[class*="st-key-kpi_card_current_inventory"] [data-testid="stButton"] button { background:#15803d; border-color:#166534; }
            div[class*="st-key-kpi_card_average_lead_time"] [data-testid="stButton"] button { background:#c2410c; border-color:#9a3412; }
            div[class*="st-key-kpi_card_average_safety_stock"] [data-testid="stButton"] button { background:#0f766e; border-color:#115e59; }
            div[class*="st-key-kpi_card_stockout_rate"] [data-testid="stButton"] button { background:#b91c1c; border-color:#991b1b; }
            div[class*="st-key-kpi_card_service_level"] [data-testid="stButton"] button { background:#047857; border-color:#065f46; }
            div[class*="st-key-kpi_card_total_cost"] [data-testid="stButton"] button { background:#12324a; border-color:#0b2236; }
            .dashboard-empty {
                background: #ffffff;
                border: 1px solid #d8e3ea;
                border-radius: 8px;
                margin-top: 1rem;
                padding: 2rem;
            }
            .dashboard-empty h2 { margin-top: 0; }

            [data-testid="stVerticalBlock"] { gap: 1rem; }
            [data-testid="stMetric"] {
                background: #fff;
                border: 1px solid var(--line);
                border-radius: 7px;
                min-height: 100px;
                padding: 0.8rem 0.9rem;
            }
            [data-testid="stMetricLabel"] { color: var(--muted); font-size: 0.84rem; }
            [data-testid="stMetricValue"] { color: var(--navy); font-size: 1.45rem; }
            [data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 7px; }
            [data-testid="stPlotlyChart"] {
                background: #fff;
                border: 1px solid var(--line);
                border-radius: 7px;
                padding: 0.25rem;
            }
            button[kind="primary"] { min-height: 2.7rem; font-weight: 650; }

            @media (max-width: 1050px) {
                .block-container { padding: 1rem 0.9rem 1.6rem; }
                [data-testid="stSidebar"] { min-width: 235px; width: 235px; }
                [data-testid="stSidebar"] > div { width: 235px; }
                .app-header h1 { font-size: 1.45rem; }
            }
            @media (max-width: 720px) {
                .block-container { padding: 0.75rem 0.65rem 1.25rem; }
                .app-header { align-items: flex-start; flex-direction: column; padding: 1rem; }
                .app-header h1 { font-size: 1.3rem; }
                .login-grid { grid-template-columns: 1fr; max-width: 96vw; }
                .login-brand-panel { min-height: auto; }
            }

            h2, h3 {
                color: var(--navy);
            }

            h2 {
                font-size: 1.35rem;
                line-height: 1.3;
                margin: 1.4rem 0 0.6rem;
            }

            h3 {
                font-size: 1.05rem;
                line-height: 1.35;
                margin: 1rem 0 0.45rem;
            }

            [data-testid="stSidebar"] {
                background: #0b2236;
                min-width: 290px;
                width: 290px;
            }

            [data-testid="stSidebar"] > div {
                padding: 1.25rem 0.9rem;
                width: 290px;
            }

            [data-testid="stSidebar"] * {
                color: #f7fbff;
            }

            [data-testid="stSidebar"] h1 {
                font-size: 1.15rem;
                font-weight: 800;
                margin-bottom: 0.2rem;
                text-transform: uppercase;
            }

            [data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
                color: rgba(247, 251, 255, 0.74);
                font-size: 0.85rem;
                margin-bottom: 1.15rem;
            }

            .nav-group-label { color:#a9bed1; font-size:.78rem; font-weight:800; margin:1rem .6rem .4rem; text-transform:uppercase; }
            [data-testid="stSidebar"] [data-testid="stButton"] button { background:transparent; border:1px solid transparent; border-radius:7px; color:#e5edf5; font-size:1rem; justify-content:flex-start; min-height:2.7rem; padding:.5rem .65rem; text-align:left; }
            [data-testid="stSidebar"] [data-testid="stButton"] button:hover { background:rgba(255,255,255,.08); border-color:rgba(255,255,255,.12); color:#fff; }
            [data-testid="stSidebar"] [data-testid="stButton"] button[kind="primary"] { background:#1f7ab8; color:#fff; }
            .topbar-brand { color:#102f49; font-size:1.08rem; font-weight:800; padding-top:.5rem; }

            .app-header {
                align-items: center;
                background: white;
                border: 1px solid var(--line);
                border-radius: 8px;
                box-shadow: 0 8px 22px rgba(16, 47, 73, 0.06);
                display: flex;
                gap: 1rem;
                justify-content: space-between;
                margin-bottom: 1.35rem;
                padding: 1.15rem 1.35rem;
            }

            .app-header h1 {
                color: var(--navy);
                font-size: 1.75rem;
                font-weight: 800;
                line-height: 1.18;
                margin: 0;
            }

            .app-header p {
                color: var(--muted);
                font-size: 0.98rem;
                margin: 0.35rem 0 0;
            }

            .status-badge {
                align-items: center;
                background: #e9f7ef;
                border: 1px solid #bce6cd;
                border-radius: 999px;
                color: var(--success);
                display: flex;
                font-size: 0.88rem;
                font-weight: 700;
                gap: 0.45rem;
                padding: 0.45rem 0.75rem;
                white-space: nowrap;
            }

            .login-page-title {
                color: var(--navy);
                font-size: 1.7rem;
                font-weight: 800;
                margin: 0 0 0.25rem;
            }

            .login-page-subtitle {
                color: #475569;
                font-size: 0.95rem;
                font-weight: 500;
                margin: 0 0 1.25rem;
            }

            .login-viewport {
                align-items: center;
                display: flex;
                justify-content: center;
                min-height: calc(100vh - 2.8rem);
                width: 100%;
            }

            .login-grid {
                background: white;
                border: 1px solid var(--line);
                border-radius: 14px;
                box-shadow: 0 24px 70px rgba(16, 47, 73, 0.16);
                display: grid;
                grid-template-columns: 1fr 1fr;
                margin: 0 auto;
                max-width: min(900px, 92vw);
                min-height: 520px;
                overflow: hidden;
                width: 100%;
            }

            .login-brand-panel {
                background:
                    linear-gradient(135deg, rgba(11, 34, 54, 0.96), rgba(31, 122, 184, 0.86)),
                    repeating-linear-gradient(135deg, rgba(255,255,255,0.08) 0 1px, transparent 1px 16px);
                color: white;
                min-height: 520px;
                padding: 2.2rem;
            }

            .login-brand-panel h1 {
                color: white;
                font-size: 1.8rem;
                font-weight: 800;
                line-height: 1.16;
                margin: 0 0 0.65rem;
                text-transform: uppercase;
            }

            .login-brand-panel p {
                color: rgba(255, 255, 255, 0.83);
                font-size: 0.98rem;
                line-height: 1.55;
                margin: 0;
            }

            .login-feature-grid {
                display: grid;
                gap: 0.75rem;
                grid-template-columns: 1fr 1fr;
                margin-top: 2.1rem;
            }

            .login-feature {
                background: rgba(255, 255, 255, 0.1);
                border: 1px solid rgba(255, 255, 255, 0.16);
                border-radius: 8px;
                padding: 0.8rem;
            }

            .login-feature strong {
                color: white;
                display: block;
                font-size: 1.1rem;
            }

            .login-feature span {
                color: rgba(255, 255, 255, 0.75);
                font-size: 0.78rem;
                text-transform: uppercase;
            }

            .login-form-panel {
                background: white;
                display: flex;
                flex-direction: column;
                justify-content: center;
                min-height: 520px;
                padding: 2.35rem;
            }

            .login-form-panel label,
            .login-form-panel [data-testid="stCheckbox"] label,
            .login-form-panel [data-testid="stTextInput"] label {
                color: #334155 !important;
                font-size: 0.92rem !important;
                font-weight: 650 !important;
            }

            .login-form-panel [data-testid="stTextInput"] input {
                background-color: #ffffff !important;
                border: 1px solid #cbd5e1 !important;
                border-radius: 8px !important;
                box-shadow: none !important;
                color: #1f2937 !important;
                font-size: 0.96rem !important;
                min-height: 44px !important;
                padding: 0.55rem 0.75rem !important;
            }

            .login-form-panel [data-testid="stTextInput"] input::placeholder {
                color: #64748b !important;
                opacity: 1 !important;
            }

            .login-form-panel [data-testid="stTextInput"] input:focus {
                border-color: #2563eb !important;
                box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
                outline: none !important;
            }

            .login-form-panel [data-testid="stFormSubmitButton"] button {
                background-color: #2563eb !important;
                border: none !important;
                border-radius: 8px !important;
                color: #ffffff !important;
                font-size: 0.95rem !important;
                font-weight: 800 !important;
                min-height: 46px !important;
                text-transform: uppercase;
                width: 100% !important;
            }

            .login-form-panel [data-testid="stFormSubmitButton"] button:hover {
                background-color: #1d4ed8 !important;
                border: none !important;
                color: #ffffff !important;
            }

            .login-form-panel [data-testid="stAlert"] {
                border-radius: 8px;
                font-size: 0.88rem;
            }

            .login-footer {
                color: var(--muted);
                font-size: 0.84rem;
                margin-top: 1.4rem;
                text-align: center;
            }

            .metric-card {
                background: white;
                border: 1px solid var(--line);
                border-radius: 8px;
                box-shadow: 0 8px 20px rgba(16, 47, 73, 0.055);
                min-height: 108px;
                padding: 1rem 1.05rem;
            }

            .metric-card span {
                color: var(--muted);
                display: block;
                font-size: 0.78rem;
                font-weight: 800;
                margin-bottom: 0.35rem;
                text-transform: uppercase;
            }

            .metric-card strong {
                color: var(--navy);
                display: block;
                font-size: 1.55rem;
                font-weight: 800;
                line-height: 1.2;
            }

            .metric-card small {
                color: var(--muted);
                display: block;
                font-size: 0.78rem;
                margin-top: 0.28rem;
            }

            .section-note {
                color: var(--muted);
                margin-bottom: 1rem;
            }

            .stButton > button,
            .stDownloadButton > button,
            [data-testid="stFormSubmitButton"] button {
                border-radius: 7px;
                font-size: 0.95rem;
                font-weight: 700;
                min-height: 42px;
            }

            .stButton > button[kind="primary"],
            [data-testid="stFormSubmitButton"] button[kind="primary"] {
                background: var(--blue);
                border-color: var(--blue);
                color: #ffffff;
            }

            .stButton > button[kind="primary"]:hover,
            [data-testid="stFormSubmitButton"] button[kind="primary"]:hover {
                background: #155f92;
                border-color: #155f92;
                color: #ffffff;
            }

            .stTextInput input,
            .stSelectbox div,
            .stMultiSelect div,
            .stDateInput input {
                font-size: 0.94rem;
            }

            div[data-testid="stDataFrame"] {
                background: #ffffff;
                border: 1px solid var(--line);
                border-radius: 8px;
                font-size: 0.88rem;
                overflow: hidden;
            }

            [data-testid="stPlotlyChart"] {
                background: #ffffff;
                border: 1px solid var(--line);
                border-radius: 8px;
                box-shadow: 0 8px 20px rgba(16, 47, 73, 0.045);
                min-height: 410px;
                overflow: hidden;
                padding: 0.3rem;
            }

            .block-container:not(:has(.login-brand-panel)) [data-testid="stForm"] {
                background: #ffffff;
                border: 1px solid var(--line);
                border-radius: 8px;
                box-shadow: 0 8px 20px rgba(16, 47, 73, 0.045);
                padding: 1rem;
            }

            [data-testid="stAlert"] {
                border-radius: 8px;
            }

            [data-testid="stMetric"] {
                background: #ffffff;
                border: 1px solid var(--line);
                border-radius: 8px;
                padding: 0.85rem 1rem;
            }

            div[data-testid="stHorizontalBlock"] {
                gap: 1rem;
            }

            @media (max-width: 900px) {
                .block-container {
                    padding-left: 1rem;
                    padding-right: 1rem;
                }

                .app-header {
                    align-items: flex-start;
                    flex-direction: column;
                }

                [data-testid="stPlotlyChart"] {
                    min-height: 360px;
                }

                .login-grid {
                    grid-template-columns: 1fr;
                    min-height: auto;
                }

                .login-brand-panel {
                    min-height: auto;
                    padding: 1.5rem;
                }

                .login-form-panel {
                    min-height: auto;
                    padding: 1.5rem;
                }
            }

            .block-container:has(.login-brand-panel) {
                align-items: center;
                display: flex;
                flex-direction: column;
                justify-content: center;
                min-height: 100vh;
                padding-bottom: 1rem;
                padding-top: 1rem;
            }

            .block-container:has(.login-brand-panel) [data-testid="stHorizontalBlock"] {
                align-items: stretch;
                background: white;
                border: 1px solid var(--line);
                border-radius: 14px;
                box-shadow: 0 24px 70px rgba(16, 47, 73, 0.16);
                margin-left: auto !important;
                margin-right: auto !important;
                max-width: min(900px, 92vw);
                overflow: hidden;
                width: min(900px, 92vw);
            }

            .block-container:has(.login-brand-panel) [data-testid="column"] {
                padding: 0 !important;
            }

            .block-container:has(.login-brand-panel) [data-testid="column"]:last-child > div {
                justify-content: center;
                min-height: 520px;
                padding: 2.35rem !important;
            }

            .block-container:has(.login-brand-panel) [data-testid="stVerticalBlock"] {
                gap: 0.55rem;
            }

            .block-container:has(.login-brand-panel) [data-testid="stTextInputRootElement"] {
                background-color: #ffffff !important;
                border: 1px solid #cbd5e1 !important;
                border-radius: 8px !important;
                box-shadow: none !important;
                min-height: 44px !important;
            }

            .block-container:has(.login-brand-panel) [data-testid="stTextInput"] input {
                background-color: #ffffff !important;
                border: 1px solid #cbd5e1 !important;
                border-radius: 8px !important;
                box-shadow: none !important;
                color: #1f2937 !important;
                font-size: 0.96rem !important;
                min-height: 44px !important;
                padding: 0.55rem 0.75rem !important;
            }

            .block-container:has(.login-brand-panel) [data-testid="stTextInputField"] {
                background-color: #ffffff !important;
                color: #1f2937 !important;
                min-height: 42px !important;
            }

            .block-container:has(.login-brand-panel) [data-testid="stTextInput"] input::placeholder {
                color: #64748b !important;
                opacity: 1 !important;
            }

            .block-container:has(.login-brand-panel) [data-testid="stTextInput"] input:focus {
                border-color: #2563eb !important;
                box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12) !important;
                outline: none !important;
            }

            .block-container:has(.login-brand-panel) label {
                color: #334155 !important;
                font-size: 0.92rem !important;
                font-weight: 650 !important;
            }

            .block-container:has(.login-brand-panel) [data-testid="stFormSubmitButton"] button {
                background-color: #2563eb !important;
                border: none !important;
                border-radius: 8px !important;
                color: #ffffff !important;
                font-size: 0.95rem !important;
                font-weight: 800 !important;
                min-height: 46px !important;
                text-transform: uppercase;
                width: 100% !important;
            }

            .block-container:has(.login-brand-panel) [data-testid="stFormSubmitButton"] button:hover {
                background-color: #1d4ed8 !important;
                color: #ffffff !important;
            }

            @media (max-width: 900px), (max-height: 760px) {
                .block-container:has(.login-brand-panel) {
                    justify-content: flex-start;
                    min-height: auto;
                    padding-top: 1rem;
                }

                .block-container:has(.login-brand-panel) [data-testid="stHorizontalBlock"] {
                    max-width: min(900px, 92vw);
                    overflow: visible;
                    width: min(900px, 92vw);
                }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(title: str = APP_TITLE, subtitle: str = APP_SUBTITLE) -> None:
    st.markdown(
        f"""
        <div class="app-header">
            <div>
                <h1>{title}</h1>
                <p>{subtitle}</p>
            </div>
            <div class="status-badge"><span>●</span> System Online</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


@st.fragment(run_every="1s")
def render_live_clock() -> None:
    now = datetime.now(ZoneInfo("Asia/Kolkata"))
    st.caption(now.strftime("%d-%m-%Y %H:%M:%S") + " IST")


@st.cache_data(show_spinner=False)
def load_cleaned_data() -> pd.DataFrame:
    uploaded_files = sorted(UPLOAD_DIR.glob("processed_*"), key=lambda path: path.stat().st_mtime, reverse=True) if UPLOAD_DIR.exists() else []
    dataset_path = uploaded_files[0] if uploaded_files else (
        CLEANED_CSV if CLEANED_CSV.exists() else (DEMO_DATASET if DEMO_DATASET.exists() else None)
    )
    if dataset_path is None:
        return pd.DataFrame()

    if dataset_path.suffix.lower() == ".csv":
        df = pd.read_csv(dataset_path)
    elif dataset_path.suffix.lower() in {".xlsx", ".xls"}:
        df = pd.read_excel(dataset_path)
    else:
        return pd.DataFrame()
    if "Date" in df.columns:
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df.attrs["source_path"] = str(dataset_path)
    df.attrs["source_modified"] = dataset_path.stat().st_mtime
    return df


@st.cache_data(show_spinner=False)
def load_module1_summary() -> pd.DataFrame:
    if not MODULE1_SUMMARY.exists():
        return pd.DataFrame()
    return pd.read_csv(MODULE1_SUMMARY)


def currency(value: float) -> str:
    return f"Rs. {value:,.2f}"


def number(value: float, decimals: int = 0) -> str:
    if pd.isna(value):
        return "0"
    if decimals:
        return f"{value:,.{decimals}f}"
    return f"{value:,.0f}"


def metric_card(label: str, value: str, description: str = "") -> None:
    detail = f"<small>{description}</small>" if description else ""
    st.markdown(
        f"""
        <div class="metric-card">
            <span>{label}</span>
            <strong>{value}</strong>
            {detail}
        </div>
        """,
        unsafe_allow_html=True,
    )


def dashboard_date_column(df: pd.DataFrame) -> tuple[str | None, bool]:
    """Return a real date/time field and whether it contains real time values."""
    for column in ("event_timestamp", "created_at", "updated_at", "Date"):
        if column not in df.columns:
            continue
        parsed = pd.to_datetime(df[column], errors="coerce")
        if not parsed.notna().any():
            continue
        has_time = column != "Date" or bool((parsed.dropna().dt.time != time.min).any())
        return column, has_time
    return None, False


def filter_dashboard_data(df: pd.DataFrame) -> tuple[pd.DataFrame, str, str | None, bool]:
    """Apply dashboard-wide filters using only fields present in the source data."""
    filtered = df.copy()
    date_column, has_time = dashboard_date_column(filtered)
    date_mode = "All data"
    granularity = "Daily"
    with st.container(border=True):
        st.markdown("#### Dashboard filters")
        date_col, gran_col = st.columns([2, 1])
        with date_col:
            date_mode = st.selectbox(
                "Date range", ["All data", "Today", "Last 7 Days", "Last 30 Days", "Last 90 Days", "Custom"],
                key="dashboard_date_range",
            )
        with gran_col:
            granularity = st.selectbox("Chart interval", ["Daily", "Weekly", "Monthly"], key="dashboard_granularity")

        if date_column:
            parsed_dates = pd.to_datetime(filtered[date_column], errors="coerce")
            valid_dates = parsed_dates.dropna()
            if date_mode != "All data" and not valid_dates.empty:
                today = datetime.now(ZoneInfo("Asia/Kolkata")).date()
                if date_mode == "Today":
                    start_date = end_date = today
                elif date_mode == "Last 7 Days":
                    start_date, end_date = today - timedelta(days=6), today
                elif date_mode == "Last 30 Days":
                    start_date, end_date = today - timedelta(days=29), today
                elif date_mode == "Last 90 Days":
                    start_date, end_date = today - timedelta(days=89), today
                else:
                    first = valid_dates.min().date()
                    last = valid_dates.max().date()
                    chosen_dates = st.date_input(
                        "Custom date range", value=(first, last), min_value=first, max_value=last,
                        key="dashboard_custom_dates",
                    )
                    if isinstance(chosen_dates, (tuple, list)) and len(chosen_dates) == 2:
                        start_date, end_date = chosen_dates
                    elif isinstance(chosen_dates, (tuple, list)) and len(chosen_dates) == 1:
                        start_date, end_date = chosen_dates[0], chosen_dates[0]
                    else:
                        start_date, end_date = first, last
                mask = parsed_dates.dt.date.between(start_date, end_date)
                filtered = filtered.loc[mask].copy()
        elif date_mode != "All data":
            st.info("Date filters are unavailable because this dataset has no usable date or timestamp column.")

        fields = [
            ("Customer", ("Customer", "Customer_Name", "Company_Name")),
            ("Product", ("Product_Name",)),
            ("Part Number", ("Part_Number", "Part No", "Part_No")),
            ("Order ID", ("Order_ID", "Order ID", "Order_Number")),
            ("Department", ("Department",)),
            ("Manufacturing Stage", ("Manufacturing_Stage", "Manufacturing Stage", "Stage")),
        ]
        present = [(label, next((name for name in names if name in filtered.columns), None)) for label, names in fields]
        present = [(label, column) for label, column in present if column]
        missing = [label for label, column in fields if not column]
        if present:
            filter_columns = st.columns(min(3, len(present)))
            for index, (label, column) in enumerate(present):
                values = sorted(filtered[column].dropna().astype(str).unique().tolist())
                with filter_columns[index % len(filter_columns)]:
                    selected = st.multiselect(label, values, key=f"dashboard_filter_{column}")
                if selected:
                    filtered = filtered[filtered[column].astype(str).isin(selected)]
        if missing:
            st.caption("Unavailable in this dataset: " + ", ".join(missing))
    return filtered, granularity, date_column, has_time


def _period_group(frame: pd.DataFrame, date_column: str, value_columns: list[str], agg: str, granularity: str) -> pd.DataFrame:
    work = frame.copy()
    work["_chart_date"] = pd.to_datetime(work[date_column], errors="coerce")
    work = work.dropna(subset=["_chart_date"])
    if work.empty:
        return pd.DataFrame(columns=["Date", *value_columns])
    freq = {"Daily": "D", "Weekly": "W-MON", "Monthly": "MS"}[granularity]
    grouped = work.groupby(pd.Grouper(key="_chart_date", freq=freq))[value_columns]
    result = grouped.mean() if agg == "mean" else grouped.sum()
    return result.dropna(how="all").reset_index().rename(columns={"_chart_date": "Date"})


def _dashboard_exports(frame: pd.DataFrame, key: str) -> None:
    csv_bytes = frame.to_csv(index=False).encode("utf-8-sig")
    xlsx_buffer = io.BytesIO()
    with pd.ExcelWriter(xlsx_buffer, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name="Dashboard Data")
    csv_col, xlsx_col = st.columns(2)
    with csv_col:
        st.download_button("Download CSV", csv_bytes, file_name=f"surin_{key}_data.csv", mime="text/csv", key=f"export_csv_{key}")
    with xlsx_col:
        st.download_button("Download Excel", xlsx_buffer.getvalue(), file_name=f"surin_{key}_data.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", key=f"export_xlsx_{key}")


def render_kpi_detail(df: pd.DataFrame, key: str, title: str, value: str, granularity: str, date_column: str | None, has_time: bool) -> None:
    st.markdown("---")
    header, back = st.columns([5, 1], vertical_alignment="center")
    with header:
        st.subheader(f"{title} · Detailed analytics")
        st.metric("Selected KPI", value)
    with back:
        if st.button("← Back to overview", key="kpi_back_overview", use_container_width=True):
            st.session_state.pop("selected_kpi", None)
            st.rerun()

    if df.empty:
        st.info("No records match the selected filters. Choose another date range or filter to view analytics.")
        return

    value_col = {
        "Total Orders": "Order_Qty_PCS", "Total Demand": "Demand_PCS",
        "Current Inventory": "Closing_Stock_PCS", "Average Lead Time": "Lead_Time_Days",
        "Average Safety Stock": "Safety_Stock_PCS", "Service Level": "Service_Level_Percent",
        "Total Cost": "Total_Cost",
    }.get(title)
    charts = []
    product_column = "Product_Name" if "Product_Name" in df else None

    if title == "Total Products":
        if product_column:
            chart_df = df.groupby(product_column, as_index=False).size().rename(columns={"size": "Records"})
            charts.append(px.bar(chart_df.nlargest(20, "Records").sort_values("Records"), x="Records", y=product_column, orientation="h", title="Product-wise breakdown", hover_data=["Records"]))
    elif title in {"Total Orders", "Total Demand", "Service Level"}:
        if value_col and date_column:
            agg = "mean" if title == "Service Level" else "sum"
            chart_df = _period_group(df, date_column, [value_col], agg, granularity)
            if not chart_df.empty:
                charts.append(px.line(chart_df, x="Date", y=value_col, markers=True, title=f"{title} · {granularity.lower()}", hover_data={"Date": True, value_col: ":,.2f"}))
    elif title == "Current Inventory":
        stock_columns = [column for column in ("Received_Qty_PCS", "Demand_PCS", "Closing_Stock_PCS") if column in df]
        if stock_columns and date_column:
            chart_df = _period_group(df, date_column, stock_columns, "sum", granularity)
            if not chart_df.empty:
                chart_df = chart_df.rename(columns={"Received_Qty_PCS": "Stock In", "Demand_PCS": "Demand (Stock Out Proxy)", "Closing_Stock_PCS": "Closing Stock"})
                charts.append(px.line(chart_df, x="Date", y=list(chart_df.columns[1:]), markers=True, title=f"Stock In, Demand (Stock Out Proxy) and Closing Stock · {granularity.lower()}"))
    elif title == "Average Lead Time":
        supplier_column = next((column for column in ("Supplier_Name", "Supplier", "Vendor_Name", "Company_Name") if column in df), None)
        if "Lead_Time_Days" in df and supplier_column:
            supplier = df.groupby(supplier_column, as_index=False)["Lead_Time_Days"].mean()
            dimension_label = "supplier" if supplier_column != "Company_Name" else "company (supplier field unavailable)"
            charts.append(px.bar(supplier, x=supplier_column, y="Lead_Time_Days", title=f"Average lead time by {dimension_label}", hover_data={"Lead_Time_Days": ":.2f"}))
        if "Lead_Time_Days" in df and date_column:
            trend = _period_group(df, date_column, ["Lead_Time_Days"], "mean", granularity)
            if not trend.empty:
                charts.append(px.line(trend, x="Date", y="Lead_Time_Days", markers=True, title=f"Average lead time · {granularity.lower()}"))
    elif title == "Average Safety Stock":
        stock_columns = [column for column in ("Closing_Stock_PCS", "Safety_Stock_PCS") if column in df]
        if stock_columns and date_column:
            chart_df = _period_group(df, date_column, stock_columns, "mean", granularity)
            if not chart_df.empty:
                chart_df = chart_df.rename(columns={"Closing_Stock_PCS": "Actual Stock", "Safety_Stock_PCS": "Safety Stock"})
                charts.append(px.line(chart_df, x="Date", y=list(chart_df.columns[1:]), markers=True, title=f"Actual Stock vs Safety Stock · {granularity.lower()}"))
    elif title == "Stockout Rate":
        if "Stockout_Qty_PCS" in df and date_column:
            work = df.copy()
            work["Stockout Rate (%)"] = pd.to_numeric(work["Stockout_Qty_PCS"], errors="coerce").gt(0).astype(float) * 100
            chart_df = _period_group(work, date_column, ["Stockout Rate (%)"], "mean", granularity)
            if not chart_df.empty:
                charts.append(px.line(chart_df, x="Date", y="Stockout Rate (%)", markers=True, title=f"Stockout rate · {granularity.lower()}"))
    elif title == "Total Cost":
        cost_columns = [column for column in ("Holding_Cost", "Ordering_Cost", "Stockout_Cost") if column in df]
        if cost_columns and date_column:
            chart_df = _period_group(df, date_column, cost_columns, "sum", granularity)
            if not chart_df.empty:
                chart_df = chart_df.rename(columns={"Holding_Cost": "Holding Cost", "Ordering_Cost": "Ordering Cost", "Stockout_Cost": "Stockout Cost"})
                charts.append(px.bar(chart_df, x="Date", y=list(chart_df.columns[1:]), barmode="stack", title=f"Cost breakdown · {granularity.lower()}"))

    if charts:
        for chart_index, chart in enumerate(charts):
            st.plotly_chart(plotly_layout(chart), width="stretch", key=f"kpi_chart_{key}_{chart_index}")
    else:
        st.info("Historical chart data is unavailable for this KPI with the selected dataset and filters.")

    detail_columns = [column for column in (date_column, "event_timestamp", "Product_Name", "Order_ID", "Company_Name", "Order_Qty_PCS", "Demand_PCS", "Opening_Stock_PCS", "Received_Qty_PCS", "Closing_Stock_PCS", "Lead_Time_Days", "Safety_Stock_PCS", "Stockout_Qty_PCS", "Service_Level_Percent", "Holding_Cost", "Ordering_Cost", "Stockout_Cost", "Total_Cost") if column and column in df.columns]
    detail_columns = list(dict.fromkeys(detail_columns))
    table = df[detail_columns].copy() if detail_columns else df.copy()
    if date_column and date_column in table and not has_time:
        table[date_column] = pd.to_datetime(table[date_column], errors="coerce").dt.strftime("%d-%m-%Y")
    st.markdown("#### Matching records")
    st.dataframe(table, width="stretch", hide_index=True)
    _dashboard_exports(table, key)


def render_section_heading(title: str, note: str = "") -> None:
    st.subheader(title)
    if note:
        st.caption(note)


def get_value(df: pd.DataFrame, column: str, fallback: float = 0.0, agg: str = "sum") -> float:
    if df.empty or column not in df.columns:
        return fallback
    series = pd.to_numeric(df[column], errors="coerce")
    if agg == "mean":
        return float(series.mean()) if series.notna().any() else fallback
    if agg == "max":
        return float(series.max()) if series.notna().any() else fallback
    return float(series.sum()) if series.notna().any() else fallback


def show_data_warning() -> None:
    st.warning(
        "The cleaned dataset was not found. Run Module 1 first or place "
        "`results/cleaned_data/cleaned_inventory_data.csv` in the project."
    )


def plotly_layout(fig):
    fig.update_layout(
        template="plotly_white",
        height=460,
        margin=dict(l=58, r=30, t=68, b=70),
        legend_title_text="",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        colorway=["#1f7ab8", "#2f6f95", "#4f8cc9", "#6aa57a", "#d9822b", "#c83f49", "#6b7b8c"],
        font=dict(family="Arial, Inter, Segoe UI, sans-serif", size=14, color="#263847"),
        title=dict(font=dict(size=18, color="#102f49"), x=0.02, xanchor="left"),
        xaxis=dict(title_font=dict(size=14), tickfont=dict(size=12), automargin=True),
        yaxis=dict(title_font=dict(size=14), tickfont=dict(size=12), automargin=True),
        legend=dict(font=dict(size=12), orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )
    fig.update_xaxes(tickangle=-25)
    return fig


def render_login() -> None:
    left, right = st.columns([1, 1], gap="large")

    with left:
        st.markdown(
            """
            <div class="login-brand-panel">
                <h1>SURIN ONE</h1>
                <p style="font-size:.95rem;font-weight:650;margin-bottom:.7rem;">Surin Automotive Management System</p>
                <p style="font-size:1.15rem;font-weight:700;margin-bottom:0.7rem;">AI Inventory Optimization</p>
                <p>Risk-Aware Deep Reinforcement Learning for Dynamic Safety Stock Optimization</p>
                <div class="login-feature-grid">
                    <div class="login-feature"><strong>550</strong><span>Module 1 Records</span></div>
                    <div class="login-feature"><strong>10</strong><span>EDA Views</span></div>
                    <div class="login-feature"><strong>Live</strong><span>Inventory KPIs</span></div>
                    <div class="login-feature"><strong>DRL</strong><span>Optimization Ready</span></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with right:
        st.markdown(
            """
            <div class="login-page-title">Welcome Back</div>
            <div class="login-page-subtitle">Sign in to access the AI Inventory Optimization System</div>
            """,
            unsafe_allow_html=True,
        )
        show_password = st.checkbox("Show password")
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", placeholder="Enter username")
            password = st.text_input(
                "Password",
                placeholder="Enter password",
                type="default" if show_password else "password",
            )
            submitted = st.form_submit_button("Login", width="stretch")

        if submitted:
            try:
                configured_username = str(st.secrets.get("auth_username", ""))
                configured_password = str(st.secrets.get("auth_password", ""))
            except Exception:
                configured_username = ""
                configured_password = ""

            configured_username = configured_username or os.getenv("SURIN_APP_USERNAME", "")
            configured_password = configured_password or os.getenv("SURIN_APP_PASSWORD", "")

            if not configured_username or not configured_password:
                st.error("Login is not configured. Add local Streamlit secrets or environment variables.")
            elif username.strip() == configured_username.strip() and password == configured_password:
                st.session_state["authenticated"] = True
                st.session_state["username"] = username
                st.rerun()
            else:
                st.error("Invalid username or password. Please try again.")

        st.markdown(
            '<div class="login-footer">Surin Automotive | AI Inventory Optimization</div>',
            unsafe_allow_html=True,
        )


def render_dashboard(df: pd.DataFrame) -> None:
    render_header("SURIN ONE · Management Dashboard", "Live operating snapshot · values follow the selected dashboard filters.")
    with st.container(border=True):
        st.markdown("#### Dataset upload")
        upload_col, action_col = st.columns([4, 1], vertical_alignment="bottom")
        with upload_col:
            dashboard_upload = st.file_uploader("Choose Excel or CSV", type=["xlsx", "xls", "csv"], key="dashboard_dataset_upload", label_visibility="collapsed")
        with action_col:
            process_upload = st.button("Upload / Process", type="primary", use_container_width=True, disabled=dashboard_upload is None)
        if dashboard_upload is not None:
            st.caption(f"Selected: {dashboard_upload.name} · {dashboard_upload.size:,} bytes")
        if process_upload and dashboard_upload is not None:
            try:
                if dashboard_upload.name.lower().endswith(".csv"):
                    candidate = pd.read_csv(dashboard_upload)
                else:
                    candidate = pd.read_excel(dashboard_upload)
                required_columns = {"Product_Name", "Order_Qty_PCS", "Demand_PCS", "Closing_Stock_PCS", "Lead_Time_Days", "Safety_Stock_PCS", "Stockout_Qty_PCS", "Service_Level_Percent", "Total_Cost"}
                missing_columns = sorted(required_columns.difference(candidate.columns))
                numeric_columns = required_columns - {"Product_Name"}
                invalid_columns = [column for column in numeric_columns if not pd.to_numeric(candidate[column], errors="coerce").notna().any()] if not missing_columns else []
                if candidate.empty or missing_columns or invalid_columns:
                    problems = []
                    if candidate.empty:
                        problems.append("file contains no data rows")
                    if missing_columns:
                        problems.append("missing required columns: " + ", ".join(missing_columns))
                    if invalid_columns:
                        problems.append("no numeric values in: " + ", ".join(invalid_columns))
                    st.error("Dataset validation failed: " + "; ".join(problems))
                else:
                    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
                    duplicate_columns = candidate.columns[candidate.columns.duplicated()].tolist()
                    if duplicate_columns:
                        st.error("Dataset validation failed: duplicate columns: " + ", ".join(map(str, duplicate_columns)))
                        return
                    date_errors = 0
                    if "Date" in candidate.columns:
                        candidate["Date"] = pd.to_datetime(candidate["Date"], errors="coerce")
                        date_errors = int(candidate["Date"].isna().sum())
                    numeric_rules = {
                        "Order_Qty_PCS": (0, None), "Demand_PCS": (0, None),
                        "Closing_Stock_PCS": (0, None), "Lead_Time_Days": (0, None),
                        "Safety_Stock_PCS": (0, None), "Stockout_Qty_PCS": (0, None),
                        "Service_Level_Percent": (0, 100), "Total_Cost": (0, None),
                    }
                    validation_errors = []
                    for column, (minimum, maximum) in numeric_rules.items():
                        if column not in candidate:
                            continue
                        values = pd.to_numeric(candidate[column], errors="coerce")
                        invalid = values.isna() | ~np.isfinite(values) | (values < minimum)
                        if maximum is not None:
                            invalid |= values > maximum
                        if invalid.any():
                            validation_errors.append(f"{column}: {int(invalid.sum())} invalid")
                        else:
                            candidate[column] = values
                    if date_errors or validation_errors:
                        problems = ([f"Date: {date_errors} invalid value(s)"] if date_errors else []) + validation_errors
                        st.error("Dataset validation failed: " + "; ".join(problems))
                        return
                    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
                    safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(dashboard_upload.name).name).strip("._") or "inventory"
                    suffix = ".csv" if dashboard_upload.name.lower().endswith(".csv") else ".xlsx"
                    output_path = UPLOAD_DIR / f"processed_{Path(safe_name).stem}_{uuid.uuid4().hex[:8]}{suffix}"
                    temporary_path = UPLOAD_DIR / f".{uuid.uuid4().hex}.tmp{suffix}"
                    if suffix == ".csv":
                        candidate.to_csv(temporary_path, index=False)
                    else:
                        candidate.to_excel(temporary_path, index=False)
                    temporary_path.replace(output_path)
                    load_cleaned_data.clear()
                    st.session_state["last_uploaded_filename"] = dashboard_upload.name
                    st.session_state["last_uploaded_at"] = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%d-%m-%Y %H:%M:%S")
                    st.success(f"{dashboard_upload.name} validated and activated. KPIs are refreshing.")
                    st.rerun()
            except Exception as exc:
                st.error(f"Unable to process {dashboard_upload.name}: {exc}")
    if df.empty:
        st.markdown('<div class="dashboard-empty"><h2>Welcome to SURIN ONE</h2><p>Upload an inventory Excel or CSV file to see live management KPIs.</p></div>', unsafe_allow_html=True)
        if st.button("Open Data Upload", type="primary"):
            st.session_state["Navigation"] = "Data Upload"
            st.rerun()
        return

    required = ["Product_Name", "Order_Qty_PCS", "Demand_PCS", "Closing_Stock_PCS", "Lead_Time_Days", "Safety_Stock_PCS", "Stockout_Qty_PCS", "Service_Level_Percent", "Total_Cost"]
    missing = [column for column in required if column not in df.columns]
    source_path = Path(df.attrs.get("source_path", CLEANED_CSV))
    recent_name = st.session_state.get("last_uploaded_filename", source_path.name)
    recent_time = st.session_state.get("last_uploaded_at") or pd.Timestamp(df.attrs.get('source_modified', source_path.stat().st_mtime if source_path.exists() else 0), unit='s').strftime('%Y-%m-%d %H:%M')
    st.caption(f"Active dataset: {recent_name} · Last uploaded {recent_time}")
    if missing:
        st.error("Dataset validation failed. Missing required KPI columns: " + ", ".join(missing))
        return

    df, granularity, date_column, has_time = filter_dashboard_data(df)
    if df.empty:
        st.info("No inventory records match the current dashboard filters. Change the date range or selections above.")
        return

    total_orders = get_value(df, "Order_Qty_PCS")
    total_demand = get_value(df, "Demand_PCS")
    current_inventory = get_value(df, "Closing_Stock_PCS", agg="sum")
    avg_lead_time = get_value(df, "Lead_Time_Days", agg="mean")
    avg_safety_stock = get_value(df, "Safety_Stock_PCS", agg="mean")
    stockout_rate = (pd.to_numeric(df["Stockout_Qty_PCS"], errors="coerce").fillna(0).gt(0).mean() * 100) if "Stockout_Qty_PCS" in df else 0
    service_level = get_value(df, "Service_Level_Percent", agg="mean")
    total_cost = get_value(df, "Total_Cost")

    metrics = [
        ("total_products", "📦", "Total Products", number(df["Product_Name"].nunique()) if "Product_Name" in df else "Unavailable", "Distinct product names"),
        ("total_orders", "🧾", "Total Orders", number(total_orders), "PCS ordered"),
        ("total_demand", "📈", "Total Demand", number(total_demand), "PCS demanded"),
        ("current_inventory", "🏭", "Current Inventory", number(current_inventory), "Closing stock"),
        ("average_lead_time", "⏱️", "Average Lead Time", f"{avg_lead_time:.2f} days", "Mean supplier delay"),
        ("average_safety_stock", "🛡️", "Average Safety Stock", number(avg_safety_stock, 2), "Buffer inventory"),
        ("stockout_rate", "⚠️", "Stockout Rate", f"{stockout_rate:.2f}%", "Rows with stockout"),
        ("service_level", "✅", "Service Level", f"{service_level:.2f}%", "Average fulfillment"),
        ("total_cost", "₹", "Total Cost", currency(total_cost), "Holding + ordering + stockout"),
    ]

    st.markdown("#### Management KPIs")
    for row_start in range(0, len(metrics), 3):
        cols = st.columns(3, gap="medium")
        for col, (key, icon, label, value, description) in zip(cols, metrics[row_start : row_start + 3]):
            with col:
                with st.container(key=f"kpi_card_{key}"):
                    if st.button(f"{icon}  **{label}**\n\n### {value}\n\n{description}  ·  View details", key=f"select_kpi_{key}", use_container_width=True):
                        st.session_state["selected_kpi"] = key
                        st.rerun()

    selected_key = st.session_state.get("selected_kpi")
    selected = next((item for item in metrics if item[0] == selected_key), None)
    if selected:
        key, _icon, label, value, _description = selected
        render_kpi_detail(df, key, label, value, granularity, date_column, has_time)


def render_upload() -> None:
    render_header("Data Upload", "Upload CSV or Excel inventory data for review and safe processing.")
    uploaded = st.file_uploader("Upload dataset", type=["csv", "xlsx", "xls"])

    if not uploaded:
        st.info("Upload a `.csv` or `.xlsx` file to preview dataset quality details.")
        return

    try:
        if uploaded.name.lower().endswith(".csv"):
            upload_df = pd.read_csv(uploaded)
        else:
            upload_df = pd.read_excel(uploaded)
    except Exception as exc:
        st.error(f"Unable to read uploaded file: {exc}")
        return

    st.success(f"Uploaded file: {Path(uploaded.name).name}")
    left, right = st.columns(2)
    left.metric("Rows", f"{len(upload_df):,}")
    right.metric("Columns", f"{len(upload_df.columns):,}")

    render_section_heading("First 10 Rows", "Preview the file before it is processed.")
    st.dataframe(upload_df.head(10), width="stretch", height=320)

    render_section_heading("Column Names")
    st.write(list(upload_df.columns))

    render_section_heading("Missing Values")
    missing = upload_df.isna().sum().reset_index()
    missing.columns = ["Column", "Missing Values"]
    st.dataframe(missing, width="stretch", height=320)

    if st.button("Process Dataset", type="primary"):
        required_columns = {
            "Date", "Product_Name", "Order_Qty_PCS", "Demand_PCS",
            "Closing_Stock_PCS", "Lead_Time_Days", "Safety_Stock_PCS",
            "Stockout_Qty_PCS", "Service_Level_Percent", "Total_Cost",
        }
        missing_columns = sorted(required_columns.difference(upload_df.columns))
        if missing_columns:
            st.error("Dataset validation failed. Missing required columns: " + ", ".join(missing_columns))
            return

        if upload_df.empty:
            st.error("Dataset validation failed. The uploaded file has no data rows.")
            return
        duplicate_columns = upload_df.columns[upload_df.columns.duplicated()].tolist()
        if duplicate_columns:
            st.error("Dataset validation failed. Duplicate column names: " + ", ".join(map(str, duplicate_columns)))
            return

        candidate = upload_df.copy()
        candidate["Date"] = pd.to_datetime(candidate["Date"], errors="coerce")
        invalid_dates = int(candidate["Date"].isna().sum())
        if invalid_dates:
            st.error(f"Dataset validation failed. Date contains {invalid_dates} blank or invalid value(s).")
            return

        numeric_rules = {
            "Order_Qty_PCS": (0, None), "Demand_PCS": (0, None),
            "Closing_Stock_PCS": (0, None), "Lead_Time_Days": (0, None),
            "Safety_Stock_PCS": (0, None), "Stockout_Qty_PCS": (0, None),
            "Service_Level_Percent": (0, 100), "Total_Cost": (0, None),
        }
        validation_errors = []
        for column, (minimum, maximum) in numeric_rules.items():
            values = pd.to_numeric(candidate[column], errors="coerce")
            invalid = values.isna() | ~np.isfinite(values)
            if minimum is not None:
                invalid |= values < minimum
            if maximum is not None:
                invalid |= values > maximum
            if invalid.any():
                validation_errors.append(f"{column}: {int(invalid.sum())} invalid value(s)")
            else:
                candidate[column] = values
        if validation_errors:
            st.error("Dataset validation failed. " + "; ".join(validation_errors) + ".")
            return

        UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
        safe_name = re.sub(r"[^A-Za-z0-9._-]+", "_", Path(uploaded.name).name).strip("._") or "inventory"
        output_suffix = ".csv" if uploaded.name.lower().endswith(".csv") else ".xlsx"
        output_path = UPLOAD_DIR / f"processed_{Path(safe_name).stem}_{uuid.uuid4().hex[:8]}{output_suffix}"
        temporary_path = UPLOAD_DIR / f".{uuid.uuid4().hex}.tmp{output_suffix}"
        if output_path.suffix.lower() == ".csv":
            candidate.to_csv(temporary_path, index=False)
        else:
            candidate.to_excel(temporary_path, index=False)
        temporary_path.replace(output_path)
        load_cleaned_data.clear()
        st.success(f"Dataset validated and activated: `{output_path.name}`.")
        st.rerun()


def render_cleaning(df: pd.DataFrame) -> None:
    render_header("Data Cleaning", "Module 1 cleaning and validation results.")
    if df.empty:
        show_data_warning()
        return

    records_loaded = len(df)
    records_after = len(df.drop_duplicates())
    missing_values = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())
    invalid_records = 0

    cols = st.columns(5)
    values = [
        ("Records Loaded", number(records_loaded)),
        ("Records After Cleaning", number(records_after)),
        ("Missing Values", number(missing_values)),
        ("Duplicate Rows", number(duplicate_rows)),
        ("Invalid Records", number(invalid_records)),
    ]
    for col, (label, value) in zip(cols, values):
        with col:
            metric_card(label, value)

    render_section_heading("Cleaned Dataset", "Showing the first 50 rows for a faster dashboard view.")
    st.dataframe(df.head(50), width="stretch", height=420)


def render_eda(df: pd.DataFrame) -> None:
    render_header("EDA Analysis", "Demand, product, inventory and lead-time analysis from the active dataset.")
    if df.empty:
        st.info("Upload and validate a dataset to display exploratory charts.")
        return

    chart_rows = st.columns(2)
    with chart_rows[0]:
        if "Demand_PCS" in df:
            fig = px.histogram(df, x="Demand_PCS", nbins=24, title="Demand Distribution", color_discrete_sequence=["#1f7ab8"])
            st.plotly_chart(plotly_layout(fig), width="stretch")
    with chart_rows[1]:
        inventory_cols = [c for c in ["Opening_Stock_PCS", "Closing_Stock_PCS"] if c in df]
        if inventory_cols:
            inventory = df[inventory_cols].melt(var_name="Inventory Measure", value_name="Quantity")
            fig = px.histogram(inventory, x="Quantity", color="Inventory Measure", nbins=24, barmode="overlay", title="Inventory Distribution")
            st.plotly_chart(plotly_layout(fig), width="stretch")
    with chart_rows[0]:
        if "Lead_Time_Days" in df:
            fig = px.histogram(df, x="Lead_Time_Days", nbins=20, title="Lead-Time Analysis", color_discrete_sequence=["#2f6f95"])
            st.plotly_chart(plotly_layout(fig), width="stretch")
    with chart_rows[1]:
        if {"Product_Name", "Demand_PCS"}.issubset(df.columns):
            products = df.groupby("Product_Name", as_index=False)["Demand_PCS"].sum().nlargest(12, "Demand_PCS").sort_values("Demand_PCS")
            fig = px.bar(products, x="Demand_PCS", y="Product_Name", orientation="h", title="Top 12 Products by Demand", hover_data=["Demand_PCS"])
            st.plotly_chart(plotly_layout(fig), width="stretch")


def render_dashboard_charts_only(df: pd.DataFrame) -> None:
    if {"Company_Name", "Order_Qty_PCS"}.issubset(df.columns):
        fig = px.bar(df.groupby("Company_Name", as_index=False)["Order_Qty_PCS"].sum(), x="Company_Name", y="Order_Qty_PCS", title="Company Order Quantity")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Product_Name", "Demand_PCS"}.issubset(df.columns):
        product = df.groupby("Product_Name", as_index=False)["Demand_PCS"].sum().nlargest(10, "Demand_PCS")
        fig = px.bar(product.sort_values("Demand_PCS"), x="Demand_PCS", y="Product_Name", orientation="h", title="Top 10 Products by Demand", hover_data=["Demand_PCS"])
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Date", "Demand_PCS"}.issubset(df.columns):
        fig = px.line(df.groupby("Date", as_index=False)["Demand_PCS"].sum(), x="Date", y="Demand_PCS", title="Daily Demand Trend")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if "Lead_Time_Days" in df.columns:
        fig = px.histogram(df, x="Lead_Time_Days", title="Lead-Time Distribution")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Opening_Stock_PCS", "Closing_Stock_PCS"}.issubset(df.columns):
        stock = df[["Opening_Stock_PCS", "Closing_Stock_PCS"]].sum().reset_index()
        stock.columns = ["Inventory Type", "Quantity"]
        fig = px.bar(stock, x="Inventory Type", y="Quantity", title="Opening vs Closing Inventory")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Demand_PCS", "Safety_Stock_PCS"}.issubset(df.columns):
        fig = px.scatter(df, x="Demand_PCS", y="Safety_Stock_PCS", title="Safety Stock vs Demand")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Company_Name", "Stockout_Qty_PCS"}.issubset(df.columns):
        fig = px.bar(df.groupby("Company_Name", as_index=False)["Stockout_Qty_PCS"].sum(), x="Company_Name", y="Stockout_Qty_PCS", title="Stockout by Company")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Company_Name", "Service_Level_Percent"}.issubset(df.columns):
        fig = px.bar(df.groupby("Company_Name", as_index=False)["Service_Level_Percent"].mean(), x="Company_Name", y="Service_Level_Percent", title="Service Level by Company")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    cost_cols = [col for col in ["Holding_Cost", "Ordering_Cost", "Stockout_Cost"] if col in df.columns]
    if cost_cols:
        cost_df = df[cost_cols].sum().reset_index()
        cost_df.columns = ["Cost Type", "Amount"]
        fig = px.pie(cost_df, names="Cost Type", values="Amount", title="Total Cost Breakdown")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Demand_PCS", "Lead_Time_Days"}.issubset(df.columns):
        fig = px.scatter(df, x="Demand_PCS", y="Lead_Time_Days", color="Company_Name" if "Company_Name" in df.columns else None, title="Demand vs Lead-Time")
        st.plotly_chart(plotly_layout(fig), width="stretch")


def render_inventory(df: pd.DataFrame) -> None:
    render_header("Inventory Analysis", "Inventory position, stockout risk, and item-level status.")
    if df.empty:
        show_data_warning()
        return

    filtered = df.copy()
    render_section_heading("Filters", "Narrow the inventory view by customer, product, or date range.")
    with st.container(border=True):
        filter_cols = st.columns(3)
        with filter_cols[0]:
            if "Company_Name" in filtered.columns:
                companies = sorted(filtered["Company_Name"].dropna().unique())
                selected_companies = st.multiselect("Company", companies, default=companies)
                filtered = filtered[filtered["Company_Name"].isin(selected_companies)]
        with filter_cols[1]:
            if "Product_Name" in filtered.columns:
                products = sorted(filtered["Product_Name"].dropna().unique())
                selected_products = st.multiselect("Product", products, default=products)
                filtered = filtered[filtered["Product_Name"].isin(selected_products)]
        with filter_cols[2]:
            if "Date" in filtered.columns and filtered["Date"].notna().any():
                min_date = filtered["Date"].min().date()
                max_date = filtered["Date"].max().date()
                date_range = st.date_input("Date Range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
                if isinstance(date_range, tuple) and len(date_range) == 2:
                    start, end = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
                    filtered = filtered[(filtered["Date"] >= start) & (filtered["Date"] <= end)]

    status = filtered.copy()
    if {"Closing_Stock_PCS", "Safety_Stock_PCS", "Stockout_Qty_PCS"}.issubset(status.columns):
        status["Inventory_Status"] = np.select(
            [
                status["Stockout_Qty_PCS"] > 0,
                status["Closing_Stock_PCS"] <= status["Safety_Stock_PCS"],
            ],
            ["Stockout", "Below Safety Stock"],
            default="Healthy",
        )
    else:
        status["Inventory_Status"] = "Unavailable"

    cols = st.columns(5)
    inventory_metrics = [
        ("Opening Stock", number(get_value(filtered, "Opening_Stock_PCS"))),
        ("Closing Stock", number(get_value(filtered, "Closing_Stock_PCS"))),
        ("Safety Stock", number(get_value(filtered, "Safety_Stock_PCS"))),
        ("Pending Orders", number(get_value(filtered, "Pending_Order_PCS"))),
        ("Stockout Quantity", number(get_value(filtered, "Stockout_Qty_PCS"))),
    ]
    for col, (label, value) in zip(cols, inventory_metrics):
        with col:
            metric_card(label, value)

    if "Inventory_Status" in status.columns:
        fig = px.histogram(status, x="Inventory_Status", title="Inventory Status")
        st.plotly_chart(plotly_layout(fig), width="stretch")

    chart_cols = st.columns(2)
    with chart_cols[0]:
        if {"Demand_PCS", "Closing_Stock_PCS"}.issubset(filtered.columns):
            fig = px.scatter(filtered, x="Demand_PCS", y="Closing_Stock_PCS", color="Company_Name" if "Company_Name" in filtered else None, hover_data=[c for c in ["Product_Name", "Date"] if c in filtered], title="Stock vs Demand")
            st.plotly_chart(plotly_layout(fig), width="stretch")
        if {"Product_Name", "Closing_Stock_PCS", "Safety_Stock_PCS"}.issubset(filtered.columns):
            comparison = filtered.groupby("Product_Name", as_index=False)[["Closing_Stock_PCS", "Safety_Stock_PCS"]].mean().nlargest(12, "Closing_Stock_PCS")
            long_comparison = comparison.melt("Product_Name", var_name="Measure", value_name="Quantity")
            fig = px.bar(long_comparison, x="Product_Name", y="Quantity", color="Measure", barmode="group", title="Product-wise Closing vs Safety Stock", hover_data=["Quantity"])
            st.plotly_chart(plotly_layout(fig), width="stretch")
    with chart_cols[1]:
        if {"Date", "Closing_Stock_PCS"}.issubset(filtered.columns):
            stock_view = filtered.copy()
            if "Product_Name" in stock_view.columns:
                top_products = stock_view.groupby("Product_Name")["Closing_Stock_PCS"].mean().nlargest(8).index
                stock_view = stock_view[stock_view["Product_Name"].isin(top_products)]
            fig = px.line(stock_view, x="Date", y="Closing_Stock_PCS", color="Product_Name" if "Product_Name" in stock_view.columns else None, title="Inventory Trend · Top 8 Products", hover_data=[c for c in ["Company_Name", "Product_Name"] if c in stock_view.columns])
            st.plotly_chart(plotly_layout(fig), width="stretch")
        if {"Pending_Order_PCS", "Stockout_Qty_PCS"}.issubset(filtered.columns):
            fig = px.scatter(filtered, x="Pending_Order_PCS", y="Stockout_Qty_PCS", color="Company_Name" if "Company_Name" in filtered.columns else None, hover_data=[c for c in ["Product_Name", "Date"] if c in filtered], title="Pending Orders vs Stockout")
            st.plotly_chart(plotly_layout(fig), width="stretch")

    display_cols = [
        col
        for col in [
            "Date",
            "Company_Name",
            "Product_Name",
            "Opening_Stock_PCS",
            "Closing_Stock_PCS",
            "Safety_Stock_PCS",
            "Pending_Order_PCS",
            "Stockout_Qty_PCS",
            "Inventory_Status",
        ]
        if col in status.columns
    ]
    render_section_heading("Inventory Table", "Showing the first 50 filtered rows.")
    st.dataframe(status[display_cols].head(50), width="stretch", height=420)


def render_reports(df: pd.DataFrame) -> None:
    render_header("Reports", "Download Module 1 outputs and review summary statistics.")
    if df.empty:
        show_data_warning()
    else:
        render_section_heading("Summary Statistics")
        st.dataframe(df.describe(include="all").transpose(), width="stretch", height=420)

    render_section_heading("Downloads", "Export existing Module 1 outputs without changing the source data.")
    download_files = [
        (CLEANED_CSV, "Download cleaned_inventory_data.csv", "text/csv"),
        (CLEANED_XLSX, "Download cleaned_inventory_data.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
        (MODULE1_SUMMARY, "Download module1_summary.csv", "text/csv"),
    ]
    download_columns = st.columns(3)
    for column, (path, label, mime) in zip(download_columns, download_files):
        with column:
            if path.exists():
                st.download_button(
                    label=label,
                    data=path.read_bytes(),
                    file_name=path.name,
                    mime=mime,
                    width="stretch",
                )
            else:
                st.warning(f"`{path.name}` was not found.")


def render_drl_optimization(df: pd.DataFrame) -> None:
    render_header("DRL Optimization", "Review observed inventory outcomes and available safety-stock measures.")
    if df.empty:
        st.info("Upload a valid dataset to view optimization inputs.")
        return
    st.info("No DRL-generated safety-stock output or model result is present in the project data. Comparative DRL values are not displayed.")
    if {"Product_Name", "Safety_Stock_PCS"}.issubset(df.columns):
        safe = df.groupby("Product_Name", as_index=False)["Safety_Stock_PCS"].mean().nlargest(15, "Safety_Stock_PCS")
        fig = px.bar(safe.sort_values("Safety_Stock_PCS"), x="Safety_Stock_PCS", y="Product_Name", orientation="h", title="Observed Traditional Safety Stock · Top 15", hover_data=["Safety_Stock_PCS"])
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Company_Name", "Stockout_Qty_PCS"}.issubset(df.columns):
        stockout = df.groupby("Company_Name", as_index=False)["Stockout_Qty_PCS"].sum()
        st.plotly_chart(plotly_layout(px.bar(stockout, x="Company_Name", y="Stockout_Qty_PCS", title="Observed Stockout Quantity by Company")), width="stretch")
    if {"Company_Name", "Service_Level_Percent"}.issubset(df.columns):
        service = df.groupby("Company_Name", as_index=False)["Service_Level_Percent"].mean()
        st.plotly_chart(plotly_layout(px.bar(service, x="Company_Name", y="Service_Level_Percent", title="Observed Service Level by Company")), width="stretch")


def render_comparison(df: pd.DataFrame) -> None:
    render_header("Comparison", "Compare observed inventory measures available in the active dataset.")
    if df.empty:
        st.info("Upload a valid dataset to view comparisons.")
        return
    if {"Opening_Stock_PCS", "Closing_Stock_PCS"}.issubset(df.columns):
        stock = df[["Opening_Stock_PCS", "Closing_Stock_PCS"]].sum().rename_axis("Measure").reset_index(name="Quantity")
        fig = px.bar(stock, x="Measure", y="Quantity", color="Measure", title="Opening vs Closing Inventory", hover_data=["Quantity"])
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if {"Demand_PCS", "Closing_Stock_PCS"}.issubset(df.columns):
        fig = px.scatter(df, x="Demand_PCS", y="Closing_Stock_PCS", color="Company_Name" if "Company_Name" in df else None, hover_data=[c for c in ["Product_Name", "Date"] if c in df], title="Observed Demand vs Closing Stock")
        st.plotly_chart(plotly_layout(fig), width="stretch")
    if not {"Traditional_Safety_Stock_PCS", "DRL_Safety_Stock_PCS"}.issubset(df.columns):
        st.caption("A before/after DRL comparison requires recorded traditional and DRL output columns; they are not present in this dataset.")


def render_product_search(df: pd.DataFrame) -> None:
    render_header("Product Search", "Find products in the available inventory dataset and inspect recorded tracking history.")
    if df.empty:
        st.info("Upload and validate a dataset to search products.")
        return

    records, columns = build_tracking_records(df)
    history = load_history(tracking_history_path(PROJECT_ROOT))
    stages = ["Cutting", "Rolling", "Bending", "Tacking", "Full Welding", "Under Machining", "Dressing", "Shot Blasting & Painting", "RPD", "Quality Inspection", "Under Hold", "Product Dispatch"]

    fcols = st.columns(4)
    with fcols[0]:
        customer = st.selectbox("Customer", ["All"] + sorted(records.get("Company_Name", pd.Series(dtype=str)).dropna().astype(str).unique().tolist()))
    with fcols[1]:
        part = st.text_input("Part Number")
    with fcols[2]:
        stage = st.selectbox("Manufacturing Stage", ["All"] + stages)
    with fcols[3]:
        status_filter = st.selectbox("Status", ["All", "Pending", "Dispatched", "In Transit (OTR)", "Delivered", "Return", "Exchange"])

    search_options = ["Any available field", "Product Name", "Customer/Company", "Product ID", "Part Number", "Order ID", "Order-Line ID"]
    left, right = st.columns([1, 2.5])
    with left:
        search_by = st.selectbox("Search by", search_options)
    with right:
        terms = []
        if columns.get("product_name"):
            terms += records[columns["product_name"]].dropna().astype(str).unique().tolist()
        if columns.get("company"):
            terms += records[columns["company"]].dropna().astype(str).unique().tolist()
        if columns.get("product_id"):
            terms += records[columns["product_id"]].dropna().astype(str).unique().tolist()
        if columns.get("part_number"):
            terms += records[columns["part_number"]].dropna().astype(str).unique().tolist()
        if columns.get("order_id"):
            terms += records[columns["order_id"]].dropna().astype(str).unique().tolist()
        query = st.text_input("Product, ID, part number, customer or order", key="product_search_query")
        if query and terms:
            suggestions = sorted({v for v in terms if query.lower() in v.lower()})[:8]
            if suggestions:
                chosen = st.selectbox("Suggestions", ["Use typed search"] + suggestions, key="product_search_suggestion")
                if chosen != "Use typed search":
                    query = chosen

    if search_by == "Order ID" and not columns.get("order_id"):
        st.info("Order ID is not available in the current dataset. Search by Product Name, Product ID, Part Number, or Order-Line ID instead.")
        return

    matches = search_records(records, query, search_by, columns) if query.strip() else records.copy()
    if customer != "All" and "Company_Name" in matches:
        matches = matches[matches["Company_Name"].astype(str) == customer]
    if part.strip() and columns.get("part_number"):
        matches = matches[matches[columns["part_number"]].astype(str).str.contains(part.strip(), case=False, na=False)]
    if part.strip() and not columns.get("part_number"):
        st.info("Part Number is unavailable in the current dataset.")
    if stage != "All":
        st.info("Manufacturing stage data has not been recorded for this dataset; stage filtering is unavailable.")
        matches = matches.iloc[0:0]
    if status_filter != "All":
        allowed_ids = history.loc[history["New_Status"] == status_filter, "Order_Line_ID"].unique() if not history.empty else []
        matches = matches[matches["Order_Line_ID"].isin(allowed_ids)]

    if matches.empty:
        st.info("No Product Found")
        return
    cols = ["Order_ID_Display", "Order_Line_ID", "Product_ID_Display", "Part_Number_Display", "Product_Name", "Company_Name", "Order_Qty_PCS"]
    cols = [c for c in cols if c in matches]
    st.dataframe(matches[cols], width="stretch", hide_index=True, height=300)

    selected = st.selectbox("Select product record", matches["Order_Line_ID"].tolist(), format_func=lambda key: f"{key} · {matches.loc[matches['Order_Line_ID'] == key, 'Product_Name'].iloc[0]}")
    row = matches[matches["Order_Line_ID"] == selected].iloc[0]
    item_history = history[history["Order_Line_ID"] == selected].copy()
    current_status = latest_status(history, selected)
    values = [
        ("Product ID", row["Product_ID_Display"]), ("Part Number", row["Part_Number_Display"]),
        ("Product Name", row.get("Product_Name", "Unavailable")), ("Customer Name", row.get("Company_Name", "Unavailable")),
        ("Order ID", row.get("Order_ID_Display", "Unavailable in source data")), ("Total Order Quantity", row.get("Order_Qty_PCS", "Unavailable")),
        ("Completed Quantity", "Unavailable; no stage quantity records"), ("Pending Quantity", "Unavailable; no stage quantity records"),
        ("Current Manufacturing Stage", "Not recorded"), ("Current Department / Location", "Not recorded"),
        ("Current Status", current_status),
        ("Last Updated", item_history.iloc[-1]["Updated_At"] if not item_history.empty else "Not recorded"),
        ("Updated By", item_history.iloc[-1]["Updated_By"] if not item_history.empty else "Not recorded"),
    ]
    render_section_heading("Product Details", "Manufacturing values are shown only when recorded; unavailable source fields are identified explicitly.")
    st.dataframe(pd.DataFrame(values, columns=["Field", "Value"]), width="stretch", hide_index=True)
    render_section_heading("Manufacturing Process Timeline", "No manufacturing stage history is present in the available dataset.")
    st.caption(" → ".join(stages))
    st.info("Stage progress, quantities, and location have not been recorded. No manufacturing location is inferred.")
    render_section_heading("Product Movement History")
    if item_history.empty:
        st.info("No product movement history recorded.")
    else:
        st.dataframe(item_history, width="stretch", hide_index=True)


def render_under_development(page_name: str) -> None:
    render_header(page_name, "This module is not enabled yet.")
    st.markdown(
        f'<div class="dashboard-empty"><h2>{page_name}</h2><p>Module Coming Soon</p><span>Navigation is active. This module will appear here when its workflow is implemented.</span></div>',
        unsafe_allow_html=True,
    )


def render_sidebar() -> str:
    st.sidebar.title("SURIN ONE")
    st.sidebar.caption("Manufacturing Management")
    groups = {
        "MAIN": [("▦", "Dashboard"), ("⌕", "Product Search"), ("↗", "Product Tracking")],
        "PRODUCTION": [("⚙", "Production Monitoring"), ("⇢", "Manufacturing Process Tracking"), ("✓", "Quality Management"), ("◷", "Maintenance Tracking")],
        "INVENTORY & SUPPLY": [("▤", "Inventory Management"), ("▣", "Stores Management"), ("＋", "Purchase & Suppliers"), ("▧", "Order Management"), ("➜", "Dispatch Management")],
        "ANALYTICS & REPORTS": [("◉", "DRL Optimization"), ("▥", "Inventory Analysis"), ("⇄", "Comparison"), ("▧", "Management Reports"), ("＄", "Accounts & Finance Reports"), ("◌", "EDA Analysis"), ("⇧", "Data Upload"), ("✓", "Data Cleaning")],
    }
    current = st.session_state.get("Navigation", "Dashboard")
    for group, entries in groups.items():
        st.sidebar.markdown(f'<div class="nav-group-label">{group}</div>', unsafe_allow_html=True)
        for icon, label in entries:
            if st.sidebar.button(f"{icon}  {label}", key=f"nav_{label}", type="primary" if current == label else "secondary", use_container_width=True):
                st.session_state["Navigation"] = label
                st.rerun()
    st.sidebar.divider()
    if st.sidebar.button("↪  Sign out", key="nav_logout", use_container_width=True):
        return "Logout"
    return current


def render_topbar() -> None:
    with st.container(border=True):
        brand, search, notify, screen, profile = st.columns([1.05, 3.4, .42, .42, 1.0], vertical_alignment="center")
        brand.markdown('<div class="topbar-brand">SURIN ONE</div>', unsafe_allow_html=True)
        brand.caption(f"Welcome, {st.session_state.get('username', 'User')}")
        with brand:
            render_live_clock()
        with search:
            with st.form("global_product_search", border=False):
                query_col, button_col = st.columns([5, 1])
                query = query_col.text_input("Global search", placeholder="Search products or customers", label_visibility="collapsed")
                if button_col.form_submit_button("⌕", use_container_width=True):
                    st.session_state["product_search_query"] = query
                    st.session_state["Navigation"] = "Product Search"
                    st.rerun()
        with notify:
            if st.button("♧", key="top_notifications", help="Notifications"):
                st.toast("No new notifications")
        with screen:
            if st.button("⛶", key="top_fullscreen", help="Fullscreen"):
                st.toast("Use browser fullscreen to expand")
        with profile:
            if st.button(f"●  {st.session_state.get('username', 'User')}", key="top_profile", help="Sign out"):
                st.session_state.clear()
                st.rerun()


def main() -> None:
    inject_styles()

    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False

    if not st.session_state["authenticated"]:
        render_login()
        return

    page = render_sidebar()
    if page == "Logout":
        st.session_state.clear()
        st.rerun()

    render_topbar()

    df = load_cleaned_data()

    routes = {
        "Dashboard": lambda: render_dashboard(df),
        "Data Upload": render_upload,
        "Data Cleaning": lambda: render_cleaning(df),
        "EDA Analysis": lambda: render_eda(df),
        "Inventory Analysis": lambda: render_inventory(df),
        "Product Search": lambda: render_product_search(df),
        "Product Tracking": lambda: render_product_tracking(PROJECT_ROOT, df, render_header),
        "Manufacturing Process Tracking": lambda: render_under_development("Manufacturing Process Tracking"),
        "Production Monitoring": lambda: render_under_development("Production Monitoring"),
        "Quality Management": lambda: render_under_development("Quality Management"),
        "Maintenance Tracking": lambda: render_under_development("Maintenance Tracking"),
        "Inventory Management": lambda: render_under_development("Inventory Management"),
        "Stores Management": lambda: render_under_development("Stores Management"),
        "Purchase & Suppliers": lambda: render_under_development("Purchase & Suppliers"),
        "Order Management": lambda: render_under_development("Order Management"),
        "Dispatch Management": lambda: render_under_development("Dispatch Management"),
        "DRL Optimization": lambda: render_drl_optimization(df),
        "Comparison": lambda: render_comparison(df),
        "Reports": lambda: render_reports(df),
        "Management Reports": lambda: render_reports(df),
        "Accounts & Finance Reports": lambda: render_under_development("Accounts & Finance Reports"),
    }
    renderer = routes.get(page)
    if renderer is None:
        render_header("Page unavailable", "This navigation destination is not configured.")
        st.error(f"No page renderer is registered for '{page}'.")
        return
    try:
        renderer()
    except Exception as exc:
        render_header(page, "This page encountered an error while loading.")
        st.error(f"Unable to load {page}: {exc}")
        st.exception(exc)


if __name__ == "__main__":
    main()
